# Protocole de l'Attaque OTA (Épuisement de Ressources)

Ce document décrit de manière détaillée le protocole technique mis en œuvre pour forcer une cible embarquée à épuiser ses ressources matérielles (CPU, réseau) lors d'un processus de mise à jour Over-The-Air (OTA).

## 1. Vecteur d'Attaque

L'attaque exploite le comportement standard de l'agent SWUpdate lors de la réception d'une nouvelle archive logicielle. Pour garantir l'intégrité et la sécurité, l'agent doit décompresser l'archive et calculer l'empreinte cryptographique (hachage SHA-256) de la charge utile pour la comparer à celle déclarée dans les métadonnées. 

Ce calcul est extrêmement coûteux en cycles CPU. L'objectif de cette preuve de concept (PoC) est d'enfermer l'agent dans une boucle infinie de téléchargement et de vérification pour maximiser la consommation énergétique.

## 2. Étapes de Contournement de la Sécurité

Les architectures OTA professionnelles intègrent des mécanismes pour empêcher les boucles infinies (blocage de l'appareil après plusieurs échecs consécutifs, temporisation). Pour contourner ces sécurités, le protocole suivant est appliqué par le script d'attaque (`main.py`) :

1. **Génération de la charge utile :** Le script effectue une copie du noyau légitime (`kernel8.img`, environ 10 Mo) pour tromper les vérifications de base concernant la taille et l'entropie du fichier.
2. **Calcul de l'empreinte réelle :** Le script calcule le véritable hash SHA-256 de ce fichier injecté et l'inscrit dans le fichier de configuration `sw-description`.
3. **Signature valide :** Le fichier `sw-description` est signé avec la clé privée de développement (`swupdate-priv.pem`), produisant un fichier `sw-description.sig` parfaitement valide aux yeux du client cible.
4. **Empaquetage et Déploiement :** Les éléments sont assemblés dans une archive `.swu`. L'archive est téléversée sur le serveur HawkBit via son API REST et immédiatement assignée au Raspberry Pi.

**Résultat :** L'agent SWUpdate accepte la mise à jour car la signature initiale des métadonnées est mathématiquement valide. Il télécharge l'archive complète et lance le hachage intensif de la charge utile. L'installation finit par être rejetée, mais le coût en ressources a déjà été infligé à la cible sans déclencher le blocage de sécurité de l'agent.

## 3. Chronologie et Phases de l'Attaque

Le tableau ci-dessous explicite les différentes phases temporelles correspondant à une itération complète de la boucle d'attaque sur la cible. Ces phases permettent de contextualiser les données de consommation exportées dans les fichiers CSV.

| Phase | Description de l'état | Comportement Matériel et Logiciel | Durée approx. |
| :--- | :--- | :--- | :--- |
| **Phase 1 : Repos** | État de base de la cible avant le déploiement de la mise à jour. | Charge CPU faible (environ 20-25%), Température stable, Trafic réseau quasi nul. L'appareil interroge passivement HawkBit. | Variable |
| **Phase 2 : Déclenchement** | HawkBit assigne la mise à jour corrompue. L'agent SWUpdate initie le téléchargement. | **Pic réseau massif** (jusqu'à 8.4 Mo/s). Le CPU reste modéré, la RAM augmente légèrement. | 5 secondes |
| **Phase 3 : Saturation** | L'archive est téléchargée. SWUpdate extrait le payload et calcule le hash SHA-256. | **Saturation CPU** (pics à 75-80%). Élévation thermique constante due au stress du processeur. | 5 à 10 secondes |
| **Phase 4 : Rejet** | Le hash calculé est rejeté ou l'installation échoue. | SWUpdate annule l'installation par sécurité. Chute brutale de la charge CPU qui retourne à son état de repos. | Moins de 1 seconde |
| **Phase 5 : Boucle** | Le script d'attaque détecte l'échec via l'API et génère instantanément une nouvelle assignation. | Le cycle redémarre à la Phase 2 sans laisser au SoC le temps de dissiper la chaleur (élévation jusqu'à 56 degrés Celsius). | En continu |

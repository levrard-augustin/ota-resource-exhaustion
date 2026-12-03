# Configuration Matérielle et Banc d'Essai

Ce document détaille l'infrastructure matérielle et logicielle (le "banc d'essai") mise en place pour réaliser l'analyse empirique de l'attaque par épuisement de ressources (DoS) via le processus de mise à jour OTA.

## 1. Cible Embarquée (Appareil IoT)
L'appareil cible qui subit l'attaque est isolé pour éviter les interférences lors des mesures.
*   **Matériel :** Raspberry Pi (identifié comme révision 1.0 dans les journaux SWUpdate).
*   **Agent OTA :** SWUpdate (compilé avec le module Suricatta activé pour la communication avec le serveur).
*   **Sécurité :** Le certificat public (`swupdate-cert.pem`) est stocké localement pour valider les signatures des métadonnées.
*   **Rôle :** Télécharger les mises à jour en boucle, effectuer les vérifications cryptographiques intensives (hachage SHA-256) sur le processeur, et rejeter les payloads invalides (*Hash Mismatch*).

## 2. Infrastructure de Gestion (Serveur OTA)
Le serveur de déploiement simule le centre de contrôle du constructeur.
*   **Serveur OTA :** Eclipse HawkBit (exécuté localement sur un PC hôte, port `8080`, IP : `10.0.0.93`).
*   **Attaquant (Script Python) :** Le script d'attaque (`code/main.py`) s'exécute sur le même réseau. Il forge des archives `.swu` de 10 Mo à la volée, met à jour le fichier `sw-description`, les signe avec une clé privée, et les déploie via l'API REST de HawkBit pour forcer la cible à les télécharger.

## 3. Équipement de Mesure
Pour capturer l'impact de l'attaque sur la consommation énergétique, thermique et logicielle de l'appareil cible, les dispositifs suivants sont utilisés :
*   **Sonde de courant :** Capteur de courant ACS712 pour mesurer l'ampérage brut consommé par le Raspberry Pi.
*   **Acquisition de données :** Microcontrôleur Arduino interfacé avec le capteur ACS712 pour transmettre les relevés de puissance globale au PC.
*   **Monitoring logiciel interne (Script Bash `code/collect_metrics.sh`) :**
    *   `vmstat` : Évaluation de la charge CPU (passage de ~25% au repos à plus de 75% en phase d'attaque).
    *   `vcgencmd measure_temp` : Mesure de la température du SoC (élévation mesurée de 43°C à 56°C en quelques minutes de boucle).
    *   `/sys/class/net/...` : Mesure du trafic réseau entrant (pics cycliques mesurés jusqu'à 8.4 Mo/s lors du téléchargement de l'archive).

## 4. Schéma de Connexion
1.  Le Raspberry Pi (Cible) et le PC (Hôte HawkBit & script attaquant) sont connectés au même réseau local.
2.  L'alimentation 5V du Raspberry Pi passe physiquement par le capteur de courant relié à l'Arduino.
3.  L'Arduino est connecté en USB au PC hôte pour l'enregistrement des logs de consommation électrique pure.

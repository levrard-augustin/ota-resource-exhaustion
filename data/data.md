# Répertoire `data/` - Données Expérimentales

Ce dossier contient les jeux de données brutes extraits du Raspberry Pi cible pendant les différentes phases de l'attaque par épuisement de ressources OTA. Ces données ont été capturées à l'aide du script `collect_metrics.sh`.

## Fichiers de données

* **`mesures_completes.csv`** : Jeu de données complet couvrant une session d'attaque continue de plus de 6 minutes (**368 échantillons**). Il met en évidence les cycles répétés d'attaque (déclenchement, saturation CPU, rejet) ainsi que l'élévation thermique constante (de 42,8 °C à 56,0 °C) due à l'absence de délai de refroidissement.

## Format et Harmonisation

Conformément aux exigences du projet, l'ensemble des fichiers CSV de ce répertoire a été uniformisé pour garantir une exploitation simple et sans erreur dans les scripts d'analyse ou les tableurs :

* **Délimiteur de colonnes :** Point-virgule (`;`)

* **Séparateur décimal :** Virgule (`,`)

### Structure des colonnes

Chaque fichier respecte strictement l'en-tête suivant :
`Temps(s);CPU_Pourcent;Temperature_C;RAM_Utilisee_Mo;Reseau_Rx_Octets_par_s`

| Colonne | Unité | Description | 
| ----- | ----- | ----- | 
| **`Temps(s)`** | Secondes | Chronologie relative de l'expérience depuis le lancement du script. | 
| **`CPU_Pourcent`** | Pourcentage (%) | Charge d'utilisation globale du processeur (calculée via `vmstat`). Les pics à \~80% correspondent aux phases de hachage SHA-256. | 
| **`Temperature_C`** | Degrés Celsius (°C) | Température matérielle du SoC du Raspberry Pi (récupérée via `vcgencmd`). | 
| **`RAM_Utilisee_Mo`** | Mégaoctets (Mo) | Consommation de la mémoire vive. Reste globalement stable durant l'attaque. | 
| **`Reseau_Rx_Octets_par_s`** | Octets/seconde (o/s) | Débit de téléchargement entrant. Met en évidence les cycles de transfert de l'archive OTA corrompue. | 

## Exploitation

Ces relevés servent à l'analyse statistique et à la génération des visualisations graphiques (`cpu_usage.png`, `cpu_temperature.png`, `network_traffic.png`) stockées dans le répertoire `results/`.

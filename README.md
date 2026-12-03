# OTA Resource Exhaustion — Analyse de vulnérabilité énergétique sur systèmes embarqués

> Étude expérimentale de l'impact matériel, thermique et énergétique d'une attaque par épuisement de ressources (DoS) exploitant le mécanisme de vérification cryptographique des mises à jour **Over-The-Air (OTA)**.

![Cadre](https://img.shields.io/badge/Cadre-Projet%20Académique%20UQAC-1E3A5F?style=flat-square)
![Domaine](https://img.shields.io/badge/Domaine-Cybersécurité%20%26%20Embarqué-0F766E?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-Python%20%7C%20Bash%20%7C%20Eclipse%20hawkBit%20%7C%20SWUpdate-3776AB?style=flat-square)
![Cible](https://img.shields.io/badge/Cible-Raspberry%20Pi%204-C51A4A?style=flat-square)

---

## Contexte & Cadre du projet

| Information | Détail |
| :--- | :--- |
| **Type de projet** | Projet académique de recherche appliquée (Équipe 4) |
| **Établissement** | **UQAC** — Université du Québec à Chicoutimi (Canada) |
| **Thématique** | Sécurité des systèmes embarqués / IoT & déploiement OTA |
| **Objectif** | Mesurer empiriquement l'impact d'une boucle d'archives `.swu` corrompues sur le CPU, la température, la RAM, le trafic réseau et la consommation électrique d'une cible embarquée |

> **Avertissement éthique** : Cette preuve de concept (PoC) a été conçue et exécutée exclusivement dans un environnement de laboratoire isolé à des fins de recherche académique et d'évaluation de la résilience des mécanismes OTA.

---

## Équipe & Collaborateurs

| Rôle | Nom | Affiliation | Profil GitHub |
| :--- | :--- | :--- | :--- |
| **Commanditaire** | Jean Decian | UQAC | [@jeandecian](https://github.com/jeandecian) |
| **Étudiant / Développeur** | Augustin Levrard | UQAC (Échange ESIEA) | [@GuGuSt1](https://github.com/GuGuSt1) |
| **Étudiant / Développeur** | Jules Masson | UQAC | [@Weetex0-0](https://github.com/Weetex0-0) |

---

## Problématique & Fonctionnement de l'attaque

Les systèmes embarqués modernes reposent sur des agents OTA (ici **SWUpdate** connecté à un serveur **Eclipse hawkBit**) qui vérifient l'intégrité des firmwares avant installation via une signature cryptographique et un hachage **SHA-256**.

Ce projet démontre qu'un attaquant capable de soumettre en boucle des archives `.swu` dont l'en-tête (`sw-description`) est **valide et signé**, mais dont le payload binaire est légèrement corrompu en fin de fichier, force la cible à :
1. **Télécharger l'archive complète** (~10 Mo par cycle) via le réseau ;
2. **Décompresser et hacher l'intégralité du payload en SHA-256** (forte charge CPU) ;
3. **Rejeter la mise à jour** au dernier moment (erreur d'intégrité / hash mismatch) ;
4. **Recommencer indéfiniment** via l'automatisation de l'API REST d'Eclipse hawkBit.

### Architecture du banc d'essai

```mermaid
flowchart LR
    A["Script d'orchestration<br/>(code/main.py)"] -->|API REST : création, upload & assignation| B["Serveur OTA<br/>Eclipse hawkBit (Docker)"]
    B -->|Téléchargement .swu en boucle| C["Cible embarquée<br/>Raspberry Pi 4 + SWUpdate"]
    C -->|Métriques système| D["Collecte logicielle<br/>(code/collect_metrics.sh)"]
    C -.->|Alimentation 5V| E["Sonde ACS712 + Arduino<br/>& Compteur de puissance"]
    D --> F["Données CSV<br/>(data/mesures_completes.csv)"]
    F --> G["Graphiques & Analyse<br/>(results/)"]
```

---

## Résultats expérimentaux

Les mesures ont été collectées sur **368 échantillons** (~6 minutes d'attaque continue en boucle).

| Métrique observée | Minimum | Maximum | Moyenne | Impact constaté |
| :--- | :---: | :---: | :---: | :--- |
| **Charge CPU (%)** | 0 % | **80 %** | ~33,7 % | Pics cycliques soutenus lors du hachage SHA-256 |
| **Température SoC (°C)** | 42,8 °C | **56,0 °C** | ~49,7 °C | **+13,2 °C** sans temps de refroidissement entre cycles |
| **Trafic réseau entrant (Mo/s)** | 0 Mo/s | **8,43 Mo/s** | ~0,99 Mo/s | Pics cycliques à chaque téléchargement de l'archive |
| **Mémoire vive utilisée (Mo)** | 566 Mo | 593 Mo | ~577 Mo | Quasi stable (impact négligeable sur la RAM) |

### Visualisations générées

#### Charge CPU pendant les cycles d'attaque
![Consommation CPU](results/cpu_usage.png)

#### Élévation thermique du SoC
![Température CPU](results/cpu_temperature.png)

#### Trafic réseau entrant (téléchargements cycliques)
![Consommation réseau](results/network_traffic.png)

### Conclusion technique
L'attaque sollicite fortement et cycliquement la **bande passante réseau** et le **processeur (CPU)** lors des vérifications cryptographiques, entraînant un **stress thermique continu** (+13,2 °C en 6 minutes) ainsi qu'une surconsommation électrique mesurée au banc de puissance. À l'inverse, la **RAM** reste quasiment inchangée : le vecteur cible spécifiquement le calcul et le réseau.

---

## Structure du dépôt

```text
ota-resource-exhaustion/
├── README.md                        # Présentation générale et synthèse des résultats
├── .gitignore                       # Exclusion des clés privées, archives temporaires, etc.
├── code/
│   ├── main.py                      # Script d'automatisation de l'attaque via l'API REST hawkBit
│   ├── code-rpy.py                  # Wrapper watchdog côté Raspberry Pi pour le daemon SWUpdate
│   ├── collect_metrics.sh           # Collecte temps réel CPU, température, RAM et réseau (CSV)
│   ├── sw-description               # Descripteur d'archive SWUpdate
│   ├── requirements.txt             # Dépendances Python
│   ├── kernel8.img                  # Charge utile de référence (~10 Mo)
│   └── update_clean.swu             # Archive SWUpdate propre de base (~10 Mo)
├── data/
│   ├── data.md                      # Documentation du format des jeux de données
│   └── mesures_completes.csv        # Relevés expérimentaux complets (368 échantillons)
├── docs/
│   ├── materiel.md                  # Détail du banc d'essai matériel et des sondes
│   ├── protocol.md                  # Protocole technique et chronologie des 5 phases
│   ├── creation_maj.md              # Procédure de fabrication et signature d'une archive .swu
│   └── presentation_ota.pptx        # Support de soutenance du projet
└── results/
    ├── cpu_usage.png                # Graphique de charge CPU
    ├── cpu_temperature.png          # Graphique d'évolution de la température
    └── network_traffic.png          # Graphique du trafic réseau entrant
```

---

## Matériel & Stack technique

### Matériel utilisé
| Composant | Rôle dans le banc d'essai | Quantité |
| :--- | :--- | :---: |
| **Raspberry Pi 4** | Cible embarquée exécutant l'agent SWUpdate | 1 |
| **Compteur de puissance (R5090)** | Mesure de consommation à la prise murale | 1 |
| **Testeur USB numérique** | Mesure électrique à l'entrée du Raspberry Pi | 1 |
| **Capteur ACS712 + Arduino** | Acquisition de l'intensité en temps réel vers le PC hôte | 1 |

### Logiciels & outils
| Outil | Usage |
| :--- | :--- |
| **Eclipse hawkBit** (`1.1.0`) | Serveur de gestion et de déploiement OTA |
| **SWUpdate** (`Suricatta`) | Agent OTA côté cible embarquée |
| **Docker** | Conteneurisation de l'instance Eclipse hawkBit |
| **Python 3** (`requests`) | Automatisation de la génération `.swu` et des appels API REST |
| **Bash** (`vmstat`, `vcgencmd`) | Collecte des métriques système sur la cible |
| **OpenSSL & cpio** | Signature cryptographique CMS/SHA-256 et empaquetage `.swu` |

---

## Reproduction en environnement de laboratoire

### 1. Prérequis
- Un serveur **Eclipse hawkBit** accessible localement (par défaut `http://localhost:8080`).
- Un **Raspberry Pi** sur le même réseau local avec **SWUpdate** compilé avec le support Suricatta.
- Python 3 avec la dépendance `requests` :
  ```bash
  pip install -r code/requirements.txt
  ```

### 2. Générer une paire de clés de test (OpenSSL)
> Par bonne pratique de sécurité, aucune clé privée n'est versionnée dans ce dépôt. Générez une paire de clés dédiée à votre banc de test :

```bash
cd code
openssl req -x509 -newkey rsa:2048 -keyout swupdate-priv.pem -out swupdate-cert.pem -days 365 -nodes -subj "/CN=OTA-Lab-Test"
```
Copiez ensuite `swupdate-cert.pem` sur le Raspberry Pi (ex. `/home/admin/swupdate-cert.pem`).

### 3. Lancer la collecte et l'expérience
- **Sur le Raspberry Pi (cible)** :
  ```bash
  # Terminal 1 : lancer l'agent SWUpdate avec watchdog
  python3 code/code-rpy.py

  # Terminal 2 : enregistrer les métriques système
  chmod +x code/collect_metrics.sh
  ./code/collect_metrics.sh
  ```
- **Sur le PC hôte (serveur hawkBit)** :
  ```bash
  cd code
  python3 main.py
  ```

---

## Documentation détaillée

- [Configuration matérielle et banc d'essai](docs/materiel.md)
- [Protocole d'attaque et chronologie des phases](docs/protocol.md)
- [Fabrication et signature des archives `.swu`](docs/creation_maj.md)
- [Description des données expérimentales](data/data.md)
- [Support de soutenance (PPTX)](docs/presentation_ota.pptx)

---

## Contact

- **Augustin Levrard** — Étudiant ingénieur (ESIEA / UQAC)
- **GitHub :** [@GuGuSt1](https://github.com/GuGuSt1) · **LinkedIn :** [Augustin Levrard](https://www.linkedin.com/in/augustin-levrard-074aa6308) · **Email :** [levrard.augustin1@gmail.com](mailto:levrard.augustin1@gmail.com)

# Gestion Notes 1.0

**Gestion Notes** est une application Python destinée à la gestion des résultats académiques d'une promotion d'étudiants. Elle permet de lire les notes depuis un fichier CSV, de calculer les moyennes, d'attribuer des mentions, d'établir un classement et d'exporter les résultats.

Ce projet est réalisé dans le cadre du TP final du cours **« Versionning avec Git et GitHub »**, en Bachelor 3 à KEYCE.

L'objectif est de développer et de faire évoluer une application en mettant en pratique les bonnes pratiques de développement collaboratif avec Git et GitHub.

## Fonctionnalités

- Lecture des notes à partir d'un fichier CSV.
- Calcul des moyennes des étudiants.
- Attribution des mentions.
- Classement des étudiants par résultats.
- Exportation du classement au format CSV.
- Interface graphique avec Streamlit.
- Gestion des étudiants et des données avec SQLite.

## Technologies utilisées

| Technologie   | Utilisation                        |
| ------------- | ---------------------------------- |
| Python        | Langage principal                  |
| Streamlit     | Interface utilisateur              |
| SQLite        | Stockage des données               |
| pytest        | Tests automatisés                  |
| Ruff          | Vérification de la qualité du code |
| Git et GitHub | Versionnement et collaboration     |

## Prérequis

Avant l'installation, assurez-vous de disposer de :

- Python 3.10 ou une version compatible avec le projet.
- Git.
- pip, le gestionnaire de paquets Python.

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/Equipe2-gestion-notes/gestion-notes.git
cd gestion-notes
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement virtuel

**Windows avec Git Bash :**

```bash
source .venv/Scripts/activate
```

**Windows avec PowerShell :**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux et macOS :**

```bash
source .venv/bin/activate
```

### 4. Installer le projet et ses dépendances

```bash
python -m pip install --upgrade pip
pip install -e ".[dev,interface]"
```

## Utilisation

### Lancer le programme en ligne de commande

Afficher les résultats à partir du fichier CSV d'exemple :

```bash
python -m gestion_notes donnees/exemple.csv
```

Exporter le classement :

```bash
python -m gestion_notes donnees/exemple.csv --export classement.csv
```

### Lancer l'interface graphique

```bash
streamlit run interface/app.py
```

## Tests et qualité du code

Exécuter les tests automatisés :

```bash
python -m pytest
```

Vérifier la qualité du code :

```bash
ruff check .
```

## Organisation du dépôt

| Dossier ou fichier | Description                                     |
| ------------------ | ----------------------------------------------- |
| `gestion_notes/`   | Logique principale de gestion des notes         |
| `interface/`       | Interface Streamlit et gestion des données      |
| `tests/`           | Tests automatisés                               |
| `donnees/`         | Fichiers CSV d'exemple                          |
| `outils/`          | Scripts d'automatisation et de gestion du dépôt |
| `.github/`         | Workflows, modèles d'issues et de pull requests |
| `.githooks/`       | Hooks Git partagés par l'équipe                 |
| `EQUIPE.md`        | Présentation des membres de l'équipe            |

## Collaboration et contribution

Le projet utilise une organisation de travail collaborative basée sur GitFlow.

Les règles principales sont :

- Le travail se fait sur des branches dédiées (`feature/*`, `fix/*`, `hotfix/*` et `release/*`).
- Les modifications sont proposées par Pull Request.
- Les Pull Requests doivent être relues et approuvées par un autre membre.
- Les branches `main` et `develop` sont protégées.
- Les messages de commit suivent la convention Conventional Commits.
- Les tests et vérifications automatiques doivent réussir avant la fusion.

Avant de contribuer, consultez le fichier `CONTRIBUTING.md`.

## Documentation

- **Équipe :** consulter [`EQUIPE.md`](EQUIPE.md).
- **Guide de contribution :** consulter [`CONTRIBUTING.md`](CONTRIBUTING.md).
- **Wiki :** [Documentation du projet](https://github.com/Equipe2-gestion-notes/gestion-notes/wiki).
- **Issues :** [Suivi des tâches et anomalies](https://github.com/Equipe2-gestion-notes/gestion-notes/issues).
- **Releases :** [Versions du projet](https://github.com/Equipe2-gestion-notes/gestion-notes/releases).

## Équipe

Les informations détaillées des membres sont disponibles dans [`EQUIPE.md`](EQUIPE.md).

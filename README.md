# 📸 Organisateur de Photos & Vidéos

Application Windows pour importer, renommer et organiser automatiquement vos photos et vidéos depuis une carte SD ou un répertoire source vers une structure de dossiers précise.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-green.svg)

## 🚀 Fonctionnalités

- **Gestion Multimédia** : Supporte les photos (`.jpg`, `.jpeg`, `.png`, `.heic`, `.bmp`) et les vidéos (`.mp4`, `.mov`, `.avi`, `.mkv`, `.wmv`, `.flv`).
- **Organisation Automatique** : Les fichiers sont classés dans des dossiers par année et par mois (ex: `2024/Février/`).
- **Renommage Précis** : Les fichiers sont renommés selon le format `AAAA-MM-JJ--HH-mm-ss.extension`.
- **Intelligence Date** :
  - Pour les photos : Extrait la date de prise de vue réelle (EXIF).
  - Pour les vidéos/fichiers sans EXIF : Utilise la date de modification système.
- **Sécurité & Efficacité** :
  - **Gestion des doublons** : Ignore automatiquement les fichiers déjà présents à la destination ou dont le contenu est identique.
  - **Bouton d'arrêt** : Interrompez le processus en cours en toute sécurité à tout moment.
- **Journal d'activité** : Une fenêtre de log en temps réel affiche chaque action effectuée.

## 📋 Modes de Renommage

| Mode | Format | Description |
|------|--------|-------------|
| `date` | `AAAA-MM-JJ--HH-mm-ss.ext` | Basé sur la date EXIF de prise de vue |
| `sequential` | `Photo_001.ext`, `Photo_002.ext` | Numérotation séquentielle simple |
| `original` | Nom d'origine | Conserve le nom du fichier original |

## 🖥️ Installation (Utilisateur Final)

Aucune installation de logiciel n'est requise :

1. Téléchargez le fichier `main.exe` depuis les [releases](https://github.com/votre-username/import-photo-organizer/releases)
2. Copiez-le sur votre machine cible
3. Double-cliquez pour lancer l'application

## 🛠️ Développement

### Prérequis

```bash
pip install Pillow pyinstaller
```

### Compilation en .exe

```bash
pyinstaller --noconsole --onefile main.py
```

Le fichier exécutable se trouvera dans `dist/main.exe`.

### Structure du projet

```
import_photo/
├── main.py              # Interface graphique (Tkinter)
├── processor.py         # Logique de traitement et EXIF
├── README.md            # Documentation
├── LICENSE              # Licence MIT
└── .gitignore           # Fichiers à ignorer par Git
```

## 📖 Guide d'Utilisation

1. **Source** : Sélectionnez le dossier contenant vos photos et vidéos
2. **Destination** : Choisissez où classer les fichiers
3. **Options** : Cochez "Inclure les sous-répertoires" si nécessaire
4. **Mode de renommage** : Choisissez entre date, séquentiel ou original
5. **Lancer** : Cliquez sur "Lancer l'importation"

## 🎯 Améliorations à venir

- Support des fichiers RAW (.cr2, .nef, .arw)
- Rotation automatique des photos (EXIF orientation)
- Tri géotemporel avec cartes interactives
- Synchronisation avec iCloud/Google Photos
- Mode prévisualisation sans copier les fichiers

## 📝 Licence

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour les détails.

## 👤 Auteur

Développé par votre nom

## 🙏 Contributions

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou un pull request.

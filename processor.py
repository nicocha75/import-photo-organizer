import shutil
import logging
from pathlib import Path
from datetime import datetime
from PIL import Image
from PIL.ExifTags import TAGS

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def get_photo_files(source_dir, include_subdirs):
    """
    Récupère la liste des fichiers images et vidéos dans le répertoire source.
    """
    src = Path(source_dir)
    extensions = {
        ".jpg", ".jpeg", ".png", ".heic", ".bmp",
        ".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv"
    }
    
    pattern = "**/*" if include_subdirs else "*"
    
    files = []
    try:
        for f in src.glob(pattern):
            if f.suffix.lower() in extensions and f.is_file():
                files.append(f)
    except Exception as e:
        logging.error(f"Erreur lors du scan des fichiers : {e}")
        
    return files

def get_photo_date(file_path):
    """
    Récupère la date de prise de vue depuis les métadonnées EXIF.
    Si c'est une vidéo ou si les EXIF sont absents, utilise la date de modification du fichier.
    """
    image_extensions = {".jpg", ".jpeg", ".png", ".heic", ".bmp"}
    
    if file_path.suffix.lower() in image_extensions:
        try:
            with Image.open(file_path) as img:
                exif_data = img._getexif()
                if exif_data:
                    for tag, value in exif_data.items():
                        tag_name = TAGS.get(tag, tag)
                        if tag_name == "DateTimeOriginal":
                            return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
        except Exception:
            pass
    
    mtime = file_path.stat().st_mtime
    return datetime.fromtimestamp(mtime)

def process_single_photo(file_path, dest_dir, naming_mode="date"):
    """
    Traite et copie une seule photo ou vidéo vers la destination.
    Retourne le nom du nouveau fichier créé ou "SKIPPED_IN_DEST" si le fichier est déjà présent.
    """
    file_path = file_path.resolve()
    dest = Path(dest_dir).resolve()
    
    if str(file_path).startswith(str(dest)):
        return "SKIPPED_IN_DEST"

    dest.mkdir(parents=True, exist_ok=True)
    
    months_fr = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
        5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
        9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }
    
    # Détermination du nouveau nom
    if naming_mode == "date":
        date_taken = get_photo_date(file_path)
        year = date_taken.strftime("%Y")
        month_name = months_fr.get(date_taken.month, "Inconnu")
        timestamp = date_taken.strftime("%Y-%m-%d--%H-%M-%S")
        
        target_dir = dest / year / month_name
        target_dir.mkdir(parents=True, exist_ok=True)
        new_filename = f"{timestamp}{file_path.suffix}"
        target_path = target_dir / new_filename
    
    elif naming_mode == "sequential":
        # Pour le mode séquentiel, on utilise une structure simple /Import_Sequentiel/
        target_dir = dest / "Import_Sequentiel"
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # On cherche le prochain numéro libre
        counter = 1
        while True:
            new_filename = f"Photo_{counter:03d}{file_path.suffix}"
            target_path = target_dir / new_filename
            if not target_path.exists():
                break
            counter += 1
            
    else: # original
        target_dir = dest / "Originals"
        target_dir.mkdir(parents=True, exist_ok=True)
        new_filename = file_path.name
        target_path = target_dir / new_filename

    # Vérifier si le fichier est strictement identique à la destination (même nom et même taille)
    if target_path.exists() and target_path.stat().st_size == file_path.stat().st_size:
        return "SKIPPED_IDENTICAL"

    # Gestion des doublons (si le nom existe mais que le contenu est différent)
    if naming_mode != "sequential" and not target_path.exists():
        # Pour les modes date/original, on gère les collisions de noms (ex: 2 photos à la même seconde)
        counter = 1
        while target_path.exists():
            target_path = target_path.parent / f"{target_path.stem}_{counter}{target_path.suffix}"
            counter += 1
    
    shutil.copy2(file_path, target_path)
    return target_path.name

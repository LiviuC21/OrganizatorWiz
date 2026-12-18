# config.py
"""
Definirea constantelor și mapărilor de categorii pentru aplicație.
"""

# ------------------------------
# Exporturi cerute în contract
# ------------------------------

# Dicționarul de categorii: nume folder (în română) → set de extensii
CATEGORIES: dict[str, set[str]] = {
    "Imagini": {".jpg", ".jpeg", ".png", ".gif", ".bmp"},
    "Documente": {".pdf", ".docx", ".txt", ".xlsx", ".pptx"},
    "Arhive": {".zip", ".rar", ".tar", ".gz"},
    "Audio": {".mp3", ".wav", ".aac"},
    "Video": {".mp4", ".avi", ".mkv"},
    "Programe": {".exe", ".msi", ".sh", ".bat"},
}

# Numele folderului implicit pentru destinație
DEFAULT_TARGET_DIR: str = "Organizat"

# Numele fișierelor de log și istoric
LOG_FILENAME: str = "app.log"
HISTORY_FILENAME: str = "history.json"


def get_category_for_extension(ext: str) -> str:
    """
    Returnează numele categoriei corespunzătoare extensiei date.
    Dacă extensia nu se regăsește în niciuna dintre categoriile definite,
    se returnează 'Altele'.

    :param ext: extensia fișierului (ex. '.jpg' sau 'jpg')
    :return: numele categoriei în română
    """
    # Normalizare: eliminăm punctul inițial dacă există și convertim la litere mici
    normalized_ext = ext.lower().lstrip('.')
    # Căutăm în fiecare categorie
    for category, extensions in CATEGORIES.items():
        if f".{normalized_ext}" in extensions:
            return category
    return "Altele"

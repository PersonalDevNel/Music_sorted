import os
from pathlib import Path

# Настройки по умолчанию
DEFAULT_SOURCE_FOLDER = str(Path.home() / "Music" / "Unsorted")
DEFAULT_DEST_FOLDER = str(Path.home() / "Music" / "Sorted")
SORT_OPTIONS = ['genre', 'date', 'artist', 'album']
LOG_FILE = "music_sort.log"

# Поддерживаемые форматы
SUPPORTED_FORMATS = {'.mp3', '.flac', '.wav',
                     '.m4a', '.aac', '.ogg', '.wma', '.alac'}

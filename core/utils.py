import logging
from pathlib import Path


def setup_logging(log_file):
    """Настройка логирования."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def validate_paths(source_folder, dest_folder):
    """Проверка корректности путей."""
    source_path = Path(source_folder)
    dest_path = Path(dest_folder)

    if not source_path.exists():
        return False, f"Исходная папка не существует: {source_folder}"

    # Проверяем, что хотя бы один ancestor назначения существует (чтобы mkdir мог создать вложенные папки)
    if not any(p.exists() and p.is_dir() for p in dest_path.parents):
        return False, f"Не найдена существующая родительская папка для назначения: {dest_folder}"

    return True, "Пути корректны"

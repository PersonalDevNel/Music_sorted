# Консольный модуль для сортировки mp3 файлов по жанру
# При сортировке файлы перемещаются из начальной папки в новую

import logging
import os
import shutil
from datetime import datetime
from pathlib import Path

from mutagen._file import File as MutagenFile

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('music_sort.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def get_genre_from_tags(file_path):
    """Извлекает жанр из музыкальных тегов файла."""
    try:
        audio = MutagenFile(file_path)
        if audio is None:
            return None

        # Разные форматы хранят жанр по-разному
        genre_tags = ['genre', 'TCON', '©gen']
        for tag in genre_tags:
            if tag in audio:
                genre = audio[tag]
                if isinstance(genre, list):
                    genre = genre[0]
                # Очищаем значение от лишних символов
                return str(genre).strip().replace('/', '_').replace('\\', '_')
        return None
    except Exception as e:
        logger.warning(f"Не удалось прочитать теги {file_path}: {e}")
        return None


def get_creation_date(file_path):
    """Получает дату создания файла."""
    try:
        # Для Windows
        if os.name == 'nt':
            creation_time = os.path.getctime(file_path)
        else:
            # Для Unix-систем
            stat = os.stat(file_path)
            try:
                creation_time = stat.st_birthtime
            except AttributeError:
                # Если birthtime недоступен, используем время модификации
                creation_time = stat.st_mtime
        return datetime.fromtimestamp(creation_time)
    except Exception as e:
        logger.error(f"Ошибка получения даты для {file_path}: {e}")
        return datetime.now()


def move_file(source_file, destination_folder):
    """Перемещает файл в указанную папку, создавая её при необходимости."""
    try:
        destination_folder.mkdir(parents=True, exist_ok=True)
        destination_path = destination_folder / source_file.name

        # Обрабатываем дубликаты
        counter = 1
        while destination_path.exists():
            name_without_ext = destination_path.stem
            extension = destination_path.suffix
            new_name = f"{name_without_ext}_{counter}{extension}"
            destination_path = destination_folder / new_name
            counter += 1

        shutil.move(str(source_file), str(destination_path))
        logger.info(f"Перемещён: {source_file} -> {destination_path}")
    except Exception as e:
        logger.error(f"Ошибка перемещения {source_file}: {e}")


def sort_music_files(source_folder, destination_folder, sort_by='genre'):
    """
    Сортирует музыкальные файлы.

    Args:
        source_folder: исходная папка с музыкой
        destination_folder: папка назначения
        sort_by: 'genre' или 'date' — критерий сортировки
    """
    source_path = Path(source_folder)
    dest_path = Path(destination_folder)

    # Поддерживаемые музыкальные форматы
    music_extensions = {'.mp3', '.flac', '.wav',
                        '.m4a', '.aac', '.ogg', '.wma', '.alac'}

    if not source_path.exists():
        logger.error(f"Исходная папка не существует: {source_folder}")
        return

    logger.info(
        f"Начинаем сортировку музыки из {source_folder} в {destination_folder}")

    processed_count = 0
    genre_count = 0
    date_count = 0

    for file_path in source_path.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in music_extensions:
            try:
                if sort_by == 'genre':
                    # Пытаемся получить жанр из тегов
                    genre = get_genre_from_tags(file_path)

                    if genre:
                        genre_folder = dest_path / genre
                        move_file(file_path, genre_folder)
                        genre_count += 1
                    else:
                        # Если жанр не найден, сортируем по дате
                        creation_date = get_creation_date(file_path)
                        date_folder = dest_path / \
                            creation_date.strftime('%Y-%m-%d')
                        move_file(file_path, date_folder)
                        date_count += 1
                else:  # sort_by == 'date'
                    creation_date = get_creation_date(file_path)
                    date_folder = dest_path / \
                        creation_date.strftime('%Y-%m-%d')
                    move_file(file_path, date_folder)
                    date_count += 1

                    processed_count += 1
                if processed_count % 100 == 0:
                    logger.info(f"Обработано {processed_count} файлов...")

            except Exception as e:
                logger.error(
                    f"Критическая ошибка при обработке {file_path}: {e}")

    logger.info(f"Сортировка завершена. Обработано файлов: {processed_count}")
    logger.info(f"Отсортировано по жанрам: {genre_count}")
    logger.info(f"Отсортировано по дате: {date_count}")


if __name__ == "__main__":
    # НАСТРОЙКИ — ИЗМЕНИТЕ ПУТИ ПОД СВОИ НУЖДЫ
    # Исходная папка с музыкой
    SOURCE_FOLDER = input("Введите адрес исходной папки с музыкой: ")
    # Папка назначения
    DEST_FOLDER = input(
        "Введите адрес папки куда переместить отсортированные файлы: ")
    # 'genre' или 'date'
    SORT_BY = input("Введите тип сортировки ('genre' или 'date'): ")

    sort_music_files(SOURCE_FOLDER, DEST_FOLDER, SORT_BY)

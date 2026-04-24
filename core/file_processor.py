import os
import shutil
from datetime import datetime
from pathlib import Path

from config import SUPPORTED_FORMATS

from .tag_extractor import TagExtractor


class FileProcessor:
    def __init__(self, logger):
        self.logger = logger
        self.tag_extractor = TagExtractor()

    def get_creation_date(self, file_path):
        """Получает дату создания файла."""
        try:
            if os.name == 'nt':
                creation_time = os.path.getctime(file_path)
            else:
                stat = os.stat(file_path)
                try:
                    creation_time = stat.st_birthtime
                except AttributeError:
                    creation_time = stat.st_mtime
            return datetime.fromtimestamp(creation_time)
        except Exception as e:
            self.logger.error(f"Ошибка получения даты для {file_path}: {e}")
            return datetime.now()

    def move_file(self, source_file, destination_folder):
        """Перемещает файл в указанную папку."""
        try:
            destination_folder.mkdir(parents=True, exist_ok=True)
            destination_path = destination_folder / source_file.name

            counter = 1
            while destination_path.exists():
                name_without_ext = destination_path.stem
                extension = destination_path.suffix
                new_name = f"{name_without_ext}_{counter}{extension}"
                destination_path = destination_folder / new_name
                counter += 1

            shutil.move(str(source_file), str(destination_path))
            self.logger.info(f"Перемещён: {source_file} -> {destination_path}")
        except Exception as e:
            self.logger.error(f"Ошибка перемещения {source_file}: {e}")

    def sort_files(self, source_folder, destination_folder, sort_by, online_search=True):
        """Основная функция сортировки."""
        source_path = Path(source_folder)
        dest_path = Path(destination_folder)

        category_counts = {}
        processed_count = 0

        for file_path in source_path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_FORMATS:
                # Пропускаем файлы, которые уже находятся в папке назначения
                if dest_path in file_path.parents:
                    continue
                try:
                    category = self._determine_category(
                        file_path, sort_by, online_search)
                    category_folder = dest_path / category
                    self.move_file(file_path, category_folder)
                    processed_count += 1

                    if category in category_counts:
                        category_counts[category] += 1
                    else:
                        category_counts[category] = 1

                    if processed_count % 50 == 0:
                        self.logger.info(
                            f"Обработано {processed_count} файлов...")

                except Exception as e:
                    self.logger.error(
                        f"Критическая ошибка при обработке {file_path}: {e}")

        return processed_count, category_counts

    def _determine_category(self, file_path, sort_by, online_search):
        """Определяет категорию для сортировки."""
        if sort_by == 'genre':
            genre = self.tag_extractor.get_genre(file_path, online_search)
            return genre if genre else "Unknown"
        elif sort_by == 'artist':
            artist = self.tag_extractor.get_artist(file_path)
            return artist if artist else "Unknown"
        elif sort_by == 'album':
            album = self.tag_extractor.get_album(file_path)
            return album if album else "Unknown"
        else:  # date
            creation_date = self.get_creation_date(file_path)
            return creation_date.strftime('%Y-%m-%d')

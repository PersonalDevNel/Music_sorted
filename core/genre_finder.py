import requests
import time
from mutagen import File as MutagenFile


class GenreFinder:
    def __init__(self):
        self.base_url = "https://musicbrainz.org/ws/2/"
        self.headers = {
            'User-Agent': 'MusicSorter/1.0 (your.email@example.com)'
        }

    def search_genre_online(self, file_path):
        """Ищет жанр в MusicBrainz по метаданным файла."""
        try:
            metadata = self._extract_metadata(file_path)
            if not metadata:
                return None

            artist = metadata.get('artist')
            title = metadata.get('title')

            if artist and title:
                genre = self._search_by_artist_title(artist, title)
                if genre:
                    return genre

            if title:
                genre = self._search_by_title(title)
                if genre:
                    return genre
        except Exception as e:
            print(f"Ошибка поиска жанра для {file_path}: {e}")
            return None
        return None

    def _extract_metadata(self, file_path):
        """Извлекает основные метаданные из аудиофайла."""
        try:
            audio = MutagenFile(file_path)
            if audio is None:
                return None

            metadata = {}
            tag_mapping = {
                'artist': ['artist', 'TPE1', '©ART'],
                'title': ['title', 'TIT2', '©nam'],
                'album': ['album', 'TALB', '©alb']
            }

            for field, tags in tag_mapping.items():
                value = None
                for tag in tags:
                    if tag in audio:
                        value = audio[tag]
                        if isinstance(value, list):
                            value = value[0]
                        break
                if value is not None:
                    metadata[field] = str(value).strip()
            return metadata if metadata else None
        except Exception:
            return None

    def _search_by_artist_title(self, artist, title):
        query = f"artist:{artist} recording:{title}"
        params = {'query': query, 'limit': 1}
        try:
            response = requests.get(
                f"{self.base_url}recording",
                params=params,
                headers=self.headers
            )
            time.sleep(1)  # MusicBrainz требует 1 запрос/сек
            if response.status_code == 200:
                data = response.json()
                return self._extract_genre_from_response(data)
        except Exception:
            pass
        return None

    def _search_by_title(self, title):
        params = {'query': f"recording:{title}", 'limit': 1}
        try:
            response = requests.get(
                f"{self.base_url}recording",
                params=params,
                headers=self.headers
            )
            time.sleep(1)
            if response.status_code == 200:
                data = response.json()
                return self._extract_genre_from_response(data)
        except Exception:
            pass
        return None

    def _extract_genre_from_response(self, data):
        try:
            recordings = data.get('recordings', [])
            if recordings:
                recording = recordings[0]
                tags = recording.get('tags', [])
                for tag in tags:
                    if 'genre' in tag.get('name', '').lower():
                        return tag['name']
                releases = recording.get('releases', [])
                if releases:
                    release = releases[0]
                    tags = release.get('tags', [])
                    for tag in tags:
                        if 'genre' in tag.get('name', '').lower():
                            return tag['name']
        except Exception:
            pass
        return None

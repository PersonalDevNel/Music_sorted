from mutagen import File as MutagenFile
from .genre_finder import GenreFinder


class TagExtractor:
    def __init__(self):
        self.genre_finder = GenreFinder()

    def get_genre(self, file_path, online_search=True):
        """Извлекает жанр из тегов, при необходимости ищет онлайн."""
        genre = self._get_genre_from_tags(file_path)
        if genre:
            return genre

        if online_search:
            genre = self.genre_finder.search_genre_online(file_path)
            if genre:
                return genre
        return "Unknown"

    def get_artist(self, file_path):
        """Извлекает исполнителя из тегов."""
        try:
            audio = MutagenFile(file_path)
            if audio is None:
                return None

            artist_tags = ['artist', 'TPE1', '©ART']
            for tag in artist_tags:
                if tag in audio:
                    artist = audio[tag]
                    if isinstance(artist, list):
                        artist = artist[0]
                    return str(artist).strip().replace('/', '_').replace('\\', '_')
        except Exception:
            return "Unknown"
        return None

    def get_album(self, file_path):
        """Извлекает альбом из тегов."""
        try:
            audio = MutagenFile(file_path)
            if audio is None:
                return None

            album_tags = ['album', 'TALB', '©alb']
            for tag in album_tags:
                if tag in audio:
                    album = audio[tag]
                    if isinstance(album, list):
                        album = album[0]
                    return str(album).strip().replace('/', '_').replace('\\', '_')
        except Exception:
            return "Unknown"
        return None

    def _get_genre_from_tags(self, file_path):
        """Извлекает жанр из локальных тегов."""
        try:
            audio = MutagenFile(file_path)
            if audio is None:
                return None
            genre_tags = ['genre', 'TCON', '©gen']
            for tag in genre_tags:
                if tag in audio:
                    genre = audio[tag]
                    if isinstance(genre, list):
                        genre = genre[0]
                    return str(genre).strip().replace('/', '_').replace('\\', '_')
        except Exception:
            return None

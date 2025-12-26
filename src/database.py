import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
import os


class DatabaseManager:
    def __init__(self, db_path: str = "database/music.db"):
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()

    def _ensure_db_directory(self):
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        # Таблица треков
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist TEXT,
                album TEXT,
                duration INTEGER,
                file_path TEXT UNIQUE NOT NULL,
                cover_path TEXT,
                date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица плейлистов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS playlists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Связующая таблица треков и плейлистов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS playlist_tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                playlist_id INTEGER NOT NULL,
                track_id INTEGER NOT NULL,
                position INTEGER NOT NULL,
                FOREIGN KEY (playlist_id) REFERENCES playlists(id) ON DELETE CASCADE,
                FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE,
                UNIQUE(playlist_id, track_id)
            )
        """)

        cursor.execute("""
            INSERT OR IGNORE INTO playlists (name) VALUES ('Все треки')
        """)

        conn.commit()
        conn.close()


    def add_track(self, title: str, file_path: str, artist: str = "Неизвестный исполнитель",
                  album: str = "", duration: int = 0, cover_path: str = "") -> Optional[int]:
        """
        Добавляет трек в базу данных.

        Args:
            title: название трека
            file_path: путь к файлу
            artist: исполнитель
            album: альбом
            duration: длительность в секундах
            cover_path: путь к обложке

        Returns:
            ID добавленного трека или None при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO tracks (title, artist, album, duration, file_path, cover_path)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, artist, album, duration, file_path, cover_path))

            track_id = cursor.lastrowid

            # Добавляем трек в плейлист "Все треки"
            cursor.execute("SELECT id FROM playlists WHERE name = 'Все треки'")
            all_tracks_playlist = cursor.fetchone()

            if all_tracks_playlist:
                cursor.execute("""
                    SELECT COALESCE(MAX(position), 0) + 1 FROM playlist_tracks
                    WHERE playlist_id = ?
                """, (all_tracks_playlist['id'],))
                next_position = cursor.fetchone()[0]

                cursor.execute("""
                    INSERT INTO playlist_tracks (playlist_id, track_id, position)
                    VALUES (?, ?, ?)
                """, (all_tracks_playlist['id'], track_id, next_position))

            conn.commit()
            conn.close()
            return track_id

        except sqlite3.IntegrityError:
            print(f"Трек с путем {file_path} уже существует в базе")
            return None
        except Exception as e:
            print(f"Ошибка при добавлении трека: {e}")
            return None

    def get_track(self, track_id: int) -> Optional[dict]:
        """
        Получает информацию о треке по ID.

        Args:
            track_id: ID трека

        Returns:
            Словарь с данными трека или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tracks WHERE id = ?", (track_id,))
        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def get_all_tracks(self) -> List[dict]:
        """
        Получает все треки из базы данных.

        Returns:
            Список словарей с данными треков
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tracks ORDER BY date_added DESC")
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def delete_track(self, track_id: int) -> bool:
        """
        Удаляет трек из базы данных.

        Args:
            track_id: ID трека

        Returns:
            True при успехе, False при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM tracks WHERE id = ?", (track_id,))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при удалении трека: {e}")
            return False

    def update_track(self, track_id: int, **kwargs) -> bool:
        """
        Обновляет информацию о треке.

        Args:
            track_id: ID трека
            **kwargs: поля для обновления

        Returns:
            True при успехе, False при ошибке
        """
        allowed_fields = ['title', 'artist', 'album', 'duration', 'cover_path']
        update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not update_fields:
            return False

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            set_clause = ", ".join([f"{field} = ?" for field in update_fields.keys()])
            values = list(update_fields.values()) + [track_id]

            cursor.execute(f"UPDATE tracks SET {set_clause} WHERE id = ?", values)

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при обновлении трека: {e}")
            return False


    def create_playlist(self, name: str) -> Optional[int]:
        """
        Создает новый плейлист.

        Args:
            name: название плейлиста

        Returns:
            ID созданного плейлиста или None при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("INSERT INTO playlists (name) VALUES (?)", (name,))
            playlist_id = cursor.lastrowid

            conn.commit()
            conn.close()
            return playlist_id
        except sqlite3.IntegrityError:
            print(f"Плейлист с именем '{name}' уже существует")
            return None
        except Exception as e:
            print(f"Ошибка при создании плейлиста: {e}")
            return None

    def get_all_playlists(self) -> List[dict]:
        """
        Получает все плейлисты.

        Returns:
            Список словарей с данными плейлистов
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM playlists ORDER BY created_at")
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def delete_playlist(self, playlist_id: int) -> bool:
        """
        Удаляет плейлист.

        Args:
            playlist_id: ID плейлиста

        Returns:
            True при успехе, False при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Защита от удаления плейлиста "Все треки"
            cursor.execute("SELECT name FROM playlists WHERE id = ?", (playlist_id,))
            playlist = cursor.fetchone()

            if playlist and playlist['name'] == 'Все треки':
                print("Нельзя удалить плейлист 'Все треки'")
                return False

            cursor.execute("DELETE FROM playlists WHERE id = ?", (playlist_id,))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при удалении плейлиста: {e}")
            return False

    def rename_playlist(self, playlist_id: int, new_name: str) -> bool:
        """
        Переименовывает плейлист.

        Args:
            playlist_id: ID плейлиста
            new_name: новое название

        Returns:
            True при успехе, False при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("UPDATE playlists SET name = ? WHERE id = ?", (new_name, playlist_id))

            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            print(f"Плейлист с именем '{new_name}' уже существует")
            return False
        except Exception as e:
            print(f"Ошибка при переименовании плейлиста: {e}")
            return False

    def add_track_to_playlist(self, playlist_id: int, track_id: int) -> bool:
        """
        Добавляет трек в плейлист.

        Args:
            playlist_id: ID плейлиста
            track_id: ID трека

        Returns:
            True при успехе, False при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Получаем следующую позицию
            cursor.execute("""
                SELECT COALESCE(MAX(position), 0) + 1 FROM playlist_tracks
                WHERE playlist_id = ?
            """, (playlist_id,))
            next_position = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO playlist_tracks (playlist_id, track_id, position)
                VALUES (?, ?, ?)
            """, (playlist_id, track_id, next_position))

            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            print("Трек уже есть в этом плейлисте")
            return False
        except Exception as e:
            print(f"Ошибка при добавлении трека в плейлист: {e}")
            return False

    def remove_track_from_playlist(self, playlist_id: int, track_id: int) -> bool:
        """
        Удаляет трек из плейлиста.

        Args:
            playlist_id: ID плейлиста
            track_id: ID трека

        Returns:
            True при успехе, False при ошибке
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM playlist_tracks
                WHERE playlist_id = ? AND track_id = ?
            """, (playlist_id, track_id))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при удалении трека из плейлиста: {e}")
            return False

    def get_playlist_tracks(self, playlist_id: int) -> List[dict]:
        """
        Получает все треки из плейлиста.

        Args:
            playlist_id: ID плейлиста

        Returns:
            Список словарей с данными треков
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT t.* FROM tracks t
            JOIN playlist_tracks pt ON t.id = pt.track_id
            WHERE pt.playlist_id = ?
            ORDER BY pt.position
        """, (playlist_id,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]
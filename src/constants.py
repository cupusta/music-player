import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(PROJECT_ROOT, "database", "music.db")
RESOURCES_PATH = os.path.join(PROJECT_ROOT, "resources")
ICONS_PATH = os.path.join(RESOURCES_PATH, "icons")
DEFAULT_COVER_PATH = os.path.join(RESOURCES_PATH, "default_cover.png")

if os.path.basename(PROJECT_ROOT) == 'src':
    PROJECT_ROOT = os.path.dirname(PROJECT_ROOT)
    DATABASE_PATH = os.path.join(PROJECT_ROOT, "database", "music.db")
    RESOURCES_PATH = os.path.join(PROJECT_ROOT, "resources")
    ICONS_PATH = os.path.join(RESOURCES_PATH, "icons")
    DEFAULT_COVER_PATH = os.path.join(RESOURCES_PATH, "default_cover.png")

SUPPORTED_AUDIO_FORMATS = [
    "*.mp3",
    "*.wav",
    "*.flac",
    "*.ogg",
    "*.m4a",
    "*.aac"
]

AUDIO_FILTER = f"Audio Files ({' '.join(SUPPORTED_AUDIO_FORMATS)})"

KEY_PLAY_PAUSE = "Space"
KEY_STOP = "S"
KEY_NEXT = "Right"
KEY_PREV = "Left"
KEY_VOLUME_UP = "Up"
KEY_VOLUME_DOWN = "Down"
KEY_OPEN_FILES = "Ctrl+O"
KEY_PLAYLIST_MANAGER = "Ctrl+P"
KEY_DELETE = "Delete"

DEFAULT_VOLUME = 70  # Громкость по умолчанию (0-100)
VOLUME_STEP = 5      # Шаг изменения громкости
SEEK_STEP = 5000     # Шаг перемотки в миллисекундах

COVER_SIZE_MAIN = (300, 300)
COVER_SIZE_THUMBNAIL = (64, 64)

MSG_NO_TRACK_SELECTED = "Не выбран трек"
MSG_PLAYLIST_EXISTS = "Плейлист с таким названием уже существует"
MSG_PLAYLIST_CREATED = "Плейлист создан успешно"
MSG_CONFIRM_DELETE_TRACK = "Вы уверены, что хотите удалить этот трек?"
MSG_CONFIRM_DELETE_PLAYLIST = "Вы уверены, что хотите удалить этот плейлист?"
MSG_TRACK_ADDED = "Трек добавлен в плейлист"
MSG_TRACK_REMOVED = "Трек удален из плейлиста"

DEFAULT_PLAYLIST_NAME = "Новый плейлист"
DEFAULT_ARTIST = "Неизвестный исполнитель"
DEFAULT_ALBUM = "Неизвестный альбом"
DEFAULT_TITLE = "Без названия"

STYLE_PLAYING = "background-color: #4CAF50; color: white;"
STYLE_PAUSED = "background-color: #FFC107; color: white;"
STYLE_STOPPED = "background-color: #9E9E9E; color: white;"
from mutagen import File
from mutagen.id3 import ID3, APIC
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.oggvorbis import OggVorbis
from mutagen.mp4 import MP4
from PIL import Image
import os
import io
from typing import Optional, Tuple
from constants import DEFAULT_ARTIST, DEFAULT_ALBUM, DEFAULT_TITLE


class AudioMetadataExtractor:

    @staticmethod
    def extract_metadata(file_path: str) -> dict:
        metadata = {
            'title': DEFAULT_TITLE,
            'artist': DEFAULT_ARTIST,
            'album': DEFAULT_ALBUM,
            'duration': 0
        }

        try:
            audio = File(file_path)

            if audio is None:
                metadata['title'] = os.path.splitext(os.path.basename(file_path))[0]
                return metadata

            if hasattr(audio.info, 'length'):
                metadata['duration'] = int(audio.info.length)

            if isinstance(audio, MP3):
                metadata.update(AudioMetadataExtractor._extract_id3_tags(audio))
            elif isinstance(audio, FLAC):
                metadata.update(AudioMetadataExtractor._extract_vorbis_tags(audio))
            elif isinstance(audio, OggVorbis):
                metadata.update(AudioMetadataExtractor._extract_vorbis_tags(audio))
            elif isinstance(audio, MP4):
                metadata.update(AudioMetadataExtractor._extract_mp4_tags(audio))
            else:
                metadata.update(AudioMetadataExtractor._extract_generic_tags(audio))

            if metadata['title'] == DEFAULT_TITLE:
                metadata['title'] = os.path.splitext(os.path.basename(file_path))[0]

        except Exception as e:
            print(f"Ошибка при извлечении метаданных из {file_path}: {e}")
            metadata['title'] = os.path.splitext(os.path.basename(file_path))[0]

        return metadata

    @staticmethod
    def _extract_id3_tags(audio) -> dict:
        tags = {}

        if audio.tags:
            tags['title'] = str(audio.tags.get('TIT2', DEFAULT_TITLE))
            tags['artist'] = str(audio.tags.get('TPE1', DEFAULT_ARTIST))
            tags['album'] = str(audio.tags.get('TALB', DEFAULT_ALBUM))

        return tags

    @staticmethod
    def _extract_vorbis_tags(audio) -> dict:
        tags = {}

        if audio.tags:
            tags['title'] = audio.tags.get('title', [DEFAULT_TITLE])[0]
            tags['artist'] = audio.tags.get('artist', [DEFAULT_ARTIST])[0]
            tags['album'] = audio.tags.get('album', [DEFAULT_ALBUM])[0]

        return tags

    @staticmethod
    def _extract_mp4_tags(audio) -> dict:
        tags = {}

        if audio.tags:
            tags['title'] = audio.tags.get('©nam', [DEFAULT_TITLE])[0]
            tags['artist'] = audio.tags.get('©ART', [DEFAULT_ARTIST])[0]
            tags['album'] = audio.tags.get('©alb', [DEFAULT_ALBUM])[0]

        return tags

    @staticmethod
    def _extract_generic_tags(audio) -> dict:
        tags = {}

        try:
            if hasattr(audio, 'tags') and audio.tags:
                for title_key in ['title', 'TIT2', '©nam', 'TITLE']:
                    if title_key in audio.tags:
                        value = audio.tags[title_key]
                        tags['title'] = str(value[0]) if isinstance(value, list) else str(value)
                        break

                for artist_key in ['artist', 'TPE1', '©ART', 'ARTIST']:
                    if artist_key in audio.tags:
                        value = audio.tags[artist_key]
                        tags['artist'] = str(value[0]) if isinstance(value, list) else str(value)
                        break

                for album_key in ['album', 'TALB', '©alb', 'ALBUM']:
                    if album_key in audio.tags:
                        value = audio.tags[album_key]
                        tags['album'] = str(value[0]) if isinstance(value, list) else str(value)
                        break
        except Exception as e:
            print(f"Ошибка при извлечении общих тегов: {e}")

        return tags

    @staticmethod
    def extract_cover_art(file_path: str, save_path: Optional[str] = None) -> Optional[str]:
        try:
            audio = File(file_path)

            if audio is None:
                return None

            cover_data = None

            if isinstance(audio, MP3) and audio.tags:
                for tag in audio.tags.values():
                    if isinstance(tag, APIC):
                        cover_data = tag.data
                        break

            elif isinstance(audio, FLAC) and audio.pictures:
                cover_data = audio.pictures[0].data

            elif isinstance(audio, MP4) and audio.tags:
                if 'covr' in audio.tags:
                    cover_data = audio.tags['covr'][0]

            if cover_data:
                if save_path is None:
                    base_name = os.path.splitext(os.path.basename(file_path))[0]
                    save_path = f"resources/covers/{base_name}_cover.jpg"

                    os.makedirs(os.path.dirname(save_path), exist_ok=True)

                image = Image.open(io.BytesIO(cover_data))
                image.save(save_path, 'JPEG')

                return save_path

        except Exception as e:
            print(f"Ошибка при извлечении обложки из {file_path}: {e}")

        return None

    @staticmethod
    def get_supported_formats() -> list:
        return ['.mp3', '.flac', '.ogg', '.m4a', '.aac', '.wav']

    @staticmethod
    def is_audio_file(file_path: str) -> bool:

        ext = os.path.splitext(file_path)[1].lower()
        return ext in AudioMetadataExtractor.get_supported_formats()
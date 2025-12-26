from PyQt6.QtCore import QUrl, QObject, pyqtSignal
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from typing import Optional, List
import os


class MusicPlayer(QObject):
    position_changed = pyqtSignal(int)  # Текущая позиция в миллисекундах
    duration_changed = pyqtSignal(int)  # Длительность трека в миллисекундах
    state_changed = pyqtSignal(int)  # Состояние плеера (играет/пауза/стоп)
    track_changed = pyqtSignal(dict)  # Информация о текущем треке
    volume_changed = pyqtSignal(int)  # Громкость (0-100)

    def __init__(self):
        super().__init__()

        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)

        self.playlist: List[dict] = []
        self.current_index: int = -1
        self.current_track: Optional[dict] = None

        self.player.positionChanged.connect(self._on_position_changed)
        self.player.durationChanged.connect(self._on_duration_changed)
        self.player.playbackStateChanged.connect(self._on_state_changed)
        self.player.mediaStatusChanged.connect(self._on_media_status_changed)

        self.set_volume(70)

    def load_playlist(self, tracks: List[dict]):
        self.playlist = tracks
        if tracks:
            self.current_index = 0
            self._load_track(0)
        else:
            self.current_index = -1
            self.current_track = None

    def _load_track(self, index: int):
        if 0 <= index < len(self.playlist):
            track = self.playlist[index]
            self.current_index = index
            self.current_track = track

            if os.path.exists(track['file_path']):
                url = QUrl.fromLocalFile(track['file_path'])
                self.player.setSource(url)
                self.track_changed.emit(track)
            else:
                print(f"Файл не найден: {track['file_path']}")

    def play(self):
        if self.current_track:
            self.player.play()

    def pause(self):
        self.player.pause()

    def stop(self):
        self.player.stop()

    def play_pause(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.pause()
        else:
            self.play()

    def next_track(self):
        if self.playlist and self.current_index < len(self.playlist) - 1:
            self._load_track(self.current_index + 1)
            self.play()

    def previous_track(self):
        if self.playlist and self.current_index > 0:
            self._load_track(self.current_index - 1)
            self.play()

    def play_track_at_index(self, index: int):
        if 0 <= index < len(self.playlist):
            self._load_track(index)
            self.play()

    def set_position(self, position: int):
        self.player.setPosition(position)

    def seek_forward(self, ms: int = 5000):
        new_position = self.player.position() + ms
        max_position = self.player.duration()
        if new_position < max_position:
            self.player.setPosition(new_position)
        else:
            self.next_track()

    def seek_backward(self, ms: int = 5000):
        new_position = max(0, self.player.position() - ms)
        self.player.setPosition(new_position)

    def set_volume(self, volume: int):
        volume = max(0, min(100, volume))
        self.audio_output.setVolume(volume / 100.0)
        self.volume_changed.emit(volume)

    def get_volume(self) -> int:
        return int(self.audio_output.volume() * 100)

    def volume_up(self, step: int = 5):
        current = self.get_volume()
        self.set_volume(current + step)

    def volume_down(self, step: int = 5):
        current = self.get_volume()
        self.set_volume(current - step)

    def get_current_track(self) -> Optional[dict]:
        return self.current_track

    def get_playlist(self) -> List[dict]:
        return self.playlist

    def get_current_index(self) -> int:
        return self.current_index

    def is_playing(self) -> bool:
        return self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    def get_position(self) -> int:
        return self.player.position()

    def get_duration(self) -> int:
        return self.player.duration()

    def _on_position_changed(self, position: int):
        self.position_changed.emit(position)

    def _on_duration_changed(self, duration: int):
        self.duration_changed.emit(duration)

    def _on_state_changed(self, state):
        self.state_changed.emit(state)

    def _on_media_status_changed(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next_track()

    @staticmethod
    def format_time(ms: int) -> str:
        seconds = ms // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes:02d}:{seconds:02d}"
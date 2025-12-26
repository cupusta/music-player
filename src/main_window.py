from PyQt6.QtWidgets import QMainWindow, QFileDialog, QMessageBox, QListWidgetItem, QMenu
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QPixmap, QKeyEvent, QAction
from PyQt6 import uic
import os

from database import DatabaseManager
from player import MusicPlayer
from audio_metadata import AudioMetadataExtractor
from playlist_manager import PlaylistManagerDialog
from constants import (
    DEFAULT_COVER_PATH, AUDIO_FILTER, SUPPORTED_AUDIO_FORMATS,
    KEY_PLAY_PAUSE, KEY_NEXT, KEY_PREV, KEY_VOLUME_UP, KEY_VOLUME_DOWN,
    KEY_DELETE, MSG_CONFIRM_DELETE_TRACK
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        ui_path = os.path.join(os.path.dirname(__file__), "..", "ui", "main_window.ui")
        uic.loadUi(ui_path, self)

        self.db = DatabaseManager()
        self.player = MusicPlayer()
        self.metadata_extractor = AudioMetadataExtractor()

        self.current_playlist_id = None
        self.current_tracks = []

        self.slider_is_pressed = False

        self._setup_ui()

        self._connect_signals()

        self.load_playlists()

        self.set_default_cover()

    def _setup_ui(self):
        self.list_tracks.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_tracks.customContextMenuRequested.connect(self.show_track_context_menu)

        self.slider_progress.setEnabled(False)

    def _connect_signals(self):
        self.btn_play_pause.clicked.connect(self.toggle_play_pause)
        self.btn_stop.clicked.connect(self.stop_playback)
        self.btn_next.clicked.connect(self.next_track)
        self.btn_previous.clicked.connect(self.previous_track)

        self.btn_add_files.clicked.connect(self.add_audio_files)
        self.btn_playlist_manager.clicked.connect(self.open_playlist_manager)

        self.combo_playlists.currentIndexChanged.connect(self.on_playlist_changed)

        self.list_tracks.itemDoubleClicked.connect(self.on_track_double_clicked)

        self.slider_volume.valueChanged.connect(self.on_volume_changed)
        self.slider_progress.sliderPressed.connect(self.on_slider_pressed)
        self.slider_progress.sliderReleased.connect(self.on_slider_released)
        self.slider_progress.valueChanged.connect(self.on_progress_slider_changed)

        self.player.position_changed.connect(self.update_position)
        self.player.duration_changed.connect(self.update_duration)
        self.player.track_changed.connect(self.on_track_changed)
        self.player.state_changed.connect(self.on_player_state_changed)

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()

        if key == Qt.Key.Key_Space:
            self.toggle_play_pause()

        elif key == Qt.Key.Key_Left:
            self.previous_track()
        elif key == Qt.Key.Key_Right:
            self.next_track()

        elif key == Qt.Key.Key_Up:
            current_volume = self.slider_volume.value()
            self.slider_volume.setValue(min(100, current_volume + 5))
        elif key == Qt.Key.Key_Down:
            current_volume = self.slider_volume.value()
            self.slider_volume.setValue(max(0, current_volume - 5))

        elif key == Qt.Key.Key_Delete:
            self.delete_selected_track()

        # Ctrl+O - открыть файлы
        elif event.key() == Qt.Key.Key_O and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.add_audio_files()

        # Ctrl+P - менеджер плейлистов
        elif event.key() == Qt.Key.Key_P and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.open_playlist_manager()

        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)


    def load_playlists(self):
        self.combo_playlists.clear()
        playlists = self.db.get_all_playlists()

        for playlist in playlists:
            self.combo_playlists.addItem(playlist['name'], playlist['id'])

        index = self.combo_playlists.findText("Все треки")
        if index >= 0:
            self.combo_playlists.setCurrentIndex(index)

    def on_playlist_changed(self, index):
        if index >= 0:
            playlist_id = self.combo_playlists.itemData(index)
            self.load_playlist_tracks(playlist_id)

    def load_playlist_tracks(self, playlist_id):
        self.current_playlist_id = playlist_id
        self.current_tracks = self.db.get_playlist_tracks(playlist_id)

        self.list_tracks.clear()

        for track in self.current_tracks:
            item = QListWidgetItem(f"{track['artist']} - {track['title']}")
            item.setData(Qt.ItemDataRole.UserRole, track)
            self.list_tracks.addItem(item)

        self.player.load_playlist(self.current_tracks)

        self.statusBar().showMessage(f"Загружено треков: {len(self.current_tracks)}")


    def add_audio_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Выберите аудиофайлы",
            "",
            AUDIO_FILTER
        )

        if not files:
            return

        added_count = 0
        for file_path in files:
            metadata = self.metadata_extractor.extract_metadata(file_path)

            cover_path = self.metadata_extractor.extract_cover_art(file_path)

            track_id = self.db.add_track(
                title=metadata['title'],
                artist=metadata['artist'],
                album=metadata['album'],
                duration=metadata['duration'],
                file_path=file_path,
                cover_path=cover_path or ""
            )

            if track_id:
                added_count += 1

        if self.current_playlist_id:
            self.load_playlist_tracks(self.current_playlist_id)

        QMessageBox.information(
            self,
            "Треки добавлены",
            f"Успешно добавлено треков: {added_count}"
        )

    def delete_selected_track(self):
        current_item = self.list_tracks.currentItem()
        if not current_item:
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            MSG_CONFIRM_DELETE_TRACK,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            track = current_item.data(Qt.ItemDataRole.UserRole)

            if self.db.delete_track(track['id']):
                self.load_playlist_tracks(self.current_playlist_id)
                self.statusBar().showMessage("Трек удален")

    def on_track_double_clicked(self, item):
        index = self.list_tracks.row(item)
        self.player.play_track_at_index(index)

        self.highlight_current_track()

    def show_track_context_menu(self, position):
        item = self.list_tracks.itemAt(position)
        if not item:
            return

        menu = QMenu(self)

        play_action = QAction("Воспроизвести", self)
        play_action.triggered.connect(lambda: self.on_track_double_clicked(item))
        menu.addAction(play_action)

        menu.addSeparator()

        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_selected_track)
        menu.addAction(delete_action)

        menu.exec(self.list_tracks.mapToGlobal(position))


    def toggle_play_pause(self):
        self.player.play_pause()

    def stop_playback(self):
        self.player.stop()

    def next_track(self):
        self.player.next_track()
        self.highlight_current_track()

    def previous_track(self):
        self.player.previous_track()
        self.highlight_current_track()

    def highlight_current_track(self):
        current_index = self.player.get_current_index()
        if 0 <= current_index < self.list_tracks.count():
            self.list_tracks.setCurrentRow(current_index)


    def on_track_changed(self, track):
        track_info = f"{track['artist']} - {track['title']}"
        self.label_track_info.setText(track_info)

        if track.get('cover_path') and os.path.exists(track['cover_path']):
            pixmap = QPixmap(track['cover_path'])
            self.label_cover.setPixmap(pixmap.scaled(
                self.label_cover.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            self.set_default_cover()

        self.highlight_current_track()

        self.statusBar().showMessage(f"Сейчас играет: {track_info}")

    def on_player_state_changed(self, state):
        if self.player.is_playing():
            self.btn_play_pause.setText("⏸")
        else:
            self.btn_play_pause.setText("▶")

    def update_position(self, position):
        if not self.slider_is_pressed:
            self.slider_progress.setValue(position)

        time_str = MusicPlayer.format_time(position)
        self.label_time_current.setText(time_str)

    def update_duration(self, duration):
        self.slider_progress.setMaximum(duration)
        self.slider_progress.setEnabled(duration > 0)

        time_str = MusicPlayer.format_time(duration)
        self.label_time_total.setText(time_str)


    def on_volume_changed(self, value):
        self.player.set_volume(value)
        self.label_volume_value.setText(f"{value}%")

    def on_slider_pressed(self):
        self.slider_is_pressed = True

    def on_slider_released(self):
        self.slider_is_pressed = False
        position = self.slider_progress.value()
        self.player.set_position(position)

    def on_progress_slider_changed(self, value):
        if self.slider_is_pressed:
            time_str = MusicPlayer.format_time(value)
            self.label_time_current.setText(time_str)


    def set_default_cover(self):
        if os.path.exists(DEFAULT_COVER_PATH):
            pixmap = QPixmap(DEFAULT_COVER_PATH)
            self.label_cover.setPixmap(pixmap.scaled(
                self.label_cover.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            self.label_cover.setText("Нет обложки")

    def open_playlist_manager(self):
        dialog = PlaylistManagerDialog(self.db, self)
        result = dialog.exec()

        if result:
            current_playlist = self.combo_playlists.currentData()
            self.load_playlists()

            if current_playlist:
                index = self.combo_playlists.findData(current_playlist)
                if index >= 0:
                    self.combo_playlists.setCurrentIndex(index)
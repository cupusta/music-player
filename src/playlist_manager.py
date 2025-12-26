from PyQt6.QtWidgets import (QDialog, QMessageBox, QListWidgetItem,
                             QInputDialog, QMenu)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6 import uic
import os

from constants import (
    MSG_PLAYLIST_EXISTS, MSG_PLAYLIST_CREATED,
    MSG_CONFIRM_DELETE_PLAYLIST, DEFAULT_PLAYLIST_NAME
)


class PlaylistManagerDialog(QDialog):

    def __init__(self, db_manager, parent=None):

        super().__init__(parent)

        ui_path = os.path.join(os.path.dirname(__file__), "..", "ui", "playlist_manager.ui")
        uic.loadUi(ui_path, self)

        self.db = db_manager
        self.current_playlist_id = None

        self._setup_ui()

        self._connect_signals()

        self.load_playlists()

    def _setup_ui(self):
        self.list_playlists.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_playlists.customContextMenuRequested.connect(self.show_playlist_context_menu)

        self.list_playlist_tracks.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_playlist_tracks.customContextMenuRequested.connect(self.show_track_context_menu)

    def _connect_signals(self):
        self.btn_create_playlist.clicked.connect(self.create_playlist)
        self.btn_rename_playlist.clicked.connect(self.rename_playlist)
        self.btn_delete_playlist.clicked.connect(self.delete_playlist)

        self.btn_add_tracks.clicked.connect(self.add_tracks_to_playlist)
        self.btn_remove_tracks.clicked.connect(self.remove_tracks_from_playlist)

        self.btn_close.clicked.connect(self.accept)

        self.list_playlists.currentItemChanged.connect(self.on_playlist_selected)

        self.input_playlist_name.returnPressed.connect(self.create_playlist)

    def load_playlists(self):
        self.list_playlists.clear()
        playlists = self.db.get_all_playlists()

        for playlist in playlists:
            item = QListWidgetItem(playlist['name'])
            item.setData(Qt.ItemDataRole.UserRole, playlist['id'])
            self.list_playlists.addItem(item)

        if self.list_playlists.count() > 0:
            self.list_playlists.setCurrentRow(0)

    def on_playlist_selected(self, current, previous):
        if current:
            playlist_id = current.data(Qt.ItemDataRole.UserRole)
            self.current_playlist_id = playlist_id
            self.load_playlist_tracks(playlist_id)

            is_all_tracks = current.text() == "Все треки"
            self.btn_delete_playlist.setEnabled(not is_all_tracks)
            self.btn_rename_playlist.setEnabled(not is_all_tracks)

    def load_playlist_tracks(self, playlist_id):
        self.list_playlist_tracks.clear()
        tracks = self.db.get_playlist_tracks(playlist_id)

        for track in tracks:
            item = QListWidgetItem(f"{track['artist']} - {track['title']}")
            item.setData(Qt.ItemDataRole.UserRole, track['id'])
            self.list_playlist_tracks.addItem(item)

        playlist_name = self.list_playlists.currentItem().text()
        self.label_tracks.setText(f"Треки в плейлисте ({len(tracks)}):")

    def create_playlist(self):
        name = self.input_playlist_name.text().strip()

        if not name:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Введите название плейлиста"
            )
            return

        playlist_id = self.db.create_playlist(name)

        if playlist_id:
            self.input_playlist_name.clear()

            self.load_playlists()

            for i in range(self.list_playlists.count()):
                item = self.list_playlists.item(i)
                if item.data(Qt.ItemDataRole.UserRole) == playlist_id:
                    self.list_playlists.setCurrentItem(item)
                    break

            QMessageBox.information(
                self,
                "Успех",
                MSG_PLAYLIST_CREATED
            )
        else:
            QMessageBox.warning(
                self,
                "Ошибка",
                MSG_PLAYLIST_EXISTS
            )

    def rename_playlist(self):
        current_item = self.list_playlists.currentItem()
        if not current_item:
            return

        if current_item.text() == "Все треки":
            QMessageBox.warning(
                self,
                "Ошибка",
                "Нельзя переименовать плейлист 'Все треки'"
            )
            return

        new_name, ok = QInputDialog.getText(
            self,
            "Переименовать плейлист",
            "Введите новое название:",
            text=current_item.text()
        )

        if ok and new_name.strip():
            playlist_id = current_item.data(Qt.ItemDataRole.UserRole)

            if self.db.rename_playlist(playlist_id, new_name.strip()):
                current_item.setText(new_name.strip())
                QMessageBox.information(
                    self,
                    "Успех",
                    "Плейлист переименован"
                )
            else:
                QMessageBox.warning(
                    self,
                    "Ошибка",
                    MSG_PLAYLIST_EXISTS
                )

    def delete_playlist(self):
        current_item = self.list_playlists.currentItem()
        if not current_item:
            return

        if current_item.text() == "Все треки":
            QMessageBox.warning(
                self,
                "Ошибка",
                "Нельзя удалить плейлист 'Все треки'"
            )
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            MSG_CONFIRM_DELETE_PLAYLIST,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            playlist_id = current_item.data(Qt.ItemDataRole.UserRole)

            if self.db.delete_playlist(playlist_id):
                self.load_playlists()
                QMessageBox.information(
                    self,
                    "Успех",
                    "Плейлист удален"
                )


    def add_tracks_to_playlist(self):
        if not self.current_playlist_id:
            return

        all_tracks = self.db.get_all_tracks()

        if not all_tracks:
            QMessageBox.information(
                self,
                "Информация",
                "В библиотеке нет треков. Добавьте аудиофайлы в главном окне."
            )
            return

        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QPushButton, QHBoxLayout

        dialog = QDialog(self)
        dialog.setWindowTitle("Выберите треки")
        dialog.setMinimumSize(500, 400)

        layout = QVBoxLayout(dialog)

        track_list = QListWidget()
        track_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)

        for track in all_tracks:
            item = QListWidgetItem(f"{track['artist']} - {track['title']}")
            item.setData(Qt.ItemDataRole.UserRole, track['id'])
            track_list.addItem(item)

        layout.addWidget(track_list)

        button_layout = QHBoxLayout()
        btn_ok = QPushButton("Добавить")
        btn_cancel = QPushButton("Отмена")

        btn_ok.clicked.connect(dialog.accept)
        btn_cancel.clicked.connect(dialog.reject)

        button_layout.addStretch()
        button_layout.addWidget(btn_ok)
        button_layout.addWidget(btn_cancel)

        layout.addLayout(button_layout)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            selected_items = track_list.selectedItems()
            added_count = 0

            for item in selected_items:
                track_id = item.data(Qt.ItemDataRole.UserRole)
                if self.db.add_track_to_playlist(self.current_playlist_id, track_id):
                    added_count += 1

            self.load_playlist_tracks(self.current_playlist_id)

            if added_count > 0:
                QMessageBox.information(
                    self,
                    "Успех",
                    f"Добавлено треков: {added_count}"
                )

    def remove_tracks_from_playlist(self):
        if not self.current_playlist_id:
            return

        selected_items = self.list_playlist_tracks.selectedItems()

        if not selected_items:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Выберите треки для удаления"
            )
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Удалить {len(selected_items)} треков из плейлиста?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            removed_count = 0

            for item in selected_items:
                track_id = item.data(Qt.ItemDataRole.UserRole)
                if self.db.remove_track_from_playlist(self.current_playlist_id, track_id):
                    removed_count += 1

            self.load_playlist_tracks(self.current_playlist_id)

            QMessageBox.information(
                self,
                "Успех",
                f"Удалено треков: {removed_count}"
            )


    def show_playlist_context_menu(self, position):
        item = self.list_playlists.itemAt(position)
        if not item:
            return

        menu = QMenu(self)

        rename_action = QAction("Переименовать", self)
        rename_action.triggered.connect(self.rename_playlist)
        menu.addAction(rename_action)

        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self.delete_playlist)
        menu.addAction(delete_action)

        if item.text() == "Все треки":
            rename_action.setEnabled(False)
            delete_action.setEnabled(False)

        menu.exec(self.list_playlists.mapToGlobal(position))

    def show_track_context_menu(self, position):
        item = self.list_playlist_tracks.itemAt(position)
        if not item:
            return

        menu = QMenu(self)

        remove_action = QAction("Удалить из плейлиста", self)
        remove_action.triggered.connect(self.remove_tracks_from_playlist)
        menu.addAction(remove_action)

        menu.exec(self.list_playlist_tracks.mapToGlobal(position))
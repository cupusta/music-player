import sys
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("Music Player")
    app.setOrganizationName("MusicPlayer")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
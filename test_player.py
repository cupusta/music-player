import sys
import os
from PyQt6.QtWidgets import QApplication, QFileDialog

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from player import MusicPlayer
from audio_metadata import AudioMetadataExtractor


def test_metadata_extraction():
    print("=== ТЕСТ ИЗВЛЕЧЕНИЯ МЕТАДАННЫХ ===\n")

    app = QApplication(sys.argv)

    files, _ = QFileDialog.getOpenFileNames(
        None,
        "Выберите аудиофайлы для теста",
        "",
        "Audio Files (*.mp3 *.flac *.ogg *.m4a *.aac *.wav)"
    )

    if not files:
        print("Файлы не выбраны")
        return

    extractor = AudioMetadataExtractor()

    for file_path in files:
        print(f"\nФайл: {os.path.basename(file_path)}")
        print("-" * 50)

        # Извлекаем метаданные
        metadata = extractor.extract_metadata(file_path)
        print(f"Название: {metadata['title']}")
        print(f"Исполнитель: {metadata['artist']}")
        print(f"Альбом: {metadata['album']}")
        print(
            f"Длительность: {metadata['duration']} сек ({metadata['duration'] // 60}:{metadata['duration'] % 60:02d})")

        cover_path = extractor.extract_cover_art(file_path)
        if cover_path:
            print(f"Обложка сохранена: {cover_path}")
        else:
            print("Обложка не найдена")

    print("\n=== ТЕСТ ЗАВЕРШЕН ===")


def test_player():
    print("=== ТЕСТ МУЗЫКАЛЬНОГО ПЛЕЕРА ===\n")

    app = QApplication(sys.argv)

    files, _ = QFileDialog.getOpenFileNames(
        None,
        "Выберите аудиофайлы для воспроизведения",
        "",
        "Audio Files (*.mp3 *.flac *.ogg *.m4a *.aac *.wav)"
    )

    if not files:
        print("Файлы не выбраны")
        return

    player = MusicPlayer()

    def on_track_changed(track):
        print(f"\n♪ Сейчас играет: {track['artist']} - {track['title']}")

    def on_state_changed(state):
        states = {0: "Остановлен", 1: "Воспроизведение", 2: "Пауза"}
        print(f"Состояние: {states.get(state, 'Неизвестно')}")

    def on_position_changed(position):
        if position % 5000 < 100:
            duration = player.get_duration()
            pos_str = MusicPlayer.format_time(position)
            dur_str = MusicPlayer.format_time(duration)
            print(f"Позиция: {pos_str} / {dur_str}")

    player.track_changed.connect(on_track_changed)
    player.state_changed.connect(on_state_changed)
    player.position_changed.connect(on_position_changed)

    extractor = AudioMetadataExtractor()
    playlist = []

    for file_path in files:
        metadata = extractor.extract_metadata(file_path)
        metadata['file_path'] = file_path
        metadata['id'] = len(playlist) + 1
        playlist.append(metadata)

    print(f"\nЗагружено треков: {len(playlist)}")
    for i, track in enumerate(playlist, 1):
        print(f"{i}. {track['artist']} - {track['title']}")

    player.load_playlist(playlist)

    print("\n" + "=" * 50)
    print("УПРАВЛЕНИЕ:")
    print("  p - play/pause")
    print("  s - stop")
    print("  n - next track")
    print("  b - previous track")
    print("  + - volume up")
    print("  - - volume down")
    print("  q - quit")
    print("=" * 50 + "\n")

    player.play()

    import threading

    def input_handler():
        while True:
            try:
                cmd = input().strip().lower()

                if cmd == 'p':
                    player.play_pause()
                elif cmd == 's':
                    player.stop()
                elif cmd == 'n':
                    player.next_track()
                elif cmd == 'b':
                    player.previous_track()
                elif cmd == '+':
                    player.volume_up()
                    print(f"Громкость: {player.get_volume()}%")
                elif cmd == '-':
                    player.volume_down()
                    print(f"Громкость: {player.get_volume()}%")
                elif cmd == 'q':
                    print("Завершение работы...")
                    app.quit()
                    break

            except EOFError:
                break

    input_thread = threading.Thread(target=input_handler, daemon=True)
    input_thread.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    print("Выберите тест:")
    print("1 - Тест извлечения метаданных")
    print("2 - Тест плеера (интерактивный)")

    choice = input("\nВведите номер теста (1 или 2): ").strip()

    if choice == '1':
        test_metadata_extraction()
    elif choice == '2':
        test_player()
    else:
        print("Неверный выбор")
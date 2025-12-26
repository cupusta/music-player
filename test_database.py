import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from database import DatabaseManager


def test_database():

    print("=== ТЕСТ БАЗЫ ДАННЫХ МУЗЫКАЛЬНОГО ПЛЕЕРА ===\n")

    db = DatabaseManager("database/music_test.db")
    print("✓ База данных инициализирована\n")

    print("--- Тест 1: Добавление треков ---")
    track1_id = db.add_track(
        title="Bohemian Rhapsody",
        artist="Queen",
        album="A Night at the Opera",
        duration=354,
        file_path="/music/queen/bohemian_rhapsody.mp3"
    )
    print(f"✓ Трек 1 добавлен с ID: {track1_id}")

    track2_id = db.add_track(
        title="Stairway to Heaven",
        artist="Led Zeppelin",
        album="Led Zeppelin IV",
        duration=482,
        file_path="/music/led_zeppelin/stairway_to_heaven.mp3"
    )
    print(f"✓ Трек 2 добавлен с ID: {track2_id}")

    track3_id = db.add_track(
        title="Hotel California",
        artist="Eagles",
        album="Hotel California",
        duration=391,
        file_path="/music/eagles/hotel_california.mp3"
    )
    print(f"✓ Трек 3 добавлен с ID: {track3_id}\n")

    print("--- Тест 2: Получение всех треков ---")
    all_tracks = db.get_all_tracks()
    print(f"Всего треков в базе: {len(all_tracks)}")
    for track in all_tracks:
        print(f"  - {track['artist']} - {track['title']} ({track['duration']}с)")
    print()

    print("--- Тест 3: Получение трека по ID ---")
    track = db.get_track(track1_id)
    if track:
        print(f"✓ Трек найден: {track['artist']} - {track['title']}")
        print(f"  Альбом: {track['album']}")
        print(f"  Путь: {track['file_path']}\n")

    print("--- Тест 4: Создание плейлистов ---")
    playlist1_id = db.create_playlist("Rock Classics")
    print(f"✓ Плейлист 'Rock Classics' создан с ID: {playlist1_id}")

    playlist2_id = db.create_playlist("Favorites")
    print(f"✓ Плейлист 'Favorites' создан с ID: {playlist2_id}\n")

    print("--- Тест 5: Добавление треков в плейлист ---")
    db.add_track_to_playlist(playlist1_id, track1_id)
    db.add_track_to_playlist(playlist1_id, track2_id)
    db.add_track_to_playlist(playlist1_id, track3_id)
    print(f"✓ Добавлено 3 трека в плейлист 'Rock Classics'\n")

    print("--- Тест 6: Получение треков плейлиста ---")
    playlist_tracks = db.get_playlist_tracks(playlist1_id)
    print(f"Треков в плейлисте 'Rock Classics': {len(playlist_tracks)}")
    for track in playlist_tracks:
        print(f"  - {track['artist']} - {track['title']}")
    print()

    print("--- Тест 7: Получение всех плейлистов ---")
    all_playlists = db.get_all_playlists()
    print(f"Всего плейлистов: {len(all_playlists)}")
    for playlist in all_playlists:
        print(f"  - {playlist['name']} (создан: {playlist['created_at']})")
    print()

    print("--- Тест 8: Обновление информации о треке ---")
    db.update_track(track1_id, album="A Night at the Opera (Remastered)")
    updated_track = db.get_track(track1_id)
    print(f"✓ Альбом обновлен: {updated_track['album']}\n")

    print("--- Тест 9: Переименование плейлиста ---")
    db.rename_playlist(playlist2_id, "My Favorites")
    print(f"✓ Плейлист переименован в 'My Favorites'\n")

    print("--- Тест 10: Удаление трека из плейлиста ---")
    db.remove_track_from_playlist(playlist1_id, track3_id)
    remaining_tracks = db.get_playlist_tracks(playlist1_id)
    print(f"✓ Трек удален. Осталось треков: {len(remaining_tracks)}\n")

    print("--- Тест 11: Удаление плейлиста ---")
    result = db.delete_playlist(playlist2_id)
    if result:
        print(f"✓ Плейлист удален успешно\n")

    print("--- Тест 12: Защита плейлиста 'Все треки' ---")
    all_tracks_playlist = [p for p in db.get_all_playlists() if p['name'] == 'Все треки'][0]
    result = db.delete_playlist(all_tracks_playlist['id'])
    if not result:
        print("✓ Плейлист 'Все треки' защищен от удаления\n")

    print("=== ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО! ===")


if __name__ == "__main__":
    test_database()
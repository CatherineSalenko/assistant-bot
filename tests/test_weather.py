from assistant_bot.weather import (
    get_coordinates_from_cache,
    save_coordinates_to_cache
)


def test_coordinates_cache_save_and_get(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()

    save_coordinates_to_cache("Краков", 50.06, 19.94)

    assert get_coordinates_from_cache("Краков") == (50.06, 19.94)


def test_coordinates_cache_city_not_in_cache(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()

    save_coordinates_to_cache("Краков", 50.06, 19.94)

    assert get_coordinates_from_cache("Гданьск") is None


def test_coordinates_cache_no_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()

    assert get_coordinates_from_cache("Краков") is None

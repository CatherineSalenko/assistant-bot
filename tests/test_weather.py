import pytest
from assistant_bot.weather import (
    get_coordinates_from_cache,
    save_coordinates_to_cache
)


@pytest.fixture
def cache_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    return tmp_path

def test_coordinates_cache_save_and_get(cache_folder):
    save_coordinates_to_cache("Краков", 50.06, 19.94)
    assert get_coordinates_from_cache("Краков") == (50.06, 19.94)


def test_coordinates_cache_city_not_in_cache(cache_folder):
    save_coordinates_to_cache("Краков", 50.06, 19.94)
    assert get_coordinates_from_cache("Гданьск") is None


def test_coordinates_cache_no_file(cache_folder):
    assert get_coordinates_from_cache("Краков") is None

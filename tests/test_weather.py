import pytest
import httpx
from assistant_bot.errors import ErrorCode
from assistant_bot.weather import (
    get_coordinates_from_cache,
    save_coordinates_to_cache,
    request_json,
    get_coordinates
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


def test_request_json_success(monkeypatch):
    request = httpx.Request("GET", "https://example.com")
    def fake_get(*args, **kwargs):
        return httpx.Response(200, json={"results": []}, request=request)
    monkeypatch.setattr(httpx, "get", fake_get)

    assert request_json("https://example.com", {}) == {"results": []}


def test_request_json_outside_not_json(monkeypatch):
    request = httpx.Request("GET", "https://example.com")
    def fake_get(*args, **kwargs):
        return httpx.Response(200, content=b"not json", request=request)
    monkeypatch.setattr(httpx, "get", fake_get)

    assert request_json("https://example.com", {}) == ErrorCode.OUTSIDE_SERVICE_ERROR


def test_request_json_no_network(monkeypatch):
    def fake_get(*args, **kwargs):
        raise httpx.ConnectError("нет сети")
    monkeypatch.setattr(httpx, "get", fake_get)

    assert request_json("https://example.com", {}) == ErrorCode.NO_NETWORK


def test_request_json_outside_service_error(monkeypatch):
    request = httpx.Request("GET", "https://example.com")
    def fake_get(*args, **kwargs):
        return httpx.Response(500, request=request)
    monkeypatch.setattr(httpx, "get", fake_get)

    assert request_json("https://example.com", {}) == ErrorCode.OUTSIDE_SERVICE_ERROR


def test_get_coordinates_city_not_found(cache_folder, monkeypatch):
    request = httpx.Request("GET", "https://example.com")
    def fake_get(*args, **kwargs):
        return httpx.Response(200, json={"results": []}, request=request)
    monkeypatch.setattr(httpx, "get", fake_get)

    assert get_coordinates("Абырвалгск") == ErrorCode.CITY_NOT_FOUND


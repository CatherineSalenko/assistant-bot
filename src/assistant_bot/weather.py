import httpx
from datetime import date, datetime
import json
from assistant_bot.errors import ErrorCode


def request_json(url:str, params:dict) ->dict|ErrorCode:
    try:
        response = httpx.get(url=url, params=params, timeout=10)
        response.raise_for_status()
        request_result = response.json()
        return request_result
    except httpx.TransportError:
        return ErrorCode.NO_NETWORK
    except httpx.HTTPStatusError:
        return ErrorCode.OUTSIDE_SERVICE_ERROR
    except (json.JSONDecodeError,httpx.HTTPError):
        return ErrorCode.OUTSIDE_SERVICE_ERROR


def get_coordinates_from_cache(place:str) ->tuple[float, float]|None:
    try:
        with open("data/coordinates_cache.json", encoding="utf-8") as file:
            cache = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return None

    place_coordinates_cache = cache.get(place)
    if place_coordinates_cache is None:
        return None

    latitude = place_coordinates_cache["latitude"]
    longitude = place_coordinates_cache["longitude"]

    return latitude, longitude


def save_coordinates_to_cache(place:str, latitude:float, longitude:float) ->None:
    try:
        with open("data/coordinates_cache.json", encoding="utf-8") as file:
            cache = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        cache = {}

    cache[place] = {"latitude":latitude,
                    "longitude":longitude}

    with open("data/coordinates_cache.json", "w", encoding="utf-8") as file:
        json.dump(cache, file, ensure_ascii=False, indent=4)


def get_coordinates(city:str) ->tuple[float, float]|ErrorCode:
    coordinates_from_cache = get_coordinates_from_cache(city)
    if coordinates_from_cache is not None:
        return coordinates_from_cache

    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "ru"}
    request_result = request_json(url, params)

    if isinstance(request_result, ErrorCode):
        return request_result
    elif not request_result.get("results"):
        return ErrorCode.CITY_NOT_FOUND

    #ширина
    latitude = request_result["results"][0]["latitude"]
    #долгота
    longitude = request_result["results"][0]["longitude"]

    save_coordinates_to_cache(city, latitude, longitude)

    return latitude, longitude


def get_weather(latitude:float, longitude:float, forecast_days:int = 2 ) ->dict|ErrorCode:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude":latitude,
              "longitude":longitude,
              "current":"temperature_2m,weather_code",
              "daily":"weather_code,temperature_2m_max,temperature_2m_min",
              "forecast_days":forecast_days,
              "timezone":"auto"}
    request_result = request_json(url=url, params=params)

    if isinstance(request_result, ErrorCode):
        return request_result


    now_weather_from_request = request_result["current"]
    daily_weather_from_request = request_result["daily"]
    temperature_unit = request_result["current_units"]["temperature_2m"]

    now = {"weather_code":str(now_weather_from_request["weather_code"]),
           "temperature":now_weather_from_request["temperature_2m"]}

    daily_weather = []

    for i in range(len(daily_weather_from_request["time"])):
        daily_date = date.fromisoformat(daily_weather_from_request["time"][i])
        day_weather = {
            "date":daily_date,
            "weekday": daily_date.weekday(),
            "weather_code":str(daily_weather_from_request["weather_code"][i]),
            "temperature_max":daily_weather_from_request["temperature_2m_max"][i],
            "temperature_min":daily_weather_from_request["temperature_2m_min"][i]}
        daily_weather.append(day_weather)

    weather_data = {"temperature_unit":temperature_unit,
                    "now":now,
                    "daily_weather":daily_weather}

    return weather_data


def get_weather_from_cache(city:str) ->list[dict] | None:
    try:
        with open("data/weather_cache.json", encoding="utf-8") as file:
            cache = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return None

    city_cache = cache.get(city)
    if city_cache is None:
        return None

    new_list = []
    for day in city_cache["daily_weather"]:
        day["date"] = date.fromisoformat(day["date"])
        new_list.append(day)
    return new_list


def save_weather_to_cache(city:str, daily_weather:list[dict])->None:
    try:
        with open("data/weather_cache.json", encoding="utf-8") as file:
            cache = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        cache = {}

    new_list = []
    for day in daily_weather:
        copy = day.copy()
        copy["date"] = copy["date"].isoformat()
        new_list.append(copy)

    updated_date = datetime.now().strftime("%Y-%m-%d %H:%M")
    cache[city] = {
        "updated_at":updated_date,
        "daily_weather":new_list
    }

    with open("data/weather_cache.json", "w", encoding="utf-8") as file:
        json.dump(cache, file, ensure_ascii=False, indent=4)


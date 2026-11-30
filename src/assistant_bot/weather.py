import httpx
from datetime import date


def request_json(url:str, params:dict) ->dict:
    response = httpx.get(url=url, params=params)
    request_result = response.json()
    return request_result


def get_coordinates(city:str) ->tuple[float, float]|None:
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "ru"}
    request_result = request_json(url, params)
    #ширина
    latitude = request_result["results"][0]["latitude"]
    #долгота
    longitude = request_result["results"][0]["longitude"]

    return latitude, longitude


def get_weather(latitude:float, longitude:float, forecast_days:int = 2 ) ->dict|None:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude":latitude,
              "longitude":longitude,
              "current":"temperature_2m,weather_code",
              "daily":"weather_code,temperature_2m_max,temperature_2m_min",
              "forecast_days":forecast_days,
              "timezone":"auto"}
    request_result = request_json(url=url, params=params)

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
    return None


def save_weather_to_cache(sity:str):
    return 0

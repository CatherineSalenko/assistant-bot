from datetime import datetime, date
from assistant_bot.daytime import PartOfDay
from num2words import num2words as n2w
from assistant_bot.weather import (get_weather,
                                   get_weather_from_cache,
                                   save_weather_to_cache
                                   )
import json
import random
from assistant_bot.settings import ASSISTANT_NAME
from assistant_bot.entities import morph, days_file
from assistant_bot.errors import ErrorCode


with open("data/responses.json", encoding="utf-8") as file:
    responses_file = json.load(file)


with open("data/plural.json", encoding="utf-8") as file:
    plural_file = json.load(file)


with open("data/weather_codes.json", encoding="utf-8") as file:
    weather_codes_file = json.load(file)


# форма звучания слова в зависимости от числа
def get_plural_form(number: int, forms: list[str])-> str:
    number = abs(number)
    one, few, many = forms
    last_digit = number % 10

    if 11<= number <= 14:
        return_str =  many
    elif last_digit == 1:
        return_str =  one
    elif 2 <= last_digit <= 4:
        return_str =  few
    else:
        return_str =  many
    return return_str


def get_temperature_phras(temperature:float) ->str:
    current_temperature_full = round(temperature)
    current_temperature_word = n2w(current_temperature_full,lang='ru')

    degrees_phrases = get_plural_form(current_temperature_full, plural_file["degrees"])
    temperature_phras = f"{current_temperature_word} {degrees_phrases}"

    return temperature_phras


def get_weather_mistake_message(city:str, day_word:str) ->str:
    day_str = days_file["day_names"][day_word]
    city_str = get_city_prepositional(city)

    weather_mistake_phras = random.choice(responses_file["weather"]["mistakes"])
    weather_mistake_message = weather_mistake_phras.format(day=day_str,
                                                   city=city_str
                                                   ).strip()
    return weather_mistake_message


def get_message_greet(part: PartOfDay, user_name: str) -> str:
    default_phrases = responses_file["greeting"]["default"]

    if part == PartOfDay.MORNING:
        part_phrases = responses_file["greeting"]["morning"]
    elif part == PartOfDay.AFTERNOON:
        part_phrases = responses_file["greeting"]["afternoon"]
    elif part == PartOfDay.EVENING:
        part_phrases = responses_file["greeting"]["evening"]
    else:
        part_phrases = responses_file["greeting"]["night"]

    all_phrases = part_phrases + default_phrases
    greet_phras = random.choice(all_phrases)
    greet_message = greet_phras.format(user_name = user_name)

    return greet_message


def get_message_goodbye(part: PartOfDay, user_name: str) -> str:
    default_phrases = responses_file["goodbye"]["default"]

    if part == PartOfDay.MORNING or part == PartOfDay.AFTERNOON:
        part_phrases = responses_file["goodbye"]["afternoon"]
    elif part == PartOfDay.EVENING:
        part_phrases = responses_file["goodbye"]["evening"]
    else:
        part_phrases = responses_file["goodbye"]["night"]

    all_phrases = part_phrases + default_phrases
    goodbye_phras = random.choice(all_phrases)
    goodbye_message = goodbye_phras.format(user_name = user_name)
    return goodbye_message


def get_message_introduce(assistant_name: str) -> str:
    introduce_phras = random.choice(responses_file["introduce"])
    introduce_message = introduce_phras.format(assistant_name = ASSISTANT_NAME)
    return introduce_message


def get_message_call(user_name: str) ->str:
    call_phras = random.choice(responses_file["call"])
    call_message = call_phras.format(user_name = user_name)
    return call_message

#MISTAKES
def get_message_mistake(user_name:str) ->str:
    default_phrases = responses_file["mistakes"]["default"]
    all_phrases = default_phrases
    mistake_phrase = random.choice(all_phrases)
    mistake_message = mistake_phrase.format(user_name = user_name)
    return mistake_message


def get_message_not_internet() ->str:
    message_no_internet = random.choice(responses_file["mistakes"]["no_network"])
    return message_no_internet


def get_message_outside_service_error() ->str:
    message_outside_service_error = random.choice(responses_file["mistakes"]["outside_service_error"])
    return message_outside_service_error

#WEATHER
def get_weather_description(weather_code:str) ->str:
    descriptions = weather_codes_file.get(weather_code)

    if descriptions is None:
        return ""
    else:
        current_weather_description = random.choice(descriptions)
        return current_weather_description

# из now
def get_current_weather_from_request(current_wether: dict, city:str) ->str:

    temperature_str = get_temperature_phras(current_wether["temperature"])
    current_weather_description_str = get_weather_description(current_wether["weather_code"])
    city_str = get_city_prepositional(city)

    weather_phras = random.choice(responses_file["weather"]["now"])
    weather_message = weather_phras.format(city=city_str,
                                           description=current_weather_description_str,
                                           temperature=temperature_str
                                           ).strip()
    return weather_message

# из dict из daily либо из кэша
def get_day_weather_from_dict(daily_weather: list[dict], city:str, day_date:date, day_word:str) ->str:
    data_day_weather = None
    for day_weather in daily_weather:
        if day_weather["date"] == day_date:
            data_day_weather = day_weather
            break

    day_str = days_file["day_names"][day_word]
    city_str = get_city_prepositional(city)

    if data_day_weather is not None:
        description_str = get_weather_description(data_day_weather["weather_code"])
        temperature_min_str = get_temperature_phras(data_day_weather["temperature_min"])
        temperature_max_str = get_temperature_phras(data_day_weather["temperature_max"])

        weather_phras = random.choice(responses_file["weather"]["day"])
        weather_message = weather_phras.format(day=day_str,
                                               city=city_str,
                                               description=description_str,
                                               temperature_min=temperature_min_str,
                                               temperature_max=temperature_max_str
                                               ).strip()
    else:
        weather_message = get_weather_mistake_message(city, day_word)

    return weather_message


def get_message_weather(city:str, coordinates:tuple[float, float], day_date:date, day_word:str) ->str:
    latitude,longitude = coordinates
    weather_dict = get_weather(latitude, longitude, 7)
    # не удалось получить данные из интернета
    if isinstance(weather_dict, ErrorCode):
        # из кэша
        weather_from_cache = get_weather_from_cache(city)
        if weather_from_cache is None:
            weather_message = get_weather_mistake_message(city, day_word)
        else:
            weather_message = get_day_weather_from_dict(weather_from_cache, city, day_date, day_word)
    else:
        current_wether = weather_dict["now"]
        daily_weather = weather_dict["daily_weather"]

        save_weather_to_cache(city, daily_weather)

        # получили из интернета
        if day_date == date.today():
            weather_message = get_current_weather_from_request(current_wether, city)
        else:
            weather_message = get_day_weather_from_dict(daily_weather, city, day_date, day_word)

    return weather_message


#TIME
def get_time_word(now: datetime) ->dict:
    hours = now.hour
    time_hours_number_to_str = n2w(hours, lang='ru')
    time_hours_str = get_plural_form(hours, plural_file["hours"])
    hours_str = f"{time_hours_number_to_str} {time_hours_str}"

    minutes = now.minute
    if minutes == 0:
        minutes_str = ""
    else:
        time_minutes_number_to_str = n2w(minutes, lang='ru', gender="f")
        time_minutes_str = get_plural_form(minutes, plural_file["minutes"])
        minutes_str = f"{time_minutes_number_to_str} {time_minutes_str}"

    time = {"hours": hours_str, "minutes": minutes_str}
    return time


def get_message_time(now: datetime) -> str:
    time_dict = get_time_word(now)
    hours = time_dict["hours"]
    minutes = time_dict["minutes"]

    time_phrases = random.choice(responses_file["time"])
    time_message = time_phrases.format(hours = hours, minutes = minutes).strip()
    return time_message

#CITY
def get_city_prepositional(city:str) ->str:
    parsed_city = morph.parse(city)[0]
    city_prepositional = parsed_city.inflect({"loct"})

    if city_prepositional is None:
        return city

    return city_prepositional.word.capitalize()


def get_message_city_not_found() ->str:
    message_city_not_found = random.choice(responses_file["mistakes"]["city_not_found"])
    return message_city_not_found

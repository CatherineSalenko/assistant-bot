from datetime import datetime, date
from assistant_bot.phrases import (
    get_message_goodbye,
    get_message_greet,
    get_message_call,
    get_message_mistake,
    get_message_time,
    get_message_city_not_found,
    get_message_weather,
    get_message_not_internet,
    get_message_outside_service_error
    )
from enum import Enum
from assistant_bot.daytime import get_part_of_day
from assistant_bot.settings import ASSISTANT_NAME, USER_NAME
from assistant_bot.intents import recognize_command, data
from assistant_bot.weather import get_coordinates
from assistant_bot.settings import CURRENT_CITY
from assistant_bot.entities import extract_city, extract_day
from assistant_bot.errors import ErrorCode
GREETING_WORDS = sorted(data["greeting"], key=len, reverse=True)


class AssistantStatus(Enum):
    ACTIVE = "active"
    WAITING = "waiting"
    EXIT = "exit"
    SLEEP = "sleep"


def handle_greeting() -> str:
    part_of_day = get_part_of_day(datetime.now())
    greeting_message = get_message_greet(part_of_day, USER_NAME)
    return greeting_message


def handle_exit() -> str:
    part_of_day = get_part_of_day(datetime.now())
    goodbye_message = get_message_goodbye(part_of_day, USER_NAME)
    return goodbye_message


def handle_time() -> str:
    time_message = get_message_time(datetime.now())
    return time_message


def handle_mistake() -> str:
    mistake_message = get_message_mistake(USER_NAME)
    return mistake_message


def handle_call() ->str:
    call_message = get_message_call(USER_NAME)
    return call_message


def handle_weather(command_text:str) ->str:
    city = extract_city(command_text)
    if city is None:
        city = CURRENT_CITY

    day = extract_day(command_text)
    if day is None:
        day_date = date.today()
        day_word = "сегодня"
    else:
        day_date, day_word = day

    coordinates = get_coordinates(city=city)

    if coordinates == ErrorCode.NO_NETWORK:
        return get_message_not_internet()
    elif coordinates == ErrorCode.CITY_NOT_FOUND:
        return get_message_city_not_found()
    elif coordinates == ErrorCode.OUTSIDE_SERVICE_ERROR:
        return get_message_outside_service_error()
    else:
        weather_message = get_message_weather(city, coordinates, day_date, day_word)
        return weather_message


# команды
def handle(status: AssistantStatus, command_text: str) -> tuple[AssistantStatus, list[str]]:
    responses = []

    if ASSISTANT_NAME.lower() in command_text:
        command_text = command_text.replace(ASSISTANT_NAME.lower(), "").strip()


    for word in GREETING_WORDS:
        if word in command_text:
            command_text = command_text.replace(word, "").strip()
            responses.append(handle_greeting())
            break

    if not command_text:
        if not responses:
            responses.append(handle_call())
        status = AssistantStatus.WAITING
        return status, responses

    command_name, probability = recognize_command(command_text)

    if probability < 0.5:
        responses.append(handle_mistake())
        status = AssistantStatus.WAITING
    else:
        if command_name == "time":
            responses.append(handle_time())
            status = AssistantStatus.WAITING

        elif command_name == "greeting":
            responses.append(handle_greeting())
            status = AssistantStatus.WAITING

        elif command_name == "weather":
            responses.append(handle_weather(command_text))
            status = AssistantStatus.WAITING

        elif command_name == "exit":
            responses.append(handle_exit())
            status = AssistantStatus.EXIT

        else:
            responses.append(handle_mistake())
            status = AssistantStatus.WAITING

    return status, responses


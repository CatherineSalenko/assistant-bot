import pymorphy3
import json
from datetime import  date, timedelta

morph = pymorphy3.MorphAnalyzer()


with open("data/days.json", encoding="utf-8") as file:
    days_file = json.load(file)


def extract_day(text:str) ->tuple[date, str]|None:
    phrase =  text.split()
    for word in phrase:
        normal = morph.parse(word)[0].normal_form
        if normal in days_file["relative"]:
            day_number_phrase = days_file["relative"][normal]
            day_date = date.today() + timedelta(days=day_number_phrase)
            return day_date, normal
        elif normal in days_file["weekdays"]:
            day_number = days_file["weekdays"][normal]
            days_until = (day_number - date.today().weekday()) % 7
            day_date = date.today() + timedelta(days=days_until)
            return day_date, normal
    return None



def extract_city(text:str) ->str|None:
    phrase =  text.split()
    for word in phrase:
        parsed = morph.parse(word)[0]
        if "Geox" in parsed.tag:
            return parsed.normal_form.capitalize()
    return None

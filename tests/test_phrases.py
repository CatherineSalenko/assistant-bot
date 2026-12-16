from assistant_bot.phrases import (
    get_plural_form,
    get_city_prepositional

)

DEGREES = ["градус", "градуса", "градусов"]


def test_get_plural_form():
    assert get_plural_form(1, DEGREES) == "градус"
    assert get_plural_form(3, DEGREES) == "градуса"
    assert get_plural_form(5, DEGREES) == "градусов"
    assert get_plural_form(12, DEGREES) == "градусов"
    assert get_plural_form(21, DEGREES) == "градус"
    assert get_plural_form(-2, DEGREES) == "градуса"
    assert get_plural_form(111, DEGREES) == "градусов"


def test_get_city_prepositional():
    assert get_city_prepositional("Минск") == "Минске"
    assert get_city_prepositional("Краков") == "Кракове"
    assert get_city_prepositional("Абырвалгск") == "Абырвалгске"

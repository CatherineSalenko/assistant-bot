import pytest
from assistant_bot.phrases import (
    get_plural_form,
    get_city_prepositional
)


DEGREES = ["градус", "градуса", "градусов"]


@pytest.mark.parametrize("number, forms, expected",[
    (1, DEGREES, "градус"),
    (3, DEGREES, "градуса"),
    (5, DEGREES, "градусов"),
    (12, DEGREES, "градусов"),
    (21, DEGREES, "градус"),
    (-2, DEGREES, "градуса"),
    (111, DEGREES, "градусов")
])
def test_get_plural_form(number, forms, expected):
    assert get_plural_form(number, forms) == expected


@pytest.mark.parametrize("city, expected",[
    ("Минск", "Минске"),
    ("Краков", "Кракове"),
    ("Абырвалгск", "Абырвалгске")
])
def test_get_city_prepositional(city, expected):
    assert get_city_prepositional(city) == expected

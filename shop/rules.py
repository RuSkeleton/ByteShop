import re

CATALOG = {
    "nova": ("Nova 75", "Клавиатура", 8900),
    "arc": ("Arc Mini", "Мышь", 3900),
    "pulse": ("Pulse Pro", "Наушники", 6500),
    "core": ("Core 2 ТБ", "Накопитель", 11900),
    "volt": ("Volt 850", "Блок питания", 9700),
    "frost": ("Frost Duo", "Охлаждение", 5400),
}


def email(value):
    value = value.strip().lower()
    return (
        value
        if len(value) <= 254 and re.fullmatch(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+", value)
        else ""
    )


def valid_password(value):
    return 8 <= len(value) <= 128 and bool(value.strip())


def search(term):
    return {
        sku: item
        for sku, item in CATALOG.items()
        if term.strip().casefold() in " ".join(item[:2]).casefold()
    }


def quantity(value):
    return int(value) if re.fullmatch(r"[0-9]", value) else None


def money(value):
    return f"{value:,} ₽".replace(",", " ")


def total(cart):
    return sum(CATALOG[sku][2] * count for sku, count in cart.items())


def valid_address(value):
    return 5 <= len(value.strip()) <= 120

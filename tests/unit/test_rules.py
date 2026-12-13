import pytest

from shop import rules as r


@pytest.mark.parametrize(
    "text,expected",
    [
        (" A@B.CO ", "a@b.co"),
        ("a+x@b.c.d", "a+x@b.c.d"),
        ("", ""),
        ("x", ""),
        ("@x.ru", ""),
        ("x@y", ""),
        ("x@@y.ru", ""),
        ("x y@z.ru", ""),
        ("x@.ru", ""),
        ("x" * 250 + "@x.ru", ""),
    ],
)
def test_email(text, expected):
    assert r.email(text) == expected


@pytest.mark.parametrize(
    "text,ok",
    [
        ("", False),
        ("x" * 7, False),
        ("x" * 8, True),
        ("x" * 128, True),
        ("x" * 129, False),
        (" " * 9, False),
    ],
)
def test_password(text, ok):
    assert r.valid_password(text) == ok


@pytest.mark.parametrize(
    "text,expected",
    [
        ("", 6),
        (" ", 6),
        (" NOVA ", 1),
        ("нет", 0),
        ("МЫШЬ", 1),
        ("pro", 1),
        ("2 ТБ", 1),
    ],
)
def test_search(text, expected):
    assert len(r.search(text)) == expected


@pytest.mark.parametrize(
    "text,value",
    [
        ("0", 0),
        ("9", 9),
        ("1", 1),
        ("-1", None),
        ("10", None),
        ("1.2", None),
        ("", None),
        ("abc", None),
    ],
)
def test_quantity(text, value):
    assert r.quantity(text) == value


@pytest.mark.parametrize(
    "cart,expected",
    [({}, 0), ({"nova": 1}, 8900), ({"arc": 2}, 7800), ({"nova": 2, "arc": 1}, 21700)],
)
def test_total(cart, expected):
    assert r.total(cart) == expected


@pytest.mark.parametrize(
    "n,text", [(0, "0 ₽"), (8900, "8 900 ₽"), (1000000, "1 000 000 ₽")]
)
def test_money(n, text):
    assert r.money(n) == text


@pytest.mark.parametrize(
    "text,ok",
    [(" 1234 ", False), ("12345", True), ("x" * 120, True), ("x" * 121, False)],
)
def test_address(text, ok):
    assert r.valid_address(text) == ok

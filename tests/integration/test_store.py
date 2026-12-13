import os

import pytest

USER = {"email": "one@example.test", "password": "test-user-1"}


def post(c, path, **data):
    c.get("/")
    with c.session_transaction() as s:
        data["csrf"] = s["csrf"]
    return c.post(path, data=data, follow_redirects=True).text


@pytest.fixture
def c(app):
    return app.test_client()


@pytest.fixture
def buyer(c):
    post(c, "/register", **USER)
    post(c, "/login", **USER)
    return c


def test_filter(c):
    page = c.get("/?q=nova").text
    assert "Nova 75" in page and "Arc Mini" not in page
    if os.getenv("DEMO") == "demo/integration":
        assert "Arc Mini" in page


def test_signup(c):
    assert "Аккаунт создан" in post(c, "/register", **USER)


def test_invalid(c):
    assert "Проверьте" in post(c, "/register", email="x", password="short")


def test_duplicate(buyer):
    assert "уже зарегистрирована" in post(buyer, "/register", **USER)


def test_wrong_password(c):
    post(c, "/register", **USER)
    assert "Неверная" in post(c, "/login", email=USER["email"], password="bad")


def test_logout(buyer):
    assert buyer.get("/cart").status_code == 200
    post(buyer, "/logout")
    assert buyer.get("/cart").location == "/login"


def test_add(buyer):
    post(buyer, "/cart/nova")
    assert "17 800 ₽" in post(buyer, "/cart/nova")


def test_remove(buyer):
    post(buyer, "/cart/arc")
    assert "Корзина пуста" in post(buyer, "/cart/arc", quantity="0")


def test_limit(buyer):
    assert "до 9" in post(buyer, "/cart/nova", quantity="10")


def test_address(buyer):
    post(buyer, "/cart/arc")
    assert "Проверьте корзину" in post(buyer, "/checkout", address="a")


def test_order(buyer):
    post(buyer, "/cart/arc")
    assert "Заказ оформлен" in post(buyer, "/checkout", address="Город, дом 1")
    assert "Город, дом 1" in buyer.get("/orders/1").text
    assert "Корзина пуста" in buyer.get("/cart").text


def test_private_order(app, buyer):
    post(buyer, "/cart/arc")
    post(buyer, "/checkout", address="Город, дом 1")
    second = app.test_client()
    other = dict(USER, email="two@example.test")
    post(second, "/register", **other)
    post(second, "/login", **other)
    assert second.get("/orders/1").status_code == 404


def test_session_form(c):
    assert c.post("/register", data=USER).status_code == 400


def test_guest(c):
    assert c.get("/cart").location == "/login"

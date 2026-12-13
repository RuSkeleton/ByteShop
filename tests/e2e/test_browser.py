import os
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from .pages import Account, Cart, Catalog


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
        yield browser
        browser.close()


@pytest.fixture
def page(app, browser, request):
    out = Path("reports")
    out.mkdir(exist_ok=True)
    server = make_server("127.0.0.1", 0, app, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    p = browser.new_page(
        base_url=f"http://127.0.0.1:{server.server_port}",
        viewport={"width": 1280, "height": 980},
    )
    try:
        yield p
    finally:
        p.screenshot(path=out / (request.node.name + ".png"), full_page=True)
        p.close()
        server.shutdown()
        thread.join()
        server.server_close()


@pytest.fixture
def buyer(page):
    account = Account(page)
    account.submit(True)
    account.submit()
    expect(page.get_by_role("button", name="Выйти")).to_be_visible()
    return page


def test_register(page):
    Account(page).submit(True)
    expect(page.get_by_role("status")).to_have_text("Аккаунт создан")


def test_duplicate(page):
    account = Account(page)
    account.submit(True)
    account.submit(True)
    expect(page.get_by_role("status")).to_have_text("Такая почта уже зарегистрирована")


def test_login(buyer):
    expect(buyer.locator("h1")).to_have_text("Каталог")
    expect(buyer.locator("article")).to_have_count(6)


def test_search(buyer):
    Catalog(buyer).search("NoVa")
    expect(buyer.locator("article")).to_have_count(1)
    expect(buyer.locator("h2")).to_have_text(
        "Arc Mini" if os.getenv("DEMO") == "demo/e2e" else "Nova 75"
    )


def test_add(buyer):
    Catalog(buyer).add("Nova 75")
    expect(buyer.locator("h2")).to_have_text("Итого 8 900 ₽")
    expect(buyer.get_by_label("Количество")).to_have_value("1")


def test_cart(buyer):
    Catalog(buyer).add("Arc Mini")
    Cart(buyer).update(3)
    expect(buyer.locator("h2")).to_have_text("Итого 11 700 ₽")


def test_checkout(buyer):
    Catalog(buyer).add("Nova 75")
    Cart(buyer).checkout("Тестовая, дом 1")
    expect(buyer.locator("h1")).to_have_text("Заказ №1")
    expect(buyer.get_by_text("Nova 75 × 1")).to_be_visible()
    expect(buyer.get_by_text("Корзина · 0")).to_be_visible()


def test_logout(buyer):
    Account(buyer).logout()
    buyer.goto("/cart")
    expect(buyer.locator("h1")).to_have_text("Вход")

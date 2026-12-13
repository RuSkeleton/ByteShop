class Screen:
    def __init__(self, page):
        self.page = page

    def click(self, name):
        self.page.get_by_role("button", name=name, exact=True).click()


class Account(Screen):
    def submit(self, register=False):
        self.page.goto("/register" if register else "/login")
        self.page.get_by_label("Почта").fill("buyer@example.test")
        self.page.get_by_label("Пароль").fill("test-password")
        self.click("Создать аккаунт" if register else "Войти")

    def logout(self):
        self.click("Выйти")


class Catalog(Screen):
    def search(self, term):
        self.page.get_by_role("searchbox").fill(term)
        self.click("Найти")

    def add(self, name):
        self.page.locator("article").filter(has_text=name).get_by_role("button").click()


class Cart(Screen):
    def update(self, count):
        self.page.get_by_label("Количество").fill(str(count))
        self.click("Обновить")

    def checkout(self, address):
        self.page.get_by_label("Адрес доставки").fill(address)
        self.click("Оформить заказ")

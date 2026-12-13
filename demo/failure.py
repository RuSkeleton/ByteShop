from shop.rules import money


def test_forced_failure():
    assert money(12500) == "0 ₽"  # Заведомо неверное ожидание для демонстрации.

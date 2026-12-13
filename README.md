# ByteShop

[![CI](https://github.com/RuSkeleton/ByteShop/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/RuSkeleton/ByteShop/actions/workflows/ci.yml?query=branch%3Amain)

Учебный магазин комплектующих на Flask и SQLite. В каталоге шесть товаров. Можно создать аккаунт, найти товар, изменить количество в корзине и оформить тестовый заказ. Магазин не принимает платежи. Для проверки используйте вымышленные данные.

**[Лабораторная № 3 — отчёт, скриншоты и контрольные вопросы](docs/REPORT.md)**

![Каталог ByteShop](docs/test_login.png)

## Запуск

Нужен Python 3.12. Из корня проекта в PowerShell выполните

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r dev.txt
python -m playwright install chromium
python -m flask --app shop run
```

Открыть [магазин](http://127.0.0.1:5000). База создаётся в `instance/store.sqlite`. При перезапуске меняется ключ сессии, потребуется войти заново. Корзина хранится в сессии, заказы — в SQLite.

## Тесты

В активированном окружении выполните команды ниже. Запускать Flask отдельно для тестов не нужно. Каждый тест получает временную базу.

```sh
ruff check .
python -m pytest tests/unit --cov=shop.rules --cov-fail-under=80
python -m pytest tests/integration --cov=shop --cov-fail-under=80
python -m pytest tests/e2e
bandit -r shop -lll
pip-audit -r requirements.txt
```

Снимки браузерных тестов сохраняются в `reports/`. В [GitHub Actions](https://github.com/RuSkeleton/ByteShop/actions) отчёты доступны в Artifacts конкретного запуска. Архив release-candidate содержит приложение и контрольную сумму. Автоматической публикации сайта нет.

Для демонстрации блокировок используются ветки `demo/unit`, `demo/coverage`, `demo/security`, `demo/integration` и `demo/e2e`. В них [workflow](.github/workflows/ci.yml) выбирает учебный сценарий по имени ветки. В обычном запуске эти ошибки выключены.

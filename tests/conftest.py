import pytest

from shop import create_app


@pytest.fixture
def app(tmp_path):
    app = create_app(tmp_path / "test.db")
    app.testing = True
    return app

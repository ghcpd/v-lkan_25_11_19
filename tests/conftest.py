import pytest

from event_manager import create_app
from event_manager.db import get_db, init_db, seed_events


@pytest.fixture
def app(tmp_path):
    db_path = tmp_path / "test.sqlite"
    app = create_app({"TESTING": True, "DATABASE": db_path})
    with app.app_context():
        init_db()
        seed_events(get_db(), force=True)
    yield app


@pytest.fixture
def client(app):
    return app.test_client()

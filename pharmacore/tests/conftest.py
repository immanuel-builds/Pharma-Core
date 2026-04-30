"""Pytest fixtures for Pharmacore contract tests."""

import pytest

from pharmacore.app import create_app
from pharmacore.app.core.extensions import cache, db
from pharmacore.config import DevConfig
from pharmacore.scripts.seed_data import seed


class TestConfig(DevConfig):
    """In-memory test configuration."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CACHE_TYPE = "SimpleCache"


@pytest.fixture()
def app():
    """Create a seeded test app."""
    app = create_app(TestConfig)
    with app.app_context():
        seed()
        cache.clear()
        yield app
        db.session.remove()
        db.drop_all()
        cache.clear()


@pytest.fixture()
def client(app):
    """Return a Flask test client."""
    return app.test_client()


def assert_contract(response: dict) -> None:
    """Assert that a service response follows the mandatory contract."""
    assert "status" in response
    assert "data" in response
    assert "meta" in response
    assert "source" in response["meta"]
    assert "confidence" in response["meta"]
    assert "data_note" in response["meta"]


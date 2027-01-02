"""API tests use a separate database, which is emptied before every test."""

import os
import sys
from datetime import date
from pathlib import Path

import psycopg
import pytest
from dotenv import load_dotenv
from psycopg.conninfo import conninfo_to_dict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from afterglow import create_app  # noqa: E402


PASSWORD = "correct horse battery staple"


class Clock:
    """Tests set `clock.today` instead of changing the computer's clock."""

    today = date(2027, 3, 1)


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def app(clock):
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.fail("Set TEST_DATABASE_URL in .env to run the API tests.")
    if not conninfo_to_dict(url).get("dbname", "").endswith("_test"):
        pytest.fail("TEST_DATABASE_URL must name a database ending in _test, because tests empty it.")
    app = create_app(url, ["localhost"], PASSWORD, today=lambda: clock.today)
    with psycopg.connect(url) as conn:
        conn.execute("TRUNCATE resolutions, checkins")
    return app


@pytest.fixture
def stranger(app):
    """A browser that has not logged in."""
    return app.test_client()


@pytest.fixture
def client(app):
    client = app.test_client()
    assert client.post("/api/login", json={"password": PASSWORD}).status_code == 204
    return client

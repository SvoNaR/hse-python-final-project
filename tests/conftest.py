import os

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["REDIS_URL"] = "redis://127.0.0.1:6399/0"

from app.main import app  # noqa: E402
from app.services.auth_service import ACTIVE_SESSIONS  # noqa: E402


@pytest.fixture(autouse=True)
def clear_sessions():
    ACTIVE_SESSIONS.clear()
    yield
    ACTIVE_SESSIONS.clear()


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    client.post(
        "/auth/register/",
        json={"username": "tester", "password": "secret", "first_name": "Гри"},
    )
    r = client.post(
        "/auth/login/", json={"username": "tester", "password": "secret"}
    )
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
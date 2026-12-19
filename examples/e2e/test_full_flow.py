"""Сквозной сценарий: регистрация -> дневник -> риск неуспеваемости."""

import os

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from app.main import app  # noqa: E402


def test_e2e_gradebook_flow():
    with TestClient(app) as client:
        reg = client.post(
            "/auth/register/",
            json={
                "username": "e2e_user",
                "password": "longpass",
                "last_name": "Смирнов",
            },
        )
        assert reg.status_code == 201

        login = client.post(
            "/auth/login/",
            json={"username": "e2e_user", "password": "longpass"},
        )
        token = login.json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}

        fac = client.get("/diary/faculties/", headers=h)
        assert fac.status_code == 200

        risk = client.get("/diary/analytics/at-risk/?faculty=РЭФ", headers=h)
        assert risk.status_code == 200
        assert len(risk.json()) >= 1
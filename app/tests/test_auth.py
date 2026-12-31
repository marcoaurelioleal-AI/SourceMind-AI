from collections.abc import Generator
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db, get_settings
from app.core.config import Settings
from app.core.security import create_access_token, decode_access_token
from app.db.base import Base
from app.main import app
from app.models.user import User


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    User.__table__.create(engine)
    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        expire_on_commit=False,
    )

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    def override_get_settings() -> Settings:
        return Settings(secret_key="test_secret_key", llm_provider="mock")

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = override_get_settings

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    User.__table__.drop(engine)


def test_register_login_and_get_current_user(client: TestClient) -> None:
    register_response = client.post(
        "/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@sourcemind.ai",
            "password": "strongpass123",
            "role": "analyst",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["email"] == "ada@sourcemind.ai"
    assert "hashed_password" not in register_response.json()

    login_response = client.post(
        "/auth/login",
        json={"email": "ada@sourcemind.ai", "password": "strongpass123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "ada@sourcemind.ai"


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    payload = {
        "name": "Grace Hopper",
        "email": "grace@sourcemind.ai",
        "password": "strongpass123",
    }

    assert client.post("/auth/register", json=payload).status_code == 201
    duplicate_response = client.post("/auth/register", json=payload)

    assert duplicate_response.status_code == 409


def test_login_rejects_invalid_password(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "name": "Alan Turing",
            "email": "alan@sourcemind.ai",
            "password": "strongpass123",
        },
    )

    response = client.post(
        "/auth/login",
        json={"email": "alan@sourcemind.ai", "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_access_token_lifecycle() -> None:
    settings = Settings(secret_key="test-only-secret-for-token-lifecycle", llm_provider="mock")
    token = create_access_token("42", settings)
    assert decode_access_token(token, settings)["sub"] == "42"
    expired = create_access_token("42", settings, expires_delta=timedelta(minutes=-1))
    with pytest.raises(ValueError, match="Invalid authentication token"):
        decode_access_token(expired, settings)
    with pytest.raises(ValueError, match="Invalid authentication token"):
        decode_access_token("invalid", settings)

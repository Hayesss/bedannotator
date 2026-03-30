from __future__ import annotations

import hashlib
import os
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


os.environ.setdefault("BED_ANNOTATOR_SESSION_SECRET", "test-session-secret")

from app.db import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.file import StoredFile  # noqa: E402
from app.models.user import User  # noqa: E402


def _hash_password(password: str) -> str:
    salt = b"test-salt-123456"
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


@pytest.fixture
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    database_path = tmp_path / "test_auth.db"
    engine = create_engine(f"sqlite:///{database_path.as_posix()}", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def active_user(db_session: Session) -> User:
    user = User(username="alice", password_hash=_hash_password("secret123"), is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def inactive_user(db_session: Session) -> User:
    user = User(username="bob", password_hash=_hash_password("secret123"), is_active=False)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def corrupted_hash_user(db_session: Session) -> User:
    user = User(username="eve", password_hash="scrypt$not-hex$same-here", is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def authenticated_client(client: TestClient, active_user: User) -> TestClient:
    response = client.post(
        "/api/auth/login",
        json={"username": active_user.username, "password": "secret123"},
    )

    assert response.status_code == 200
    return client


@pytest.fixture
def file_records(db_session: Session) -> list[StoredFile]:
    return list(db_session.query(StoredFile).all())

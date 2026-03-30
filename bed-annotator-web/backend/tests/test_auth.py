from fastapi.testclient import TestClient


def test_login_sets_session_cookie(client: TestClient, active_user) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": active_user.username, "password": "secret123"},
    )

    assert response.status_code == 200
    assert "set-cookie" in response.headers
    assert response.json()["username"] == active_user.username


def test_login_rejects_wrong_password(client: TestClient, active_user) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": active_user.username, "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_login_rejects_inactive_user(client: TestClient, inactive_user) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": inactive_user.username, "password": "secret123"},
    )

    assert response.status_code == 401


def test_login_rejects_corrupted_password_hash(client: TestClient, corrupted_hash_user) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": corrupted_hash_user.username, "password": "secret123"},
    )

    assert response.status_code == 401


def test_me_requires_login(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_me_returns_current_user_after_login(client: TestClient, active_user) -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"username": active_user.username, "password": "secret123"},
    )

    assert login_response.status_code == 200

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json()["username"] == active_user.username


def test_logout_clears_session(client: TestClient, active_user) -> None:
    client.post(
        "/api/auth/login",
        json={"username": active_user.username, "password": "secret123"},
    )

    logout_response = client.post("/api/auth/logout")
    me_response = client.get("/api/auth/me")

    assert logout_response.status_code == 200
    assert "set-cookie" in logout_response.headers
    assert me_response.status_code == 401


def test_resolve_session_secret_requires_explicit_configuration(monkeypatch) -> None:
    from app.config import resolve_session_secret

    monkeypatch.delenv("BED_ANNOTATOR_SESSION_SECRET", raising=False)

    try:
        resolve_session_secret()
    except RuntimeError as exc:
        assert "BED_ANNOTATOR_SESSION_SECRET" in str(exc)
    else:
        raise AssertionError("resolve_session_secret() 应在缺少配置时失败")

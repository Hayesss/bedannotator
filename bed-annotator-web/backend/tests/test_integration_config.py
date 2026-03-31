from fastapi.testclient import TestClient

from app.main import create_app


def test_cors_preflight_allows_frontend_origin() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.options(
            "/api/auth/login",
            headers={
                "Origin": "http://127.0.0.1:5173",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert response.headers["access-control-allow-credentials"] == "true"


def test_root_serves_frontend_index_in_production_mode(tmp_path) -> None:
    frontend_dist = tmp_path / "dist"
    frontend_dist.mkdir()
    index_path = frontend_dist / "index.html"
    index_path.write_text("<!doctype html><html><body>frontend shell</body></html>", encoding="utf-8")

    app = create_app(frontend_dist=frontend_dist)
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "frontend shell" in response.text


def test_frontend_route_falls_back_to_index_in_production_mode(tmp_path) -> None:
    frontend_dist = tmp_path / "dist"
    frontend_dist.mkdir()
    index_path = frontend_dist / "index.html"
    index_path.write_text("<!doctype html><html><body>frontend shell</body></html>", encoding="utf-8")

    app = create_app(frontend_dist=frontend_dist)
    with TestClient(app) as client:
        response = client.get("/jobs/123")

    assert response.status_code == 200
    assert "frontend shell" in response.text


def test_frontend_asset_is_served_directly_in_production_mode(tmp_path) -> None:
    frontend_dist = tmp_path / "dist"
    assets_dir = frontend_dist / "assets"
    assets_dir.mkdir(parents=True)
    index_path = frontend_dist / "index.html"
    index_path.write_text("<!doctype html><html><body>frontend shell</body></html>", encoding="utf-8")
    asset_path = assets_dir / "app.js"
    asset_path.write_text("console.log('asset');", encoding="utf-8")

    app = create_app(frontend_dist=frontend_dist)
    with TestClient(app) as client:
        response = client.get("/assets/app.js")

    assert response.status_code == 200
    assert "console.log('asset');" in response.text


def test_unknown_api_route_keeps_backend_404_in_production_mode(tmp_path) -> None:
    frontend_dist = tmp_path / "dist"
    frontend_dist.mkdir()
    index_path = frontend_dist / "index.html"
    index_path.write_text("<!doctype html><html><body>frontend shell</body></html>", encoding="utf-8")

    app = create_app(frontend_dist=frontend_dist)
    with TestClient(app) as client:
        response = client.get("/api/not-found")

    assert response.status_code == 404

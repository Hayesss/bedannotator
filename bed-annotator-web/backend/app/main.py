from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware
import uvicorn

from app.api.annotation_references import router as annotation_references_router
from app.api.auth import router as auth_router
from app.api.files import router as files_router
from app.api.jobs import router as jobs_router
from app.config import PROJECT_ROOT, settings


FRONTEND_DIST_DIR = PROJECT_ROOT.parent / "frontend" / "dist"
BACKEND_RESERVED_PATHS = ("api/", "docs", "redoc", "openapi.json")


def create_app(frontend_dist: Path | None = None) -> FastAPI:
    app = FastAPI(title="BED Annotator Web API")
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.session_secret,
        session_cookie=settings.session_cookie_name,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(annotation_references_router)
    app.include_router(auth_router)
    app.include_router(files_router)
    app.include_router(jobs_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    if frontend_dist is not None:
        _attach_frontend_routes(app, frontend_dist)

    return app


app = create_app()


def _attach_frontend_routes(app: FastAPI, frontend_dist: Path) -> None:
    frontend_root = frontend_dist.resolve()
    index_path = frontend_root / "index.html"
    if not index_path.is_file():
        raise RuntimeError(f"Frontend build output is missing: {index_path}")

    @app.get("/", include_in_schema=False)
    def frontend_index() -> FileResponse:
        return FileResponse(index_path)

    @app.get("/{full_path:path}", include_in_schema=False)
    def frontend_path(full_path: str) -> FileResponse:
        if full_path.startswith(BACKEND_RESERVED_PATHS[0]) or full_path in BACKEND_RESERVED_PATHS[1:]:
            raise HTTPException(status_code=404, detail="Not Found")

        requested_path = (frontend_root / full_path).resolve()
        if requested_path.is_relative_to(frontend_root) and requested_path.is_file():
            return FileResponse(requested_path)
        return FileResponse(index_path)


def main() -> None:
    uvicorn.run(app, host="0.0.0.0", port=8000)


def create_production_app() -> FastAPI:
    return create_app(frontend_dist=FRONTEND_DIST_DIR)


if __name__ == "__main__":
    main()

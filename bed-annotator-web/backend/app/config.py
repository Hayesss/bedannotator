from dataclasses import dataclass, field
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_DATABASE_URL = f"sqlite:///{(DATA_DIR / 'bed_annotator_web.db').as_posix()}"
DEFAULT_STORAGE_ROOT = DATA_DIR / "storage"
DEFAULT_ANNOTATION_ROOT = DATA_DIR / "annotations"


def resolve_session_secret() -> str:
    configured_secret = os.getenv("BED_ANNOTATOR_SESSION_SECRET")
    if configured_secret:
        return configured_secret

    raise RuntimeError("BED_ANNOTATOR_SESSION_SECRET must be configured before startup")


def resolve_cors_origins() -> tuple[str, ...]:
    configured_origins = os.getenv("BED_ANNOTATOR_CORS_ORIGINS")
    if not configured_origins:
        return (
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        )

    origins = tuple(origin.strip() for origin in configured_origins.split(",") if origin.strip())
    if not origins:
        return (
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        )
    return origins


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("BED_ANNOTATOR_DATABASE_URL", DEFAULT_DATABASE_URL)
    session_secret: str = field(default_factory=resolve_session_secret)
    session_cookie_name: str = "bed_annotator_session"
    cors_origins: tuple[str, ...] = field(default_factory=resolve_cors_origins)
    annotation_root: Path = DEFAULT_ANNOTATION_ROOT


settings = Settings()

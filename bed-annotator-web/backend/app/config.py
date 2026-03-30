from dataclasses import dataclass, field
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_DATABASE_URL = f"sqlite:///{(DATA_DIR / 'bed_annotator_web.db').as_posix()}"
DEFAULT_STORAGE_ROOT = DATA_DIR / "storage"


def resolve_session_secret() -> str:
    configured_secret = os.getenv("BED_ANNOTATOR_SESSION_SECRET")
    if configured_secret:
        return configured_secret

    raise RuntimeError("BED_ANNOTATOR_SESSION_SECRET must be configured before startup")


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("BED_ANNOTATOR_DATABASE_URL", DEFAULT_DATABASE_URL)
    session_secret: str = field(default_factory=resolve_session_secret)
    session_cookie_name: str = "bed_annotator_session"


settings = Settings()

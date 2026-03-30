from dataclasses import dataclass
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_DATABASE_URL = f"sqlite:///{(DATA_DIR / 'bed_annotator_web.db').as_posix()}"


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("BED_ANNOTATOR_DATABASE_URL", DEFAULT_DATABASE_URL)


settings = Settings()

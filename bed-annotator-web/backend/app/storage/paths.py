from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

from app.config import DEFAULT_STORAGE_ROOT
from app.models.file import FileKind


def resolve_storage_root() -> Path:
    configured_root = os.getenv("BED_ANNOTATOR_STORAGE_ROOT")
    if configured_root:
        return Path(configured_root)

    return DEFAULT_STORAGE_ROOT


def upload_path(user_id: int, kind: FileKind, original_name: str) -> Path:
    suffix = Path(original_name).suffix
    file_name = f"{uuid4().hex}{suffix}"
    return resolve_storage_root() / "uploads" / str(user_id) / kind.value / file_name

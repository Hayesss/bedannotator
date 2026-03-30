from __future__ import annotations

import hashlib
from pathlib import Path

from app.models.file import FileKind
from app.storage.paths import upload_path


def write_uploaded_file(user_id: int, kind: FileKind, original_name: str, content: bytes) -> tuple[Path, int, str]:
    target_path = upload_path(user_id=user_id, kind=kind, original_name=original_name)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(content)

    size_bytes = len(content)
    sha256 = hashlib.sha256(content).hexdigest()
    return target_path, size_bytes, sha256


def delete_uploaded_file(path: Path) -> None:
    if path.exists():
        path.unlink()

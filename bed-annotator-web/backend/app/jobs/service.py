from __future__ import annotations

import hashlib
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.file import FileKind, StoredFile


def create_result_file_record(
    db: Session,
    *,
    user_id: int,
    kind: FileKind,
    file_path: Path,
) -> StoredFile:
    content = file_path.read_bytes()
    stored_file = StoredFile(
        user_id=user_id,
        kind=kind,
        original_name=file_path.name,
        stored_path=str(file_path),
        size_bytes=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
    )
    db.add(stored_file)
    db.flush()
    return stored_file

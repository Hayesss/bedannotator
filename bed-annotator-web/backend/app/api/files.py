from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.db import get_db
from app.models.file import FileKind, StoredFile
from app.models.user import User
from app.schemas.file import FileUploadResponse
from app.storage.filesystem import delete_uploaded_file, write_uploaded_file


router = APIRouter(prefix="/api/files", tags=["files"])


@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    kind: FileKind = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileUploadResponse:
    content = await file.read()
    stored_path, size_bytes, sha256 = write_uploaded_file(
        user_id=current_user.id,
        kind=kind,
        original_name=file.filename or "uploaded.dat",
        content=content,
    )

    stored_file = StoredFile(
        user_id=current_user.id,
        kind=kind,
        original_name=file.filename or "uploaded.dat",
        stored_path=str(stored_path),
        size_bytes=size_bytes,
        sha256=sha256,
    )
    db.add(stored_file)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        delete_uploaded_file(stored_path)
        raise HTTPException(status_code=500, detail="Failed to persist uploaded file") from exc

    db.refresh(stored_file)

    return FileUploadResponse(
        id=stored_file.id,
        kind=stored_file.kind.value,
        original_name=stored_file.original_name,
        stored_path=stored_file.stored_path,
        size_bytes=stored_file.size_bytes,
        sha256=stored_file.sha256,
    )

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.file import StoredFile


def test_upload_creates_file_record_and_disk_copy(
    authenticated_client: TestClient,
    db_session: Session,
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("BED_ANNOTATOR_STORAGE_ROOT", str(tmp_path / "storage"))

    response = authenticated_client.post(
        "/api/files/upload",
        files={"file": ("example.bed", b"chr1\t10\t20\n", "text/plain")},
        data={"kind": "bed"},
    )

    assert response.status_code == 201

    stored_file = db_session.query(StoredFile).one()
    disk_path = Path(stored_file.stored_path)

    assert stored_file.kind.value == "bed"
    assert stored_file.original_name == "example.bed"
    assert stored_file.size_bytes == len(b"chr1\t10\t20\n")
    assert disk_path.exists()
    assert disk_path.read_bytes() == b"chr1\t10\t20\n"


def test_upload_requires_login(client: TestClient) -> None:
    response = client.post(
        "/api/files/upload",
        files={"file": ("example.bed", b"chr1\t10\t20\n", "text/plain")},
        data={"kind": "bed"},
    )

    assert response.status_code == 401


def test_upload_cleans_disk_copy_when_database_commit_fails(
    authenticated_client: TestClient,
    db_session: Session,
    monkeypatch,
    tmp_path: Path,
) -> None:
    storage_root = tmp_path / "storage"
    monkeypatch.setenv("BED_ANNOTATOR_STORAGE_ROOT", str(storage_root))

    def broken_commit() -> None:
        raise RuntimeError("commit failed")

    monkeypatch.setattr(db_session, "commit", broken_commit)

    response = authenticated_client.post(
        "/api/files/upload",
        files={"file": ("example.bed", b"chr1\t10\t20\n", "text/plain")},
        data={"kind": "bed"},
    )

    assert response.status_code == 500
    assert not any(path.is_file() for path in storage_root.rglob("*"))

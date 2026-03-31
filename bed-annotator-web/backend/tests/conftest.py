from __future__ import annotations

import hashlib
import os
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


os.environ.setdefault("BED_ANNOTATOR_SESSION_SECRET", "test-session-secret")

from app.db import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.annotation_reference import AnnotationReference  # noqa: E402
from app.models.file import FileKind, StoredFile  # noqa: E402
from app.models.job import Job, JobStatus  # noqa: E402
from app.models.user import User  # noqa: E402


def _hash_password(password: str) -> str:
    salt = b"test-salt-123456"
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


@pytest.fixture
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    database_path = tmp_path / "test_auth.db"
    engine = create_engine(f"sqlite:///{database_path.as_posix()}", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def active_user(db_session: Session) -> User:
    user = User(username="alice", password_hash=_hash_password("secret123"), is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def inactive_user(db_session: Session) -> User:
    user = User(username="bob", password_hash=_hash_password("secret123"), is_active=False)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def corrupted_hash_user(db_session: Session) -> User:
    user = User(username="eve", password_hash="scrypt$not-hex$same-here", is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def authenticated_client(client: TestClient, active_user: User) -> TestClient:
    response = client.post(
        "/api/auth/login",
        json={"username": active_user.username, "password": "secret123"},
    )

    assert response.status_code == 200
    return client


@pytest.fixture
def file_records(db_session: Session) -> list[StoredFile]:
    return list(db_session.query(StoredFile).all())


@pytest.fixture
def stored_input_files(db_session: Session, active_user: User, tmp_path: Path) -> tuple[StoredFile, StoredFile]:
    bed_path = tmp_path / "example.bed"
    gtf_path = tmp_path / "example.gtf"
    bed_bytes = b"chr1\t99\t120\tpeak1\nchr1\t1200\t1210\tpeak2\n"
    gtf_bytes = (
        b'chr1\tsrc\tgene\t100\t1500\t.\t+\t.\tgene_id "GENE1"; gene_name "Alpha";\n'
        b'chr1\tsrc\texon\t100\t150\t.\t+\t.\tgene_id "GENE1"; transcript_id "TX1";\n'
        b'chr1\tsrc\texon\t1300\t1350\t.\t+\t.\tgene_id "GENE1"; transcript_id "TX1";\n'
    )
    bed_path.write_bytes(bed_bytes)
    gtf_path.write_bytes(gtf_bytes)

    bed_file = StoredFile(
        user_id=active_user.id,
        kind=FileKind.BED,
        original_name="example.bed",
        stored_path=str(bed_path),
        size_bytes=len(bed_bytes),
        sha256=hashlib.sha256(bed_bytes).hexdigest(),
    )
    annotation_file = StoredFile(
        user_id=active_user.id,
        kind=FileKind.ANNOTATION,
        original_name="example.gtf",
        stored_path=str(gtf_path),
        size_bytes=len(gtf_bytes),
        sha256=hashlib.sha256(gtf_bytes).hexdigest(),
    )
    db_session.add_all([bed_file, annotation_file])
    db_session.commit()
    db_session.refresh(bed_file)
    db_session.refresh(annotation_file)
    return bed_file, annotation_file


@pytest.fixture
def annotation_reference(db_session: Session, tmp_path: Path) -> AnnotationReference:
    annotation_path = tmp_path / "reference.gtf"
    annotation_bytes = (
        b'chr1\tsrc\tgene\t100\t1500\t.\t+\t.\tgene_id "GENE1"; gene_name "Alpha";\n'
        b'chr1\tsrc\texon\t100\t150\t.\t+\t.\tgene_id "GENE1"; transcript_id "TX1";\n'
        b'chr1\tsrc\texon\t1300\t1350\t.\t+\t.\tgene_id "GENE1"; transcript_id "TX1";\n'
    )
    annotation_path.write_bytes(annotation_bytes)

    row = AnnotationReference(
        name="hg38-v1",
        species="human",
        genome_build="hg38",
        source_filename="reference.gtf",
        stored_path=str(annotation_path),
        file_size=len(annotation_bytes),
        sha256=hashlib.sha256(annotation_bytes).hexdigest(),
        is_active=True,
    )
    db_session.add(row)
    db_session.commit()
    db_session.refresh(row)
    return row


@pytest.fixture
def queued_job(
    db_session: Session,
    active_user: User,
    stored_input_files: tuple[StoredFile, StoredFile],
    annotation_reference: AnnotationReference,
) -> Job:
    bed_file, _annotation_file = stored_input_files
    job = Job(
        user_id=active_user.id,
        status=JobStatus.QUEUED,
        bed_file_id=bed_file.id,
        annotation_reference_id=annotation_reference.id,
        promoter_upstream=2000,
        promoter_downstream=500,
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)
    return job


@pytest.fixture
def succeeded_job(db_session: Session, queued_job: Job) -> Job:
    from app.jobs.runner import run_job

    run_job(queued_job.id, db_session)
    db_session.refresh(queued_job)
    return queued_job


@pytest.fixture
def other_user(db_session: Session) -> User:
    user = User(username="mallory", password_hash=_hash_password("secret123"), is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def other_user_job(
    db_session: Session,
    other_user: User,
    stored_input_files: tuple[StoredFile, StoredFile],
    annotation_reference: AnnotationReference,
) -> Job:
    bed_file, _annotation_file = stored_input_files
    job = Job(
        user_id=other_user.id,
        status=JobStatus.QUEUED,
        bed_file_id=bed_file.id,
        annotation_reference_id=annotation_reference.id,
        promoter_upstream=2000,
        promoter_downstream=500,
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)
    return job

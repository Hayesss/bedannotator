from __future__ import annotations

import csv
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.db import get_db
from app.models.annotation_reference import AnnotationReference
from app.models.file import FileKind, StoredFile
from app.models.job import Job, JobStatus
from app.models.user import User
from app.schemas.job import JobCreateRequest, JobPreviewResponse, JobResponse


router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobResponse:
    bed_file = _owned_file_or_404(db, payload.bed_file_id, current_user.id)
    if bed_file.kind != FileKind.BED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="bed_file_id must reference a BED file")

    annotation_reference = db.get(AnnotationReference, payload.annotation_reference_id)
    if annotation_reference is None or not annotation_reference.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Annotation reference not found")

    job = Job(
        user_id=current_user.id,
        status=JobStatus.QUEUED,
        bed_file_id=bed_file.id,
        annotation_reference_id=annotation_reference.id,
        promoter_upstream=payload.promoter_upstream,
        promoter_downstream=payload.promoter_downstream,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return _job_response(job)


@router.get("", response_model=list[JobResponse])
def list_jobs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[JobResponse]:
    statement = select(Job).where(Job.user_id == current_user.id).order_by(Job.id.desc())
    jobs = db.execute(statement).scalars().all()
    return [_job_response(job) for job in jobs]


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> JobResponse:
    job = _owned_job_or_404(db, job_id, current_user.id)
    return _job_response(job)


@router.get("/{job_id}/preview", response_model=JobPreviewResponse)
def get_job_preview(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobPreviewResponse:
    job = _owned_job_or_404(db, job_id, current_user.id)
    if job.result_file_id is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job result is not available")

    result_file = db.get(StoredFile, job.result_file_id)
    if result_file is None or result_file.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job result is not available")

    try:
        rows = _read_preview_rows(Path(result_file.stored_path))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job result is not available") from exc
    return JobPreviewResponse(job_id=job.id, rows=rows)


def _owned_file_or_404(db: Session, file_id: int, user_id: int) -> StoredFile:
    stored_file = db.get(StoredFile, file_id)
    if stored_file is None or stored_file.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    return stored_file


def _owned_job_or_404(db: Session, job_id: int, user_id: int) -> Job:
    job = db.get(Job, job_id)
    if job is None or job.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


def _read_preview_rows(path: Path, limit: int = 20) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        rows: list[dict[str, str]] = []
        for index, row in enumerate(reader):
            if index >= limit:
                break
            rows.append({key: value for key, value in row.items() if key is not None})
        return rows


def _job_response(job: Job) -> JobResponse:
    return JobResponse(
        id=job.id,
        status=job.status.value,
        bed_file_id=job.bed_file_id,
        annotation_reference_id=job.annotation_reference_id,
        annotation_file_id=job.annotation_file_id,
        result_file_id=job.result_file_id,
        summary_file_id=job.summary_file_id,
        promoter_upstream=job.promoter_upstream,
        promoter_downstream=job.promoter_downstream,
        error_message=job.error_message,
    )

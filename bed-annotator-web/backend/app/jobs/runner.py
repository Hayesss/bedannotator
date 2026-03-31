from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.annotation.classifier import classify_peak
from app.annotation.exporter import export_annotation_tables
from app.annotation.index import AnnotationIndex
from app.annotation.parser_bed import parse_bed
from app.annotation.parser_gff3 import parse_gff3
from app.annotation.parser_gtf import parse_gtf
from app.jobs.service import create_result_file_record
from app.models.annotation_reference import AnnotationReference
from app.models.file import FileKind, StoredFile
from app.models.job import Job, JobStatus
from app.storage.paths import resolve_storage_root


def run_job(job_id: int, db: Session) -> None:
    job = db.get(Job, job_id)
    if job is None:
        raise ValueError(f"Job {job_id} does not exist")

    bed_file = db.get(StoredFile, job.bed_file_id)
    if bed_file is None:
        raise ValueError(f"Job {job_id} is missing input files")

    annotation_path: Path
    if job.annotation_reference_id is not None:
        annotation_reference = db.get(AnnotationReference, job.annotation_reference_id)
        if annotation_reference is None:
            raise ValueError("Annotation reference not found")
        annotation_path = Path(annotation_reference.stored_path)
    else:
        annotation_file = db.get(StoredFile, job.annotation_file_id)
        if annotation_file is None:
            raise ValueError(f"Job {job_id} is missing input files")
        annotation_path = Path(annotation_file.stored_path)

    job.status = JobStatus.RUNNING
    job.started_at = datetime.now(timezone.utc)
    db.commit()

    detail_path: Path | None = None
    summary_path: Path | None = None

    try:
        annotations = _build_annotations(
            bed_path=Path(bed_file.stored_path),
            annotation_path=annotation_path,
            promoter_upstream=job.promoter_upstream,
            promoter_downstream=job.promoter_downstream,
        )
        output_dir = resolve_storage_root() / "results" / str(job.user_id) / str(job.id)
        detail_path, summary_path = export_annotation_tables(output_dir=output_dir, annotations=annotations)
        result_file = create_result_file_record(db, user_id=job.user_id, kind=FileKind.RESULT, file_path=detail_path)
        summary_file = create_result_file_record(db, user_id=job.user_id, kind=FileKind.SUMMARY, file_path=summary_path)

        job.result_file_id = result_file.id
        job.summary_file_id = summary_file.id
        job.status = JobStatus.SUCCEEDED
        job.finished_at = datetime.now(timezone.utc)
        job.error_message = None
        db.commit()
    except Exception as exc:
        db.rollback()
        _cleanup_result_files(detail_path, summary_path)
        failed_job = db.get(Job, job_id)
        if failed_job is not None:
            failed_job.status = JobStatus.FAILED
            failed_job.finished_at = datetime.now(timezone.utc)
            failed_job.error_message = str(exc)
            db.commit()
        raise


def _build_annotations(
    *,
    bed_path: Path,
    annotation_path: Path,
    promoter_upstream: int,
    promoter_downstream: int,
):
    with bed_path.open("r", encoding="utf-8") as bed_handle:
        peaks = parse_bed(bed_handle)

    with annotation_path.open("r", encoding="utf-8") as annotation_handle:
        if annotation_path.suffix.lower() == ".gff3":
            genes = parse_gff3(annotation_handle)
        else:
            genes = parse_gtf(annotation_handle)

    index = AnnotationIndex.from_genes(genes)
    return [
        classify_peak(
            peak=peak,
            index=index,
            promoter_upstream=promoter_upstream,
            promoter_downstream=promoter_downstream,
        )
        for peak in peaks
    ]


def _cleanup_result_files(*paths: Path | None) -> None:
    for path in paths:
        if path is not None and path.exists():
            path.unlink()

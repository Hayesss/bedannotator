def test_job_model_has_status_and_parameter_fields():
    from app.models.job import Job

    assert hasattr(Job, "status")
    assert hasattr(Job, "promoter_upstream")
    assert hasattr(Job, "promoter_downstream")


def test_sqlite_connections_enable_foreign_keys():
    from sqlalchemy import text

    from app.db import SessionLocal

    with SessionLocal() as session:
        pragma_value = session.execute(text("PRAGMA foreign_keys")).scalar_one()

    assert pragma_value == 1


def test_run_job_marks_status_and_creates_result_files(db_session, queued_job):
    from app.jobs.runner import run_job
    from app.models.file import StoredFile
    from app.models.job import Job, JobStatus

    run_job(queued_job.id, db_session)

    job = db_session.get(Job, queued_job.id)
    result_files = db_session.query(StoredFile).filter(StoredFile.kind.in_(["result", "summary"])).all()

    assert job is not None
    assert job.status == JobStatus.SUCCEEDED
    assert job.result_file_id is not None
    assert job.summary_file_id is not None
    assert len(result_files) == 2


def test_run_job_marks_failed_and_records_error_message(db_session, queued_job, monkeypatch):
    from app.jobs import runner
    from app.models.job import Job, JobStatus

    def broken_build_annotations(**_kwargs):
        raise ValueError("annotation failed")

    monkeypatch.setattr(runner, "_build_annotations", broken_build_annotations)

    try:
        runner.run_job(queued_job.id, db_session)
    except ValueError:
        pass

    job = db_session.get(Job, queued_job.id)

    assert job is not None
    assert job.status == JobStatus.FAILED
    assert job.error_message == "annotation failed"


def test_run_job_cleans_exported_files_when_final_commit_fails(db_session, queued_job, monkeypatch, tmp_path):
    from app.jobs import runner
    from app.models.job import Job, JobStatus

    monkeypatch.setenv("BED_ANNOTATOR_STORAGE_ROOT", str(tmp_path / "storage"))

    real_commit = db_session.commit
    commit_calls = {"count": 0}

    def flaky_commit():
        commit_calls["count"] += 1
        if commit_calls["count"] == 2:
            raise RuntimeError("final commit failed")
        return real_commit()

    monkeypatch.setattr(db_session, "commit", flaky_commit)

    try:
        runner.run_job(queued_job.id, db_session)
    except RuntimeError:
        pass

    job = db_session.get(Job, queued_job.id)
    results_root = tmp_path / "storage" / "results"

    assert job is not None
    assert job.status == JobStatus.FAILED
    assert job.error_message == "final commit failed"
    assert not any(path.is_file() for path in results_root.rglob("*"))

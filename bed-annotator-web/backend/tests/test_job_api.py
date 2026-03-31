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


def test_create_job_returns_queued_status(authenticated_client, stored_input_files, annotation_reference):
    bed_file, _annotation_file = stored_input_files

    response = authenticated_client.post(
        "/api/jobs",
        json={
            "bed_file_id": bed_file.id,
            "annotation_reference_id": annotation_reference.id,
            "promoter_upstream": 2000,
            "promoter_downstream": 500,
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "queued"
    assert response.json()["annotation_reference_id"] == annotation_reference.id


def test_list_jobs_returns_only_current_user_jobs(authenticated_client, queued_job):
    response = authenticated_client.get("/api/jobs")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) >= 1
    assert payload[0]["id"] == queued_job.id


def test_get_job_returns_job_detail(authenticated_client, queued_job):
    response = authenticated_client.get(f"/api/jobs/{queued_job.id}")

    assert response.status_code == 200
    assert response.json()["id"] == queued_job.id


def test_create_job_rejects_missing_annotation_reference(authenticated_client, stored_input_files):
    bed_file, _annotation_file = stored_input_files

    response = authenticated_client.post(
        "/api/jobs",
        json={
            "bed_file_id": bed_file.id,
            "annotation_reference_id": 999999,
            "promoter_upstream": 2000,
            "promoter_downstream": 500,
        },
    )

    assert response.status_code == 404


def test_get_job_returns_404_for_other_users_job(authenticated_client, other_user_job):
    response = authenticated_client.get(f"/api/jobs/{other_user_job.id}")

    assert response.status_code == 404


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

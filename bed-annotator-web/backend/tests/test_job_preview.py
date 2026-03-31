from __future__ import annotations


def test_job_preview_returns_detail_rows(authenticated_client, succeeded_job) -> None:
    response = authenticated_client.get(f"/api/jobs/{succeeded_job.id}/preview")

    assert response.status_code == 200
    payload = response.json()
    assert payload["job_id"] == succeeded_job.id
    assert len(payload["rows"]) >= 1
    assert "region_class" in payload["rows"][0]


def test_job_preview_returns_404_when_result_is_not_ready(authenticated_client, queued_job) -> None:
    response = authenticated_client.get(f"/api/jobs/{queued_job.id}/preview")

    assert response.status_code == 404


def test_job_preview_returns_404_for_other_users_job(authenticated_client, other_user_job) -> None:
    response = authenticated_client.get(f"/api/jobs/{other_user_job.id}/preview")

    assert response.status_code == 404


def test_job_preview_returns_404_when_result_file_is_missing(authenticated_client, succeeded_job, db_session) -> None:
    from pathlib import Path
    from app.models.file import StoredFile

    job = db_session.get(type(succeeded_job), succeeded_job.id)
    assert job is not None and job.result_file_id is not None
    result_file = db_session.get(StoredFile, job.result_file_id)
    assert result_file is not None
    Path(result_file.stored_path).unlink()

    response = authenticated_client.get(f"/api/jobs/{succeeded_job.id}/preview")

    assert response.status_code == 404

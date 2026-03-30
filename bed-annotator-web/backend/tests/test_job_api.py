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

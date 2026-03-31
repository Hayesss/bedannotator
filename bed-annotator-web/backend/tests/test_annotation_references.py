from pathlib import Path

from sqlalchemy import select

from app.models.annotation_reference import AnnotationReference
from app.models.job import Job


def test_annotation_reference_model_has_expected_fields():
    from app.models.annotation_reference import AnnotationReference

    assert hasattr(AnnotationReference, "name")
    assert hasattr(AnnotationReference, "species")
    assert hasattr(AnnotationReference, "genome_build")
    assert hasattr(AnnotationReference, "stored_path")
    assert hasattr(AnnotationReference, "sha256")
    assert hasattr(AnnotationReference, "is_active")


def test_job_model_has_annotation_reference_id():
    assert hasattr(Job, "annotation_reference_id")


def test_list_annotation_references_returns_only_active_rows(client, db_session):
    db_session.add_all(
        [
            AnnotationReference(
                name="hg38-v1",
                species="human",
                genome_build="hg38",
                source_filename="hg38.gtf",
                stored_path="/tmp/hg38.gtf",
                file_size=123,
                sha256="a" * 64,
                is_active=True,
            ),
            AnnotationReference(
                name="mm10-v1",
                species="mouse",
                genome_build="mm10",
                source_filename="mm10.gtf",
                stored_path="/tmp/mm10.gtf",
                file_size=456,
                sha256="b" * 64,
                is_active=False,
            ),
        ]
    )
    db_session.commit()

    response = client.get("/api/annotation-references")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["name"] == "hg38-v1"


def test_import_annotation_creates_reference_and_copies_file(tmp_path, db_session):
    from app.bootstrap.import_annotation import import_annotation

    source_path = tmp_path / "example.gtf"
    source_path.write_text('chr1\tsrc\tgene\t1\t10\t.\t+\t.\tgene_id "GENE1";\n', encoding="utf-8")
    annotation_dir = tmp_path / "annotations"

    exit_code = import_annotation(
        name="hg38-v1",
        species="human",
        genome_build="hg38",
        file_path=source_path,
        session_factory=lambda: db_session,
        annotation_dir=annotation_dir,
    )

    assert exit_code == 0
    row = db_session.execute(select(AnnotationReference).where(AnnotationReference.name == "hg38-v1")).scalar_one()
    assert Path(row.stored_path).is_file()
    assert row.source_filename == "example.gtf"

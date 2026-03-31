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

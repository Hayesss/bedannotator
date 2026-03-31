from __future__ import annotations

from pydantic import BaseModel


class JobCreateRequest(BaseModel):
    bed_file_id: int
    annotation_reference_id: int
    promoter_upstream: int
    promoter_downstream: int


class JobResponse(BaseModel):
    id: int
    status: str
    bed_file_id: int | None
    annotation_reference_id: int | None
    annotation_file_id: int | None
    result_file_id: int | None
    summary_file_id: int | None
    promoter_upstream: int
    promoter_downstream: int
    error_message: str | None


class JobPreviewResponse(BaseModel):
    job_id: int
    rows: list[dict[str, str]]

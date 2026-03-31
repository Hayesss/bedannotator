from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


JOB_STATUS_ENUM = SqlEnum(
    JobStatus,
    values_callable=lambda enum_cls: [member.value for member in enum_cls],
    native_enum=False,
)


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    status: Mapped[JobStatus] = mapped_column(
        JOB_STATUS_ENUM,
        nullable=False,
        default=JobStatus.QUEUED,
    )
    bed_file_id: Mapped[int | None] = mapped_column(ForeignKey("files.id"))
    annotation_reference_id: Mapped[int | None] = mapped_column(
        ForeignKey("annotation_references.id", ondelete="RESTRICT"),
        nullable=True,
    )
    annotation_file_id: Mapped[int | None] = mapped_column(ForeignKey("files.id"))
    result_file_id: Mapped[int | None] = mapped_column(ForeignKey("files.id"))
    summary_file_id: Mapped[int | None] = mapped_column(ForeignKey("files.id"))
    promoter_upstream: Mapped[int] = mapped_column(Integer, nullable=False, default=2000)
    promoter_downstream: Mapped[int] = mapped_column(Integer, nullable=False, default=500)
    error_message: Mapped[str | None] = mapped_column(String(2000))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

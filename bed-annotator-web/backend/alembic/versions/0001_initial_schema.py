"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-03-30
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


job_status = sa.Enum("queued", "running", "succeeded", "failed", name="jobstatus")
file_kind = sa.Enum("bed", "annotation", "result", "summary", name="filekind")


def upgrade() -> None:
    bind = op.get_bind()
    job_status.create(bind, checkfirst=True)
    file_kind.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=100), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("username"),
    )

    op.create_table(
        "files",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("kind", file_kind, nullable=False),
        sa.Column("original_name", sa.String(length=255), nullable=False),
        sa.Column("stored_path", sa.String(length=1024), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", job_status, nullable=False, server_default="queued"),
        sa.Column("bed_file_id", sa.Integer(), sa.ForeignKey("files.id")),
        sa.Column("annotation_file_id", sa.Integer(), sa.ForeignKey("files.id")),
        sa.Column("result_file_id", sa.Integer(), sa.ForeignKey("files.id")),
        sa.Column("summary_file_id", sa.Integer(), sa.ForeignKey("files.id")),
        sa.Column("promoter_upstream", sa.Integer(), nullable=False, server_default="2000"),
        sa.Column("promoter_downstream", sa.Integer(), nullable=False, server_default="500"),
        sa.Column("error_message", sa.String(length=2000)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    op.drop_table("jobs")
    op.drop_table("files")
    op.drop_table("users")

    bind = op.get_bind()
    file_kind.drop(bind, checkfirst=True)
    job_status.drop(bind, checkfirst=True)

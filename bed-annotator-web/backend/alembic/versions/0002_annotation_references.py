"""annotation references

Revision ID: 0002_annotation_references
Revises: 0001_initial_schema
Create Date: 2026-03-31
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_annotation_references"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "annotation_references",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("species", sa.String(length=100), nullable=False),
        sa.Column("genome_build", sa.String(length=100), nullable=False),
        sa.Column("source_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_path", sa.String(length=1024), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("name"),
    )
    op.add_column("jobs", sa.Column("annotation_reference_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_jobs_annotation_reference_id",
        "jobs",
        "annotation_references",
        ["annotation_reference_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint("fk_jobs_annotation_reference_id", "jobs", type_="foreignkey")
    op.drop_column("jobs", "annotation_reference_id")
    op.drop_table("annotation_references")

"""initial schema: users, applications, interviews, resumes

Revision ID: 0001
Revises:
Create Date: 2026-12-01
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NOW = sa.text("now()")


def _ts(name: str, on_update: bool = False) -> sa.Column:
    return sa.Column(name, sa.DateTime(timezone=True), server_default=NOW, nullable=False)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        _ts("created_at"),
        _ts("updated_at"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company_name", sa.String(150), nullable=False),
        sa.Column("job_title", sa.String(150), nullable=False),
        sa.Column("location", sa.String(150)),
        sa.Column("job_type", sa.String(20)),
        sa.Column("job_url", sa.String(2048)),
        sa.Column("application_date", sa.Date(), nullable=False),
        sa.Column("salary_range", sa.String(80)),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("notes", sa.Text()),
        _ts("created_at"),
        _ts("updated_at"),
        sa.CheckConstraint(
            "status IN ('SAVED','APPLIED','SCREENING','INTERVIEW','OFFER','REJECTED','ACCEPTED')",
            name="ck_applications_status",
        ),
        sa.CheckConstraint(
            "job_type IS NULL OR job_type IN ('FULL_TIME','PART_TIME','CONTRACT','INTERNSHIP','FREELANCE')",
            name="ck_applications_job_type",
        ),
    )
    op.create_index("ix_applications_user_id_status", "applications", ["user_id", "status"])
    op.create_index(
        "ix_applications_user_id_application_date", "applications", ["user_id", "application_date"]
    )

    op.create_table(
        "interviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "application_id", sa.Integer(), sa.ForeignKey("applications.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("interview_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("interview_type", sa.String(20), nullable=False),
        sa.Column("interviewer", sa.String(150)),
        sa.Column("meeting_link", sa.String(2048)),
        sa.Column("notes", sa.Text()),
        sa.Column("result", sa.String(20), nullable=False),
        _ts("created_at"),
        _ts("updated_at"),
        sa.CheckConstraint(
            "interview_type IN ('HR','TECHNICAL','MANAGERIAL','FINAL')", name="ck_interviews_type"
        ),
        sa.CheckConstraint("result IN ('PENDING','PASSED','FAILED')", name="ck_interviews_result"),
    )
    op.create_index("ix_interviews_application_id", "interviews", ["application_id"])
    op.create_index("ix_interviews_interview_date", "interviews", ["interview_date"])

    op.create_table(
        "resumes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("storage_key", sa.String(300), nullable=False),
        sa.Column("storage_backend", sa.String(20), nullable=False),
        sa.Column("content_type", sa.String(150), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        _ts("uploaded_at"),
        sa.UniqueConstraint("storage_key", name="uq_resumes_storage_key"),
    )
    op.create_index("ix_resumes_user_id", "resumes", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_resumes_user_id", table_name="resumes")
    op.drop_table("resumes")
    op.drop_index("ix_interviews_interview_date", table_name="interviews")
    op.drop_index("ix_interviews_application_id", table_name="interviews")
    op.drop_table("interviews")
    op.drop_index("ix_applications_user_id_application_date", table_name="applications")
    op.drop_index("ix_applications_user_id_status", table_name="applications")
    op.drop_table("applications")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

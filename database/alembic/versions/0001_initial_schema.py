"""initial schema: users, applications, resumes, interviews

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
TABLES = ("users", "applications", "resumes", "interviews")

PDF = "application/pdf"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
MAX_RESUME_BYTES = 50 * 1024 * 1024  # hard ceiling in the database; the API enforces its own (smaller) limit


def _ts(name: str) -> sa.Column:
    return sa.Column(name, sa.DateTime(timezone=True), server_default=NOW, nullable=False)


def upgrade() -> None:
    # ---------------------------------------------------------------- users
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),  # Argon2id hash, never plaintext
        _ts("created_at"),
        _ts("updated_at"),
        sa.CheckConstraint("char_length(btrim(full_name)) > 0", name="ck_users_full_name_not_blank"),
        sa.CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
        sa.CheckConstraint("char_length(btrim(email)) > 0", name="ck_users_email_not_blank"),
        sa.CheckConstraint("char_length(password_hash) > 0", name="ck_users_password_hash_not_blank"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # --------------------------------------------------------- applications
    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("company_name", sa.String(150), nullable=False),
        sa.Column("job_title", sa.String(150), nullable=False),
        sa.Column("location", sa.String(150)),
        sa.Column("job_type", sa.String(20)),
        sa.Column("job_url", sa.String(2048)),
        sa.Column("application_date", sa.Date(), nullable=False),
        sa.Column("salary_range", sa.String(80)),
        sa.Column("status", sa.String(20), nullable=False, server_default="SAVED"),
        sa.Column("notes", sa.Text()),
        _ts("created_at"),
        _ts("updated_at"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_applications_user_id_users", ondelete="CASCADE"),
        sa.CheckConstraint(
            "status IN ('SAVED','APPLIED','SCREENING','INTERVIEW','OFFER','REJECTED','ACCEPTED')",
            name="ck_applications_status",
        ),
        sa.CheckConstraint(
            "job_type IS NULL OR job_type IN ('FULL_TIME','PART_TIME','CONTRACT','INTERNSHIP','FREELANCE')",
            name="ck_applications_job_type",
        ),
        sa.CheckConstraint("char_length(btrim(company_name)) > 0", name="ck_applications_company_not_blank"),
        sa.CheckConstraint("char_length(btrim(job_title)) > 0", name="ck_applications_title_not_blank"),
    )
    # Composite indexes: the leading column user_id also serves "all applications of a user" lookups,
    # so a separate single-column user_id index would be redundant.
    op.create_index("ix_applications_user_id_status", "applications", ["user_id", "status"])
    op.create_index("ix_applications_user_id_application_date", "applications", ["user_id", "application_date"])

    # -------------------------------------------------------------- resumes
    op.create_table(
        "resumes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("original_filename", sa.String(255), nullable=False),  # display name only
        sa.Column("stored_filename", sa.String(255), nullable=False),  # server-generated, unique
        sa.Column("file_path", sa.String(500), nullable=False),  # local path now, object key (S3) later
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("content_type", sa.String(150), nullable=False),
        _ts("created_at"),
        _ts("updated_at"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_resumes_user_id_users", ondelete="CASCADE"),
        sa.UniqueConstraint("stored_filename", name="uq_resumes_stored_filename"),
        sa.CheckConstraint(f"file_size > 0 AND file_size <= {MAX_RESUME_BYTES}", name="ck_resumes_file_size"),
        sa.CheckConstraint(f"content_type IN ('{PDF}','{DOCX}')", name="ck_resumes_content_type"),
        sa.CheckConstraint("char_length(btrim(original_filename)) > 0", name="ck_resumes_original_filename_not_blank"),
        sa.CheckConstraint("char_length(btrim(stored_filename)) > 0", name="ck_resumes_stored_filename_not_blank"),
        sa.CheckConstraint("char_length(btrim(file_path)) > 0", name="ck_resumes_file_path_not_blank"),
    )
    op.create_index("ix_resumes_user_id", "resumes", ["user_id"])

    # ----------------------------------------------------------- interviews
    op.create_table(
        "interviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("interview_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("interview_type", sa.String(20), nullable=False),
        sa.Column("interviewer", sa.String(150)),
        sa.Column("meeting_link", sa.String(2048)),
        sa.Column("notes", sa.Text()),
        sa.Column("result", sa.String(20), nullable=False, server_default="PENDING"),
        _ts("created_at"),
        _ts("updated_at"),
        sa.ForeignKeyConstraint(
            ["application_id"], ["applications.id"], name="fk_interviews_application_id_applications", ondelete="CASCADE"
        ),
        sa.CheckConstraint("interview_type IN ('HR','TECHNICAL','MANAGERIAL','FINAL')", name="ck_interviews_type"),
        sa.CheckConstraint("result IN ('PENDING','PASSED','FAILED')", name="ck_interviews_result"),
    )
    op.create_index("ix_interviews_application_id", "interviews", ["application_id"])
    op.create_index("ix_interviews_interview_date", "interviews", ["interview_date"])

    # ------------------------------------- keep updated_at correct for any writer
    op.execute(
        """
        CREATE FUNCTION set_updated_at() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            NEW.updated_at = now();
            RETURN NEW;
        END;
        $$
        """
    )
    for table in TABLES:
        op.execute(
            f"CREATE TRIGGER trg_{table}_set_updated_at BEFORE UPDATE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION set_updated_at()"
        )


def downgrade() -> None:
    for table in reversed(TABLES):
        op.execute(f"DROP TRIGGER IF EXISTS trg_{table}_set_updated_at ON {table}")
    op.execute("DROP FUNCTION IF EXISTS set_updated_at()")

    op.drop_index("ix_interviews_interview_date", table_name="interviews")
    op.drop_index("ix_interviews_application_id", table_name="interviews")
    op.drop_table("interviews")

    op.drop_index("ix_resumes_user_id", table_name="resumes")
    op.drop_table("resumes")

    op.drop_index("ix_applications_user_id_application_date", table_name="applications")
    op.drop_index("ix_applications_user_id_status", table_name="applications")
    op.drop_table("applications")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

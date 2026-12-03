"""Read-only schema check. Exits with code 1 if anything expected is missing.

    python scripts/verify_schema.py
"""
import os
import sys

from sqlalchemy import create_engine, text

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

TABLES = {"users", "applications", "resumes", "interviews"}
INDEXES = {
    "ix_users_email", "ix_applications_user_id_status", "ix_applications_user_id_application_date",
    "ix_resumes_user_id", "ix_interviews_application_id", "ix_interviews_interview_date",
}
UNIQUES = {"uq_resumes_stored_filename"}
CHECKS = {
    "ck_users_full_name_not_blank", "ck_users_email_lowercase", "ck_users_email_not_blank",
    "ck_users_password_hash_not_blank", "ck_applications_status", "ck_applications_job_type",
    "ck_applications_company_not_blank", "ck_applications_title_not_blank", "ck_resumes_file_size",
    "ck_resumes_content_type", "ck_resumes_original_filename_not_blank", "ck_resumes_stored_filename_not_blank",
    "ck_resumes_file_path_not_blank", "ck_interviews_type", "ck_interviews_result",
}
FOREIGN_KEYS = {  # name -> (child, parent)
    "fk_applications_user_id_users": ("applications", "users"),
    "fk_resumes_user_id_users": ("resumes", "users"),
    "fk_interviews_application_id_applications": ("interviews", "applications"),
}
TRIGGERS = {f"trg_{t}_set_updated_at" for t in TABLES}
NOT_NULL = {
    "users": {"full_name", "email", "password_hash", "created_at", "updated_at"},
    "applications": {"user_id", "company_name", "job_title", "application_date", "status", "created_at", "updated_at"},
    "resumes": {"user_id", "original_filename", "stored_filename", "file_path", "file_size", "content_type",
                "created_at", "updated_at"},
    "interviews": {"application_id", "interview_date", "interview_type", "result", "created_at", "updated_at"},
}


def main() -> int:
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("DATABASE_URL is not set.", file=sys.stderr)
        return 1
    problems: list[str] = []
    with create_engine(url).connect() as conn:
        q = lambda sql: conn.execute(text(sql)).all()  # noqa: E731

        tables = {r[0] for r in q("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")}
        problems += [f"missing table: {t}" for t in TABLES - tables]

        idx = {r[0]: r[1] for r in q("SELECT indexname, indexdef FROM pg_indexes WHERE schemaname='public'")}
        problems += [f"missing index: {i}" for i in INDEXES - idx.keys()]
        if "UNIQUE" not in idx.get("ix_users_email", ""):
            problems.append("ix_users_email is not UNIQUE")

        cons = {r[0]: r[1] for r in q(
            "SELECT conname, contype FROM pg_constraint WHERE connamespace='public'::regnamespace")}
        problems += [f"missing unique constraint: {c}" for c in UNIQUES if cons.get(c) != "u"]
        problems += [f"missing check constraint: {c}" for c in CHECKS if cons.get(c) != "c"]

        fks = q("""SELECT conname, conrelid::regclass::text, confrelid::regclass::text, confdeltype
                   FROM pg_constraint WHERE connamespace='public'::regnamespace AND contype='f'""")
        found = {r[0]: r for r in fks}
        for name, (child, parent) in FOREIGN_KEYS.items():
            row = found.get(name)
            if not row:
                problems.append(f"missing foreign key: {name}")
            elif (row[1], row[2]) != (child, parent) or row[3] != "c":
                problems.append(f"foreign key {name} is wrong (expected {child}->{parent} ON DELETE CASCADE)")

        trig = {r[0] for r in q("SELECT trigger_name FROM information_schema.triggers WHERE trigger_schema='public'")}
        problems += [f"missing trigger: {t}" for t in TRIGGERS - trig]

        nullable = {(r[0], r[1]) for r in q(
            "SELECT table_name, column_name FROM information_schema.columns "
            "WHERE table_schema='public' AND is_nullable='YES'")}
        for table, cols in NOT_NULL.items():
            problems += [f"column should be NOT NULL: {table}.{c}" for c in cols if (table, c) in nullable]

    if problems:
        print("SCHEMA CHECK FAILED:")
        for p in problems:
            print(" -", p)
        return 1
    print(f"Schema OK: {len(TABLES)} tables, {len(INDEXES)} indexes, {len(CHECKS)} checks, "
          f"{len(FOREIGN_KEYS)} foreign keys, {len(TRIGGERS)} triggers.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

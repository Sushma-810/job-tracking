# JobTrack Database Design

## 1. Database architecture

- **Engine:** PostgreSQL 14+, one database named `jobtrack`, schema `public`.
- **Access:** the FastAPI backend connects with SQLAlchemy using the `DATABASE_URL` environment variable (`postgresql+psycopg://USER:PASSWORD@HOST:5432/jobtrack`).
- **Schema changes:** only through Alembic migrations in `alembic/versions/`. The application does not create tables on startup.
- **Integrity in the database:** foreign keys, NOT NULL, UNIQUE and CHECK constraints protect data even if a bug or a script bypasses the API.
- **Time:** all timestamps are `timestamptz` (stored in UTC). `updated_at` is maintained by a trigger, so it is correct for any writer.
- **Enumerations** are `varchar` columns with CHECK constraints rather than PostgreSQL `ENUM` types, because adding a value later is a simple constraint change instead of a hard-to-reverse `ALTER TYPE`.

## 2. ER relationship

```
users
  |
  +----< applications
  |          |
  |          +----< interviews
  |
  +----< resumes
```

- One user has many applications; one application has many interviews; one user has many resumes.
- All foreign keys are `ON DELETE CASCADE`: deleting a user removes their applications, interviews and resume records; deleting an application removes its interviews. No orphan rows can exist.
- Note: deleting a `resumes` row removes only the metadata. The backend must also delete the stored file.

## 3-6. Tables, columns, data types and constraints

### users
| Column | Type | Null | Notes |
|---|---|---|---|
| id | integer (serial) | no | PRIMARY KEY |
| full_name | varchar(100) | no | CHECK not blank |
| email | varchar(254) | no | UNIQUE (via `ix_users_email`), CHECK `email = lower(email)` and not blank |
| password_hash | varchar(255) | no | Argon2id hash, never plaintext; CHECK not empty |
| created_at | timestamptz | no | default `now()` |
| updated_at | timestamptz | no | default `now()`, trigger-maintained |

### applications
| Column | Type | Null | Notes |
|---|---|---|---|
| id | integer (serial) | no | PRIMARY KEY |
| user_id | integer | no | FK → users.id, ON DELETE CASCADE |
| company_name | varchar(150) | no | CHECK not blank |
| job_title | varchar(150) | no | CHECK not blank |
| location | varchar(150) | yes | |
| job_type | varchar(20) | yes | CHECK in `FULL_TIME, PART_TIME, CONTRACT, INTERNSHIP, FREELANCE` |
| job_url | varchar(2048) | yes | |
| application_date | date | no | |
| salary_range | varchar(80) | yes | free text, e.g. `10-14 LPA` |
| status | varchar(20) | no | default `SAVED`; CHECK in `SAVED, APPLIED, SCREENING, INTERVIEW, OFFER, REJECTED, ACCEPTED` |
| notes | text | yes | |
| created_at / updated_at | timestamptz | no | as above |

### resumes
| Column | Type | Null | Notes |
|---|---|---|---|
| id | integer (serial) | no | PRIMARY KEY |
| user_id | integer | no | FK → users.id, ON DELETE CASCADE |
| original_filename | varchar(255) | no | sanitized display name only; CHECK not blank |
| stored_filename | varchar(255) | no | server-generated; UNIQUE `uq_resumes_stored_filename`; CHECK not blank |
| file_path | varchar(500) | no | local path now, object key (e.g. S3) later; CHECK not blank |
| file_size | bigint | no | bytes; CHECK `> 0 AND <= 52428800` (50 MB hard ceiling; the API enforces its own smaller limit) |
| content_type | varchar(150) | no | CHECK in `application/pdf` and the DOCX MIME type |
| created_at / updated_at | timestamptz | no | |

### interviews
| Column | Type | Null | Notes |
|---|---|---|---|
| id | integer (serial) | no | PRIMARY KEY |
| application_id | integer | no | FK → applications.id, ON DELETE CASCADE |
| interview_date | timestamptz | no | |
| interview_type | varchar(20) | no | CHECK in `HR, TECHNICAL, MANAGERIAL, FINAL` |
| interviewer | varchar(150) | yes | |
| meeting_link | varchar(2048) | yes | |
| notes | text | yes | |
| result | varchar(20) | no | default `PENDING`; CHECK in `PENDING, PASSED, FAILED` |
| created_at / updated_at | timestamptz | no | |

## 7. Indexes

| Index | Table (columns) | Why |
|---|---|---|
| `ix_users_email` (UNIQUE) | users (email) | login lookup; enforces unique e-mail |
| `ix_applications_user_id_status` | applications (user_id, status) | list a user's applications, filter by status, dashboard counts |
| `ix_applications_user_id_application_date` | applications (user_id, application_date) | sort/filter a user's applications by date |
| `ix_resumes_user_id` | resumes (user_id) | list a user's resumes |
| `ix_interviews_application_id` | interviews (application_id) | list interviews of an application |
| `ix_interviews_interview_date` | interviews (interview_date) | upcoming-interviews query |

Primary keys and `uq_resumes_stored_filename` have their own automatic indexes. `applications.user_id`, `applications.status` and `applications.application_date` are all indexed through the two composite indexes; because every query is scoped to a user, the composites serve the queries better than three single-column indexes, and a separate `user_id` index would be redundant (the leading column of a composite index serves lookups on that column alone). PostgreSQL does not index foreign key columns automatically, which is why the child-table indexes above exist.

## 8. Foreign keys

| Name | Child column | Parent | On delete |
|---|---|---|---|
| `fk_applications_user_id_users` | applications.user_id | users.id | CASCADE |
| `fk_resumes_user_id_users` | resumes.user_id | users.id | CASCADE |
| `fk_interviews_application_id_applications` | interviews.application_id | applications.id | CASCADE |

## 9. Migrations

- Location: `alembic/versions/`. Current head: `0001` (creates all tables, constraints, indexes, the `set_updated_at()` function and four triggers).
- `alembic upgrade head` on an empty database builds everything; `alembic downgrade base` removes it again.
- `alembic upgrade head --sql` prints the SQL for review or for a DBA.
- `env.py` reads `DATABASE_URL` from the environment (and optionally `.env`); no URL is stored in `alembic.ini`.
- Never edit a migration that has been applied anywhere shared; add a new one.
- **Using these migrations from the backend:** the backend must use this folder (or a copy of it) as its single source of truth for the schema. Two different `0001` migrations must not exist for the same database.

## 10. Seed data

`seed/seed_data.py` is for development only. It inserts one demo user (`demo@example.com`, password hashed with Argon2id), 8 applications covering every status and 7 interviews, all fictional and relative to today's date. The demo password is public and labelled DEVELOPMENT ONLY; the script refuses to run with `ENVIRONMENT=production` and skips if the demo user already exists. No resume rows are seeded because they would point at files that do not exist.

## 11. Verification

| Tool | Purpose |
|---|---|
| `sql/health.sql` | `SELECT 1` and connection info |
| `sql/verification.sql` | tables, columns, indexes, constraints, foreign keys, triggers, orphan checks, row counts, samples (password hashes are never selected) |
| `scripts/verify_schema.py` | automatic pass/fail check of every expected table, index, constraint, FK, trigger and NOT NULL column |

All three are read-only.

## 12. Backup

```bash
pg_dump --format=custom --no-owner --no-privileges --file=jobtrack.dump "postgresql://USER:PASSWORD@HOST:5432/jobtrack"
```

- `--format=custom` gives a compressed archive that `pg_restore` can restore selectively.
- Avoid putting the password on the command line on shared machines: use the `PGPASSWORD` environment variable or a `~/.pgpass` file (permissions `0600`).
- `scripts/backup.sh` wraps this and writes to `backups/` (git-ignored, file mode 600).
- Plain SQL alternative: `pg_dump --no-owner --file=jobtrack.sql "$PG_URI"`.
- Backups contain personal data and password hashes: store them encrypted and access-controlled. For production, schedule regular dumps (for example a Kubernetes CronJob) and **test restores**.

## 13. Restore

Nothing in this project restores automatically. Recommended, non-destructive procedure:

1. Create a new empty database: `createdb --owner=jobtrack_user jobtrack_restore`
2. Restore into it: `pg_restore --no-owner --no-privileges --dbname="postgresql://USER:PASSWORD@HOST:5432/jobtrack_restore" jobtrack.dump`
3. Verify: `psql "<restore-uri>" -f sql/verification.sql`
4. Point the application at the restored database (or rename databases during a maintenance window).

To restore for a plain `.sql` dump: `psql "<restore-uri>" -f jobtrack.sql`.

Overwriting an existing database (`pg_restore --clean --if-exists ...`) deletes current data. Do it only deliberately, after a fresh backup, and never against production without approval. List an archive without restoring: `pg_restore --list jobtrack.dump`.

## 14. Security

- No credentials are stored in the project; only `.env.example` with placeholders. `.env`, dumps and `backups/` are git-ignored.
- Passwords are stored only as Argon2id hashes (`password_hash`); the verification SQL never selects them.
- Use a dedicated database user with ownership of the `jobtrack` database only, not the `postgres` superuser. For stricter production setups use two roles: one that runs migrations and one with only `SELECT/INSERT/UPDATE/DELETE` for the running application.
- E-mail is stored lower-case and enforced by a CHECK, so uniqueness cannot be bypassed by letter case.
- Parameterized queries (SQLAlchemy) protect against SQL injection; the seed script also uses bound parameters.
- In Kubernetes keep `DATABASE_URL` (or its parts) in a Secret and inject it as an environment variable. Run migrations as a separate Job/init step before the new application version starts, not from every application replica.
- Use TLS to the database in production (for example `?sslmode=require` on the URL) and do not expose port 5432 publicly.
- The seed demo account must never exist in production.

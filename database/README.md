# JobTrack Database

PostgreSQL schema, Alembic migrations, development seed data, verification SQL and backup notes for **JobTrack – Job Application and Resume Management Platform**. Database name: `jobtrack`. Only PostgreSQL is needed (no Redis, Kafka or other servers). See [DATABASE.md](DATABASE.md) for the full design.

Commands below use Linux/macOS shell syntax. On Windows use PowerShell or Git Bash; differences are noted.

## 1. Install PostgreSQL

PostgreSQL 14 or newer.

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y postgresql postgresql-contrib
sudo systemctl enable --now postgresql

# macOS (Homebrew)
brew install postgresql@16 && brew services start postgresql@16

# Windows: install from https://www.postgresql.org/download/windows/ (includes psql and pgAdmin)
```

Check: `psql --version` and `pg_dump --version`.

## 2. Create the database

Create a dedicated user (choose your own strong password) and the `jobtrack` database:

```bash
sudo -u postgres psql -c "CREATE USER jobtrack_user WITH PASSWORD 'choose-a-strong-password';"
sudo -u postgres createdb --owner=jobtrack_user jobtrack
```

macOS/Windows: run the same SQL in `psql -U postgres`:

```sql
CREATE USER jobtrack_user WITH PASSWORD 'choose-a-strong-password';
CREATE DATABASE jobtrack OWNER jobtrack_user;
```

## 3. Configure environment variables

```bash
unzip jobtrack-database.zip
cd database
python3 -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env                 # Windows PowerShell: Copy-Item .env.example .env
```

Edit `.env` and set the real values:

```
DATABASE_URL=postgresql+psycopg://jobtrack_user:choose-a-strong-password@localhost:5432/jobtrack
```

`localhost` is only for your laptop; in Kubernetes the host comes from a Secret/ConfigMap. If the password has special characters (`@ : / %`), URL-encode them. Never commit `.env`.

## 4. Run Alembic migrations

```bash
alembic upgrade head        # create all tables, constraints, indexes, triggers
alembic current             # should print 0001 (head)
alembic history

alembic downgrade -1        # undo the latest migration (drops its tables - dev only!)
alembic upgrade head --sql  # print the SQL without touching the database
```

The tables are created only by migrations. Never create or change tables by hand; add a new migration instead:
`alembic revision -m "add something"` and write `upgrade()` / `downgrade()`.

## 5. Insert development seed data

```bash
python seed/seed_data.py
```

Creates one demo user, 8 applications (every status) and 7 interviews, all fictional. It is safe to re-run (skips if the demo user exists) and refuses to run if `ENVIRONMENT=production`.

**DEVELOPMENT ONLY** login: `demo@example.com` / `DemoPass123` (stored as an Argon2id hash; override with `SEED_DEMO_PASSWORD`). Never use this on a shared or production database.

## 6. Verify the database

`psql` needs a plain `postgresql://` URI (no `+psycopg`):

```bash
export PG_URI="${DATABASE_URL/+psycopg/}"        # or: set it manually
# PowerShell:  $env:PG_URI = $env:DATABASE_URL -replace '\+psycopg',''

psql "$PG_URI" -f sql/health.sql                 # SELECT 1 and connection info
psql "$PG_URI" -f sql/verification.sql           # tables, columns, indexes, constraints, FKs, orphans, samples
python scripts/verify_schema.py                  # automatic pass/fail check, exit code 1 on problems
```

All of these are read-only.

## 7. Back up the database

```bash
./scripts/backup.sh                              # needs DATABASE_URL; writes backups/jobtrack_<time>.dump
# or directly:
pg_dump --format=custom --no-owner --no-privileges --file=jobtrack.dump "$PG_URI"
```

Keep dumps private (they contain all user data and password hashes) and never commit them.

## 8. Restore the database

Restoring is deliberately **not scripted**. Restore into a new, empty database so nothing is overwritten:

```bash
createdb --owner=jobtrack_user jobtrack_restore
pg_restore --no-owner --no-privileges --dbname="postgresql://jobtrack_user:PASSWORD@HOST:5432/jobtrack_restore" jobtrack.dump
```

Check it with `psql "<restore-uri>" -f sql/verification.sql` before switching the application to it. Use `pg_restore --clean --if-exists` only if you intentionally want to overwrite an existing database, and only after taking a fresh backup. Full detail in [DATABASE.md](DATABASE.md#13-restore).

## Troubleshooting

- **`DATABASE_URL is not set`** – create `.env` (step 3) and run from the `database/` folder, or export the variable.
- **`password authentication failed`** – wrong user/password in the URL.
- **`database "jobtrack" does not exist`** – step 2.
- **`permission denied for schema public`** (PostgreSQL 15+) – make the user the database owner (step 2) or run `GRANT ALL ON SCHEMA public TO jobtrack_user;` as a superuser.
- **`relation "alembic_version" does not exist` when verifying** – run `alembic upgrade head` first.
- **`Can't load plugin: sqlalchemy.dialects:postgresql.psycopg`** – run `pip install -r requirements.txt` in the active virtualenv and keep the `postgresql+psycopg://` prefix.

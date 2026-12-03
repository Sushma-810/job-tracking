#!/usr/bin/env bash
# Non-destructive backup: writes a compressed pg_dump file into ./backups/ (git-ignored).
# Usage:  DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/jobtrack ./scripts/backup.sh
set -euo pipefail

if [ -z "${DATABASE_URL:-}" ]; then
  echo "DATABASE_URL is not set." >&2
  exit 1
fi

# pg_dump understands postgresql:// URIs, not the SQLAlchemy "+psycopg" form.
PG_URI="${DATABASE_URL/+psycopg/}"
mkdir -p backups
FILE="backups/jobtrack_$(date +%Y%m%d_%H%M%S).dump"

pg_dump --format=custom --no-owner --no-privileges --file="$FILE" "$PG_URI"
chmod 600 "$FILE"
echo "Backup written to $FILE"

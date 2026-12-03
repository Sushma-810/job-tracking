-- Read-only health check.   psql "$PG_URI" -f sql/health.sql
SELECT 1 AS ok;
SELECT current_database() AS database, current_user AS connected_as, version();

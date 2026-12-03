-- READ-ONLY verification queries. Nothing here modifies data or schema.
--   psql "$PG_URI" -f sql/verification.sql
-- ($PG_URI is DATABASE_URL without the "+psycopg" part, e.g. postgresql://USER:PASSWORD@HOST:5432/jobtrack)

\echo '== 1. Health check =='
SELECT 1 AS ok;

\echo '== 2. Migration version (expect 0001) =='
SELECT version_num FROM alembic_version;

\echo '== 3. Tables (expect applications, interviews, resumes, users) =='
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE' AND table_name <> 'alembic_version'
ORDER BY table_name;

\echo '== 4. Columns =='
SELECT table_name, ordinal_position AS pos, column_name, data_type, character_maximum_length AS max_len,
       is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name <> 'alembic_version'
ORDER BY table_name, ordinal_position;

\echo '== 5. Indexes =='
SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public' AND tablename <> 'alembic_version'
ORDER BY tablename, indexname;

\echo '== 6. Primary key, unique and check constraints =='
SELECT conrelid::regclass AS table_name, conname AS constraint_name,
       CASE contype WHEN 'p' THEN 'PRIMARY KEY' WHEN 'u' THEN 'UNIQUE' WHEN 'c' THEN 'CHECK' END AS type,
       pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE connamespace = 'public'::regnamespace AND contype IN ('p', 'u', 'c')
  AND conrelid::regclass::text <> 'alembic_version'
ORDER BY conrelid::regclass::text, contype, conname;

\echo '== 7. Foreign keys (expect ON DELETE CASCADE on all four) =='
SELECT conrelid::regclass AS child_table, conname AS constraint_name,
       confrelid::regclass AS parent_table, pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE connamespace = 'public'::regnamespace AND contype = 'f'
ORDER BY conrelid::regclass::text, conname;

\echo '== 8. updated_at triggers =='
SELECT event_object_table AS table_name, trigger_name, action_timing, event_manipulation
FROM information_schema.triggers
WHERE trigger_schema = 'public'
ORDER BY event_object_table;

\echo '== 9. Orphan checks (every count must be 0) =='
SELECT 'applications without user' AS check_name, count(*) AS problems
FROM applications a LEFT JOIN users u ON u.id = a.user_id WHERE u.id IS NULL
UNION ALL
SELECT 'resumes without user', count(*)
FROM resumes r LEFT JOIN users u ON u.id = r.user_id WHERE u.id IS NULL
UNION ALL
SELECT 'interviews without application', count(*)
FROM interviews i LEFT JOIN applications a ON a.id = i.application_id WHERE a.id IS NULL;

\echo '== 10. Row counts =='
SELECT 'users' AS table_name, count(*) AS rows FROM users
UNION ALL SELECT 'applications', count(*) FROM applications
UNION ALL SELECT 'resumes', count(*) FROM resumes
UNION ALL SELECT 'interviews', count(*) FROM interviews;

\echo '== 11. Applications per status =='
SELECT status, count(*) AS total FROM applications GROUP BY status ORDER BY status;

\echo '== 12. Sample records (password_hash is deliberately NOT selected) =='
SELECT id, full_name, email, created_at FROM users ORDER BY id LIMIT 5;
SELECT id, user_id, company_name, job_title, status, application_date FROM applications ORDER BY id LIMIT 10;
SELECT i.id, a.company_name, i.interview_type, i.interview_date, i.result
FROM interviews i JOIN applications a ON a.id = i.application_id
ORDER BY i.interview_date LIMIT 10;

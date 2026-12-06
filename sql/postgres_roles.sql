-- Run as a PostgreSQL administrator after creating the database.
-- Change passwords before running. PostgreSQL role passwords are separate
-- from application login passwords stored in app_users.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'eds_readonly') THEN
        CREATE ROLE eds_readonly LOGIN PASSWORD 'CHANGE_THIS_READONLY';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'eds_analyst') THEN
        CREATE ROLE eds_analyst LOGIN PASSWORD 'CHANGE_THIS_ANALYST';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE eds_retail TO eds_readonly, eds_analyst;
GRANT USAGE ON SCHEMA public TO eds_readonly, eds_analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO eds_readonly, eds_analyst;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO eds_readonly, eds_analyst;

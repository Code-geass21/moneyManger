-- 001_core.sql: Users, settings, technical logs, human-readable audit log, worker job runs

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username        TEXT NOT NULL UNIQUE,
    display_name    TEXT NOT NULL,
    password_hash   TEXT NOT NULL,
    passcode_hash   TEXT,
    role            TEXT NOT NULL DEFAULT 'admin' CHECK (role IN ('admin', 'member')),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS setting (
    id              BIGSERIAL PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key             TEXT NOT NULL,
    value_json      JSONB NOT NULL,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, key)
);

CREATE TABLE IF NOT EXISTS app_logs (
    id              BIGSERIAL PRIMARY KEY,
    level           TEXT NOT NULL,
    logger_name     TEXT NOT NULL,
    request_id      TEXT,
    message         TEXT NOT NULL,
    context_json    JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_app_logs_created_at ON app_logs (created_at DESC);

CREATE TABLE IF NOT EXISTS audit_log (
    id              BIGSERIAL PRIMARY KEY,
    user_id         UUID REFERENCES users(id) ON DELETE SET NULL,
    entity_type     TEXT NOT NULL,
    entity_id       TEXT,
    action          TEXT NOT NULL,
    summary_text    TEXT NOT NULL,
    old_value_json  JSONB,
    new_value_json  JSONB,
    request_id      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_log_user_created ON audit_log (user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_log_entity ON audit_log (entity_type, action);

CREATE TABLE IF NOT EXISTS job_run (
    id              BIGSERIAL PRIMARY KEY,
    job_name        TEXT NOT NULL,
    status          TEXT NOT NULL CHECK (status IN ('running', 'success', 'failed', 'skipped')),
    started_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at     TIMESTAMPTZ,
    items_processed INTEGER NOT NULL DEFAULT 0,
    summary_text    TEXT,
    error_text      TEXT
);
CREATE INDEX IF NOT EXISTS idx_job_run_name_started ON job_run (job_name, started_at DESC);

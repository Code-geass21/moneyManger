-- 005_extensions.sql: Custom fields, decision goals & monthly scoring, dual-location backup runs

CREATE TABLE IF NOT EXISTS custom_field_def (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    field_key       TEXT NOT NULL,
    label           TEXT NOT NULL,
    data_type       TEXT NOT NULL CHECK (data_type IN ('text', 'number', 'date', 'boolean', 'select')),
    options_json    JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_required     BOOLEAN NOT NULL DEFAULT FALSE,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, field_key)
);

CREATE TABLE IF NOT EXISTS decision_goal (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title               TEXT NOT NULL,
    rationale           TEXT,
    metric_type         TEXT NOT NULL CHECK (metric_type IN ('max_category_spend', 'min_savings_rate', 'max_total_expense', 'min_income')),
    category_id         UUID REFERENCES category(id) ON DELETE SET NULL,
    account_id          UUID REFERENCES account(id) ON DELETE SET NULL,
    target_value_minor  BIGINT,
    target_percent      NUMERIC(6, 2),
    start_month         TEXT NOT NULL,
    end_month           TEXT,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS goal_evaluation (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id             UUID NOT NULL REFERENCES decision_goal(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    month_key           TEXT NOT NULL,
    actual_value_minor  BIGINT,
    actual_percent      NUMERIC(6, 2),
    effectiveness_score NUMERIC(5, 2) NOT NULL CHECK (effectiveness_score BETWEEN 0 AND 100),
    status              TEXT NOT NULL CHECK (status IN ('met', 'partial', 'missed')),
    insight_text        TEXT NOT NULL,
    evaluated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (goal_id, month_key)
);

CREATE TABLE IF NOT EXISTS backup_run (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID REFERENCES users(id) ON DELETE SET NULL,
    trigger_type        TEXT NOT NULL CHECK (trigger_type IN ('scheduled', 'manual')),
    primary_path        TEXT,
    secondary_path      TEXT,
    primary_status      TEXT NOT NULL DEFAULT 'pending',
    secondary_status    TEXT NOT NULL DEFAULT 'skipped',
    size_bytes          BIGINT,
    error_text          TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

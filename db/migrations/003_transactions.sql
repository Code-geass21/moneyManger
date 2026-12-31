-- 003_transactions.sql: Repeat rules, ledger transactions, tags, repeat execution tracking

CREATE TABLE IF NOT EXISTS repeat_rule (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    frequency       TEXT NOT NULL CHECK (frequency IN ('daily', 'weekly', 'biweekly', 'monthly', 'quarterly', 'yearly')),
    interval_count  INTEGER NOT NULL DEFAULT 1 CHECK (interval_count >= 1),
    next_run_date   DATE NOT NULL,
    end_date        DATE,
    template_json   JSONB NOT NULL,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    last_run_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS transactions (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id              UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    txn_type             TEXT NOT NULL CHECK (txn_type IN ('income', 'expense', 'transfer', 'balance_correction')),
    account_id           UUID NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
    to_account_id        UUID REFERENCES account(id) ON DELETE RESTRICT,
    category_id          UUID REFERENCES category(id) ON DELETE SET NULL,
    currency_id          UUID NOT NULL REFERENCES currency(id) ON DELETE RESTRICT,
    amount_minor         BIGINT NOT NULL,
    main_amount_minor    BIGINT NOT NULL,
    fx_rate              NUMERIC(18, 8) NOT NULL DEFAULT 1.0,
    fx_source            TEXT NOT NULL DEFAULT 'manual',
    occurred_at          TIMESTAMPTZ NOT NULL,
    local_date           DATE NOT NULL,
    note                 TEXT,
    description          TEXT,
    latitude             DOUBLE PRECISION,
    longitude            DOUBLE PRECISION,
    place_name           TEXT,
    custom_fields        JSONB NOT NULL DEFAULT '{}'::jsonb,
    linked_fee_txn_id    UUID REFERENCES transactions(id) ON DELETE SET NULL,
    repeat_rule_id       UUID REFERENCES repeat_rule(id) ON DELETE SET NULL,
    installment_group_id UUID,
    installment_index    SMALLINT,
    installment_total    SMALLINT,
    legacy_uid           TEXT,
    deleted_at           TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_txn_user_date
    ON transactions (user_id, local_date DESC) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_txn_account
    ON transactions (user_id, account_id) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_txn_to_account
    ON transactions (user_id, to_account_id) WHERE to_account_id IS NOT NULL AND deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_txn_category
    ON transactions (user_id, category_id) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_txn_geo
    ON transactions (user_id, latitude, longitude)
    WHERE latitude IS NOT NULL AND longitude IS NOT NULL AND deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_txn_custom_fields_gin
    ON transactions USING GIN (custom_fields);
CREATE UNIQUE INDEX IF NOT EXISTS uq_txn_legacy_uid
    ON transactions (user_id, legacy_uid) WHERE legacy_uid IS NOT NULL;

CREATE TABLE IF NOT EXISTS tag (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    color           TEXT NOT NULL DEFAULT '#64748b',
    is_deleted      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, name)
);

CREATE TABLE IF NOT EXISTS transaction_tag (
    transaction_id  UUID NOT NULL REFERENCES transactions(id) ON DELETE CASCADE,
    tag_id          UUID NOT NULL REFERENCES tag(id) ON DELETE CASCADE,
    PRIMARY KEY (transaction_id, tag_id)
);

CREATE TABLE IF NOT EXISTS repeat_execution (
    repeat_rule_id  UUID NOT NULL REFERENCES repeat_rule(id) ON DELETE CASCADE,
    scheduled_date  DATE NOT NULL,
    transaction_id  UUID REFERENCES transactions(id) ON DELETE SET NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (repeat_rule_id, scheduled_date)
);

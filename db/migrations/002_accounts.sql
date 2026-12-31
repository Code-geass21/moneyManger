-- 002_accounts.sql: Currencies, account groups, accounts (with profile icons/avatars), 2-level categories

CREATE TABLE IF NOT EXISTS currency (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    code            TEXT NOT NULL,
    symbol          TEXT NOT NULL,
    name            TEXT NOT NULL,
    decimals        SMALLINT NOT NULL DEFAULT 2 CHECK (decimals BETWEEN 0 AND 6),
    rate_to_main    NUMERIC(18, 8) NOT NULL DEFAULT 1.0,
    rate_source     TEXT NOT NULL DEFAULT 'manual',
    is_main         BOOLEAN NOT NULL DEFAULT FALSE,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, code)
);
CREATE UNIQUE INDEX IF NOT EXISTS uq_currency_user_main
    ON currency (user_id) WHERE is_main;

CREATE TABLE IF NOT EXISTS account_group (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    kind            TEXT NOT NULL DEFAULT 'cash' CHECK (kind IN ('cash', 'bank', 'card', 'investment', 'loan', 'other')),
    sort_order      INTEGER NOT NULL DEFAULT 0,
    is_deleted      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS account (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id                 UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    group_id                UUID NOT NULL REFERENCES account_group(id) ON DELETE RESTRICT,
    currency_id             UUID NOT NULL REFERENCES currency(id) ON DELETE RESTRICT,
    name                    TEXT NOT NULL,
    account_type            TEXT NOT NULL DEFAULT 'standard',
    icon_key                TEXT NOT NULL DEFAULT 'wallet',
    accent_color            TEXT NOT NULL DEFAULT '#42a5f5',
    avatar_attachment_id    UUID,
    include_in_net_worth    BOOLEAN NOT NULL DEFAULT TRUE,
    transfer_as_expense     BOOLEAN NOT NULL DEFAULT FALSE,
    credit_limit_minor      BIGINT,
    billing_cycle_day       SMALLINT CHECK (billing_cycle_day BETWEEN 1 AND 31),
    payment_due_day         SMALLINT CHECK (payment_due_day BETWEEN 1 AND 31),
    settlement_account_id   UUID REFERENCES account(id) ON DELETE SET NULL,
    auto_pay_enabled        BOOLEAN NOT NULL DEFAULT FALSE,
    note                    TEXT,
    sort_order              INTEGER NOT NULL DEFAULT 0,
    is_archived             BOOLEAN NOT NULL DEFAULT FALSE,
    is_deleted              BOOLEAN NOT NULL DEFAULT FALSE,
    legacy_uid              TEXT,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_account_user_group
    ON account (user_id, group_id) WHERE NOT is_deleted;
CREATE UNIQUE INDEX IF NOT EXISTS uq_account_legacy_uid
    ON account (user_id, legacy_uid) WHERE legacy_uid IS NOT NULL;

CREATE TABLE IF NOT EXISTS category (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    parent_id       UUID REFERENCES category(id) ON DELETE CASCADE,
    txn_type        TEXT NOT NULL CHECK (txn_type IN ('income', 'expense')),
    name            TEXT NOT NULL,
    icon_key        TEXT NOT NULL DEFAULT 'tag',
    accent_color    TEXT NOT NULL DEFAULT '#ef5350',
    sort_order      INTEGER NOT NULL DEFAULT 0,
    is_deleted      BOOLEAN NOT NULL DEFAULT FALSE,
    legacy_uid      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_category_user_type
    ON category (user_id, txn_type, parent_id) WHERE NOT is_deleted;
CREATE UNIQUE INDEX IF NOT EXISTS uq_category_legacy_uid
    ON category (user_id, legacy_uid) WHERE legacy_uid IS NOT NULL;

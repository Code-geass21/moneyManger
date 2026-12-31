-- 004_planning.sql: Budgets (overall & per-category), bookmarks, notes, attachments

CREATE TABLE IF NOT EXISTS budget (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id         UUID REFERENCES category(id) ON DELETE CASCADE,
    period_type         TEXT NOT NULL DEFAULT 'monthly' CHECK (period_type IN ('weekly', 'monthly', 'yearly')),
    period_key          TEXT NOT NULL DEFAULT 'default',
    amount_minor        BIGINT NOT NULL CHECK (amount_minor >= 0),
    carry_over_enabled  BOOLEAN NOT NULL DEFAULT FALSE,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Treats NULL category_id (overall budget) as equal so duplicates are rejected
CREATE UNIQUE INDEX IF NOT EXISTS uq_budget_user_cat_period
    ON budget (
        user_id,
        COALESCE(category_id, '00000000-0000-0000-0000-000000000000'::uuid),
        period_type,
        period_key
    );

CREATE TABLE IF NOT EXISTS bookmark (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    template_json   JSONB NOT NULL,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS note (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title           TEXT NOT NULL,
    body            TEXT NOT NULL DEFAULT '',
    pinned          BOOLEAN NOT NULL DEFAULT FALSE,
    deleted_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS attachment (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    entity_type     TEXT NOT NULL CHECK (entity_type IN ('transaction', 'account_avatar', 'note')),
    entity_id       UUID NOT NULL,
    original_name   TEXT NOT NULL,
    stored_path     TEXT NOT NULL,
    mime_type       TEXT NOT NULL,
    size_bytes      BIGINT NOT NULL CHECK (size_bytes >= 0),
    deleted_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_attachment_entity
    ON attachment (user_id, entity_type, entity_id) WHERE deleted_at IS NULL;

-- Link account profile avatars to attachment table once it exists
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_account_avatar_attachment'
    ) THEN
        ALTER TABLE account
            ADD CONSTRAINT fk_account_avatar_attachment
            FOREIGN KEY (avatar_attachment_id)
            REFERENCES attachment(id)
            ON DELETE SET NULL;
    END IF;
END $$;

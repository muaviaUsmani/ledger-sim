-- Session-one schema (D-005). Money is integer minor units; no floats anywhere.

CREATE TABLE IF NOT EXISTS accounts (
    id              bigint PRIMARY KEY,
    kind            text    NOT NULL CHECK (kind IN ('customer', 'merchant', 'external')),
    allow_overdraft boolean NOT NULL DEFAULT false,
    -- Used only by planted bug B3. Balance of record is SUM(entries.amount).
    cached_balance  bigint  NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS transfers (
    id              bigserial PRIMARY KEY,
    client_id       text NOT NULL,
    idempotency_key text NOT NULL,
    -- Fixed build default. Planted bug B1 removes this behind a flag.
    CONSTRAINT transfers_idem_uq UNIQUE (client_id, idempotency_key)
);

CREATE TABLE IF NOT EXISTS entries (
    id          bigserial PRIMARY KEY,
    transfer_id bigint NOT NULL REFERENCES transfers (id),
    account_id  bigint NOT NULL REFERENCES accounts (id),
    -- Signed: negative debits the account, positive credits it.
    amount      bigint NOT NULL CHECK (amount <> 0)
);

CREATE INDEX IF NOT EXISTS entries_account_idx  ON entries (account_id);
CREATE INDEX IF NOT EXISTS entries_transfer_idx ON entries (transfer_id);

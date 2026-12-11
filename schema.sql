-- Wiremit transfers schema (PostgreSQL)
CREATE TABLE customers (
    id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name  VARCHAR(120) NOT NULL CHECK (btrim(full_name) <> ''),
    email      VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE TABLE recipients (
    id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INTEGER      NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    full_name   VARCHAR(120) NOT NULL CHECK (btrim(full_name) <> ''),
    country     CHAR(2)      NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    UNIQUE (id, customer_id)          -- lets transfers prove recipient belongs to customer
);

CREATE TABLE transfers (
    id           INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id  INTEGER       NOT NULL REFERENCES customers(id),
    recipient_id INTEGER       NOT NULL,
    amount       NUMERIC(12,2) NOT NULL CHECK (amount > 0),
    fee          NUMERIC(12,2) NOT NULL CHECK (fee >= 0),
    total        NUMERIC(12,2) NOT NULL,
    status       VARCHAR(10)   NOT NULL DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED')),
    created_at   TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    CHECK (total = amount + fee),
    -- composite FK: the recipient must belong to the same customer
    FOREIGN KEY (recipient_id, customer_id) REFERENCES recipients (id, customer_id)
);

CREATE INDEX idx_transfers_customer_created ON transfers (customer_id, created_at DESC);
CREATE INDEX idx_transfers_status_created   ON transfers (status, created_at);

-- Bank accounts (one for now; more later with Plaid)
CREATE TABLE IF NOT EXISTS accounts (
    id   SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL              -- 'checking' or 'credit_card'
);

-- Every transaction
CREATE TABLE IF NOT EXISTS transactions (
    id              SERIAL PRIMARY KEY,
    account_id      INTEGER NOT NULL REFERENCES accounts(id),
    date            DATE NOT NULL,
    merchant        TEXT NOT NULL,      -- cleaned name, e.g. 'Amazon'
    amount_cents    INTEGER NOT NULL,   -- money spent, in cents
    category        TEXT NOT NULL,
    raw_description TEXT                -- original bank text, e.g. 'AMZN MKTP US*2K4'
);

CREATE INDEX IF NOT EXISTS idx_transactions_date     ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);

-- Monthly budget per category (used on Day 5)
CREATE TABLE IF NOT EXISTS budgets (
    category            TEXT PRIMARY KEY,
    monthly_limit_cents INTEGER NOT NULL
);
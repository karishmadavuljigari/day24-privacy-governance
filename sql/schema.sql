CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_name TEXT,
    customer_email TEXT,
    phone TEXT,
    country TEXT,
    order_date DATE,
    amount NUMERIC(12, 2),
    status TEXT NOT NULL,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE orders
ADD COLUMN IF NOT EXISTS currency_code TEXT;

CREATE TABLE IF NOT EXISTS rejected_rows (
    id BIGSERIAL PRIMARY KEY,
    file_line_number INTEGER NOT NULL,
    reason TEXT NOT NULL,
    row_data JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
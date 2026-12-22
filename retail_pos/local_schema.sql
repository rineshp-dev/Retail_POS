-- Local database schema: one SQLite file per POS terminal.
-- This database is private to the terminal and remains usable without the server.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS terminal_info (
    terminal_id TEXT PRIMARY KEY,
    terminal_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS product_cache (
    product_id TEXT PRIMARY KEY,
    sku TEXT NOT NULL,
    barcode TEXT,
    name TEXT NOT NULL,
    selling_price TEXT NOT NULL,
    tax_rate TEXT NOT NULL DEFAULT '10.00',
    is_active INTEGER NOT NULL DEFAULT 1,
    server_updated_at TEXT
);

CREATE TABLE IF NOT EXISTS local_sales (
    sale_id TEXT PRIMARY KEY,
    receipt_number TEXT NOT NULL UNIQUE,
    terminal_id TEXT NOT NULL,
    cashier_id TEXT NOT NULL,
    subtotal TEXT NOT NULL,
    discount_total TEXT NOT NULL DEFAULT '0.00',
    tax_total TEXT NOT NULL DEFAULT '0.00',
    grand_total TEXT NOT NULL,
    payment_status TEXT NOT NULL DEFAULT 'recorded',
    sync_status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS local_sale_items (
    sale_item_id TEXT PRIMARY KEY,
    sale_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    product_name_snapshot TEXT NOT NULL,
    sku_snapshot TEXT NOT NULL,
    quantity TEXT NOT NULL,
    unit_price TEXT NOT NULL,
    tax_rate TEXT NOT NULL,
    discount_amount TEXT NOT NULL DEFAULT '0.00',
    line_total TEXT NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES local_sales(sale_id)
);

CREATE TABLE IF NOT EXISTS local_payments (
    payment_id TEXT PRIMARY KEY,
    sale_id TEXT NOT NULL,
    method TEXT NOT NULL CHECK (method IN ('cash', 'card', 'eftpos', 'other')),
    amount TEXT NOT NULL,
    provider_reference TEXT,
    payment_status TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sale_id) REFERENCES local_sales(sale_id)
);

-- Transactional outbox: sale and outbox row must be committed in one SQLite transaction.
CREATE TABLE IF NOT EXISTS sync_outbox (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'in_progress', 'synced', 'failed')),
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    synced_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_outbox_status_created
    ON sync_outbox(status, created_at);

CREATE TABLE IF NOT EXISTS sync_cursor (
    cursor_name TEXT PRIMARY KEY,
    cursor_value TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

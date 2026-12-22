-- Apply to the central retail_pos MySQL database.
-- This schema supports safe retry of terminal events; it does not yet implement
-- the sync API or import sales.
CREATE TABLE IF NOT EXISTS pos_terminals (
    terminal_id CHAR(36) PRIMARY KEY,
    terminal_name VARCHAR(120) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_seen_at DATETIME(6) NULL,
    registered_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
);

CREATE TABLE IF NOT EXISTS sync_inbox (
    event_id CHAR(36) PRIMARY KEY,
    terminal_id CHAR(36) NOT NULL,
    event_type VARCHAR(60) NOT NULL,
    aggregate_id CHAR(36) NOT NULL,
    payload_json JSON NOT NULL,
    received_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    processing_status ENUM('received', 'processed', 'rejected') NOT NULL DEFAULT 'received',
    processing_error TEXT NULL,
    INDEX idx_sync_inbox_terminal_received (terminal_id, received_at),
    CONSTRAINT fk_sync_inbox_terminal
      FOREIGN KEY (terminal_id) REFERENCES pos_terminals(terminal_id)
);

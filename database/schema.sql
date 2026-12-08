
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT NOT NULL,
    seller_gstin TEXT,
    buyer_gstin TEXT,
    invoice_date TEXT,
    due_date TEXT,
    taxable_amount REAL,
    tax_amount REAL,
    total_amount REAL,
    extraction_status TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS funded_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT NOT NULL,
    seller_gstin TEXT NOT NULL,
    buyer_gstin TEXT NOT NULL,
    total_amount REAL NOT NULL,
    funding_status TEXT DEFAULT 'FUNDED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(seller_gstin, invoice_number)
);

CREATE TABLE IF NOT EXISTS gst_records (
    gstin TEXT PRIMARY KEY,
    business_name TEXT,
    status TEXT,
    compliance_status TEXT
);

CREATE TABLE IF NOT EXISTS repayment_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_gstin TEXT NOT NULL,
    repayment_date TEXT,
    amount_due REAL,
    amount_paid REAL,
    repayment_status TEXT
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT,
    risk_score INTEGER,
    decision TEXT,
    risk_flags TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

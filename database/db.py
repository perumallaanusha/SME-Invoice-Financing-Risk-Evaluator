
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "invoice_risk.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:

        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)
                

        # Fictional previously funded invoice for duplicate testing.
        connection.execute(
            """
            INSERT OR IGNORE INTO funded_invoices
            (invoice_number, seller_gstin, buyer_gstin,
             total_amount, funding_status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "INV-2026-002",
                "36ABCDE1234F1Z5",
                "29PQRSX5678G1Z2",
                354000,
                "FUNDED"
            )
        )

        # Import the synthetic GST records into SQLite.
        import json

        gst_file = BASE_DIR / "data" / "mock_gst_records.json"

        records = json.loads(
            gst_file.read_text(encoding="utf-8")
        )

        for record in records:
            connection.execute(
                """
                INSERT OR REPLACE INTO gst_records
                (gstin, business_name, status, compliance_status)
                VALUES (?, ?, ?, ?)
                """,
                (
                    record["gstin"],
                    record["business_name"],
                    record["status"],
                    record["compliance_status"]
                )
            )

    print("SQLite database initialized successfully!")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()


import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from database.db import get_connection


MOCK_REPAYMENTS = [
    # ABC Traders: good repayment history
    ("36ABCDE1234F1Z5", "2026-07-15", 100000, 100000, "ON_TIME"),
    ("36ABCDE1234F1Z5", "2026-08-15", 120000, 120000, "ON_TIME"),
    ("36ABCDE1234F1Z5", "2026-09-15", 90000, 90000, "ON_TIME"),
    ("36ABCDE1234F1Z5", "2026-10-15", 150000, 150000, "ON_TIME"),
    ("36ABCDE1234F1Z5", "2026-11-15", 110000, 110000, "ON_TIME"),
    ("36ABCDE1234F1Z5", "2026-12-05", 130000, 130000, "ON_TIME"),

    # Demo Supplies: poor repayment history
    ("27LMNOP1234A1Z5", "2026-07-15", 100000, 70000, "LATE"),
    ("27LMNOP1234A1Z5", "2026-08-15", 120000, 60000, "LATE"),
    ("27LMNOP1234A1Z5", "2026-09-15", 90000, 0, "DEFAULTED"),
    ("27LMNOP1234A1Z5", "2026-10-15", 150000, 50000, "LATE"),
    ("27LMNOP1234A1Z5", "2026-11-15", 110000, 0, "DEFAULTED"),
    ("27LMNOP1234A1Z5", "2026-12-05", 130000, 80000, "LATE"),

    # Test Manufacturing: mixed repayment history
    ("33ABCDE1234F1Z8", "2026-07-15", 100000, 100000, "ON_TIME"),
    ("33ABCDE1234F1Z8", "2026-08-15", 120000, 90000, "LATE"),
    ("33ABCDE1234F1Z8", "2026-09-15", 90000, 90000, "ON_TIME"),
    ("33ABCDE1234F1Z8", "2026-10-15", 150000, 100000, "LATE"),
    ("33ABCDE1234F1Z8", "2026-11-15", 110000, 110000, "ON_TIME"),
    ("33ABCDE1234F1Z8", "2026-12-05", 130000, 100000, "LATE"),
]


def seed_repayment_history():
    with get_connection() as connection:
        existing_records = connection.execute(
            "SELECT COUNT(*) FROM repayment_history"
        ).fetchone()[0]

        if existing_records > 0:
            print("Repayment history already exists. Skipping seed.")
            return

        connection.executemany(
            """
            INSERT INTO repayment_history (
                vendor_gstin,
                repayment_date,
                amount_due,
                amount_paid,
                repayment_status
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            MOCK_REPAYMENTS
        )

        connection.commit()

    print("Mock repayment history inserted successfully!")
    print(f"Total repayment records: {len(MOCK_REPAYMENTS)}")


def analyze_repayment_history(vendor_gstin):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT amount_due, amount_paid, repayment_status
            FROM repayment_history
            WHERE vendor_gstin = ?
            ORDER BY repayment_date
            """,
            (vendor_gstin,)
        ).fetchall()

    if not rows:
        return {
            "vendor_gstin": vendor_gstin,
            "records_found": 0,
            "risk_level": "UNKNOWN",
            "risk_flag": True,
            "reason": "No repayment history available."
        }

    total_records = len(rows)
    on_time = sum(
        row["repayment_status"] == "ON_TIME" for row in rows
    )
    late = sum(
        row["repayment_status"] == "LATE" for row in rows
    )
    defaulted = sum(
        row["repayment_status"] == "DEFAULTED" for row in rows
    )

    total_due = sum(row["amount_due"] or 0 for row in rows)
    total_paid = sum(row["amount_paid"] or 0 for row in rows)

    repayment_ratio = (
        total_paid / total_due if total_due > 0 else 0
    )

    if defaulted > 0 or repayment_ratio < 0.70:
        risk_level = "HIGH"
    elif late > 0 or repayment_ratio < 0.95:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "vendor_gstin": vendor_gstin,
        "records_found": total_records,
        "on_time_payments": on_time,
        "late_payments": late,
        "defaulted_payments": defaulted,
        "total_due": round(total_due, 2),
        "total_paid": round(total_paid, 2),
        "repayment_ratio": round(repayment_ratio, 2),
        "risk_level": risk_level,
        "risk_flag": risk_level == "HIGH",
    }


if __name__ == "__main__":
    seed_repayment_history()

    print("\nREPAYMENT ANALYSIS")
    print("=" * 50)

    test_vendors = [
        "36ABCDE1234F1Z5",
        "27LMNOP1234A1Z5",
        "33ABCDE1234F1Z8",
        "UNKNOWN-GSTIN"
    ]

    for gstin in test_vendors:
        print(f"\nVendor: {gstin}")
        print(analyze_repayment_history(gstin))

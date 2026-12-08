
import sqlite3
from pathlib import Path

import sys
sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent)
)

from database.db import get_connection


def check_duplicate(invoice):
    """
    Check an extracted invoice against previously funded invoices.

    CONFIRMED_DUPLICATE:
        Same seller GSTIN and invoice number.

    POTENTIAL_AMOUNT_MATCH:
        Same seller, buyer and amount but a different invoice number.

    CLEAR:
        No matching funded invoice found.

    UNABLE_TO_CHECK:
        Required details are missing or database is unavailable.
    """

    seller_gstin = invoice.get("seller_gstin")
    buyer_gstin = invoice.get("buyer_gstin")
    invoice_number = invoice.get("invoice_number")
    total_amount = invoice.get("total_amount")

    if not all([seller_gstin, buyer_gstin, invoice_number]):
        return {
            "status": "UNABLE_TO_CHECK",
            "risk_flag": True,
            "reason": "Required invoice details are missing."
        }

    if total_amount is None:
        return {
            "status": "UNABLE_TO_CHECK",
            "risk_flag": True,
            "reason": "Invoice amount is missing."
        }

    try:
        with get_connection() as connection:

            # Check exact invoice number and seller.
            exact_match = connection.execute(
                """
                SELECT * FROM funded_invoices
                WHERE seller_gstin = ?
                AND invoice_number = ?
                AND funding_status = 'FUNDED'
                """,
                (seller_gstin, invoice_number)
            ).fetchone()

            if exact_match:
                return {
                    "status": "CONFIRMED_DUPLICATE",
                    "risk_flag": True,
                    "reason": "Previously funded invoice number found.",
                    "matched_invoice": dict(exact_match)
                }

            # Check identical amount for the same seller and buyer.
            amount_match = connection.execute(
                """
                SELECT * FROM funded_invoices
                WHERE seller_gstin = ?
                AND buyer_gstin = ?
                AND total_amount = ?
                AND invoice_number != ?
                AND funding_status = 'FUNDED'
                """,
                (
                    seller_gstin,
                    buyer_gstin,
                    total_amount,
                    invoice_number
                )
            ).fetchone()

            if amount_match:
                return {
                    "status": "POTENTIAL_AMOUNT_MATCH",
                    "risk_flag": True,
                    "reason": (
                        "Same seller, buyer and amount found "
                        "under a different invoice number."
                    ),
                    "matched_invoice": dict(amount_match)
                }

            return {
                "status": "CLEAR",
                "risk_flag": False,
                "reason": "No matching funded invoice found."
            }

    except sqlite3.Error as error:
        return {
            "status": "UNABLE_TO_CHECK",
            "risk_flag": True,
            "reason": f"Database verification unavailable: {error}"
        }


if __name__ == "__main__":

    test_invoices = [
        {
            "invoice_number": "INV-2026-001",
            "seller_gstin": "36ABCDE1234F1Z5",
            "buyer_gstin": "29PQRSX5678G1Z2",
            "total_amount": 590000
        },
        {
            "invoice_number": "INV-2026-002",
            "seller_gstin": "36ABCDE1234F1Z5",
            "buyer_gstin": "29PQRSX5678G1Z2",
            "total_amount": 354000
        },
        {
            "invoice_number": "INV-2026-003",
            "seller_gstin": "36ABCDE1234F1Z5",
            "buyer_gstin": "29PQRSX5678G1Z2",
            "total_amount": 354000
        }
    ]

    for invoice in test_invoices:
        print("\nTesting:", invoice["invoice_number"])
        print(check_duplicate(invoice))

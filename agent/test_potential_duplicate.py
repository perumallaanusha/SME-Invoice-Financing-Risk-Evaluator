
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from agent.duplicate_checker import check_duplicate


def test_potential_duplicate():

    # Different invoice number, but same seller, buyer and amount
    test_invoice = {
        "invoice_number": "INV-2026-TEST-004",
        "seller_gstin": "36ABCDE1234F1Z5",
        "buyer_gstin": "29PQRSX5678G1Z2",
        "total_amount": 354000
    }

    result = check_duplicate(test_invoice)

    print("\n" + "=" * 55)
    print("POTENTIAL DUPLICATE TEST")
    print("=" * 55)

    print("Test invoice:", test_invoice["invoice_number"])
    print("Amount: ₹", test_invoice["total_amount"])
    print("Duplicate result:", result)

    assert result["status"] == "POTENTIAL_AMOUNT_MATCH", (
        "Expected POTENTIAL_AMOUNT_MATCH, "
        f"but received {result['status']}"
    )

    assert result["risk_flag"] is True

    print("\nTEST PASSED!")
    print("Potential duplicate amount match detected correctly.")


if __name__ == "__main__":
    test_potential_duplicate()

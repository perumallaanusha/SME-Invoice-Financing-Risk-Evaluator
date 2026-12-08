
import json
import re
from pathlib import Path

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "mock_gst_records.json"
)


def validate_gstin_format(gstin):
    """Check the basic 15-character GSTIN structure."""

    if not isinstance(gstin, str):
        return False

    pattern = (
        r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]"
        r"[1-9A-Z]Z[0-9A-Z]$"
    )

    return bool(re.fullmatch(pattern, gstin.strip().upper()))


def load_gst_records():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def verify_gstin(gstin):
    gstin = gstin.strip().upper() if isinstance(gstin, str) else ""

    if not validate_gstin_format(gstin):
        return {
            "valid_format": False,
            "found": False,
            "status": "Invalid GSTIN Format",
            "risk_flag": True
        }

    try:
        records = load_gst_records()

        for record in records:
            if record["gstin"] == gstin:
                return {
                    "valid_format": True,
                    "found": True,
                    "business_name": record["business_name"],
                    "status": record["status"],
                    "compliance_status": record["compliance_status"],
                    "risk_flag": (
                        record["status"] != "Active"
                        or record["compliance_status"] != "Compliant"
                    )
                }

        return {
            "valid_format": True,
            "found": False,
            "status": "GSTIN Not Found",
            "risk_flag": True
        }

    except (OSError, json.JSONDecodeError, KeyError):
        return {
            "valid_format": True,
            "found": False,
            "status": "Verification Unavailable",
            "risk_flag": True
        }


if __name__ == "__main__":
    test_gstins = [
        "36ABCDE1234F1Z5",
        "29PQRSX5678G1Z2",
        "INVALID-GSTIN",
        "27LMNOP1234A1Z5"
    ]

    for gstin in test_gstins:
        print(f"\nGSTIN: {gstin}")
        print(verify_gstin(gstin))


from agent.risk_scorer import calculate_risk_score


GST_GOOD = {
    "format_valid": True,
    "found": True,
    "status": "Active",
    "compliance_status": "Compliant"
}

DUPLICATE_CLEAR = {"status": "CLEAR"}

BANK_LOW = {
    "status": "SUCCESS",
    "risk_level": "LOW"
}

INVOICE_COMPLETE = {
    "invoice_number": "INV-2026-001",
    "seller_gstin": "36ABCDE1234F1Z5",
    "buyer_gstin": "29PQRSX5678G1Z2",
    "invoice_date": "2026-12-01",
    "due_date": "2027-01-30",
    "total_amount": 400000
}


def test_repayment_categories():
    expected = {
        "LOW": (0, "LOW"),
        "MEDIUM": (10, "LOW"),
        "HIGH": (20, "LOW"),
        "UNKNOWN": (10, "LOW")
    }

    for repayment_level, (expected_score, expected_band) in expected.items():
        result = calculate_risk_score(
            GST_GOOD,
            DUPLICATE_CLEAR,
            {"risk_level": repayment_level},
            INVOICE_COMPLETE,
            BANK_LOW
        )

        assert result["risk_score"] == expected_score
        assert result["risk_band"] == expected_band



def test_risk_band_boundaries():
    test_cases = [
        # Expected score, expected band, GST, duplicate, repayment, bank
        (
            0, "LOW",
            GST_GOOD,
            {"status": "CLEAR"},
            {"risk_level": "LOW"},
            BANK_LOW
        ),
        (
            30, "LOW",
            {"format_valid": False},
            {"status": "UNABLE_TO_CHECK"},
            {"risk_level": "LOW"},
            BANK_LOW
        ),
        (
            32, "MEDIUM",
            {
                "format_valid": True,
                "found": False,
                "status": "Verification Unavailable"
            },
            {"status": "CLEAR"},
            {"risk_level": "HIGH"},
            BANK_LOW
        ),
        (
            60, "MEDIUM",
            GST_GOOD,
            {"status": "CONFIRMED_DUPLICATE"},
            {"risk_level": "HIGH"},
            {"status": "SUCCESS", "risk_level": "HIGH"}
        ),
        
(
    80, "HIGH",
    {"format_valid": False},
    {"status": "CONFIRMED_DUPLICATE"},
    {"risk_level": "HIGH"},
    {"status": "SUCCESS", "risk_level": "HIGH"}
)

    ]

    for score, band, gst, duplicate, repayment, bank in test_cases:
        result = calculate_risk_score(
            gst,
            duplicate,
            repayment,
            INVOICE_COMPLETE,
            bank
        )

        assert result["risk_score"] == score
        assert result["risk_band"] == band


def test_bank_ledger_risk_points():
    expected = {
        "LOW": 0,
        "MEDIUM": 8,
        "HIGH": 15,
        "UNKNOWN": 8
    }

    for bank_level, expected_points in expected.items():
        status = "SUCCESS" if bank_level != "UNKNOWN" else "NO_DATA"

        result = calculate_risk_score(
            GST_GOOD,
            DUPLICATE_CLEAR,
            {"risk_level": "LOW"},
            INVOICE_COMPLETE,
            {"status": status, "risk_level": bank_level}
        )

        assert result["risk_score"] == expected_points


def test_missing_bank_data_fails_safely():
    result = calculate_risk_score(
        GST_GOOD,
        DUPLICATE_CLEAR,
        {"risk_level": "LOW"},
        INVOICE_COMPLETE
    )

    assert result["risk_score"] == 8
    assert result["risk_band"] == "LOW"
    assert "Bank ledger verification unavailable" in result["risk_flags"]

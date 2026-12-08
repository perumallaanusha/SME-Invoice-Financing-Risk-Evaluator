
from agent.decision_engine import make_financing_decision

gst_good = {
    "format_valid": True,
    "found": True,
    "status": "Active",
    "compliance_status": "Compliant"
}

duplicate_clear = {"status": "CLEAR"}

bank_good = {
    "status": "SUCCESS",
    "risk_level": "LOW"
}
repayment_good = {
    "risk_level": "LOW"
}


def run_decision_test(score, band, gst, duplicate):
    risk = {
        "risk_score": score,
        "risk_band": band,
        "risk_flags": []
    }

    return make_financing_decision(
    risk,
    gst,
    duplicate,
    bank_good,
    repayment_good
)


def test_low_risk_approved():
    result = run_decision_test(
        5, "LOW", gst_good, duplicate_clear
    )

    assert result["decision"] == "APPROVE"
    assert result["recommended_annual_rate_percent"] == 12.0


def test_medium_risk_requires_review():
    result = run_decision_test(
        17, "MEDIUM", gst_good, duplicate_clear
    )

    assert result["decision"] == "REVIEW"
    assert result["recommended_annual_rate_percent"] is None


def test_high_risk_rejected():
    result = run_decision_test(
        30, "HIGH", gst_good, duplicate_clear
    )

    assert result["decision"] == "REJECT"
    assert result["recommended_annual_rate_percent"] is None


def test_confirmed_duplicate_rejected():
    result = run_decision_test(
        5,
        "LOW",
        gst_good,
        {"status": "CONFIRMED_DUPLICATE"}
    )

    assert result["decision"] == "REJECT"


def test_gst_verification_unavailable_requires_review():
    gst_unavailable = {
        "format_valid": True,
        "found": False,
        "status": "Verification Unavailable",
        "compliance_status": None
    }

    result = run_decision_test(
        5, "LOW", gst_unavailable, duplicate_clear
    )

    assert result["decision"] == "REVIEW"
def test_unknown_repayment_history_requires_review():
    risk = {
        "risk_score": 5,
        "risk_band": "LOW",
        "risk_flags": ["Repayment history unavailable"]
    }

    repayment_unknown = {
        "risk_level": "UNKNOWN"
    }

    result = make_financing_decision(
        risk,
        gst_good,
        duplicate_clear,
        bank_good,
        repayment_unknown
    )

    assert result["decision"] == "REVIEW"
    assert result["recommended_annual_rate_percent"] is None
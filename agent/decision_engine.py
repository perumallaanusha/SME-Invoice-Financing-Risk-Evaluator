
def make_financing_decision(
    risk_result,
    gst_result,
    duplicate_result,
    bank_ledger_result=None,
    repayment_result=None
):
    """
    Determine financing decision and illustrative annual rate.
    Missing verification data must never result in approval.
    """

    score = risk_result.get("risk_score", 100)
    risk_band = risk_result.get("risk_band", "HIGH")

    gst_status = gst_result.get("status")
    compliance_status = gst_result.get("compliance_status")
    duplicate_status = duplicate_result.get("status")

    if bank_ledger_result is None:
        bank_ledger_result = {
            "status": "UNAVAILABLE",
            "risk_level": "UNKNOWN"
        }

    if repayment_result is None:
        repayment_result = {
            "risk_level": "UNKNOWN"
        }

    bank_status = bank_ledger_result.get("status")
    bank_risk = bank_ledger_result.get("risk_level")
    repayment_risk = repayment_result.get("risk_level")

    risk_flags = list(risk_result.get("risk_flags", []))

    # 1. Hard rejection conditions
    if duplicate_status == "CONFIRMED_DUPLICATE":
        decision = "REJECT"
        reason = "Invoice was previously funded."

    elif (
        gst_result.get("format_valid") is False
        or gst_status in ["Cancelled", "Suspended"]
        or compliance_status == "Non-Compliant"
    ):
        decision = "REJECT"
        reason = "Invalid GSTIN or serious GST compliance issue."

    # 2. Verification failures require manual review
    elif (
        duplicate_status == "UNABLE_TO_CHECK"
        or gst_status == "Verification Unavailable"
        or not gst_result.get("found", False)
        or compliance_status is None
        or bank_status != "SUCCESS"
        or bank_risk == "UNKNOWN"
        or repayment_risk == "UNKNOWN"
    ):
        decision = "REVIEW"
        reason = "One or more verification checks could not be completed."

    # 3. Risk-based decision
    elif score > 25:
        decision = "REJECT"
        reason = "High risk score exceeds the demonstration threshold."

    elif bank_risk == "HIGH":
        decision = "REVIEW"
        reason = "High bank ledger risk requires manual underwriting review."

    elif repayment_risk == "HIGH":
        decision = "REVIEW"
        reason = "Poor repayment history requires manual underwriting review."

    elif score <= 10:
        decision = "APPROVE"
        reason = "Low risk score and verification checks passed."

    else:
        decision = "REVIEW"
        reason = "Moderate risk requires manual underwriting review."

    # 4. Illustrative annual discounting rates
    discount_rates = {
        "LOW": 12.0,
        "MEDIUM": 16.0,
        "HIGH": 22.0
    }

    discounting_rate = discount_rates.get(risk_band)

    if decision != "APPROVE":
        discounting_rate = None

    return {
        "decision": decision,
        "reason": reason,
        "risk_score": score,
        "risk_band": risk_band,
        "recommended_annual_rate_percent": discounting_rate,
        "risk_flags": risk_flags
    }

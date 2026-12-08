
def calculate_risk_score(
    gst_result,
    duplicate_result,
    repayment_result,
    invoice,
    bank_ledger_result=None
):
    """
    Calculate an illustrative invoice financing risk score.
    Higher score means higher risk.
    Maximum score: 100.

    Bank ledger values are heuristic indicators, not calibrated
    probabilities of default.
    """

    score = 0
    risk_flags = []

    if bank_ledger_result is None:
        bank_ledger_result = {
            "status": "UNAVAILABLE",
            "risk_level": "UNKNOWN"
        }

    # 1. GST verification: Maximum 20 points
    if not gst_result.get("format_valid", False):
        score += 20
        risk_flags.append("Invalid GSTIN format")

    elif (
        not gst_result.get("found", False)
        or gst_result.get("status") == "Verification Unavailable"
    ):
        score += 12
        risk_flags.append("GST verification unavailable")

    elif (
        gst_result.get("status") != "Active"
        or gst_result.get("compliance_status") != "Compliant"
    ):
        score += 20
        risk_flags.append("GST status or compliance issue")

    # 2. Duplicate detection: Maximum 25 points
    duplicate_status = duplicate_result.get("status")

    if duplicate_status == "CONFIRMED_DUPLICATE":
        score += 25
        risk_flags.append("Confirmed previously funded invoice")

    elif duplicate_status == "POTENTIAL_AMOUNT_MATCH":
        score += 15
        risk_flags.append("Potential duplicate amount match")

    elif duplicate_status == "UNABLE_TO_CHECK":
        score += 10
        risk_flags.append("Duplicate verification unavailable")

    # 3. Repayment history: Maximum 20 points
    repayment_risk = repayment_result.get("risk_level")

    if repayment_risk == "HIGH":
        score += 20
        risk_flags.append("Poor repayment history")

    elif repayment_risk == "MEDIUM":
        score += 10
        risk_flags.append("Delayed repayment history")

    elif repayment_risk == "UNKNOWN":
        score += 10
        risk_flags.append("Repayment history unavailable")

    # 4. Bank ledger analysis: Maximum 15 points
    bank_status = bank_ledger_result.get("status")
    bank_risk = bank_ledger_result.get("risk_level")

    if bank_status != "SUCCESS" or bank_risk == "UNKNOWN":
        score += 8
        risk_flags.append("Bank ledger verification unavailable")

    elif bank_risk == "HIGH":
        score += 15
        risk_flags.append("High bank ledger risk")

    elif bank_risk == "MEDIUM":
        score += 8
        risk_flags.append("Moderate bank ledger risk")

    # LOW bank ledger risk adds zero points.

    # 5. Invoice amount: Maximum 10 points
    amount = invoice.get("total_amount", 0)

    if not isinstance(amount, (int, float)) or amount <= 0:
        score += 10
        risk_flags.append("Invalid invoice amount")

    elif amount > 1000000:
        score += 10
        risk_flags.append("High invoice amount")

    elif amount > 500000:
        score += 5
        risk_flags.append("Moderately high invoice amount")

    # 6. Invoice completeness: Maximum 10 points
    required_fields = [
        "invoice_number",
        "seller_gstin",
        "buyer_gstin",
        "invoice_date",
        "due_date",
        "total_amount"
    ]

    missing_fields = [
        field for field in required_fields
        if invoice.get(field) in (None, "")
    ]

    if missing_fields:
        score += 10
        risk_flags.append(
            "Missing invoice fields: " + ", ".join(missing_fields)
        )

    score = min(score, 100)

    risk_band = (
        "LOW" if score <= 30
        else "MEDIUM" if score <= 60
        else "HIGH"
    )

    return {
        "risk_score": score,
        "risk_flags": risk_flags,
        "risk_band": risk_band
    }

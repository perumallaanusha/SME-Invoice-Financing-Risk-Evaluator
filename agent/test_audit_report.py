
from pathlib import Path

from agent.audit_report import generate_audit_report


def test_audit_report_generation():
    invoice = {
        "invoice_number": "INV-2026-TEST-REPORT",
        "seller_gstin": "36ABCDE1234F1Z5",
        "buyer_gstin": "29PQRSX5678G1Z2",
        "invoice_date": "2026-12-01",
        "due_date": "2027-01-30",
        "taxable_amount": 500000,
        "tax_amount": 90000,
        "total_amount": 590000
    }

    gst_result = {
        "format_valid": True,
        "found": True,
        "business_name": "ABC Traders",
        "status": "Active",
        "compliance_status": "Compliant"
    }

    duplicate_result = {
        "status": "CLEAR",
        "reason": "No matching funded invoice found."
    }

    repayment_result = {
        "records_found": 6,
        "on_time_payments": 6,
        "late_payments": 0,
        "defaulted_payments": 0,
        "total_due": 700000,
        "total_paid": 700000,
        "repayment_ratio": 1.0,
        "risk_level": "LOW"
    }

    bank_ledger_result = {
        "status": "SUCCESS",
        "risk_level": "LOW",
        "default_probability": 0.0,
        "months_analyzed": 6,
        "total_credits": 1700000,
        "total_debits": 1200000,
        "net_cash_flow": 500000,
        "average_closing_balance": 276666.67,
        "negative_balance_months": 0,
        "risk_flags": []
    }

    risk_result = {
        "risk_score": 5,
        "risk_band": "LOW",
        "risk_flags": ["Moderately high invoice amount"]
    }

    decision_result = {
        "decision": "APPROVE",
        "reason": "Low risk score and verification checks passed.",
        "recommended_annual_rate_percent": 12.0,
        "risk_flags": ["Moderately high invoice amount"]
    }

    report_path = generate_audit_report(
        invoice,
        gst_result,
        duplicate_result,
        repayment_result,
        risk_result,
        decision_result,
        bank_ledger_result=bank_ledger_result
    )

    assert report_path is not None

    pdf_path = Path(report_path)

    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 0
    assert pdf_path.read_bytes().startswith(b"%PDF")

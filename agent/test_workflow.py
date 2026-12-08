
from pathlib import Path

import pytest

from agent.workflow import run_invoice_evaluation


ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLES_DIR = ROOT_DIR / "samples"


@pytest.mark.parametrize(
    "filename, expected_invoice, expected_decision",
    [
        ("valid_invoice.pdf", "INV-2026-001", "APPROVE"),
        ("duplicate_invoice.pdf", "INV-2026-002", "REJECT"),
        ("invalid_gstin_invoice.pdf", "INV-2026-003", "REJECT"),
    ]
)
def test_invoice_evaluation_workflow(
    filename,
    expected_invoice,
    expected_decision
):
    pdf_path = SAMPLES_DIR / filename

    assert pdf_path.exists(), f"Sample invoice not found: {filename}"

    result = run_invoice_evaluation(str(pdf_path))

    assert result.get("error") is None, (
        f"Workflow failed for {filename}: {result.get('error')}"
    )

    assert result["invoice"]["invoice_number"] == expected_invoice

    assert result["decision_result"]["decision"] == expected_decision

    assert result.get("risk_result") is not None

    assert result.get("duplicate_result") is not None

    assert result.get("gst_result") is not None

    assert result.get("buyer_gst_result") is not None

    assert result.get("bank_ledger_result") is not None

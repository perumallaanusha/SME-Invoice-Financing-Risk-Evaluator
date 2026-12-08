
from agent.workflow import build_combined_gst


def test_both_gst_records_active_and_compliant():
    seller = {
        "valid_format": True,
        "found": True,
        "status": "Active",
        "compliance_status": "Compliant"
    }

    buyer = seller.copy()

    result = build_combined_gst(seller, buyer)

    assert result["format_valid"] is True
    assert result["found"] is True
    assert result["status"] == "Active"
    assert result["compliance_status"] == "Compliant"


def test_gst_verification_unavailable_is_not_non_compliant():
    seller = {
        "valid_format": True,
        "found": False,
        "status": "Verification Unavailable",
        "compliance_status": None
    }

    buyer = {
        "valid_format": True,
        "found": True,
        "status": "Active",
        "compliance_status": "Compliant"
    }

    result = build_combined_gst(seller, buyer)

    assert result["status"] == "Verification Unavailable"
    assert result["compliance_status"] is None


def test_confirmed_gst_non_compliance_is_preserved():
    seller = {
        "valid_format": True,
        "found": True,
        "status": "Active",
        "compliance_status": "Non-Compliant"
    }

    buyer = {
        "valid_format": True,
        "found": True,
        "status": "Active",
        "compliance_status": "Compliant"
    }

    result = build_combined_gst(seller, buyer)

    assert result["compliance_status"] == "Non-Compliant"

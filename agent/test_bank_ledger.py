
from agent.bank_ledger_analyzer import analyze_bank_ledger


def test_abc_traders_bank_ledger():
    result = analyze_bank_ledger("36ABCDE1234F1Z5")

    assert result["status"] == "SUCCESS"
    assert result["risk_level"] == "LOW"
    assert result["months_analyzed"] == 6
    assert result["total_credits"] == 1700000
    assert result["total_debits"] == 1200000
    assert result["net_cash_flow"] == 500000


def test_demo_supplies_bank_ledger():
    result = analyze_bank_ledger("27LMNOP1234A1Z5")

    assert result["status"] == "SUCCESS"
    assert result["risk_level"] == "HIGH"
    assert result["months_analyzed"] == 6
    assert result["net_cash_flow"] == -280000
    assert result["negative_balance_months"] == 5


def test_test_manufacturing_bank_ledger():
    result = analyze_bank_ledger("33ABCDE1234F1Z8")

    assert result["status"] == "SUCCESS"
    assert result["risk_level"] == "LOW"
    assert result["months_analyzed"] == 6
    assert result["net_cash_flow"] == 65000


def test_unknown_vendor_bank_ledger():
    result = analyze_bank_ledger("99UNKNOWN0000X1Z9")

    assert result["status"] == "NO_DATA"
    assert result["risk_level"] == "UNKNOWN"
    assert result["default_probability"] is None

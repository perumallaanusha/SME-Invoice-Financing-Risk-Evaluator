
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LEDGER_FILE = PROJECT_ROOT / "data" / "mock_bank_ledger.csv"


def analyze_bank_ledger(vendor_gstin):
    """
    Analyze six months of synthetic bank ledger data
    and estimate an illustrative default risk.
    """

    try:
        df = pd.read_csv(LEDGER_FILE)

        required_columns = {
            "vendor_gstin",
            "transaction_date",
            "credit_amount",
            "debit_amount",
            "closing_balance",
        }

        if not required_columns.issubset(df.columns):
            return {
                "status": "UNAVAILABLE",
                "risk_level": "UNKNOWN",
                "default_probability": None,
                "risk_flags": ["Required ledger columns are missing."],
            }

        vendor_data = df[
            df["vendor_gstin"].astype(str).str.strip()
            == str(vendor_gstin).strip()
        ].copy()

        if vendor_data.empty:
            return {
                "status": "NO_DATA",
                "risk_level": "UNKNOWN",
                "default_probability": None,
                "risk_flags": ["No bank ledger records found."],
            }

        numeric_columns = [
            "credit_amount",
            "debit_amount",
            "closing_balance",
        ]

        for column in numeric_columns:
            vendor_data[column] = pd.to_numeric(
                vendor_data[column], errors="coerce"
            )

        if vendor_data[numeric_columns].isnull().any().any():
            return {
                "status": "UNAVAILABLE",
                "risk_level": "UNKNOWN",
                "default_probability": None,
                "risk_flags": ["Ledger contains invalid numeric values."],
            }

        vendor_data["transaction_date"] = pd.to_datetime(
            vendor_data["transaction_date"], errors="coerce"
        )

        if vendor_data["transaction_date"].isnull().any():
            return {
                "status": "UNAVAILABLE",
                "risk_level": "UNKNOWN",
                "default_probability": None,
                "risk_flags": ["Ledger contains invalid transaction dates."],
            }

        vendor_data = vendor_data.sort_values("transaction_date")

        if len(vendor_data) != 6:
            return {
                "status": "INSUFFICIENT_DATA",
                "risk_level": "UNKNOWN",
                "default_probability": None,
                "risk_flags": [
                    "Exactly six monthly records are required."
                ],
            }

        total_credits = vendor_data["credit_amount"].sum()
        total_debits = vendor_data["debit_amount"].sum()

        negative_months = int(
            (vendor_data["closing_balance"] < 0).sum()
        )

        net_cash_flow = total_credits - total_debits
        average_balance = vendor_data["closing_balance"].mean()

        # Transparent illustrative scoring, not a calibrated model.
        score = 0
        risk_flags = []

        if net_cash_flow < 0:
            score += 30
            risk_flags.append("Negative six-month net cash flow")

        if negative_months >= 3:
            score += 30
            risk_flags.append("Repeated negative closing balances")
        elif negative_months > 0:
            score += 15
            risk_flags.append("Negative closing balance observed")

        if average_balance < 0:
            score += 20
            risk_flags.append("Negative average closing balance")

        if total_credits == 0:
            score += 20
            risk_flags.append("No recorded credit transactions")

        probability = min(score, 100)

        if probability <= 20:
            risk_level = "LOW"
        elif probability <= 50:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"

        return {
            "status": "SUCCESS",
            "risk_level": risk_level,
            "default_probability": float(probability),
            "risk_flags": risk_flags,
            "months_analyzed": len(vendor_data),
            "total_credits": float(total_credits),
            "total_debits": float(total_debits),
            "net_cash_flow": float(net_cash_flow),
            "average_closing_balance": float(average_balance),
            "negative_balance_months": negative_months,
        }

    except (OSError, pd.errors.ParserError, ValueError) as error:
        return {
            "status": "UNAVAILABLE",
            "risk_level": "UNKNOWN",
            "default_probability": None,
            "risk_flags": [f"Ledger analysis unavailable: {error}"],
        }

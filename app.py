
import streamlit as st
import tempfile
from pathlib import Path

from agent.workflow import run_invoice_evaluation
from database.db import initialize_database


st.set_page_config(
    page_title="SME Invoice Risk Evaluator",
    page_icon="📊",
    layout="wide"
)
# Initialize SQLite database and load mock records.
try:
    initialize_database()
except Exception as exc:
    st.error(f"Database initialization failed: {exc}")
    st.stop()

st.title("SME Vendor Invoice Financing Risk Evaluator")

st.write(
    "Upload an invoice PDF to evaluate GST compliance, "
    "duplicate funding risk, repayment history, bank ledger health "
    "and financing eligibility."
)

st.info(
    "Demonstration prototype: GST verification uses synthetic mock records "
    "and does not connect to the government GST portal. "
    "Bank ledger analysis also uses synthetic demonstration data."
)

uploaded_file = st.file_uploader(
    "Upload Invoice PDF",
    type=["pdf"]
)


if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")

    if st.button("Evaluate Invoice", type="primary"):
        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:
                temp_file.write(uploaded_file.getvalue())
                temp_path = temp_file.name

            with st.spinner(
                "Evaluating invoice and generating audit report..."
            ):
                result = run_invoice_evaluation(temp_path)

            if result.get("error"):
                st.error(result["error"])

            else:
                st.success("Invoice evaluation completed!")

                invoice = result["invoice"]
                gst = result["gst_result"]
                buyer_gst = result["buyer_gst_result"]
                duplicate = result["duplicate_result"]
                repayment = result["repayment_result"]
                bank = result.get("bank_ledger_result") or {}
                risk = result["risk_result"]
                decision = result["decision_result"]

                # 1. Invoice details
                st.header("1. Invoice Details")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Invoice Number",
                    invoice.get("invoice_number", "N/A")
                )

                col2.metric(
                    "Invoice Amount",
                    f"₹{invoice.get('total_amount', 0):,.2f}"
                )

                col3.metric(
                    "Due Date",
                    invoice.get("due_date", "N/A")
                )

                st.write(
                    "**Seller:**",
                    invoice.get("seller_name", "N/A")
                )

                st.write(
                    "**Seller GSTIN:**",
                    invoice.get("seller_gstin", "N/A")
                )

                st.write(
                    "**Buyer:**",
                    invoice.get("buyer_name", "N/A")
                )

                st.write(
                    "**Buyer GSTIN:**",
                    invoice.get("buyer_gstin", "N/A")
                )

                # 2. GST verification
                st.divider()
                st.header("2. GST Verification")

                gst_col1, gst_col2 = st.columns(2)

                with gst_col1:
                    st.subheader("Seller")
                    st.json(gst)

                with gst_col2:
                    st.subheader("Buyer")
                    st.json(buyer_gst)

                # 3. Duplicate check
                st.divider()
                st.header("3. Duplicate Invoice Check")

                st.write(
                    "**Status:**",
                    duplicate.get("status", "N/A")
                )

                st.write(
                    "**Reason:**",
                    duplicate.get("reason", "N/A")
                )

                # 4. Repayment analysis
                st.divider()
                st.header("4. Repayment Analysis")

                repayment_col1, repayment_col2, repayment_col3 = (
                    st.columns(3)
                )

                repayment_col1.metric(
                    "Records Found",
                    repayment.get("records_found", 0)
                )

                repayment_col2.metric(
                    "On-time Payments",
                    repayment.get("on_time_payments", 0)
                )

                repayment_col3.metric(
                    "Defaulted Payments",
                    repayment.get("defaulted_payments", 0)
                )

                st.write(
                    "**Repayment Risk:**",
                    repayment.get("risk_level", "N/A")
                )

                repayment_ratio = repayment.get("repayment_ratio")

                if repayment_ratio is not None:
                    st.write(
                        "**Repayment Ratio:**",
                        f"{float(repayment_ratio):.2%}"
                    )
                else:
                    st.write("**Repayment Ratio:** Not available")

                # 5. Bank ledger analysis
                st.divider()
                st.header("5. Six-Month Bank Ledger Analysis")

                bank_status = bank.get("status", "UNKNOWN")
                bank_risk = bank.get("risk_level", "UNKNOWN")

                bank_status_col, bank_risk_col, months_col = st.columns(3)

                bank_status_col.metric(
                    "Verification Status",
                    bank_status
                )

                bank_risk_col.metric(
                    "Bank Ledger Risk",
                    bank_risk
                )

                months_col.metric(
                    "Months Analyzed",
                    bank.get("months_analyzed", 0)
                )

                if bank_status == "SUCCESS":

                    credits_col, debits_col = st.columns(2)

                    credits_col.metric(
                        "Total Credits",
                        f"₹{bank.get('total_credits', 0):,.2f}"
                    )

                    debits_col.metric(
                        "Total Debits",
                        f"₹{bank.get('total_debits', 0):,.2f}"
                    )

                    cash_col, balance_col = st.columns(2)

                    cash_col.metric(
                        "Net Cash Flow",
                        f"₹{bank.get('net_cash_flow', 0):,.2f}"
                    )

                    balance_col.metric(
                        "Average Closing Balance",
                        f"₹{bank.get('average_closing_balance', 0):,.2f}"
                    )

                    st.metric(
                        "Negative Balance Months",
                        bank.get("negative_balance_months", 0)
                    )

                    probability = bank.get("default_probability")

                    if probability is not None:
                        st.metric(
                            "Illustrative Default-Risk Estimate",
                            f"{float(probability):.2f}%"
                        )

                    st.caption(
                        "The default-risk estimate is a heuristic "
                        "based on synthetic ledger data. It is not a "
                        "statistically calibrated probability of actual "
                        "default."
                    )

                elif bank_status == "NO_DATA":
                    st.warning(
                        "No bank ledger records were found for this seller. "
                        "The system cannot assess the seller's bank ledger."
                    )

                else:
                    st.warning(
                        "Bank ledger verification is unavailable. "
                        "The system will not treat missing data as a successful check."
                    )

                bank_flags = bank.get("risk_flags", [])

                st.write("**Bank Ledger Risk Flags:**")

                if bank_flags:
                    for flag in bank_flags:
                        st.warning(flag)
                else:
                    st.success("No bank ledger risk flags identified.")

                # 6. Risk assessment
                st.divider()
                st.header("6. Risk Assessment")

                risk_col1, risk_col2 = st.columns(2)

                risk_col1.metric(
                    "Risk Score",
                    f"{risk.get('risk_score', 0)} / 100"
                )

                risk_col2.metric(
                    "Risk Band",
                    risk.get("risk_band", "N/A")
                )

                st.write("**Identified Risk Flags:**")

                flags = risk.get("risk_flags", [])

                if flags:
                    for flag in flags:
                        st.warning(flag)
                else:
                    st.success("No risk flags identified.")

                # 7. Final financing decision
                st.divider()
                st.header("7. Final Financing Decision")

                final_decision = decision.get("decision", "REVIEW")

                if final_decision == "APPROVE":
                    st.success(f"Decision: {final_decision}")

                elif final_decision == "REJECT":
                    st.error(f"Decision: {final_decision}")

                else:
                    st.warning(f"Decision: {final_decision}")

                st.write(
                    "**Reason:**",
                    decision.get("reason", "N/A")
                )

                rate = decision.get(
                    "recommended_annual_rate_percent"
                )

                if rate is not None:
                    st.metric(
                        "Recommended Annual Rate",
                        f"{rate:.1f}%"
                    )
                else:
                    st.write(
                        "**Recommended Annual Rate:** Not applicable"
                    )

                # 8. Audit report
                st.divider()
                st.header("8. Underwriting Audit Report")

                report_path = result.get("report_path")

                if report_path and Path(report_path).exists():

                    with open(report_path, "rb") as pdf_file:
                        st.download_button(
                            label="Download Audit Report (PDF)",
                            data=pdf_file.read(),
                            file_name=Path(report_path).name,
                            mime="application/pdf"
                        )

                else:
                    st.warning(
                        "Audit report could not be found."
                    )

        except Exception as exc:
            st.error(f"Evaluation failed: {exc}")

        finally:
            if temp_path and Path(temp_path).exists():
                Path(temp_path).unlink()


st.divider()

st.caption(
    "SME Invoice Risk Evaluator | Academic demonstration prototype. "
    "Final financing decisions require independent human review."
)

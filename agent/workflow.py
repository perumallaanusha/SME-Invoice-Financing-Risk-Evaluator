
import sys
from pathlib import Path
from typing import TypedDict

from langgraph.graph import StateGraph, END

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from agent.invoice_extractor import extract_invoice
from agent.gst_validator import verify_gstin
from agent.duplicate_checker import check_duplicate
from agent.repayment_analyzer import analyze_repayment_history
from agent.bank_ledger_analyzer import analyze_bank_ledger
from agent.risk_scorer import calculate_risk_score
from agent.decision_engine import make_financing_decision
from agent.audit_report import generate_audit_report


class InvoiceRiskState(TypedDict, total=False):
    pdf_path: str
    invoice: dict
    gst_result: dict
    buyer_gst_result: dict
    combined_gst: dict
    duplicate_result: dict
    repayment_result: dict
    bank_ledger_result: dict
    risk_result: dict
    decision_result: dict
    report_path: str
    error: str


def extract_node(state: InvoiceRiskState):
    try:
        invoice = extract_invoice(state["pdf_path"])

        if not invoice.get("extraction_success"):
            return {"error": "Invoice extraction was incomplete."}

        return {"invoice": invoice}

    except Exception as exc:
        return {"error": f"Invoice extraction failed: {exc}"}


def gst_node(state: InvoiceRiskState):
    invoice = state["invoice"]

    seller_result = verify_gstin(invoice["seller_gstin"])
    buyer_result = verify_gstin(invoice["buyer_gstin"])

    return {
        "gst_result": seller_result,
        "buyer_gst_result": buyer_result
    }




def build_combined_gst(seller_gst, buyer_gst):
    """
    Combine seller and buyer GST verification results.
    Distinguish unavailable verification from confirmed non-compliance.
    """

    seller_status = seller_gst.get("status")
    buyer_status = buyer_gst.get("status")

    seller_found = seller_gst.get("found", False)
    buyer_found = buyer_gst.get("found", False)

    seller_format_valid = seller_gst.get("valid_format", False)
    buyer_format_valid = buyer_gst.get("valid_format", False)

    verification_unavailable = (
        seller_status == "Verification Unavailable"
        or buyer_status == "Verification Unavailable"
        or not seller_found
        or not buyer_found
    )

    confirmed_non_compliant = (
        seller_gst.get("compliance_status") == "Non-Compliant"
        or buyer_gst.get("compliance_status") == "Non-Compliant"
    )

    both_active = (
        seller_status == "Active"
        and buyer_status == "Active"
    )

    both_compliant = (
        seller_gst.get("compliance_status") == "Compliant"
        and buyer_gst.get("compliance_status") == "Compliant"
    )

    if verification_unavailable:
        combined_status = "Verification Unavailable"
        combined_compliance = None

    elif seller_status in ["Cancelled", "Suspended"]:
        combined_status = seller_status
        combined_compliance = "Non-Compliant"

    elif buyer_status in ["Cancelled", "Suspended"]:
        combined_status = buyer_status
        combined_compliance = "Non-Compliant"

    elif confirmed_non_compliant:
        combined_status = "Active"
        combined_compliance = "Non-Compliant"

    elif both_active and both_compliant:
        combined_status = "Active"
        combined_compliance = "Compliant"

    else:
        combined_status = "Verification Unavailable"
        combined_compliance = None

    return {
        "format_valid": (
            seller_format_valid and buyer_format_valid
        ),
        "found": seller_found and buyer_found,
        "status": combined_status,
        "compliance_status": combined_compliance
    }


def duplicate_node(state: InvoiceRiskState):
    result = check_duplicate(state["invoice"])

    return {
        "duplicate_result": result
    }


def repayment_node(state: InvoiceRiskState):
    result = analyze_repayment_history(
        state["invoice"]["seller_gstin"]
    )

    return {
        "repayment_result": result
    }


def bank_ledger_node(state: InvoiceRiskState):
    """
    Analyze six months of mock bank ledger records.
    """

    result = analyze_bank_ledger(
        state["invoice"]["seller_gstin"]
    )

    return {
        "bank_ledger_result": result
    }


def risk_node(state: InvoiceRiskState):
    combined_gst = build_combined_gst(
        state["gst_result"],
        state["buyer_gst_result"]
    )

    risk = calculate_risk_score(
        combined_gst,
        state["duplicate_result"],
        state["repayment_result"],
        state["invoice"],
        state["bank_ledger_result"]
    )

    return {
        "combined_gst": combined_gst,
        "risk_result": risk
    }



def decision_node(state: InvoiceRiskState):
    decision = make_financing_decision(
        state["risk_result"],
        state["combined_gst"],
        state["duplicate_result"],
        state["bank_ledger_result"],
        state["repayment_result"]
    )

    return {
        "decision_result": decision
    }


def report_node(state: InvoiceRiskState):
    report_path = generate_audit_report(
    state["invoice"],
    state["combined_gst"],
    state["duplicate_result"],
    state["repayment_result"],
    state["risk_result"],
    state["decision_result"],
    bank_ledger_result=state["bank_ledger_result"]
)

    return {
        "report_path": report_path
    }

def route_after_extraction(state: InvoiceRiskState):
    if state.get("error"):
        return END

    return "gst"


def build_workflow():
    graph = StateGraph(InvoiceRiskState)

    graph.add_node("extract", extract_node)
    graph.add_node("gst", gst_node)
    graph.add_node("duplicate", duplicate_node)
    graph.add_node("repayment", repayment_node)
    graph.add_node("bank_ledger", bank_ledger_node)
    graph.add_node("risk", risk_node)
    graph.add_node("decision", decision_node)
    graph.add_node("report", report_node)

    graph.set_entry_point("extract")

    graph.add_conditional_edges(
        "extract",
        route_after_extraction,
        {
            "gst": "gst",
            END: END
        }
    )

    graph.add_edge("gst", "duplicate")
    graph.add_edge("duplicate", "repayment")
    graph.add_edge("repayment", "bank_ledger")
    graph.add_edge("bank_ledger", "risk")
    graph.add_edge("risk", "decision")
    graph.add_edge("decision", "report")
    graph.add_edge("report", END)

    return graph.compile()


def run_invoice_evaluation(pdf_path: str):
    workflow = build_workflow()

    initial_state = {
        "pdf_path": pdf_path
    }

    return workflow.invoke(initial_state)

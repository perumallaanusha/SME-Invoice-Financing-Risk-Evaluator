
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


ROOT_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT_DIR / "reports"


def format_amount(value):
    try:
        return f"INR {float(value):,.2f}"
    except (ValueError, TypeError):
        return "Not available"


def format_number(value):
    try:
        return f"{float(value):,.2f}"
    except (ValueError, TypeError):
        return "Not available"


def safe_text(value):
    return escape(str(value if value is not None else "N/A"))


def generate_audit_report(
    invoice,
    gst_result,
    duplicate_result,
    repayment_result,
    risk_result,
    decision_result,
    output_path=None,
    bank_ledger_result=None
):
    """
    Generate a PDF underwriting audit report.

    Bank ledger analysis is optional for backward compatibility.
    All verification and risk results are supplied by the caller.
    """

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if output_path is None:
        invoice_number = invoice.get("invoice_number", "unknown")
        safe_name = "".join(
            char if char.isalnum() or char in "-_" else "_"
            for char in str(invoice_number)
        )
        output_path = REPORT_DIR / f"audit_{safe_name}.pdf"
    else:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=19,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=6
    )

    normal_style = styles["BodyText"]

    story = []

    # Report title
    story.append(Paragraph(
        "SME VENDOR INVOICE FINANCING",
        title_style
    ))

    story.append(Paragraph(
        "UNDERWRITING AUDIT REPORT",
        ParagraphStyle(
            "Subtitle",
            parent=normal_style,
            alignment=TA_CENTER,
            fontSize=11
        )
    ))

    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
        normal_style
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1,
        color=colors.HexColor("#17365D")
    ))

    # Helper to create tables
    def add_section(title, rows):
        story.append(Paragraph(title, heading_style))

        table = Table(
            rows,
            colWidths=[65 * mm, 110 * mm],
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#D9EAF7")),
            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 7),
        ]))

        story.append(table)

    # 1. Invoice information
    add_section("1. INVOICE DETAILS", [
        ["Field", "Value"],
        ["Invoice Number", safe_text(invoice.get("invoice_number"))],
        ["Seller GSTIN", safe_text(invoice.get("seller_gstin"))],
        ["Buyer GSTIN", safe_text(invoice.get("buyer_gstin"))],
        ["Invoice Date", safe_text(invoice.get("invoice_date"))],
        ["Payment Due Date", safe_text(invoice.get("due_date"))],
        ["Taxable Amount", format_amount(invoice.get("taxable_amount"))],
        ["Tax Amount", format_amount(invoice.get("tax_amount"))],
        ["Total Invoice Amount", format_amount(invoice.get("total_amount"))]
    ])

    # 2. GST verification
    add_section("2. GST VERIFICATION", [
        ["Field", "Result"],
        ["GSTIN Format Valid", safe_text(gst_result.get("format_valid"))],
        ["Record Found", safe_text(gst_result.get("found"))],
        ["Business Name", safe_text(gst_result.get("business_name"))],
        ["GST Status", safe_text(gst_result.get("status"))],
        ["Compliance Status",
         safe_text(gst_result.get("compliance_status"))]
    ])

    story.append(Paragraph(
        "Note: GST verification uses the prototype's mock records "
        "and does not represent a live government GST portal check.",
        styles["Italic"]
    ))

    # 3. Duplicate verification
    add_section("3. DUPLICATE INVOICE CHECK", [
        ["Field", "Result"],
        ["Duplicate Status",
         safe_text(duplicate_result.get("status"))],
        ["Reason",
         safe_text(duplicate_result.get("reason"))]
    ])

    # 4. Repayment history
    add_section("4. REPAYMENT ANALYSIS", [
        ["Field", "Result"],
        ["Records Found",
         safe_text(repayment_result.get("records_found", 0))],
        ["On-time Payments",
         safe_text(repayment_result.get("on_time_payments"))],
        ["Late Payments",
         safe_text(repayment_result.get("late_payments"))],
        ["Defaulted Payments",
         safe_text(repayment_result.get("defaulted_payments"))],
        ["Total Amount Due",
         format_amount(repayment_result.get("total_due"))],
        ["Total Amount Paid",
         format_amount(repayment_result.get("total_paid"))],
        ["Repayment Ratio",
         safe_text(repayment_result.get("repayment_ratio"))],
        ["Repayment Risk",
         safe_text(repayment_result.get("risk_level"))]
    ])

    # 5. Six-month bank ledger analysis
    if bank_ledger_result is None:
        bank_ledger_result = {
            "status": "NOT PROVIDED",
            "risk_level": "UNKNOWN",
            "risk_flags": []
        }

    probability = bank_ledger_result.get("default_probability")

    if probability is not None:
        probability_display = f"{format_number(probability)}%"
    else:
        probability_display = "Not available"

    add_section("5. SIX-MONTH BANK LEDGER ANALYSIS", [
        ["Field", "Result"],
        ["Verification Status",
         safe_text(bank_ledger_result.get("status"))],
        ["Bank Ledger Risk",
         safe_text(bank_ledger_result.get("risk_level"))],
        ["Months Analyzed",
         safe_text(bank_ledger_result.get("months_analyzed"))],
        ["Total Credits",
         format_amount(bank_ledger_result.get("total_credits"))],
        ["Total Debits",
         format_amount(bank_ledger_result.get("total_debits"))],
        ["Net Cash Flow",
         format_amount(bank_ledger_result.get("net_cash_flow"))],
        ["Average Closing Balance",
         format_amount(
             bank_ledger_result.get("average_closing_balance")
         )],
        ["Negative Balance Months",
         safe_text(bank_ledger_result.get("negative_balance_months"))],
        ["Illustrative Default-Risk Estimate",
         probability_display]
    ])

    story.append(Paragraph(
        "Note: The default-risk estimate is generated using "
        "demonstration heuristics on synthetic bank ledger data. "
        "It is not a statistically calibrated probability of actual "
        "default or a validated credit-risk prediction.",
        styles["Italic"]
    ))

    bank_flags = bank_ledger_result.get("risk_flags") or []

    story.append(Paragraph(
        "Bank Ledger Risk Flags",
        heading_style
    ))

    if bank_flags:
        for flag in bank_flags:
            story.append(Paragraph(
                f"- {safe_text(flag)}",
                normal_style
            ))
    else:
        story.append(Paragraph(
            "No bank ledger risk flags identified.",
            normal_style
        ))

    # 6. Risk assessment
    add_section("6. RISK ASSESSMENT", [
        ["Field", "Result"],
        ["Risk Score",
         f"{risk_result.get('risk_score', 'N/A')} / 100"],
        ["Risk Band",
         safe_text(risk_result.get("risk_band"))]
    ])

    risk_flags = (
        (risk_result.get("risk_flags") or [])
        + (decision_result.get("risk_flags") or [])
    )

    risk_flags = list(dict.fromkeys(risk_flags))

    story.append(Paragraph(
        "Identified Risk Flags",
        heading_style
    ))

    if risk_flags:
        for flag in risk_flags:
            story.append(Paragraph(
                f"- {safe_text(flag)}",
                normal_style
            ))
    else:
        story.append(Paragraph(
            "No risk flags identified.",
            normal_style
        ))

    # 7. Final decision
    decision = decision_result.get("decision", "N/A")

    add_section("7. UNDERWRITING DECISION", [
        ["Field", "Result"],
        ["Decision", safe_text(decision)],
        ["Decision Reason",
         safe_text(decision_result.get("reason"))],
        ["Recommended Annual Rate",
         (
             f"{decision_result['recommended_annual_rate_percent']}%"
             if decision_result.get("recommended_annual_rate_percent")
             is not None
             else "Not offered"
         )]
    ])

    story.append(Spacer(1, 8 * mm))

    story.append(Paragraph(
        "IMPORTANT DISCLAIMER",
        heading_style
    ))

    story.append(Paragraph(
        "This report is generated by a demonstration underwriting "
        "prototype using illustrative risk rules and synthetic data. "
        "The GST records and bank ledger entries are mock data. "
        "The default-risk estimate is heuristic and is not a calibrated "
        "probability. This report is not a credit approval, loan offer, "
        "or actual GST verification. All financing decisions require "
        "appropriate human review and independent verification.",
        normal_style
    ))

    # Generate PDF
    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    document.build(story)

    print(f"Audit report generated: {output_path}")

    return str(output_path)

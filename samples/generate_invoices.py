
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent
OUTPUT_DIR.mkdir(exist_ok=True)

invoices = [
    {
        "filename": "valid_invoice.pdf",
        "invoice_no": "INV-2026-001",
        "seller": "ABC Traders",
        "seller_gstin": "36ABCDE1234F1Z5",
        "buyer": "XYZ Industries",
        "buyer_gstin": "29PQRSX5678G1Z2",
        "date": "01-12-2026",
        "due_date": "30-01-2027",
        "item": "Industrial Components",
        "quantity": "100",
        "amount": "500000",
        "tax": "90000",
        "total": "590000"
    },
    {
        "filename": "duplicate_invoice.pdf",
        "invoice_no": "INV-2026-002",
        "seller": "ABC Traders",
        "seller_gstin": "36ABCDE1234F1Z5",
        "buyer": "XYZ Industries",
        "buyer_gstin": "29PQRSX5678G1Z2",
        "date": "02-12-2026",
        "due_date": "31-01-2027",
        "item": "Electrical Equipment",
        "quantity": "50",
        "amount": "300000",
        "tax": "54000",
        "total": "354000"
    },
    {
        "filename": "invalid_gstin_invoice.pdf",
        "invoice_no": "INV-2026-003",
        "seller": "Demo Supplies",
        "seller_gstin": "INVALID-GSTIN",
        "buyer": "XYZ Industries",
        "buyer_gstin": "29PQRSX5678G1Z2",
        "date": "03-12-2026",
        "due_date": "01-02-2027",
        "item": "Office Supplies",
        "quantity": "25",
        "amount": "100000",
        "tax": "18000",
        "total": "118000"
    }
]


def generate_invoice(data):
    path = OUTPUT_DIR / data["filename"]
    pdf = canvas.Canvas(str(path), pagesize=A4)

    width, height = A4
    y = height - 60

    def write_line(text, font_size=11, bold=False):
        nonlocal y
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", font_size)
        pdf.drawString(50, y, text)
        y -= 25

    write_line("DEMO INVOICE - NOT FOR REAL TRANSACTIONS", 14, True)
    write_line("SME Vendor Invoice Financing - Test Document", 10)

    y -= 15
    write_line("INVOICE DETAILS", 13, True)
    write_line(f"Invoice Number: {data['invoice_no']}")
    write_line(f"Invoice Date: {data['date']}")
    write_line(f"Payment Due Date: {data['due_date']}")

    y -= 15
    write_line("SELLER DETAILS", 13, True)
    write_line(f"Seller Name: {data['seller']}")
    write_line(f"Seller GSTIN: {data['seller_gstin']}")

    y -= 15
    write_line("BUYER DETAILS", 13, True)
    write_line(f"Buyer Name: {data['buyer']}")
    write_line(f"Buyer GSTIN: {data['buyer_gstin']}")

    y -= 15
    write_line("LINE ITEMS", 13, True)
    write_line(f"Description: {data['item']}")
    write_line(f"Quantity: {data['quantity']}")
    write_line(f"Taxable Amount: INR {data['amount']}")
    write_line(f"GST Amount: INR {data['tax']}")
    write_line(f"Grand Total: INR {data['total']}", 12, True)

    y -= 30
    write_line("This is a fictional document created for software testing.", 9)

    pdf.save()
    print(f"Created: {path.name}")


if __name__ == "__main__":
    for invoice in invoices:
        generate_invoice(invoice)

    print("\nAll sample invoices generated successfully!")

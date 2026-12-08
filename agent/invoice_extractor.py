
import re
import pymupdf
from pathlib import Path


def extract_invoice(pdf_path):
    """Extract structured information from a text-based invoice PDF."""

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"Invoice not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    text = ""

    try:
        with pymupdf.open(pdf_path) as document:
            for page in document:
                text += page.get_text() + "\n"

    except Exception as error:
        raise ValueError(f"Unable to read PDF: {error}") from error

    if not text.strip():
        raise ValueError(
            "No extractable text found. OCR is required for scanned PDFs."
        )

    def extract(pattern):
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else None

    invoice = {
        "invoice_number": extract(
            r"Invoice Number:\s*(.+)"
        ),
        "invoice_date": extract(
            r"Invoice Date:\s*(.+)"
        ),
        "due_date": extract(
            r"Payment Due Date:\s*(.+)"
        ),
        "seller_name": extract(
            r"Seller Name:\s*(.+)"
        ),
        "seller_gstin": extract(
            r"Seller GSTIN:\s*(.+)"
        ),
        "buyer_name": extract(
            r"Buyer Name:\s*(.+)"
        ),
        "buyer_gstin": extract(
            r"Buyer GSTIN:\s*(.+)"
        ),
        "item_description": extract(
            r"Description:\s*(.+)"
        ),
        "quantity": extract(
            r"Quantity:\s*(\d+)"
        ),
        "taxable_amount": extract(
            r"Taxable Amount:\s*INR\s*([\d,]+)"
        ),
        "tax_amount": extract(
            r"GST Amount:\s*INR\s*([\d,]+)"
        ),
        "total_amount": extract(
            r"Grand Total:\s*INR\s*([\d,]+)"
        )
    }

    # Convert monetary values and quantity into numeric values.
    for field in ["taxable_amount", "tax_amount", "total_amount"]:
        value = invoice[field]
        invoice[field] = (
            int(value.replace(",", "")) if value else None
        )

    invoice["quantity"] = (
        int(invoice["quantity"]) if invoice["quantity"] else None
    )

    invoice["extraction_success"] = all([
        invoice["invoice_number"],
        invoice["seller_gstin"],
        invoice["buyer_gstin"],
        invoice["total_amount"] is not None,
        invoice["due_date"]
    ])

    return invoice


if __name__ == "__main__":

    sample_dir = Path(__file__).resolve().parent.parent / "samples"

    test_files = [
        "valid_invoice.pdf",
        "duplicate_invoice.pdf",
        "invalid_gstin_invoice.pdf"
    ]

    for filename in test_files:

        print("\n" + "=" * 55)
        print(f"TESTING: {filename}")
        print("=" * 55)

        result = extract_invoice(sample_dir / filename)

        for key, value in result.items():
            print(f"{key}: {value}")

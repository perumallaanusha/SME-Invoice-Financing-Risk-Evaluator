# SME Vendor Invoice Financing Risk Evaluator

An AI-assisted invoice financing risk evaluation application that analyzes vendor invoices, validates GSTIN information against mock records, detects potential duplicate invoices, evaluates repayment history and bank ledger activity, and generates transparent underwriting decisions with PDF audit reports.

## Project Overview

The SME Vendor Invoice Financing Risk Evaluator helps demonstrate how invoice financing applications can be assessed using structured data validation, rule-based risk scoring, and an automated workflow.

Users can upload an invoice PDF and evaluate the vendor through an interactive Streamlit application.

The system produces:
- Extracted invoice information
- Seller and buyer GSTIN validation results
- Duplicate invoice detection results
- Vendor repayment history analysis
- Six-month mock bank ledger analysis
- Risk score from 0 to 100
- Financing decision: APPROVE, REVIEW, or REJECT
- Recommended illustrative discounting rate for approved applications
- Downloadable PDF underwriting audit report

## Key Features

### 1. Invoice Data Extraction
- Extracts invoice number, dates, seller and buyer details, GSTINs, line-item information, and invoice amounts.
- Uses PyMuPDF for PDF text extraction.
- Handles missing or unreadable invoice information with explicit errors.

### 2. GSTIN Validation
- Checks the basic GSTIN format.
- Compares GSTIN details with locally stored mock GST records.
- Identifies inactive and non-compliant mock records.
- Reports unavailable verification rather than assuming a successful verification.

### 3. Duplicate Invoice Detection
- Checks previously funded invoices.
- Identifies confirmed duplicates using seller GSTIN and invoice number.
- Flags potential duplicate amount matches for further investigation.

### 4. Repayment History Analysis
- Evaluates vendor repayment records.
- Categorizes repayment behaviour as LOW, MEDIUM, HIGH, or UNKNOWN risk.

### 5. Six-Month Bank Ledger Analysis
- Analyzes six months of mock bank ledger entries.
- Evaluates credits, debits, net cash flow, closing balances, and negative-balance patterns.
- Produces an illustrative heuristic default-risk indicator.

### 6. Risk Scoring and Decision Engine
- Calculates a transparent risk score between 0 and 100.
- Assigns LOW, MEDIUM, or HIGH risk bands.
- Applies explicit hard-stop and review rules.
- Provides financing decisions and illustrative rates for approved cases.

### 7. PDF Audit Reports
- Generates downloadable underwriting audit reports.
- Includes extracted invoice information, verification results, risk indicators, and the final decision.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| Workflow Orchestration | LangGraph |
| PDF Extraction | PyMuPDF |
| Data Processing | Pandas |
| Database | SQLite |
| Data Validation | Pydantic |
| PDF Report Generation | ReportLab |
| Testing | Pytest |

## Project Structure

```text
SME-Invoice-Financing-Risk-Evaluator/
│
├── agent/
│   ├── audit_report.py
│   ├── bank_ledger_analyzer.py
│   ├── decision_engine.py
│   ├── duplicate_checker.py
│   ├── gst_validator.py
│   ├── invoice_extractor.py
│   ├── repayment_analyzer.py
│   ├── risk_scorer.py
│   ├── workflow.py
│   └── test_*.py
│
├── data/
│   ├── mock_bank_ledger.csv
│   └── mock_gst_records.json
│
├── database/
│   ├── schema.sql
│   ├── db.py
│   └── check_db.py
│
├── reports/
│   └── Generated PDF audit reports
│
├── samples/
│   ├── valid_invoice.pdf
│   ├── duplicate_invoice.pdf
│   ├── invalid_gstin_invoice.pdf
│   └── generate_invoices.py
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## System Architecture

```mermaid
flowchart TD
    A[Invoice PDF Upload] --> B[Invoice Extraction]
    B --> C[GSTIN Validation]
    C --> D[Duplicate Detection]
    D --> E[Repayment Analysis]
    E --> F[Bank Ledger Analysis]
    F --> G[Risk Scoring]
    G --> H[Decision Engine]
    H --> I[PDF Audit Report]
    I --> J[Streamlit Results Dashboard]
```

The workflow coordinates the evaluation stages and combines their results to produce an auditable financing assessment.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/perumallaanusha/SME-Invoice-Financing-Risk-Evaluator.git
cd SME-Invoice-Financing-Risk-Evaluator
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Sample Test Scenarios

The project includes three synthetic invoice PDFs:

| Sample | Purpose |
|---|---|
| valid_invoice.pdf | Valid GSTIN and clear duplicate check |
| duplicate_invoice.pdf | Previously funded invoice detection |
| invalid_gstin_invoice.pdf | Invalid GSTIN handling |

These scenarios demonstrate different underwriting outcomes.

## Risk Scoring

The risk scoring model uses the following categories:

| Risk Score | Risk Band |
|---|---|
| 0–30 | LOW |
| 31–60 | MEDIUM |
| 61–100 | HIGH |

The score considers:
- GST verification
- Duplicate detection
- Repayment history
- Bank ledger analysis
- Invoice amount
- Invoice completeness

Confirmed duplicates and serious GST issues can trigger hard-stop rejection rules independently of the numeric risk band.

### Illustrative Financing Rates

| Risk Band | Illustrative Annual Rate |
|---|---:|
| LOW | 12% |
| MEDIUM | 16% |
| HIGH | 22% |

These rates are demonstration values, not actual lender quotations.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The currently verified test run completed with **5 passed**.

Tests cover duplicate detection, repayment risk categories, risk band boundaries, bank ledger risk calculations, and safe handling of missing bank data.

## Safety, Assumptions and Limitations

- GST records are synthetic mock records and do not represent live government GST portal verification.
- GSTIN validation checks basic format only; it does not establish actual registration validity.
- Bank ledger and repayment data are demonstration datasets.
- The default-risk indicator is a heuristic estimate, not a statistically calibrated probability of default.
- An identical invoice amount alone does not establish fraud or a duplicate invoice.
- Missing or unavailable verification data should lead to further review rather than automatic approval.
- Risk scores and financing rates are illustrative and are not a production lending model.

## Future Enhancements

- Integration with authorized GST verification services.
- OCR support for scanned invoice PDFs.
- Secure integration with real banking data sources.
- More extensive automated and integration testing.
- Improved risk-model calibration using validated historical datasets.
- Deployment with authentication and secure data storage.

## Author

**Perumalla Anusha**

GitHub: [perumallaanusha](https://github.com/perumallaanusha)

---

*Developed as an AI Agent Development project demonstrating invoice analysis, risk evaluation, workflow orchestration, and underwriting audit reporting.*


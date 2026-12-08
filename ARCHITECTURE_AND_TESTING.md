# Architecture and Testing Note

## 1. Architecture Overview

The SME Vendor Invoice Financing Risk Evaluator is a Python application with a Streamlit user interface and a LangGraph-based evaluation workflow.

The application follows a modular architecture:

- **User Interface:** Streamlit provides invoice upload, evaluation results, risk indicators, and PDF report downloads.
- **Invoice Extraction:** PyMuPDF extracts invoice information from uploaded PDF documents.
- **GST Validation:** GSTIN format checks and locally stored synthetic GST records are used for demonstration verification.
- **Duplicate Detection:** SQLite stores previously funded invoice records for duplicate checks.
- **Repayment Analysis:** Vendor repayment history is evaluated to identify repayment risk.
- **Bank Ledger Analysis:** Pandas analyzes six months of synthetic ledger entries, including credits, debits, cash flow, and closing balances.
- **Risk Scoring:** A transparent rule-based scoring module combines GST, duplicate, repayment, bank ledger, invoice amount, and completeness indicators.
- **Decision Engine:** Financing decisions are generated using risk results and explicit hard-stop and review conditions.
- **Audit Reporting:** ReportLab generates downloadable PDF underwriting reports.

## 2. Workflow

The evaluation workflow follows these stages:

1. Receive the uploaded invoice PDF.
2. Extract invoice fields.
3. Validate seller and buyer GSTIN information.
4. Check for previously funded or potential duplicate invoices.
5. Analyze vendor repayment history.
6. Analyze the vendor's six-month mock bank ledger.
7. Calculate the risk score and risk band.
8. Apply financing decision rules.
9. Generate the underwriting audit report.

## 3. Risk Evaluation

The risk score ranges from 0 to 100.

| Score | Risk Band |
|---|---|
| 0â€“30 | LOW |
| 31â€“60 | MEDIUM |
| 61â€“100 | HIGH |

The scoring model considers:

- GST verification issues
- Confirmed or potential duplicate invoices
- Repayment behaviour
- Bank ledger risk indicators
- Invoice amount
- Missing invoice information

Confirmed duplicate invoices and serious GST issues can trigger rejection independently of the numeric risk band.

The model and financing rates are illustrative and are not calibrated lending predictions.

## 4. Testing Approach

The project includes automated tests for important components, including:

- Audit report generation
- Bank ledger analysis
- Financing decision rules
- Potential duplicate detection
- Risk scoring and risk band boundaries
- Workflow evaluation

The latest verified full test run completed with:

**18 passed in 2.74 seconds.**

The five tests discovered by the current pytest run cover:

1. Potential duplicate detection
2. Repayment risk categories
3. Risk band boundaries
4. Bank ledger risk calculations
5. Missing bank data handling

The project also contains additional component and workflow test files that should be included in a broader test collection review.

## 5. Safe Failure and Limitations

The application is designed to avoid treating missing or unavailable verification data as successful verification.

- Invalid GSTIN formats are flagged.
- GST verification failures are reported rather than treated as verified.
- Duplicate-check failures are flagged for review.
- Missing bank ledger data is identified as unavailable and adds risk points.
- Missing or unreadable invoice information is handled as an extraction failure.
- Confirmed duplicate invoices trigger a hard-stop rejection.
- Serious GST issues can trigger a hard-stop rejection.
- Uncertain verification results should not be treated as automatic approval.

## 6. Data and Model Limitations

- GST records are synthetic and do not represent live government portal verification.
- Bank ledger and repayment records are mock data.
- Basic GSTIN format validation does not prove actual GST registration validity.
- Matching invoice amounts alone does not prove fraud.
- The bank ledger default-risk indicator is a heuristic, not a statistically calibrated probability.
- Risk scores and discounting rates are demonstration values and must not be used for real lending decisions.

## 7. Reproducibility

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

Run automated tests:

```bash
python -m pytest -v
```



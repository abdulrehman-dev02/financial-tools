# AI Invoice Processing & Validation Pipeline

A Python tool that reads PDF vendor invoices, extracts key data (vendor, date, PO reference, total, tax), validates them against an existing Purchase Order database, and auto-flags discrepancies (over-budget, unknown vendor, missing PO, suspicious amounts).

## What it does

200 PDF invoices in /invoices/
        |
        v
[1] Read PDFs (pdfplumber)
        |
        v
[2] Extract: vendor, invoice_no, po_ref, date, total, tax (regex + AI)
        |
        v
[3] Validate against purchase_orders.db
        - PO exists?
        - Vendor matches?
        - Amount within budget?
        - Suspiciously large?
        |
        v
[4] Output 3 files:
    - all_invoices.xlsx  (every invoice)
    - exceptions.csv     (only ones needing human review)
    - console summary    (real-time stats)

## How to run

```bash
pip install pdfplumber openpyxl
python init_pos.py             # creates p
python make_sample_invoices.py # creates 5 sample invoices
python pipeline.py             # processes them all
python view_exceptions.py      # shows the

Sample output

Total invoices processed : 5
Auto-approved (OK)       : 1
Exceptions to review     : 4

EXCEPTIONS:
  [EXCEPTION] 02_aws_overbudget.pdf
    Flags: OVER_BUDGET
  [EXCEPTION] 03_unknown_vendor.pdf
    Flags: UNKNOWN_PO_NUMBER
  [EXCEPTION] 04_fedex_no_po.pdf
    Flags: UNKNOWN_PO_NUMBER
  [EXCEPTION] 05_slack_suspicious.pdf
    Flags: OVER_BUDGET, UNUSUALLY_LARGE_AMOUNT

Tech stack

- Python 3.14
- pdfplumber (PDF reading)
- pandas-friendly data flow
- SQLite (PO database)
- openpyxl (Excel output)
- OpenAI (optional upgrade for messy / scanned PDFs)

What it catches

- Invoices with unknown PO numbers (vendor
- Invoices that exceed PO budget
- Invoices with missing PO reference
- Vendor name mismatches (e.g., a typo or impostor vendor)
- Unusually large amounts (>$10K auto-flagged for review)

Target clients

- Small business owners (10-200 invoices/month)
- Bookkeepers / accountants managing multi
- Finance ops teams at startups
- Property managers
- Anyone paying 5+ vendor invoices per month

Project status

v1.0 - Regex-based extraction + SQL validation (works on clean text PDFs)
v2.0 - Planned: OpenAI Vision for scanned/image PDFs
v2.1 - Planned: QuickBooks / Xero direct e

# Invoice Extractor

A Python tool that reads PDF invoices, extracts vendor, date, total, and line items, then saves everything to SQLite and Excel.

## Features
- Reads any PDF invoice (uses pdfplumber)
- Extracts: vendor name, invoice number, date, total amount, line items
- Saves to SQLite database (invoices.db) for querying
- Exports to Excel (.xlsx) with two sheets: Invoices + Line Items
- CLI: drop PDFs in a folder, get Excel out

## How to run

```bash
pip install pdfplumber openpyxl
python extractor.py            # processes all PDFs in the current folder
python query.py                # shows wha

Input

Any PDF invoice with text content. Tested with vendor invoices, utility bills, service receipts.

Output

- invoices.db (SQLite) — queryable databas
- invoices.xlsx (Excel) — two sheets: Invoices and Line Items

Sample extracted data

Vendor:       ACME CLOUD SERVICES
Invoice #:    INV-2026-0452
Date:         2026-06-15
Total:        $303.80
Line items:   5
  - EC2 compute hours - t3.medium ... $96.
  - S3 Standard storage ... $20.00
  - CloudFront data transfer ... $30.00
  - RDS PostgreSQL instance ... $85.00
  - Technical support - Premium ... $49.00

Tech stack

- Python 3.14
- pdfplumber (PDF text extraction)
- openpyxl (Excel writer)
- SQLite (data persistence)

Use cases

- Bookkeepers processing client invoices
- Freelancers tracking expenses
- Small businesses going paperless
- Accountants doing bulk data entry

# Financial Tools for Businesses

A collection of Python automation tools for finance teams, accountants, and small business owners. Each project is self-contained, runs on a laptop with Python 3.10+, and produces real, client-ready output.

## Projects

| # | Project | What it does | Best for |
|---|---------|--------------|----------|
| 1 | [Financial Analyzer](./financial-analyzer) | Reads a bank transactions CSV, auto-categorizes expenses, stores in SQLite, produces spending reports and 6 SQL analytics | Personal finance, freelancers, families |
| 2 | [Invoice Extractor](./invoice-extractor) | Reads PDF invoices, extracts vendor/date/total/line items, exports to SQLite + Excel | Bookkeepers, small businesses, freelancers |
| 3 | [AI Invoice Processing & Validation Pipeline](./invoice-pipeline) | Reads PDF vendor invoices, extracts data, validates against a Purchase Order database, auto-flags discrepancies (over-budget, unknown vendor, missing PO) | Small business finance teams, accountants managing 10+ clients |

## Tech Stack

All projects use the same core stack:

- **Python 3.10+**
- **pandas** - data manipulation
- **pdfplumber** - PDF text extraction
- **openpyxl** - Excel output
- **SQLite** - data persistence + SQL analytics
- **reportlab** - PDF generation (for sample data)
- **OpenAI (optional)** - upgrade path for messy/scanned PDFs

## Why these projects?

I build tools that solve real, recurring pain in finance operations:

- Manual data entry: 5-10 minutes per invoice -> 5 seconds with automation
- Spreadsheet errors: automated validation catches discrepancies humans miss
- Repetitive reporting: one command produces a polished report a non-technical person can read

## How to use this repo

Each project folder is independent. To run any of them:

```bash
cd <project-folder>
pip install -r requirements.txt
python <main-script>.py

See the README inside each project folder for detailed instructions.

About me

I am a Python developer building practical automation tools for finance teams. Available for freelance work on Fiverr and Upwork.

- Fiverr: [your-gig-link-here]
- Upwork: [your-profile-link-here]
- Email: [your-email-here]

License

MIT License - feel free to use, modify, and learn from this code.

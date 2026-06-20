import pdfplumber
import re
import sqlite3
import os
import sys
from datetime import datetime
from openpyxl import Workbook

# Invoice Extractor v1.0
# Reads PDF invoices, extracts vendor/date/amount/items, saves to SQLite + Excel

DATE_PATTERNS = [
    (r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}", "%B %d, %Y"),
    (r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}", None),
    (r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"),
]

AMOUNT_PATTERN = r"\$\s?([\d,]+\.\d{2})"
TOTAL_KEYWORDS = ["total due", "total", "amount due", "balance due", "grand total"]
VENDOR_KEYWORDS = ["invoice", "bill to", "from"]

def extract_text(pdf_path):
    text_pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_pages.append(t)
    return "\n".join(text_pages)

def find_vendor(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for line in lines[:10]:
        lower = line.lower()
        if any(skip in lower for skip in ["invoice", "page", "date", "bill to"]):
            continue
        if re.search(r"[a-zA-Z]", line) and len(line) < 60:
            return line
    return "Unknown Vendor"

def find_date(text):
    for pattern, fmt in DATE_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            raw = m.group(0)
            if fmt:
                try:
                    return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
                except ValueError:
                    continue
            return raw
    return "Unknown Date"

def find_total(text):
    lines = text.split("\n")
    candidates = []
    for line in lines:
        lower = line.lower()
        for kw in TOTAL_KEYWORDS:
            if kw in lower:
                amounts = re.findall(AMOUNT_PATTERN, line)
                if amounts:
                    value = float(amounts[-1].replace(",", ""))
                    candidates.append((kw, value))
    if not candidates:
        all_amounts = re.findall(AMOUNT_PATTERN, text)
        if all_amounts:
            return max(float(a.replace(",", "")) for a in all_amounts)
        return 0.0
    candidates.sort(key=lambda x: (x[0] != "total due", x[0] != "total", -x[1]))
    return candidates[0][1]

def find_invoice_number(text):
    m = re.search(r"invoice\s*#?\s*[:\-]?\s*([A-Z0-9\-]+)", text, re.IGNORECASE)
    return m.group(1) if m else None

def find_line_items(text):
    items = []
    lines = text.split("\n")
    skip_words = ["subtotal", "tax", "total", "balance", "amount due", "description", "qty", "unit price"]
    for line in lines:
        lower = line.lower().strip()
        if any(sw in lower for sw in skip_words):
            continue
        amounts = re.findall(AMOUNT_PATTERN, line)
        if len(amounts) >= 1 and re.search(r"[a-zA-Z]", line):
            desc = re.sub(r"\$\s?[\d,]+\.\d{2}", "", line).strip()
            desc = re.sub(r"\s{2,}", " ", desc)
            if desc and len(desc) > 3:
                items.append({"description": desc, "amount": float(amounts[-1].replace(",", ""))})
    return items

def extract(pdf_path):
    print(f"\n  Reading: {pdf_path}")
    text = extract_text(pdf_path)
    if not text.strip():
        print("  ERROR: Could not extract text from PDF (might be a scanned image)\n")
        return None
    result = {
        "file":          os.path.basename(pdf_path),
        "vendor":        find_vendor(text),
        "invoice_no":    find_invoice_number(text),
        "date":          find_date(text),
        "total":         find_total(text),
        "line_items":    find_line_items(text),
        "extracted_at":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return result

def save_sqlite(records, db="invoices.db"):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file TEXT, vendor TEXT, invoice_no TEXT, date TEXT,
            total REAL, extracted_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS line_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER, description TEXT, amount REAL,
            FOREIGN KEY (invoice_id) REFERENCES invoices(id)
        )
    """)
    for r in records:
        cur.execute(
            "INSERT INTO invoices (file, vendor, invoice_no, date, total, extracted_at) VALUES (?,?,?,?,?,?)",
            (r["file"], r["vendor"], r["invoice_no"], r["date"], r["total"], r["extracted_at"])
        )
        inv_id = cur.lastrowid
        for item in r["line_items"]:
            cur.execute(
                "INSERT INTO line_items (invoice_id, description, amount) VALUES (?,?,?)",
                (inv_id, item["description"], item["amount"])
            )
    conn.commit()
    conn.close()

def save_excel(records, path="invoices.xlsx"):
    wb = Workbook()
    ws_inv = wb.active
    ws_inv.title = "Invoices"
    ws_inv.append(["File", "Vendor", "Invoice #", "Date", "Total", "Extracted At"])
    for r in records:
        ws_inv.append([r["file"], r["vendor"], r["invoice_no"], r["date"], r["total"], r["extracted_at"]])
    ws_items = wb.create_sheet("Line Items")
    ws_items.append(["Invoice File", "Vendor", "Description", "Amount"])
    for r in records:
        for item in r["line_items"]:
            ws_items.append([r["file"], r["vendor"], item["description"], item["amount"]])
    for col_letter in ["A", "B", "C", "D", "E", "F"]:
        ws_inv.column_dimensions[col_letter].width = 22
    for col_letter in ["A", "B", "C", "D"]:
        ws_items.column_dimensions[col_letter].width = 28
    wb.save(path)

def pretty_print(result):
    print("\n" + "=" * 60)
    print("         EXTRACTED INVOICE DATA")
    print("=" * 60)
    print(f"  File         : {result['file']}")
    print(f"  Vendor       : {result['vendor']}")
    print(f"  Invoice #    : {result['invoice_no']}")
    print(f"  Date         : {result['date']}")
    print(f"  Total        : ${result['total']:,.2f}")
    print(f"  Line items   : {len(result['line_items'])}")
    print("  " + "-" * 56)
    for item in result["line_items"]:
        print(f"    - {item['description']:<45} ${item['amount']:>9,.2f}")
    print("=" * 60 + "\n")

def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    pdfs = [f for f in os.listdir(folder) if f.lower().endswith(".pdf")]
    if not pdfs:
        print(f"\n  No PDF files found in: {folder}\n")
        return
    print(f"\n  Found {len(pdfs)} PDF file(s)")
    records = []
    for pdf in pdfs:
        path = os.path.join(folder, pdf)
        result = extract(path)
        if result:
            records.append(result)
            pretty_print(result)
    if records:
        save_sqlite(records)
        save_excel(records)
        print(f"  Saved {len(records)} invoices to invoices.db and invoices.xlsx\n")

if __name__ == "__main__":
    main()

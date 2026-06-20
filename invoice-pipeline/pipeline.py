import os
import re
import sqlite3
from datetime import datetime
import pdfplumber
from openpyxl import Workbook

PO_DB = "purchase_orders.db"
INVOICE_DIR = "invoices"

# ---------- EXTRACTION ----------

def extract_text(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        return "\n".join((p.extract_text() or "") for p in pdf.pages)

def find_vendor(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for line in lines[:8]:
        low = line.lower()
        if any(skip in low for skip in ["invoice", "page", "date", "po ref", "bill to"]):
            continue
        if re.search(r"[A-Za-z]", line) and len(line) < 60:
            return line
    return "UNKNOWN"

def find_invoice_no(text):
    m = re.search(r"invoice\s*#?\s*[:\-]?\s*([A-Z0-9\-]+)", text, re.IGNORECASE)
    return m.group(1) if m else None

def find_po_ref(text):
    m = re.search(r"po\s*(?:ref)?\s*[:\-]?\s*([A-Z0-9\-]+|N/A)", text, re.IGNORECASE)
    if m:
        val = m.group(1)
        if val.upper() != "N/A":
            return val
    return None

def find_date(text):
    patterns = [
        (r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}", "%B %d, %Y"),
        (r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}", None),
        (r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"),
    ]
    for pat, fmt in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            raw = m.group(0)
            if fmt:
                try:
                    return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
                except ValueError:
                    continue
            return raw
    return None

def find_total(text):
    m = re.search(r"TOTAL\s*DUE\s*[:\-]?\s*\$\s?([\d,]+\.\d{2})", text, re.IGNORECASE)
    if m:
        return float(m.group(1).replace(",", ""))
    m = re.search(r"\$\s?([\d,]+\.\d{2})", text)
    if m:
        amts = re.findall(r"\$\s?([\d,]+\.\d{2})", text)
        if amts:
            return max(float(a.replace(",", "")) for a in amts)
    return 0.0

def find_tax(text):
    m = re.search(r"[Tt]ax[^$]*\$\s?([\d,]+\.\d{2})", text)
    return float(m.group(1).replace(",", "")) if m else 0.0

def extract_invoice(pdf_path):
    text = extract_text(pdf_path)
    return {
        "file":          os.path.basename(pdf_path),
        "vendor":        find_vendor(text),
        "invoice_no":    find_invoice_no(text),
        "po_ref":        find_po_ref(text),
        "date":          find_date(text),
        "total":         find_total(text),
        "tax":           find_tax(text),
    }

# ---------- VALIDATION ----------

def load_pos():
    conn = sqlite3.connect(PO_DB)
    cur = conn.cursor()
    cur.execute("SELECT po_id, vendor, max_amount FROM purchase_orders")
    pos = {row[0]: {"vendor": row[1], "max_amount": row[2]} for row in cur.fetchall()}
    conn.close()
    return pos

def validate(invoice, pos):
    flags = []
    po_ref = invoice["po_ref"]

    if not po_ref:
        flags.append("MISSING_PO_REFERENCE")
        return flags

    if po_ref not in pos:
        flags.append("UNKNOWN_PO_NUMBER")
        return flags

    po = pos[po_ref]

    if invoice["vendor"].upper() != po["vendor"].upper():
        if not any(part in invoice["vendor"].upper() for part in po["vendor"].upper().split()):
            flags.append("VENDOR_MISMATCH")

    if invoice["total"] > po["max_amount"]:
        flags.append("OVER_BUDGET")
    elif invoice["total"] > po["max_amount"] * 0.8:
        flags.append("NEAR_BUDGET_LIMIT")

    if invoice["total"] > 10000:
        flags.append("UNUSUALLY_LARGE_AMOUNT")

    if not flags:
        flags.append("OK")
    return flags

# ---------- REPORTING ----------

def save_excel(records, path="all_invoices.xlsx"):
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices"
    headers = ["File", "Vendor", "Invoice #", "PO Ref", "Date", "Total", "Tax", "Status", "Flags"]
    ws.append(headers)
    for r in records:
        ws.append([r["file"], r["vendor"], r["invoice_no"], r["po_ref"] or "(none)",
                   r["date"], r["total"], r["tax"], r["status"], ", ".join(r["flags"])])
    for col, width in zip("ABCDEFGHI", [32, 25, 16, 18, 12, 12, 10, 16, 38]):
        ws.column_dimensions[col].width = width
    wb.save(path)

def save_exceptions(records, path="exceptions.csv"):
    exc = [r for r in records if r["status"] != "OK"]
    with open(path, "w") as f:
        f.write("file,vendor,invoice_no,po_ref,total,status,flags\n")
        for r in exc:
            flags = "|".join(r["flags"])
            f.write(f"{r['file']},{r['vendor']},{r['invoice_no'] or ''},{r['po_ref'] or ''},{r['total']},{r['status']},{flags}\n")
    return exc

def print_summary(records, exceptions):
    ok = [r for r in records if r["status"] == "OK"]
    print("")
    print("=" * 70)
    print("   INVOICE PROCESSING SUMMARY")
    print("=" * 70)
    print(f"  Total invoices processed : {len(records)}")
    print(f"  Auto-approved (OK)       : {len(ok)}")
    print(f"  Exceptions to review     : {len(exceptions)}")
    print("")
    print("  EXCEPTIONS:")
    print("  " + "-" * 66)
    for r in exceptions:
        print(f"    [{r['status']:<20}] {r['file']}")
        print(f"      Vendor: {r['vendor']}  |  Total: ${r['total']:.2f}")
        print(f"      Flags : {', '.join(r['flags'])}")
        print("")
    print("=" * 70)

# ---------- MAIN ----------

def run():
    pdfs = sorted(f for f in os.listdir(INVOICE_DIR) if f.lower().endswith(".pdf"))
    if not pdfs:
        print("No PDF files found in /invoices/")
        return
    print(f"\nProcessing {len(pdfs)} invoice(s) from /{INVOICE_DIR}/")
    pos = load_pos()
    records = []
    for pdf in pdfs:
        inv = extract_invoice(os.path.join(INVOICE_DIR, pdf))
        flags = validate(inv, pos)
        status = "OK" if flags == ["OK"] else "EXCEPTION"
        records.append({**inv, "flags": flags, "status": status})
    save_excel(records)
    exceptions = save_exceptions(records)
    print_summary(records, exceptions)
    print(f"\n  Output files:")
    print(f"    - all_invoices.xlsx  (every invoice, {len(records)} rows)")
    print(f"    - exceptions.csv     (only the {len(exceptions)} needing review)\n")

if __name__ == "__main__":
    run()

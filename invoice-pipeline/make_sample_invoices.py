from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import os

os.makedirs("invoices", exist_ok=True)

def base(c, vendor, address, invoice_no, date, po_ref, items, subtotal, tax, total):
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, 750, vendor)
    c.setFont("Helvetica", 9)
    y = 735
    for line in address:
        c.drawString(50, y, line)
        y -= 12
    c.setFont("Helvetica-Bold", 14)
    c.drawString(420, 750, "INVOICE")
    c.setFont("Helvetica", 10)
    c.drawString(420, 732, "Invoice #: " + invoice_no)
    c.drawString(420, 718, "Date: " + date)
    c.drawString(420, 704, "PO Ref: " + po_ref)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, 645, "Description")
    c.drawString(380, 645, "Qty")
    c.drawString(450, 645, "Unit")
    c.drawString(520, 645, "Total")
    c.line(50, 640, 560, 640)
    yy = 620
    c.setFont("Helvetica", 9)
    for desc, qty, unit, tot in items:
        c.drawString(50, yy, desc)
        c.drawString(380, yy, qty)
        c.drawString(450, yy, unit)
        c.drawString(520, yy, tot)
        yy -= 18
    c.line(50, yy - 3, 560, yy - 3)
    c.setFont("Helvetica", 10)
    c.drawString(420, yy - 20, "Subtotal: " + subtotal)
    c.drawString(420, yy - 35, "Tax (8.5%): " + tax)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(420, yy - 55, "TOTAL DUE: " + total)

def invoice_clean():
    # 1. CLEAN: matches PO-2026-001, within budget
    c = canvas.Canvas("invoices/01_acme_clean.pdf", pagesize=letter)
    base(c, "ACME CLOUD SERVICES", ["123 Market St, San Francisco, CA"], "INV-4521", "June 15, 2026", "PO-2026-001",
         [("EC2 compute hours", "100 hrs", "$0.80", "$80.00"),
          ("S3 storage", "250 GB", "$0.04", "$10.00")],
         "$90.00", "$7.65", "$97.65")
    c.save()

def invoice_over_budget():
    # 2. OVER BUDGET: matches PO but exceeds max_amount
    c = canvas.Canvas("invoices/02_aws_overbudget.pdf", pagesize=letter)
    base(c, "AWS", ["410 Terry Ave N, Seattle, WA"], "AWS-99887", "June 18, 2026", "PO-2026-003",
         [("EC2 large fleet", "1 month", "$1800.00", "$1800.00"),
          ("Data transfer", "500 GB", "$0.50", "$250.00")],
         "$2050.00", "$174.25", "$2224.25")
    c.save()

def invoice_unknown_vendor():
    # 3. UNKNOWN VENDOR: no matching PO at all
    c = canvas.Canvas("invoices/03_unknown_vendor.pdf", pagesize=letter)
    base(c, "MYSTERY VENDOR LLC", ["999 Hidden Lane, Reno, NV"], "MYST-7", "June 19, 2026", "PO-UNKNOWN",
         [("Consulting services", "10 hrs", "$150.00", "$1500.00")],
         "$1500.00", "$127.50", "$1627.50")
    c.save()

def invoice_missing_po():
    # 4. KNOWN VENDOR but no PO reference on the invoice
    c = canvas.Canvas("invoices/04_fedex_no_po.pdf", pagesize=letter)
    base(c, "FEDEX", ["942 South Shady Grove, Memphis, TN"], "FX-77231", "June 20, 2026", "N/A",
         [("Express shipping", "12 pkgs", "$25.00", "$300.00")],
         "$300.00", "$25.50", "$325.50")
    c.save()

def invoice_suspicious_amount():
    # 5. SUSPICIOUS: huge amount, even though PO exists
    c = canvas.Canvas("invoices/05_slack_suspicious.pdf", pagesize=letter)
    base(c, "SLACK", ["500 Howard St, San Francisco, CA"], "SLK-2026-99", "June 20, 2026", "PO-2026-005",
         [("Enterprise plan - 500 seats", "1 year", "$50.00", "$25000.00")],
         "$25000.00", "$2125.00", "$27125.00")
    c.save()

if __name__ == "__main__":
    invoice_clean()
    invoice_over_budget()
    invoice_unknown_vendor()
    invoice_missing_po()
    invoice_suspicious_amount()
    print("Created 5 sample invoices in /invoices/:")
    for f in sorted(os.listdir("invoices")):
        print("  - " + f)

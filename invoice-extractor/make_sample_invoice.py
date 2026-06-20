import pdfplumber
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def make_sample_invoice(path="sample_invoice.pdf"):
    c = canvas.Canvas(path, pagesize=letter)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, 750, "ACME CLOUD SERVICES")
    c.setFont("Helvetica", 10)
    c.drawString(50, 735, "123 Market Street, San Francisco, CA 94103")
    c.drawString(50, 720, "billing@acmecloud.com")
    c.setFont("Helvetica-Bold", 14)
    c.drawString(400, 750, "INVOICE")
    c.setFont("Helvetica", 11)
    c.drawString(400, 730, "Invoice #: INV-2026-0452")
    c.drawString(400, 715, "Date: June 15, 2026")
    c.drawString(400, 700, "Due: July 15, 2026")
    c.setFont("Helvetica", 11)
    c.drawString(50, 670, "Bill To:")
    c.drawString(50, 655, "Abdul Rehman")
    c.drawString(50, 640, "456 Client Ave")
    c.drawString(50, 625, "Boston, MA 02101")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 580, "Description")
    c.drawString(350, 580, "Qty")
    c.drawString(450, 580, "Unit Price")
    c.drawString(520, 580, "Total")
    c.line(50, 575, 560, 575)
    items = [
        ("EC2 compute hours - t3.medium", "120 hrs", "$0.80", "$96.00"),
        ("S3 Standard storage", "500 GB", "$0.04", "$20.00"),
        ("CloudFront data transfer", "250 GB", "$0.12", "$30.00"),
        ("RDS PostgreSQL instance", "1 month", "$85.00", "$85.00"),
        ("Technical support - Premium", "1 plan", "$49.00", "$49.00"),
    ]
    y = 555
    c.setFont("Helvetica", 10)
    for desc, qty, unit, total in items:
        c.drawString(50, y, desc)
        c.drawString(350, y, qty)
        c.drawString(450, y, unit)
        c.drawString(520, y, total)
        y -= 20
    c.line(50, y - 5, 560, y - 5)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(400, y - 30, "Subtotal: $280.00")
    c.drawString(400, y - 50, "Tax (8.5%): $23.80")
    c.drawString(400, y - 70, "TOTAL DUE: $303.80")
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 100, "Payment due within 30 days. Thank you for your business!")
    c.save()
    print(f"Created: {path}")

if __name__ == "__main__":
    make_sample_invoice()

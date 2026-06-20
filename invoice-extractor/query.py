import sqlite3

conn = sqlite3.connect("invoices.db")
cur = conn.cursor()

print("")
print("=" * 65)
print("   INVOICE DATABASE CONTENTS")
print("=" * 65)
cur.execute("SELECT vendor, invoice_no, date, total FROM invoices")
rows = cur.fetchall()
print("")
print("  VENDOR                    INV#            DATE         TOTAL")
print("  " + "-" * 61)
for vendor, inv, date, total in rows:
    print(f"  {vendor:<26} {str(inv):<15} {date:<12} ${total:.2f}")

print("")
cur.execute("SELECT COUNT(*) FROM line_items")
n_items = cur.fetchone()[0]
print(f"  Total line items stored: {n_items}")
print("")
print("=" * 65)
print("")

conn.close()

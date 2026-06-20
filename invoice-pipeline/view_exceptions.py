import csv
with open("exceptions.csv") as f:
    rows = list(csv.reader(f))
print("")
print("=" * 90)
print("   EXCEPTIONS REPORT (only invoices needing human review)")
print("=" * 90)
print("")
for row in rows:
    print("  | ".join(c.ljust(20) for c in row))
print("")
print(f"Total exceptions: {len(rows) - 1}")
print("=" * 90)

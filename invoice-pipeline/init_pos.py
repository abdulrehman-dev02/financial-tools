import sqlite3

DB = "purchase_orders.db"

POS = [
    # po_id, vendor, max_amount, project, approver
    ("PO-2026-001", "ACME CLOUD SERVICES",  500.00,  "Cloud Infrastructure", "Sarah Lee"),
    ("PO-2026-002", "OFFICE DEPOT",         300.00,  "Office Supplies",      "John Park"),
    ("PO-2026-003", "AWS",                 2000.00,  "Cloud Infrastructure", "Sarah Lee"),
    ("PO-2026-004", "GODADDY",              150.00,  "Domain & Hosting",     "Mike Chen"),
    ("PO-2026-005", "SLACK",                500.00,  "Software Subscriptions", "Sarah Lee"),
    ("PO-2026-006", "FEDEX",                400.00,  "Shipping & Logistics", "John Park"),
    ("PO-2026-007", "WEWORK",              3000.00,  "Office Rent",          "CFO Office"),
    ("PO-2026-008", "FIGMA",                300.00,  "Design Tools",         "Mike Chen"),
]

def init():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS purchase_orders")
    cur.execute("""
        CREATE TABLE purchase_orders (
            po_id TEXT PRIMARY KEY,
            vendor TEXT NOT NULL,
            max_amount REAL NOT NULL,
            project TEXT,
            approver TEXT
        )
    """)
    cur.executemany(
        "INSERT INTO purchase_orders VALUES (?, ?, ?, ?, ?)",
        POS
    )
    conn.commit()

    cur.execute("SELECT COUNT(*) FROM purchase_orders")
    n = cur.fetchone()[0]
    conn.close()
    print(f"Created {DB} with {n} purchase orders")

if __name__ == "__main__":
    init()

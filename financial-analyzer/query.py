import sqlite3
from datetime import datetime

DB = "finance.db"

QUERIES = {
    "1. Total spending per category": """
        SELECT category, COUNT(*) as n, ROUND(SUM(amount), 2) as total
        FROM transactions
        GROUP BY category
        ORDER BY total
    """,

    "2. Top 5 largest expenses": """
        SELECT date, description, category, amount
        FROM transactions
        WHERE category != 'Income'
        ORDER BY amount ASC
        LIMIT 5
    """,

    "3. Spending per day": """
        SELECT date, COUNT(*) as txns, ROUND(SUM(amount), 2) as spent
        FROM transactions
        WHERE category != 'Income'
        GROUP BY date
        ORDER BY date
    """,

    "4. Average transaction by category": """
        SELECT category, ROUND(AVG(amount), 2) as avg_amount, COUNT(*) as n
        FROM transactions
        WHERE category != 'Income'
        GROUP BY category
        ORDER BY avg_amount
    """,

    "5. Income vs Expenses summary": """
        SELECT
            SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END) as income,
            SUM(CASE WHEN category != 'Income' THEN amount ELSE 0 END) as expenses,
            ROUND(
              SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END) +
              SUM(CASE WHEN category != 'Income' THEN amount ELSE 0 END), 2
            ) as net
        FROM transactions
    """,

    "6. Days with highest spending": """
        SELECT date, ROUND(SUM(amount), 2) as daily_total
        FROM transactions
        WHERE category != 'Income'
        GROUP BY date
        ORDER BY daily_total ASC
        LIMIT 3
    """,
}

def run():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    print("\n" + "=" * 60)
    print("   SQL INSIGHTS - Financial Analyzer")
    print("=" * 60)
    for title, sql in QUERIES.items():
        print(f"\n>>> {title}\n")
        cur.execute(sql)
        rows = cur.fetchall()
        if not rows:
            print("  (no rows)")
            continue
        col_names = [d[0] for d in cur.description]
        widths = [max(len(str(c)), max((len(str(r[i])) for r in rows), default=0)) for i, c in enumerate(col_names)]
        print("  " + " | ".join(c.ljust(w) for c, w in zip(col_names, widths)))
        print("  " + "-+-".join("-" * w for w in widths))
        for row in rows:
            print("  " + " | ".join(str(v).ljust(w) for v, w in zip(row, widths)))
    conn.close()
    print("\n" + "=" * 60 + "\n")

if __name__ == "__main__":
    run()
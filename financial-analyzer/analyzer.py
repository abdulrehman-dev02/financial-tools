import pandas as pd
import sqlite3
import re
from datetime import datetime

# Financial Analyzer v1.0 - Local Mode (Free)
# Categorizes expenses using keyword matching

CATEGORY_RULES = {
    "Food & Dining":   ["restaurant", "cafe", "pizza", "burger", "starbucks", "mcdonald", "kfc", "subway", "food", "dinner", "lunch", "breakfast", "coffee", "grocer", "walmart", "supermarket"],
    "Transport":       ["uber", "lyft", "taxi", "bus", "train", "metro", "gas", "fuel", "petrol", "parking", "toll", "flight", "airline"],
    "Shopping":        ["amazon", "ebay", "aliexpress", "mall", "clothes", "shoes", "shirt", "dress", "zara", "h&m", "nike"],
    "Bills & Utilities":["electric", "electricity", "water", "internet", "wifi", "phone", "bill", "utility", "rent", "insurance"],
    "Entertainment":   ["netflix", "spotify", "movie", "cinema", "game", "playstation", "xbox", "youtube", "concert"],
    "Health":          ["pharmacy", "doctor", "hospital", "clinic", "medicine", "gym", "fitness", "dental"],
    "Education":       ["book", "course", "udemy", "coursera", "tuition", "school", "university"],
    "Income":          ["salary", "payroll", "wage", "bonus", "deposit", "freelance", "invoice", "payment received"],
    "Transfer":        ["transfer", "withdraw", "atm", "zelle", "venmo", "paypal", "bank"],
}

def categorize(description):
    desc = str(description).lower()
    for category, keywords in CATEGORY_RULES.items():
        for kw in keywords:
            if kw in desc:
                return category
    return "Other"

def analyze(csv_path):
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"\n  File not found: {csv_path}\n")
        return
    except Exception as e:
        print(f"\n  Error reading CSV: {e}\n")
        return

    cols = {c.lower().strip(): c for c in df.columns}
    date_col   = cols.get("date")   or list(df.columns)[0]
    desc_col   = cols.get("description") or cols.get("merchant") or list(df.columns)[1]
    amount_col = cols.get("amount") or list(df.columns)[2]

    print(f"\n  Loaded {len(df)} transactions\n")

    df["category"] = df[desc_col].apply(categorize)

    conn = sqlite3.connect("finance.db")
    df[[date_col, desc_col, amount_col, "category"]].rename(
        columns={date_col: "date", desc_col: "description", amount_col: "amount"}
    ).to_sql("transactions", conn, if_exists="replace", index=False)
    conn.close()

    df["amount"] = pd.to_numeric(df[amount_col], errors="coerce")
    expenses = df[df["category"] != "Income"]
    income   = df[df["category"] == "Income"]
    total_spent  = expenses["amount"].sum()
    total_earned = income["amount"].sum()
    net = total_earned - abs(total_spent)
    savings_rate = (net / total_earned * 100) if total_earned > 0 else 0

    print("=" * 60)
    print("         FINANCIAL REPORT")
    print("=" * 60)
    print(f"  Total earned :  ${total_earned:>10,.2f}")
    print(f"  Total spent  :  ${abs(total_spent):>10,.2f}")
    print(f"  Net savings  :  ${net:>10,.2f}")
    print(f"  Savings rate :  {savings_rate:>10.1f}%")
    print("=" * 60)
    print("\n  Spending by category:\n")
    by_cat = expenses.groupby("category")["amount"].sum().sort_values()
    for cat, amt in by_cat.items():
        pct = abs(amt) / abs(total_spent) * 100 if total_spent != 0 else 0
        bar = "#" * int(pct / 2)
        print(f"  {cat:<20} ${abs(amt):>9,.2f}  {pct:>5.1f}%  {bar}")
    print("\n" + "=" * 60)
    print("  Saved to database: finance.db (table: transactions)")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    import sys
    csv = sys.argv[1] if len(sys.argv) > 1 else "transactions.csv"
    analyze(csv)

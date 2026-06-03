"""
Finance Tracker — Category Editor
Review and manually reassign categories for flagged transactions.
"""

import sys
import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
MASTER_CSV = BASE_DIR / "data" / "finance_master.csv"
RULES_FILE = BASE_DIR / "data" / "category_rules.json"


def list_categories() -> list[str]:
    rules = json.loads(RULES_FILE.read_text())["rules"]
    return sorted(set(r["category"] for r in rules))


def show_needs_review(limit: int = 30):
    if not MASTER_CSV.exists():
        print("No master file found. Run importer.py first.")
        return

    df = pd.read_csv(MASTER_CSV, dtype=str)
    flagged = df[df["needs_review"].str.lower() == "true"].head(limit)

    if flagged.empty:
        print("No transactions flagged for review.")
        return

    print(f"\n{'#':<4} {'Date':<12} {'Merchant':<30} {'Amount':>10} {'Category':<20} {'Confidence'}")
    print("-" * 85)
    for idx, (_, row) in enumerate(flagged.iterrows()):
        print(f"{idx:<4} {row['date']:<12} {str(row['merchant'])[:28]:<30} {row['amount']:>10} {row['category']:<20} {row['confidence']}")

    return flagged


def reassign(transaction_id: str, category: str, subcategory: str = "", notes: str = ""):
    df = pd.read_csv(MASTER_CSV, dtype=str)
    mask = df["transaction_id"] == transaction_id

    if not mask.any():
        print(f"Transaction {transaction_id} not found.")
        return

    df.loc[mask, "category"] = category
    df.loc[mask, "subcategory"] = subcategory
    df.loc[mask, "needs_review"] = "False"
    df.loc[mask, "confidence"] = "1.0"
    if notes:
        df.loc[mask, "notes"] = notes

    df.to_csv(MASTER_CSV, index=False)
    df.to_excel(BASE_DIR / "data" / "finance_master.xlsx", index=False)
    print(f"Updated {transaction_id} → {category} / {subcategory}")


def interactive_review():
    df = pd.read_csv(MASTER_CSV, dtype=str)
    flagged = df[df["needs_review"].str.lower() == "true"]

    if flagged.empty:
        print("Nothing to review.")
        return

    categories = list_categories()
    print(f"\nAvailable categories: {', '.join(categories)}\n")

    updated = 0
    for _, row in flagged.iterrows():
        print(f"\nDate: {row['date']}  |  {row['merchant']}  |  £{row['amount']}")
        print(f"Description: {row['description']}")
        print(f"Current category: {row['category']} / {row['subcategory']}  (confidence: {row['confidence']})")

        new_cat = input("New category (Enter to keep, 's' to skip all): ").strip()
        if new_cat.lower() == "s":
            break
        if not new_cat:
            continue

        new_sub = input("Subcategory (optional): ").strip()
        note = input("Note (optional): ").strip()
        reassign(row["transaction_id"], new_cat, new_sub, note)
        updated += 1

    print(f"\nUpdated {updated} transactions.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        interactive_review()
    elif sys.argv[1] == "show":
        show_needs_review(int(sys.argv[2]) if len(sys.argv) > 2 else 30)
    elif sys.argv[1] == "set" and len(sys.argv) >= 4:
        tid = sys.argv[2]
        cat = sys.argv[3]
        sub = sys.argv[4] if len(sys.argv) > 4 else ""
        reassign(tid, cat, sub)
    else:
        print("Usage:")
        print("  python editor.py                          # interactive review")
        print("  python editor.py show [limit]             # list flagged transactions")
        print("  python editor.py set <tx_id> <cat> [sub]  # reassign one transaction")

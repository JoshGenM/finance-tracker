"""
Finance Tracker — Importer
Reads a Starling Bank CSV export (or other banks), normalises to the standard
schema, categorises transactions, and merges into the master file.
"""

import json
import re
import hashlib
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
RULES_FILE = BASE_DIR / "data" / "category_rules.json"
MASTER_CSV = BASE_DIR / "data" / "finance_master.csv"
MASTER_XLSX = BASE_DIR / "data" / "finance_master.xlsx"

STANDARD_COLUMNS = [
    "date", "description", "merchant", "amount", "currency", "type",
    "balance", "category", "subcategory", "account", "source_bank",
    "import_date", "transaction_id", "confidence", "needs_review", "notes"
]

# ---------------------------------------------------------------------------
# Column detection — maps known bank header names to standard field names
# ---------------------------------------------------------------------------

STARLING_MAP = {
    "date": "date",
    "counter party": "merchant",
    "reference": "description",
    "type": "raw_type",
    "amount (gbp)": "amount",
    "balance (gbp)": "balance",
    "spending category": "hint_category",
    "notes": "notes",
}

GENERIC_MAP = {
    "date": "date",
    "transaction date": "date",
    "description": "description",
    "merchant": "merchant",
    "amount": "amount",
    "debit": "debit",
    "credit": "credit",
    "balance": "balance",
    "currency": "currency",
    "type": "raw_type",
}

AMEX_MAP = {
    "date": "date",
    "description": "description",
    "amount": "amount",
}


def detect_bank(headers: list[str]) -> str:
    h = [c.lower().strip() for c in headers]
    if "counter party" in h and "spending category" in h:
        return "Starling"
    if set(h) == {"date", "description", "amount"}:
        return "Amex"
    return "Generic"


def load_statement(filepath: str) -> tuple[pd.DataFrame, str]:
    path = Path(filepath)
    if path.suffix.lower() in (".xlsx", ".xls"):
        raw = pd.read_excel(path)
    else:
        raw = pd.read_csv(path)

    raw.columns = [c.strip() for c in raw.columns]
    bank = detect_bank(list(raw.columns))
    return raw, bank


def apply_column_map(df: pd.DataFrame, bank: str) -> pd.DataFrame:
    if bank == "Starling":
        col_map = STARLING_MAP
    elif bank == "Amex":
        col_map = AMEX_MAP
    else:
        col_map = GENERIC_MAP

    rename = {}
    for col in df.columns:
        key = col.lower().strip()
        if key in col_map:
            rename[col] = col_map[key]
    df = df.rename(columns=rename)

    if "debit" in df.columns and "credit" in df.columns:
        df["amount"] = df["credit"].fillna(0) - df["debit"].fillna(0)
        df.drop(columns=["debit", "credit"], inplace=True, errors="ignore")

    # Amex exports positive = charge (expense); negate to match standard sign convention
    if bank == "Amex" and "amount" in df.columns:
        df["amount"] = df["amount"] * -1

    return df


# ---------------------------------------------------------------------------
# Cleaning
# ---------------------------------------------------------------------------

def clean_date(val) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return s


def clean_amount(val) -> float:
    if pd.isna(val):
        return 0.0
    s = re.sub(r"[^\d.\-]", "", str(val))
    try:
        return float(s)
    except ValueError:
        return 0.0


def clean_text(val) -> str:
    if pd.isna(val):
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def normalise_merchant(raw: str, normalisation_map: dict) -> str:
    upper = raw.upper().strip()
    for pattern, replacement in normalisation_map.items():
        if upper.startswith(pattern.upper()):
            return replacement
    return raw.title()


# ---------------------------------------------------------------------------
# Categorisation
# ---------------------------------------------------------------------------

def categorise(description: str, merchant: str, amount: float, rules: list, threshold: float) -> dict:
    text = f"{description} {merchant}".lower()
    best = {"category": "Uncategorised", "subcategory": "", "confidence": 0.0, "needs_review": True}

    for rule in rules:
        for kw in rule["keywords"]:
            if kw.lower() in text:
                score = len(kw) / max(len(text), 1)
                score = min(score + 0.5, 1.0)
                if score > best["confidence"]:
                    best = {
                        "category": rule["category"],
                        "subcategory": rule["subcategory"],
                        "confidence": round(score, 3),
                        "needs_review": score < threshold,
                    }

    if amount > 0 and best["category"] == "Uncategorised":
        best["category"] = "Income"
        best["subcategory"] = "Credit"
        best["confidence"] = 0.3
        best["needs_review"] = True

    return best


# ---------------------------------------------------------------------------
# Dedup
# ---------------------------------------------------------------------------

def make_transaction_id(date: str, amount: str, description: str) -> str:
    raw = f"{date}|{amount}|{description}".lower().strip()
    return hashlib.md5(raw.encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Main import pipeline
# ---------------------------------------------------------------------------

def import_statement(filepath: str, account_name: str = "Current Account") -> pd.DataFrame:
    rules_data = json.loads(RULES_FILE.read_text())
    rules = rules_data["rules"]
    norm_map = rules_data["merchant_normalisation"]
    threshold = rules_data["needs_review_threshold"]

    raw, bank = load_statement(filepath)
    df = apply_column_map(raw, bank)

    rows = []
    today = datetime.today().strftime("%Y-%m-%d")

    for _, row in df.iterrows():
        date = clean_date(row.get("date", ""))
        desc = clean_text(row.get("description", row.get("merchant", "")))
        merchant_raw = clean_text(row.get("merchant", desc))
        merchant = normalise_merchant(merchant_raw, norm_map)
        amount = clean_amount(row.get("amount", 0))
        balance = clean_amount(row.get("balance", ""))
        notes = clean_text(row.get("notes", ""))

        tx_type = "Credit" if amount > 0 else "Debit"
        raw_type = clean_text(row.get("raw_type", ""))
        if raw_type:
            tx_type = raw_type

        cat = categorise(desc, merchant, amount, rules, threshold)

        tid = make_transaction_id(date, str(amount), desc)

        rows.append({
            "date": date,
            "description": desc,
            "merchant": merchant,
            "amount": amount,
            "currency": clean_text(row.get("currency", "GBP")) or "GBP",
            "type": tx_type,
            "balance": balance,
            "category": cat["category"],
            "subcategory": cat["subcategory"],
            "account": account_name,
            "source_bank": bank,
            "import_date": today,
            "transaction_id": tid,
            "confidence": cat["confidence"],
            "needs_review": cat["needs_review"],
            "notes": notes,
        })

    return pd.DataFrame(rows, columns=STANDARD_COLUMNS)


def merge_into_master(new_df: pd.DataFrame) -> dict:
    if MASTER_CSV.exists():
        master = pd.read_csv(MASTER_CSV, dtype=str)
    else:
        master = pd.DataFrame(columns=STANDARD_COLUMNS)

    existing_ids = set(master["transaction_id"].dropna().tolist()) if "transaction_id" in master.columns else set()

    new_df["transaction_id"] = new_df["transaction_id"].astype(str)
    added = new_df[~new_df["transaction_id"].isin(existing_ids)]
    duplicates = len(new_df) - len(added)

    if not added.empty:
        master = pd.concat([master, added], ignore_index=True)
        master["date"] = pd.to_datetime(master["date"], errors="coerce")
        master = master.sort_values("date", ascending=False)
        master["date"] = master["date"].dt.strftime("%Y-%m-%d")
        master.to_csv(MASTER_CSV, index=False)
        master.to_excel(MASTER_XLSX, index=False)

    return {
        "new_transactions": len(added),
        "duplicates_skipped": duplicates,
        "total_in_master": len(master),
    }


def run(filepath: str, account_name: str = "Current Account"):
    print(f"Importing: {filepath}")
    new_df = import_statement(filepath, account_name)
    result = merge_into_master(new_df)
    print(f"  Added:    {result['new_transactions']} transactions")
    print(f"  Skipped:  {result['duplicates_skipped']} duplicates")
    print(f"  Master:   {result['total_in_master']} total records")
    needs_review = new_df[new_df["needs_review"] == True]
    if not needs_review.empty:
        print(f"  Review:   {len(needs_review)} transactions need category review")
    return new_df


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python importer.py <path_to_statement.csv> [Account Name]")
        sys.exit(1)
    account = sys.argv[2] if len(sys.argv) > 2 else "Current Account"
    run(sys.argv[1], account)

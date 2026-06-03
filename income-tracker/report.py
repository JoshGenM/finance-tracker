"""
Finance Tracker — Reporting Dashboard
Prints monthly summaries, spending by category, income vs expenses,
trends, subscriptions, and largest transactions to the terminal.
Also exports a formatted Excel report.
"""

import sys
from pathlib import Path
from datetime import datetime

import pandas as pd

BASE_DIR = Path(__file__).parent
MASTER_CSV = BASE_DIR / "data" / "finance_master.csv"


def load_master() -> pd.DataFrame:
    if not MASTER_CSV.exists():
        print("No master file. Run importer.py first.")
        sys.exit(1)
    df = pd.read_csv(MASTER_CSV, dtype=str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    return df


def get_period(df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
    return df[(df["date"].dt.year == year) & (df["date"].dt.month == month)]


def monthly_summary(df: pd.DataFrame, year: int, month: int):
    period = get_period(df, year, month)
    if period.empty:
        print(f"No data for {year}-{month:02d}")
        return

    income = period[period["amount"] > 0]["amount"].sum()
    expenses = period[period["amount"] < 0]["amount"].sum()
    net = income + expenses
    savings_rate = (net / income * 100) if income > 0 else 0

    print(f"\n{'='*50}")
    print(f"  {datetime(year, month, 1).strftime('%B %Y')} Summary")
    print(f"{'='*50}")
    print(f"  Income:       £{income:>10.2f}")
    print(f"  Expenses:     £{expenses:>10.2f}")
    print(f"  Net:          £{net:>10.2f}")
    print(f"  Savings Rate: {savings_rate:>9.1f}%")
    print(f"  Transactions: {len(period):>9}")


def spend_by_category(df: pd.DataFrame, year: int, month: int):
    period = get_period(df, year, month)
    debits = period[period["amount"] < 0].copy()
    debits["amount"] = debits["amount"].abs()

    by_cat = debits.groupby("category")["amount"].sum().sort_values(ascending=False)

    print(f"\n  Spending by Category ({datetime(year, month, 1).strftime('%B %Y')})")
    print(f"  {'-'*40}")
    for cat, total in by_cat.items():
        bar = "█" * int(total / max(by_cat.max(), 1) * 20)
        print(f"  {cat:<22} £{total:>8.2f}  {bar}")


def monthly_trends(df: pd.DataFrame, months: int = 6):
    df = df.copy()
    df["month"] = df["date"].dt.to_period("M")
    recent = sorted(df["month"].unique())[-months:]
    df = df[df["month"].isin(recent)]

    summary = df.groupby("month").apply(lambda g: pd.Series({
        "income": g[g["amount"] > 0]["amount"].sum(),
        "expenses": g[g["amount"] < 0]["amount"].sum(),
        "net": g["amount"].sum(),
    }))

    print(f"\n  Last {months} Months Trend")
    print(f"  {'Month':<10} {'Income':>10} {'Expenses':>10} {'Net':>10}")
    print(f"  {'-'*44}")
    for period, row in summary.iterrows():
        print(f"  {str(period):<10} £{row['income']:>8.2f} £{abs(row['expenses']):>8.2f} £{row['net']:>8.2f}")


def largest_transactions(df: pd.DataFrame, year: int, month: int, n: int = 10):
    period = get_period(df, year, month)
    debits = period[period["amount"] < 0].copy()
    debits["amount"] = debits["amount"].abs()
    top = debits.nlargest(n, "amount")[["date", "merchant", "category", "amount"]]

    print(f"\n  Top {n} Transactions ({datetime(year, month, 1).strftime('%B %Y')})")
    print(f"  {'Date':<12} {'Merchant':<28} {'Category':<18} {'Amount':>8}")
    print(f"  {'-'*70}")
    for _, row in top.iterrows():
        print(f"  {str(row['date'].date()):<12} {str(row['merchant'])[:26]:<28} {str(row['category'])[:16]:<18} £{row['amount']:>6.2f}")


def subscriptions(df: pd.DataFrame):
    subs = df[df["category"].str.lower().isin(["subscriptions", "entertainment"])].copy()
    subs = subs[subs["amount"] < 0]
    recent = subs["date"].max()
    if pd.isna(recent):
        return
    last_month = subs[subs["date"] >= recent - pd.DateOffset(months=1)]
    by_merchant = last_month.groupby("merchant")["amount"].sum().sort_values()

    print(f"\n  Subscriptions (last 30 days)")
    print(f"  {'-'*40}")
    total = 0
    for merchant, amount in by_merchant.items():
        print(f"  {str(merchant):<30} £{abs(amount):>7.2f}/mo")
        total += abs(amount)
    print(f"  {'TOTAL':<30} £{total:>7.2f}/mo")


def export_excel_report(df: pd.DataFrame, year: int, month: int):
    period = get_period(df, year, month)
    outfile = BASE_DIR / "data" / f"report_{year}_{month:02d}.xlsx"

    with pd.ExcelWriter(outfile, engine="openpyxl") as writer:
        period.to_excel(writer, sheet_name="Transactions", index=False)

        debits = period[period["amount"] < 0].copy()
        debits["amount"] = debits["amount"].abs()
        summary = debits.groupby(["category", "subcategory"])["amount"].sum().reset_index()
        summary.columns = ["Category", "Subcategory", "Total (£)"]
        summary.to_excel(writer, sheet_name="By Category", index=False)

        income_row = [{"Category": "Income", "Total (£)": period[period["amount"] > 0]["amount"].sum()}]
        expense_row = [{"Category": "Expenses", "Total (£)": debits["amount"].sum()}]
        cashflow = pd.DataFrame(income_row + expense_row)
        cashflow.to_excel(writer, sheet_name="Cash Flow", index=False)

    print(f"\n  Report saved: {outfile.name}")


def run(year: int = None, month: int = None, export: bool = False):
    df = load_master()
    today = datetime.today()
    year = year or today.year
    month = month or today.month

    monthly_summary(df, year, month)
    spend_by_category(df, year, month)
    largest_transactions(df, year, month)
    monthly_trends(df)
    subscriptions(df)

    if export:
        export_excel_report(df, year, month)


if __name__ == "__main__":
    year = int(sys.argv[1]) if len(sys.argv) > 1 else None
    month = int(sys.argv[2]) if len(sys.argv) > 2 else None
    export = "--export" in sys.argv
    run(year, month, export)

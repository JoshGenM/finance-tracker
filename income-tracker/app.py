"""
Finance Tracker — Web Dashboard
Serves interactive charts from finance_master.csv (or live Starling CSVs as fallback).
"""

import json
from pathlib import Path
from datetime import datetime

import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).parent
MASTER_CSV = BASE_DIR / "data" / "finance_master.csv"
STARLING_DIR = BASE_DIR / "imports" / "starling"

app = Flask(__name__)


def load_data() -> pd.DataFrame:
    if MASTER_CSV.exists() and MASTER_CSV.stat().st_size > 0:
        df = pd.read_csv(MASTER_CSV, dtype=str)
    else:
        from importer import import_statement, STANDARD_COLUMNS
        frames = []
        for f in sorted(STARLING_DIR.glob("*.csv")):
            if "template" in f.name.lower():
                continue
            try:
                frames.append(import_statement(str(f)))
            except Exception:
                pass
        if not frames:
            return pd.DataFrame()
        df = pd.concat(frames, ignore_index=True)

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df.dropna(subset=["date"])


def get_available_months(df: pd.DataFrame) -> list[dict]:
    months = df["date"].dt.to_period("M").unique()
    return sorted(
        [{"value": str(m), "label": m.to_timestamp().strftime("%B %Y")} for m in months],
        key=lambda x: x["value"],
        reverse=True,
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/months")
def api_months():
    df = load_data()
    if df.empty:
        return jsonify([])
    return jsonify(get_available_months(df))


@app.route("/api/summary")
def api_summary():
    """KPI cards + monthly trend bar chart data."""
    df = load_data()
    if df.empty:
        return jsonify({})

    # Monthly trend (all months)
    df["month"] = df["date"].dt.to_period("M")
    grouped = df.groupby("month").apply(lambda g: pd.Series({
        "income": float(g[g["amount"] > 0]["amount"].sum()),
        "expenses": float(g[g["amount"] < 0]["amount"].abs().sum()),
        "net": float(g["amount"].sum()),
        "count": int(len(g)),
    })).reset_index()
    grouped["month"] = grouped["month"].astype(str)
    grouped = grouped.sort_values("month")

    # Selected period KPIs
    period_str = request.args.get("period")
    if period_str:
        try:
            p = pd.Period(period_str, freq="M")
            period = df[(df["date"].dt.year == p.year) & (df["date"].dt.month == p.month)]
        except Exception:
            period = df
    else:
        latest = df["date"].max()
        period = df[(df["date"].dt.year == latest.year) & (df["date"].dt.month == latest.month)]

    income = float(period[period["amount"] > 0]["amount"].sum())
    expenses = float(period[period["amount"] < 0]["amount"].abs().sum())
    net = income - expenses
    savings_rate = round((net / income * 100), 1) if income > 0 else 0

    return jsonify({
        "kpi": {
            "income": income,
            "expenses": expenses,
            "net": net,
            "savings_rate": savings_rate,
            "transactions": int(len(period)),
        },
        "trend": grouped.to_dict(orient="records"),
    })


@app.route("/api/categories")
def api_categories():
    """Spending breakdown by category and subcategory for pie charts."""
    df = load_data()
    if df.empty:
        return jsonify({})

    period_str = request.args.get("period")
    if period_str:
        try:
            p = pd.Period(period_str, freq="M")
            df = df[(df["date"].dt.year == p.year) & (df["date"].dt.month == p.month)]
        except Exception:
            pass

    debits = df[df["amount"] < 0].copy()
    debits["amount"] = debits["amount"].abs()

    by_cat = (
        debits.groupby("category")["amount"].sum()
        .reset_index()
        .rename(columns={"amount": "total"})
        .sort_values("total", ascending=False)
    )

    by_subcat = (
        debits.groupby(["category", "subcategory"])["amount"].sum()
        .reset_index()
        .rename(columns={"amount": "total"})
        .sort_values("total", ascending=False)
    )

    return jsonify({
        "by_category": by_cat.to_dict(orient="records"),
        "by_subcategory": by_subcat.to_dict(orient="records"),
    })


@app.route("/api/income")
def api_income():
    """Income breakdown by category/subcategory."""
    df = load_data()
    if df.empty:
        return jsonify({})

    period_str = request.args.get("period")
    if period_str:
        try:
            p = pd.Period(period_str, freq="M")
            df = df[(df["date"].dt.year == p.year) & (df["date"].dt.month == p.month)]
        except Exception:
            pass

    credits = df[df["amount"] > 0].copy()

    by_cat = (
        credits.groupby("category")["amount"].sum()
        .reset_index()
        .rename(columns={"amount": "total"})
        .sort_values("total", ascending=False)
    )

    by_merchant = (
        credits.groupby("merchant")["amount"].sum()
        .reset_index()
        .rename(columns={"amount": "total"})
        .sort_values("total", ascending=False)
        .head(10)
    )

    return jsonify({
        "by_category": by_cat.to_dict(orient="records"),
        "by_merchant": by_merchant.to_dict(orient="records"),
    })


@app.route("/api/transactions")
def api_transactions():
    """Paginated transaction list with optional filters."""
    df = load_data()
    if df.empty:
        return jsonify({"data": [], "total": 0})

    period_str = request.args.get("period")
    if period_str:
        try:
            p = pd.Period(period_str, freq="M")
            df = df[(df["date"].dt.year == p.year) & (df["date"].dt.month == p.month)]
        except Exception:
            pass

    tx_type = request.args.get("type")
    if tx_type == "income":
        df = df[df["amount"] > 0]
    elif tx_type == "expense":
        df = df[df["amount"] < 0]

    df = df.sort_values("date", ascending=False)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    cols = ["date", "merchant", "description", "category", "subcategory", "amount", "type", "needs_review"]
    df = df[[c for c in cols if c in df.columns]]

    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 50))
    total = len(df)
    df = df.iloc[(page - 1) * per_page: page * per_page]

    records = df.to_dict(orient="records")
    for r in records:
        if "amount" in r:
            r["amount"] = float(r["amount"])

    return jsonify({"data": records, "total": total, "page": page, "per_page": per_page})


if __name__ == "__main__":
    app.run(debug=True, port=5050)

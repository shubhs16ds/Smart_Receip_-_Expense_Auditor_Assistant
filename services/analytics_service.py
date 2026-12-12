import pandas as pd
from storage.ledger import get_records


def get_dataframe():
    df = pd.DataFrame(get_records())
    if df.empty:
        return df
    for column in ("total_usd", "total_local", "subtotal_local", "tax_local", "tip_local"):
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    if "transaction_date" in df.columns:
        df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    return df


def build_context(df):
    if df.empty:
        return "No expense records available."
    total = df["total_usd"].fillna(0).sum() if "total_usd" in df else 0
    category_totals = (df.groupby("category")["total_usd"].sum().sort_values(ascending=False).head(10).round(2).to_dict()
                       if {"category", "total_usd"}.issubset(df.columns) else {})
    vendor_totals = (df.groupby("vendor_name")["total_usd"].sum().sort_values(ascending=False).head(10).round(2).to_dict()
                     if {"vendor_name", "total_usd"}.issubset(df.columns) else {})
    statuses = df["audit_status"].value_counts().to_dict() if "audit_status" in df else {}
    monthly = {}
    if {"transaction_date", "total_usd"}.issubset(df.columns):
        valid_dates = df.dropna(subset=["transaction_date"])
        monthly = valid_dates.assign(month=valid_dates.transaction_date.dt.to_period("M").astype(str)).groupby("month")["total_usd"].sum().round(2).tail(12).to_dict()
    return (f"Record count: {len(df)}; total USD: {total:.2f}; category totals USD: {category_totals}; "
            f"vendor totals USD: {vendor_totals}; audit statuses: {statuses}; monthly totals USD: {monthly}")

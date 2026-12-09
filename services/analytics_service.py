import pandas as pd
from storage.ledger import get_records
def get_dataframe():
    df = pd.DataFrame(get_records())
    if df.empty: return df
    for c in ["total_usd","total_local","subtotal_local","tax_local","tip_local"]:
        if c in df: df[c] = pd.to_numeric(df[c], errors="coerce")
    if "transaction_date" in df: df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    return df
def build_context(df):
    if df.empty: return "No expense records available."
    total = df["total_usd"].fillna(0).sum() if "total_usd" in df else 0
    cats = df.groupby("category")["total_usd"].sum().sort_values(ascending=False).head(10).round(2).to_dict()
    vendors = df.groupby("vendor_name")["total_usd"].sum().sort_values(ascending=False).head(10).round(2).to_dict()
    statuses = df["audit_status"].value_counts().to_dict() if "audit_status" in df else {}
    monthly = {}
    if "transaction_date" in df and df["transaction_date"].notna().any():
        monthly = df.dropna(subset=["transaction_date"]).assign(month=lambda x:x.transaction_date.dt.to_period("M").astype(str)).groupby("month")["total_usd"].sum().round(2).tail(12).to_dict()
    return f"Record count: {len(df)}; total USD: {total:.2f}; category totals USD: {cats}; vendor totals USD: {vendors}; audit statuses: {statuses}; monthly totals USD: {monthly}"

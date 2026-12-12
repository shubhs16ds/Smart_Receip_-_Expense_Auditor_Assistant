import streamlit as st
from services.analytics_service import get_dataframe


def show_expense_dashboard():
    st.header("Expense Dashboard")
    df = get_dataframe()
    if df.empty:
        st.info("No expense records found.")
        return
    total = df["total_usd"].fillna(0).sum() if "total_usd" in df else 0
    reviews = int((df["audit_status"] == "Review required").sum()) if "audit_status" in df else 0
    a, b, c = st.columns(3)
    a.metric("Records", f"{len(df):,}")
    b.metric("Total spending (USD)", f"${total:,.2f}")
    c.metric("Review required", f"{reviews:,}")
    if {"category", "total_usd"}.issubset(df.columns):
        st.subheader("Spending by category (USD)")
        st.bar_chart(df.groupby("category")["total_usd"].sum().sort_values(ascending=False))
    if {"transaction_date", "total_usd"}.issubset(df.columns):
        st.subheader("Monthly spending (USD)")
        monthly = df.dropna(subset=["transaction_date"]).set_index("transaction_date").resample("MS")["total_usd"].sum()
        if not monthly.empty:
            st.line_chart(monthly)
    st.subheader("Audit status")
    if "audit_status" in df:
        st.dataframe(df["audit_status"].value_counts().rename_axis("Status").reset_index(name="Records"), use_container_width=True, hide_index=True)
    st.subheader("Expense ledger")
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download expense ledger CSV", df.to_csv(index=False).encode("utf-8"), "expenses.csv", "text/csv")

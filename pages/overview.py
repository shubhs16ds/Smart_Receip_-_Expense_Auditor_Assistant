import streamlit as st
from services.analytics_service import get_dataframe


def show_overview():
    st.header("Expense Overview")
    df = get_dataframe()
    if df.empty:
        st.info("No expense records yet. Add the historical dataset or process a receipt.")
        return
    total_usd = df["total_usd"].fillna(0).sum() if "total_usd" in df else 0
    review = int((df["audit_status"] == "Review required").sum()) if "audit_status" in df else 0
    a, b, c = st.columns(3)
    a.metric("Expense records", f"{len(df):,}")
    b.metric("Total spending (USD)", f"${total_usd:,.2f}")
    c.metric("Review required", f"{review:,}")
    st.subheader("Recent expenses")
    columns = [c for c in ("transaction_date", "vendor_name", "category", "currency", "total_local", "total_usd", "audit_status") if c in df.columns]
    st.dataframe(df[columns].tail(10), use_container_width=True, hide_index=True)
    st.subheader("Workflow")
    st.markdown("Upload receipt → extract each item → calculate receipt total → validate and audit → save to ledger → analyse spending.")

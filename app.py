import streamlit as st
import pandas as pd
from config import settings
from storage.ledger import initialize_ledger
from utils.image_utils import prepare_image
from services.receipt_service import process_receipt
from services.expense_service import save_expense
from services.analytics_service import get_dataframe, build_context
from services.llm_service import answer_question

st.set_page_config(page_title="Smart Receipt & Expense Auditor", page_icon="🧾", layout="wide")
initialize_ledger()
st.title("🧾 Smart Receipt & Expense Auditor Assistant")
#st.caption("Receipt extraction • Expense validation • Intelligent auditing • Historical analytics")
page = st.sidebar.radio("Workspace", ["Overview","Receipt Processing","Expense Dashboard","AI Expense Assistant"])

if page == "Overview":
    df = get_dataframe()
    x,y,z = st.columns(3)
    x.metric("Expense records", f"{len(df):,}")
    y.metric("Total spend (USD)", f"${df.total_usd.fillna(0).sum():,.2f}" if not df.empty and "total_usd" in df else "$0.00")
    z.metric("Review required", int((df.audit_status == "Review required").sum()) if not df.empty and "audit_status" in df else 0)
    #st.markdown("### Workflow")
    #st.write("Upload receipt → extract structured fields → validate calculations → audit expense → save to ledger → analyse historical and new expenses.")
    #st.info("The historical CSV is imported only on the first run. New receipt records are appended to the same central ledger.")

elif page == "Receipt Processing":
    upload = st.file_uploader("Upload a receipt image", type=["png","jpg","jpeg","webp"])
    if upload:
        st.image(upload, width=350)
        if st.button("Extract and audit", type="primary"):
            try:
                with st.spinner("Processing receipt..."):
                    row, errors, usage = process_receipt(prepare_image(upload))
                st.session_state["row"], st.session_state["errors"], st.session_state["usage"] = row, errors, usage
            except Exception as e: st.error(str(e))
    if "row" in st.session_state:
        row, errors, usage = st.session_state["row"], st.session_state["errors"], st.session_state["usage"]
        st.subheader("Extracted expense")
        st.json(row)
        st.caption(f"Model: {usage['model']} | Tokens in/out: {usage['input_tokens']}/{usage['output_tokens']} | Estimated cost: ${usage['estimated_cost_usd']:.6f}")
        if errors: st.error("Validation failed: " + " ".join(errors))
        else:
            st.success("Audit status: " + row["audit_status"])
            if row["audit_flags"]: st.warning(" | ".join(row["audit_flags"]))
            if st.button("Save to expense ledger"):
                ok, result = save_expense(row)
                if ok:
                    st.success(result)
                    for k in ["row","errors","usage"]: st.session_state.pop(k, None)
                else: st.error(result if isinstance(result,str) else "Validation/save error: "+str(result))

elif page == "Expense Dashboard":
    df = get_dataframe()
    if df.empty: st.info("No ledger records. Add the historical CSV to data/ or upload a receipt.")
    else:
        a,b,c = st.columns(3)
        a.metric("Records", len(df))
        b.metric("Total USD", f"${df.total_usd.fillna(0).sum():,.2f}")
        c.metric("Review required", int((df.audit_status == "Review required").sum()) if "audit_status" in df else 0)
        if "category" in df: st.subheader("Category spending (USD)"); st.bar_chart(df.groupby("category").total_usd.sum().sort_values(ascending=False))
        if "transaction_date" in df:
            monthly = df.dropna(subset=["transaction_date"]).set_index("transaction_date").resample("MS").total_usd.sum()
            st.subheader("Monthly spending (USD)"); st.line_chart(monthly)
        if "audit_status" in df: st.subheader("Audit status"); st.dataframe(df.audit_status.value_counts().rename_axis("status").reset_index(name="count"))
        st.subheader("Combined expense ledger"); st.dataframe(df, use_container_width=True)
        st.download_button("Download ledger CSV", df.to_csv(index=False).encode(), "expenses.csv", "text/csv")

else:
    q = st.text_input("Ask about your expenses", placeholder="Which category has the highest spending?")
    if st.button("Ask", type="primary", disabled=not q.strip()):
        try:
            with st.spinner("Analysing calculated expense summaries..."):
                answer, usage = answer_question(q, build_context(get_dataframe()))
            st.markdown(answer)
            st.caption(f"Model: {usage['model']} | Tokens in/out: {usage['input_tokens']}/{usage['output_tokens']} | Estimated cost: ${usage['estimated_cost_usd']:.6f}")
        except Exception as e: st.error(str(e))
st.sidebar.caption("Base currency: " + settings.BASE_CURRENCY)

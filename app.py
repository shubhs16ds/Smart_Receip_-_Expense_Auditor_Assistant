import streamlit as st
from config.settings import BASE_CURRENCY
from storage.ledger import initialize_ledger
from pages.overview import show_overview
from pages.receipt_processing import show_receipt_processing
from pages.expense_dashboard import show_expense_dashboard
from pages.ai_assistant import show_ai_assistant

st.set_page_config(page_title="Smart Receipt & Expense Auditor", page_icon="🧾", layout="wide")
initialize_ledger()
st.title("🧾 Smart Receipt & Expense Auditor Assistant")
st.caption("AI receipt extraction • Expense auditing • Spending analytics")
page = st.sidebar.radio("Workspace", ["Overview", "Receipt Processing", "Expense Dashboard", "AI Expense Assistant"])
st.sidebar.divider()
st.sidebar.caption(f"Base currency: {BASE_CURRENCY}")

if page == "Overview":
    show_overview()
elif page == "Receipt Processing":
    show_receipt_processing()
elif page == "Expense Dashboard":
    show_expense_dashboard()
else:
    show_ai_assistant()

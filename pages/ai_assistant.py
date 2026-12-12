import streamlit as st
from services.analytics_service import get_dataframe, build_context
from services.llm_service import answer_question


def show_ai_assistant():
    st.header("AI Expense Assistant")
    st.caption("Ask questions about historical and newly recorded expenses.")
    question = st.text_input("Ask about your expenses", placeholder="Which category has the highest spending?")
    if st.button("Analyse expenses", type="primary", disabled=not question.strip()):
        try:
            with st.spinner("Analysing calculated expense summaries..."):
                answer, usage = answer_question(question, build_context(get_dataframe()))
            st.subheader("Analysis")
            st.markdown(answer)
            with st.expander("Model usage and estimated API cost"):
                st.write(f"Model: {usage.get('model', 'Unknown')}")
                st.write(f"Input / output tokens: {usage.get('input_tokens', 0):,} / {usage.get('output_tokens', 0):,}")
                st.write(f"Estimated cost: ${usage.get('estimated_cost_usd', 0):.6f}")
        except Exception as exc:
            st.error(f"Unable to analyse expenses: {exc}")

import pandas as pd
import streamlit as st

from utils.image_utils import prepare_image
from services.receipt_service import process_receipt
from services.expense_service import save_expense


def show_receipt_processing():
    st.header("Receipt Processing")
    st.caption(
        "Upload a receipt, review the extracted details and audit decision, "
        "then choose when to save it to your expense ledger."
    )

    upload = st.file_uploader(
        "Upload receipt or invoice",
        type=["png", "jpg", "jpeg", "webp"],
        key="receipt_upload",
    )

    if upload is not None:
        st.image(upload, width=320, caption="Uploaded receipt")

        if st.button("Extract receipt", type="primary"):
            for key in (
                "receipt_row",
                "receipt_errors",
                "receipt_usage",
                "receipt_saved",
                "receipt_save_message",
            ):
                st.session_state.pop(key, None)

            try:
                with st.spinner("Reading receipt and checking expense details..."):
                    row, errors, usage = process_receipt(prepare_image(upload))

                st.session_state["receipt_row"] = row
                st.session_state["receipt_errors"] = errors
                st.session_state["receipt_usage"] = usage
                st.session_state["receipt_saved"] = False
            except Exception as exc:
                st.error(f"Receipt processing failed: {exc}")

    if "receipt_row" not in st.session_state:
        return

    row = st.session_state["receipt_row"]
    errors = st.session_state["receipt_errors"]
    usage = st.session_state["receipt_usage"]

    st.divider()
    st.subheader("Receipt details")

    fields = [
        ("Merchant", row.get("vendor_name") or "Not identified"),
        ("Date", row.get("transaction_date") or "Not identified"),
        ("Receipt ID", row.get("receipt_id") or "Not identified"),
        ("Category", row.get("category") or "Uncategorized"),
        ("Currency", row.get("currency") or "Not identified"),
        ("Payment method", row.get("payment_method") or "Unknown"),
    ]

    for start in range(0, len(fields), 3):
        columns = st.columns(3)
        for column, (label, value) in zip(columns, fields[start:start + 3]):
            column.markdown(f"**{label}**")
            column.write(str(value))

    st.subheader("Extracted expense items")
    items = row.get("line_items") or []

    if items:
        items_df = pd.DataFrame(items)
        visible_columns = [
            column
            for column in ("description", "quantity", "unit_price", "amount")
            if column in items_df.columns
        ]
        items_df = items_df[visible_columns].rename(
            columns={
                "description": "Expense item",
                "quantity": "Qty",
                "unit_price": "Unit price",
                "amount": "Line total",
            }
        )
        st.dataframe(items_df, use_container_width=True, hide_index=True)
    else:
        st.info("No individual line items could be read from this receipt.")

    currency = str(row.get("currency") or "")
    subtotal = float(row.get("subtotal_local") or 0)
    tax = float(row.get("tax_local") or 0)
    tip = float(row.get("tip_local") or 0)
    total = float(row.get("total_local") or 0)

    st.divider()
    st.subheader("Receipt total")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Subtotal", f"{currency} {subtotal:,.2f}")
    col2.metric("Tax", f"{currency} {tax:,.2f}")
    col3.metric("Tip", f"{currency} {tip:,.2f}")
    col4.metric("Final total", f"{currency} {total:,.2f}")

    st.subheader("Validation & audit decision")

    if errors:
        st.error("REVIEW REQUIRED — receipt information is incomplete or inconsistent.")
        for error in errors:
            st.write(f"• {error}")
        st.info("This receipt cannot be saved until its validation errors are corrected.")
    else:
        status = row.get("audit_status", "Review required")
        if status == "Approved":
            st.success("APPROVED — receipt passed the configured validation and audit checks.")
        else:
            st.warning("REVIEW REQUIRED — please check the following before deciding whether to save.")
            for flag in row.get("audit_flags", []):
                st.write(f"• {flag}")

    # Extraction never writes to the ledger. Saving requires an explicit click.
    st.divider()
    st.subheader("Save expense")

    if st.session_state.get("receipt_saved", False):
        st.success(st.session_state.get(
            "receipt_save_message",
            "Expense saved to the ledger.",
        ))
    elif errors:
        st.button(
            "Save expense to ledger",
            disabled=True,
            help="Resolve validation errors before saving.",
        )
    else:
        if row.get("audit_status") == "Review required":
            st.caption(
                "This receipt has review warnings. You may save it for tracking; "
                "it will retain the Review required status in the ledger."
            )
        else:
            st.caption(
                "The receipt has passed the configured checks. Save it when you are ready."
            )

        if st.button("Save expense to ledger", type="primary"):
            try:
                saved, message = save_expense(row)
                if saved:
                    st.session_state["receipt_saved"] = True
                    st.session_state["receipt_save_message"] = message
                    st.success(message)
                else:
                    st.error(message)
            except Exception as exc:
                st.error(f"Unable to save expense: {exc}")

    with st.expander("Model usage and estimated API cost"):
        st.write(f"Model: {usage.get('model', 'Unknown')}")
        st.write(
            "Input / output tokens: "
            f"{usage.get('input_tokens', 0):,} / "
            f"{usage.get('output_tokens', 0):,}"
        )
        st.write(f"Estimated cost: ${usage.get('estimated_cost_usd', 0):.6f}")

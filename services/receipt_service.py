from uuid import uuid4
from services.llm_service import extract_receipt
from services.currency_service import convert_to_usd
from services.audit_service import audit_expense
from utils.validators import validate_expense


def process_receipt(image_bytes):
    row, usage = extract_receipt(image_bytes)
    row = dict(row)
    if not str(row.get("receipt_id") or "").strip():
        row["receipt_id"] = "R-" + uuid4().hex[:10].upper()
    row.setdefault("transaction_date", "")
    row.setdefault("vendor_name", "")
    row.setdefault("category", "Uncategorized")
    row.setdefault("line_items", [])
    row.setdefault("payment_method", "Unknown")
    row.setdefault("ocr_confidence", 0.95)
    # Tax and tip are optional on many receipts. A missing/null value means zero.
    row["tax_local"] = 0.0 if row.get("tax_local") is None else row["tax_local"]
    row["tip_local"] = 0.0 if row.get("tip_local") is None else row["tip_local"]
    row["currency"] = str(row.get("currency", "USD")).upper().strip()

    if row["currency"] == "USD":
        row["exchange_rate_to_usd"] = 1.0
        if row.get("total_local") is not None:
            row["total_usd"] = round(float(row["total_local"]), 2)
    elif row.get("total_local") is not None and (not row.get("exchange_rate_to_usd") or not row.get("total_usd")):
        usd, rate = convert_to_usd(row["total_local"], row["currency"])
        row["exchange_rate_to_usd"], row["total_usd"] = rate, usd

    valid, errors, normalized = validate_expense(row)
    if valid:
        normalized = audit_expense(normalized)
    return normalized, errors, usage

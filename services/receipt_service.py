from uuid import uuid4
from services.llm_service import extract_receipt
from services.currency_service import convert_to_usd
from services.audit_service import audit_expense
from utils.validators import validate_expense

def process_receipt(image_bytes):
    row, usage = extract_receipt(image_bytes)
    row.setdefault("receipt_id", "R-" + uuid4().hex[:10].upper())
    row.setdefault("tax_local", 0); row.setdefault("tip_local", 0)
    row.setdefault("category", "Uncategorized"); row.setdefault("line_items", [])
    row.setdefault("payment_method", "Unknown"); row.setdefault("ocr_confidence", .95)
    row["currency"] = str(row.get("currency", "USD")).upper()
    if row["currency"] == "USD":
        row["exchange_rate_to_usd"] = 1
        row["total_usd"] = round(float(row["total_local"]), 2)
    elif not row.get("exchange_rate_to_usd") or not row.get("total_usd"):
        usd, rate = convert_to_usd(row["total_local"], row["currency"])
        row["exchange_rate_to_usd"], row["total_usd"] = rate, usd
    valid, errors, normalized = validate_expense(row)
    
    if valid: normalized = audit_expense(normalized)
    return normalized, errors, usage

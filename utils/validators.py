from datetime import date
from math import isfinite
from schemas.expense_schema import ExpenseRecord


def validate_expense(data):
    try:
        row = ExpenseRecord.model_validate(data).model_dump()
    except Exception as exc:
        return False, [f"Receipt data could not be validated: {exc}"], data

    errors = []
    for field in ("receipt_id", "vendor_name", "currency"):
        if not str(row.get(field, "")).strip():
            errors.append(f"{field} is required.")

    try:
        date.fromisoformat(str(row["transaction_date"])[:10])
    except (TypeError, ValueError):
        errors.append("Transaction date is missing or must use YYYY-MM-DD format.")

    numeric_fields = ("subtotal_local", "tax_local", "tip_local", "total_local",
                      "exchange_rate_to_usd", "total_usd", "ocr_confidence")
    for field in numeric_fields:
        try:
            if not isfinite(float(row[field])):
                errors.append(f"{field} must be a finite number.")
        except (TypeError, ValueError, KeyError):
            errors.append(f"{field} must be a valid number.")

    if errors:
        return False, errors, row

    if min(row["subtotal_local"], row["tax_local"], row["tip_local"]) < 0:
        errors.append("Subtotal, tax and tip cannot be negative.")

    expected = round(row["subtotal_local"] + row["tax_local"] + row["tip_local"], 2)
    if abs(expected - round(row["total_local"], 2)) > 0.02:
        errors.append(f"Receipt total does not match subtotal, tax and tip (expected {expected:.2f}).")

    if row["exchange_rate_to_usd"] <= 0:
        errors.append("Exchange rate must be positive.")
    else:
        expected_usd = round(row["total_local"] * row["exchange_rate_to_usd"], 2)
        if abs(expected_usd - round(row["total_usd"], 2)) > 0.03:
            errors.append(f"USD conversion does not match the configured exchange rate (expected {expected_usd:.2f}).")

    if not 0 <= row["ocr_confidence"] <= 1:
        errors.append("OCR confidence must be between 0 and 1.")

    for index, item in enumerate(row.get("line_items", []), start=1):
        if item.get("unit_price") is not None:
            expected_amount = round(float(item.get("quantity", 1)) * float(item["unit_price"]), 2)
            if abs(expected_amount - float(item["amount"])) > 0.05:
                errors.append(f"Line item {index} amount does not match quantity × unit price.")

    return not errors, errors, row

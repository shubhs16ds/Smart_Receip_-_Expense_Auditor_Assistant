from datetime import date
from schemas.expense_schema import ExpenseRecord
def validate_expense(data):
    errors = []
    try:
        obj = ExpenseRecord.model_validate(data)
        row = obj.model_dump()
    except Exception as e:
        return False, [f"Schema validation failed: {e}"], data
    try: date.fromisoformat(row["transaction_date"][:10])
    except Exception: errors.append("transaction_date must be YYYY-MM-DD.")
    if min(row["subtotal_local"], row["tax_local"], row["tip_local"]) < 0:
        errors.append("Subtotal, tax and tip cannot be negative.")
    expected = round(row["subtotal_local"] + row["tax_local"] + row["tip_local"], 2)
    if abs(expected - round(row["total_local"], 2)) > .02:
        errors.append(f"Local total mismatch: expected {expected}.")
    expected_usd = round(row["total_local"] * row["exchange_rate_to_usd"], 2)
    if abs(expected_usd - round(row["total_usd"], 2)) > .03:
        errors.append(f"USD total mismatch: expected {expected_usd}.")
    if row["exchange_rate_to_usd"] <= 0: errors.append("Exchange rate must be positive.")
    if not 0 <= row["ocr_confidence"] <= 1: errors.append("OCR confidence must be between 0 and 1.")
    return not errors, errors, row

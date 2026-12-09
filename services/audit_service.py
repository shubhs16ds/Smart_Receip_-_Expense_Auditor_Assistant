from config.settings import EXCESSIVE_TIP_PERCENT, HIGH_VALUE_THRESHOLD_USD, LOW_OCR_CONFIDENCE_THRESHOLD
def audit_expense(row):
    flags = []
    subtotal, tip = float(row.get("subtotal_local", 0)), float(row.get("tip_local", 0))
    if subtotal > 0 and tip / subtotal * 100 > EXCESSIVE_TIP_PERCENT:
        flags.append(f"Excessive tip: above {EXCESSIVE_TIP_PERCENT}% of subtotal.")
    if float(row.get("ocr_confidence", 0)) < LOW_OCR_CONFIDENCE_THRESHOLD:
        flags.append("Low OCR confidence: manual verification recommended.")
    if float(row.get("total_usd", 0)) > HIGH_VALUE_THRESHOLD_USD:
        flags.append(f"High-value expense: approval required above USD {HIGH_VALUE_THRESHOLD_USD:.2f}.")
    row["audit_flags"] = flags
    row["audit_status"] = "Approved" if not flags else "Review required"
    return row

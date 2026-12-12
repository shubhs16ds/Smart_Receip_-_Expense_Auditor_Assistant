
# services/audit_service.py

from config.settings import (
    EXCESSIVE_TIP_PERCENT,
    HIGH_VALUE_THRESHOLD_USD,
    LOW_OCR_CONFIDENCE_THRESHOLD,
)


def audit_expense(row):
    flags = []
    findings = []
    checks = []

    subtotal = float(row.get("subtotal_local", 0) or 0)
    tip = float(row.get("tip_local", 0) or 0)
    total_local = float(row.get("total_local", 0) or 0)
    total_usd = float(row.get("total_usd", 0) or 0)
    confidence = float(row.get("ocr_confidence", 0) or 0)

    line_items = row.get("line_items", [])

    def passed(title, detail):
        checks.append({
            "check": title,
            "status": "Passed",
            "detail": detail,
        })

    def warning(title, detail):
        message = f"{title}: {detail}"

        flags.append(message)

        findings.append({
            "severity": "Warning",
            "title": title,
            "detail": detail,
        })

        checks.append({
            "check": title,
            "status": "Warning",
            "detail": detail,
        })

    # 1. High-value expense
    if total_usd > HIGH_VALUE_THRESHOLD_USD:
        warning(
            "High-value expense",
            f"Expense is above the approval threshold "
            f"of USD {HIGH_VALUE_THRESHOLD_USD:.2f}.",
        )
    else:
        passed(
            "High-value check",
            "Expense is within the configured approval threshold.",
        )

    # 2. Excessive tip
    if subtotal > 0:
        tip_percent = (tip / subtotal) * 100

        if tip_percent > EXCESSIVE_TIP_PERCENT:
            warning(
                "Excessive tip",
                f"Tip is {tip_percent:.2f}% of subtotal, "
                f"above the configured limit of "
                f"{EXCESSIVE_TIP_PERCENT:.2f}%.",
            )
        else:
            passed(
                "Tip check",
                f"Tip percentage is {tip_percent:.2f}%.",
            )
    elif tip > 0:
        warning(
            "Tip cannot be evaluated",
            "Tip is present but subtotal is zero.",
        )

    # 3. OCR confidence
    if confidence < LOW_OCR_CONFIDENCE_THRESHOLD:
        warning(
            "Low OCR confidence",
            "Extracted receipt information should be "
            "manually verified.",
        )
    else:
        passed(
            "OCR confidence",
            f"Extraction confidence is {confidence:.0%}.",
        )

    # 4. Zero or negative expense
    if total_local == 0:
        warning(
            "Zero-value transaction",
            "The receipt total is zero. Confirm whether "
            "this is a valid receipt, refund, or reversal.",
        )
    elif total_local < 0:
        warning(
            "Negative transaction",
            "The total is negative. Verify whether this "
            "represents a refund or credit note.",
        )
    else:
        passed(
            "Transaction amount",
            "The receipt has a positive total amount.",
        )

    # 5. Negative line items
    negative_items = [
        item for item in line_items
        if float(item.get("amount", 0) or 0) < 0
    ]

    if negative_items:
        descriptions = ", ".join(
            str(item.get("description", "Unknown item"))
            for item in negative_items
        )

        warning(
            "Negative line item",
            f"Negative amount detected for: {descriptions}. "
            "Verify whether this is a refund or reversal.",
        )
    else:
        passed(
            "Negative line-item check",
            "No negative line-item amounts detected.",
        )

    # 6. Line-item subtotal reconciliation
    if line_items:
        line_total = round(
            sum(float(item.get("amount", 0) or 0)
                for item in line_items),
            2,
        )

        if abs(line_total - subtotal) > 0.05:
            warning(
                "Line-item reconciliation",
                f"Line items total {line_total:.2f}, "
                f"but extracted subtotal is {subtotal:.2f}. "
                "Check for discounts, omitted items, or extraction errors.",
            )
        else:
            passed(
                "Line-item reconciliation",
                "Line-item amounts match the extracted subtotal.",
            )

    # Final audit decision
    row["audit_flags"] = flags
    row["audit_findings"] = findings
    row["audit_checks"] = checks

    if findings:
        row["audit_status"] = "Review required"
        row["recommended_action"] = (
            "Review the audit findings and verify the receipt "
            "before approving the expense."
        )
    else:
        row["audit_status"] = "Approved"
        row["recommended_action"] = (
            "No audit warnings detected. Expense passed "
            "the configured audit checks."
        )

    return row

from utils.validators import validate_expense
from services.audit_service import audit_expense
from storage.ledger import add_expense


def save_expense(row):
    """Validate, audit and append one expense; return (success, message)."""
    valid, errors, normalized = validate_expense(row)
    if not valid:
        return False, "Cannot save receipt: " + " ".join(errors)
    audited = audit_expense(normalized)
    return add_expense(audited)

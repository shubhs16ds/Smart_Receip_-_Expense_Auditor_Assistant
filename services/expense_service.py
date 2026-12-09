from utils.validators import validate_expense
from services.audit_service import audit_expense
from storage.ledger import add_expense
def save_expense(row):
    valid, errors, normalized = validate_expense(row)
    if not valid: return False, errors
    return add_expense(audit_expense(normalized))


import json
import pandas as pd

from config.settings import HISTORICAL_CSV, LEDGER_JSON, LEDGER_CSV


def save_records(rows):
    """Save complete records to JSON and readable records to CSV."""

    LEDGER_JSON.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_CSV.parent.mkdir(parents=True, exist_ok=True)

    # JSON keeps the original structured data
    LEDGER_JSON.write_text(
        json.dumps(rows, indent=2, default=str),
        encoding="utf-8"
    )

    # Create a separate copy for CSV export
    csv_rows = []

    for row in rows:
        export_row = row.copy()

        line_items = export_row.get("line_items", [])

        # Format newly extracted structured line items
        if isinstance(line_items, list):
            formatted_items = []

            for item in line_items:
                if isinstance(item, dict):
                    description = item.get("description", "Item")
                    quantity = item.get("quantity", 1)
                    amount = item.get("amount", 0)

                    formatted_items.append(
                        f"{description} "
                        f"(Qty: {quantity}, Amount: {float(amount):.2f})"
                    )
                else:
                    formatted_items.append(str(item))

            export_row["line_items"] = "; ".join(formatted_items)

        # Make audit flags easier to read in CSV
        audit_flags = export_row.get("audit_flags", [])

        if isinstance(audit_flags, list):
            export_row["audit_flags"] = "; ".join(
                str(flag) for flag in audit_flags
            )

        csv_rows.append(export_row)

    try:
        pd.DataFrame(csv_rows).to_csv(
            LEDGER_CSV,
            index=False,
            encoding="utf-8"
        )
    except PermissionError:
        # JSON is the canonical ledger and has already been saved.
        # A CSV opened in Excel may be temporarily locked on Windows.
        print("Warning: expenses.json was saved, but expenses.csv is locked. Close it in Excel and export again from the dashboard.")


def initialize_ledger():
    """
    Import historical CSV records when the JSON ledger
    does not contain any existing expense records.
    """

    # Check whether JSON already contains records
    if LEDGER_JSON.exists():
        content = LEDGER_JSON.read_text(encoding="utf-8").strip()

        if content:
            try:
                existing_records = json.loads(content)

                if existing_records:
                    return

            except json.JSONDecodeError:
                raise ValueError(
                    "The expense JSON ledger contains invalid data. "
                    "Please inspect storage/expenses.json before importing."
                )

    # Import historical CSV
    if HISTORICAL_CSV.exists():

        df = pd.read_csv(HISTORICAL_CSV)

        rows = (
            df.astype(object)
            .where(pd.notna(df), None)
            .to_dict("records")
        )

        for row in rows:
            row.setdefault("audit_flags", [])
            row.setdefault("source", "historical_dataset")

        save_records(rows)

        print(f"Successfully imported {len(rows)} historical records.")

    else:
        save_records([])
        print("Historical CSV file not found. Empty ledger initialized.")


def get_records():
    """Return all expense records."""

    initialize_ledger()

    content = LEDGER_JSON.read_text(encoding="utf-8").strip()

    if not content:
        return []

    return json.loads(content)


def add_expense(row):
    """Add a new expense after checking for duplicate receipt IDs."""

    rows = get_records()

    rid = str(row.get("receipt_id", "")).strip()

    if not rid:
        return False, "Missing receipt_id. Expense not saved."

    if any(
        str(x.get("receipt_id", "")).strip() == rid
        for x in rows
    ):
        return False, f"Duplicate receipt_id: {rid}. Not saved."

    rows.append(row)

    save_records(rows)

    return True, "Expense saved to central ledger."

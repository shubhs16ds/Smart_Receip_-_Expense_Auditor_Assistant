# Smart Receipt & Expense Auditor Assistant

A Streamlit application that extracts receipt line items from an image using a Groq vision model, validates receipt arithmetic, applies deterministic audit rules, records expenses in a JSON/CSV ledger, and answers questions about spending summaries.

## Project layout

- `app.py`: application entry point and navigation only.
- `pages/`: four independent Streamlit page modules.
- `services/`: receipt extraction, validation orchestration, auditing, currency conversion, analytics and LLM calls.
- `schemas/`: Pydantic expense and line-item structures.
- `storage/`: canonical JSON ledger and CSV export.
- `tools/`: reusable expense logging and currency conversion functions.
- `utils/`: image preparation and data validation.
- `data/`: supplied historical 1,000-row dataset.

## Setup (Windows)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set your own `GROQ_API_KEY`. Then run:

```bat
streamlit run app.py
```

The `.streamlit/config.toml` setting disables Streamlit's automatic multipage sidebar, so only the application's Workspace navigation is displayed.

## Receipt workflow

1. Upload a receipt image and select Extract receipt.
2. The vision model extracts each printed item separately.
3. The page shows merchant/date/receipt metadata in columns, item rows, and the final receipt total.
4. Python validates numeric fields and arithmetic, then runs configurable audit checks.
5. A valid receipt is saved automatically to the central ledger. Approved records are marked `Approved`; flagged records are saved as `Review required` so they remain visible for follow-up. Invalid records are not saved.

Missing tax or tip values are treated as zero because they are optional receipt fields. Other missing or inconsistent required values still fail validation.

## Data and ledger

The supplied 1,000-row historical dataset is `data/smart_receipt_auditor_dataset_1000_rows.csv`. The existing `storage/expenses.json` and `storage/expenses.csv` were retained from the supplied project; JSON remains the canonical ledger. Historical import occurs only when the JSON ledger is empty. Back up ledger files before manually editing or resetting them.

## Notes

- Currency conversion uses the illustrative static rates in `services/currency_service.py`; these are not live FX rates.
- The high-value and tip thresholds are configurable example policies, not universal accounting rules.
- Model-reported OCR confidence is an estimate. Review the original receipt for important financial decisions.
- API cost is estimated only when model token prices are configured in `.env`.

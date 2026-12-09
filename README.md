# Smart Receipt & Expense Auditor Assistant

## What it does
A Streamlit application that extracts receipt data from images with a Groq vision model, validates structured fields and arithmetic, applies configurable audit rules, converts currencies to USD, stores expenses in a central ledger, and analyses historical plus newly captured expenses.

## Setup
1. Create a virtual environment and activate it.
2. Run `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and add your Groq API key.
4. Set `GROQ_VISION_MODEL` to a currently available Groq model that supports image input. Set `GROQ_TEXT_MODEL` to your chosen text model.
5. Copy the supplied `smart_receipt_auditor.csv` into `data/` using that exact filename.
6. Run `streamlit run app.py`.

## Ledger design
`storage/expenses.json` is the canonical ledger. On first run, the historical CSV is imported once. New records are appended after validation and duplicate receipt-ID checking. `storage/expenses.csv` is a generated export. Back up both before resetting. To rebuild from historical CSV, stop the app and remove the two generated ledger files.

## Configuration / limitations
- Exchange rates in `services/currency_service.py` are illustrative static rates, not live rates. Replace with current rates or a live FX service before real financial use.
- USD 500 is a configurable example high-value threshold, not an assignment-mandated rule. Confirm the intended policy.
- Tip threshold defaults to 22%; low-confidence threshold defaults to 0.85.
- Model-reported OCR confidence is an estimate, not a certified OCR metric. Use human verification or a dedicated OCR engine for production.
- API cost is estimated only if current input/output prices are configured in `.env`.
- The AI assistant receives calculated summary aggregates, not all individual rows. It is intended for summary questions; add explicit Pandas query functions for detailed transaction-level queries.
- Only use a vision-capable model for image extraction. Text-only models cannot read uploaded receipt images.

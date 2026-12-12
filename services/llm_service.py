import base64
import json
import re
from groq import Groq
from config import settings
from config.pricing import estimate_cost


def client():
    if not settings.GROQ_API_KEY:
        raise RuntimeError("Add GROQ_API_KEY to your .env file.")
    return Groq(api_key=settings.GROQ_API_KEY)


def parse_json(text):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The model response did not contain valid JSON.")
    return json.loads(text[start:end + 1])


def usage_data(response, model):
    usage = response.usage
    input_tokens = getattr(usage, "prompt_tokens", 0) or 0
    output_tokens = getattr(usage, "completion_tokens", 0) or 0
    return {"model": model, "input_tokens": input_tokens, "output_tokens": output_tokens,
            "estimated_cost_usd": estimate_cost(input_tokens, output_tokens)}


def extract_receipt(image_bytes):
    if not settings.GROQ_VISION_MODEL:
        raise RuntimeError("Set GROQ_VISION_MODEL in .env to a vision-capable Groq model.")
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    prompt = """Read the receipt image carefully. Return ONLY one JSON object with these keys:
receipt_id, transaction_date (YYYY-MM-DD), vendor_name, category, line_items (array of objects with description, quantity, unit_price, amount), currency (ISO code), subtotal_local, tax_local, tip_local, total_local, exchange_rate_to_usd, total_usd, payment_method, ocr_confidence.
IMPORTANT: Copy every visible purchased item as a separate line_items entry in the same order as printed. Do not combine items. Do not invent unreadable values. If tax or tip is absent, return null. Use 0 for missing quantity only if unclear? Prefer 1 when quantity is not printed. Amount is the line total. The sum of line item amounts should reconcile with subtotal when possible. If no receipt ID is printed, return an empty string. For USD use exchange rate 1 and total_usd equal to total_local. For other currencies, if the rate is unknown use 0 for exchange_rate_to_usd and total_usd. Confidence must be between 0 and 1."""
    response = client().chat.completions.create(
        model=settings.GROQ_VISION_MODEL, temperature=0, max_tokens=2200,
        messages=[{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + encoded}},
        ]}],
    )
    return parse_json(response.choices[0].message.content or ""), usage_data(response, settings.GROQ_VISION_MODEL)


def answer_question(question, context):
    response = client().chat.completions.create(
        model=settings.GROQ_TEXT_MODEL, temperature=0.2, max_tokens=700,
        messages=[
            {"role": "system", "content": "Answer only from the calculated expense context. Do not invent totals or transactions. If information is absent, say so."},
            {"role": "user", "content": f"Calculated expense context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return response.choices[0].message.content or "", usage_data(response, settings.GROQ_TEXT_MODEL)

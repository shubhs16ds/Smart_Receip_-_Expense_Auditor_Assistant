import base64, json, re
from groq import Groq
from config import settings
from config.pricing import estimate_cost

def client():
    if not settings.GROQ_API_KEY:
        raise RuntimeError("Add GROQ_API_KEY to .env.")
    return Groq(api_key=settings.GROQ_API_KEY)

def parse_json(text):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < a:
        raise ValueError("Model response did not contain JSON.")
    return json.loads(text[a:b+1])

def usage_data(response, model):
    u = response.usage
    i, o = getattr(u, "prompt_tokens", 0) or 0, getattr(u, "completion_tokens", 0) or 0
    return {"model":model, "input_tokens":i, "output_tokens":o, "estimated_cost_usd":estimate_cost(i,o)}

def extract_receipt(image_bytes):
    if not settings.GROQ_VISION_MODEL:
        raise RuntimeError("Set GROQ_VISION_MODEL to a currently available Groq vision-capable model in .env.")
    encoded = base64.b64encode(image_bytes).decode()
    prompt = '''Read this receipt. Return ONLY JSON with keys: receipt_id, transaction_date (YYYY-MM-DD),
                vendor_name, category, line_items (array of description, quantity, unit_price, amount),
                currency (ISO code), subtotal_local, tax_local, tip_local, total_local,
                exchange_rate_to_usd, total_usd, payment_method, ocr_confidence.
                Do not invent unreadable amounts. Generate an ID if none is printed. Use exchange rate 1 for USD;
                for non-USD with unknown rate use 0 and total_usd 0. Confidence must be 0 to 1.'''
    r = client().chat.completions.create(model=settings.GROQ_VISION_MODEL, temperature=0, max_tokens=1800,
        messages=[{"role":"user","content":[{"type":"text","text":prompt},
        {"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+encoded}}]}])
    return parse_json(r.choices[0].message.content or ""), usage_data(r, settings.GROQ_VISION_MODEL)

def answer_question(question, context):
    r = client().chat.completions.create(model=settings.GROQ_TEXT_MODEL, temperature=.2, max_tokens=700,
        messages=[{"role":"system","content":"Answer only from the calculated expense context. Do not invent totals or transactions. If information is absent, say so."},
        {"role":"user","content":f"Calculated expense context:\n{context}\n\nQuestion: {question}"}])
    return r.choices[0].message.content or "", usage_data(r, settings.GROQ_TEXT_MODEL)

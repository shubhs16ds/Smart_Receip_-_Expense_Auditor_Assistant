# Example static rates: USD value of one unit. Replace with live FX data for production.
RATES_TO_USD = {"USD":1.0, "INR":0.0120, "EUR":1.08, "GBP":1.27, "SGD":0.74, "AED":0.2723}
def convert_to_usd(amount, currency):
    code = currency.upper()
    if code not in RATES_TO_USD: raise ValueError(f"No configured exchange rate for {code}.")
    rate = RATES_TO_USD[code]
    return round(float(amount) * rate, 2), rate

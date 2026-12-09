from services.currency_service import convert_to_usd
def convert_currency(amount, currency):
    value, rate = convert_to_usd(amount, currency)
    return {"amount":amount, "currency":currency.upper(), "rate_to_usd":rate, "amount_usd":value}

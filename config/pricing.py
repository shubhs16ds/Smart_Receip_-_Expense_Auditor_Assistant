import os
def estimate_cost(input_tokens, output_tokens):
    pin = float(os.getenv("INPUT_PRICE_PER_1M", "0"))
    pout = float(os.getenv("OUTPUT_PRICE_PER_1M", "0"))
    return input_tokens * pin / 1_000_000 + output_tokens * pout / 1_000_000

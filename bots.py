import json, os
from datetime import datetime, timezone
from dotenv import load_dotenv
import yfinance as yf

load_dotenv()
has_key = bool(os.getenv("ANTHROPIC_API_KEY"))
print(f"bots.py redo. ANTHROPIC_API_KEY laddad: {has_key}", flush=True)

tickers = ["NVDA"]
prices = {}
for symbol in tickers:
    last_price = yf.Ticker(symbol).fast_info["lastPrice"]
    prices[symbol] = round(float(last_price), 2)

payload = {"updated_at": datetime.now(timezone.utc).isoformat(), "prices_usd": prices}
with open("market_data.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

print("Uppdaterade market_data.json:", payload, flush=True)

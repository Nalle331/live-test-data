"""Tillfällig diagnos. Skriver diag.json med vad Yahoo svarar för några svenska och amerikanska aktier."""
import json, urllib.request, urllib.parse
from datetime import datetime, timezone

def hamta(host, sym, interval, rng):
    url = "https://" + host + "/v8/finance/chart/" + urllib.parse.quote(sym) + "?interval=" + interval + "&range=" + rng
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)["chart"]["result"][0]
        ts = d.get("timestamp") or []
        off = d["meta"].get("gmtoffset", 0)
        sista = [datetime.fromtimestamp(t + off, timezone.utc).strftime("%Y-%m-%d %H:%M") for t in ts[-3:]]
        m = d["meta"]
        return {"sista_barer": sista, "regularMarketTime": datetime.fromtimestamp(m.get("regularMarketTime", 0) + off, timezone.utc).strftime("%Y-%m-%d %H:%M"), "regularMarketPrice": m.get("regularMarketPrice"), "state": m.get("marketState"), "delay": m.get("exchangeDataDelayedBy")}
    except Exception as e:
        return {"fel": str(e)[:120]}

ut = {"kord": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
for sym in ["SAAB-B.ST", "VOLV-B.ST", "^OMX", "NVDA"]:
    for host in ["query1.finance.yahoo.com", "query2.finance.yahoo.com"]:
        for iv, rg in [("30m", "5d"), ("5m", "1d"), ("1d", "5d")]:
            ut[sym + " | " + host[:6] + " | " + iv] = hamta(host, sym, iv, rg)
json.dump(ut, open("diag.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(ut, ensure_ascii=False, indent=1))

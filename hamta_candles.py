"""Hämtar candlesticks (30 minuter) från Yahoo för alla aktier i aktier.json och sparar candles.json.
Bara standardbiblioteket behövs. Körs av GitHub Actions, men går också att köra själv: python hamta_candles.py"""
import json, os, re, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

def hamta(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(sym) + "?interval=30m&range=1mo"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        d = json.load(r)["chart"]["result"][0]
    off = d["meta"].get("gmtoffset", 0)
    q = d["indicators"]["quote"][0]
    rader = []
    for i, t in enumerate(d.get("timestamp") or []):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        lokal = datetime.fromtimestamp(t + off, timezone.utc).strftime("%Y-%m-%d %H:%M")
        rader.append({"t": lokal, "o": round(o, 4), "h": round(h, 4), "l": round(l, 4), "c": round(c, 4), "v": (q.get("volume") or [None] * (i + 1))[i]})
    dagar = {}
    for r in rader:
        k = r["t"][:10]
        x = dagar.setdefault(k, {"o": r["o"], "h": r["h"], "l": r["l"], "c": r["c"]})
        x["h"] = max(x["h"], r["h"]); x["l"] = min(x["l"], r["l"]); x["c"] = r["c"]
    return {"sym": sym, "valuta": d["meta"].get("currency"), "dag": dagar, "halvtimme": rader[-80:]}

def slug(namn):
    return re.sub(r"[^A-Za-z0-9]+", "_", namn).strip("_").upper()

aktier = json.load(open("aktier.json", encoding="utf-8"))
os.makedirs("c", exist_ok=True)
nu = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
index, fel = {}, []
for namn, sym in aktier.items():
    try:
        x = hamta(sym)
        dagar = sorted(x["dag"])[-10:]
        ut = {"namn": namn, "uppdaterad": nu, "valuta": x["valuta"], "dag": {k: x["dag"][k] for k in dagar}, "halvtimme": [{k: r[k] for k in ("t", "o", "h", "l", "c")} for r in x["halvtimme"][-48:]]}
        json.dump(ut, open("c/" + slug(namn) + ".json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        index[namn] = slug(namn)
    except Exception as e:
        fel.append(namn + ": " + str(e)[:60])
    time.sleep(0.3)
json.dump({"uppdaterad": nu, "aktier": index, "fel": fel}, open("c/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("klart:", len(index), "aktier,", len(fel), "fel")

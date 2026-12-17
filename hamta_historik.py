import json, os, re, time, datetime, urllib.request

def slug(namn):
    return re.sub(r"[^A-Za-z0-9]+", "_", namn).strip("_").upper()

def hamta(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?interval=1d&range=2y" % urllib.request.quote(sym)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        j = json.load(r)
    res = j["chart"]["result"][0]
    ts = res.get("timestamp") or []
    q = res["indicators"]["quote"][0]
    meta = res.get("meta", {})
    rader = []
    for i, t in enumerate(ts):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        dag = datetime.datetime.utcfromtimestamp(t + meta.get("gmtoffset", 0)).strftime("%Y-%m-%d")
        rader.append([dag, round(o, 4), round(h, 4), round(l, 4), round(c, 4)])
    return rader, meta.get("currency", "")

def main():
    with open("aktier.json", encoding="utf-8") as f:
        aktier = json.load(f)
    os.makedirs("h", exist_ok=True)
    poster = aktier.items()
    ok = 0
    for namn, sym in poster:
        if not namn or not sym:
            continue
        try:
            rader, valuta = hamta(sym)
            if len(rader) < 30:
                continue
            with open("h/%s.json" % slug(namn), "w", encoding="utf-8") as f:
                json.dump({"namn": namn, "valuta": valuta, "uppdaterad": datetime.datetime.utcnow().isoformat() + "Z", "d": rader}, f, separators=(",", ":"))
            ok += 1
        except Exception as e:
            print("fel", namn, str(e)[:80])
        time.sleep(0.4)
    print("klart", ok)

main()

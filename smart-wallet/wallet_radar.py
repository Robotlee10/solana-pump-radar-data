#!/usr/bin/env python3
"""
Wallet Radar — PAPER RESEARCH ONLY. No wallet, no keys, never trades.
Polls GeckoTerminal (free, no key) for trending + new Solana pools and stores
every trade (wallet, token, kind, amount, USD) in wallet.sqlite3.
Env: CYCLE_SEC=60 RUN_MINUTES=0 (0=forever) MAX_POOLS=25
Rate discipline: ~22 API calls per cycle, under Gecko's ~30/min free limit.
"""
import os, time, json, sqlite3, urllib.request, urllib.error, datetime
CYCLE = int(os.environ.get("CYCLE_SEC", "60"))
RUN_MIN = int(os.environ.get("RUN_MINUTES", "0"))
MAX_POOLS = int(os.environ.get("MAX_POOLS", "25"))
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wallet.sqlite3")
API = "https://api.geckoterminal.com/api/v2"
UA = {"User-Agent": "Mozilla/5.0 (wallet-radar research)"}

def fetch(url):
    # Gecko free tier rate-limits per IP (~30/min). On 429, back off a full
    # minute and retry (v2 fix, 2026-11-30: server run hit repeated 429s).
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                print(f"429 rate-limited, backing off 65s (attempt {attempt+1})...", flush=True)
                time.sleep(65)
                continue
            raise

def pools():
    out = {}
    for src in ("networks/solana/trending_pools?page=1", "networks/solana/trending_pools?page=2", "networks/solana/new_pools?page=1"):
        try:
            d = fetch(f"{API}/{src}")
        except Exception as e:
            print("pool list failed:", src, e, flush=True); continue
        for p in d.get("data", []):
            a = p["attributes"]
            base = (p.get("relationships", {}).get("base_token", {}).get("data", {}) or {}).get("id", "")
            token = base.replace("solana_", "") if base else ""
            tx = a.get("transactions", {}).get("h1", {})
            score = (tx.get("buys", 0) + tx.get("sells", 0))
            out[a["address"]] = (token, score)
    ranked = sorted(out.items(), key=lambda kv: -kv[1][1])
    return ranked[:MAX_POOLS]

CYCLE_NO = [0]
def cycle(db):
    all_ps = pools()
    CYCLE_NO[0] += 1
    half = CYCLE_NO[0] % 2
    ps = [p for i, p in enumerate(all_ps) if i % 2 == half]
    new_trades = wallets = 0
    seen_w = set()
    for addr, (token, _score) in ps:
        if not token: continue
        try:
            d = fetch(f"{API}/networks/solana/pools/{addr}/trades")
        except Exception as e:
            print("trades failed:", addr[:8], e, flush=True); continue
        for t in d.get("data", []):
            a = t["attributes"]
            kind = a["kind"]
            if kind == "buy":
                amt = float(a["to_token_amount"]) if a["to_token_address"] == token else float(a["from_token_amount"])
            else:
                amt = float(a["from_token_amount"]) if a["from_token_address"] == token else float(a["to_token_amount"])
            usd = float(a["volume_in_usd"] or 0)
            ts = int(datetime.datetime.fromisoformat(a["block_timestamp"].replace("Z", "+00:00")).timestamp())
            cur = db.execute("INSERT OR IGNORE INTO trades VALUES (?,?,?,?,?,?,?,?,?)",
                (t["id"], ts, a["tx_from_address"], addr, token, kind, amt, usd, a["tx_hash"]))
            new_trades += cur.rowcount
            seen_w.add(a["tx_from_address"])
        time.sleep(3)  # pace inside the cycle (v2: 3s, plus 429 backoff in fetch)
    db.commit()
    tot = db.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
    nw = db.execute("SELECT COUNT(DISTINCT wallet) FROM trades").fetchone()[0]
    print(f"[{datetime.datetime.now().isoformat(timespec='seconds')}] cycle ok: {len(ps)}/{len(all_ps)} pools (rotation {half}), +{new_trades} trades | total trades={tot} wallets={nw}", flush=True)

def main():
    db = sqlite3.connect(DB)
    db.execute("""CREATE TABLE IF NOT EXISTS trades(
      id TEXT PRIMARY KEY, ts INTEGER, wallet TEXT, pool TEXT, token TEXT,
      kind TEXT, token_amount REAL, usd REAL, tx TEXT)""")
    db.execute("CREATE INDEX IF NOT EXISTS idx_trades_wallet ON trades(wallet, ts)")
    db.commit()
    start = time.time()
    print("Wallet Radar (PAPER RESEARCH ONLY) starting...", flush=True)
    while True:
        try: cycle(db)
        except Exception as e: print("cycle error:", e, flush=True)
        if RUN_MIN and time.time() - start >= RUN_MIN * 60: break
        time.sleep(CYCLE)

if __name__ == "__main__":
    main()

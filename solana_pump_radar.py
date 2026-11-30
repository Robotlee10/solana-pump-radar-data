#!/usr/bin/env python3
"""
Solana Pump Radar — PAPER ONLY. No wallet, no keys, never trades.
Polls pump.fun (free, no key) every POLL_SEC, snapshots every token it sees,
and opens/closes simulated positions for three playbooks:
  A snipe: enter at first sight | TP +100% SL -40% 10m cap | drag 2.5%
  B pregrad: enter on first cross of $25k usd mcap while rising | TP +100% SL -30% 30m cap | drag 2.0%
  C grad: enter when complete=true first seen | TP +100% SL -30% 30m cap | drag 2.0%
Returns are mcap ratios (supply ~constant pre-graduation; a stated approximation).
State: radar.sqlite3 (tokens, snapshots, paper_trades). Ctrl-C safe.
Env: POLL_SEC=30 RUN_MINUTES=0 (0 = forever)
"""
import os, time, json, sqlite3, urllib.request, datetime

POLL = int(os.environ.get("POLL_SEC", "30"))
RUN_MIN = int(os.environ.get("RUN_MINUTES", "0"))
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "radar.sqlite3")
BASE = "https://frontend-api-v3.pump.fun/coins"
UA = {"User-Agent": "Mozilla/5.0 (solana-pump-radar research)"}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def now():
    return int(time.time())

def init(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS tokens(
      mint TEXT PRIMARY KEY, symbol TEXT, name TEXT, creator TEXT,
      created_ts INTEGER, first_seen INTEGER, has_twitter INTEGER,
      birth_mcap REAL, ath_mcap REAL, graduated INTEGER DEFAULT 0,
      grad_seen INTEGER);
    CREATE TABLE IF NOT EXISTS snapshots(
      mint TEXT, ts INTEGER, usd_mcap REAL, complete INTEGER,
      PRIMARY KEY(mint, ts));
    CREATE TABLE IF NOT EXISTS paper_trades(
      id INTEGER PRIMARY KEY AUTOINCREMENT, playbook TEXT, mint TEXT,
      entry_ts INTEGER, entry_mcap REAL, exit_ts INTEGER, exit_mcap REAL,
      exit_reason TEXT, gross_pct REAL, net_pct REAL, drag_pct REAL,
      UNIQUE(playbook, mint));
    """)
    db.commit()

def poll(db):
    seen = {}
    for sort in ("created_timestamp", "last_trade_timestamp"):
        try:
            rows = fetch(f"{BASE}?offset=0&limit=50&sort={sort}&order=DESC&includeNsfw=false")
        except Exception as e:
            print(f"[{datetime.datetime.now().isoformat(timespec='seconds')}] fetch {sort} failed: {e}", flush=True)
            continue
        for c in rows:
            seen[c["mint"]] = c
    t = now()
    new = grads = 0
    for mint, c in seen.items():
        mcap = c.get("usd_market_cap") or 0
        complete = 1 if c.get("complete") else 0
        row = db.execute("SELECT first_seen, graduated, ath_mcap FROM tokens WHERE mint=?", (mint,)).fetchone()
        if row is None:
            db.execute("INSERT INTO tokens VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (mint, c.get("symbol",""), c.get("name",""), c.get("creator",""),
                 int((c.get("created_timestamp") or 0)//1000), t,
                 1 if c.get("twitter") else 0, mcap, c.get("ath_market_cap") or mcap,
                 complete, t if complete else None))
            new += 1
            # Playbook A: snipe at first sight
            db.execute("INSERT OR IGNORE INTO paper_trades(playbook,mint,entry_ts,entry_mcap,drag_pct) VALUES ('A_snipe',?,?,?,2.5)", (mint, t, mcap))
            if complete:
                db.execute("INSERT OR IGNORE INTO paper_trades(playbook,mint,entry_ts,entry_mcap,drag_pct) VALUES ('C_grad',?,?,?,2.0)", (mint, t, mcap))
        else:
            ath = max(row[2] or 0, c.get("ath_market_cap") or 0, mcap)
            db.execute("UPDATE tokens SET ath_mcap=?, graduated=MAX(graduated,?), grad_seen=COALESCE(grad_seen, CASE WHEN ? THEN ? END) WHERE mint=?",
                       (ath, complete, complete, t, mint))
            if complete and not row[1]:
                grads += 1
                db.execute("INSERT OR IGNORE INTO paper_trades(playbook,mint,entry_ts,entry_mcap,drag_pct) VALUES ('C_grad',?,?,?,2.0)", (mint, t, mcap))
        db.execute("INSERT OR REPLACE INTO snapshots VALUES (?,?,?,?)", (mint, t, mcap, complete))
        # Playbook B: first cross of $25k while rising vs previous snapshot
        prev = db.execute("SELECT usd_mcap FROM snapshots WHERE mint=? AND ts<? ORDER BY ts DESC LIMIT 1", (mint, t)).fetchone()
        if prev and prev[0] < 25000 <= mcap:
            db.execute("INSERT OR IGNORE INTO paper_trades(playbook,mint,entry_ts,entry_mcap,drag_pct) VALUES ('B_pregrad',?,?,?,2.0)", (mint, t, mcap))
    db.commit()
    # exits
    caps = {"A_snipe": (100, -40, 600), "B_pregrad": (100, -30, 1800), "C_grad": (100, -30, 1800)}
    latest = dict(db.execute("SELECT mint, usd_mcap FROM snapshots WHERE (mint, ts) IN (SELECT mint, MAX(ts) FROM snapshots GROUP BY mint)").fetchall())
    closed = 0
    for tid, pb, mint, ets, emcap, drag in db.execute("SELECT id,playbook,mint,entry_ts,entry_mcap,drag_pct FROM paper_trades WHERE exit_ts IS NULL").fetchall():
        cur = latest.get(mint)
        if cur is None or not emcap: continue
        tp, sl, cap = caps[pb]
        gross = (cur/emcap - 1) * 100
        reason = None
        if gross >= tp: reason = "TP"
        elif gross <= sl: reason = "SL"
        elif t - ets >= cap: reason = "TIME"
        if reason:
            db.execute("UPDATE paper_trades SET exit_ts=?, exit_mcap=?, exit_reason=?, gross_pct=?, net_pct=? WHERE id=?",
                       (t, cur, reason, round(gross,2), round(gross-drag,2), tid)); closed += 1
    db.commit()
    open_n = db.execute("SELECT COUNT(*) FROM paper_trades WHERE exit_ts IS NULL").fetchone()[0]
    done_n = db.execute("SELECT COUNT(*) FROM paper_trades WHERE exit_ts IS NOT NULL").fetchone()[0]
    tot = db.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
    print(f"[{datetime.datetime.now().isoformat(timespec='seconds')}] poll ok: {len(seen)} seen, {new} new, {grads} new-grads | tokens={tot} paper open={open_n} closed={done_n}", flush=True)

def main():
    db = sqlite3.connect(DB)
    init(db)
    start = time.time()
    print("Solana Pump Radar (PAPER ONLY) starting…", flush=True)
    while True:
        try: poll(db)
        except Exception as e: print("poll error:", e, flush=True)
        if RUN_MIN and time.time() - start >= RUN_MIN*60: break
        time.sleep(POLL)

if __name__ == "__main__":
    main()

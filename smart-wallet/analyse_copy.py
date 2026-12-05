#!/usr/bin/env python3
"""
Phase 2 forward paper-copy scorer (per RESEARCH_PLAN.md).

Copies each candidate wallet's forward-window trades:
- A candidate BUY opens a $100 paper lot in each delay lane (30s/2m/5m),
  priced from the first trade in the same pool at/after buy_ts+delay
  (search window 15 min; unpriceable entries are skipped per lane).
- "Copy their exit": when the candidate sells a fraction F of their net
  position in a token, each open copy lot for that wallet+token closes
  the same fraction F of its remaining size, priced from the first trade
  in the lot's pool at/after sell_ts+delay.
- Any lot remainder still open 6h after its buy exits at the timeout,
  priced the same way from buy_ts+6h+delay.
- Remainders still open at window end are marked at the last pool price
  at or before window end and reported separately (not counted closed).
- Net return on each closed portion = exit/entry - 1 - 0.02 (2% drag).

PASS (pre-registered): net PnL > 0 at BOTH 30s and 2m lanes, each with
>= 20 fully closed lots. Anything else is a REJECT.

Usage: python3 analyse_copy.py <db> <candidates.json> <start_epoch> <end_epoch>
"""
import sqlite3, sys, json, bisect
from collections import defaultdict

db_path, cand_path = sys.argv[1], sys.argv[2]
T0, T1 = int(sys.argv[3]), int(sys.argv[4])
DELAYS = {"30s": 30, "2m": 120, "5m": 300}
NOTIONAL = 100.0
DRAG = 0.02
TIMEOUT = 6 * 3600
MAX_WAIT = 900

cands = {c["wallet"] for c in json.load(open(cand_path))["candidates"]}
db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=60)

series = defaultdict(list)
for ts, pool, amt, usd in db.execute(
        "SELECT ts, pool, token_amount, usd FROM trades WHERE ts>=? AND ts<=? AND token_amount>0 ORDER BY ts",
        (T0 - MAX_WAIT, T1)):
    series[pool].append((ts, usd / amt))
for p in series:
    series[p].sort()
times = {p: [t for t, _ in v] for p, v in series.items()}

def price_at(pool, t):
    v = series.get(pool)
    if not v: return None
    i = bisect.bisect_left(times[pool], t)
    if i < len(v) and v[i][0] <= t + MAX_WAIT: return v[i][1]
    return None

def price_at_or_before(pool, t):
    v = series.get(pool)
    if not v: return None
    i = bisect.bisect_right(times[pool], t) - 1
    return v[i][1] if i >= 0 else None

rows = db.execute(
    "SELECT ts, wallet, pool, token, kind, token_amount FROM trades "
    "WHERE ts>=? AND ts<=? ORDER BY ts", (T0, T1)).fetchall()

lanes = {name: {"pnl": 0.0, "closed_lots": 0, "wins": 0, "missed": 0,
                "timeouts": 0, "marked": [], "by_wallet": defaultdict(float)}
         for name in DELAYS}
net = defaultdict(float)
lots = {name: defaultdict(list) for name in DELAYS}

def close_portion(lane, lot, frac, exit_price, reason):
    if exit_price is None or frac <= 0: return False
    ret = exit_price / lot["entry"] - 1 - DRAG
    pnl = NOTIONAL * lot["remaining"] * frac * ret
    lot["remaining"] *= (1 - frac)
    lot["pnl"] += pnl
    L = lanes[lane]
    L["pnl"] += pnl; L["by_wallet"][lot["wallet"]] += pnl
    if reason == "timeout": L["timeouts"] += 1
    if lot["remaining"] <= 1e-9:
        L["closed_lots"] += 1
        if lot["pnl"] > 0: L["wins"] += 1
        return True
    return False

for ts, wallet, pool, token, kind, amt in rows:
    if wallet not in cands or amt <= 0: continue
    key = (wallet, token)
    for name, d in DELAYS.items():
        keep = []
        for lot in lots[name][key]:
            if ts >= lot["buy_ts"] + TIMEOUT + d:
                close_portion(name, lot, 1.0, price_at(lot["pool"], lot["buy_ts"] + TIMEOUT + d), "timeout")
                if lot["remaining"] > 1e-9: keep.append(lot)
            else:
                keep.append(lot)
        lots[name][key] = keep
    if kind == "buy":
        net[key] += amt
        for name, d in DELAYS.items():
            ep = price_at(pool, ts + d)
            if ep is None:
                lanes[name]["missed"] += 1
            else:
                lots[name][key].append({"wallet": wallet, "token": token, "pool": pool,
                                        "buy_ts": ts, "entry": ep, "remaining": 1.0, "pnl": 0.0})
    else:
        before = net[key]
        if before <= 0: continue
        frac = min(amt / before, 1.0)
        net[key] = max(before - amt, 0.0)
        for name, d in DELAYS.items():
            ep_cache = {}
            keep = []
            for lot in lots[name][key]:
                if lot["pool"] not in ep_cache:
                    ep_cache[lot["pool"]] = price_at(lot["pool"], ts + d)
                close_portion(name, lot, frac, ep_cache[lot["pool"]], "exit")
                if lot["remaining"] > 1e-9: keep.append(lot)
            lots[name][key] = keep

for name, d in DELAYS.items():
    for key, lst in lots[name].items():
        for lot in lst:
            if T1 >= lot["buy_ts"] + TIMEOUT + d:
                close_portion(name, lot, 1.0, price_at(lot["pool"], lot["buy_ts"] + TIMEOUT + d), "timeout")
            if lot["remaining"] > 1e-9:
                mp = price_at_or_before(lot["pool"], T1)
                if mp and lot["entry"]:
                    lanes[name]["marked"].append(NOTIONAL * lot["remaining"] * (mp / lot["entry"] - 1 - DRAG))

print(f"=== PHASE 2 COPY TEST === candidates={len(cands)} window={(T1-T0)/3600:.1f}h")
res = {}
for name in DELAYS:
    L = lanes[name]; res[name] = L
    print(f"lane {name}: closed_lots={L['closed_lots']} wins={L['wins']} "
          f"({L['wins']/max(L['closed_lots'],1)*100:.0f}%) net=${L['pnl']:+.2f} "
          f"timeouts={L['timeouts']} missed_entries={L['missed']} "
          f"open_marked={len(L['marked'])} (marked ${sum(L['marked']):+.2f})")
ok = lambda n: res[n]["closed_lots"] >= 20 and res[n]["pnl"] > 0
print(f"VERDICT: {'PASS' if (ok('30s') and ok('2m')) else 'REJECT'} "
      f"(needs net>0 and >=20 closed at BOTH 30s and 2m; 30s_ok={ok('30s')}, 2m_ok={ok('2m')})")
print("top contributors (30s lane):")
for w, p in sorted(res["30s"]["by_wallet"].items(), key=lambda kv: -kv[1])[:10]:
    print(f"  {w} net=${p:+.2f}")
print("=== END ===")

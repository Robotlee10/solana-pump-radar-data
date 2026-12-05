#!/usr/bin/env python3
"""
Phase 2 candidate derivation: same avg-cost ledger as analyse_wallets.py,
restricted to the STRICT nominal discovery window, applying ALL FIVE
pre-registered filters (adds median hold <= 2h, which analyse_wallets.py
does not apply). Output: candidates_phase2.json sorted by realised PnL desc.
"""
import sqlite3, json, statistics as st
from collections import defaultdict
from datetime import datetime, timezone

T0 = int(datetime(2026, 11, 30, 7, 35, tzinfo=timezone.utc).timestamp())  # Mon 08:35 WAT
T1 = int(datetime(2026, 12, 2, 7, 40, tzinfo=timezone.utc).timestamp())   # Wed 08:40 WAT

db = sqlite3.connect("file:wallet.sqlite3?mode=ro", uri=True, timeout=30)
pos = {}
W = defaultdict(lambda: {"sells": 0, "wins": 0, "pnl": 0.0, "tokens": set(), "holds": []})
for ts, wallet, token, kind, amt, usd in db.execute(
        "SELECT ts, wallet, token, kind, token_amount, usd FROM trades WHERE ts>=? AND ts<=? ORDER BY ts", (T0, T1)):
    w = W[wallet]; key = (wallet, token)
    if kind == "buy":
        if amt <= 0: continue
        price = usd / amt
        if key in pos:
            old_amt, old_cost, fb = pos[key]
            pos[key] = [old_amt + amt, (old_amt * old_cost + amt * price) / (old_amt + amt), fb]
        else:
            pos[key] = [amt, price, ts]
    else:
        if key in pos and pos[key][0] > 0 and amt > 0:
            held, cost, fb = pos[key]
            sold = min(amt, held)
            pnl = usd * (sold / amt) - cost * sold
            w["sells"] += 1; w["pnl"] += pnl; w["tokens"].add(token); w["holds"].append(ts - fb)
            if pnl > 0: w["wins"] += 1
            pos[key][0] -= sold
            if pos[key][0] <= 1e-9: del pos[key]

cands = []
for wallet, v in W.items():
    if v["sells"] >= 15 and len(v["tokens"]) >= 8 and v["pnl"] > 0 and v["holds"]:
        win = v["wins"] / v["sells"]
        med = st.median(v["holds"])
        if win >= 0.55 and med <= 7200:
            cands.append({"wallet": wallet, "sells": v["sells"], "win": round(win, 4),
                          "pnl": round(v["pnl"], 2), "tokens": len(v["tokens"]),
                          "med_hold_s": int(med)})
cands.sort(key=lambda c: -c["pnl"])
with open("candidates_phase2.json", "w") as f:
    json.dump({"window_utc": [T0, T1], "filters": ">=15 sells, >=8 tokens, win>=55%, pnl>0, med_hold<=2h",
               "candidates": cands}, f, indent=1)
print(f"strict-window candidates passing all five filters: {len(cands)}")
for c in cands[:10]:
    print(f"  {c['wallet']} sells={c['sells']} win={c['win']*100:.0f}% pnl=${c['pnl']:+.2f} tokens={c['tokens']} med_hold={c['med_hold_s']//60}m")

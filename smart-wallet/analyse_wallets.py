#!/usr/bin/env python3
"""
Wallet leaderboard from wallet.sqlite3 (avg-cost ledger).
A sell realises PnL only against tokens bought earlier IN WINDOW (based);
other sells are 'unbased' and excluded from PnL/win-rate.
Usage: python3 analyse_wallets.py [dbpath] [min_sells]
"""
import sqlite3, sys, statistics as st
from collections import defaultdict
path = sys.argv[1] if len(sys.argv) > 1 else "wallet.sqlite3"
min_sells = int(sys.argv[2]) if len(sys.argv) > 2 else 5
db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30)

pos = {}  # (wallet, token) -> [amount, avg_cost_usd_per_token, first_buy_ts]
W = defaultdict(lambda: {"sells":0, "wins":0, "pnl":0.0, "tokens":set(), "unbased":0, "holds":[], "buys":0, "vol":0.0})
for ts, wallet, token, kind, amt, usd in db.execute("SELECT ts, wallet, token, kind, token_amount, usd FROM trades ORDER BY ts"):
    w = W[wallet]; key = (wallet, token)
    if kind == "buy":
        w["buys"] += 1; w["vol"] += usd
        if amt <= 0: continue
        price = usd / amt
        if key in pos:
            old_amt, old_cost, fb = pos[key]
            pos[key] = [old_amt + amt, (old_amt*old_cost + amt*price) / (old_amt + amt), fb]
        else:
            pos[key] = [amt, price, ts]
    else:
        if key in pos and pos[key][0] > 0 and amt > 0:
            held, cost, fb = pos[key]
            sold = min(amt, held)
            pnl = usd * (sold/amt) - cost * sold
            w["sells"] += 1; w["pnl"] += pnl; w["tokens"].add(token); w["holds"].append(ts - fb)
            if pnl > 0: w["wins"] += 1
            pos[key][0] -= sold
            if pos[key][0] <= 1e-9: del pos[key]
        else:
            w["unbased"] += 1

n_tr = db.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
t0, t1 = db.execute("SELECT MIN(ts), MAX(ts) FROM trades").fetchone()
print(f"=== WALLET LEADERBOARD === trades={n_tr} wallets={len(W)} window={(t1-t0)/3600:.1f}h")
ranked = sorted(((k, v) for k, v in W.items() if v["sells"] >= min_sells), key=lambda kv: -kv[1]["pnl"])
print(f"wallets with >= {min_sells} based sells: {len(ranked)}")
print(f"{'wallet':<14} {'sells':>5} {'win%':>5} {'tokens':>6} {'realised $':>11} {'med hold':>9} {'unbased':>7}")
for wallet, v in ranked[:25]:
    med = f"{st.median(v['holds'])/60:.0f}m" if v["holds"] else "-"
    print(f"{wallet[:12]}.. {v['sells']:>5} {v['wins']/max(v['sells'],1)*100:>5.0f} {len(v['tokens']):>6} {v['pnl']:>+11.2f} {med:>9} {v['unbased']:>7}")
# candidate filter per plan (scaled note: discovery window here may be < 48h)
cands = [(k, v) for k, v in ranked if v["sells"] >= 15 and len(v["tokens"]) >= 8 and v["wins"]/v["sells"] >= 0.55 and v["pnl"] > 0]
print(f"\nPlan candidates (>=15 sells, >=8 tokens, win>=55%, PnL>0): {len(cands)}")
for wallet, v in cands[:10]:
    print(f"  {wallet} sells={v['sells']} win={v['wins']/v['sells']*100:.0f}% pnl=${v['pnl']:+.2f} tokens={len(v['tokens'])}")
print("=== END ===")

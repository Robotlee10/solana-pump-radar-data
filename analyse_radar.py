#!/usr/bin/env python3
"""Analyse radar.sqlite3 (PAPER data). Read-only. Usage: python3 analyse_radar.py [dbpath]"""
import sqlite3, sys, statistics as st, datetime
path = sys.argv[1] if len(sys.argv) > 1 else "radar.sqlite3"
db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30)

def fmt_ts(t):
    return datetime.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d %H:%M UTC") if t else "-"

n_tok = db.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
n_snap = db.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
t0, t1 = db.execute("SELECT MIN(ts), MAX(ts) FROM snapshots").fetchone()
grad = db.execute("SELECT COUNT(*) FROM tokens WHERE graduated=1").fetchone()[0]
print(f"=== SOLANA PUMP RADAR — ANALYSIS ===")
print(f"Coverage: {fmt_ts(t0)} -> {fmt_ts(t1)}  ({(t1-t0)/3600:.1f} hours of snapshots)" if t0 else "No snapshots")
print(f"Tokens tracked: {n_tok} | snapshots: {n_snap} | ever graduated: {grad} ({grad/max(n_tok,1)*100:.2f}%)")

print("\n--- How high did tokens get? (peak snapshot mcap per token) ---")
peaks = [r[0] for r in db.execute("SELECT MAX(usd_mcap) FROM snapshots GROUP BY mint").fetchall()]
for th in (5000, 10000, 25000, 50000, 100000):
    print(f"  reached ${th:,}: {sum(1 for p in peaks if p>=th)} ({sum(1 for p in peaks if p>=th)/max(len(peaks),1)*100:.2f}%)")
if peaks:
    print(f"  median peak: ${st.median(peaks):,.0f} | mean peak: ${st.mean(peaks):,.0f}")

def report(label, rows):
    closed = [r for r in rows if r[3] is not None]
    opn = len(rows) - len(closed)
    print(f"\n--- {label}: {len(rows)} opened, {opn} still open, {len(closed)} closed ---")
    if not closed: return
    nets = [r[4] for r in closed]
    wins = sum(1 for x in nets if x > 0)
    print(f"  ALL closed: win {wins}/{len(closed)} ({wins/len(closed)*100:.1f}%) | avg net {st.mean(nets):+.2f}% | median {st.median(nets):+.2f}% | sum {sum(nets):+.0f}% | best {max(nets):+.0f}% | worst {min(nets):+.0f}%")
    for reason in ("TP", "SL", "TIME"):
        sub = [r[4] for r in closed if r[5] == reason]
        if sub: print(f"    {reason}: n={len(sub)} avg net {st.mean(sub):+.2f}%")
    # split-half by entry time (pre-registered validation)
    closed_sorted = sorted(closed, key=lambda r: r[0])
    mid = len(closed_sorted) // 2
    if mid >= 10:
        for name, half in (("1st half", closed_sorted[:mid]), ("2nd half", closed_sorted[mid:])):
            hn = [r[4] for r in half]
            hw = sum(1 for x in hn if x > 0)
            print(f"    {name}: n={len(hn)} win {hw/len(hn)*100:.1f}% avg net {st.mean(hn):+.2f}%")

cols = "entry_ts, entry_mcap, exit_ts, exit_mcap, net_pct, exit_reason"
for pb in ("A_snipe", "B_pregrad", "C_grad"):
    rows = db.execute(f"SELECT {cols} FROM paper_trades WHERE playbook=?", (pb,)).fetchall()
    if rows: report(pb, rows)

# Fresh-only snipe subset: token created within 120s before the A entry
rows = db.execute(f"""SELECT p.{cols.replace(', ', ', p.')} FROM paper_trades p
                      JOIN tokens t ON t.mint = p.mint
                      WHERE p.playbook='A_snipe' AND p.entry_ts - t.created_ts BETWEEN 0 AND 120""").fetchall()
if rows: report("A_snipe FRESH ONLY (created <=2m before entry)", rows)
print("\n=== END ===")

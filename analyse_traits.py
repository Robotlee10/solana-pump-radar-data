#!/usr/bin/env python3
"""
Trait analysis: what separated fresh-snipe TP winners from SL losers?
Population: A_snipe FRESH ONLY closed trades (entry <=120s after creation).
Only traits knowable AT ENTRY are used for filter tests:
  has_twitter, entry_mcap bucket, creator prior-token count, entry delay, hour (UTC).
For every bucket: n (all closed), TP rate, avg + median net — the bucket expectancy
is what a filter would actually earn. Best buckets get a split-half check.
Usage: python3 analyse_traits.py [dbpath]
"""
import sqlite3, sys, statistics as st, datetime
from collections import defaultdict, Counter
path = sys.argv[1] if len(sys.argv) > 1 else "radar_snapshot.sqlite3"
db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30)

# creator prior counts: tokens by same creator created strictly before this one
prior = {}
counts = Counter()
for mint, creator, cts in db.execute("SELECT mint, creator, created_ts FROM tokens ORDER BY created_ts"):
    prior[mint] = counts[creator]
    counts[creator] += 1

rows = db.execute("""SELECT p.entry_ts, p.entry_mcap, p.net_pct, p.exit_reason, t.has_twitter, t.created_ts, t.mint
                     FROM paper_trades p JOIN tokens t ON t.mint = p.mint
                     WHERE p.playbook='A_snipe' AND p.exit_ts IS NOT NULL
                     AND p.entry_ts - t.created_ts BETWEEN 0 AND 120""").fetchall()
print(f"=== TRAIT ANALYSIS — fresh snipes, closed n={len(rows)} ===")
tp = [r for r in rows if r[3] == "TP"]; sl = [r for r in rows if r[3] == "SL"]
print(f"TP winners: {len(tp)} | SL losers: {len(sl)} | TIME/other: {len(rows)-len(tp)-len(sl)}")

def bucket_report(title, keyfn, order):
    groups = defaultdict(list)
    for r in rows: groups[keyfn(r)].append(r)
    print(f"\n--- {title} ---")
    print(f"  {'bucket':<16} {'n':>7} {'TP%':>6} {'avgNet%':>9} {'medNet%':>9}")
    best = []
    for k in order:
        g = groups.get(k, [])
        if not g: continue
        nets = [x[2] for x in g]; tpr = sum(1 for x in g if x[3] == "TP") / len(g) * 100
        print(f"  {str(k):<16} {len(g):>7} {tpr:>6.1f} {st.mean(nets):>+9.2f} {st.median(nets):>+9.2f}")
        if len(g) >= 200: best.append((st.mean(nets), k, g))
    return best

def hour(r): 
    h = datetime.datetime.fromtimestamp(r[0], datetime.timezone.utc).hour
    return f"{h//6*6:02d}-{h//6*6+5:02d} UTC"
def mcap_bucket(r):
    m = r[1] or 0
    for th, lab in ((1500,"<$1.5k"),(2500,"$1.5-2.5k"),(4000,"$2.5-4k"),(7000,"$4-7k")):
        if m < th: return lab
    return ">$7k"
def prior_bucket(r):
    p = prior.get(r[6], 0)
    return "0 (first)" if p == 0 else "1-2" if p <= 2 else "3-9" if p <= 9 else "10+"
def delay_bucket(r):
    d = r[0] - r[5]
    return "0-30s" if d <= 30 else "31-60s" if d <= 60 else "61-120s"

candidates = []
candidates += [("twitter", b) for b in bucket_report("Has Twitter / website on pump.fun", lambda r: "has_twitter" if r[4] else "no_twitter", ["has_twitter","no_twitter"])]
candidates += [("entry_mcap", b) for b in bucket_report("Entry market cap", mcap_bucket, ["<$1.5k","$1.5-2.5k","$2.5-4k","$4-7k",">$7k"])]
candidates += [("creator_prior", b) for b in bucket_report("Creator's prior tokens (before this one)", prior_bucket, ["0 (first)","1-2","3-9","10+"])]
candidates += [("entry_delay", b) for b in bucket_report("Entry delay after creation", delay_bucket, ["0-30s","31-60s","61-120s"])]
candidates += [("hour", b) for b in bucket_report("Hour of day", hour, ["00-05 UTC","06-11 UTC","12-17 UTC","18-23 UTC"])]

# Winner-vs-loser raw trait contrast
print("\n--- TP winners vs SL losers (raw traits) ---")
for name, fn in (("has_twitter %", lambda r: r[4]*100), ("entry mcap $", lambda r: r[1] or 0), ("creator priors", lambda r: prior.get(r[6],0))):
    if tp and sl: print(f"  {name:<16} TP median {st.median([fn(r) for r in tp]):,.1f} | SL median {st.median([fn(r) for r in sl]):,.1f}")

# Split-half check on any bucket with positive avg net and n>=200
print("\n--- Split-half check on positive buckets (n>=200) ---")
found = False
for trait, (avg, k, g) in sorted(candidates, key=lambda x: -x[1][0]):
    if avg <= 0: continue
    found = True
    g = sorted(g, key=lambda r: r[0]); mid = len(g)//2
    h1 = [x[2] for x in g[:mid]]; h2 = [x[2] for x in g[mid:]]
    print(f"  {trait} = {k}: n={len(g)} avg {avg:+.2f}% | 1st half {st.mean(h1):+.2f}% (n={len(h1)}) | 2nd half {st.mean(h2):+.2f}% (n={len(h2)})")
if not found: print("  NONE — no entry trait bucket with n>=200 had positive average net.")
print("\n=== END ===")

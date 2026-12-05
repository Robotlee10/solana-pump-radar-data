# Phase 2 — Forward paper-copy test (pre-registered, frozen 2026-12-02)

- Window: Wed 2026-12-02 10:15 WAT -> Fri 2026-12-04 10:15 WAT (48h)
  Epochs: start=1796202900 end=1796375700 (UTC 09:15 both days)
- Candidates: the 70 strict-discovery-window wallets in candidates_phase2.json
  (all five filters; derived by derive_candidates.py).
- Collection: same GeckoTerminal pool collector (wallet_radar.py) in
  15-minute foreground bursts, appending to wallet.sqlite3. Only trades
  with ts in [start, end] count; the scorer filters by epoch.
- Copy model (analyse_copy.py, frozen before the window opened):
  candidate buy opens a $100 paper lot per delay lane (30s/2m/5m), priced
  from the first trade in the same pool at/after buy_ts+delay (15-min
  search window). Candidate sells close the same fraction of each open
  lot ("copy their exit"), priced the same way at sell_ts+delay.
  Remainder exits at a 6h timeout. Remainders at window end are marked
  to last price and reported separately, not counted as closed.
  Net return per closed portion = exit/entry - 1 - 0.02 (2% drag).
- PASS: net PnL > 0 at BOTH 30s and 2m lanes, each with >= 20 fully
  closed lots. Anything else is a REJECT. No live trading, no keys.
- Machinery dry runs on the discovery window itself (in-sample, NOT
  evidence): all-at-close model net -$14,166 (30s lane); proportional
  model net -$10,738 (30s). Both REJECT in-sample. The forward window
  is the decider, per the plan.

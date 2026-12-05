# Smart-Wallet Research — Pipeline Sample (2026-11-30, local 4-min run)
- Collector works: 3 cycles, 25 pools/cycle, 9,017 trades, 3,352 wallets,
  trade window covered 2.0h (first cycle backfills 300 trades/pool).
- One Gecko 429 in cycle 3 at 1s pacing -> pacing raised to 2s between
  pool calls for the server version.
- Scorer works: 59 wallets had >=5 based sells. Top realised PnL only
  +$68.04 (13 sells, 100% win, ONE token) — trade sizes in these pools
  are small and much of the flow is dust/bot flips (0-minute holds,
  -$0.05 round trips).
- Plan candidates: 0 — expected in a 2h sample (filters demand >=15 sells
  across >=8 tokens). No conclusion about smart wallets yet; the 48h
  discovery run on the server is the real test.

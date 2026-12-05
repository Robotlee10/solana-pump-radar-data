# Smart-Wallet Copy Research — Plan (2026-11-30)

## Question
Do Solana memecoin wallets exist whose profitability is (a) identifiable from
a DISCOVERY window alone and (b) still profitable to COPY in a later FORWARD
window after realistic delays (30s / 2m / 5m) and 2% round-trip drag?
Paper only. No wallet, no keys, no live trades (same rule as the pump study).

## Data source (verified live 2026-11-30, free, no key)
GeckoTerminal API: trending + new Solana pools, and per-pool trades
(300/call) carrying tx_from_address (trader wallet), kind, amounts,
volume_in_usd, timestamp, tx hash. Rate limit ~30 calls/min — the collector
stays under it (~22 calls per 60s cycle, ~25 pools).
Known bias: we only see wallets trading in watched (trending/new) pools.
That is acceptable for discovery; the forward copy test uses the same lens,
so a pass means "copyable through this lens", nothing more.

## Phase 1 — Discovery (first 48h of collection)
Per wallet+token ledger (avg-cost): a sell against a held position realises
PnL; sells of tokens never seen bought in-window are "unbased" and excluded.
CANDIDATE filters (all must hold):
- >= 15 based round-trip sells, >= 8 distinct tokens
- win rate >= 55% on based sells, total realised PnL > 0
- median hold time <= 2h (a style a copier can actually follow)

## Phase 2 — Forward validation (the NEXT 48h, no lookahead)
Paper-copy each candidate's buys at delays 30s / 2m / 5m, pricing the copy
entry from the first pool trade at/after buy_time+delay; exit when the
wallet sells (copy their exit at the same delay) or after a 6h timeout.
PASS requires: net PnL after 2% drag > 0 at BOTH 30s and 2m delays,
on >= 20 copied trades. Anything else is a REJECT, like the pump playbooks.

## Failure modes this design guards against
- Survivorship: candidates chosen on past PnL only — hence the forward window.
- One lucky token: the >=8 tokens + win-rate filters.
- Unbased sells inflating PnL: excluded by construction.
- Copy delay killing the edge: measured explicitly at 3 delays.

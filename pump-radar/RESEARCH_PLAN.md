# Solana Pump Research — Round 1 Plan (2026-11-28)

## Question
Can a retail-speed bot (polling, Oracle 1-core server, no paid staked RPC)
make money from Solana / pump.fun token pumps, net of fees + slippage?
Research first, paper only. No wallet, no keys, no live trades.

## Verified free data sources (checked live 2026-11-28 23:17 WAT)
- pump.fun frontend API v3 — new/active token lists, usd_market_cap, complete (graduated), ATH, creator, socials. 200 OK, no key.
- GeckoTerminal API — any token's pool (bonding curve = pool), price USD, FDV, price changes, txns. 200 OK, no key, rate-limited ~30/min.
- DexScreener API — token profiles / pairs for graduated tokens. 200 OK.
- Jupiter lite API — SOL price + token stats (price, holders, buy/sell counts). 200 OK.
- Solana public RPC — getSlot OK (slow/shared, research only).

## Base rates to measure first (cohort study, like the Binance futures study)
Take cohorts of tokens created ~1h / ~6h / ~24h ago and measure:
- % still alive (mcap >= $2k), % dead, % graduated (complete=true)
- % that ever crossed $10k / $25k / $50k usd mcap
- Return from birth mcap (~$1-5k) at fixed horizons, and max drawdown

## Playbooks to paper-test (all with round-trip drag deducted)
Drag assumption: 2.5% RT for snipe (1% pump fee + slippage), 2.0% RT for others.
- A SNIPE: enter at first sight, TP +100%, SL -40%, 10-min hard exit.
- B PRE-GRAD MOMENTUM: enter on first cross of $25k usd mcap while rising,
  TP +100%, SL -30%, 30-min hard exit.
- C GRADUATION: enter when complete=true first seen, TP +100%, SL -30%, 30-min exit.
Pure time-exit returns (1/5/15/60m) also recorded for every cohort token,
so the TP/SL choice is fitted to data, not guessed.

## Kill criteria (pre-registered, same discipline as futures round 2)
- A playbook is REJECTED if net expectancy <= 0 after drag on n >= 100 paper trades,
  or if its edge exists only in one time-split half.
- No live bot is built unless a playbook survives with n >= 100 and positive
  expectancy in both halves. Even then: smallest size, separate wallet, money
  Ahmad can afford to lose entirely.

## Known risks specific to Solana memecoins
Rugs / dev dumps, bundled supply, honeypot-like sell failures on some tokens,
MEV sandwiching, tokens that pump and die inside one polling interval (30s)
— polling will MISS the fastest moves, which is itself a finding: if the edge
only exists sub-30s, a polling bot on his server cannot capture it.

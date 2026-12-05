# Solana Pump Research — Round 1 Initial Findings (2026-11-28, ~23:20 WAT)

## Launch rate (measured, not assumed)
~50 new pump.fun tokens per ~80 seconds = ~37/min = ~53,000/day.

## Cohort snapshot (4 x 50 tokens, by age at sampling)
| Cohort | Graduated | >= $10k mcap now | >= $25k now | Median mcap |
|---|---|---|---|---|
| Fresh 0-2 min | 0% | 0% | 0% | $1,967 |
| ~10 min old | 0% | 0% | 0% | $1,963 |
| ~20 min old | 2% | 2% | 0% | $1,967 |
| ~30 min old | 0% | 2% | 0% | $1,963 |

## Drawdown from peak (tokens whose ATH > $3k)
Median current/ATH: 76% at 0-2m -> 73% at ~10m -> 48% at ~20m -> 32% at ~30m.
Translation: even the minority that pump at all typically give back
two-thirds of the peak within 30 minutes.

## What this already says
- SNIPE (Playbook A) starts with brutal maths: birth mcap ~$2k, so even a
  +100% TP needs a $4k token in a market where only ~2% reach $10k at all and
  the median token never moves. Expectancy test still running via paper trades,
  but the base rate says A is very likely a loser net of the 2.5% drag.
- PRE-GRAD (B, $25k cross) will be RARE: 0/200 sampled tokens were >= $25k.
  The radar must run for days, not minutes, to get n >= 100 for B and C.
  That rarity is good (selective) but means no quick verdict.
- Speed finding: the whole game for most tokens is over inside 30 minutes,
  and polling at 30s will miss intra-minute spikes. If the surviving edge
  turns out to live inside those spikes, a polling bot cannot capture it —
  that would be a research conclusion, not a bug to fix with live money.

## Radar status — VERIFIED 2026-11-28 23:19-23:23 WAT (3-min live run)
- 7 polls, all OK: 239 tokens tracked, 509 snapshots, 46 already-graduated
  tokens seen in the active list (0 NEW graduations during the window).
- Paper trades opened: A_snipe 239, B_pregrad 4, C_grad 46.
- A_snipe closed 44 inside 3 minutes: 12 TP (avg net +343%) vs 32 SL
  (avg net -78.5%). NOTE the SL lesson: the stop was -40%, but the average
  realised SL was -78.5% — prices GAP through stops between 30s polls.
  Any live version must size for -80%-style losses, not the nominal stop.
- Caveats: this short run mixes fresh launches with already-established
  active tokens (the $120.8M max mcap seen is an old graduated token, not a
  new launch), so these closes verify the MECHANICS, not expectancy.
  Clean per-playbook expectancy needs the multi-day created-only run.

## Next step (needs Ahmad's word)
Deploy the radar on the Oracle server to collect 3-7 days of data
(it is light: 2 API calls / 30s, tiny sqlite), then Round 2 analysis:
per-playbook expectancy with Oct/Nov-style split-half validation,
exactly like the futures study. No live bot unless a playbook survives.

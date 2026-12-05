# Solana Pump Research — Round 2 Verdict (2026-11-30, from Ahmad's server analysis)

Data: 32.5h coverage (2026-11-28 22:28 -> 2026-11-30 06:58 UTC), 53,443 tokens,
288,124 snapshots, radar on Oracle (PID 5739 after 29 Nov restart).

## Base rates (all tokens)
Median peak mcap $2,119 (median token never moves). Reached $10k: 6.43%,
$25k: 2.96%, $50k: 1.72%, $100k: 1.00%.

## Verdicts vs pre-registered kill criteria (reject if net <=0 on n>=100 or one-half only)
- A SNIPE, FRESH ONLY (the true snipe test): n=45,781 closed, avg net -3.68%,
  median -4.00%, win 16.9%. Split-half: -4.53% / -2.84% (BOTH negative). REJECTED.
  (The +30.78% headline for A-all is contamination from established tokens
  first seen via the active list, and its split-half collapses +63% -> -1.6%.)
- B PRE-GRAD ($25k cross, TP100/SL30/30m): n=757, avg net -8.26%, median -25.32%,
  win 29.2%. Split-half: -10.89% / -5.64% (BOTH negative). REJECTED as configured.
  It buys local tops: 371 SL vs 134 TP. (Its TIME-exit subset averaged +7.99%,
  but that is survivor selection, not an entry edge.)
- C GRADUATION: NOT VALIDATED. Headline avg +522.88% is an outlier artifact
  (best +1,710,108%; TP subset avg +14,228% is not a graduation effect).
  Median -2.00%, win rate 7.0%, TIME exits avg -1.40%. Entries are also
  contaminated: most C trades opened when an already-graduated token was
  first seen on the active list, not at the graduation moment.

## Execution caveats confirmed by the data
- Worst trades -102% net: prices gap through stops between 30s polls
  (SL subset avg -73% vs -40% nominal stop, same in fresh subset -73.07%).
- Paper TP fills are recorded at the first snapshot past the threshold
  (fresh TP avg +258% vs +100% trigger) — live fills would face slippage
  far above the 2-2.5% drag assumed, which only worsens every verdict above.

## Conclusion
No playbook survives. NO live Solana bot is built on this evidence — the
research did its job. Possible next research (needs Ahmad's word): trait
analysis of the 3,459 fresh TP winners vs SL losers in the existing data
(entry mcap, has-twitter, creator repeats, hour of day) to see if a
FILTERED snipe has an edge plain snipe does not.

## Trait analysis (2026-11-30, fresh snipes closed n=45,849)
NO entry trait separates winners tradeably. Every bucket (n>=200) had
negative average net, so the split-half check found NONE to validate:
- Twitter: has -3.15% vs none -4.06% (less bad, still losing; TP rate lower)
- Entry mcap: all negative; best $1.5-2.5k at -1.54%. Higher entry mcap
  raises TP rate (18.3% above $7k) but worsens avg net (bigger gap-throughs).
- Creator priors: first-time creators least bad (-0.49%, n=9,445);
  serial launchers (10+ priors) worst (-5.53%, n=23,889) — still negative.
- Hour of day: all windows -2.82% to -4.64%. Entry delay: no effect
  (61-120s +0.47% is n=147 noise, median -2.50%).
- Raw contrast: TP winners vs SL losers are near-identical at entry
  (median entry mcap $2,044 vs $1,945; Twitter median 0 vs 0).
Conclusion: at 30s polling speed the winners are random draws, not a
recognisable class. FILTERED SNIPE IS REJECTED with plain snipe.

# Smart-Wallet Copy Research — Discovery Findings (final)

Discovery window: Mon 2026-11-30 ~08:35 WAT → Wed 2026-12-02 ~08:40 WAT.
Analysis run: Wed 2026-12-02 08:48–09:00 WAT, on `wallet.sqlite3`.
Command: `python3 analyse_wallets.py wallet.sqlite3 5`

## Collection totals
- Trades collected: **1,153,877** across **137,515 wallets**
- Successful collector cycles: **1,005** (last cycle 2026-12-02 07:45:16 UTC / 08:45:16 WAT)
- Collector process: none running at window end (verified); no further collection.
- Data span in DB: **57.4h** (2026-11-29 23:18 WAT → 2026-12-02 08:43 WAT).
  The extra ~9.4h comes from the first cycles pulling historical pool trades
  back before the nominal start, plus 508 trades after 08:40 WAT from the
  final burst. Trades inside the nominal 48h window: 1,141,293 (98.9%).
  A strict-48h re-analysis (below) confirms the candidate list is stable.

## Full leaderboard output (analyse_wallets.py)

```
=== WALLET LEADERBOARD === trades=1153877 wallets=137515 window=57.4h
wallets with >= 5 based sells: 9209
wallet         sells  win% tokens  realised $  med hold unbased
MfDuWeqSHEqT..  9922    51      6   +19271.06     1525m    1113
A1A1bDGXpu6e..   289    71      1    +9082.22      648m     116
FkaLnX17cXZG..  3341    50      7    +4599.19      782m     636
HiMomvku1Faj..  3673    56     53    +3035.94      720m     438
bwamJzztZsep..    27    67      6    +2683.57        0m      36
dmuXAmcXJcdN..    51    76      8    +2649.70      810m       9
34Kq3jEpUxjr..     7    71      2    +2609.29       46m       1
CQw2BBd1Sk66..    73    90      5    +2091.99      416m       5
2Bonf26MDnpJ..   16    50      3    +1491.10        0m      13
GJvewfRjqTUP..   187    56      6    +1126.82     1048m     450
CyxbSF3f3kAz..    21    62      2    +1114.83      753m      12
2Df8bsb6USSz..   417    57      1    +1008.37      243m       4
5gku9DnkN7FD..    10   100      2    +1007.03        0m       0
FrhLfj81LRpM..   366    60      3     +928.44       44m     874
8r6N8wnuFwk4..    27    93      2    +914.69        0m       0
Gen1eihPViMK..    17    6      2     +905.78      293m      15
8ZN71XTdVo8y..    11    91      3    +852.63        0m       2
862TYSvRYoiH..     5   100      1    +834.95        0m       0
gtfoTELAeEZH..     6   100      1    +707.70        0m       0
4XBqViD1XYF1..   880    51     27     +672.84      220m     217
4g99RpEFyf8F..   219    66      1     +667.91      852m       1
7JCe3GHwkEr3..   201    39     35     +665.88      261m      23
YpnnUu1ZPHpA..    31    87      3    +665.62     2434m       0
tdDmurGTJ288..    33    73      1    +628.64      628m       3
28ZzRAbMqmX1..   432    44      1    +626.40      220m       5

Plan candidates (>=15 sells, >=8 tokens, win>=55%, PnL>0): 119
  HiMomvku1FajUW4mc33wudNg6vjaSVEwZhcv7DXGJmjH sells=3673 win=56% pnl=$+3035.94 tokens=53
  dmuXAmcXJcdNuK264vsJQNBpVBPAx4JLujBzBMahJ6C sells=51 win=76% pnl=$+2649.70 tokens=8
  GGEZ2xUH1LYH4WUgXNWoxTeUdeJt7iPRB5hdj9t4aDAY sells=1078 win=69% pnl=$+603.25 tokens=43
  C39ohmu1fxbQubgW9JVgDBHrKzgvr7RNrySdntdzfTyW sells=1207 win=59% pnl=$+497.50 tokens=42
  GxDC9e7SP9mzhDo4re5HbpLa2RW7gB9DtmThx4i4pXSq sells=615 win=57% pnl=$+404.91 tokens=40
  F1aeaWYLWG5tn7NxGq7jCUWctTwFgtjuTCVm5WSvesMm sells=110 win=75% pnl=$+404.75 tokens=21
  ANTHq3ePnxNMLVibWCAtt6X6ZjhNZQm6nctkqgk37DGB sells=144 win=56% pnl=$+401.30 tokens=15
  4h4ZbAPF62fJ4CWJhg1AsrKtTz6zbKeHWhqP9TtggBou sells=362 win=66% pnl=$+370.92 tokens=36
  DtvmxrTACskMG2W8a6KXgSemUfvyNVeQTgfpJoGvMVKx sells=127 win=58% pnl=$+334.36 tokens=22
  haqq6qnVBCZt97amh9VUFZRFCkD6NJxoYifacCuqqqq sells=276 win=55% pnl=$+257.87 tokens=110
=== END ===
```

Note: `analyse_wallets.py` does not apply the median-hold filter, so the
119 above are candidates on the first four filters only.

## Full candidate filter (all five pre-registered filters)

Filters: >=15 based sells, >=8 tokens, win rate >=55%, realised PnL > 0,
median hold <= 2h.

- Passing first four filters: **119 wallets**
- Passing all five (median hold <= 120m): **74 wallets**
- Median-hold distribution of the 119: <=30m: 40, <=60m: 13, <=120m: 21,
  <=6h: 22, <=24h: 23. (With a 6h hold cap instead, 96 would pass.)

Top 25 of the 74, ranked by realised PnL:

| wallet | sells | win% | PnL | tokens | med hold |
|---|---|---|---|---|---|
| haqq6qnVBCZt97amh9VUFZRFCkD6NJxoYifacCuqqqq | 276 | 55% | +$257.87 | 110 | 0m |
| 94iQuYjVgTwGXxtM7ywfpzfLvx3gN4oQRuc9osRE2pEm | 22 | 59% | +$216.61 | 9 | 0m |
| 6d7yy8wuznxwQJ4yYZkKzWFgEc5zE39oKgLiocCLvAdy | 24 | 62% | +$189.53 | 11 | 49m |
| sssssv2ivFNk1ogpBnEkcijSHzvib5vKfhiJMhRT2NT | 336 | 57% | +$185.07 | 24 | 9m |
| 5LDEr7TpTop2xJ1TnNG15KMawsbj4f8ZHByzEx8m1g9r | 30 | 73% | +$171.51 | 12 | 37m |
| 27woL3EtyiKxLxkD3FsjJo7ueUzoH3qCEchGB1yYEJ6H | 56 | 86% | +$171.50 | 11 | 72m |
| DpjM7J6ivwU3aAhh7LoZVpDcFgM8Cuyy3HHzfzjZWzWB | 16 | 56% | +$164.72 | 9 | 28m |
| 4AFAUcHL7NoHKJkkRNc7j1jfyW83hPdGknXS7cZPcwFE | 27 | 78% | +$135.79 | 18 | 86m |
| GevJp3ciugsmBWmQkgPrT2GGXb7eFRBECBMp6QHbtEeQ | 20 | 65% | +$128.17 | 10 | 30m |
| nnnahsyRCt7MiHC4CcJkRpfMxC1pGEtWHFyrR7Tt6hr | 27 | 67% | +$127.64 | 14 | 0m |
| nQEqsdvAymSR5mgG9NKbJL8HCkgRnxPLmrCN5q7awR2 | 38 | 76% | +$117.48 | 19 | 28m |
| Grozoe2Lk9yu7kWPcCMuWEbrnuBYseBExkYAuHPRJUdJ | 39 | 62% | +$100.73 | 31 | 0m |
| C2vVrgQQjFD6muoo8GmoDTTYB3x4MR9vx15bKbnJf8HF | 142 | 85% | +$96.20 | 13 | 75m |
| GsdhG1MLjJCXRyxwzJDGGKA6vnFDsiacAeXhC1dsNPaJ | 43 | 79% | +$93.46 | 10 | 104m |
| 8yYMhuYo1LzgCmeeg3vRkhRtJ8xFC7v7S4ufABtQXjS3 | 23 | 61% | +$86.14 | 20 | 0m |
| 7rq4Rmsr8aNV7MQyXFLfYmV63ZicnnHuQQaWZWjbsxyA | 122 | 57% | +$85.76 | 20 | 15m |
| 9uGsPcu2a2hJ8XE7U1iqsof54GVTDBjMRoksLRGvTEzQ | 162 | 78% | +$85.19 | 19 | 63m |
| 13bEQbWhZsrTmiY9Gg6jbasoyXNq1LxCoysraVcrKK6 | 82 | 59% | +$83.62 | 52 | 0m |
| GxhMzqiA6T3Hauh4uQWYBEaxHsKhXGpa9pcj4UZcbt7c | 30 | 73% | +$76.95 | 25 | 0m |
| BiwTzvcHwAoHgJo6dWTnknUWGyJhVgZfqAy7eCEoBeJo | 28 | 79% | +$75.48 | 8 | 60m |
| Luckywzbt7nYBhmEZLnzqAsQmRE8bMmgyduxsP5kktR | 230 | 80% | +$71.40 | 18 | 70m |
| EmAvjuW9Va1q3Ez75rW1smhaBsnh6nQfo3S8dxKDrPBy | 18 | 72% | +$71.09 | 18 | 0m |
| FgczHZFYRYwJ4fzyAkXWFwLjcg82tz67wV6uq7LDfprX | 430 | 65% | +$64.32 | 9 | 95m |
| 743wxXzAE5asUoboQ7YYzmGQwE3kf7b3Rf7rDq6NxLb4 | 36 | 56% | +$60.48 | 12 | 0m |
| CCV2AiH6WfE7fGePxqoE663yH5pujkWWhwDYwLdvahAm | 75 | 60% | +$53.48 | 10 | 61m |

## Sensitivity check — strict nominal 48h window

Re-running the same ledger restricted to trades inside the nominal window
(2026-11-30 07:35 UTC → 2026-12-02 07:40 UTC): **70 wallets** pass all
five filters. 9 of the full-window top 10 survive; the exception is
`haqq6qn...` (its edge leans on pre-window history). Top of the strict
window: `sssssv2ivFNk1ogpBnEkcijSHzvib5vKfhiJMhRT2NT` (+$219.53, 336 sells,
57% win, 24 tokens, 8m median hold). The candidate list is stable to the
window definition.

## Verdict

**Discovery PASSES its own bar — candidates exist — but nothing here is a
copy signal yet.** 70–74 wallets pass all five pre-registered filters, so
the discovery phase did what it was designed to do. However:

- The money is small. The best all-filter candidate made +$258 over ~57h
  (strict 48h: +$220). The two biggest earners on the board
  (MfDuWeqSHEqT +$19,271 on 9,922 sells, A1A1bDGXpu6e +$9,082 on one token)
  FAIL the filters (51% win / 6 tokens; 1 token) — the leaderboard's big
  money is not copy-candidate money, and looks like bot/market-maker or
  single-token activity, not discretionary skill.
- Many candidates flip in under a minute (median hold 0m for 40 of the
  119). A wallet that buys and sells within 60 seconds is very hard to
  copy at a 30s delay, let alone 2m/5m. That is exactly what Phase 2 must
  measure, not assume.
- Discovery PnL is in-sample by construction (candidates were chosen on
  the same window). Per RESEARCH_PLAN.md, only the forward paper-copy
  test decides: net PnL after 2% drag > 0 at BOTH 30s and 2m delays on
  >= 20 copied trades. Anything else is a REJECT, same standard as the
  pump playbooks.

**Next step (needs Ahmad's go-ahead):** run the Phase 2 forward paper-copy
test over the next 48h on the 70 strict-window candidates (or the top ~25),
at 30s / 2m / 5m delays with 2% round-trip drag. No live trading, no keys.
The `wallet-radar-watchdog` cron has been removed; the collector is stopped.

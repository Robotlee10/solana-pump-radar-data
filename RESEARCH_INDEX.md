# Solana Research — Findings Index

All Solana paper research carried out Nov–Dec 2026. Every line of research was
tested against pre-registered criteria and **rejected**; no live trading bot was
built on any of it. Paper only throughout — no wallet keys were used.

## 1. Pump radar (root of this repo + `pump-radar/`)

53,443 tokens tracked over 32.5h (2026-11-28 → 2026-11-30). Raw data:
`radar.sqlite3.gz` (this repo, root). Code: `solana_pump_radar.py`,
`analyse_radar.py`, `analyse_traits.py` (root). Analysis output:
`analysis.txt`, `traits.txt`, `radar.log` (root).

- `pump-radar/RESEARCH_PLAN.md` — pre-registered plan and kill criteria
- `pump-radar/FINDINGS_ROUND1.md` — launch-rate and cohort survival findings
- `pump-radar/FINDINGS_ROUND2.md` — final verdicts
- `pump-radar/cohort_snapshot.json` — 200-token cohort snapshot

**Verdicts:** fresh snipe REJECTED (n=45,781, avg net −3.68%); pre-graduation
REJECTED (n=757, avg net −8.26%); graduation NOT VALIDATED (headline average
was an outlier artefact; median −2%). Trait analysis: no entry trait separated
winners from losers — filtered snipe REJECTED.

## 2. Smart-wallet copy research (`smart-wallet/`)

GeckoTerminal pool trades collected on Muse's VM (the Oracle server's egress
IP was chronically rate-limited by GeckoTerminal).

- `smart-wallet/RESEARCH_PLAN.md` — pre-registered plan
- `smart-wallet/FINDINGS_SAMPLE.md` — local sample run
- `smart-wallet/FINDINGS_DISCOVERY.md` — 48h discovery: 1,153,877 trades,
  137,515 wallets; 70 wallets passed all five candidate filters in the strict
  window (best +$219.53 — small money, in-sample)
- `smart-wallet/PHASE2.md` — frozen forward-test spec
- `smart-wallet/FINDINGS_COPYTEST.md` — Phase 2 final findings
- `smart-wallet/candidates_phase2.json` — the 70 candidate wallets
- Code: `wallet_radar.py`, `analyse_wallets.py`, `derive_candidates.py`,
  `analyse_copy.py`; collector log: `wallet_vm.log`

**Phase 2 verdict: REJECT.** Forward paper-copy test, 48h
(2026-12-02 10:15 WAT → 2026-12-04 10:15 WAT), 954,969 in-window trades,
$100 paper lots, 2% drag: 30s lane net −$7,321.57 (2,659 closed lots, 36%
wins), 2m lane net −$8,414.09 (2,531 lots, 34% wins), 5m lane net −$9,697.38.
Copying these wallets loses money at every delay. Do not trade this copy model
live.

## The smart-wallet database

The smart-wallet trade database (`wallet.sqlite3`, ~1.3 GB, 2,119,684 trades)
exceeds GitHub's single-file limit, so it is stored gzipped and split into
90 MiB parts under `smart-wallet/db/`, with checksums and restore steps in
`smart-wallet/db/README.md`. It is also retained in Muse's workspace
(`~/workspace/solana-smart-wallet-research/`).

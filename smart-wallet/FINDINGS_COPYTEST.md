# Phase 2 — Forward paper-copy test: FINDINGS (final)

- Window: Wed 2026-12-02 10:15 WAT -> Fri 2026-12-04 10:15 WAT (48h)
  Epochs: start=1796202900 end=1796375700
- Candidates: 70 strict-discovery-window wallets (candidates_phase2.json)
- Scorer: analyse_copy.py (frozen before the window opened); $100 paper lot per
  delay lane (30s/2m/5m), 2% drag, 6h timeout; remainders at window end marked
  to last price, not counted as closed.
- Pre-registered PASS bar (PHASE2.md): net PnL > 0 at BOTH 30s and 2m lanes,
  each with >= 20 fully closed lots. Anything else is a REJECT.

## Collection (final state)

- Final burst ran Fri 2026-12-04 ~10:15-10:28 WAT (RUN_MINUTES=12, timeout 780;
  exited 124 = timeout, as designed): two printed cycles ok at 09:21:18 UTC
  (+2,037 trades, total 2,116,329) and 09:26:11 UTC (+1,951, total 2,118,280).
  A third cycle's rows (+1,404) committed but its "cycle ok" line never printed:
  the 780s timeout fires during the slow post-commit COUNT queries (a full
  COUNT(*) on this DB takes ~3 min), after the commit but before the print.
  Same pattern as the previous run. Log totals therefore lag the DB by up to
  one cycle; DB counts are authoritative.
- No 429-only stall in the final burst (both cycles succeeded, ~2k trades each).
  One historical "cycle error: database is locked" exists in the log (earlier
  in the window); no cycle errors in the final burst.
- Final DB (wallet.sqlite3, verified read-write, no journal pending):
  2,119,684 trades, 220,400 wallets, latest trade ts 10:27:50 WAT,
  954,969 trades inside the window. No collector process remains.
- Analysis run Fri 2026-12-04 10:31-10:32 WAT (74s).

## Scorer output (verbatim)

```
=== PHASE 2 COPY TEST === candidates=70 window=48.0h
lane 30s: closed_lots=2659 wins=953 (36%) net=$-7321.57 timeouts=1085 missed_entries=51 open_marked=496 (marked $-429.03)
lane 2m: closed_lots=2531 wins=861 (34%) net=$-8414.09 timeouts=1080 missed_entries=235 open_marked=440 (marked $-1164.86)
lane 5m: closed_lots=2484 wins=818 (33%) net=$-9697.38 timeouts=1066 missed_entries=282 open_marked=440 (marked $-1233.00)
VERDICT: REJECT (needs net>0 and >=20 closed at BOTH 30s and 2m; 30s_ok=False, 2m_ok=False)
top contributors (30s lane):
  GRDBKj4zpGNJsYa9gMALKBXeepD1f1YxPgxVw7Fhwdg9 net=$+511.91
  9THpNmXRkwHLzZmYc892HVLANDaBcmu1ZqZqVypaWppz net=$+380.50
  FgczHZFYRYwJ4fzyAkXWFwLjcg82tz67wV6uq7LDfprX net=$+345.16
  Cf4dxUu7kbQmYQ62RL47iSr7MfYuft7CUpKK6AfojEod net=$+204.46
  GxRPtXW6vGHABiweQRrqBkU3sJ1b1sZWxDRv6E48EekF net=$+165.44
  HJJ9T6rQfmu4VaJWP9pk28MmKtZu4rBpi2fWjDW7VRe3 net=$+133.29
  CCV2AiH6WfE7fGePxqoE663yH5pujkWWhwDYwLdvahAm net=$+125.43
  6zuGQPcT9HGWGCVnwk5WockTDCjbJrumFbWL4713M8Xx net=$+67.37
  4AFAUcHL7NoHKJkkRNc7j1jfyW83hPdGknXS7cZPcwFE net=$+64.83
  8LXB6CBnA22oA6e6KANaTXgD1zKHi5mfrTQvzsTVY4dE net=$+62.70
=== END ===
```

## Verdict against the PASS bar

**REJECT.** The lot-count leg passed comfortably at both lanes (2,659 and 2,531
fully closed lots, vs >= 20 required), but the PnL leg failed at both:

- 30s lane: net **-$7,321.57** (2,659 closed lots, 36% wins, ~-$2.75 per $100 lot)
- 2m lane: net **-$8,414.09** (2,531 closed lots, 34% wins, ~-$3.32 per $100 lot)
- 5m lane (reference only): net -$9,697.38 (2,484 lots, 33% wins)

Open lots marked to window-end prices are also negative at every lane
(30s -$429.03, 2m -$1,164.86, 5m -$1,233.00), so the result is not an
artefact of excluding open lots. The 2m lane also missed more entries (235 vs
51 at 30s), i.e. slower copying prices worse, as expected.

This matches the in-sample dry runs on the discovery window, which were also
REJECT (30s lane -$14,166 all-at-close / -$10,738 proportional). The forward
window confirms it out-of-sample: copying these 70 wallets loses money net of
the 2% drag at every delay. A few individual wallets were net positive
(best +$511.91), but not enough to carry the book.

## Conclusion

Do not trade this copy model live. The Phase 2 forward test is closed:
collection stopped, no collector running, cron job wallet-copy-test removed.
Paper only throughout; no keys were used.

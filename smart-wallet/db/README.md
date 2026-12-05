# Smart-wallet trade database (split archive)

The raw trade database behind the smart-wallet copy research
(`wallet.sqlite3`: 2,119,684 trades, 220,400 wallets, collected
2026-11-29 → 2026-12-04) is too large for GitHub as a single file, so it is
stored here gzipped and split into parts of 90 MiB (GitHub rejects files over
100 MB).

- `wallet.sqlite3.gz.part-00` … `wallet.sqlite3.gz.part-04` — the split parts
- `SHA256SUMS` — checksums for each part and for the reassembled gzip

## Restore

```bash
cat wallet.sqlite3.gz.part-* > wallet.sqlite3.gz
sha256sum wallet.sqlite3.gz   # expect a44ddc5a74e059eab57a8a4a454326fca50efcc6c128007cff4919ddaf18ee1f
gunzip wallet.sqlite3.gz       # -> wallet.sqlite3 (1,342,464,000 bytes)
```

Before trusting a restored copy for analysis, run a sqlite integrity check
(`PRAGMA integrity_check;`) — the same caution that applies to the pump-radar
database in this repo.

Findings that came from this data: `../FINDINGS_DISCOVERY.md` and
`../FINDINGS_COPYTEST.md` (Phase 2 verdict: REJECT).

# soc2 evidence exporter

One file, standard library only, no key. It turns a vendor list into an audit-ready
evidence bundle in which no EIN appears.

```bash
python export_evidence.py --in vendors.csv --out-dir evidence --period 2026-Q4
```

`vendors.csv`:

```csv
label,ein
Harbor Concrete Co,123456789
```

Output: `evidence/vendor-risk-evidence-2026-Q4-<stamp>.json` plus a Markdown twin.
The JSON carries a `bundle_sha256` over its own body, so a later edit is detectable.

## Why this exists

Vendor-risk workpapers usually contain the vendor's tax ID, because the spreadsheet was
built that way. That is an identifier sitting in an audit folder forever. This exporter
keeps the identifier in the process — hashed, matched, discarded — and stores only the
20-character token plus the filing state. The workpaper is still complete: an auditor can
re-run the token and see the same row.

## Control mapping

| Control | What the bundle evidences |
|---|---|
| CC9.2 | One assessment row per counterparty with a timestamp and a reproducible token |
| CC7.1 | Re-running the export produces a diffable pair; the token is stable across runs |

## Flags

| Flag | Effect |
|---|---|
| `--offline --shards DIR` | Read `verify-index` shards from disk. Use this in CI where egress is blocked. |
| `--self-test` | Hash-shape check only, no network. |
| `--period` | Label written into the bundle; does not filter data. |

Exit codes: `0` ok · `2` input error · `3` network error · `4` empty result set.

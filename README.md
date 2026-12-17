# determinationdata-risk-desk

**Install (PyPI 0.5.1):** `pip install determinationdata-risk-desk==0.6.2` · [PyPI](https://pypi.org/project/determinationdata-risk-desk/0.5.1/) · MCP endpoint: `https://determinationdata.com/api/mcp` (hot standby: `https://desk.determinationdata.com/api/mcp`)

<a href="https://determinationdata.com/blind-index/"><img src="https://raw.githubusercontent.com/kolwqaj9-cpu/determinationdata-risk-desk/main/assets/badge/k3-5500-line4a-vfcp.svg" alt="Verify live statutory record — Form 5500 Schedule H, Line 4a (VFCP)" width="298" height="92"></a>

Zero script, zero key, zero pixels: the card above is a vector probe of the public lattice (`shard 00`, 256 token buckets, digest stamped `2026-12-11T14:30Z`). A dynamic copy is served per request at `/v1/parasite-card/{key}.svg` for anyone who wants their own.

mcp-name: io.github.kolwqaj9-cpu/risk-desk

Zero-key client and MCP server for the **Determination Data** U.S. federal filing
late-remittance register.

Ask a question that is otherwise buried in a multi-hundred-page filing: *is this U.S.
counterparty carrying an outstanding participant remittance balance, and how does it rank
against other late filers in its state?* Every answer carries the amount, a risk light, the
within-state percentile, and two pre-built verification links (OSHA establishment search,
USAspending) so an agent can cite a source instead of asserting a number.

Entity-level public records only, no PII. **Not** a consumer report. Business-to-business
use only.

---

## Install

```bash
uvx determinationdata-risk-desk        # PyPI, stdlib only, no dependencies
# or
pip install determinationdata-risk-desk
```

Node 18+:

```bash
npx -y @determinationdata/risk-desk@0.6.2
```

## Use as an MCP server

Add to your MCP client config (Claude Desktop, Cursor, Cline, …):

```json
{
  "mcpServers": {
    "risk-desk": {
      "command": "uvx",
      "args": ["determinationdata-risk-desk"]
    }
  }
}
```

Three tools:

| Tool | What it returns |
|---|---|
| `lookup_entity` | Normalised name + state → outstanding amount, risk light, within-state percentile, OSHA / USAspending links |
| `entities_by_state` | A state's late-filer distribution |
| `sample_info` | Coverage, snapshot date, row counts |

## Use the REST API directly

No key, no signup, no rate-limit header games:

```bash
curl 'https://determinationdata.com/risk-desk/v1/lookup?name=levain&state=NY'
```

```json
{
  "query": {"name": "levain", "state": "NY"},
  "matches": 1,
  "results": [
    {
      "name": "LEVAIN BAKERY COOKIE",
      "state": "NY",
      "zip5": "10016",
      "late_amt_usd": 18882.0,
      "risk_light": "AMBER_SINGLE_SOURCE",
      "state_pct": 11.1
    }
  ]
}
```

| Endpoint | Purpose |
|---|---|
| `GET /risk-desk/v1/info` | Register size, snapshot date, aggregate figures |
| `GET /risk-desk/v1/lookup?name=&state=` | Entity lookup |
| `GET /risk-desk/v1/state/{state}` | State-level distribution |

OpenAPI 3.0.3 spec: [`openapi/risk_desk_v1.yaml`](openapi/risk_desk_v1.yaml)

## From a blind match to a payable link

Two verbs run entirely on your machine until the last step. The EIN is normalised and hashed
in-process; only the twenty-character token leaves, and only to fetch a static shard.

```bash
# one counterparty -> the $445 CFO link (LEDES 1998B / E112 disbursement)
risk-desk --export-cfo-link --ein 12-3456789

# a vendor file -> an FY2026 1099 close packet
risk-desk --fy26-1099-close --in vendors.csv --out-dir ddr_cfo
```

`--export-cfo-link` prints the token prefix, the shard it read, the filing state, a free
preview, the `$79` single-record checkout, and the `$445` CFO link. `--post` asks the
disbursement desk to mint a payable short link instead of the static invoice route.

`--fy26-1099-close` follows a **Zeigarnik cut**: the free path opens exactly one record —
the smallest exposure in the file — so the shape of the problem is proved without giving
away the ledger. Every other row collapses into a filing-state bucket and carries
`[NOT FOR AUDIT SIGN-OFF]` until the desk is engaged. Output: `cfo_packet.json` +
`cfo_link.txt`.

Both verbs exist in the Node CLI too:

```bash
npx @determinationdata/risk-desk --export-cfo-link --ein 12-3456789
```

## Data

| | |
|---|---|
| Public sample | <https://determinationdata.com/sample/> — 1,000 rows of a 57,013-entity register |
| Method and codebook | <https://determinationdata.com/briefs/> |
| Zenodo DOI | [10.5281/zenodo.25023547](https://doi.org/10.5281/zenodo.25023547) |
| Zenodo DOI (Wave-9 six-seat dataset) | [10.5281/zenodo.25310704](https://doi.org/10.5281/zenodo.25310704) |
| Kaggle mirror | [us-contractor-federal-filing-risk-register](https://www.kaggle.com/datasets/wqajkol/us-contractor-federal-filing-risk-register) |
| Citation | [`CITATION.cff`](CITATION.cff) · five-identifier cross-consensus, no isolated-pool hosts |
| Licence (data) | CC BY 4.0 |
| Licence (code) | MIT |

Sources are U.S. federal public-domain records: DOL/EBSA Form 5500 Schedule H, OSHA
enforcement records, USAspending.

### Read this before you aggregate

The source table carries no per-entity year key, so a per-year split would be an invention.
The register is published as **one cumulative cross-sectional panel**, labelled
`2021-2026 cumulative, snapshot 2026-12-09`. The within-state percentile ranks an employer
only against other late filers in the same state, not against the whole population —
ranking against everyone makes the number look small and tells you nothing.

## Glama

[![Glama MCP server score](https://glama.ai/mcp/servers/kolwqaj9-cpu/determinationdata-risk-desk/badges/score.svg)](https://glama.ai/mcp/servers/kolwqaj9-cpu/determinationdata-risk-desk)

On the Glama listing you can browse the server's tools and check its quality score, and try
it online with [MCP Inspector](https://glama.ai/mcp/inspector) before installing anything.

## Registry

Listed in the official MCP Registry as `io.github.kolwqaj9-cpu/risk-desk`.

## Layout

```
determinationdata_risk_desk/   Python package (PyPI: determinationdata-risk-desk)
npm/                           Node package (npm: @determinationdata/risk-desk)
assets/badge/                  zero-JS verification cards (vector, <300px)
CITATION.cff                   citation manifest
openapi/                       OpenAPI 3.0.3 specification
server.json                    MCP Registry manifest
```

## Ecosystem entry points (0.6.2)

| Surface | Where |
| --- | --- |
| PyPI package | https://pypi.org/project/determinationdata-risk-desk/ (`determinationdata-risk-desk==0.6.2`) |
| npm package | https://www.npmjs.com/package/@determinationdata/risk-desk (`@determinationdata/risk-desk@0.6.2`) |
| GitHub Release | https://github.com/kolwqaj9-cpu/determinationdata-risk-desk/releases/tag/v0.6.2 |
| Remote MCP (primary) | https://determinationdata.com/api/mcp |
| Remote MCP (standby) | https://desk.determinationdata.com/api/mcp |
| Machine surfaces | https://determinationdata.com/openapi.json · https://determinationdata.com/.well-known/mcp.json · https://determinationdata.com/llms.txt |
| Live counters | https://determinationdata.com/api/v1/public-stats |
| Developer landing | https://determinationdata.com/developers/oem-api-mcp.html |
| Statutory data desk | https://determinationdata.com/statutory-data-desk.html |
| Vintage audit (dilisights carrier traffic) | https://determinationdata.com/vintage-audit.html |
| Distress index (state × segment slices) | https://determinationdata.com/issuer-distress-index.html |
| Self-serve trial (reference-tagged) | https://determinationdata.com/oem.html?ref=github_readme#trial |
| Registry listings | Glama · MCP registry · Smithery (see the Registry section below) |
| mcprush directory listings | https://mcprush.com/kolwqaj9-cpu/determination-data-cross-registry-risk-desk-mcp · https://mcprush.com/kolwqaj9-cpu/statutory-desk-mcp |
| Hugging Face datasets | https://huggingface.co/shjkv |
| Zenodo DOI | 10.5281/zenodo.25285373 · 10.5281/zenodo.25310704 |

Install pins in this README refer to the current release, 0.6.2. The 0.5.1 notes below are kept as
historical context for the dual-live Remote MCP failover behaviour.

## Licence

MIT — see [LICENSE](LICENSE). Data is CC BY 4.0.

Strata Data LLC (dba Determination Data) · <https://determinationdata.com> ·
<records@determinationdata.com>

---

## Blind match, and the five channel surfaces

The register is also published as a **hashed lattice**: five columns, no names, no
addresses, no identifiers. You hash a counterparty's nine-digit EIN locally and compare
digests, so the identifier never leaves your machine.

```bash
python soc2_evidence/export_evidence.py --in vendors.csv --out-dir evidence --period 2026-Q4
```

| Surface | Where |
|---|---|
| Full parquet, 25 verticals, 58,641 rows | <https://determinationdata.com/blind-index/openddr_blind_index.parquet> |
| Flagship slice, NAICS 2381 | <https://determinationdata.com/blind-index/heavy-civil.parquet> |
| 256 token shards | <https://determinationdata.com/blind-index/verify-index/{prefix}.json> |
| Tier badge | <https://determinationdata.com/badge/{token}.svg> |
| Colab quickstart | <https://colab.research.google.com/github/kolwqaj9-cpu/determinationdata-risk-desk/blob/main/notebooks/ddr_quickstart.ipynb> |
| OpenAPI 3.1 | <https://determinationdata.com/blind-index/> · `openapi/blind_index_v1.yaml` |

Hash rule: `sha256("DDR-PD-2026:" + lpad(ein, 9, "0"))` read as hex; the verify token is the
first 20 characters, lower-case, and the shard file is named after the first two of them
(`blind-index/verify-index/{xx}.json`, 256 files). Case matters: upper-case tokens match
nothing.

* `soc2_evidence/` — standard-library exporter that produces a CC9.2 / CC7.1 evidence bundle.
* `notebooks/` — the same queries, runnable, no key.
* `courtlistener/` — credentialed court sweep (the API rejects anonymous callers; see the README).
* `.claude/skills/ddr-blind-match/` — the skill that keeps an agent from leaking an EIN.
* `flagship/heavy-civil/` — the flagship package this repository's data product is built around.

## Statutory Data Desk — pricing and machine surfaces

- Hub: https://determinationdata.com/statutory-desk/
- Unified PS-* pricing: https://determinationdata.com/statutory-desk/pricing.html (machine copy: /statutory-desk/ps-pricing.json)
- Feeds: https://determinationdata.com/rss.xml · /atom.xml · /feed.json
- Ordering statement: **Asynchronous Written Desk Only**.


---

## Statutory Data Desk — six industry seats, PS-* pricing, and written settlement

The repository also anchors the **Statutory Data Desk** published by Strata Data LLC (brand: Determination Data):

- **Six industry seats** (turnaround/DIP, ERISA & Single-Audit CPA, commercial surety/OSHA MGA, healthcare compliance MGA, environmental & ESG MGA, portfolio trustee/cross-border): https://desk.determinationdata.com/seats/
- **Pricing matrix (PS-*)**: $390 single-entity workpaper · $2,450 single-vertical snapshot · $4,950 portfolio blind-match unlock · $9,800 annual monitoring · $25,000 institutional seat: https://determinationdata.com/statutory-desk/pricing.html
- **Institutional invoice & US Domestic ACH / Fedwire settlement** (banking details are issued only on a PDF Commercial Invoice, never posted publicly): https://determinationdata.com/statutory-desk/invoice.html
- **Delivery policy** — electronic delivery within 14 calendar days: https://determinationdata.com/delivery.html
- **Offline SHA-256 blind-match verifier**: https://desk.determinationdata.com/portfolio_blind_match.html
- **Reference specification v1.0** (DOI 10.5281/zenodo.25285373; concept DOI 10.5281/zenodo.25177349)
- **Hugging Face reference dataset**: https://huggingface.co/datasets/shjkv/statutory-desk-public-reference
- **Internet Archive reference note**: https://archive.org/details/statutory-desk-reference-note-20261216

Business-to-business only; no natural-person PII; Asynchronous Written Desk Only.

---

## V2.0 surfaces — SDK 0.6.2

The tollbooth publishes machine-readable V2.0 contracts; SDK 0.6.2 aligns both the Python and the
npm packages with them.

| Surface | URL |
|---|---|
| OpenAPI 3.1.0 (14 paths) | https://determinationdata.com/openapi.json |
| MCP manifest (streamable-http) | https://determinationdata.com/.well-known/mcp.json |
| Public stats | https://determinationdata.com/api/v1/public-stats |
| 5-year PIT panel Parquet (sample) | https://determinationdata.com/samples/strata_pit_panel_sample.parquet |
| Corporate trial (3 free unlock units) | https://determinationdata.com/oem.html#trial |

```python
from determinationdata_risk_desk import apply_corporate_trial, unlock_evidence, pit_panel_query

# 1) Corporate 3-unit trial (work e-mail domains; one per domain / 30 days; async, no call)
trial = apply_corporate_trial("analyst@yourfirm.com", company="Your Firm", tier="API_PACK")
tok = trial["trial_token"]                 # st_live_... (quota 3, valid 14 days)

# 2) Idempotent unlock — retries never double-charge
res = unlock_evidence(tok, ["<64-hex blind uid sha256>"])
tok = res.get("token_refresh") or tok     # quota_remaining is authoritative

# 3) Remote DuckDB query straight over HTTPS (pip install duckdb)
rows = pit_panel_query(limit=10)           # 5-year PIT panel: 237 parents x 60 months
```

V2.0 evidence carried by the public stats endpoint: PIT panel 14,220 parent-months (INV_5 violations 0),
OpenFIGI composite FIGI 236/237 and LEI 140/237 listed parents, 233 negative 8-K events (lead-time
median 162 days, hazard ratio 0.909), CapEx expansion 4,030 clean companies / 7,332 signals, and the
INV_1..INV_5 proof certificate (sha256 `478828dd…`). Prebuilt wheel: GitHub Release `v0.6.2`;
npm: `@determinationdata/risk-desk@0.6.2`.

## Remote MCP — dual-live endpoints with failover (0.5.1)

| Endpoint | Role | Probe |
|---|---|---|
| `https://determinationdata.com/api/mcp` | Primary (streamable HTTP, JSON-RPC 2.0) | `risk-desk --mcp-ping` |
| `https://desk.determinationdata.com/api/mcp` | Hot standby, same server/tools, same account | `risk-desk --mcp-ping` |

`determinationdata_risk_desk.remote_mcp_ping()` sends `initialize` to the primary and falls back to the
standby on any HTTP / parse failure, returning `{"ok", "endpoint", "server", "version", "tried"}`.
Free sandbox limits apply per IP per UTC day.

## Strata Apex tollbooth tools (0.6.2)

The bundled MCP server exposes two hosted tools against `https://determinationdata.com` (stdlib only):

| Tool | Auth | What it returns |
|---|---|---|
| `blind_probe` | none | `matched_total`, per-family hit counts, empirical & empirical-Bayes shrunk lift, vintage Merkle root, lock date, unlock URL. Up to 1,000 SHA-256 blind tokens per call. |
| `unlock_statutory_evidence` | `st_live_...` bearer token | Up to 100 tokens. Per unit: `unit_token_sha256`, `family`, `severity_tier`, `statutory_reference_masked`, `contagion_hop`, `evidence_digest`, `measured_exposure_usd_rounded`, `vintage_merkle_ref`. Envelope: `quota_charged`, `idempotent_replays`, `billing_fingerprint_sha256_12`, `ledger`, `quota_total`, `quota_remaining`, `token_refresh`, `vintage`. |

**Idempotent billing and retry.** Quota is charged once per new `(token_fp, blind_uid_sha256)` pair in the
Durable Object ledger. Retrying with the identical bearer token and token list after a timeout or HTTP 5xx
returns `quota_charged: 0` and `idempotent_replays >= 1` — the SDK's `_apex_post` retries up to 3 times on
transport errors, HTTP 5xx and 429 with linear backoff and never double-charges. Pass `token_refresh` as the
bearer token of the next call; `quota_remaining` is authoritative. `HTTP 402 QUOTA_EXHAUSTED` means the
remaining quota is 0 and the request contains blind tokens not yet unlocked under this token.

## Verified public-record truth (as of 2026-12-17)

- **19,556** de-duplicated canonical legal entities across **37,087** statutory records (multi-track core).
- **250,000-row** public Parquet lake (v27) including a 200,000-entity long-tail pool; **18** source families, **18** columns, **6** seats, **59** jurisdiction codes (incl. UK / CA / AU / IE).
- Pre-revenue, honest coverage: what is published is what has been reconciled from public filings.
- **Zero natural-person PII. Non-FCRA. B2B corporate statutory records only.**

## Six industry verticals (English search terms)

| Seat | Vertical | Typical English queries |
|---|---|---|
| P1 | Restructuring / DIP | `chapter 11 dip lender collateral filing`, `tax warrant tax lien statutory exposure` |
| P2 | ERISA / CPA single audit | `form 5500 schedule h late remittance`, `erisa delinquent filer list`, `single audit going concern` |
| P3 | Commercial surety / OSHA MGA | `osha establishment-level enforcement penalty`, `surety bond contractor debarment` |
| P4 | Healthcare compliance MGA | `healthcare provider compliance enforcement record`, `cms exclusion supplier screening` |
| P5 | Environmental / ESG MGA | `epa echo enforcement compliance history`, `environmental penalty supplier due diligence` |
| P6 | Portfolio trustee / cross-border | `cross-border lei parent child reconciliation`, `ucc secured lender financing statement` |

Machine-readable pricing: https://determinationdata.com/statutory-desk/ps-pricing.json · Seats: https://desk.determinationdata.com/seats/

## Distribution matrix (Wave-9/10)

| Channel | Install / link |
|---|---|
| PyPI 0.5.1 | `pip install determinationdata-risk-desk==0.6.2` — https://pypi.org/project/determinationdata-risk-desk/0.5.1/ |
| npm 0.5.1 | `npx -y @determinationdata/risk-desk@0.6.2` — https://www.npmjs.com/package/@determinationdata/risk-desk |
| Remote MCP (primary) | `https://determinationdata.com/api/mcp` |
| Remote MCP (hot standby) | `https://desk.determinationdata.com/api/mcp` |
| Zenodo DOI (reference spec) | [10.5281/zenodo.25285373](https://doi.org/10.5281/zenodo.25285373) |
| Zenodo DOI (six-seat dataset, 9 files) | [10.5281/zenodo.25310704](https://doi.org/10.5281/zenodo.25310704) |
| Glama MCP directory | https://glama.ai/mcp/servers — listed via `glama.json` |

### Six industry vertical datasets on Hugging Face

| Seat | Dataset |
|---|---|
| P1 DIP / restructuring | https://huggingface.co/datasets/shjkv/us-dip-restructuring-statutory-radar |
| P2 ERISA / CPA single audit | https://huggingface.co/datasets/shjkv/erisa-form5500-benefit-audit-radar |
| P3 Surety / OSHA | https://huggingface.co/datasets/shjkv/surety-contractor-debarment-radar |
| P4 Healthcare compliance | https://huggingface.co/datasets/shjkv/healthcare-provider-compliance-radar |
| P5 Environmental / ESG | https://huggingface.co/datasets/shjkv/epa-osha-environmental-enforcement-radar |
| P6 Cross-border / LEI / UCC | https://huggingface.co/datasets/shjkv/crossborder-lei-ucc-lien-radar |

Each dataset ships a dataset card (README), `data/<seat>.parquet`, `sample/sample_50_rows.csv` and `sql/seat_queries.sql`.

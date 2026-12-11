# determinationdata-risk-desk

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
npx @determinationdata/risk-desk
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

## Data

| | |
|---|---|
| Public sample | <https://determinationdata.com/sample/> — 1,000 rows of a 57,013-entity register |
| Method and codebook | <https://determinationdata.com/briefs/> |
| Zenodo DOI | [10.5281/zenodo.25023547](https://doi.org/10.5281/zenodo.25023547) |
| Kaggle mirror | [us-contractor-federal-filing-risk-register](https://www.kaggle.com/datasets/wqajkol/us-contractor-federal-filing-risk-register) |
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
openapi/                       OpenAPI 3.0.3 specification
server.json                    MCP Registry manifest
```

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

Hash rule: `upper(sha256("DDR-PD-2026:" + lpad(ein, 9, "0")))`; the verify token is the
first 20 characters of the lowercase digest.

* `soc2_evidence/` — standard-library exporter that produces a CC9.2 / CC7.1 evidence bundle.
* `notebooks/` — the same queries, runnable, no key.
* `courtlistener/` — credentialed court sweep (the API rejects anonymous callers; see the README).
* `.claude/skills/ddr-blind-match/` — the skill that keeps an agent from leaking an EIN.
* `flagship/heavy-civil/` — the flagship package this repository's data product is built around.

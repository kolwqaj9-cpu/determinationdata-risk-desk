# @determinationdata/risk-desk

Zero-key CLI and MCP server for the **Determination Data** U.S. federal filing
late-remittance register (public sample tier).

One HTTPS GET, no dependencies, no credentials, no API key. Entity-level records only, no PII.
**Not** a consumer report. Business-to-business use only.

- Data: <https://determinationdata.com/sample/>
- Method: <https://determinationdata.com/briefs/>
- Python twin: `pip install determinationdata-risk-desk`
- V2.0 surfaces: <https://determinationdata.com/openapi.json> · <https://determinationdata.com/.well-known/mcp.json> · corporate trial <https://determinationdata.com/oem.html#trial>

## Install

```bash
npx @determinationdata/risk-desk info
# or
npm i -g @determinationdata/risk-desk
```

## CLI

```bash
risk-desk lookup "levain"                 # substring match on normalised legal name
risk-desk lookup "holdings" --state NY --limit 5
risk-desk state TX --limit 10             # largest outstanding balances first
risk-desk info                            # rows, columns, snapshot, compliance position
```

Each row carries the outstanding Form 5500 Schedule H late participant remittance,
a cross-registry risk indicator, the within-state percentile, and pre-built OSHA /
USAspending verification links.

## As an MCP server

```json
{
  "mcpServers": {
    "determination-data": {
      "command": "npx",
      "args": ["-y", "@determinationdata/risk-desk", "mcp"]
    }
  }
}
```

Three read-only tools: `lookup_entity`, `entities_by_state`, `sample_info`.
Transport is newline-delimited JSON-RPC 2.0 on stdio (protocol `2024-11-05`).

## What the sample is

A 1,000-row extract of a 57,013-entity register, snapshot 2026-12-09, drawn by a
stable hash. Absence from the sample does not mean absence from the register.
Sample sums are not register totals.

## Licence

MIT. See `LICENSE`.

## Remote MCP endpoint

- Primary (Streamable HTTP): `https://determinationdata.com/api/mcp`
- Hot standby: `https://desk.determinationdata.com/api/mcp`
- Verified public-record truth (2026-12-17): 19,556 de-duplicated legal entities / 37,087 statutory records / 250,000-row public Parquet lake / 18 source families / 18 columns / 6 seats / 59 jurisdiction codes. Zero natural-person PII; non-FCRA.

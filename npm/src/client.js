'use strict';
/**
 * Zero-key client for the Determination Data public extract.
 *
 * One HTTPS GET to determinationdata.com, no dependencies, no credentials, no API key.
 *
 * Not a consumer report. Business-to-business use. Entity-level records only, no PII.
 * Data: https://determinationdata.com/sample/  -  Method: https://determinationdata.com/briefs/
 */

const VERSION = '0.6.2';

const BASE_URL = 'https://determinationdata.com';
const SAMPLE_URL = `${BASE_URL}/sample/determinationdata_sample_1000.csv`;
const METHOD_URL = `${BASE_URL}/briefs/`;
const DISPUTE_URL = `${BASE_URL}/dispute.html`;
const OPENAPI_URL = `${BASE_URL}/openapi.json`;
const MCP_CONFIG_URL = `${BASE_URL}/.well-known/mcp.json`;
const PIT_SAMPLE_URL = `${BASE_URL}/samples/strata_pit_panel_sample.parquet`;
const BLIND_PROBE_URL = `${BASE_URL}/api/v1/blind-probe`;
const UNLOCK_URL = `${BASE_URL}/api/v1/unlock`;
const SELF_SERVE_URL = `${BASE_URL}/api/v1/self-serve-order`;
const OEM_TRIAL_URL = `${BASE_URL}/oem.html#trial`;

const COLUMNS = [
  'norm_name',
  'state',
  'zip5',
  'ein_masked',
  'late_amt_usd',
  'risk_light',
  'naics2',
  'state_pct',
  'osha_search',
  'usaspending_search',
];

let CACHE = null;

/** Minimal RFC 4180 parser: handles quoted fields, escaped quotes and CRLF. */
function parseCsv(text) {
  const src = text.replace(/^\uFEFF/, '');
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;

  for (let i = 0; i < src.length; i += 1) {
    const ch = src[i];
    if (quoted) {
      if (ch === '"') {
        if (src[i + 1] === '"') {
          field += '"';
          i += 1;
        } else {
          quoted = false;
        }
      } else {
        field += ch;
      }
      continue;
    }
    if (ch === '"') {
      quoted = true;
    } else if (ch === ',') {
      row.push(field);
      field = '';
    } else if (ch === '\n') {
      row.push(field);
      rows.push(row);
      row = [];
      field = '';
    } else if (ch !== '\r') {
      field += ch;
    }
  }
  if (field !== '' || row.length) {
    row.push(field);
    rows.push(row);
  }
  if (!rows.length) return [];

  const header = rows[0].map((h) => h.trim());
  return rows
    .slice(1)
    .filter((r) => r.length === header.length && r.some((c) => c !== ''))
    .map((r) => {
      const obj = {};
      header.forEach((h, idx) => {
        obj[h] = r[idx];
      });
      return obj;
    });
}

function asFloat(value) {
  if (value === undefined || value === null || value === '') return 0;
  const n = Number(value);
  return Number.isFinite(n) ? n : 0;
}

function normalise(row) {
  const ein = (row.ein_masked || '').trim();
  const naics = (row.naics2 || '').trim();
  const pct = (row.state_pct || '').trim();
  return {
    norm_name: row.norm_name || '',
    state: row.state || '',
    zip5: row.zip5 || '',
    ein_masked: ein || null,
    late_amt_usd: asFloat(row.late_amt_usd),
    risk_light: row.risk_light || '',
    naics2: naics || null,
    state_pct: pct ? asFloat(pct) : null,
    osha_search: row.osha_search || '',
    usaspending_search: row.usaspending_search || '',
  };
}

async function loadSample(refresh = false) {
  if (CACHE && !refresh) return CACHE;
  const res = await fetch(SAMPLE_URL, {
    headers: {
      Accept: 'text/csv',
      'User-Agent': `determinationdata-risk-desk/${VERSION} (+https://determinationdata.com)`,
    },
  });
  if (!res.ok) {
    throw new Error(`Sample fetch failed: HTTP ${res.status} from ${SAMPLE_URL}`);
  }
  const text = await res.text();
  CACHE = parseCsv(text).map(normalise);
  return CACHE;
}

async function lookupEntity(name, state = null, limit = 20) {
  const query = String(name || '').trim().toUpperCase();
  if (!query) return [];
  const st = state ? String(state).trim().toUpperCase() : null;
  const rows = (await loadSample()).filter(
    (r) => r.norm_name.toUpperCase().includes(query) && (st === null || r.state === st),
  );
  rows.sort((a, b) => b.late_amt_usd - a.late_amt_usd);
  return rows.slice(0, limit);
}

async function entitiesByState(state, limit = 25) {
  const st = String(state || '').trim().toUpperCase();
  if (!/^[A-Z]{2}$/.test(st)) {
    throw new Error('state must be a two-letter code, e.g. NY');
  }
  const rows = (await loadSample()).filter((r) => r.state === st);
  rows.sort((a, b) => b.late_amt_usd - a.late_amt_usd);
  return rows.slice(0, limit);
}

async function sampleInfo() {
  const rows = await loadSample();
  const late = rows.filter((r) => r.late_amt_usd > 0);
  return {
    source: SAMPLE_URL,
    method: METHOD_URL,
    rows: rows.length,
    rows_with_late_balance: late.length,
    outstanding_late_usd_in_sample: Math.round(late.reduce((s, r) => s + r.late_amt_usd, 0) * 100) / 100,
    red_multi_hop_rows: rows.filter((r) => r.risk_light === 'RED_MULTI_HOP').length,
    columns: COLUMNS,
    register_size: 57013,
    snapshot: '2026-12-09',
    notice:
      'This is a 1,000-row sample of a 57,013-entity register. Sample sums are not register ' +
      'totals. Not a consumer report; business-to-business use only.',
  };
}


// ---- V2.0 surfaces (SDK 0.6.2) ----

async function httpJson(url, payload, headers = {}, retries = 2, backoffMs = 600) {
  const body = payload === undefined || payload === null ? undefined : JSON.stringify(payload);
  const h = { Accept: 'application/json', 'User-Agent': `determinationdata-risk-desk/${VERSION}`, ...headers };
  if (body !== undefined) h['Content-Type'] = 'application/json';
  let last = { ok: false, error: 'request_not_sent' };
  for (let attempt = 0; attempt <= retries; attempt += 1) {
    let retryable = false;
    try {
      const res = await fetch(url, { method: body === undefined ? 'GET' : 'POST', headers: h, body });
      const text = await res.text();
      let j = null;
      try { j = JSON.parse(text); } catch (e) { j = { ok: false, error: `HTTP ${res.status}` }; }
      if (res.ok) return j;
      last = j || { ok: false, error: `HTTP ${res.status}` };
      retryable = res.status >= 500 || res.status === 429;
    } catch (err) {
      last = { ok: false, error: String(err && err.message ? err.message : err).slice(0, 160) };
      retryable = true;
    }
    if (!retryable || attempt >= retries) break;
    await new Promise((r) => setTimeout(r, backoffMs * (attempt + 1)));
  }
  return last;
}

const getOpenapi = () => httpJson(OPENAPI_URL, null, {}, 1);
const getMcpConfig = () => httpJson(MCP_CONFIG_URL, null, {}, 1);
const blindProbe = (tokens, ref = 'sdk_npm') =>
  httpJson(BLIND_PROBE_URL, { tokens: Array.from(tokens || []) }, { 'X-Strata-Ref': ref }, 2);
const unlockEvidence = async (token, tokens, ref = 'sdk_npm') => {
  const res = await httpJson(
    UNLOCK_URL,
    { tokens: Array.from(tokens || []) },
    { Authorization: `Bearer ${String(token || '').trim()}`, 'X-Strata-Ref': ref },
    3,
  );
  if (res && res.ok === true && !res.sdk_note) {
    res.sdk_note =
      'Idempotent billing: re-sending the same token + tokens returns quota_charged=0 and ' +
      'idempotent_replays>=1 without charging again; quota_remaining is authoritative.';
  }
  return res;
};
const applyCorporateTrial = (email, company = '', tier = 'API_PACK', ref = 'sdk_npm') =>
  httpJson(
    SELF_SERVE_URL,
    { email: String(email || '').trim(), company: String(company || ''), tier: String(tier || 'API_PACK'), ref },
    { 'X-Strata-Ref': ref },
    2,
  );

const PIT_EXAMPLE_SQL =
  "SELECT parent_ticker, parent_name, as_of_date, units_active_18m, acute_90d_events, " +
  "active_18m_events, TRY_CAST(exp_active_18m_usd AS DOUBLE) AS exp_active_18m_usd, " +
  "max_record_public_date FROM read_parquet('{parquet}') " +
  "WHERE panel_scope = 'LATEST_MONTH_ALL_PARENTS' " +
  "ORDER BY TRY_CAST(exp_active_18m_usd AS DOUBLE) DESC LIMIT {limit}";

function pitPanelInfo() {
  return {
    parquet_url: PIT_SAMPLE_URL,
    rows: 2697,
    parents: 237,
    months: 60,
    panel_scope_values: [
      'TOP40_PARENTS_BY_LATEST_ACTIVE_EXPOSURE',
      'LATEST_MONTH_ALL_PARENTS',
      'ALL_LISTED_PARENTS_AGGREGATE',
    ],
    columns: [
      'as_of_date', 'month', 'parent_cik', 'parent_ticker', 'parent_name', 'n_entities',
      'units_active_18m', 'new_events_month', 'acute_90d_events', 'active_18m_events',
      'exp_active_18m_usd', 'max_record_public_date', 'panel_scope',
    ],
    example_sql: PIT_EXAMPLE_SQL,
    duckdb_snippet: `INSTALL httpfs; LOAD httpfs;\nSELECT * FROM read_parquet('${PIT_SAMPLE_URL}') LIMIT 20;`,
    note:
      'Strict point-in-time panel (INV_5: 14,220 parent-month rows checked, 0 look-ahead violations). ' +
      'Sample exposes 40 top parents x 60 months + latest month for all 237 parents.',
  };
}

module.exports = {
  VERSION,
  BASE_URL,
  SAMPLE_URL,
  METHOD_URL,
  DISPUTE_URL,
  OPENAPI_URL,
  MCP_CONFIG_URL,
  PIT_SAMPLE_URL,
  BLIND_PROBE_URL,
  UNLOCK_URL,
  SELF_SERVE_URL,
  OEM_TRIAL_URL,
  PIT_EXAMPLE_SQL,
  COLUMNS,
  parseCsv,
  loadSample,
  lookupEntity,
  entitiesByState,
  sampleInfo,
  getOpenapi,
  getMcpConfig,
  blindProbe,
  unlockEvidence,
  applyCorporateTrial,
  pitPanelInfo,
};

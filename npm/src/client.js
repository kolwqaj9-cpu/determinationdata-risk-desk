'use strict';
/**
 * Zero-key client for the Determination Data public extract.
 *
 * One HTTPS GET to determinationdata.com, no dependencies, no credentials, no API key.
 *
 * Not a consumer report. Business-to-business use. Entity-level records only, no PII.
 * Data: https://determinationdata.com/sample/  -  Method: https://determinationdata.com/briefs/
 */

const VERSION = '0.5.1';

const BASE_URL = 'https://determinationdata.com';
const SAMPLE_URL = `${BASE_URL}/sample/determinationdata_sample_1000.csv`;
const METHOD_URL = `${BASE_URL}/briefs/`;
const DISPUTE_URL = `${BASE_URL}/dispute.html`;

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

module.exports = {
  VERSION,
  BASE_URL,
  SAMPLE_URL,
  METHOD_URL,
  DISPUTE_URL,
  COLUMNS,
  parseCsv,
  loadSample,
  lookupEntity,
  entitiesByState,
  sampleInfo,
};

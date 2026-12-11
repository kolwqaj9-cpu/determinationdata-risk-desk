'use strict';
/**
 * CFO-link surface — the same two verbs as the Python CLI, same token rule.
 *
 * The EIN is normalised and hashed in this process. Only the twenty-character
 * token leaves, and only to fetch a static shard.
 */

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const client = require('./client');

const BASE = 'https://determinationdata.com';
const SALT = 'DDR-PD-2026';
const FLASH_SKU = 'FLASH_79';
const DISBURSE_SKU = 'DISBURSE_445';
const SHARD = (prefix) => `${BASE}/blind-index/verify-index/${prefix}.json`;
const UA = `determinationdata-risk-desk/${client.VERSION} (+https://determinationdata.com)`;

const TIER_LABEL = {
  3: '2023 final return on file',
  2: 'no 2023 final return in the register',
  1: 'still filing (2023 not final)',
};

function normaliseEin(raw) {
  const digits = String(raw == null ? '' : raw).replace(/\D/g, '');
  if (digits.length !== 9) throw new Error('EIN must contain exactly nine digits');
  return digits;
}

function tokenFor(raw) {
  return crypto
    .createHash('sha256')
    .update(`${SALT}:${normaliseEin(raw)}`, 'utf8')
    .digest('hex')
    .slice(0, 20);
}

const SHARD_CACHE = new Map();

async function lookup(token) {
  const prefix = token.slice(0, 2);
  if (!SHARD_CACHE.has(prefix)) {
    try {
      const res = await fetch(SHARD(prefix), { headers: { Accept: 'application/json', 'User-Agent': UA } });
      SHARD_CACHE.set(prefix, res.ok ? await res.json() : {});
    } catch (_) {
      SHARD_CACHE.set(prefix, {});
    }
  }
  const row = SHARD_CACHE.get(prefix)[token];
  if (!row) return null;
  return { naics: row[0], tier: row[1], state: row[2], tier_label: TIER_LABEL[row[1]] || 'unknown' };
}

function cfoLink(token, channel = 'npm') {
  return `${BASE}/v1/invoice/ach?sku=${DISBURSE_SKU}&t=${token.slice(0, 12)}&ch=${channel}`;
}

async function forward(token, channel = 'npm') {
  const body = JSON.stringify({
    sku: DISBURSE_SKU,
    token_prefix: token.slice(0, 12),
    channel,
    evidence: 'local blind match; no identifier transmitted',
  });
  try {
    const res = await fetch(`${BASE}/v1/disburse/forward`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'User-Agent': UA },
      body,
    });
    return { status: res.status, body: await res.json().catch(() => null) };
  } catch (err) {
    return { status: -1, error: String((err && err.message) || err) };
  }
}

async function exportCfoLink({ ein, post = false, json = false }) {
  if (!ein) throw new Error('--export-cfo-link needs --ein');
  const token = tokenFor(ein);
  const row = await lookup(token);
  const out = {
    token_prefix: `${token.slice(0, 4)}…`,
    shard: SHARD(token.slice(0, 2)),
    record: row || { found: false },
    free_preview: `${BASE}/verify/?t=${token.slice(0, 12)}`,
    flash_79: `${BASE}/checkout?sku=${FLASH_SKU}`,
    cfo_link: cfoLink(token),
    note: 'The row above is filing state only. The dollar figure is in the paid record.',
  };
  if (post) {
    out.forward = await forward(token);
    const link = out.forward && out.forward.body && out.forward.body.url;
    if (link) out.cfo_link = link;
  }
  if (json) return JSON.stringify(out, null, 2);
  const lines = [
    `token prefix : ${token.slice(0, 4)}…`,
    `shard        : ${out.shard}`,
    row
      ? `filing state : tier ${row.tier} — ${row.tier_label}`
      : 'filing state : not in the lattice (a zero about the register, not about the entity)',
    row ? `NAICS / state: ${row.naics} / ${row.state}` : null,
    `free preview : ${out.free_preview}`,
    `one record   : ${out.flash_79}  ($79)`,
    `CFO link     : ${out.cfo_link}  ($445, LEDES E112)`,
    post ? null : 'Add --post to have the disbursement desk mint the payable short link.',
  ].filter(Boolean);
  return lines.join('\n');
}

async function fy26Close({ infile, einColumn = 'ein', outDir = 'ddr_cfo', json = false }) {
  if (!infile) throw new Error('--fy26-1099-close needs --in <vendors.csv>');
  const src = path.resolve(infile);
  if (!fs.existsSync(src)) throw new Error(`input not found: ${src}`);
  const rows = client.parseCsv(fs.readFileSync(src, 'utf8'));
  const col = rows.length && Object.prototype.hasOwnProperty.call(rows[0], einColumn)
    ? einColumn
    : Object.keys(rows[0] || { ein: '' })[0];

  const records = [];
  let skipped = 0;
  rows.forEach((r, i) => {
    try {
      records.push({ row: i + 1, token: tokenFor(r[col]) });
    } catch (_) {
      skipped += 1;
    }
  });

  const found = [];
  for (const rec of records) {
    const hit = await lookup(rec.token);
    if (hit) found.push({ ...rec, record: hit });
  }

  // Zeigarnik cut: open exactly one record — the smallest exposure in the file.
  found.sort((a, b) => (a.record.tier || 0) - (b.record.tier || 0));
  const light = found[0] || null;
  const others = found.filter((r) => r !== light);

  const buckets = { 'tier 1': 0, 'tier 2': 0, 'tier 3': 0 };
  others.forEach((r) => {
    const k = `tier ${r.record.tier}`;
    buckets[k] = (buckets[k] || 0) + 1;
  });

  const packet = {
    generated_for: 'FY2026 1099-NEC close',
    rows_read: rows.length,
    rows_hashed: records.length,
    rows_skipped: skipped,
    matched: found.length,
    not_in_lattice: records.length - found.length,
    opened_record: light
      ? { row: light.row, token_prefix: `${light.token.slice(0, 4)}…`, ...light.record }
      : null,
    buckets,
    rest: others.map((r) => ({ row: r.row, token_prefix: `${r.token.slice(0, 4)}…`, tier: r.record.tier })),
    watermark: '[NOT FOR AUDIT SIGN-OFF]',
    why:
      'The free path opens one record so the shape is proved without handing over the ledger. ' +
      'Everything else is a filing-state bucket until the desk is engaged.',
    next: {
      one_record: `${BASE}/checkout?sku=${FLASH_SKU}`,
      desk: cfoLink(light ? light.token : '0'.repeat(20)),
    },
  };

  fs.mkdirSync(path.resolve(outDir), { recursive: true });
  fs.writeFileSync(path.join(outDir, 'cfo_packet.json'), JSON.stringify(packet, null, 2));
  fs.writeFileSync(path.join(outDir, 'cfo_link.txt'), `${packet.next.desk}\n`);

  if (json) return JSON.stringify(packet, null, 2);
  const out = [
    `rows read ${rows.length} · hashed ${records.length} · skipped ${skipped}`,
    `matched ${found.length} · not in lattice ${records.length - found.length}`,
  ];
  if (light) {
    out.push('', `--- opened record (row ${light.row}) ---`);
    out.push(`token prefix : ${light.token.slice(0, 4)}…`);
    out.push(`filing state : tier ${light.record.tier} — ${light.record.tier_label}`);
    out.push(`NAICS / state: ${light.record.naics} / ${light.record.state}`);
  }
  out.push('', '--- the rest, bucketed ---');
  Object.entries(buckets).forEach(([k, v]) => out.push(`${k.padEnd(8)} ${String(v).padStart(4)}   [NOT FOR AUDIT SIGN-OFF]`));
  out.push('', `CFO link ($445, LEDES E112): ${packet.next.desk}`);
  out.push(`packet: ${path.join(outDir, 'cfo_packet.json')}`);
  return out.join('\n');
}

module.exports = { normaliseEin, tokenFor, lookup, cfoLink, forward, exportCfoLink, fy26Close };

#!/usr/bin/env node
'use strict';
/**
 * determinationdata-risk-desk — native Node.js SDK + CLI + MCP stdio server (v0.3.0, Stage 3)
 *
 * Zero Python dependency. Pure Node.js >= 18 (global fetch + WebCrypto).
 * What it does:
 *   1. Hashes supplier/entity names locally: entity_hash = SHA-256("STRATA_TROJAN_LINTER_V1::" + norm(name))[:20]
 *      (the name never leaves the machine; only the 20-hex hash is looked up).
 *   2. Fetches only the 256 static shards it needs (bucket_00.json .. bucket_ff.json) and matches hashes.
 *   3. Sorts matched hashes, builds batch_lock_id = SHA-256(sorted_hashes.join(","))[:32], solves a tiny
 *      proof-of-work (sha256(batch_lock_id + ":" + nonce) with 4 leading hex zeros) and calls
 *      POST /api/linter/lock-and-reveal-first — which returns exactly ONE per-record key (record_key_1).
 *   4. Decrypts that first record locally with WebCrypto AES-256-GCM (AAD = entity_hash, 96-bit nonce).
 *   5. After the $149 settlement is confirmed (webhook / offline receipt), GET /api/linter/claim-paid-keys
 *      returns the remaining per-record keys; this SDK decrypts all of them locally.
 *
 * CLI:
 *   npx determinationdata-risk-desk scan companies.txt [--reveal] [--json]
 *   npx determinationdata-risk-desk claim <batch_lock_id>
 *   npx determinationdata-risk-desk manifest
 *   npx determinationdata-risk-desk mcp          (stdio JSON-RPC MCP server)
 *
 * MCP (add to your MCP client config):
 *   { "mcpServers": { "determinationdata-risk-desk": { "command": "npx", "args": ["-y", "determinationdata-risk-desk", "mcp"] } } }
 *
 * Compliance: aggregation of public government records; not legal advice; not an FCRA consumer report.
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const { webcrypto } = require('crypto');
const subtle = webcrypto.subtle;

const VERSION = '0.3.0';
const SALT_HASH = 'STRATA_TROJAN_LINTER_V1::';
const DEFAULT_API = 'https://determinationdata.com';
const DEFAULT_SHARDS = 'https://kolwqaj9-cpu.github.io/determinationdata-risk-desk/linter/shards';
const DEFAULT_MANIFEST = 'https://kolwqaj9-cpu.github.io/determinationdata-risk-desk/linter/linter_public_manifest.json';

function normName(s) {
  return String(s == null ? '' : s).toUpperCase().replace(/[^A-Z0-9]+/g, ' ').replace(/\s+/g, ' ').trim();
}

async function sha256Hex(str) {
  const buf = await subtle.digest('SHA-256', new TextEncoder().encode(str));
  return Buffer.from(buf).toString('hex');
}

async function hash20(name) {
  const n = normName(name);
  if (!n) return { name: String(name || ''), normalized: '', hash: '' };
  const full = await sha256Hex(SALT_HASH + n);
  return { name: String(name), normalized: n, hash: full.slice(0, 20) };
}

function b64ToBuf(b64) {
  return Buffer.from(String(b64 || ''), 'base64');
}

async function decryptRecord(entityHash, keyHex, entry) {
  if (!entry || !entry.n || !entry.c) throw new Error('entry_missing_nonce_or_ciphertext');
  const keyBuf = Buffer.from(keyHex, 'hex');
  if (keyBuf.length !== 32) throw new Error('record_key_must_be_32_bytes');
  const key = await subtle.importKey('raw', keyBuf, { name: 'AES-GCM' }, false, ['decrypt']);
  const pt = await subtle.decrypt(
    { name: 'AES-GCM', iv: b64ToBuf(entry.n), additionalData: new TextEncoder().encode(entityHash) },
    key,
    b64ToBuf(entry.c)
  );
  return JSON.parse(Buffer.from(pt).toString('utf8'));
}

function cacheDir(opts) {
  const d = (opts && opts.cache) || process.env.DD_LINTER_CACHE || path.join(os.tmpdir(), 'dd-linter-cache');
  try { fs.mkdirSync(d, { recursive: true }); } catch (_) { /* ignore */ }
  return d;
}

async function fetchShard(prefix, opts) {
  const base = ((opts && opts.shards) || process.env.DD_LINTER_SHARDS || DEFAULT_SHARDS).replace(/\/+$/, '');
  const file = `bucket_${prefix}.json`;
  const dir = cacheDir(opts);
  const local = path.join(dir, file);
  if (fs.existsSync(local)) {
    try {
      const age = Date.now() - fs.statSync(local).mtimeMs;
      if (age < 24 * 3600 * 1000) return JSON.parse(fs.readFileSync(local, 'utf8'));
    } catch (_) { /* refetch */ }
  }
  const res = await fetch(`${base}/${file}`, { headers: { 'user-agent': `dd-risk-desk/${VERSION}` } });
  if (!res.ok) throw new Error(`shard_fetch_failed ${file} HTTP ${res.status}`);
  const txt = await res.text();
  try { fs.writeFileSync(local, txt); } catch (_) { /* cache optional */ }
  return JSON.parse(txt);
}

async function scanNames(names, opts) {
  opts = opts || {};
  const list = Array.isArray(names) ? names : String(names || '').split(/\r?\n/);
  const hashed = [];
  for (const nm of list) {
    if (!String(nm || '').trim()) continue;
    const h = await hash20(nm);
    if (h.hash) hashed.push(h);
  }
  const byPrefix = new Map();
  for (const h of hashed) {
    const p = h.hash.slice(0, 2);
    if (!byPrefix.has(p)) byPrefix.set(p, []);
    byPrefix.get(p).push(h);
  }
  const hits = [];
  for (const [prefix, group] of byPrefix.entries()) {
    let shard;
    try { shard = await fetchShard(prefix, opts); } catch (e) { if (!opts.quiet) console.error('warn:', e.message); continue; }
    const entries = (shard && shard.entries) || {};
    for (const h of group) {
      const e = entries[h.hash];
      if (e) hits.push({ name: h.name, normalized: h.normalized, hash: h.hash, tier: e.r || '', window_days_left: e.w == null ? null : e.w, entry: e });
    }
  }
  hits.sort((a, b) => (a.hash < b.hash ? -1 : a.hash > b.hash ? 1 : 0));
  return { input_count: hashed.length, hits, shards_fetched: byPrefix.size };
}

async function powNonce(batchLockId, zeros) {
  const target = '0'.repeat(zeros == null ? 4 : zeros);
  for (let n = 0; n < 5000000; n++) {
    const h = await sha256Hex(`${batchLockId}:${n}`);
    if (h.startsWith(target)) return n;
  }
  throw new Error('pow_not_found');
}

async function postJson(url, body, headers) {
  const res = await fetch(url, {
    method: 'POST',
    headers: Object.assign({ 'content-type': 'application/json', 'user-agent': `dd-risk-desk/${VERSION}` }, headers || {}),
    body: JSON.stringify(body || {}),
  });
  let j = {};
  try { j = await res.json(); } catch (_) { j = {}; }
  return { status: res.status, ok: res.ok, body: j };
}

async function getJson(url, headers) {
  const res = await fetch(url, { headers: Object.assign({ 'user-agent': `dd-risk-desk/${VERSION}` }, headers || {}) });
  let j = {};
  try { j = await res.json(); } catch (_) { j = {}; }
  return { status: res.status, ok: res.ok, body: j };
}

function batchIdFromHits(hits) {
  const hs = Array.from(new Set(hits.map((h) => h.hash))).sort();
  return sha256Hex(hs.join(',')).then((x) => x.slice(0, 32));
}

async function lockAndReveal(hits, opts) {
  opts = opts || {};
  const api = (opts.api || process.env.DD_LINTER_API || DEFAULT_API).replace(/\/+$/, '');
  const hs = Array.from(new Set(hits.map((h) => h.hash))).sort();
  if (!hs.length) throw new Error('no_hits');
  const batchLockId = (await sha256Hex(hs.join(','))).slice(0, 32);
  const nonce = await powNonce(batchLockId, 4);
  const r = await postJson(`${api}/api/linter/lock-and-reveal-first`, { batch_lock_id: batchLockId, hits: hs, nonce: String(nonce) });
  return { batch_lock_id: batchLockId, nonce, status: r.status, response: r.body };
}

async function claimPaidKeys(batchLockId, opts) {
  opts = opts || {};
  const api = (opts.api || process.env.DD_LINTER_API || DEFAULT_API).replace(/\/+$/, '');
  return getJson(`${api}/api/linter/claim-paid-keys?batch_lock_id=${encodeURIComponent(batchLockId)}`);
}

async function getManifest(opts) {
  const url = (opts && opts.manifest) || process.env.DD_LINTER_MANIFEST || DEFAULT_MANIFEST;
  const r = await getJson(url);
  return r.body;
}

async function scanAndReveal(names, opts) {
  opts = opts || {};
  const sc = await scanNames(names, opts);
  const out = { input_count: sc.input_count, hit_count: sc.hits.length, hits: sc.hits.map((h) => ({ name: h.name, hash: h.hash, tier: h.tier, window_days_left: h.window_days_left })) };
  if (!sc.hits.length) return Object.assign(out, { reveal: null });
  if (opts.reveal === false) return out;
  const lr = await lockAndReveal(sc.hits, opts);
  out.batch_lock_id = lr.batch_lock_id;
  out.lock_status = lr.status;
  const rev = lr.response && lr.response.revealed;
  if (rev && rev.record_key_hex) {
    const firstHit = sc.hits.find((h) => h.hash === rev.entity_hash);
    try {
      const rec = await decryptRecord(rev.entity_hash, rev.record_key_hex, firstHit.entry);
      out.revealed_first = { entity_hash: rev.entity_hash, name: firstHit.name, record_key_hex: rev.record_key_hex, plaintext: rec };
    } catch (e) {
      out.revealed_first = { entity_hash: rev.entity_hash, decrypt_error: String(e.message || e) };
    }
  } else {
    out.revealed_first = null;
  }
  if (lr.response) {
    out.sealed_hashes = lr.response.sealed_hashes || [];
    out.checkout_url = lr.response.checkout_url || '';
    out.claim_url = lr.response.claim_url || '';
  }
  return out;
}

// ---------------------------------------------------------------------------------------------
// MCP stdio JSON-RPC server (newline-delimited JSON; works with Claude Desktop / Cursor / WB)
// ---------------------------------------------------------------------------------------------
function mcpTools() {
  return [
    {
      name: 'screen_supplier_list',
      description: 'Hash a list of supplier/entity names locally, fetch only the matching public shards, and return hit count + risk tier. Optionally reveal the first sealed record (requires PoW; returns one per-record key).',
      inputSchema: {
        type: 'object',
        properties: {
          names: { type: 'array', items: { type: 'string' }, description: 'Supplier / entity legal names' },
          reveal: { type: 'boolean', description: 'If true, lock the batch and reveal the first record (default true)' },
        },
        required: ['names'],
      },
    },
    {
      name: 'claim_paid_keys',
      description: 'After the $149 settlement is confirmed, fetch the remaining per-record keys for a locked batch (returns 402 until paid).',
      inputSchema: { type: 'object', properties: { batch_lock_id: { type: 'string' } }, required: ['batch_lock_id'] },
    },
    {
      name: 'linter_manifest',
      description: 'Return the public linter manifest (hash policy, crypto policy, shard count, endpoints).',
      inputSchema: { type: 'object', properties: {} },
    },
  ];
}

function mcpServer() {
  let buf = '';
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', (chunk) => {
    buf += chunk;
    let idx;
    while ((idx = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, idx).trim();
      buf = buf.slice(idx + 1);
      if (!line) continue;
      let msg;
      try { msg = JSON.parse(line); } catch (_) { continue; }
      handleMcp(msg).catch((e) => {
        if (msg.id !== undefined) process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id: msg.id, error: { code: -32000, message: String(e.message || e) } }) + '\n');
      });
    }
  });
}

async function handleMcp(msg) {
  const id = msg.id;
  const method = msg.method || '';
  const reply = (result) => { if (id !== undefined) process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n'); };
  if (method === 'initialize') {
    return reply({ protocolVersion: '2024-11-05', capabilities: { tools: {} }, serverInfo: { name: 'determinationdata-risk-desk', version: VERSION } });
  }
  if (method === 'notifications/initialized' || method === 'notifications/cancelled') return;
  if (method === 'ping') return reply({});
  if (method === 'tools/list') return reply({ tools: mcpTools() });
  if (method === 'tools/call') {
    const p = msg.params || {};
    const name = p.name;
    const args = p.arguments || {};
    try {
      let data;
      if (name === 'screen_supplier_list') {
        data = await scanAndReveal(args.names || [], { reveal: args.reveal !== false });
      } else if (name === 'claim_paid_keys') {
        const r = await claimPaidKeys(args.batch_lock_id || '');
        data = { status: r.status, body: r.body };
      } else if (name === 'linter_manifest') {
        data = await getManifest();
      } else {
        return reply({ content: [{ type: 'text', text: 'unknown tool: ' + name }], isError: true });
      }
      return reply({ content: [{ type: 'text', text: JSON.stringify(data, null, 2) }] });
    } catch (e) {
      return reply({ content: [{ type: 'text', text: 'error: ' + String(e.message || e) }], isError: true });
    }
  }
  if (id !== undefined) {
    process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, error: { code: -32601, message: 'method not found: ' + method } }) + '\n');
  }
}

// ---------------------------------------------------------------------------------------------
// CLI
// ---------------------------------------------------------------------------------------------
async function cli(argv) {
  const cmd = argv[0] || 'help';
  const flags = {};
  const rest = [];
  for (const a of argv.slice(1)) {
    if (a.startsWith('--')) flags[a.slice(2)] = true; else rest.push(a);
  }
  if (cmd === 'mcp' || flags.mcp) { mcpServer(); return new Promise(() => {}); }
  if (cmd === 'manifest') {
    console.log(JSON.stringify(await getManifest(), null, 2));
    return 0;
  }
  if (cmd === 'scan') {
    const file = rest[0];
    if (!file) { console.error('usage: determinationdata-risk-desk scan companies.txt [--reveal] [--json]'); return 2; }
    const names = fs.readFileSync(file, 'utf8').split(/\r?\n/);
    const res = await scanAndReveal(names, { reveal: flags.reveal !== false });
    if (flags.json) { console.log(JSON.stringify(res, null, 2)); return 0; }
    console.log(`determinationdata-risk-desk v${VERSION}`);
    console.log(`input entities: ${res.input_count} | hits: ${res.hit_count}`);
    for (const h of res.hits.slice(0, 50)) console.log(`  HIT ${h.hash} tier=${h.tier} window=${h.window_days_left}d  ${h.name}`);
    if (res.revealed_first) {
      console.log(`\nrevealed first record (key ${res.revealed_first.record_key_hex.slice(0, 8)}...):`);
      console.log(JSON.stringify(res.revealed_first.plaintext, null, 2));
      console.log(`\nremaining ${res.sealed_hashes ? res.sealed_hashes.length : 0} records sealed. Unlock all for $149:`);
      console.log('  ' + (res.checkout_url || 'https://determinationdata.com/checkout/mor?sku=DD-LINTER-149'));
      console.log('  after payment: npx determinationdata-risk-desk claim ' + (res.batch_lock_id || ''));
    }
    return 0;
  }
  if (cmd === 'claim') {
    const bid = rest[0];
    if (!bid) { console.error('usage: determinationdata-risk-desk claim <batch_lock_id>'); return 2; }
    const r = await claimPaidKeys(bid);
    console.log(JSON.stringify({ status: r.status, body: r.body }, null, 2));
    return r.ok ? 0 : 1;
  }
  console.log(`determinationdata-risk-desk v${VERSION}
Commands:
  scan <companies.txt> [--reveal] [--json]   local hash -> shard match -> PoW -> reveal first record -> decrypt
  claim <batch_lock_id>                      fetch remaining per-record keys after $149 settlement
  manifest                                   print public linter manifest
  mcp                                        run stdio JSON-RPC MCP server
Env: DD_LINTER_API, DD_LINTER_SHARDS, DD_LINTER_MANIFEST, DD_LINTER_CACHE`);
  return 0;
}

module.exports = {
  VERSION, normName, hash20, decryptRecord, fetchShard, scanNames, scanAndReveal,
  powNonce, batchIdFromHits, lockAndReveal, claimPaidKeys, getManifest,
};

if (require.main === module) {
  cli(process.argv.slice(2)).then((rc) => process.exit(rc || 0)).catch((e) => { console.error('fatal:', e && e.stack || e); process.exit(1); });
}

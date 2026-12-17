'use strict';
/* Smoke test: exercises the network-free parser plus one live lookup.
   Run with: node test/smoke.js */

const assert = require('assert');
const client = require('../src/client');

const csv = '\uFEFFnorm_name,state,zip5,ein_masked,late_amt_usd,risk_light,naics2,state_pct,osha_search,usaspending_search\r\n'
  + 'LEVAIN BAKERY,"NEW YORK",10001,,18882,RED_MULTI_HOP,72,91.2,https://a,https://b\r\n'
  + 'ACME,NY,10002,x,0,GREEN,44,10,https://c,https://d\r\n';

const rows = client.parseCsv(csv);
assert.strictEqual(rows.length, 2, 'two data rows');
assert.strictEqual(rows[0].norm_name, 'LEVAIN BAKERY');
assert.strictEqual(rows[0].state, 'NEW YORK', 'quoted field parsed');
assert.strictEqual(rows[1].late_amt_usd, '0');
assert.strictEqual(typeof client.applyCorporateTrial, 'function', 'trial helper exported');
assert.strictEqual(typeof client.unlockEvidence, 'function', 'idempotent unlock helper exported');
assert.ok(client.PIT_SAMPLE_URL.endsWith('/samples/strata_pit_panel_sample.parquet'));
const pit = client.pitPanelInfo();
assert.strictEqual(pit.parents, 237, 'PIT panel info');

(async () => {
  const info = await client.sampleInfo();
  assert.ok(info.rows > 0, 'sample has rows');
  assert.strictEqual(info.register_size, 57013);
  const hit = await client.lookupEntity('levain');
  assert.ok(Array.isArray(hit), 'lookup returns array');
  process.stdout.write(`smoke OK — sample rows=${info.rows} register=${info.register_size} lookup(levain)=${hit.length}\n`);
})().catch((err) => {
  process.stderr.write(`smoke FAIL — ${err && err.message ? err.message : err}\n`);
  process.exit(1);
});

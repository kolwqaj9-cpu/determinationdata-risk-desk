#!/usr/bin/env node
'use strict';
/**
 * risk-desk — zero-key CLI for the Determination Data public extract.
 *
 *   risk-desk lookup "levain" [--state NY] [--limit 10]
 *   risk-desk state TX [--limit 25]
 *   risk-desk info
 *   risk-desk trial --email you@firm.com [--company Firm] [--tier API_PACK]
 *   risk-desk pit-sample
 *   risk-desk --export-cfo-link --ein 12-3456789 [--post]
 *   risk-desk --fy26-1099-close --in vendors.csv [--out-dir ddr_cfo]
 *   risk-desk mcp          # MCP stdio server
 */

const client = require('../src/client');
const cfo = require('../src/cfo');
const mcp = require('../src/mcp_server');

function usage() {
  process.stderr.write(
    [
      'risk-desk — Determination Data public extract (zero key)',
      '',
      '  risk-desk lookup "<name>" [--state ST] [--limit N]',
      '  risk-desk state <ST> [--limit N]',
      '  risk-desk info',
      '  risk-desk trial --email you@firm.com [--company Firm] [--tier API_PACK]',
      '  risk-desk pit-sample',
      '  risk-desk --export-cfo-link --ein 12-3456789 [--post] [--json]',
      '  risk-desk --fy26-1099-close --in vendors.csv [--ein-column ein] [--out-dir ddr_cfo]',
      '  risk-desk mcp',
      '',
      `Data:   ${client.SAMPLE_URL}`,
      `Method: ${client.METHOD_URL}`,
      'Not a consumer report. Business-to-business use only.',
      '',
    ].join('\n'),
  );
}

function flag(argv, name, fallback) {
  const i = argv.indexOf(`--${name}`);
  if (i === -1 || i + 1 >= argv.length) return fallback;
  return argv[i + 1];
}

const has = (argv, name) => argv.includes(`--${name}`);
const money = (a) => a === '--export-cfo-link' || a === '--fy26-1099-close';

async function main() {
  const argv = process.argv.slice(2);
  const cmd = argv[0];

  if (!cmd || cmd === '-h' || cmd === '--help') {
    usage();
    process.exit(cmd ? 0 : 1);
  }

  if (cmd === '--version') {
    process.stdout.write(`${client.VERSION}\n`);
    return;
  }

  if (money(argv)) {
    const out = has(argv, 'export-cfo-link')
      ? await cfo.exportCfoLink({
          ein: flag(argv, 'ein', null),
          post: has(argv, 'post'),
          json: has(argv, 'json'),
        })
      : await cfo.fy26Close({
          infile: flag(argv, 'in', null),
          einColumn: flag(argv, 'ein-column', 'ein'),
          outDir: flag(argv, 'out-dir', 'ddr_cfo'),
          json: has(argv, 'json'),
        });
    process.stdout.write(`${out}\n`);
    return;
  }

  if (cmd === 'mcp') {
    mcp.main();
    return;
  }

  if (cmd === 'info') {
    const info = await client.sampleInfo();
    process.stdout.write(`${JSON.stringify(info, null, 2)}\n`);
    return;
  }

  if (cmd === 'trial') {
    const email = flag(argv, 'email', null);
    if (!email) {
      usage();
      process.exit(1);
    }
    const res = await client.applyCorporateTrial(email, flag(argv, 'company', ''), flag(argv, 'tier', 'API_PACK'), flag(argv, 'ref', 'sdk_cli'));
    process.stdout.write(`${JSON.stringify(res, null, 2)}\n`);
    return;
  }

  if (cmd === 'pit-sample') {
    process.stdout.write(`${JSON.stringify(client.pitPanelInfo(), null, 2)}\n`);
    return;
  }

  if (cmd === 'lookup') {
    const name = argv[1];
    if (!name) {
      usage();
      process.exit(1);
    }
    const rows = await client.lookupEntity(name, flag(argv, 'state', null), Number(flag(argv, 'limit', 20)));
    process.stdout.write(`${JSON.stringify(rows, null, 2)}\n`);
    if (!rows.length) {
      process.stderr.write(`No match in the 1,000-row sample. Full sample: ${client.SAMPLE_URL}\n`);
    }
    return;
  }

  if (cmd === 'state') {
    const st = argv[1];
    if (!st) {
      usage();
      process.exit(1);
    }
    const rows = await client.entitiesByState(st, Number(flag(argv, 'limit', 25)));
    process.stdout.write(`${JSON.stringify(rows, null, 2)}\n`);
    return;
  }

  usage();
  process.exit(1);
}

main().catch((err) => {
  process.stderr.write(`risk-desk: ${err && err.message ? err.message : err}\n`);
  process.exit(1);
});

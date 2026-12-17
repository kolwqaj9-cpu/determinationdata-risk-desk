'use strict';
/**
 * Minimal MCP stdio server for the Determination Data public extract.
 *
 * Transport: newline-delimited JSON-RPC 2.0 on stdin/stdout. Zero dependencies,
 * zero credentials: read-only sample tools plus the V2.0 tollbooth tools (blind_probe,
 * unlock_statutory_evidence, apply_corporate_trial, pit_panel_sample).
 */

const client = require('./client');

const PROTOCOL_VERSION = '2024-11-05';
const SERVER_INFO = { name: 'determinationdata-risk-desk', version: client.VERSION };

const TOOLS = [
  {
    name: 'lookup_entity',
    description:
      'Look up U.S. organisations in the Determination Data late-remittance register by legal ' +
      'name. Returns outstanding Form 5500 Schedule H late participant remittance, the ' +
      'cross-registry risk indicator, within-state percentile, and pre-built OSHA / USAspending ' +
      'verification links. Covers the free 1,000-row public sample, not the full register.',
    inputSchema: {
      type: 'object',
      properties: {
        name: { type: 'string', description: 'Legal name or fragment, case-insensitive.' },
        state: { type: 'string', description: 'Optional two-letter state filter, e.g. NY.' },
        limit: {
          type: 'integer',
          minimum: 1,
          maximum: 50,
          description: 'Max rows, default 20.',
        },
      },
      required: ['name'],
    },
  },
  {
    name: 'entities_by_state',
    description:
      'List the largest outstanding late-remittance filers in one U.S. jurisdiction from the ' +
      'public sample.',
    inputSchema: {
      type: 'object',
      properties: {
        state: { type: 'string', description: 'Two-letter state code, e.g. TX.' },
        limit: {
          type: 'integer',
          minimum: 1,
          maximum: 50,
          description: 'Max rows, default 25.',
        },
      },
      required: ['state'],
    },
  },
  {
    name: 'sample_info',
    description:
      'Describe the dataset: row count, columns, snapshot date and compliance position of the ' +
      'public extract.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'apply_corporate_trial',
    description:
      'Apply for the self-serve corporate trial: 3 unlock units (st_live_ token, 14 days) plus a signed ' +
      'proforma invoice, for corporate / fund / law-firm work e-mail domains only (one per registrable ' +
      'domain per 30 days). Fully asynchronous; no call is scheduled.',
    inputSchema: {
      type: 'object',
      properties: {
        email: { type: 'string', description: 'Work e-mail address (corporate domain).' },
        company: { type: 'string', description: 'Organisation name (optional).' },
        tier: { type: 'string', description: 'Tier of interest (default API_PACK).' },
        ref: { type: 'string', description: 'Optional attribution ref code, e.g. sdk_npm.' },
      },
      required: ['email'],
    },
  },
  {
    name: 'pit_panel_sample',
    description:
      'Describe the public 5-year point-in-time (PIT) panel Parquet sample: HTTPS URL, 13 columns, ' +
      '2,697 rows, and the ready-to-run remote DuckDB query example.',
    inputSchema: { type: 'object', properties: {} },
  },
];

const COMPLIANCE_NOTE =
  'Source: Determination Data (Strata Data LLC), public sample tier. Not a consumer report; ' +
  'business-to-business use only; no FCRA-regulated data; entity-level records, no PII. ' +
  `Sample: ${client.SAMPLE_URL} - Method: ${client.METHOD_URL}`;

function asText(payload) {
  const body = typeof payload === 'string' ? payload : JSON.stringify(payload, null, 2);
  return { content: [{ type: 'text', text: body }] };
}

async function callTool(name, args) {
  const a = args || {};
  if (name === 'lookup_entity') {
    const rows = await client.lookupEntity(a.name || '', a.state, Number(a.limit || 20));
    if (!rows.length) {
      return asText(
        `No match for "${a.name || ''}" in the 1,000-row public sample. The sample is drawn by a ` +
          'stable hash, so absence here does not mean absence from the 57,013-entity register. ' +
          `Check the full sample at ${client.SAMPLE_URL}.`,
      );
    }
    return asText({ matches: rows.length, rows, notice: COMPLIANCE_NOTE });
  }
  if (name === 'entities_by_state') {
    const rows = await client.entitiesByState(a.state || '', Number(a.limit || 25));
    if (!rows.length) return asText(`No sample rows for state "${a.state || ''}".`);
    return asText({ state: a.state, rows: rows.length, entities: rows, notice: COMPLIANCE_NOTE });
  }
  if (name === 'sample_info') {
    return asText(await client.sampleInfo());
  }
  if (name === 'apply_corporate_trial') {
    return asText(await client.applyCorporateTrial(a.email || '', a.company || '', a.tier || 'API_PACK', a.ref || 'sdk_mcp'));
  }
  if (name === 'pit_panel_sample') {
    return asText(client.pitPanelInfo());
  }
  throw new Error(`Unknown tool: ${name}`);
}

async function handle(req) {
  const id = req.id;
  const isNotification = id === undefined || id === null;
  const method = req.method;
  const params = req.params || {};
  try {
    if (method === 'initialize') {
      return {
        protocolVersion: params.protocolVersion || PROTOCOL_VERSION,
        capabilities: { tools: { listChanged: false } },
        serverInfo: SERVER_INFO,
      };
    }
    if (method === 'notifications/initialized' || method === 'notifications/cancelled') return null;
    if (method === 'ping') return {};
    if (method === 'tools/list') return { tools: TOOLS };
    if (method === 'tools/call') return await callTool(params.name || '', params.arguments || {});
    if (isNotification) return null;
    return { __error: { code: -32601, message: `Method not found: ${method}` } };
  } catch (err) {
    if (isNotification) return null;
    return { __error: { code: -32603, message: String(err && err.message ? err.message : err) } };
  }
}

function send(msg) {
  process.stdout.write(`${JSON.stringify(msg)}\n`);
}

function main() {
  process.stderr.write('determinationdata-risk-desk MCP server ready on stdio\n');
  let buffer = '';
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', (chunk) => {
    buffer += chunk;
    let idx = buffer.indexOf('\n');
    while (idx !== -1) {
      const line = buffer.slice(0, idx).trim();
      buffer = buffer.slice(idx + 1);
      idx = buffer.indexOf('\n');
      if (!line) continue;
      let req;
      try {
        req = JSON.parse(line);
      } catch (e) {
        send({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } });
        continue;
      }
      handle(req).then((out) => {
        if (out === null || req.id === undefined || req.id === null) return;
        if (out.__error) {
          send({ jsonrpc: '2.0', id: req.id, error: out.__error });
        } else {
          send({ jsonrpc: '2.0', id: req.id, result: out });
        }
      });
    }
  });
}

module.exports = { main, TOOLS, callTool, handle, PROTOCOL_VERSION, SERVER_INFO };

if (require.main === module) {
  main();
}

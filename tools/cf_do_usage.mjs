// read-only: Durable Object and Worker usage a day from Cloudflare's GraphQL analytics, with the local Wrangler login (never printed)
import { readFileSync } from 'node:fs';
const tok = (readFileSync(process.argv[2], 'utf8').match(/oauth_token\s*=\s*"([^"]+)"/) || [])[1]; if (!tok) { console.log('no token'); process.exit(1); }
const from = process.argv[3], to = process.argv[4];
const gq = async (query, variables) => { const r = await fetch('https://api.cloudflare.com/client/v4/graphql', { method: 'POST', headers: { Authorization: 'Bearer ' + tok, 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables }) }); return r.json(); };
const acc = process.env.CF_ACC; if (!acc) { console.log('no account id'); process.exit(1); }
const parts = {
  inv: 'durableObjectsInvocationsAdaptiveGroups(limit:200,filter:{date_geq:$f,date_leq:$t}){sum{requests errors}dimensions{date scriptName}}',
  per: 'durableObjectsPeriodicGroups(limit:200,filter:{date_geq:$f,date_leq:$t}){sum{activeTime cpuTime duration inboundWebsocketMsgCount outboundWebsocketMsgCount rowsRead rowsWritten subrequests}dimensions{date}}',
  sto: 'durableObjectsSqlStorageGroups(limit:200,filter:{date_geq:$f,date_leq:$t}){max{storedBytes}dimensions{date}}',
  wrk: 'workersInvocationsAdaptive(limit:200,filter:{date_geq:$f,date_leq:$t}){sum{requests subrequests errors}dimensions{date scriptName}}',
};
for (const [k, q] of Object.entries(parts)) {
  const r = await gq('query($a:String!,$f:Date!,$t:Date!){viewer{accounts(filter:{accountTag:$a}){' + q + '}}}', { a: acc, f: from, t: to });
  if (r.errors) { console.log(k, 'ERR', r.errors.map((e) => e.message).join(' | ')); continue; }
  const rows = Object.values(r.data.viewer.accounts[0])[0].map((x) => ({ ...x.dimensions, ...x.sum, ...x.max })).sort((p, q) => (p.date + (p.scriptName || '')).localeCompare(q.date + (q.scriptName || '')));
  console.log(k); for (const x of rows) console.log(' ', JSON.stringify(x));
}

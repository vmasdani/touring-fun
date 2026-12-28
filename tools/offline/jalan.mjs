// The roads without a browser, in a few seconds:
//   node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs            one row per area, the same as tools/cek_jalan.js
//   node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs bali       also the details of one region, and data for tools/offline/peta.py in .work/offline/bali/
// A missing side road prints 'no room for the road' above the table. Run from the main folder of the project.
import fs from 'node:fs';
const T = await import('../../jalan-desa/src/gunung/terrain.js'), id = process.argv[2], out = {};
const row = (b, n) => { let h = 0, g = 0, lo = 1e9; for (let i = b; i < b + n; i++) { h = (Math.imul(h, 31) + Math.round(T.X[i] * 50) * 7 + Math.round(T.Z[i] * 50) * 3 + Math.round(T.Y[i] * 50)) | 0; const j = i + 1 < b + n ? i + 1 : b; g = Math.max(g, Math.abs(T.Y[j] - T.Y[i]) / T.DS); lo = Math.min(lo, T.Y[i]); } return { hash: h, n, km: +((n * T.DS) / 1000).toFixed(2), grade: +g.toFixed(3), low: +lo.toFixed(1) }; };
out.puncak = row(0, T.M); for (const s of T.SITES) out[s.id] = row(s.b, s.n);
for (const L of T.SPURS) (out[L.id].links ||= []).push(L.to + (L.port || L.via ? ' (' + (L.port || L.via) + ')' : ''));
if (!id) { console.log('js: ' + JSON.stringify(out)); process.exit(0); }
for (const k in out) console.log(k.padEnd(11), JSON.stringify(out[k]));
const st = T.SITES.find((s) => s.id === id); if (!st || st.kind !== 'road') { console.log('no road region', id); process.exit(1); }
T.prepare(st); const N = T.SGRID.N, G = T.SGRID.G, en = (i) => [st.cx - T.X[i], T.Z[i] - st.cz], R = [];
let cut = 0, fill = 0, near = 1e9, at = null, bend = 0; const deep = new Set();
for (let i = st.b; i < st.b + st.n; i++) { const [e, n] = en(i), l = st.land(e, n), k = i - st.b; R.push([+e.toFixed(1), +n.toFixed(1), +T.Y[i].toFixed(2), +T.K[i].toFixed(4), T.ZN[i], +T.W[i].toFixed(2), +l.toFixed(1)]); cut = Math.max(cut, l - T.Y[i]); fill = Math.max(fill, T.Y[i] - l); bend = Math.max(bend, Math.abs(T.K[i])); if (Math.abs(l - T.Y[i]) > 9) deep.add(Math.floor(k / 50) * 50); }
for (let i = 0; i < st.n; i += 2) for (let j = i + 40; j < st.n; j += 2) { if (st.n - (j - i) < 40) continue; const d = Math.hypot(R[i][0] - R[j][0], R[i][1] - R[j][1]); if (d < near) { near = d; at = [i, j]; } }
console.log(`\n${id}: ${(st.n * T.DS).toFixed(0)} m, height ${Math.min(...R.map((r) => r[2])).toFixed(1)} to ${Math.max(...R.map((r) => r[2])).toFixed(1)}, tightest radius ${(1 / bend).toFixed(0)} m, deepest cut ${cut.toFixed(1)} m, highest fill ${fill.toFixed(1)} m`);
console.log(`closest two parts of the road: ${near.toFixed(0)} m at samples ${at} (under about 26 m they touch)`); if (deep.size) console.log('cut or fill over 9 m near samples', [...deep].join(' '));
const places = T.PLACES.filter((p) => p.site === st).map((p) => [p.id, +(st.cx - (p.free ? p.free[0] : p.x)).toFixed(0), +((p.free ? p.free[1] : p.z) - st.cz).toFixed(0), p.r, +p.y.toFixed(1), p.i - st.b]);
const spurs = st.spurs.map((L) => ({ to: L.to, port: L.port || null, a: [st.cx - L.ax, L.az - st.cz], u: [-L.ux, L.uz], y: [L.y0, L.y1], i: L.i - st.b }));
for (const p of places) console.log('place', p[0].padEnd(12), 'e', p[1], 'n', p[2], 'y', p[4], 'sample', p[5]); for (const s of spurs) console.log('link ', s.to.padEnd(12), s.port || 'tunnel', 'e', s.a[0].toFixed(0), 'n', s.a[1].toFixed(0), 'sample', s.i);
const dir = new URL(`../../.work/offline/${id}/`, import.meta.url); fs.mkdirSync(dir, { recursive: true });
const grid = (f) => { const A = new Float32Array(N * N); for (let b = 0; b < N; b++) for (let a = 0; a < N; a++) { const x = a * G + st.x0, z = b * G + st.z0; A[b * N + a] = f(st.cx - x, z - st.cz) || 0; } return A; }, save = (n, A) => fs.writeFileSync(new URL(n + '.f32', dir), Buffer.from(A.buffer));
save('ht', st.HT); for (const k of ['hutan', 'sabana', 'rice', 'tea', 'farm', 'wall', 'ash', 'bald']) if (st[k]) save(k, grid((e, n) => st[k](e, n)));
fs.writeFileSync(new URL('road.json', dir), JSON.stringify({ id, N, G, DS: T.DS, R, spurs, places, spots: st.spots.map((p) => [p.text || p.kind, st.cx - p.x, p.z - st.cz, p.pad || 0]), towns: st.towns }));
console.log('data for peta.py in .work/offline/' + id);

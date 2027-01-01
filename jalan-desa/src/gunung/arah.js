// The route guide of the career mode: the way from the rider to a point, as a line for the small and the large map, with the metres still to go and whether the rider faces the wrong way.
// Inside a region the road is one loop, so the way is its shorter arc, with the side road to a tunnel or harbour at one end or both. The main map has a graph: the main road, the streets of Jakarta (kota.js), the streets of PIK (pantai.js) and the two short cuts (LINKS). Between areas it is the shortest path over the side roads (SPURS).
// A line is worked out when the target or the area changes or the rider has left it, never per picture; Arah.detak() (four times a second) only moves the start of the line along. Raised ways and underpasses of Jakarta (simpang.js) are not in the graph: the guide stays on the streets below.
import { X, Z, DS, M, SITES, SPURS, LINKS, TUN, TLEN, siteAt, spurAt, spurTo, nearestAny } from './terrain.js';
import { ST, AT, nodeAt } from './kota.js';
import { RUAS } from './pantai.js';
const hyp = Math.hypot, FERI = 3000, LORONG = 60; // metres that a ferry and a tunnel count for when ways are compared, so that two ferries are not taken where one will do

// ---------- the graph of the main map ---------- built at the first question: points about 15 m apart
const JARANG = 6; let graf = null; // JARANG: every so many samples of the main road
function bangun() {
  const P = [], E = [], titik = (x, z) => { P.push([x, z]); E.push([]); return P.length - 1; }, sambung = (a, b, k = 1) => { const d = hyp(P[a][0] - P[b][0], P[a][1] - P[b][1]) * k; E[a].push([b, d]); E[b].push([a, d]); }, dekat = (x, z, n = P.length, no) => { let b = 1e12, k = 0; for (let i = 0; i < n; i++) { const q = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (q < b && !(no && no(i))) { b = q; k = i; } } return k; };
  const n0 = Math.floor(M / JARANG), utama = (i) => Math.round(i / JARANG) % n0; for (let q = 0; q < n0; q++) titik(X[q * JARANG], Z[q * JARANG]); for (let q = 0; q < n0; q++) sambung(q, (q + 1) % n0);
  for (const L of LINKS) sambung(utama(L.i), utama(L.j)); const N = AT.map((L, n) => { if (!L.length) return -1; const [x, z] = nodeAt(n), q = nearestAny(x, z); return q.dist < 8 ? utama(q.i) : titik(x, z); });
  for (const e of ST) { if (e.main) continue; const k = e.cls === 2 ? 1.25 : 1; /* rather a street than an alley */ let a = N[e.a]; for (let i = 1; i < e.p.length; i++) { const [x0, z0] = e.p[i - 1], [x1, z1] = e.p[i], m = Math.ceil(hyp(x1 - x0, z1 - z0) / 18); for (let j = 1; j <= m; j++) { const b = i === e.p.length - 1 && j === m ? N[e.b] : titik(x0 + ((x1 - x0) * j) / m, z0 + ((z1 - z0) * j) / m); if (b !== a) sambung(a, b, k); a = b; } } }
  const R = RUAS.map((r) => { const a = P.length; for (let i = 0; i < r.n; i += 7) titik(r.x[i], r.z[i]); if (!r.closed && (r.n - 1) % 7) titik(r.x[r.n - 1], r.z[r.n - 1]); const b = P.length - 1; for (let i = a; i < b; i++) sambung(i, i + 1); if (r.closed) sambung(b, a); return [r, a, b]; }); for (const [r, a, b] of R) if (!r.closed) for (const q of [a, b]) { const k = dekat(...P[q], P.length, (i) => i >= a && i <= b); if (hyp(P[k][0] - P[q][0], P[k][1] - P[q][1]) < 40) sambung(q, k); }
  return { P, E, dekat, pohon: new Map() };
}
const G = () => (graf ||= bangun());
// shortest ways from every point of the graph to point a: { d: metres, p: the next point on the way }; the newest twelve are kept
function pohon(a) {
  const g = G(); let T = g.pohon.get(a); if (T) { g.pohon.delete(a); g.pohon.set(a, T); return T; } const n = g.P.length, d = new Float32Array(n).fill(1e9), p = new Int32Array(n).fill(-1), H = [[0, a]]; d[a] = 0;
  while (H.length) { const [q, i] = H[0], z = H.pop(); if (H.length) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[c][0] >= z[0]) break; H[k] = H[c]; k = c; } H[k] = z; } if (q > d[i] + 0.01) continue; for (const [j, w] of g.E[i]) if (q + w < d[j] - 0.01) { d[j] = q + w; p[j] = i; let k = H.length; const e = [d[j], j]; H.push(e); while (k) { const u = (k - 1) >> 1; if (H[u][0] <= e[0]) break; H[k] = H[u]; k = u; } H[k] = e; } }
  T = { d, p }; g.pohon.set(a, T); if (g.pohon.size > 12) g.pohon.delete(g.pohon.keys().next().value); return T;
}

// ---------- ways inside one area ---------- a place is { x, z }; in(L) is where side road L leaves the main road
const pangkal = (L) => ({ x: L.ax, z: L.az }), ruasSamping = (st, q) => { const k = spurAt(st, q.x, q.z); return k && !k.L.ruas && k.t > 14 && k.d < 12 ? k.L : null; }; // on a side road: its junction comes first
function dalam(st, a, b) { // metres by road
  if (!st) { const g = G(), A = g.dekat(a.x, a.z), B = g.dekat(b.x, b.z), q = pohon(A).d[B] + Math.max(0, hyp(b.x - g.P[B][0], b.z - g.P[B][1]) - 8); return q; /* the tree of a: whoever asks for many b needs one search */ } const n = st.n, d = Math.abs(nearestAny(a.x, a.z).i - nearestAny(b.x, b.z).i); return Math.min(d, n - d) * DS;
}
function garis(st, a, b) { // the line from a to b
  const P = []; let s = a, e = b; const la = ruasSamping(st, a), lb = b.L || ruasSamping(st, b); if (la && la !== lb) { P.push([a.x, a.z]); s = pangkal(la); } if (la && la === lb) return [[a.x, a.z], [b.x, b.z]]; if (lb) e = pangkal(lb);
  if (!st) { const g = G(), B = g.dekat(e.x, e.z), T = pohon(B); let i = g.dekat(s.x, s.z), k = 0; while (i >= 0 && k++ < 5000) { P.push(g.P[i]); i = T.p[i]; } } else { const { b: b0, n } = st, i = nearestAny(s.x, s.z).i - b0, j = nearestAny(e.x, e.z).i - b0; let m = (((j - i) % n) + n) % n, r = 1; if (m > n / 2) { m = n - m; r = -1; } for (let q = 0; q < m; q += 4) { const k = b0 + ((((i + r * q) % n) + n) % n); P.push([X[k], Z[k]]); } P.push([X[b0 + j], Z[b0 + j]]); }
  if (lb) { const t = b.L ? TUN + (b.L.port ? 15 : TLEN * 0.4) : 0; P.push([lb.ax, lb.az], b.L ? [lb.ax + lb.ux * t, lb.az + lb.uz * t] : [b.x, b.z]); } return P;
}

// ---------- ways over several areas ----------
const lintas = SPURS.filter((L) => L.st?.kind !== 'track' && SITES.find((s) => s.id === L.to)?.kind !== 'track'), idDi = (q) => siteAt(q.x, q.z)?.id || 'puncak', situs = (id) => SITES.find((s) => s.id === id) || null, kembar = (L) => spurTo(L.to, L.id, L.via), jarakS = new Map();
const antarSamping = (a, b) => { const k = lintas.indexOf(a) + ',' + lintas.indexOf(b); if (!jarakS.has(k)) jarakS.set(k, dalam(a.st, pangkal(a), pangkal(b))); return jarakS.get(k); };
// { m: metres, lewat: [the side roads to ride into, in order] } from a to b
export function rute(a, b) {
  const ia = idDi(a), ib = idDi(b); if (ia === ib) return { m: dalam(situs(ia), a, b), lewat: [] }; const sa = situs(ia), sb = situs(ib), D = new Map(), dari = new Map(), sisa = new Set(lintas); for (const L of lintas) D.set(L, L.id === ia ? dalam(sa, a, pangkal(L)) : 1e9);
  let m = 1e9, akhir = null; while (sisa.size) { let L = null; for (const q of sisa) if (!L || D.get(q) < D.get(L)) L = q; sisa.delete(L); const d = D.get(L); if (d >= m || d > 1e8) break; const K = kembar(L); if (!K) continue; const e = d + 2 * TUN + (L.port ? FERI : LORONG); if (K.id === ib) { const f = e + dalam(sb, pangkal(K), b); if (f < m) { m = f; akhir = L; } } for (const q of sisa) if (q.id === K.id && q !== K) { const f = e + antarSamping(K, q); if (f < D.get(q)) { D.set(q, f); dari.set(q, L); } } }
  const lewat = []; for (let L = akhir; L; L = dari.get(L)) lewat.unshift(L); for (const L of lewat) m -= L.port ? FERI : LORONG; return { m, lewat };
}

export const tetangga = (id) => [...new Set(lintas.filter((L) => L.id === id).map((L) => L.to))]; // the areas next to an area
export const BIRU = '#2f8dff', WARNA = { 1: '#ffb41f', 2: '#ff4a2e' }; // the line of a job; of a guide to petrol or food by the colour of the gauge
export class Arah {
  constructor(P) { this.P = P; this.t = null; this.nol(); this.kali = 0; }
  nol() { this.G = null; this.p = 0; this.sisa = Infinity; this.balik = false; this.lewat = []; this.mini = this.besar = null; this.lama = 0; this.lain = new Map(); }
  tuju(t, warna = BIRU) { this.warna = warna; if (t === this.t || (t && this.t && t.x === this.t.x && t.z === this.t.z)) return; this.t = t ? { x: t.x, z: t.z } : null; this.hitung(); } // where to; null: nowhere
  hitung() {
    this.nol(); const P = this.P, t = this.t; if (!t) return; const st = siteAt(P.x, P.z); this.di = st?.id || 'puncak'; if (st?.kind === 'track') return; this.kali++; const R = rute(P, t); if (R.m > 1e8) return; this.lewat = R.lewat; const L = R.lewat[0], g = garis(st, P, L ? { ...pangkal(L), L } : t), c = [0]; for (let i = 1; i < g.length; i++) c.push(c[i - 1] + hyp(g[i][0] - g[i - 1][0], g[i][1] - g[i - 1][1]));
    this.G = g; this.c = c; const e = g.at(-1); this.ujung = L ? { x: L.ax + L.ux * TUN, z: L.az + L.uz * TUN } : t; this.putus = L ? 0 : Math.max(0, hyp(e[0] - t.x, e[1] - t.z)); let luar = 0; if (L) { let K = kembar(L); for (let i = 1; i < R.lewat.length; i++) { luar += antarSamping(K, R.lewat[i]) + 2 * TUN; K = kembar(R.lewat[i]); } luar += dalam(situs(idDi(t)), pangkal(K), t) + TUN; } this.luar = luar; this.maju(true); this.cek();
  }
  maju(baru) { // the start of the line follows the rider: the nearest point a little before or after the last one
    const { G: g, P, p } = this; let b = 1e9, k = p; for (let i = Math.max(0, p - 2), n = Math.min(g.length, p + 14); i < n; i++) { const d = hyp(g[i][0] - P.x, g[i][1] - P.z); if (d < b) { b = d; k = i; } } this.dari = b; if (k === p && !baru) return; this.p = k; this.sisa = this.c.at(-1) - this.c[k] + this.putus + this.luar; this.mini = this.besar = null;
  }
  cek() { const { G: g, P, p } = this, a = g[p], b = g[Math.min(g.length - 1, p + 3)], l = hyp(b[0] - a[0], b[1] - a[1]), q = l > 3 ? ((b[0] - a[0]) * Math.sin(P.yaw) + (b[1] - a[1]) * Math.cos(P.yaw)) / l : 1; this.balik = this.sisa > 50 && q < (this.balik ? -0.1 : -0.35); } // against the line: turn round
  detak(dt) {
    if (!this.t) return; const P = this.P, id = siteAt(P.x, P.z)?.id || 'puncak'; if (id !== this.di) return this.hitung(); if (!this.G) return; this.maju(); this.cek(); if (this.dari > 45) { if ((this.lama += dt) > 0.8) { this.hitung(); this.lama = -1; } } else this.lama = Math.min(0, this.lama + dt);
  }
  jalur(g, i0, batas) { const q = new Path2D(); let s = 0; for (let i = i0; i < g.length; i++) { if (i > i0 && (s += hyp(g[i][0] - g[i - 1][0], g[i][1] - g[i - 1][1])) > batas) break; q.lineTo(-g[i][0], -g[i][1]); } return q; }
  gores(g, q, w, e, t) { g.lineCap = g.lineJoin = 'round'; g.strokeStyle = this.warna; g.lineWidth = w; g.stroke(q); if (e && hyp(e[0] - t.x, e[1] - t.z) > 14) { g.setLineDash([w, w * 1.8]); g.beginPath(); g.moveTo(-e[0], -e[1]); g.lineTo(-t.x, -t.z); g.stroke(); g.setLineDash([]); } } // e, t: a dashed line for the last part away from the road
  // small map, in the units of karier.petaKecil; lies under the dots and the rider
  petaKecil(g, k, a, cx, cy, S, R) { if (!this.G) return; const P = this.P; this.mini ||= this.jalur(this.G, this.p, 620); g.save(); g.beginPath(); g.arc(S / 2, S / 2, R, 0, 7); g.clip(); g.translate(cx, cy); g.rotate(a); g.scale(k, k); g.translate(P.x, P.z); this.gores(g, this.mini, 10, this.lewat.length ? null : this.G.at(-1), this.t); g.restore(); }
  // large map of the area st: the rest of the way in the rider's own area, and the whole stretch in an area that is still to come
  petaBesar(g, st, sx, sy, k) {
    if (!this.G) return; const id = st?.id || 'puncak'; let q = null, e = null; if (id === this.di) { q = this.besar ||= this.jalur(this.G, this.p, 1e9); e = this.lewat.length ? null : this.G.at(-1); } else { if (!this.lain.has(id)) { const i = this.lewat.findIndex((L) => L.to === id), K = i < 0 ? null : kembar(this.lewat[i]), L = this.lewat[i + 1], G = K && garis(st, pangkal(K), L ? { ...pangkal(L), L } : this.t); this.lain.set(id, G ? { q: this.jalur([[K.ax + K.ux * TUN, K.az + K.uz * TUN], ...G], 0, 1e9), e: L ? null : G.at(-1) } : null); } ({ q, e } = this.lain.get(id) || {}); } if (!q) return;
    g.save(); g.translate(sx(0), sy(0)); g.scale(k, k); this.gores(g, q, 7 / k, e, this.t); g.restore();
  }
}

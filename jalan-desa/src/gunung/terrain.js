// The whole map: Sukabumi coast in the south, the mountain in the middle, Jakarta and PIK in the north (north = +z).
// The road is one closed line. Where two passes of it meet, a LINK joins them into a junction.
// To expand the map, add points to ROUTE, places to PLACES, and raise the bounds if needed.
import * as THREE from 'three';
import { noise, smooth, lerp } from '../road.js';
import { DEFS, DATAR, rolling } from './sites.js';
import { surface, dig } from './simpang.js';
import { streetE } from './kota.js';
import { DARAT0, pantaiY, pantaiKeras, mulut } from './pantai.js'; // the new land of PIK in the sea: Pulau Golf and the mangrove road

export const CELL = 3, NX = 913, NZ = 2497, XA = -1368, ZA = -2736, XB = XA + (NX - 1) * CELL, ZB = ZA + (NZ - 1) * CELL, SH = 0.9, HW = 3.55;
export const MED_W = 1.3, LANE = 3.2, CITY0 = 2150, CANAL = [3895, 4025], WALL = 4322; // half median, lane width, edges of the city
// x, z, corner radius. Forward is +z at heading 0, and right is -x.
const ROUTE = [
  // village, west side of the mountain, summit
  [-60, -945, 30], [-150, -935, 120], [-420, -860, 90], [-640, -720, 60], [-705, -560, 24], [-380, -500, 15], [-690, -395, 15], [-370, -300, 14], [-660, -190, 14], [-400, -95, 15], [-650, 20, 22], [-575, 215, 45], [-395, 320, 55], [-215, 290, 34], [-60, 420, 40], [150, 395, 36],
  // down to Jakarta, TB Simatupang, west side, PIK, Sudirman
  [165, 545, 45], [-40, 640, 26], [-300, 700, 22], [-60, 800, 20], [-330, 900, 20], [-70, 1010, 20], [-320, 1120, 24], [-90, 1260, 40], [-260, 1430, 60], [-120, 1620, 80], [-180, 1850, 120], [-180, 2340, 60], [-900, 2340, 60], [-900, 4275, 70], [720, 4275, 70],
  // back up the north-east side
  [720, 2130, 120], [560, 1880, 110], [700, 1640, 80], [500, 1450, 60], [690, 1280, 40], [440, 1160, 30], [680, 1030, 24], [420, 920, 22], [670, 800, 24], [430, 690, 26], [330, 610, 40],
  // east side of the mountain
  [290, 505, 34], [475, 430, 32], [585, 275, 34], [400, 175, 15], [660, 75, 15], [390, -40, 15], [670, -165, 17], [500, -300, 26], [655, -430, 32], [510, -565, 36], [610, -730, 48], [440, -880, 60], [290, -930, 80],
  // Sukabumi coast and back
  [60, -945, 32], [40, -1150, 70], [170, -1330, 60], [60, -1520, 50], [260, -1720, 80], [480, -1900, 90], [580, -2090, 70], [330, -2160, 130], [0, -2157, 170], [-300, -2190, 130], [-540, -2212, 90], [-720, -2235, 60], [-750, -2040, 60], [-670, -1890, 50], [-430, -1760, 40], [-570, -1560, 40], [-330, -1420, 50], [-300, -1230, 60], [-90, -1150, 60],
];
// Flyovers on the city part: the road rises over a cross street
const FLY = [{ at: [-900, 3060], h: 7.2, flat: 45, half: 185 }, { at: [720, 2880], h: 7.2, flat: 45, half: 185 }];
const LINK_AT = [[[100, -943], [-100, -941]], [[160, 478], [302, 522]]];
export const PLACES = [
  { id: 'desa', name: 'Desa Cikidang', note: 'Persimpangan ke pantai dan ke puncak', at: [-170, -932], side: -1, r: 0 },
  { id: 'kelok', name: 'Tanjakan Selarong', note: 'Tikungan jepit beruntun', at: [-560, -440], side: 1, r: 11 },
  { id: 'warung', name: 'Warpat Puncak', note: 'Kopi, jagung bakar, mie rebus', at: [-565, 205], side: -1, r: 17 },
  { id: 'puncak', name: 'Riung Gunung', note: 'Titik tertinggi, lurus terus ke Jakarta', at: [55, 405], side: -1, r: 17, muka: 9 },
  { id: 'teh', name: 'Kebun Teh Gunung Mas', note: 'Hamparan teh, boleh masuk jalan tanah', at: [585, 285], side: 1, r: 17 },
  { id: 'pass', name: 'Puncak Pass', note: 'Lampu Bogor dan Jakarta di bawah, paling bagus malam hari', at: [588, 834], side: 1, r: 17 },
  { id: 'pinus', name: 'Cisarua', note: 'Kelokan cepat menuju lembah', at: [560, -345], side: -1, r: 11 },
  { id: 'citepus', name: 'Pantai Citepus', note: 'Pesisir selatan Sukabumi', at: [0, -2157], side: -1, r: 17 },
  { id: 'karang', name: 'Pantai Karang Hawu', note: 'Tebing di atas laut selatan', at: [-735, -2150], side: 1, r: 11 },
  { id: 'tbs', name: 'TB Simatupang', note: 'Jalan arteri di bawah tol layang', at: [-420, 2340], side: 1, r: 0 },
  { id: 'layang', name: 'Jalan Layang Antasari', note: 'Naik flyover ke arah utara', at: [-900, 2850], side: 1, r: 0 },
  { id: 'pik', name: 'Pantai Indah Kapuk', note: 'Bulevar palem di tepi Teluk Jakarta', at: [0, 4275], side: -1, r: 0 },
  { id: 'pantjoran', name: 'Pantjoran PIK', note: 'Pagoda, lampion dan kuliner di Pecinan PIK', at: [180, 4275], side: -1, r: 0, free: [178.8, 4249, Math.PI] },
  { id: 'pulaugolf', name: 'Pulau Golf PIK', note: 'Jembatan ke pulau, lapangan golf dan jalan di tepi laut', at: [-540, 4275], side: 1, r: 0, free: [-537.6, 4440, 0] },
  { id: 'mangrove', name: 'Hutan Mangrove Angke Kapuk', note: 'Jalan di antara bakau, titian kayu dan menara pandang', at: [720, 4275], side: 1, r: 0, free: [1122, 4418.2, Math.PI / 2] },
  { id: 'sudirman', name: 'Sudirman', note: 'Gedung tinggi dan Monas', at: [720, 3420], side: 1, r: 0 },
  { id: 'monas', name: 'Monas', note: 'Tugu 132 meter dengan lidah api berlapis emas', at: [720, 3240], side: 1, r: 0, free: [616.5, 3042, 0.05] },
  { id: 'lingkar', name: 'Simpang Susun Cawang', note: 'Jalan layang melingkar, keluar ke empat arah', at: [0, 2340], side: 1, r: 0, free: [2, 3050, 0] },
  { id: 'pondok', name: 'Underpass Pondok Indah', note: 'Terowongan di samping mal', at: [-360, 2340], side: 1, r: 0, free: [-357.6, 2755, 0] },
  { id: 'semanggi', name: 'Simpang Susun Semanggi', note: 'Jalan layang dengan dua putaran', at: [360, 2340], side: 1, r: 0, free: [362, 2712, 0] },
  { id: 'hi', name: 'Bundaran HI', note: 'Air mancur di tengah bundaran', at: [0, 2340], side: 1, r: 0, free: [2.4, 3542, -0.03] },
  { id: 'gbk', name: 'Gelora Bung Karno', note: 'Stadion utama Senayan', at: [360, 2340], side: 1, r: 0, free: [185, 3437, 0.86] },
  { id: 'espebeu', name: 'ESPEBEU Cikidang', note: 'Isi bensin sebelum naik ke puncak', at: [250, -932], side: 1, r: 17, shop: 'spbu' },
  { id: 'mampir', name: 'Mampirmart Cikidang', note: 'Air minum, camilan, toilet', at: [-245, -908], side: 1, r: 12, shop: 'mart' },
];
// ---------- natural ground ----------
export const shore = (x) => -2240 + 32 * Math.sin(x / 260 + 1) - 100 * Math.exp(-(((x + 700) / 190) ** 2)); // southern coastline
export const cityAt = (z) => smooth(CITY0, CITY0 + 40, z); // the north is flat and paved
// natural ground before the road is cut into it, without the canal and the sea wall
function land(x, z) {
  const flat = 1 - smooth(1450, 2050, z), dc = z - shore(x), up = smooth(-900, 480, z) * 178 - smooth(500, 2000, z) * 203, big = (noise(x / 330 + 9, z / 330 + 4) - 0.5) * 62, mid = (noise(x / 120 + 31, z / 120 + 7) - 0.5) * 20, sm = (noise(x / 38, z / 38) - 0.5) * 5;
  const rim = smooth(760, 1250, Math.abs(x)) * (70 + 90 * noise(x / 260 + 3, z / 260)) * smooth(-1900, -1100, z) * flat, hill = smooth(-980, -500, z), south = smooth(-1010, -1250, z), k = 0.12 + 0.88 * hill + 0.5 * south;
  if (dc > 1100) return 30 + up + rim + ((big + mid) * k + sm * (0.2 + 0.8 * hill)) * flat;
  const beach = dc < 0 ? Math.max(-9, dc * 0.1) : 3.2 * smooth(0, 42, dc), cape = 25 * Math.exp(-(((x + 700) / 150) ** 2) - ((z + 2180) / 150) ** 2) * smooth(2, 60, dc);
  return beach + cape + Math.max(0, 26.8 * smooth(45, 900, dc) + ((big + mid) * k + sm * 0.4) * smooth(50, 420, dc)) + rim;
}
export function natural(x, z) { let h = land(x, z); if (z > 3880) { h = lerp(h, -4, smooth(CANAL[0], CANAL[0] + 5, z) * (1 - smooth(CANAL[1] - 5, CANAL[1], z))); h = lerp(h, -6, smooth(WALL, WALL + 5, z)); } return h; }

// ---------- road centreline ----------
function centreline() {
  const P = [], n = ROUTE.length;
  for (let i = 0; i < n; i++) { // straight legs joined by arcs
    const a = ROUTE[(i + n - 1) % n], b = ROUTE[i], c = ROUTE[(i + 1) % n]; let ux = a[0] - b[0], uz = a[1] - b[1], vx = c[0] - b[0], vz = c[1] - b[1]; const lu = Math.hypot(ux, uz), lv = Math.hypot(vx, vz); ux /= lu; uz /= lu; vx /= lv; vz /= lv;
    const th = Math.acos(Math.max(-1, Math.min(1, ux * vx + uz * vz))), t = Math.min(b[2] / Math.tan(th / 2), lu * 0.48, lv * 0.48), r = t * Math.tan(th / 2); let bx = ux + vx, bz = uz + vz; const lb = Math.hypot(bx, bz) || 1, D = r / Math.sin(th / 2), cx = b[0] + (bx / lb) * D, cz = b[1] + (bz / lb) * D;
    const a0 = Math.atan2(b[1] + uz * t - cz, b[0] + ux * t - cx); let da = Math.atan2(b[1] + vz * t - cz, b[0] + vx * t - cx) - a0; da = Math.atan2(Math.sin(da), Math.cos(da)); const k = Math.max(4, Math.ceil((Math.abs(da) * r) / 2)); for (let j = 0; j <= k; j++) P.push([cx + Math.cos(a0 + (da * j) / k) * r, cz + Math.sin(a0 + (da * j) / k) * r]);
  }
  const res = (Q, ds) => { const m = Q.length, L = [0]; for (let i = 0; i < m; i++) { const a = Q[i], b = Q[(i + 1) % m]; L.push(L[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); } const T = L[m], k = Math.round(T / ds), O = []; let j = 0; for (let i = 0; i < k; i++) { const s = (i * T) / k; while (L[j + 1] < s) j++; const f = (s - L[j]) / (L[j + 1] - L[j] || 1), a = Q[j], b = Q[(j + 1) % m]; O.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); } return O; };
  const blur = (Q, w, times) => { const m = Q.length; for (let t = 0; t < times; t++) Q = Q.map((_, i) => { let x = 0, z = 0; for (let j = -w; j <= w; j++) { const q = Q[(i + j + m) % m]; x += q[0]; z += q[1]; } return [x / (2 * w + 1), z / (2 * w + 1)]; }); return Q; };
  let Q = blur(res(P, 2), 2, 3); const m = Q.length; // extra kinks on the legs, fading out near the tight corners
  const tight = Q.map((_, i) => { let k = 0; for (let j = -14; j <= 14; j += 2) { const a = Q[(i + j - 3 + m) % m], b = Q[(i + j + m) % m], c = Q[(i + j + 3 + m) % m]; k = Math.max(k, Math.abs(Math.atan2(Math.sin(Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1])), Math.cos(Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1])))) / 6); } return k; });
  Q = Q.map((q, i) => { const a = Q[(i - 1 + m) % m], b = Q[(i + 1) % m], l = Math.hypot(b[0] - a[0], b[1] - a[1]), A = 6.5 * (1 - smooth(0.004, 0.02, tight[i])) * (smooth(-900, -760, q[1]) * (1 - smooth(1500, 1700, q[1])) + smooth(-1010, -1120, q[1]) * smooth(-2040, -1900, q[1])) * Math.sin(i / 8.2 + 2 * noise(i / 60, 3)); return [q[0] + ((b[1] - a[1]) / l) * A, q[1] - ((b[0] - a[0]) / l) * A]; });
  return res(blur(Q, 3, 3), 2);
}
const C = centreline(); export const M = C.length; // about 2 m between samples
// The closed roads of the other regions follow in the same arrays, each after a gap of 2000 unused samples.
const DS0 = (() => { let L = 0; for (let i = 0; i < M; i++) { const j = (i + 1) % M; L += Math.hypot(C[j][0] - C[i][0], C[j][1] - C[i][1]); } return L / M; })();
let AL = M + 2000; export const SITES = DEFS.map((d) => { const st = { ...d, land: d.land, cx: 6500 + 3000 * d.cell[0], cz: -4500 + 3000 * d.cell[1], b: AL }; st.C = siteLine(st); st.n = st.C.length; AL += st.n + 2000; return st; });
const f32 = () => new Float32Array(AL); export const FAR = 4000, X = f32(), Z = f32(), Y = f32(), H = f32(), K = f32(), W = f32();
export const DK = new Uint8Array(AL), LIFT = f32(), MED = new Uint8Array(AL), ZN = new Uint8Array(AL), LIM = f32(); // on a bridge, height above the ground, median, zone, speed of the traffic
export const VIL = 1, COAST = 2, CITY = 3, PIK = 4;
let _w = SITES[0]; const siteOf = (i) => { if (i < _w.b - 1000 || i >= _w.b + _w.n + 1000) _w = SITES.find((t) => i < t.b + t.n + 1000) || _w; return _w; }; // i is a sample number
export const wrap = (i) => { if (i < M + 1000) return ((i % M) + M) % M; const t = siteOf(i); return t.b + ((((i - t.b) % t.n) + t.n) % t.n); }; const ang = (a) => Math.atan2(Math.sin(a), Math.cos(a));
export const DS = (() => { let L = 0; for (let i = 0; i < M; i++) { const j = wrap(i + 1); L += Math.hypot(C[j][0] - C[i][0], C[j][1] - C[i][1]); } return L / M; })(), LEN = DS * M;
for (let i = 0; i < M; i++) { X[i] = C[i][0]; Z[i] = C[i][1]; const a = C[wrap(i - 1)], b = C[wrap(i + 1)]; H[i] = Math.atan2(b[0] - a[0], b[1] - a[1]); Y[i] = land(X[i], Z[i]); }
const blurA = (A, w, t) => { for (let q = 0; q < t; q++) { const B = Float32Array.from(A); let s = 0; for (let j = -w; j <= w; j++) s += B[wrap(j)]; for (let i = 0; i < M; i++) { A[i] = s / (2 * w + 1); s += B[wrap(i + w + 1)] - B[wrap(i - w)]; } } };
// junctions: straight strips between two passes of the road, level with both
export const LINKS = LINK_AT.map(([a, b]) => { const near = (p) => { let q = 1e9, k = 0; for (let i = 0; i < M; i++) { const d = Math.hypot(X[i] - p[0], Z[i] - p[1]); if (d < q) { q = d; k = i; } } return k; }, i = near(a), j = near(b), len = Math.hypot(X[j] - X[i], Z[j] - Z[i]); return { i, j, ax: X[i], az: Z[i], ux: (X[j] - X[i]) / len, uz: (Z[j] - Z[i]) / len, len, hw: 5, y: 0 }; });
const linkDist = (L, x, z) => { const dx = x - L.ax, dz = z - L.az, t = Math.max(0, Math.min(L.len, dx * L.ux + dz * L.uz)); return Math.hypot(dx - L.ux * t, dz - L.uz * t); };
// Side roads that lead through a tunnel to a neighbouring region or circuit; chosen at the end of this file. t = metres from the road, w = metres to the side.
export const SPURS = [], TUN = 96, TLEN = 34, SHW = 4.2, APRON = 26; // a side road ends in a tunnel, or at sea in a harbour (port = its name): a quay of APRON metres, then the ferry
export const PORTS = { 'banyuwangi>bali': 'Ketapang', 'bali>banyuwangi': 'Gilimanuk', 'bali>lombok': 'Padangbai', 'lombok>bali': 'Lembar', 'banyuwangi>lombok': 'Jangkar', 'lombok>banyuwangi': 'Lembar' }; const mainSp = []; const spursOf = (st) => (st ? st.spurs || [] : mainSp);
export function spurAt(st, x, z) { let o = null; for (const L of spursOf(st)) { const dx = x - L.ax, dz = z - L.az; if (Math.abs(dx) > 190 || Math.abs(dz) > 190) continue; const t = dx * L.ux + dz * L.uz, w = -dx * L.uz + dz * L.ux, hw = SHW + 7 * (1 - smooth(3, 17, t - L.e)) + (L.port && t < TUN ? 10.6 * smooth(TUN - APRON - 1, TUN - APRON, t) : 0), a = Math.abs(w) - hw, b = t < 0 ? -t : t - TUN - TLEN, d = a > 0 && b > 0 ? Math.hypot(a, b) : Math.max(a, b); if (!o || d < o.d) o = { L, t, w, hw, d }; } return o; }
const spurY = (L, t) => lerp(L.y0, L.y1, smooth(8, L.port ? TUN - APRON : TUN - 10, t)), _sl = {};
export function spurTop(L, x, z, t) { const y = spurY(L, t); if (t > 45) return y; const l = locate(x, z, _sl); if (!l) return y; const a = Math.abs(l.d), e = halfW(l.s) + SH; return lerp(elev(l.s) - 0.012 * Math.min(a, e), y, smooth(0, 12, a - e)); } // level with the main road at the junction
const moundY = (L, t, w) => { const u = t - TUN; return u < 2.5 ? -99 : L.y1 + 10 * smooth(2.5, 6.5 + Math.max(0, w - 12) * 1.3, u) * (1 - smooth(13, 46, w)) * (1 - smooth(50, 105, u)) - (L.st ? 40 * Math.max(smooth(46, 95, w), smooth(105, 150, u)) : 0); }; // hill over the tunnel; in the regions it runs out into the land around it
export const spurRoof = (L, t, w) => Math.max(L.y1 + 6.75, moundY(L, t, Math.abs(w)));
function carve(st, hh, D, NI0, x0, z0, C, nx, nz) { for (const L of spursOf(st)) { const mx = L.ax + L.ux * 90, mz = L.az + L.uz * 90, m = Math.ceil(170 / C), ca = Math.round((mx - x0) / C), cb = Math.round((mz - z0) / C); for (let b = Math.max(0, cb - m); b <= Math.min(nz - 1, cb + m); b++) for (let a = Math.max(0, ca - m); a <= Math.min(nx - 1, ca + m); a++) { const q = b * nx + a, x = a * C + x0, z = b * C + z0, k = spurAt(st, x, z); if (!k || k.L !== L || (NI0[q] >= 0 && D[q] < W[NI0[q]] + SH + 2.5)) continue; const y = spurTop(L, x, z, k.t); let h = hh[q]; h = lerp(y - 0.32, h, smooth(2.5, h > y ? 13 : 17, k.d)); const w = Math.abs(k.w); if (L.port) { if (k.t > TUN - 5) h = lerp(Math.min(hh[q], L.y1 - 7.5), hh[q], smooth(24, 42, w) + smooth(TUN + 76, TUN + 96, k.t)); } else if (!(w < 4.9 + 1.45 * C && k.t < TUN + TLEN - 0.5 + 1.45 * C)) h = Math.max(h, moundY(L, k.t, w)); /* the hill starts a cell diagonal (1.41 C) outside the inner walls and the end wall. Nearer, the slope from road level up to the hill cut through the tunnel and showed as brown spikes on the road. The roof in site.js covers the low strip: it must reach 2.9 C past the walls */ hh[q] = h; } } }
export function linkInfo(x, z) { let b = 99; if (mainSp.length) { const k = spurAt(null, x, z); if (k) b = Math.min(b, k.d); } for (const L of LINKS) if (Math.abs(x - L.ax) < 260 && Math.abs(z - L.az) < 260) b = Math.min(b, linkDist(L, x, z) - L.hw); return b; } // distance outside the nearest junction strip
const level = () => { for (const L of LINKS) for (let i = 0; i < M; i++) { const w = 1 - smooth(25, 210, linkDist(L, X[i], Z[i])); if (w > 0) Y[i] = lerp(Y[i], L.y, w); } };
blurA(Y, 30, 3); for (const L of LINKS) L.y = (Y[L.i] + Y[L.j]) / 2; level();
const limit = () => { // limit the gradient: the mean of the upper and lower envelopes never exceeds it
  const m = 0.1 * DS, U = Float32Array.from(Y), L = Float32Array.from(Y); for (let q = 0; q < 2 * M; q++) { const i = q % M, j = (q + 1) % M; U[j] = Math.min(U[j], U[i] + m); L[j] = Math.max(L[j], L[i] - m); } for (let q = 2 * M; q > 0; q--) { const i = q % M, j = (q - 1) % M; U[j] = Math.min(U[j], U[i] + m); L[j] = Math.max(L[j], L[i] - m); } for (let i = 0; i < M; i++) Y[i] = (U[i] + L[i]) / 2; blurA(Y, 9, 2); };
for (let q = 0; q < 6; q++) { limit(); for (const L of LINKS) L.y = (Y[L.i] + Y[L.j]) / 2; level(); }
for (let i = 0; i < M; i++) K[i] = ang(H[wrap(i + 2)] - H[wrap(i - 2)]) / (4 * DS); blurA(K, 2, 2); for (let i = 0; i < M; i++) { // zones, widths, flyovers
  const z = Z[i], x = X[i]; ZN[i] = z > 3960 ? PIK : z > 2200 ? CITY : z < -1960 ? COAST : z < -893 && z > -1010 ? VIL : 0; let w = HW + 2.1 * smooth(0.028, 0.06, Math.abs(K[i])) + 0.35 * smooth(-1700, -1950, z); w = lerp(w, MED_W + 3 * LANE + 0.2, smooth(2040, 2230, z));
  for (const f of FLY) { const u = Math.hypot(x - f.at[0], z - f.at[1]); if (u < 300) { w -= LANE * (1 - smooth(f.half - 10, f.half + 70, u)); LIFT[i] = Math.max(LIFT[i], f.h * (1 - smooth(f.flat, f.half, u))); } }
  W[i] = w; DK[i] = LIFT[i] > 0.35 || (z > CANAL[0] - 8 && z < CANAL[1] + 8) ? 1 : 0; LIM[i] = ZN[i] === VIL ? 9 : ZN[i] === CITY ? 14 : ZN[i] === PIK ? 13 : z > 1700 ? 17 : 15; Y[i] += LIFT[i]; }
blurA(W, 7, 2); // hairpins are wider
// metres from the edge of a city street that joins the main road at sample i on one side (1 right, -1 left), measured on the pavement
const joins = (i, side) => { const d = side * (W[i] + SH + 1.7); return streetE(X[i] - Math.cos(H[i]) * d, Z[i] + Math.sin(H[i]) * d); };
for (let i = 0; i < M; i++) { MED[i] = Z[i] > 2215 && W[i] > 7.4 && !(LIFT[i] < 0.22 && Math.min(joins(i, 1), joins(i, -1)) < 4) ? 1 : 0; }
export const lanes = (s) => { const w = halfW(s); return w < 7 ? 1 : Math.round((w - MED_W - 0.2) / LANE); }, laneD = (s, k) => { const w = halfW(s); return w < 7 ? w * 0.5 : MED_W + LANE * (k + 0.5); };
const at = (A, s) => { const f = s / DS, i = Math.floor(f), t = f - i; return A[wrap(i)] * (1 - t) + A[wrap(i + 1)] * t; };
export const elev = (s) => at(Y, s), curv = (s) => at(K, s), halfW = (s) => at(W, s), grade = (s) => (at(Y, s + 3) - at(Y, s - 3)) / 6, mod = (s) => { if (s < LEN + 1000 * DS) return ((s % LEN) + LEN) % LEN; const t = siteOf(Math.floor(s / DS)), L = t.n * DS, a = t.b * DS; return a + ((((s - a) % L) + L) % L); }, loopLen = (s) => (s < LEN + 1000 * DS ? LEN : siteOf(Math.floor(s / DS)).n * DS);
export const head = (s) => { const f = s / DS, i = Math.floor(f); return H[wrap(i)] + ang(H[wrap(i + 1)] - H[wrap(i)]) * (f - i); };
export function pos(s, d, y = 0, o = new THREE.Vector3()) { const h = head(s); return o.set(at(X, s) - Math.cos(h) * d, at(Y, s) + y, at(Z, s) + Math.sin(h) * d); }

// ---------- height field ----------
export const HT = new Float32Array(NX * NZ), DM = new Float32Array(NX * NZ).fill(99), NI = new Int32Array(NX * NZ).fill(-1); // height, distance to the road centre, nearest road sample
const gx = (x) => (x - XA) / CELL, gz = (z) => (z - ZA) / CELL;
for (const p of PLACES) { p.isle = 'Jakarta dan Puncak'; let b = 1e9; for (let i = 0; i < M; i++) { const q = Math.hypot(X[i] - p.at[0], Z[i] - p.at[1]); if (q < b) { b = q; p.i = i; } } p.s = p.i * DS; const v = pos(p.s, p.side * (halfW(p.s) + 17)); p.x = v.x; p.z = v.z; p.y = Y[p.i]; if (p.muka) { const q = pos(p.s, p.side * (halfW(p.s) + p.muka)); p.free = [q.x, q.z, Math.atan2(v.x - q.x, v.z - q.z)]; } }
{
  const sw = new Float32Array(NX * NZ), sy = new Float32Array(NX * NZ), R = 30, n = Math.ceil(R / CELL);
  for (let i = 0; i < M; i++) { const cx = Math.round(gx(X[i])), cz = Math.round(gz(Z[i])); for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) { const ix = cx + a, iz = cz + b; if (ix < 0 || iz < 0 || ix >= NX || iz >= NZ) continue; const q = iz * NX + ix, dx = ix * CELL + XA - X[i], dz = iz * CELL + ZA - Z[i], d2 = dx * dx + dz * dz; if (d2 > R * R) continue; const w = 1 / (d2 * d2 + 4); sw[q] += w; sy[q] += w * (Y[i] - LIFT[i]); const d = Math.sqrt(d2); if (d < DM[q]) { DM[q] = d; NI[q] = i; } } }
  for (let iz = 0; iz < NZ; iz++) for (let ix = 0; ix < NX; ix++) { const q = iz * NX + ix, x = ix * CELL + XA, z = iz * CELL + ZA; let h = natural(x, z);
    if (NI[q] >= 0 && !DK[NI[q]]) { const e = W[NI[q]] + SH, y = sy[q] / sw[q], d = DM[q] - e, cut = h > y; h = lerp(y - 0.32, h, smooth(2.5, cut ? 11 + 4 * noise(x / 25, z / 25) : 17, d)); }
    if (z < 700 && z > -1100) { const l = linkInfo(x, z); if (l < 17) { let y = 0, b = 99; for (const L of LINKS) { const d = linkDist(L, x, z); if (d < b) { b = d; y = L.y; } } if (NI[q] < 0 || DM[q] > W[NI[q]] + SH) h = lerp(y - 0.3, h, smooth(1.5, 17, l)); } }
    HT[q] = h; }
  dig(XA, ZA, CELL, (a, b, y) => { const q = b * NX + a; HT[q] = Math.min(HT[q], y); });
  for (const p of PLACES) if (p.r) { const n2 = Math.ceil((p.r + 16) / CELL), cx = Math.round(gx(p.x)), cz = Math.round(gz(p.z)); for (let a = -n2; a <= n2; a++) for (let b = -n2; b <= n2; b++) { const q = (cz + b) * NX + cx + a, d = Math.hypot((cx + a) * CELL + XA - p.x, (cz + b) * CELL + ZA - p.z), on = NI[q] >= 0 && DM[q] < W[NI[q]] + SH + 2.6; if (!on) HT[q] = lerp(p.y - 0.14, HT[q], smooth(p.r, p.r + 15, d)); } }
}
export function terr(x, z) { if (x > FAR) return siteTerr(x, z); if (z > DARAT0) { const y = pantaiY(x, z); if (y !== null) return y; } const a = Math.min(NX - 1.001, Math.max(0, gx(x))), b = Math.min(NZ - 1.001, Math.max(0, gz(z))), i = a | 0, j = b | 0, u = a - i, v = b - j, q = j * NX + i; return (HT[q] * (1 - u) + HT[q + 1] * u) * (1 - v) + (HT[q + NX] * (1 - u) + HT[q + NX + 1] * u) * v; }
export const eye = { y: null }; // height of the rider: someone below a flyover is not on it
// nearest road point: { s, d, dist } with d positive to the right, or null when far from the road
export function locate(x, z, o = {}) {
  if (x > FAR) return siteLocate(x, z, o);
  const a = Math.round(gx(x)), b = Math.round(gz(z)); if (a < 0 || b < 0 || a >= NX || b >= NZ) return null; const n = NI[b * NX + a]; if (n < 0) return null; let best = 1e9, k = n; for (let j = -5; j <= 5; j++) { const i = wrap(n + j), q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < best) { best = q; k = i; } }
  if (eye.y !== null && LIFT[k] > 0 && Y[k] - eye.y > 2.4) return null; const h = H[k], dx = x - X[k], dz = z - Z[k]; o.s = mod(k * DS + Math.sin(h) * dx + Math.cos(h) * dz); o.d = -Math.cos(h) * dx + Math.sin(h) * dz; o.i = k; return o;
}
export function nearestAny(x, z) { let b = 1e12, k = 0; const t = siteAt(x, z), i0 = t ? t.b : 0, i1 = t ? t.b + t.n : M; for (let i = i0; i < i1; i += 2) { const q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < b) { b = q; k = i; } } return { i: k, s: k * DS, dist: Math.sqrt(b) }; }
export const paved = (x, z) => (x > FAR ? lantai(siteAt(x, z), x, z) < 0.2 || inPit(x, z) || (spurAt(siteAt(x, z), x, z)?.d ?? 9) < 0.3 : (z > CITY0 + 25 && z < WALL && !(z > CANAL[0] && z < CANAL[1])) || linkInfo(x, z) < 0 || pantaiKeras(x, z));
export const WALK = 3; // width of the city pavements, raised by one kerb
const CR = [new Uint8Array(M), new Uint8Array(M)]; for (let i = 0; i < M; i++) if (Z[i] > 2170) for (const q of [0, 1]) CR[q][i] = LIFT[i] < 0.22 && Math.min(joins(i, q ? 1 : -1), q && Z[i] > 4200 && X[i] < 0 ? mulut(X[i], Z[i] + W[i] + SH + 1.7) : 14) < 1.2 ? 1 : 0;
export const crossing = (i, side) => i < M && CR[side > 0 ? 1 : 0][i] > 0; // no pavement here: a street joins on this side
const _l = {}; export function groundAt(x, z) {
  if (x > FAR) return siteGround(x, z);
  if (z > DARAT0) { const y = pantaiY(x, z); if (y !== null) return y; }
  if (z > 2500 && z < 3900 && x > -700 && x < 560) { const y = surface(x, z, eye.y); if (y !== null) return y; }
  const t = terr(x, z), l = locate(x, z, _l), sp = spurAt(null, x, z); if (sp && sp.d < 1.4 && !(l && Math.abs(l.d) < halfW(l.s) + SH)) return lerp(spurTop(sp.L, x, z, sp.t), t, Math.max(0, sp.d / 1.4)); const k = z < 700 ? linkInfo(x, z) : 99; if (!l) { if (k < 0) for (const L of LINKS) if (linkDist(L, x, z) < L.hw) return L.y; return t; }
  const e = halfW(l.s) + SH, a = Math.abs(l.d), y = elev(l.s) - (Z[l.i] > 2100 ? 0.004 : 0.012) * a; if (a < e) return y; if (DK[l.i]) return a < e + 0.35 ? y : t; if (k < 0) for (const L of LINKS) if (linkDist(L, x, z) < L.hw) return lerp(y, L.y, Math.min(1, (a - e) / 3));
  if (ZN[l.i] >= CITY) return !crossing(l.i, l.d) && a < e + WALK ? y + 0.14 * smooth(0, 0.35, a - e) : lerp(y, t, Math.min(1, (a - e) / 1.4)); return a > e + 1.4 ? t : lerp(y, t, (a - e) / 1.4);
}
export const tea = (x, z) => { const q = Math.hypot((x - 20) / 370, (z - 20) / 330), n = noise(x / 90 + 50, z / 90); return q < 1.25 && q + (n - 0.5) * 0.7 < 0.92 ? 1 : 0; };
export const placeAt = (x, z, m = 0) => PLACES.find((p) => p.r && Math.hypot(x - p.x, z - p.z) < p.r + m);
// solid roadside barriers, per sample and side: 0 none, 1 striped concrete, 2 steel rail, 3 bridge parapet
export const BAR = [new Uint8Array(AL), new Uint8Array(AL)];
for (let i = 0; i < M; i++) for (const side of [-1, 1]) { const k = K[i], s = i * DS, out = k > 0 ? 1 : -1, e = W[i] + SH; const p = pos(s, side * (e + 9)), drop = Y[i] - terr(p.x, p.z); let b = 0; if (Math.abs(k) > 0.03 && side === out && drop > -1.2) b = 1; else if (drop > 2.4) b = 2; const q = pos(s, side * (e + 3)); if (placeAt(q.x, q.z, 1) || ZN[i] === VIL || ZN[i] >= CITY || linkInfo(q.x, q.z) < 4) b = 0; if (DK[i]) b = 3; BAR[side > 0 ? 1 : 0][i] = b; }
for (const B of BAR) for (let pass = 0; pass < 2; pass++) { let i = 0; while (i < M) { let j = i; while (j < M && B[j] === B[i]) j++; if (j - i < 6 && i > 0 && j < M && B[i] !== 3 && B[i - 1] !== 3) B.fill(B[i - 1], i, j); i = j; } }

// ---------- other regions and circuits (x > FAR) ----------
function arcs(R) { // straight legs joined by arcs; R = [x, z, radius]
  const P = [], n = R.length; for (let i = 0; i < n; i++) { const a = R[(i + n - 1) % n], b = R[i], c = R[(i + 1) % n]; let ux = a[0] - b[0], uz = a[1] - b[1], vx = c[0] - b[0], vz = c[1] - b[1]; const lu = Math.hypot(ux, uz), lv = Math.hypot(vx, vz); ux /= lu; uz /= lu; vx /= lv; vz /= lv; const th = Math.acos(Math.max(-1, Math.min(1, ux * vx + uz * vz))), t = Math.min(b[2] / Math.tan(th / 2), lu * 0.48, lv * 0.48), r = t * Math.tan(th / 2); let bx = ux + vx, bz = uz + vz; const lb = Math.hypot(bx, bz) || 1, D = r / Math.sin(th / 2), cx = b[0] + (bx / lb) * D, cz = b[1] + (bz / lb) * D, a0 = Math.atan2(b[1] + uz * t - cz, b[0] + ux * t - cx); let da = Math.atan2(b[1] + vz * t - cz, b[0] + vx * t - cx) - a0; da = Math.atan2(Math.sin(da), Math.cos(da)); const k = Math.max(4, Math.ceil((Math.abs(da) * r) / 2)); for (let j = 0; j <= k; j++) P.push([cx + Math.cos(a0 + (da * j) / k) * r, cz + Math.sin(a0 + (da * j) / k) * r]); } return P;
}
function spline(Q) { const P = [], n = Q.length; for (let i = 0; i < n; i++) { const a = Q[(i + n - 1) % n], b = Q[i], c = Q[(i + 1) % n], d = Q[(i + 2) % n], m = Math.max(2, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]))); for (let j = 0; j < m; j++) { const t = j / m; P.push([0, 1].map((k) => 0.5 * (2 * b[k] + t * (c[k] - a[k] + t * (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k] + t * (3 * (b[k] - c[k]) + d[k] - a[k])))))); } } return P; }
// gentle bends on the straights, as on the mountain road; some stretches stay straight for junctions, towns bend less
function winding(st, Q) {
  const m = Q.length, u = Q.len / m, at = (i) => Q[((i % m) + m) % m], g = Math.round(14 / u), turn = Q.map((_, i) => { const a = at(i - 3), b = at(i), c = at(i + 3), d = Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1]); return Math.abs(Math.atan2(Math.sin(d), Math.cos(d))) / (3 * u); });
  return Q.map(([x, z], i) => { let k = 0; for (let j = -g; j <= g; j++) k = Math.max(k, turn[(i + j + m) % m]); const a = at(i - 1), b = at(i + 1), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, s = i * u * (st.ayun?.[0] || 1) + (st.ayun?.[1] || 0) /* st.ayun: keeps the sway of the far part when the line before it gets a new length */, town = st.towns.some(([p, q, r]) => Math.hypot(-x - p, z - q) < r + 30), A = 6 * (1 - smooth(0.004, 0.018, k)) * smooth(0.4, 0.56, noise(s / 170 + st.cell[0] * 7, 3 + st.cell[1])) * smooth(0, 90, Math.min(i * u, Q.len - i * u)) * (town ? 0.3 : 1) * ([...Object.values(st.near || {}), ...(st.lurus || [])].some(([p, q]) => Math.hypot(-x - p, z - q) < 170) ? 0 : 1) * Math.sin(s / 17 + 2 * noise(s / 130, 5)); return [x + ((b[1] - a[1]) / l) * A, z - ((b[0] - a[0]) / l) * A]; });
}
function siteLine(st) { // samples with the same spacing as the main road; east is -x
  const res = (Q, m) => { const L = [0], q = Q.length; for (let i = 0; i < q; i++) { const a = Q[i], b = Q[(i + 1) % q]; L.push(L[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); } const O = []; let j = 0; for (let i = 0; i < m; i++) { const s = (i * L[q]) / m; while (L[j + 1] < s) j++; const f = (s - L[j]) / (L[j + 1] - L[j] || 1), a = Q[j], b = Q[(j + 1) % q]; O.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); } O.len = L[q]; return O; };
  let Q = st.pts ? spline(st.pts.map(([e, n]) => [-e, n])) : st.kind === 'road' ? winding(st, res(arcs(st.route.map(([e, n, r]) => [-e, n, r])), st.ayun?.[2] || 2400)) : arcs(st.route.map(([e, n, r]) => [-e, n, r])); const len = st.len || res(Q, 4000).len, m = Math.round(len / DS0), w = st.pts ? 2 : 4; Q = res(Q, m);
  for (let q = 0; q < 5; q++) Q = Q.map((_, i) => { let x = 0, z = 0; for (let j = -w; j <= w; j++) { const p = Q[(i + j + m) % m]; x += p[0]; z += p[1]; } return [x / (2 * w + 1), z / (2 * w + 1)]; }); Q = res(Q, m); const f = (m * DS0) / Q.len; return res(Q, m).map(([x, z]) => [x * f + st.cx, z * f + st.cz]);
}
export function siteAt(x, z) { if (!(x > FAR)) return null; const c = Math.round((x - 6500) / 3000), r = Math.round((z + 4500) / 3000); return SITES.find((t) => t.cell[0] === c && t.cell[1] === r) || SITES[0]; }
export const WLIM = [f32(), f32()]; // circuits: distance of the walls from the centre line, left and right
const siteDist = (st, x, z) => { let b = 1e12; for (let i = st.b; i < st.b + st.n; i += 12) { const q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < b) b = q; } return Math.sqrt(b); };
const siteLand = (st, x, z) => { const e = st.cx - x, n = z - st.cz; if (st.kind === 'road') return st.land(e, n); const D = siteDist(st, x, z), h = rolling(e, n) + smooth(45, 320, D) * (noise(x / 140, z / 140) - 0.15) * 34; return st.sea ? lerp(-8, h * 0.35, smooth(st.seaN - 60, st.seaN + 130, n)) : h; };
const trackY = (st, x, z) => { const h = rolling(st.cx - x, z - st.cz); return st.sea ? h * 0.35 : h; };
for (const st of SITES) {
  const { b, n } = st, q = new Float32Array(n), box = (A, w, t) => { for (let p = 0; p < t; p++) { const B = Float32Array.from(A); let s = 0; for (let j = -w; j <= w; j++) s += B[(j + n * 4) % n]; for (let i = 0; i < n; i++) { A[i] = s / (2 * w + 1); s += B[(i + w + 1) % n] - B[(i - w + n * 4) % n]; } } };
  for (let k = 0; k < n; k++) { X[b + k] = st.C[k][0]; Z[b + k] = st.C[k][1]; } for (let i = b; i < b + n; i++) { const c = wrap(i - 1), d = wrap(i + 1); H[i] = Math.atan2(X[d] - X[c], Z[d] - Z[c]); }
  for (let i = b; i < b + n; i++) q[i - b] = ang(H[wrap(i + 2)] - H[wrap(i - 2)]) / (4 * DS); box(q, st.kind === 'road' ? 2 : 3, 2); K.set(q, b); const y = new Float32Array(n);
  if (st.kind === 'road') { for (let k = 0; k < n; k++) y[k] = Math.max(2.6, st.land(st.cx - X[b + k], Z[b + k] - st.cz)); box(y, 16, 3); const m = 0.1 * DS; for (let t = 0; t < 3; t++) { const U = Float32Array.from(y), L = Float32Array.from(y); for (let p = 0; p < 2 * n; p++) { const i = p % n, j = (p + 1) % n; U[j] = Math.min(U[j], U[i] + m); L[j] = Math.max(L[j], L[i] - m); } for (let p = 2 * n; p > 0; p--) { const i = p % n, j = (p - 1) % n; U[j] = Math.min(U[j], U[i] + m); L[j] = Math.max(L[j], L[i] - m); } for (let i = 0; i < n; i++) y[i] = (U[i] + L[i]) / 2; box(y, 8, 2); }
    const w = new Float32Array(n); for (let k = 0; k < n; k++) { const e = st.cx - X[b + k], v = Z[b + k] - st.cz; w[k] = st.belah?.find(([p, r, s, t]) => e > p && e < r && v > s && v < t)?.[4] || HW + 2.1 * smooth(0.028, 0.06, Math.abs(q[k])); const town = st.towns.some(([a, c, r]) => Math.hypot(e - a, v - c) < r); ZN[b + k] = town ? VIL : 0; LIM[b + k] = town ? 9 : 15; } box(w, 7, 2); W.set(w, b); }
  else for (let k = 0; k < n; k++) { y[k] = trackY(st, X[b + k], Z[b + k]); W[b + k] = st.hw; LIM[b + k] = 30; }
  Y.set(y, b); st.s0 = b * DS; st.L = n * DS; st.C = null;
}
// a road in two halves: st.belah = [[e from, to, n from, to, half width, openings [n, half length]]]. The road is widened there and gets a median (MED, 2 * MED_W wide) in its middle, as in Jakarta: traffic, collisions and the riding help know it. The median itself is drawn by the region
for (const st of SITES) for (const [p, r, s, t, , G] of st.belah || []) for (let i = st.b; i < st.b + st.n; i++) { const e = st.cx - X[i], v = Z[i] - st.cz; if (e > p && e < r && v > s && v < t && W[i] > 7.4 && !G.some(([n, h]) => Math.abs(v - n) < h)) MED[i] = 1; }
const nearIdx = (st, e, n) => nearestAny(st.cx - e, st.cz + n).i;
// paved ground of a region without a step beside the road: st.lantai = [[e from, e to, n from, n to, kind]] on land that is level at the height DATAR. Returns metres outside the nearest piece (negative inside), 99 where a region has none
export const LAJUR = DATAR - 0.06; export function lantai(st, x, z) { if (!st?.lantai) return 99; const e = st.cx - x, n = z - st.cz; let b = 99; for (const [e0, e1, n0, n1] of st.lantai) { const d = Math.max(e0 - e, e - e1, n0 - n, n - n1); if (d < b) b = d; } return b; }
// level land (st.datar = [[e from, to, n from, to]]) and canals (st.kali = metres from the water), after the road has been cut in: a canal also runs below the bridges
function ratakan(st, hh, D, NIs) { const e0 = st.cx - st.x0, n0 = st.z0 - st.cz; for (let b = 0; b < SN; b++) for (let a = 0; a < SN; a++) { const q = b * SN + a, e = e0 - a * SG, n = n0 + b * SG; if (st.datar?.some(([p, r, s, t]) => e > p && e < r && n > s && n < t)) hh[q] = DATAR - 0.14; const k = st.kali ? st.kali(e, n) : 99; if (k < 5 && hh[q] < DATAR + 3) hh[q] = lerp(DATAR - 2.7, hh[q], smooth(-1.2, 3.6, k)); } void D; void NIs; }
// ground of a region: worked out on the first visit
const SG = 3, SN = 800, SO = (SN - 1) * SG / 2; export const SGRID = { G: SG, N: SN, O: SO };
export function prepare(st) {
  if (st.HT) return; const N2 = SN * SN, D = (st.DM = new Float32Array(N2).fill(99)), NIs = (st.NI = new Int32Array(N2).fill(-1)), hh = new Float32Array(N2), x0 = (st.x0 = st.cx - SO), z0 = (st.z0 = st.cz - SO); const track = st.kind === 'track', R = track ? 45 : 72, r = Math.ceil(R / SG), sw = track ? null : new Float32Array(N2), sy = track ? null : new Float32Array(N2);
  for (let i = st.b; i < st.b + st.n; i++) { const cx = Math.round((X[i] - x0) / SG), cz = Math.round((Z[i] - z0) / SG); for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const ix = cx + a, iz = cz + b; if (ix < 0 || iz < 0 || ix >= SN || iz >= SN) continue; const q = iz * SN + ix, dx = ix * SG + x0 - X[i], dz = iz * SG + z0 - Z[i], d2 = dx * dx + dz * dz; if (d2 > R * R) continue; if (!track) { const w = 1 / (d2 * d2 + 4); sw[q] += w; sy[q] += w * Y[i]; } const d = Math.sqrt(d2); if (d < D[q]) { D[q] = d; NIs[q] = i; } } }
  let shelf = new Float32Array(st.n); if (!track) { for (let k = 0; k < st.n; k++) shelf[k] = ZN[st.b + k] === VIL ? 1 : 0; for (let t = 0; t < 2; t++) shelf = shelf.map((_, k) => { let s = 0; for (let j = -12; j <= 12; j++) s += shelf[(k + j + st.n) % st.n]; return s / 25; }); } // villages stand on level ground beside the road
  const flat = [...PLACES.filter((p) => p.site === st && p.r).map((p) => [p.x, p.z, p.r, p.y]), ...st.spots.filter((m) => m.pad).map((m) => [m.x, m.z, m.pad, m.y])], level = (x, z, h) => { for (const [a, b, r, y] of flat) { const d = Math.max(0, Math.hypot(x - a, z - b) - r); if (d < 75) h = Math.min(y - 0.14 + d * 0.62, Math.max(y - 0.14 - d * 0.55, h)); } return h; };
  for (let b = 0; b < SN; b++) for (let a = 0; a < SN; a++) { const q = b * SN + a, x = a * SG + x0, z = b * SG + z0; let h; if (track) h = NIs[q] >= 0 ? trackY(st, x, z) : siteLand(st, x, z); else { h = level(x, z, st.land(st.cx - x, z - st.cz)); if (NIs[q] >= 0) { const y = sy[q] / sw[q], d = Math.max(0, D[q] - W[NIs[q]] - SH - 2.5 - 17 * shelf[NIs[q] - st.b]), v = 0.8 + 0.5 * noise(x / 24, z / 24), f = smooth(0, 5, d); h = Math.min(y - 0.32 + d * f * 0.68 * v, Math.max(y - 0.32 - d * f * 0.56 * v, h)); } } /* cuts and embankments are slopes that plants can hold, not cliffs */ hh[q] = h; }
  // basins of the lakes: level shore at L.y, deeper toward the middle
  for (const L of st.lakes || []) { const [e, n, rad] = L, m = Math.ceil((rad * 1.5) / SG), cx = Math.round((st.cx - e - x0) / SG), cz = Math.round((st.cz + n - z0) / SG); let s = 0; for (let a = 0; a < 32; a++) s += st.land(e + Math.cos(a * 0.196) * rad, n + Math.sin(a * 0.196) * rad) / 32; L.y = L.fix ?? s - 1; for (let a = -m; a <= m; a++) for (let b = -m; b <= m; b++) { const q = (cz + b) * SN + cx + a, d = Math.hypot(a, b) * SG / rad + (noise(a / 6, b / 6) - 0.5) * 0.12; if (d < 1.45 && !(NIs[q] >= 0 && D[q] < W[NIs[q]] + SH + 3)) hh[q] = d < 1 ? L.y + 0.5 - 6 * smooth(1, 0.7, d) : lerp(L.y + 0.5, hh[q], smooth(1.02, 1.45, d)); } }
  st.HT = hh; const near = (x, z) => { const q = Math.round((z - z0) / SG) * SN + Math.round((x - x0) / SG); return NIs[q] >= 0 ? D[q] - W[NIs[q]] - SH : 99; };
  const pad = (x, z, rad, y, soft) => { const m = Math.ceil((rad + soft) / SG), cx = Math.round((x - x0) / SG), cz = Math.round((z - z0) / SG); for (let a = -m; a <= m; a++) for (let b = -m; b <= m; b++) { const ix = cx + a, iz = cz + b; if (ix < 0 || iz < 0 || ix >= SN || iz >= SN) continue; const q = iz * SN + ix, d = Math.hypot(ix * SG + x0 - x, iz * SG + z0 - z); if (d < rad + soft && !(NIs[q] >= 0 && D[q] < W[NIs[q]] + SH + 2.6)) hh[q] = lerp(y - 0.14, hh[q], smooth(rad, rad + soft, d)); } };
  for (const p of PLACES) if (p.site === st && p.r) pad(p.x, p.z, p.r, p.y, 15); for (const m of st.spots) if (m.pad) pad(m.x, m.z, m.pad, m.y, 24);
  if (st.datar) ratakan(st, hh, D, NIs); carve(st, hh, D, NIs, x0, z0, SG, SN, SN);
  if (track) walls(st); else { for (let i = st.b; i < st.b + st.n; i++) for (const side of [-1, 1]) { const k = K[i], s = i * DS, out = k > 0 ? 1 : -1, e = W[i] + SH, p = pos(s, side * (e + 9)), drop = Y[i] - siteTerr(p.x, p.z); let v = 0; if (Math.abs(k) > 0.03 && side === out && drop > -1.2) v = 1; else if (drop > 2.4) v = 2; const u = pos(s, side * (e + 3)); if (placeAt(u.x, u.z, 1) || ZN[i] === VIL || st.spots.some((m) => m.pad && Math.hypot(m.x - u.x, m.z - u.z) < m.pad + 6) || (st.ash && st.ash(st.cx - X[i], Z[i] - st.cz) > 0.5) || lantai(st, u.x, u.z) < 2) v = 0; BAR[side > 0 ? 1 : 0][i] = v; }
    for (const B of BAR) for (let p = 0; p < 2; p++) { let i = st.b; const end = st.b + st.n; while (i < end) { let j = i; while (j < end && B[j] === B[i]) j++; if (j - i < 6 && i > st.b && j < end) B.fill(B[i - 1], i, j); i = j; } } clearBars(st); }
  void near;
}
function siteTerr(x, z) { const st = siteAt(x, z); if (!st.HT) return siteLand(st, x, z); const a = Math.min(SN - 1.001, Math.max(0, (x - st.x0) / SG)), b = Math.min(SN - 1.001, Math.max(0, (z - st.z0) / SG)), i = a | 0, j = b | 0, u = a - i, v = b - j, q = j * SN + i, T = st.HT; return (T[q] * (1 - u) + T[q + 1] * u) * (1 - v) + (T[q + SN] * (1 - u) + T[q + SN + 1] * u) * v; }
function siteLocate(x, z, o) {
  const st = siteAt(x, z); if (!st.NI) return null; const a = Math.round((x - st.x0) / SG), b = Math.round((z - st.z0) / SG); if (a < 0 || b < 0 || a >= SN || b >= SN) return null; const n = st.NI[b * SN + a]; if (n < 0) return null; let best = 1e9, k = n; for (let j = -5; j <= 5; j++) { const i = wrap(n + j), q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < best) { best = q; k = i; } }
  const h = H[k], dx = x - X[k], dz = z - Z[k]; o.s = mod(k * DS + Math.sin(h) * dx + Math.cos(h) * dz); o.d = -Math.cos(h) * dx + Math.sin(h) * dz; o.i = k; return o;
}
export const punggung = (st, w) => (st.belah ? Math.min(0.012, 0.0534 / (w + SH)) : 0.012); // fall of the road to its edges, per metre: a wide road in two halves must not lie lower at its edge than the paved ground beside it
const _g = {}; function siteGround(x, z) { const st = siteAt(x, z), t = siteTerr(x, z), l = siteLocate(x, z, _g), sp = st.spurs?.length ? spurAt(st, x, z) : null; if (sp && sp.d < 1.4 && !(l && Math.abs(l.d) < halfW(l.s) + SH)) return lerp(spurTop(sp.L, x, z, sp.t), t, Math.max(0, sp.d / 1.4)); if (!l) return st.lantai ? lerp(LAJUR, t, Math.min(1, Math.max(0, lantai(st, x, z) * 2))) : t; if (st.kind === 'track') return trackY(st, x, z); const lt = st.lantai ? lantai(st, x, z) : 99; if (lt < 0.5) { const y = lerp(LAJUR, t, Math.max(0, lt * 2)), e = halfW(l.s) + SH; if (Math.abs(l.d) >= e) return y; } const e = halfW(l.s) + SH, a = Math.abs(l.d), y = elev(l.s) - punggung(st, e - SH) * a; return a < e ? y : a > e + 1.4 ? t : lerp(y, t, (a - e) / 1.4); }
function walls(st) { // up to 24 m from the centre line, closer where two parts run side by side and inside tight corners
  const { b, n } = st, W0 = st.hw + 2.4, far = st.hw > 6 ? 24 : 15, near = (x, z) => { let m = 1e9, k = b; for (let i = b; i < b + n; i += 2) { const q = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (q < m) { m = q; k = i; } } return k; }, gap = (p, q) => { const d = Math.abs(p - q); return Math.min(d, n - d); };
  for (const e of [0, 1]) { const A = new Float32Array(n), side = e ? 1 : -1; for (let i = b; i < b + n; i++) { let d = far; if (Math.sign(K[i]) === -side) d = Math.min(d, Math.max(W0, 0.72 / Math.max(Math.abs(K[i]), 1e-4))); for (let q = W0 - 1; q <= d; q += 1) { const p = pos(i * DS, side * q); if (gap(near(p.x, p.z), i) > 24) { d = Math.max(st.hw + 0.8, q - 1.4); break; } } A[i - b] = d; } const m = Float32Array.from(A); for (let k = 0; k < n; k++) for (let j = -6; j <= 6; j++) m[k] = Math.min(m[k], A[(k + j + n) % n]); for (let k = 0; k < n; k++) { let s = 0; for (let j = -5; j <= 5; j++) s += m[(k + j + n) % n]; WLIM[e][b + k] = s / 11; } }
}
for (const st of SITES) {
  st.spots = []; const put = (p) => PLACES.push({ site: st, isle: st.isle, ...p }), toSide = (i, v) => { const h = H[i], w = { n: [0, 1], s: [0, -1], e: [-1, 0], w: [1, 0] }[v]; return w ? (-Math.cos(h) * w[0] + Math.sin(h) * w[1] > 0 ? 1 : -1) : v; };
  if (st.kind === 'track') { const i = typeof st.start === 'number' ? nearIdx(st, ...st.pts[st.start]) : nearIdx(st, ...st.start), s = i * DS, p = pos(s, 0); st.startS = s; st.pit = [s + st.pit[0], s + st.pit[1]]; st.pitSide ||= 1; put({ id: st.id, name: st.name, note: st.note, side: 1, r: 0, i, s, x: p.x, z: p.z, y: Y[i], at: [p.x, p.z] }); continue; }
  for (const [id, name, note, at, side, r, view] of st.places) { const i = nearIdx(st, ...at), sd = toSide(i, side), s = i * DS, p = pos(s, sd * (halfW(s) + r)); put({ id, name, note, side: sd, view, r, i, s, x: r ? p.x : X[i], z: r ? p.z : Z[i], y: Y[i], at: [X[i], Z[i]] }); }
  for (const [kind, at, side, off, pad] of st.marks) { if (side === 'at') { const x = st.cx - at[0], z = st.cz + at[1]; st.spots.push({ kind, x, z, pad, y: at[2] ?? Math.max(st.land(at[0], at[1]), 0), yaw: 0 }); continue; } const i = nearIdx(st, ...at), sd = toSide(i, side), p = pos(i * DS, sd * (W[i] + off)); st.spots.push({ kind, x: p.x, z: p.z, pad, y: Y[i], yaw: Math.atan2(X[i] - p.x, Z[i] - p.z), i, side: sd }); }
  for (const [id, kind, a, b, ta = 0, tb = 0] of st.lihat || []) { const p = PLACES.find((q) => q.site === st && q.id === id), m = st.spots.find((q) => q.kind === kind), c = Math.cos(m?.yaw), s = Math.sin(m?.yaw), to = (u, v) => (m ? [m.x + c * u + s * v, m.z - s * u + c * v] : [st.cx - u, st.cz + v]), [x, z] = to(a, b), [x1, z1] = to(ta, tb); p.free = [x, z, Math.atan2(x1 - x, z1 - z)]; } // where a map jump puts the rider: facing the sight, see lihat in sites.js
  for (const [kind, at, side] of st.shops || []) { const i = nearIdx(st, ...at), sd = toSide(i, side), p = pos(i * DS, sd * (W[i] + SH + (kind === 'spbu' ? 16 : 12))); st.spots.push({ kind, x: p.x, z: p.z, pad: kind === 'spbu' ? 17 : 11, y: Y[i], yaw: Math.atan2(X[i] - p.x, Z[i] - p.z), i, side: sd }); if (kind === 'spbu') put({ id: 'spbu_' + st.id + '_' + st.shops.filter((q) => q[0] === 'spbu').findIndex((q) => q[1] === at), old: 'spbu_' + st.id + i, name: 'ESPEBEU ' + (st.id === 'subang' && at[1] < 0 ? 'Bandung' : st.id[0].toUpperCase() + st.id.slice(1)), note: 'Pom bensin, toilet', side: sd, r: 0, i, s: i * DS, x: X[i], z: Z[i], y: Y[i], at: [X[i], Z[i]] }); }
  for (const [text, at, side, shift, o] of st.signs || []) { const i = wrap(nearIdx(st, ...at) + shift), sd = toSide(i, side), p = pos(i * DS, sd * (W[i] + (o?.off || 11))); st.spots.push({ kind: 'sign', text, pad: 9, ...o, x: p.x, z: p.z, y: Y[i], yaw: Math.atan2(X[i] - p.x, Z[i] - p.z), i, side: sd }); }
  { const i = nearIdx(st, ...st.gate); st.gateI = i; }
}
for (const p of PLACES) if (p.id.startsWith('spbu_balitimur')) p.name = 'ESPEBEU Bali Timur'; for (const p of PLACES) if (p.id.startsWith('spbu_malang') && p.z < p.site.cz) p.name = 'ESPEBEU Malang Selatan'; // two stations in one region: the southern one says so
// ---------- side roads between the regions ----------
const clearBars = (st) => { for (const L of spursOf(st)) for (const B of BAR) for (let j = -9; j <= 9; j++) B[wrap(L.i + j)] = 0; };
function spur(st, id, to, i0, ease = 0) { const port = PORTS[id + '>' + to], sea = port && (!st || st.sea), bay = port && !sea, BR = 78; // finds a spot near sample i0 where a straight side road fits: clear of other roads, water, villages and landmarks
  const b = st ? st.b : 0, n = st ? st.n : M, wr = (i) => b + ((((i - b) % n) + n) % n), H0 = st ? (x, z) => st.land(st.cx - x, z - st.cz) : terr, used = spursOf(st), lim = SO - 45; let best = null, bc = 1e9;
  for (let q = 0; q < n; q += 5) { const o = (q % 2 ? 1 : -1) * Math.ceil(q / 2), far = Math.abs(o) / 130; if (far > bc) continue; const i = wr(i0 + o); if (used.some((L) => { const g = Math.abs(L.i - i); return Math.min(g, n - g) < 130; })) continue; let ok = Math.abs(grade(i * DS)) < (st ? 0.045 + ease * 0.02 : 0.104); for (let j = -12; ok && j <= 12; j += 2) { const k = wr(i + j); ok = Math.abs(K[k]) < (st ? 0.012 + ease * 0.008 : 0.018) && ZN[k] !== VIL && ZN[k] < CITY && !DK[k]; } if (!ok) continue;
    for (const side of [-1, 1]) { const h = H[i], ux = -Math.cos(h) * side, uz = Math.sin(h) * side, y0 = Y[i], at = (t, w) => [X[i] + ux * t - uz * w, Z[i] + uz * t + ux * w], E = at(TUN, 0), y1 = sea ? 2.2 : bay ? y0 - 1.5 : Math.max(y0 - (st ? 6 : 8), Math.min(y0 + 6, H0(...E))); let c = far, good = true; if (sea && (H0(...at(TUN + 24, 0)) > -0.8 || y0 > 15 + ease * 7)) continue; if (bay) { const [cx, cz] = at(TUN + BR * 0.8, 0); for (let j = b; good && j < b + n; j += 5) if (Math.hypot(X[j] - cx, Z[j] - cz) < BR * 1.45 + 8) good = false; for (let a = 0; a < 12; a++) c += Math.abs(H0(cx + Math.cos(a / 1.91) * BR * 1.3, cz + Math.sin(a / 1.91) * BR * 1.3) - y1) / 40; if (PLACES.some((p) => p.site === st && Math.hypot(cx - p.x, cz - p.z) < BR * 1.5 + p.r)) good = false; }
      for (let t = 14; good && t <= 170; t += 12) for (const w of [-14, 0, 14]) { const [x, z] = at(t, w), l = H0(x, z), y = lerp(y0, y1, smooth(8, TUN - 10, t)); if (st ? Math.abs(x - st.cx) > lim || Math.abs(z - st.cz) > lim : x < XA + 45 || x > XB - 45 || z > CITY0 - 70 || z < ZA + (sea ? 200 : 60)) good = false; if (sea ? t < 36 - ease * 12 && l < 0.9 : l < (st || z < -1500 ? 4 : -1) || (t < TUN && Math.abs(l - y) > (st ? 13 : 19))) good = false; c += sea ? 0 : Math.abs(l - y) / 60; const e = st ? st.cx - x : 0, m = st ? z - st.cz : 0; if (st && ((st.ash && st.ash(e, m) > 0.2 + ease * 0.4) || (st.lakes || []).some(([p, r, R]) => Math.hypot(e - p, m - r) < R * 1.5 + 20) || st.spots.some((p) => Math.hypot(x - p.x, z - p.z) < (['sign', 'mart', 'spbu'].includes(p.kind) ? p.pad + 22 - ease * 6 : Math.max(p.pad, 25) + 30 - ease * 12)))) good = false; if (good && PLACES.some((p) => (p.site || null) === st && Math.hypot(x - p.x, z - p.z) < p.r + 32)) good = false; if (!st && linkInfo(x, z) < 40) good = false; if (used.some((L) => Math.hypot(x - L.ax - L.ux * 90, z - L.az - L.uz * 90) < 170)) good = false; }
      if (!good || c >= bc) continue; for (let t = 24; good && t <= 170; t += 12) { const [x, z] = at(t, 0); for (let j = b; good && j < b + n; j += 5) if ((X[j] - x) ** 2 + (Z[j] - z) ** 2 < 32 * 32) { const g = Math.abs(j - i); if (Math.min(g, n - g) > 22 || t > 40) good = false; } } if (good) { bc = c; best = { id, to, st, i, side, ax: X[i], az: Z[i], ux, uz, e: W[i] + SH, y0, y1, port }; } } }
  if (!best && st && !ease) return spur(st, id, to, i0, 1); /* second try with looser limits */ if (!best) { console.warn('no room for the road', id, to); return; } used.push(best); SPURS.push(best); if (bay) { const t = TUN + BR * 0.8, x = best.ax + best.ux * t, z = best.az + best.uz * t; (st.lakes ||= []).push(Object.assign([st.cx - x, z - st.cz, BR, 0x1b5360], { fix: best.y1 - 2.2 })); }
}
for (const st of SITES) st.spurs = []; { const k = (x, z) => nearestAny(x, z).i, T = Object.fromEntries(SITES.map((s) => [s.id, s])); spur(null, 'puncak', 'subang', k(-170, 1900)); spur(null, 'puncak', 'sentul', k(690, 1640)); const C = ['puncak', 'subang', 'dieng', 'jogja', 'bromo', 'banyuwangi', 'bali', 'lombok']; for (let j = 1; j < C.length; j++) { const s = T[C[j]]; const i = (to, d) => (s.near?.[to] ? nearIdx(s, ...s.near[to]) : d); if (C[j + 1]) spur(s, s.id, C[j + 1], i(C[j + 1], s.gateI)); spur(s, s.id, C[j - 1], i(C[j - 1], s.gateI + (s.n >> 1))); } for (const [a, b] of [['subang', 'gerymang'], ['lombok', 'mandalika'], ['banyuwangi', 'lombok'], ['lombok', 'banyuwangi'], ['banten', 'puncak']]) spur(T[a], a, b, nearIdx(T[a], ...T[a].near[b])); spur(null, 'puncak', 'banten', k(0, -2157)); /* near: where each side road should start, in sites.js */ }
for (const [a, b] of [['malang', 'bromo'], ['bromo', 'malang']]) { const s = SITES.find((q) => q.id === a); spur(s, a, b, nearIdx(s, ...(s.cabang || s.near)[b])); } // Malang hangs on Bromo, off the chain
for (const [a, b] of [['bali', 'balitimur'], ['balitimur', 'bali']]) { const s = SITES.find((q) => q.id === a); spur(s, a, b, nearIdx(s, ...s.near[b])); } // the tunnel between Bali and Bali Timur, after all the others so that theirs stay where they are
carve(null, HT, DM, NI, XA, ZA, CELL, NX, NZ); clearBars(null);
export const spurTo = (id, to) => SPURS.find((L) => L.id === id && L.to === to), placeName = (id) => (id === 'puncak' ? 'Puncak dan Jakarta' : SITES.find((s) => s.id === id).name), parentOf = (id) => SPURS.find((L) => L.to === id)?.id;
export const tujuan = (L) => (L.id === 'banten' && L.to === 'puncak' ? 'Sukabumi' : placeName(L.to)); // the name on the signs of a side road: this one comes out on the coast of Sukabumi
export const _pit = {}; export function inPit(x, z) { const st = siteAt(x, z); if (st.kind !== 'track') return false; const l = siteLocate(x, z, _pit); if (!l || l.s < st.pit[0] || l.s > st.pit[1]) return false; const d = l.d * st.pitSide; return d > (st.plain ? st.hw + 4 * smooth(0, 18, Math.min(l.s - st.pit[0], st.pit[1] - l.s)) : 0) && d < WLIM[st.pitSide > 0 ? 1 : 0][l.i]; }

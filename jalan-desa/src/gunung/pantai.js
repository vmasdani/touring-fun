// New land north of the sea wall of PIK: Pulau Golf with its bridge, and the road through the Hutan Mangrove Angke Kapuk. Shapes, streets and heights only (drawn by golf.js).
// Nothing of this is in kota_data.js or in the height field HT of terrain.js: terr(), groundAt() and paved() there ask here first where z is above DARAT0.
import { smooth, lerp, noise } from '../road.js';
export const DARAT0 = 4281, G = 4, GB = 2.4, NAIK = 0.04; // south end of all this; height of the island and of the mangrove road; the asphalt lies this much above the ground
const TAU = Math.PI * 2, STEP = 2;
// ---------- outline of the island ---------- metres from the middle in each direction (a = atan2(dx, dz)); m: metres further in
export const PULAU = { x: -520, z: 4586, a: 352, b: 140 }; const RT = Array.from({ length: 721 }, (_, i) => { const a = (i / 720) * TAU, s = Math.abs(Math.sin(a)), c = Math.abs(Math.cos(a)); return Math.pow(s ** 3.4 + ((c * 352) / 140) ** 3.4, -1 / 3.4) * 352 * (1 + 0.022 * Math.sin(3 * a + 1) + 0.016 * Math.sin(5 * a + 4)); });
const rad = (a) => { const f = ((((a / TAU) % 1) + 1) % 1) * 720, i = Math.min(719, f | 0); return RT[i] + (RT[i + 1] - RT[i]) * (f - i); };
// the outline moved m metres in, as a closed line of n points
export function tepi(m, n = 180) { const Q = []; for (let i = 0; i < n; i++) { const a = (i / n) * TAU, r = rad(a), r1 = rad(a + 0.01), r0 = rad(a - 0.01), x = PULAU.x + Math.sin(a) * r, z = PULAU.z + Math.cos(a) * r, tx = Math.sin(a + 0.01) * r1 - Math.sin(a - 0.01) * r0, tz = Math.cos(a + 0.01) * r1 - Math.cos(a - 0.01) * r0, l = Math.hypot(tx, tz); const u = -tz / l, v = tx / l, q = u * Math.sin(a) + v * Math.cos(a) > 0 ? -m : m; Q.push([x + u * q, z + v * q]); } return Q; }
export const diPulau = (x, z) => { const dx = x - PULAU.x, dz = z - PULAU.z; return Math.abs(dx) < 385 && Math.abs(dz) < 156 && Math.hypot(dx, dz) < rad(Math.atan2(dx, dz)); };
// ---------- streets ---------- { id, hw, closed, x, z, y, h, n, step, w: half width at each sample, buka: [open mouth at the start, at the end] }
export const RUAS = [];
function halus(P, closed) { // corner points [x, z, radius] to a line
  const Q = [], n = P.length; for (let i = 0; i < n; i++) { const b = P[i]; if (!closed && (i === 0 || i === n - 1)) { Q.push([b[0], b[1]]); continue; } const a = P[(i + n - 1) % n], c = P[(i + 1) % n], r = b[2] || 0; if (!r) { Q.push([b[0], b[1]]); continue; } let ux = a[0] - b[0], uz = a[1] - b[1], vx = c[0] - b[0], vz = c[1] - b[1]; const lu = Math.hypot(ux, uz), lv = Math.hypot(vx, vz), th = Math.acos((ux * vx + uz * vz) / lu / lv), t = Math.min(r / Math.tan(th / 2), lu * 0.49, lv * 0.49); ux /= lu; uz /= lu; vx /= lv; vz /= lv; for (let j = 0; j <= 14; j++) { const q = j / 14, p = 1 - q; Q.push([b[0] + ux * t * p * p + vx * t * q * q, b[1] + uz * t * p * p + vz * t * q * q]); } } return Q; }
function ruas(id, hw, P, y, { closed = false, buka = [1, 1] } = {}) {
  const Q = halus(P, closed); if (closed) Q.push(Q[0]); const L = [0]; for (let i = 1; i < Q.length; i++) L.push(L[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])); const len = L.at(-1), n = Math.round(len / STEP) + (closed ? 0 : 1), step = len / (closed ? n : n - 1), R = { id, hw, closed, buka, n, step, len, k: RUAS.length, x: [], z: [], y: [], h: [], w: [] }; let j = 0;
  for (let i = 0; i < n; i++) { const s = i * step; while (j < L.length - 2 && L[j + 1] < s) j++; const f = (s - L[j]) / (L[j + 1] - L[j] || 1); R.x.push(Q[j][0] + (Q[j + 1][0] - Q[j][0]) * f); R.z.push(Q[j][1] + (Q[j + 1][1] - Q[j][1]) * f); }
  for (let t = 0; t < 3; t++) for (const A of [R.x, R.z]) { const B = A.slice(); for (let i = 0; i < n; i++) if (closed || (i && i < n - 1)) A[i] = (B[(i + n - 1) % n] + 2 * B[i] + B[(i + 1) % n]) / 4; }
  for (let i = 0; i < n; i++) { const a = closed ? (i + n - 1) % n : Math.max(0, i - 1), b = closed ? (i + 1) % n : Math.min(n - 1, i + 1); R.h.push(Math.atan2(R.x[b] - R.x[a], R.z[b] - R.z[a])); R.y.push(y(R.x[i], R.z[i])); const s = i * step; R.w.push(hw + (closed ? 0 : 5 * (buka[0] * (1 - smooth(3, 13, s)) + buka[1] * (1 - smooth(3, 13, len - s))))); } RUAS.push(R); return R;
}
export const JX = -540, JZ = [4322, 4451]; // the bridge: x of its middle, and where it leaves the sea wall and meets the island
// the hump is two easings; between them it is level, so the deck has no edge
const dek = (x, z) => lerp(lerp(4.956, 5 + NAIK, smooth(4287, 4298, z)) + 2.2 * smooth(4304, 4376, z), G + NAIK, smooth(4376, 4460, z));
const IN = 24, rataG = () => G + NAIK, KL = tepi(IN, 120); // the ring road runs 24 m from the water
const cincin = ruas('lingkar', 4.5, KL, rataG, { closed: true });
const potong = (x, up) => { let b = null; for (let i = 0; i < cincin.n; i++) { const d = Math.abs(cincin.x[i] - x); if ((cincin.z[i] > PULAU.z) === up && (!b || d < b[0])) b = [d, cincin.z[i]]; } return b[1]; }, potongX = (z) => { let b = null; for (let i = 0; i < cincin.n; i++) { const d = Math.abs(cincin.z[i] - z); if (cincin.x[i] > PULAU.x && (!b || d < b[0])) b = [d, cincin.x[i]]; } return b[1]; };
export const TX = -392, RZ = [4536, 4636]; ruas('jembatan', 5, [[JX, 4285], [JX, potong(JX, false) - 2.5]], dek);
ruas('tengah', 3.8, [[TX, potong(TX, false) + 2.5], [TX, potong(TX, true) - 2.5]], rataG); for (const z of RZ) ruas('rumah' + z, 3.5, [[TX + 2, z], [potongX(z) - 2.5, z]], rataG);
export const HENTI = { x: 1150, z: 4420, l: 30, w: 8.5 }; // the stop on the mangrove road: paved ground along its north side, where the boardwalk begins
const bakauY = (x, z) => lerp(5 + NAIK * smooth(4281, 4287, z), GB, smooth(4321, 4374, z)); ruas('bakau', 3.6, [[1006, 4281], [1006, 4420, 62], [1292, 4420, 62], [1292, 4281]], bakauY);
// The road to the airport leaves the mangrove road where that one bends south: straight on to a tunnel (side road 'bandara' of terrain.js: it is measured from x and the tunnel begins 96 m further, at MULUT.x).
// `sambung` joins it with the west leg, so that nobody has to turn back in the bend. baru: added later, see kosongLama. terus: [start, end] where the road goes on without a junction (auto steer).
export const BANDARA = { x: 1225, z: 4420, y: GB }, MULUT = { x: BANDARA.x + 96, z: BANDARA.z };
Object.assign(ruas('bandara', 4.2, [[BANDARA.x, BANDARA.z], [MULUT.x + 0.5, MULUT.z]], () => GB, { buka: [-0.12, 0] }), { baru: true, terus: [1, 1] }); Object.assign(ruas('sambung', 3.6, [[1292, 4352], [1292, BANDARA.z - 2.5]], bakauY, { buka: [0, 1] }), { baru: true, terus: [1, 0] });
export const PAPAN = [[1186, BANDARA.z - 5.9, Math.PI / 2, '↑'], [1297.4, 4368, 0, '↑'], [1292, BANDARA.z + 6.6, 0, '←']]; // signs: [x, z, heading of the rider who reads it, arrow]
export const depanPapan = (x, z) => PAPAN.some(([a, b, h]) => { const f = (a - x) * Math.sin(h) + (b - z) * Math.cos(h), w = -(x - a) * Math.cos(h) + (z - b) * Math.sin(h); return f > -2.5 && f < 20 && Math.abs(w) < 4; }); // no trees in front of them
// the hill over the tunnel, metres above the sea; only drawn (golf.js), the rider never gets there
export const bukit = (x, z) => { const u = x - MULUT.x, w = Math.abs(z - MULUT.z); return -1 + 13.4 * smooth(0.6, 6 + Math.max(0, w - 13) * 1.2, u) * (1 - smooth(13, 44, w + 3 * noise(x / 9, z / 9))) * (1 - smooth(44, 86, u + 5 * noise(x / 11 + 4, z / 11))); };
// ---------- which street is under a point ----------
const C = 16, kotak = new Map(), key = (a, b) => a * 4096 + b; for (const R of RUAS) for (let i = 0; i < R.n; i++) { const k = key(Math.floor(R.x[i] / C), Math.floor(R.z[i] / C)); (kotak.get(k) || kotak.set(k, []).get(k)).push([R, i]); }
// the nearest street, one entry per street with `semua`: { R, i, d (metres to the right), out (metres outside its edge, negative on it), t (metres from its start), y, h }
export function ruasDekat(x, z, semua) {
  const O = semua && []; let b = null; if (!(z > DARAT0 - 2) || x > 1330 || x < -900) return O || null; const a0 = Math.floor(x / C), b0 = Math.floor(z / C), T = new Map();
  for (let a = a0 - 1; a <= a0 + 1; a++) for (let c = b0 - 1; c <= b0 + 1; c++) for (const [R, i] of kotak.get(key(a, c)) || []) { const q = (R.x[i] - x) ** 2 + (R.z[i] - z) ** 2, o = T.get(R); if (!o || q < o[1]) T.set(R, [i, q]); }
  for (const [R, [i]] of T) { const h = R.h[i], dx = x - R.x[i], dz = z - R.z[i], f = dx * Math.sin(h) + dz * Math.cos(h), d = -dx * Math.cos(h) + dz * Math.sin(h), n = Math.max(0, Math.min(R.n - 1, R.closed ? i : i + Math.sign(f))), u = Math.min(1, Math.abs(f) / R.step), w = R.w[i] + (R.w[n] - R.w[i]) * u, lewat = !R.closed && ((i === 0 && f < 0) || (i === R.n - 1 && f > 0)) ? Math.abs(f) : 0, e = { R, i, d, t: i * R.step + f, h, y: R.y[i] + (R.y[n] - R.y[i]) * u, out: Math.max(Math.abs(d) - w, lewat) }; if (O) O.push(e); if (!b || e.out < b.out) b = e; }
  return O || b;
}
const henti = (x, z) => Math.max(Math.abs(x - HENTI.x) - HENTI.l / 2, HENTI.z + 2 - z, z - HENTI.z - 3.6 - HENTI.w); // metres outside the stop
// ---------- golf ---------- holes: tee, bends, green; width of the fairway. Ponds [x, z, a, b, turn], bunkers [x, z, a, b, turn]
export const LUBANG = [{ p: [[-436, 4502], [-520, 4512], [-610, 4500], [-676, 4512]], w: 13 }, { p: [[-706, 4500], [-770, 4524], [-806, 4580], [-792, 4640]], w: 12 }, { p: [[-770, 4672], [-690, 4660], [-610, 4676], [-548, 4666]], w: 13 }, { p: [[-520, 4682], [-460, 4668], [-424, 4640]], w: 10 }, { p: [[-428, 4606], [-500, 4590], [-590, 4604], [-664, 4584], [-716, 4604]], w: 14 }, { p: [[-742, 4570], [-690, 4548], [-600, 4552], [-500, 4550], [-440, 4556]], w: 12 }];
export const KOLAM = [[-640, 4632, 30, 11, 0.2], [-560, 4574, 24, 8, -0.3], [-752, 4604, 13, 20, 0.2], [-478, 4630, 20, 10, 0.5], [-300, 4586, 40, 12, 0.05]], PASIR = LUBANG.flatMap(({ p }, i) => { const g = p.at(-1), q = p.at(-2), l = Math.hypot(g[0] - q[0], g[1] - q[1]), ux = (g[0] - q[0]) / l, uz = (g[1] - q[1]) / l, s = i % 2 ? 1 : -1; return [[g[0] - ux * 7 - uz * 15 * s, g[1] - uz * 7 + ux * 15 * s, 6.5, 4, i], [g[0] - ux * 16 + uz * 13 * s, g[1] - uz * 16 - ux * 13 * s, 5, 3.4, i * 2], [p[1][0] - uz * 17 * s, p[1][1] + ux * 17 * s, 7, 4, i + 1]]; });
export const elips = ([a, b, p, q, r], x, z) => { const c = Math.cos(r), s = Math.sin(r), dx = x - a, dz = z - b; return Math.hypot((dx * c - dz * s) / p, (dx * s + dz * c) / q); };
export const keGaris = (P, x, z) => { let m = 1e9; for (let i = 1; i < P.length; i++) { const [a, b] = P[i - 1], [c, d] = P[i], u = c - a, v = d - b, t = Math.max(0, Math.min(1, ((x - a) * u + (z - b) * v) / (u * u + v * v))); m = Math.min(m, Math.hypot(x - a - u * t, z - b - v * t)); } return m; };
// ---------- ground of the island ---------- a grid of 6 m; level near the streets, the water and the houses, low mounds on the golf course, basins for the ponds
export const TS = 6, T0 = [-882, 4434], TN = [122, 52], TH = new Float32Array(TN[0] * TN[1]);
for (let j = 0; j < TN[1]; j++) for (let i = 0; i < TN[0]; i++) { const x = T0[0] + i * TS, z = T0[1] + j * TS, r = ruasDekat(x, z), jauh = r ? r.out : 16; let h = 0; if (x < TX && diPulau(x, z)) { const g = Math.min(...LUBANG.map(({ p }) => Math.hypot(x - p.at(-1)[0], z - p.at(-1)[1]))), dx = (x - PULAU.x) / 326, dz = (z - PULAU.z) / 114, dalam = Math.min(1 - Math.abs(dx), 1 - Math.abs(dz)); h = (1.8 * smooth(0.42, 0.72, noise(x / 34 + 3, z / 30)) + 0.5 * noise(x / 13, z / 13)) * smooth(6, 15.5, jauh) * smooth(0.02, 0.18, dalam) * (0.35 + 0.65 * smooth(9, 24, g)); } for (const k of KOLAM) { const e = elips(k, x, z); if (e < 1.9) h = lerp(-1.4, h * smooth(1.2, 1.9, e), smooth(0.7, 1.16, e)); } TH[j * TN[0] + i] = G + h; }
const tanah = (x, z) => { const a = Math.min(TN[0] - 1.001, Math.max(0, (x - T0[0]) / TS)), b = Math.min(TN[1] - 1.001, Math.max(0, (z - T0[1]) / TS)), i = a | 0, j = b | 0, u = a - i, v = b - j, q = j * TN[0] + i, A = TH[q], B = TH[q + 1], D = TH[q + TN[0]], E = TH[q + TN[0] + 1]; return u + v < 1 ? A + (B - A) * u + (D - A) * v : E + (D - E) * (1 - u) + (B - E) * (1 - v); }; // the same two triangles as the drawn grid
// ---------- mangrove ---------- metres inside the edge of the forest, roughly; the boardwalk and its look-out
export const hutanBakau = (x, z) => { const dx = (x - 1152) / 200, dz = (z - 4432) / 118, r = Math.pow(Math.abs(dx) ** 3 + Math.abs(dz) ** 3, 1 / 3) + (noise(x / 30, z / 30) - 0.5) * 0.24; return z < 4326 || x > 1353 ? -9 : (1 - r) * 118; };
export const TITIAN = { y: 2.75, w: 1.15, p: [[1150, 4431.8], [1150, 4448], [1131, 4462], [1131, 4482], [1150, 4500], [1176, 4494], [1180, 4470], [1164, 4452], [1150, 4448]] }, MENARA = { x: 1131, z: 4493, y: 8.6, s: 2.7 };
export const kosongBakau = (x, z) => { const r = ruasDekat(x, z), a = r ? r.out : 14; return Math.min(a, henti(x, z), keGaris(TITIAN.p, x, z) - TITIAN.w, Math.hypot(x - MENARA.x, z - MENARA.z) - 4); }; // metres of free ground around a point
// the same without the road to the airport: what grew there before keeps its random numbers (golf.js)
export const kosongLama = (x, z) => { let a = 14; for (const q of ruasDekat(x, z, true)) if (!q.R.baru) a = Math.min(a, q.out); return Math.min(a, henti(x, z), keGaris(TITIAN.p, x, z) - TITIAN.w, Math.hypot(x - MENARA.x, z - MENARA.z) - 4); };
// ---------- answers for terrain.js ----------
// height of the new ground, or null where there is none (the sea, or the old land beside a mouth)
export function pantaiY(x, z) {
  if (!(z > DARAT0)) return null; if (x < -160) { if (x < -885) return null; } else if (x < 940 || x > 1345) return null;
  const r = ruasDekat(x, z); if (r && r.out <= 0.25 && !(r.R.id === 'jembatan' && z < 4287)) return r.y; const pulau = x < 0 && diPulau(x, z);
  if (pulau) { const t = tanah(x, z); return r && r.out < 1.4 ? lerp(r.y, t, smooth(0.25, 1.4, r.out)) : t; }
  if (r && r.R.id === 'jembatan') return z > JZ[0] - 1 ? (r.out < 0.9 ? r.y : null) : z > 4287 && r.out < 1.4 ? lerp(r.y, 5, smooth(0.25, 1.4, r.out)) : null;
  if (x > 0) { const h = henti(x, z); if (h < 0.4) return GB + NAIK; if (r && r.out < 1.3 && z > 4318) return r.y; if (keGaris(TITIAN.p, x, z) < TITIAN.w + 0.2 && z > 4430) return TITIAN.y; }
  return null;
}
export const pantaiKeras = (x, z) => { if (!(z > DARAT0)) return false; const r = ruasDekat(x, z); return !!(r && r.out < 0.3) || henti(x, z) < 0.3; }; // asphalt or paving under the wheels
export const mulut = (x, z) => { const r = ruasDekat(x, z); return r && (r.R.id === 'jembatan' || r.R.id === 'bakau') ? r.out : 14; }; // metres outside the two streets that begin on the old land
export const BUKAAN = [[JX, 5.6], [1006, 4.4], [1292, 4.4]]; // openings in the wall along the sea: [x, half width]
// the colour of the map, or null
export function warnaPeta(x, z) { if (!(z > DARAT0)) return null; const r = ruasDekat(x, z); if (r && r.out < 0.5) return [204, 204, 196]; if (diPulau(x, z)) return KOLAM.some((k) => elips(k, x, z) < 1) ? [58, 104, 128] : x < TX ? [118, 158, 92] : [140, 150, 124]; return x > 900 && hutanBakau(x, z) > 0 ? [58, 100, 66] : null; }

// Road centreline, route sections and terrain heights. s = metres along the road, d = metres to the right of the centreline.
import * as THREE from 'three';
export const LEN = 7300, FINISH = 7080, DS = 2;
export const SECTIONS = [
  { at: 0, type: 'desa', name: 'Desa Sukamaju', hw: 3.7 },
  { at: 620, type: 'sawah', name: 'Sawah Girang', hw: 3.7 },
  { at: 1650, type: 'bukit', name: 'Tanjakan Cimanuk', hw: 7.2 },
  { at: 2850, type: 'desa', name: 'Desa Karangjati', hw: 3.9 },
  { at: 3300, type: 'kebun', name: 'Kebun Kelapa', hw: 3.7 },
  { at: 4180, type: 'jembatan', name: 'Kali Progo', hw: 3.9 },
  { at: 4360, type: 'pasar', name: 'Pasar Wanasari', hw: 4.1 },
  { at: 4860, type: 'sawah', name: 'Sawah Hilir', hw: 3.7 },
  { at: 5650, type: 'bukit', name: 'Bukit Tirta', hw: 7.2 },
  { at: 6680, type: 'desa', name: 'Desa Tirtasari', hw: 3.9 },
];
export const RIVER = 4270;
export const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
export function rng(seed) { let r = (seed * 48271 + 11) % 2147483647 || 1; return () => (r = (r * 16807) % 2147483647) / 2147483647; }
function hash(i, j) { const x = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return x - Math.floor(x); }
export function noise(x, y) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  return lerp(lerp(hash(i, j), hash(i + 1, j), u), lerp(hash(i, j + 1), hash(i + 1, j + 1), u), v);
}
const S0 = -300, N = Math.ceil((LEN + 1100) / DS);
const X = new Float32Array(N), Y = new Float32Array(N), Z = new Float32Array(N), H = new Float32Array(N);
const heading = (s) => smooth(60, 500, s) * (0.62 * Math.sin(s / 205) + 0.3 * Math.sin(s / 83 + 1.1) + 0.12 * Math.sin(s / 520));
for (let i = 0, x = 0, z = 0; i < N; i++) {
  const s = S0 + i * DS; H[i] = heading(s); x += Math.sin(H[i]) * DS; z += Math.cos(H[i]) * DS; X[i] = x; Z[i] = z;
  Y[i] = 40 + 8 * Math.sin(s / 340 + 0.4) + 2.6 * Math.sin(s / 121 + 1);
}
const at = (A, s) => { const f = Math.min(N - 2, Math.max(0, (s - S0) / DS)), i = f | 0; return A[i] + (A[i + 1] - A[i]) * (f - i); };
export const head = (s) => at(H, s), elev = (s) => at(Y, s);
export const curv = (s) => (at(H, s + 4) - at(H, s - 4)) / 8;
export const grade = (s) => (at(Y, s + 3) - at(Y, s - 3)) / 6;
export function pos(s, d, y = 0, out = new THREE.Vector3()) {
  const h = at(H, s); return out.set(at(X, s) - Math.cos(h) * d, at(Y, s) + y, at(Z, s) + Math.sin(h) * d);
}
export function secIndex(s) { let i = 0; while (i < SECTIONS.length - 1 && SECTIONS[i + 1].at <= s) i++; return i; }
export const section = (s) => SECTIONS[secIndex(s)];
export function halfWidth(s) { const i = secIndex(s), c = SECTIONS[i], p = SECTIONS[Math.max(0, i - 1)]; return lerp(p.hw, c.hw, smooth(c.at, c.at + 90, s)); }
export const SHOULDER = 1.5;
export const four = (s) => halfWidth(s) > 6.2;
// terrain height relative to the road for one section type; a = distance outside the shoulder
function typeH(type, s, d, a) {
  const side = d < 0 ? 0 : 7.3;
  const n = noise(s / 95 + side, side) , m = noise(s / 23, a / 14 + side);
  if (type === 'bukit') {
    const up = 0.35 + 1.0 * n; // mostly cut slopes, like the reference photo
    return (smooth(1.5, 34, a) * 15 + smooth(25, 140, a) * 26) * up + (m - 0.5) * 2.4 * smooth(3, 16, a) - 0.25 * smooth(0, 1.2, a) * (1 - smooth(1.4, 3.5, a));
  }
  if (type === 'sawah') return -1.0 * smooth(0.4, 3, a) - (a > 24 ? 0.45 : 0) - (a > 50 ? 0.45 : 0) + smooth(95, 150, a) * 8 * n;
  if (type === 'kebun') return (m - 0.5) * 1.6 * smooth(3, 20, a) + smooth(20, 140, a) * 14 * (n - 0.25) - 0.2 * smooth(0, 1.2, a) * (1 - smooth(1.4, 3.5, a));
  return (m - 0.5) * 0.5 * smooth(12, 30, a) + smooth(45, 150, a) * 9 * n;
}
export function ground(s, d) {
  const e = halfWidth(s) + SHOULDER, a = Math.abs(d) - e;
  const i = secIndex(s), c = SECTIONS[i], p = SECTIONS[Math.max(0, i - 1)], t = smooth(c.at - 0, c.at + 90, s);
  let h = a <= 0 ? -0.16 : lerp(t < 1 ? typeH(p.type, s, d, a) : 0, typeH(c.type, s, d, a), t) - 0.1;
  const r = Math.abs(s - RIVER - d * 0.12); // river valley, also below the deck
  if (r < 60) h = lerp(-8.6, h, smooth(24, 46, r));
  return h;
}

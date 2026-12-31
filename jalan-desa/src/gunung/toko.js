// Invented roadside brands: the ESPEBEU petrol station and the MAMPIRMART shop. Names, colours and shapes are our own, not those of real chains.
import * as THREE from 'three';
import { Geo, stoneMesh } from './landmarks.js';
import { letters } from './tanda.js';
import { pos, halfW, terr, SH } from './terrain.js';
const c3 = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; }, WHITE = c3('#f1f0ea'), RED = c3('#c8242b'), GREY = c3('#8e9091'), DARK = c3('#23272a'), CONC = c3('#a7a49b'), STEEL = c3('#c4c8ca');
// m = { x, y, z, yaw }: level ground, front toward the road (+z)
function site(m, host) {
  const s = Math.sin(m.yaw), c = Math.cos(m.yaw), y = m.y - 0.13, at = (a, b) => [m.x + c * a + s * b, m.z - s * a + c * b];
  return { g: new Geo(), text: (t, a, h, b, ry, o) => { const l = letters(t, { depth: 0.1, ...o }), [x, z] = at(a, b); l.position.set(x, y + h, z); l.rotation.y = m.yaw + ry; host.add(l, 700); l.updateMatrix(); }, solid: (a, b, r) => host.solid(...at(a, b), r), done(g) { const o = stoneMesh(g.build()); o.position.set(m.x, y, m.z); o.rotation.y = m.yaw; host.add(o, 1400); o.updateMatrix(); } };
}
export function station(host, m) {
  const { g, text, solid, done } = site(m, host); g.box(30, 0.3, 19, 0, -0.3, 0, CONC); for (const k of [-1, 1]) g.box(7, 0.3, 7, k * 10, -0.31, 11.5, CONC);
  g.box(21, 1.1, 11, 0, 5.1, 1.5, WHITE); g.box(21.2, 0.5, 11.2, 0, 5.1, 1.5, RED); g.box(20.4, 0.06, 10.4, 0, 5.03, 1.5, c3('#ffffff')); for (const x of [-7, 0, 7]) for (const z of [-1.2, 4.2]) g.box(0.45, 5.2, 0.45, x, 0, z, WHITE);
  for (const x of [-7, 0, 7]) { g.box(1.3, 0.2, 7.2, x, 0, 1.5, c3('#d9d6cc')); for (const z of [0.2, 2.8]) { g.box(0.62, 1.75, 1.05, x, 0.2, z, WHITE); g.box(0.66, 0.5, 1.09, x, 0.2, z, RED); g.box(0.66, 0.22, 1.09, x, 1.8, z, RED); for (const k of [-1, 1]) { g.box(0.03, 0.4, 0.7, x + k * 0.33, 1.28, z, DARK); for (const [o, col] of [[-0.3, '#1c8a4a'], [0, '#1d5fb0'], [0.3, '#e0a21a']]) { g.box(0.12, 0.3, 0.1, x + k * 0.38, 0.86, z + o, c3(col)); g.cyl(0.018, 0.018, 0.75, x + k * 0.42, 0.3, z + o, DARK, 5); } } solid(x, z, 0.75); } g.cyl(0.13, 0.13, 0.9, x, 0.2, 5, c3('#e3a51b'), 8); g.cyl(0.13, 0.13, 0.9, x, 0.2, -2, c3('#e3a51b'), 8); solid(x, 5, 0.35); solid(x, -1.6, 0.4); }
  g.box(15, 3.7, 4.6, -2, 0, -7, WHITE); g.box(15.4, 0.7, 5, -2, 3.5, -7, RED); g.box(8, 2.5, 0.1, -4.6, 0.35, -4.66, c3('#4f6b78')); for (const x of [-8.6, -6.6, -4.6, -2.6, -0.6]) g.box(0.1, 2.6, 0.14, x, 0.3, -4.64, STEEL); for (const x of [2, 4]) g.box(1, 2.2, 0.1, x, 0.05, -4.66, c3('#2f6f93')); for (let x = -8; x <= 4; x += 3) solid(x, -7, 2.3); g.box(1.2, 1.5, 0.9, 7.6, 0, -6.6, c3('#d8412f')); g.box(1.4, 0.12, 1.1, 7.6, 1.5, -6.6, WHITE); solid(7.6, -6.6, 0.8);
  // price tower beside the entrance
  g.box(2.5, 2.7, 0.75, 14.4, -0.2, 7.6, RED); g.box(2.5, 3.9, 0.75, 14.4, 2.5, 7.6, WHITE); g.box(2.6, 0.12, 0.85, 14.4, 2.45, 7.6, STEEL); g.box(2.6, 0.2, 0.85, 14.4, 6.4, 7.6, STEEL); solid(14.4, 7.6, 1.3);
  for (const f of [0, Math.PI]) { const k = f ? -1 : 1; text('ESPEBEU', 14.4, 3.1, 7.6 + k * 0.4, f, { h: 0.6, max: 2.3, col: '#b3161d', depth: 0.05 }); }
  text('ESPEBEU', 0, 5.62, 7.05, 0, { h: 0.42, max: 8, col: '#c8242b', depth: 0.1 }); for (const k of [-1, 1]) text('ESPEBEU', k * 10.55, 5.62, 1.5, (k * Math.PI) / 2, { h: 0.4, max: 6, col: '#c8242b' });
  [['BENSIN 90', 1.75], ['BENSIN 92', 1.1], ['SOLAR', 0.45]].forEach(([t, h]) => text(t, 14.4, h, 8.0, 0, { h: 0.3, max: 2.1, col: '#ffffff', depth: 0.04 })); text('TOILET', 3, 2.55, -4.58, 0, { h: 0.24, max: 2, col: '#1d5fb0', depth: 0.03 }); text('ISI DULU BARU JALAN', -4.6, 3.62, -4.44, 0, { h: 0.4, max: 7, col: '#ffffff', depth: 0.05 }); done(g);
}
export function mart(host, m) {
  const { g, text, solid, done } = site(m, host), TEAL = c3('#0f8f86'), ORANGE = c3('#ef8a1d'), W2 = c3('#e8e6dd'); g.box(17, 0.3, 14, 0, -0.3, 2, CONC); g.box(13, 0.2, 1.8, 0, 0, -0.1, c3('#c9c2b2'));
  g.box(13, 4.3, 8.4, 0, -0.1, -5, W2); g.box(13.4, 1.35, 0.5, 0, 3.15, -0.75, TEAL); g.box(13.45, 0.22, 0.54, 0, 3.15, -0.75, ORANGE); g.box(13.45, 0.12, 0.54, 0, 4.4, -0.75, WHITE); for (const k of [-1, 1]) g.box(0.4, 1.35, 8.4, k * 6.6, 3.15, -5, TEAL);
  g.box(11.6, 2.6, 0.1, 0, 0.3, -0.76, c3('#39474d')); const goods = ['#d8412f', '#efc21d', '#2a7fc4', '#3aa655', '#f4f4f0', '#ef8a1d']; let q = 5; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 26; i++) for (let j = 0; j < 3; j++) { const x = -5.5 + i * 0.44; if (Math.abs(x) < 1.15) continue; g.box(0.34, 0.34, 0.05, x, 0.55 + j * 0.62, -0.7, c3(goods[Math.floor(r() * 6)])); } for (const x of [-5.8, -3.5, -1.15, 0, 1.15, 3.5, 5.8]) g.box(0.1, 2.7, 0.16, x, 0.2, -0.7, STEEL); g.box(1.9, 0.5, 0.06, -3.4, 2.25, -0.66, c3('#efc21d'));
  g.box(12.4, 0.08, 1.7, 0, 3, 0.2, c3('#5d6a6e')); for (const x of [-6, 6]) g.cyl(0.06, 0.06, 3, x, 0, 0.95, STEEL, 6); g.box(1.1, 0.8, 0.4, 5.2, 4.5, -2, STEEL); for (const x of [-4.4, 0, 4.4]) solid(x, -4.2, 3.4);
  g.cyl(0.09, 0.11, 5.4, 7.6, -0.2, 6.6, STEEL, 8); g.box(2.3, 1.2, 0.3, 6.6, 3.9, 6.6, TEAL); g.box(2.34, 0.24, 0.34, 6.6, 3.7, 6.6, ORANGE); solid(7.6, 6.6, 0.3);
  text('MAMPIRMART', 0, 3.6, -0.48, 0, { h: 0.66, max: 9, col: '#ffffff', depth: 0.08 }); for (const f of [0, Math.PI]) text('MAMPIRMART', 6.6, 4.35, 6.6 + (f ? -0.17 : 0.17), f, { h: 0.4, max: 2.1, col: '#ffffff', depth: 0.03 }); text('BUKA 24 JAM', -3.4, 2.38, -0.62, 0, { h: 0.24, max: 1.7, col: '#b3161d', depth: 0.02 }); done(g);
}

// Food stalls and small shops from Sketchfab (see CREDITS.md): width along the road and depth, in metres
export const WARUNG = { warung: [9, 5.3], kayu: [5.6, 5.2], toko: [6.6, 8.2], padang: [7.6, 6.1], bakso: [5.4, 9.7], lele: [7.2, 4] };
export const LOCAL = { puncak: ['warung', 'toko', 'kayu', 'bakso'], subang: ['warung', 'toko', 'padang', 'bakso'], dieng: ['kayu', 'warung', 'toko'], jogja: ['bakso', 'toko', 'padang', 'warung'], bromo: ['kayu', 'warung', 'toko'], bali: ['warung', 'toko', 'kayu'], lombok: ['kayu', 'toko', 'lele', 'padang'], banyuwangi: ['warung', 'toko', 'bakso', 'kayu'], banten: ['warung', 'toko', 'padang', 'bakso'] };
LOCAL.malang = ['bakso', 'warung', 'toko', 'kayu'];
LOCAL.balitimur = ['warung', 'kayu', 'toko'];
LOCAL.lawu = ['warung', 'kayu', 'bakso', 'toko'];
LOCAL.pangandaran = ['warung', 'bakso', 'toko', 'kayu'];
LOCAL.merbabu = ['kayu', 'warung', 'toko', 'bakso'];
LOCAL.ciletuh = ['warung', 'bakso', 'toko', 'kayu'];
LOCAL.pacitan = ['warung', 'bakso', 'kayu', 'toko'];
LOCAL.suramadu = ['bakso', 'warung', 'toko', 'lele'];
LOCAL.lampung = ['warung', 'bakso', 'toko', 'kayu'];
LOCAL.toba = ['kayu', 'warung', 'toko', 'padang'];
LOCAL.sumbar = ['padang', 'warung', 'toko', 'padang'];
LOCAL.sabang = ['warung', 'kayu', 'toko', 'warung'];
LOCAL.aceh = ['warung', 'kayu', 'bakso', 'toko'];
LOCAL.tulungagung = ['warung', 'bakso', 'kayu', 'toko'];
LOCAL.maninjau = ['padang', 'warung', 'toko', 'kayu'];
LOCAL.medan = ['warung', 'toko', 'padang', 'bakso'];
// Puts one beside the road with its front `off` metres from the shoulder. Returns false where the ground is too uneven or taken; the caller then builds a plain stall.
const shops = []; // [x, z, yaw, width, depth] of every warung placed so far
// true inside a warung and on the ground in front of it, where nothing should grow
export const doorway = (x, z) => shops.some(([a, b, h, w, l]) => { const dx = x - a, dz = z - b; if (dx * dx + dz * dz > 170) return false; const u = Math.cos(h) * dx - Math.sin(h) * dz, v = Math.sin(h) * dx + Math.cos(h) * dz; return Math.abs(u) < w / 2 + 1 && v > -l / 2 - 0.6 && v < l / 2 + 5; });
export function warung(kind, s, side, off, { items, solid, free, P }) {
  const [w, l] = WARUNG[kind], p = pos(s, side * (halfW(s) + SH + off + l / 2)), c = pos(s, 0), yaw = Math.atan2(c.x - p.x, c.z - p.z), S = Math.sin(yaw), C = Math.cos(yaw), at = (a, b) => [p.x + C * a + S * b, p.z - S * a + C * b];
  if (shops.some((q) => { const d = Math.hypot(q[0] - p.x, q[1] - p.z); return d > 0.01 && d < (w + q[3]) / 2 + 1.2; })) return true; // no room: leave the place empty
  if (!free(p.x, p.z, l / 2 + 0.8)) return false; let lo = 1e9, hi = -1e9; for (const a of [-w / 2, 0, w / 2]) for (const b of [-l / 2, 0, l / 2]) { const [x, z] = at(a, b), y = terr(x, z); lo = Math.min(lo, y); hi = Math.max(hi, y); } if (hi - lo > 1.1 || Math.abs(hi - c.y) > 1.6) return false;
  if (!shops.some((q) => Math.hypot(q[0] - p.x, q[1] - p.z) < 0.01)) shops.push([p.x, p.z, yaw, w, l]); const y = hi + 0.04; P.at(new THREE.Vector3(p.x, y, p.z), yaw).box(0, lo - y - 0.5, 0, w - 0.3, y - lo + 0.5, l - 0.3, 'conc', [0.72, 0.7, 0.66]);
  items.push({ type: 'w_' + kind, p: new THREE.Vector3(p.x, y, p.z), m: new THREE.Matrix4().makeRotationY(yaw).setPosition(p.x, y, p.z), parked: true }); const [fx, fz] = at(0, l / 2 - 1); items.push({ type: 'lampu', p: new THREE.Vector3(fx, 0, fz), m: new THREE.Matrix4().makeRotationY(yaw).setPosition(fx, y, fz) });
  for (const a of w > l ? [-w / 4, w / 4] : [0]) for (const b of l > w ? [-l / 4, l / 4] : [0]) solid(...at(a, b), Math.min(w, l) / 2); return true;
}

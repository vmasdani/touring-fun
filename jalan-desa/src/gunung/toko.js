// Invented roadside brands: the ESPEBEU petrol station and the MAMPIRMART shop. Names, colours and shapes are our own, not those of real chains.
import * as THREE from 'three';
import { Geo, stoneMesh } from './landmarks.js';
import { letters } from './tanda.js';
import { night } from './city.js';
import { pos, halfW, terr, SH } from './terrain.js';
import { JENIS } from './siluet.js';
const c3 = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; }, WHITE = c3('#f1f0ea'), RED = c3('#c8242b'), GREY = c3('#8e9091'), DARK = c3('#23272a'), CONC = c3('#a7a49b'), STEEL = c3('#c4c8ca');
// m = { x, y, z, yaw }: level ground, front toward the road (+z)
function site(m, host) {
  const s = Math.sin(m.yaw), c = Math.cos(m.yaw), y = m.y - 0.13, at = (a, b) => [m.x + c * a + s * b, m.z - s * a + c * b];
  return { g: new Geo(), text: (t, a, h, b, ry, o) => { const l = letters(t, { depth: 0.1, ...o }), [x, z] = at(a, b); l.position.set(x, y + h, z); l.rotation.set(0, m.yaw + ry, o.miring || 0); if (o.far) l.castShadow = false; /* small signs: hidden sooner, no shadow */ host.add(l, o.far || 700); l.updateMatrix(); }, solid: (a, b, r) => host.solid(...at(a, b), r), done(g) { const o = stoneMesh(g.build()); o.position.set(m.x, y, m.z); o.rotation.y = m.yaw; host.add(o, 1400); o.updateMatrix(); return o; } };
}
const LISTRIK = c3('#3a7862'), CAT = c3('#e6e8e0'); // the colour of everything electric: a calm green, neither ESPEBEU red nor MAMPIRMART teal
// Plug symbol of size k, standing against a wall (facing +z) or lying on the ground (read from +z)
const colok = (g, x, y, z, k, col, rebah) => { for (const [u, v, w, h] of [[-0.15, 0.24, 0.1, 0.28], [0.15, 0.24, 0.1, 0.28], [0, 0.14, 0.6, 0.12], [0, -0.14, 0.48, 0.28], [0, -0.26, 0.26, 0.12], [0, -0.6, 0.09, 0.34]]) rebah ? g.box(w * k, 0.015, h * k, x + u * k, y, z - (v + h / 2) * k, col) : g.box(w * k, h * k, 0.03, x + u * k, y + v * k, z, col); };
// Charging corner of ESPEBEU round (u, v): two posts on a kerb, a sign above them, a painted bay for two motorcycles in front
function isiDaya({ g, text, solid }, u, v) {
  g.box(3.7, 0.14, 0.8, u, 0, v, c3('#d9d6cc')); for (const k of [-1, 1]) { const x = u + k, tali = [[0.25, 0.92], [0.34, 0.6], [0.32, 0.36], [0.22, 0.3], [0.15, 0.42]]; g.box(0.4, 0.08, 0.32, x, 0.14, v, DARK); g.box(0.36, 1.24, 0.27, x, 0.2, v, CAT); g.box(0.4, 0.1, 0.32, x, 1.44, v, LISTRIK); g.box(0.37, 0.1, 0.28, x, 0.82, v, LISTRIK); g.box(0.27, 0.32, 0.03, x, 1.04, v + 0.135, DARK); g.box(0.19, 0.05, 0.01, x, 1.2, v + 0.153, c3('#7fa897')); colok(g, x, 0.55, v + 0.14, 0.3, LISTRIK);
    g.box(0.1, 0.2, 0.16, x + 0.22, 0.95, v + 0.02, DARK); g.box(0.07, 0.24, 0.07, x + 0.25, 0.9, v + 0.12, c3('#4a5054')); for (let i = 0; i < 4; i++) { const [a, b] = tali[i], [c, d] = tali[i + 1], l = Math.hypot(c - a, d - b); g.box(0.035, l + 0.02, 0.035, x + (a + c) / 2, (b + d - l - 0.02) / 2, v + 0.12, DARK, 0, 0, -Math.atan2(c - a, d - b)); } g.box(0.08, 2.9, 0.08, u + k * 1.62, 0, v - 0.24, STEEL); }
  g.box(3.5, 0.74, 0.1, u, 2.2, v - 0.24, LISTRIK); g.box(3.56, 0.05, 0.13, u, 2.94, v - 0.24, CAT); g.box(3.56, 0.05, 0.13, u, 2.16, v - 0.24, CAT); colok(g, u - 1.3, 2.59, v - 0.185, 0.52, CAT); text('ISI DAYA', u + 0.34, 2.4, v - 0.185, 0, { h: 0.36, max: 2.5, col: '#f1f2ec', depth: 0.03, far: 220 });
  g.box(2.8, 0.012, 2.4, u, 0, v + 1.75, LISTRIK); for (const x of [-1.4, 0, 1.4]) g.box(0.09, 0.022, 2.49, u + x, 0, v + 1.75, CAT); for (const z of [0.55, 2.95]) g.box(2.8, 0.022, 0.09, u, 0, v + z, CAT); for (const x of [-0.7, 0.7]) colok(g, u + x, 0.008, v + 1.75, 0.95, CAT, 1); for (let x = -1.4; x < 1.5; x += 0.7) solid(u + x, v, 0.5);
}
// Battery swap cabinet of MAMPIRMART: eight slots, five with a battery in (blue end cap, a handle, a status dot: green = full, amber = charging)
function tukarBaterai({ g, text, solid }, u, v) {
  const z = v + 0.35, BIRU = c3('#4b86a6'); g.box(1.24, 0.1, 0.72, u, 0, v, DARK); g.box(1.2, 1.7, 0.7, u, 0.1, v, c3('#b9bfc0')); g.box(1.5, 0.3, 0.2, u, 1.84, v + 0.2, LISTRIK); g.box(1.24, 0.05, 0.74, u, 1.79, v, LISTRIK); g.box(0.56, 0.26, 0.03, u - 0.24, 1.48, z, DARK); g.box(0.4, 0.04, 0.01, u - 0.26, 1.63, z + 0.018, c3('#7fa897')); colok(g, u + 0.33, 1.6, z, 0.24, LISTRIK);
  for (let i = 0; i < 8; i++) { const x = u + (i & 1 ? 0.28 : -0.28), y = 0.18 + (i >> 1) * 0.315; g.box(0.5, 0.265, 0.02, x, y, z, c3('#15191b')); if (i === 2 || i === 5 || i === 7) continue; g.box(0.4, 0.2, 0.08, x - 0.03, y + 0.03, z, BIRU); g.box(0.2, 0.05, 0.03, x - 0.03, y + 0.11, z + 0.05, DARK); g.box(0.045, 0.045, 0.02, x + 0.21, y + 0.11, z + 0.01, c3(i === 4 ? '#e0a21a' : '#4fbf6a')); }
  text('TUKAR BATERAI', u, 1.93, v + 0.305, 0, { h: 0.2, max: 1.4, col: '#f1f2ec', depth: 0.015, far: 120 }); solid(u, v, 0.7);
}
// Bensin eceran: somebody's own wooden rack with litre bottles, put a little crooked at the edge of the forecourt
function eceran({ g, text, solid }, u, v) {
  const r = 0.16, S = Math.sin(r), C = Math.cos(r), K = c3('#6d4c31'), K2 = c3('#85623f'), B = (w, h, d, a, y, b, col, rz = 0) => g.box(w, h, d, u + C * a + S * b, y, v - S * a + C * b, col, r, 0, rz); for (const k of [-1, 1]) { B(0.06, 0.95, 0.06, k * 0.56, 0, 0.18, K, k * 0.02); B(0.06, 1.78, 0.06, k * 0.56, 0, -0.18, K, 0.025); } B(1.22, 0.04, 0.46, 0, 0.4, 0, K2, 0.012); B(1.22, 0.04, 0.46, 0, 0.86, 0, K2, -0.015); B(1.2, 0.05, 0.03, 0, 1.0, -0.2, K); B(1.2, 0.05, 0.03, 0, 0.55, -0.2, K, 0.03);
  for (let i = 0; i < 13; i++) { const j = i > 5 ? 1 : 0, a = -0.47 + (j ? i - 6 : i) * 0.155, b = 0.09 + Math.sin(i * 7) * 0.03, x = u + C * a + S * b, z = v - S * a + C * b, y = j ? 0.895 : 0.44, col = c3(j ? ['#d2b23c', '#c9a935'][i & 1] : i < 4 ? '#8fa44c' : '#d2b23c'); g.cyl(0.052, 0.052, 0.2, x, y, z, col, 7); g.cyl(0.02, 0.052, 0.07, x, y + 0.2, z, col, 7); g.box(0.036, 0.07, 0.036, x, y + 0.26, z, c3('#cfd6c4')); g.box(0.044, 0.025, 0.044, x, y + 0.33, z, c3(j ? '#8a3a30' : '#3c4a52')); }
  B(1.5, 0.36, 0.03, 0.02, 1.42, -0.135, c3('#d9cfb2'), 0.045); text('BENSIN ECERAN', u + C * 0.02 - S * 0.115, 1.53, v - C * 0.115, r, { h: 0.2, max: 1.28, col: '#7c2f26', depth: 0.008, font: '700 190px Caveat,"Comic Sans MS",cursive', miring: 0.045, far: 120 }); solid(u, v, 0.6);
}
export function station(host, m) {
  const q = site(m, host), { g, text, solid, done } = q; g.box(30, 0.3, 19, 0, -0.3, 0, CONC); for (const k of [-1, 1]) g.box(7, 0.3, 7, k * 10, -0.31, 11.5, CONC);
  g.box(21, 1.1, 11, 0, 5.1, 1.5, WHITE); g.box(21.2, 0.5, 11.2, 0, 5.1, 1.5, RED); g.box(20.4, 0.06, 10.4, 0, 5.03, 1.5, c3('#ffffff')); for (const x of [-7, 0, 7]) for (const z of [-1.2, 4.2]) g.box(0.45, 5.2, 0.45, x, 0, z, WHITE);
  for (const x of [-7, 0, 7]) { g.box(1.3, 0.2, 7.2, x, 0, 1.5, c3('#d9d6cc')); for (const z of [0.2, 2.8]) { g.box(0.62, 1.75, 1.05, x, 0.2, z, WHITE); g.box(0.66, 0.5, 1.09, x, 0.2, z, RED); g.box(0.66, 0.22, 1.09, x, 1.8, z, RED); for (const k of [-1, 1]) { g.box(0.03, 0.4, 0.7, x + k * 0.33, 1.28, z, DARK); for (const [o, col] of [[-0.3, '#1c8a4a'], [0, '#1d5fb0'], [0.3, '#e0a21a']]) { g.box(0.12, 0.3, 0.1, x + k * 0.38, 0.86, z + o, c3(col)); g.cyl(0.018, 0.018, 0.75, x + k * 0.42, 0.3, z + o, DARK, 5); } } solid(x, z, 0.75); } g.cyl(0.13, 0.13, 0.9, x, 0.2, 5, c3('#e3a51b'), 8); g.cyl(0.13, 0.13, 0.9, x, 0.2, -2, c3('#e3a51b'), 8); solid(x, 5, 0.35); solid(x, -1.6, 0.4); }
  g.box(15, 3.7, 4.6, -2, 0, -7, WHITE); g.box(15.4, 0.7, 5, -2, 3.5, -7, RED); g.box(8, 2.5, 0.1, -4.6, 0.35, -4.66, c3('#4f6b78')); for (const x of [-8.6, -6.6, -4.6, -2.6, -0.6]) g.box(0.1, 2.6, 0.14, x, 0.3, -4.64, STEEL); for (const x of [2, 4]) g.box(1, 2.2, 0.1, x, 0.05, -4.66, c3('#2f6f93')); for (let x = -8; x <= 4; x += 3) solid(x, -7, 2.3); g.box(1.2, 1.5, 0.9, 7.6, 0, -6.6, c3('#d8412f')); g.box(1.4, 0.12, 1.1, 7.6, 1.5, -6.6, WHITE); solid(7.6, -6.6, 0.8);
  // price tower beside the entrance
  g.box(2.5, 2.7, 0.75, 14.4, -0.2, 7.6, RED); g.box(2.5, 3.9, 0.75, 14.4, 2.5, 7.6, WHITE); g.box(2.6, 0.12, 0.85, 14.4, 2.45, 7.6, STEEL); g.box(2.6, 0.2, 0.85, 14.4, 6.4, 7.6, STEEL); solid(14.4, 7.6, 1.3);
  for (const f of [0, Math.PI]) { const k = f ? -1 : 1; text('ESPEBEU', 14.4, 3.1, 7.6 + k * 0.4, f, { h: 0.6, max: 2.3, col: '#b3161d', depth: 0.05 }); }
  text('ESPEBEU', 0, 5.62, 7.05, 0, { h: 0.42, max: 8, col: '#c8242b', depth: 0.1 }); for (const k of [-1, 1]) text('ESPEBEU', k * 10.55, 5.62, 1.5, (k * Math.PI) / 2, { h: 0.4, max: 6, col: '#c8242b' });
  [['BENSIN 90', 1.75], ['BENSIN 92', 1.1], ['SOLAR', 0.45]].forEach(([t, h]) => text(t, 14.4, h, 8.0, 0, { h: 0.3, max: 2.1, col: '#ffffff', depth: 0.04 })); text('TOILET', 3, 2.55, -4.58, 0, { h: 0.24, max: 2, col: '#1d5fb0', depth: 0.03 }); text('ISI DULU BARU JALAN', -4.6, 3.62, -4.44, 0, { h: 0.4, max: 7, col: '#ffffff', depth: 0.05 }); isiDaya(q, -12.6, -4); done(g);
}
export function mart(host, m) {
  const L = site(m, host), { g, text, solid, done } = L, TEAL = c3('#0f8f86'), ORANGE = c3('#ef8a1d'), W2 = c3('#e8e6dd'); g.box(17, 0.3, 14, 0, -0.3, 2, CONC); g.box(13, 0.2, 1.8, 0, 0, -0.1, c3('#c9c2b2'));
  g.box(13, 4.3, 8.4, 0, -0.1, -5, W2); g.box(13.4, 1.35, 0.5, 0, 3.15, -0.75, TEAL); g.box(13.45, 0.22, 0.54, 0, 3.15, -0.75, ORANGE); g.box(13.45, 0.12, 0.54, 0, 4.4, -0.75, WHITE); for (const k of [-1, 1]) g.box(0.4, 1.35, 8.4, k * 6.6, 3.15, -5, TEAL);
  g.box(11.6, 2.6, 0.1, 0, 0.3, -0.76, c3('#39474d')); const goods = ['#d8412f', '#efc21d', '#2a7fc4', '#3aa655', '#f4f4f0', '#ef8a1d']; let q = 5; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 26; i++) for (let j = 0; j < 3; j++) { const x = -5.5 + i * 0.44; if (Math.abs(x) < 1.15) continue; g.box(0.34, 0.34, 0.05, x, 0.55 + j * 0.62, -0.7, c3(goods[Math.floor(r() * 6)])); } for (const x of [-5.8, -3.5, -1.15, 0, 1.15, 3.5, 5.8]) g.box(0.1, 2.7, 0.16, x, 0.2, -0.7, STEEL); g.box(1.9, 0.5, 0.06, -3.4, 2.25, -0.66, c3('#efc21d'));
  g.box(12.4, 0.08, 1.7, 0, 3, 0.2, c3('#5d6a6e')); for (const x of [-6, 6]) g.cyl(0.06, 0.06, 3, x, 0, 0.95, STEEL, 6); g.box(1.1, 0.8, 0.4, 5.2, 4.5, -2, STEEL); for (const x of [-4.4, 0, 4.4]) solid(x, -4.2, 3.4);
  g.cyl(0.09, 0.11, 5.4, 7.6, -0.2, 6.6, STEEL, 8); g.box(2.3, 1.2, 0.3, 6.6, 3.9, 6.6, TEAL); g.box(2.34, 0.24, 0.34, 6.6, 3.7, 6.6, ORANGE); solid(7.6, 6.6, 0.3);
  text('MAMPIRMART', 0, 3.6, -0.48, 0, { h: 0.66, max: 9, col: '#ffffff', depth: 0.08 }); for (const f of [0, Math.PI]) text('MAMPIRMART', 6.6, 4.35, 6.6 + (f ? -0.17 : 0.17), f, { h: 0.4, max: 2.1, col: '#ffffff', depth: 0.03 }); text('BUKA 24 JAM', -3.4, 2.38, -0.62, 0, { h: 0.24, max: 1.7, col: '#b3161d', depth: 0.02 }); tukarBaterai(L, 7.45, -1.2); eceran(L, -7.5, 5.4); done(g);
}

// ---------- motorcycle dealer ---------- (career mode sells its bikes here, karier.js; the building stands in every mode)
const pathKe = (d) => { // the points of an outline of siluet.js: M L H V Q and Z, large and small letters, as its drawings use them
  const T = d.match(/[a-zA-Z]|-?(?:\d*\.\d+|\d+)/g), P = []; let i = 0, c = 'M', x = 0, y = 0; const n = () => +T[i++]; while (i < T.length) { if (/[a-zA-Z]/.test(T[i])) c = T[i++]; const k = c.toLowerCase(), r = c === k; if (k === 'z') continue; if (k === 'h') x = n() + (r ? x : 0); else if (k === 'v') y = n() + (r ? y : 0); else { let a, b; if (k === 'q') { a = n() + (r ? x : 0); b = n() + (r ? y : 0); } const u = n() + (r ? x : 0), v = n() + (r ? y : 0); if (k === 'q') for (const t of [0.33, 0.67]) P.push([(1 - t) ** 2 * x + 2 * t * (1 - t) * a + t * t * u, (1 - t) ** 2 * y + 2 * t * (1 - t) * b + t * t * v]); x = u; y = v; if (k === 'm') c = r ? 'l' : 'L'; } P.push([x, y]); } return P;
};
const BENTUK = {}; // kind → parts of the drawing, read once: wheels, filled outlines, lines
const bentuk = (j) => (BENTUK[j] ||= (() => { const s = JENIS[j][2], R = [], I = [], G = []; for (const [, a] of s.matchAll(/<circle([^>]*)>/g)) { const v = (n) => +a.match(new RegExp(` ${n}="([^"]+)"`))[1]; if (v('cy') > 28) { if (R.length < 2) R.push([v('cx'), v('cy'), v('r')]); } else I.push([0, 1, 2, 3, 4, 5, 6, 7].map((k) => [v('cx') + Math.cos(k * 0.785) * v('r'), v('cy') + Math.sin(k * 0.785) * v('r')])); } for (const [, a] of s.matchAll(/<path([^>]*)>/g)) { if (a.includes('--kilat')) continue; const P = pathKe(a.match(/ d="([^"]+)"/)[1]); a.includes('fill="none"') ? G.push([P, +(a.match(/stroke-width="([^"]+)"/)?.[1] || 2.4)]) : I.push(P); } return { R, I, G, y0: Math.max(...R.map((r) => r[1] + r[2])) + 1.4, jok: I.length > 1 && j !== 'trail' && j !== 'naked' ? 0 : -1 }; })());
// a motorcycle out of the drawing of its kind (siluet.js), cut out and given a width: nose toward +x, standing on y; k: metres per unit of the drawing (0 thickness t: a flat emblem in one colour)
function motorT(g, j, x, y, z, ry, col, { k = 0.0285, t = 0 } = {}) {
  const b = bentuk(j), M = new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z), taruh = (G, c) => g.add(G, M, c), X = (u) => (u - 36) * k, Y = (v) => (b.y0 - v) * k, tebal = (P, w, c) => taruh(new THREE.ExtrudeGeometry(new THREE.Shape(P.map(([u, v]) => new THREE.Vector2(X(u), Y(v)))), { depth: w, bevelEnabled: false }).translate(0, 0, -w / 2), c);
  const HITAM = t ? col : c3('#1f2325'), ABU = t ? col : c3('#8f9698'); for (const [u, v, r] of b.R) { const q = new THREE.TorusGeometry((r - 0.3) * k, 1.7 * k, 5, 14); if (t) q.scale(1, 1, t / (3.4 * k)); taruh(q.translate(X(u), Y(v), 0), HITAM); if (!t) taruh(new THREE.CylinderGeometry(r * 0.42 * k, r * 0.42 * k, 0.09, 8).rotateX(Math.PI / 2).translate(X(u), Y(v), 0), ABU); }
  b.I.forEach((P, i) => tebal(P, t || (i === b.jok ? 0.21 : i > 1 ? 0.15 : 0.25), i === b.jok ? HITAM : i > 1 && !t ? ABU : col)); let bar = null; for (const [P, w] of b.G) for (let i = 1; i < P.length; i++) { const [a, c] = P[i - 1], [d, e] = P[i], l = Math.hypot(d - a, e - c) * k; taruh(new THREE.BoxGeometry(l + w * k * 0.6, w * k, t || 0.07).rotateZ(-Math.atan2(e - c, d - a)).translate((X(a) + X(d)) / 2, (Y(c) + Y(e)) / 2, 0), i === 1 && !t ? ABU : HITAM); if (a > 40 && (!bar || e < bar[1])) bar = [d, e]; }
  if (bar && !t) taruh(new THREE.BoxGeometry(0.07, 0.05, 0.62).translate(X(bar[0]), Y(bar[1]), 0), HITAM);
}
// What lies in the light of the showroom has 4 added to its colour: the material of the building takes it off again and lets these corners glow, a little by day and clearly at night. One mesh, no lamp
export const PAMERAN = new Map(); // area → { x, y, z, yaw, siluet, rak } of its dealer: the silhouettes on the platform with their price stands and the two outside, and the stands alone for the real bikes (pamer.js). Layer mask 0 hides one: `visible` belongs to the distance list of the area
const NYALA = (c, s = 1) => c.map((v) => 4 + v * s); let etalase = null;
const kaca = (m) => (etalase ||= (() => { const n = m.clone(), dasar = m.onBeforeCompile; n.onBeforeCompile = (s, r) => { dasar.call(n, s, r); s.uniforms.uMalam = night; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uMalam;').replace('#include <color_fragment>', 'float nyala=step(3.5,vColor.r); diffuseColor.rgb*=vColor.rgb-4.*nyala;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.93,.8)*nyala*(.16+.62*uMalam);'); }; n.customProgramCacheKey = () => 'etalase'; return n; })());
export function dealer(host, m) {
  const { g, text, solid, done } = site(m, { solid: (...a) => host.solid(...a), add: (o, far) => { if (o.material?.vertexColors) o.material = kaca(o.material); return host.add(o, far); } }), BIRU = c3('#566072'), BIRU2 = c3('#3c434f'), PASIR = c3('#d8b877'), W3 = c3('#e9e5da'), LANTAI = NYALA(c3('#b9b5aa')), DIND = NYALA(c3('#d9d3c4')), CAT = ['#8c3b35', '#d3cfc4', '#43627e', '#5b7350'].map(c3);
  g.box(17, 0.3, 14, 0, -0.3, 2, CONC); g.box(14, 0.14, 8.6, 0, 0, -5, W3); g.box(13.5, 0.02, 8, 0, 0.14, -5, LANTAI); for (const k of [-0.9, 0.9]) g.box(0.08, 0.012, 5.6, 2.6 + k, 0, 3.6, W3); /* a painted bay for the rider */
  // shell: a back wall, half of each side closed, the rest is glass, of which only the frames are built
  g.box(14, 4, 0.25, 0, 0, -9.1, W3); g.box(13.5, 3.5, 0.05, 0, 0.15, -8.95, DIND); for (const k of [-1, 1]) { g.box(0.25, 4, 4.4, k * 6.88, 0, -7, W3); g.box(0.05, 3.5, 4.3, k * 6.73, 0.15, -7, DIND); for (const z of [-4.75, -2.8]) g.box(0.1, 3.6, 0.1, k * 6.9, 0.1, z, BIRU2); g.box(0.1, 0.1, 4, k * 6.9, 2.95, -2.8, BIRU2); g.box(0.12, 0.25, 4, k * 6.9, 0.1, -2.8, BIRU2); }
  g.box(14, 0.06, 8.4, 0, 3.58, -5, DIND); g.box(14.6, 0.35, 9.2, 0, 3.64, -5, W3); for (const x of [-4.6, 0, 4.6]) g.box(0.22, 0.05, 6.4, x, 3.53, -4.8, NYALA([1, 1, 1], 1.7)); // ceiling with three strips of light
  for (const x of [-6.9, -4.35, -1.8, 0.75, 3.3, 5.1, 6.9]) g.box(0.11, 3.5, 0.13, x, 0.1, -0.8, BIRU2); g.box(13.9, 0.11, 0.12, 0, 2.95, -0.8, BIRU2); g.box(10.2, 0.25, 0.12, -1.8, 0.1, -0.8, BIRU2); g.box(0.06, 0.9, 0.06, 4.35, 0.9, -0.72, STEEL); // the door is the narrow bay at the right
  g.box(14.9, 1.3, 0.55, 0, 3.55, -0.7, BIRU); g.box(14.95, 0.14, 0.6, 0, 3.5, -0.7, PASIR); for (const k of [-1, 1]) { g.box(0.45, 1.3, 8.6, k * 7.22, 3.55, -5, BIRU); g.box(0.5, 0.14, 8.6, k * 7.22, 3.5, -5, PASIR); } g.box(13.4, 0.1, 1.7, 0, 3.42, 0.3, BIRU2);
  // inside: a low platform with four bikes of different kinds, each with its price on a stand (a mesh of their own, because pamer.js puts real ones there near the rider), helmets on two shelves, a counter
  const S4 = new Geo(), S3 = new Geo(), harga = (g, x) => { g.box(0.03, 0.75, 0.03, x + 0.98, 0.47, -1.85, STEEL); g.box(0.34, 0.24, 0.03, x + 0.98, 1.2, -1.84, NYALA(c3('#f3f0e6')), 0, -0.25); }; for (const x of [-4.9, -1.7, 1.5]) harga(S3, x);
  g.box(10, 0.3, 2.7, -1.7, 0.15, -2.9, NYALA(c3('#6d7485'))); g.box(10.05, 0.05, 2.75, -1.7, 0.42, -2.9, NYALA(PASIR)); ['bebek', 'skuter', 'fairing', 'trail'].forEach((j, i) => { const x = -5.3 + i * 2.45; motorT(S4, j, x, 0.47, -2.9, -0.5, NYALA(CAT[i])); harga(S4, x); });
  for (const y of [1.5, 2.25]) { g.box(6, 0.06, 0.4, -3.2, y, -8.75, NYALA(c3('#7d6a52'))); for (let i = 0; i < 9; i++) g.add(new THREE.SphereGeometry(0.16, 7, 5), new THREE.Matrix4().setPosition(-5.9 + i * 0.68, y + 0.2, -8.72), NYALA(c3(['#c9c5ba', '#3c4046', '#8a4a42', '#4d6b84', '#b39a5e'][(i * 2 + (y > 2 ? 3 : 0)) % 5])), false); } motorT(g, 'klasik', 3.4, 1.45, -8.9, 0, NYALA(BIRU), { k: 0.055, t: 0.08 }); g.box(2.6, 1.05, 0.7, 4.6, 0.15, -6.6, NYALA(c3('#7d6a52'))); g.box(2.75, 0.07, 0.85, 4.6, 1.2, -6.6, NYALA(W3)); g.box(0.5, 0.34, 0.05, 4.9, 1.34, -6.6, DARK);
  // outside: two bikes for a test ride, and a bike as the emblem on a post beside the way in
  motorT(S4, 'skuter', -5.6, 0, 3, -1.3, c3('#43627e')); motorT(S4, 'naked', -4.2, 0, 3, -1.3, c3('#a9853f')); solid(-5.6, 3, 0.75); solid(-4.2, 3, 0.75); for (const x of [-5.4, -2, 2, 5.4]) solid(x, -4.3, 3.5); solid(7.6, 5.4, 0.35);
  g.box(0.3, 5.6, 0.3, 7.6, -0.2, 5.4, BIRU2); g.box(2.7, 1.9, 0.24, 6.7, 3.9, 5.4, BIRU); g.box(2.74, 0.1, 0.28, 6.7, 3.82, 5.4, PASIR); for (const f of [0, 1]) motorT(g, 'klasik', 6.7, 4.2, 5.4 + (f ? -0.15 : 0.15), f * Math.PI, NYALA(c3('#e6dcc0')), { k: 0.032, t: 0.07 });
  text('DEALER MOTOR', 0, 3.86, -0.38, 0, { h: 0.68, max: 9, col: '#ece3cb', depth: 0.08 }); done(g); const siluet = done(S4), rak = done(S3); rak.layers.mask = 0; PAMERAN.set(host.st?.id || 'puncak', { ...m, siluet, rak });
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

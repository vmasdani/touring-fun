// Name signs of the areas: standing letters, a rock wall with letters (Dieng) and gates of temple stone across the road.
import * as THREE from 'three';
import { Geo, stoneMesh } from './landmarks.js';
import { rng } from '../road.js';
import { DS, W, SH, pos, head, terr } from './terrain.js';
const c3 = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
// Solid letters facing +z, standing on y = 0. h = height in metres, max = greatest width, col = one colour or one per letter.
export function letters(text, { h = 2, max = 99, col = '#f4f4f0', font = '900 150px "Arial Black",Arial,sans-serif', depth = 0.35 } = {}) {
  const c = document.createElement('canvas'), m = c.getContext('2d'); m.font = font; const w = m.measureText(text).width + 24; c.width = Math.min(2048, Math.ceil(w)); c.height = 176; const g = c.getContext('2d'), f = c.width / w; g.font = font; g.textBaseline = 'alphabetic'; g.scale(f, 1);
  let x = 12; [...text].forEach((t, i) => { g.fillStyle = Array.isArray(col) ? col[i % col.length] : col; g.fillText(t, x, 142); x = 12 + m.measureText(text.slice(0, i + 1)).width; });
  const k = Math.min(h / 110, max / w), map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; const n = 9, o = new THREE.InstancedMesh(new THREE.PlaneGeometry(w * k, 176 * k).translate(0, 54 * k, 0), new THREE.MeshStandardMaterial({ map, emissiveMap: map, emissive: 0xffffff, emissiveIntensity: 0.12, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.6 }), n), M = new THREE.Matrix4(), q = new THREE.Color();
  for (let i = 0; i < n; i++) { o.setMatrixAt(i, M.makeTranslation(0, 0, (i / (n - 1)) * depth)); o.setColorAt(i, q.setScalar(i === n - 1 ? 1 : 0.42)); } o.castShadow = true; o.wide = w * k; return o;
}
const put = (host, o, x, y, z, yaw, far = 900) => { o.position.set(x, y, z); o.rotation.y = yaw; host.add(o, far); o.updateMatrix(); return o; };
// a sign on level ground at spot m = { x, z, y, yaw, text, style, col }
export function nameSign(host, m) {
  const g = new Geo(), r = rng(m.text.length * 31 + 7), s = Math.sin(m.yaw), c = Math.cos(m.yaw), at = (a, b) => [m.x + c * a + s * b, m.z - s * a + c * b], y = m.y - 0.14;
  if (m.style === 'batu') { // rough rock face with a broken top edge, as at the zero point of Dieng
    const L = 17; for (let i = 0; i < 26; i++) { const u = i / 25, h = 5.2 + 0.55 * Math.sin(u * 8 + 1) + r() * 0.55 - u * 0.6, b = 0.62 + r() * 0.12; g.box(L / 25 + 0.35, h + 1, 1.5 + r() * 0.35, (u - 0.5) * L, -1, -0.95 + r() * 0.1, [0.5 * b, 0.36 * b, 0.23 * b], 0, 0, (r() - 0.5) * 0.05); g.add(new THREE.DodecahedronGeometry(0.5 + r() * 0.4, 0), new THREE.Matrix4().makeRotationY(r() * 6).setPosition((u - 0.5) * L, h - 0.1, -0.8), [0.33 * b, 0.27 * b, 0.21 * b]); }
    g.box(L + 2, 0.5, 4.2, 0, -0.4, 1.9, c3('#b9b3a4')); g.box(L + 2, 0.52, 0.5, 0, -0.4, 4, c3('#6d6f72')); const w = [0.9, 0.9, 0.88]; void w;
    let [x, z] = at(0.4, 0.05); put(host, letters('DiENG', { h: 3, max: 15, col: ['#f3f1ea', '#1f8f88', '#f3f1ea'].flatMap((v, i) => (i === 2 ? [v, v, v] : [v])), depth: 0.45 }), x, y + 1, z, m.yaw); [x, z] = at(-3.6, 0.05); put(host, letters('Welcome to', { h: 0.72, font: 'italic 900 150px Georgia,serif', depth: 0.16 }), x, y + 4.45, z, m.yaw); [x, z] = at(4.6, 0.1); put(host, letters('titik 0 km', { h: 0.42, font: 'italic 900 150px Georgia,serif', depth: 0.12 }), x, y + 0.4, z, m.yaw);
    for (const a of [-6, -3, 0, 3, 6]) host.solid(...at(a, -0.9), 1.7);
  } else { const o = letters(m.text, { h: m.h || 1.9, max: m.pad * 2 - 3, col: m.col || '#f4f4f0' }), w = o.wide; const [x, z] = at(0, 0.1); put(host, o, x, y + 1.05, z, m.yaw); g.box(w + 1.6, 1.7, 1.7, 0, -0.7, 0.2, c3('#8f887b')); g.box(w + 2, 0.18, 2.1, 0, 0.95, 0.2, c3('#c9c2b2')); g.box(w + 5, 0.35, 5, 0, -0.3, 1.6, c3('#b3ab9b')); for (const k of [-1, 1]) { g.box(1.3, 1.1, 1.3, k * (w / 2 + 1.9), -0.2, 0.3, c3('#8f887b')); g.ball(0.8, k * (w / 2 + 1.9), 1.4, 0.3, c3('#3f7a2c'), 1, 0.8, 1); } for (let a = -w / 2; a <= w / 2; a += 2) host.solid(...at(a, 0.2), 1.1); }
  put(host, stoneMesh(g.build()), m.x, y, m.z, m.yaw, 1200);
}
// two stepped towers of dark temple stone and a beam with gold letters, readable from both sides. gerbang: 'polos' in the region's entry (Sumatra): two plain plastered pillars instead, the temple towers belong to Java and Bali
export function gapura(host, i, text) {
  const s = i * DS, e = W[i] + SH, h = head(s), p = pos(s, 0), g = new Geo(), A = c3('#4a4a48'), B = c3('#5b5a56'), D = c3('#1d1c1b'), X = e + 2.5;
  if (host.st?.gerbang === 'polos') { const P = c3('#e6e0d0'), Q = c3('#9a9488'); for (const k of [-1, 1]) { const x = k * X; g.box(1.6, 3.9, 1.6, x, -3, 0, Q); g.box(1.1, 6.1, 1.1, x, 0.9, 0, P); g.box(1.5, 0.3, 1.5, x, 7, 0, Q); g.box(0.9, 0.45, 0.9, x, 7.3, 0, P); } }
  else for (const k of [-1, 1]) { const x = k * X, T = [[3.3, 0.7, A], [2.9, 1.1, B], [3.2, 0.3, A], [2.5, 1.5, B], [2.9, 0.3, A], [3.2, 0.3, B], [2.2, 1.9, A], [2.6, 0.3, B], [2.9, 0.3, A], [1.9, 0.6, B], [1.5, 0.6, A], [1.1, 0.7, B], [0.7, 0.8, A]]; let y = 0; g.box(3.4, 3, 3.4, x, -3, 0, A); for (const [w, t, c] of T) { g.box(w, t, w * 0.92, x, y, 0, c); y += t; } for (const f of [-1, 1]) g.box(0.6, 1.3, 0.1, x, 4.6, f * 1.05, D); for (let q = 0; q < 3; q++) g.box(0.9, 0.35, 1, x - k * (1.4 + q * 0.42), 5.4 + q * 0.34, 0, B); }
  g.box(2 * X - 3, 0.28, 0.4, 0, 6.35, 0, c3('#5a2f22')); g.box(2 * X - 3, 0.22, 0.4, 0, 7.35, 0, c3('#5a2f22')); g.box(2 * X - 3.1, 0.8, 0.12, 0, 6.6, 0, c3('#2c1c17')); if (host.st?.gerbang !== 'polos') g.cyl(0.62, 0.62, 0.16, 0, 7.6, 0, c3('#e9eef2'), 20); const o = stoneMesh(g.build()); put(host, o, p.x, p.y, p.z, h, 1500);
  for (const f of [0, Math.PI]) { const l = letters(text, { h: 0.7, max: 2 * X - 3.6, col: '#f2a233', depth: 0.14 }); put(host, l, p.x + Math.sin(h + f) * 0.12, p.y + 6.66, p.z + Math.cos(h + f) * 0.12, h + f, 700); }
  for (const k of [-1, 1]) { const q = pos(s, k * X); host.solid(q.x, q.z, 1.5); }
}
export function umbrella(P, x, z, c) { P.pole(x, z, 0.035, -0.2, 2.2, 'wood', [0.8, 0.7, 0.6]); for (let q = 0; q < 8; q++) { const u = (q / 8) * 6.283, w = ((q + 1) / 8) * 6.283, t = [x, 2.5, z]; P.quad([x + Math.sin(u) * 1.35, 2, z + Math.cos(u) * 1.35], [x + Math.sin(w) * 1.35, 2, z + Math.cos(w) * 1.35], t, t, 'white', q % 2 ? c : [0.95, 0.94, 0.9]); } }

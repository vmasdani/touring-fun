// Puncak Pass: a viewing deck above the lowlands with a white restaurant under a steep brown roof. Origin = middle of the level ground, +z away from the road.
import * as THREE from 'three';
import { Geo, stoneMesh } from './landmarks.js';
import { letters } from './tanda.js';
import { night } from './city.js';
import { X, Y, Z, M, terr } from './terrain.js';
const c3 = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
// Points from which the city can be seen: the deck, and the best bends of the road on the north side. The forest leaves these views open.
const EYES = [];
export function findViews(p) {
  EYES.length = 0; EYES.push({ x: p.x, z: p.z, y: p.y + 1.2, deep: 900, wide: 1.1, side: 30 }); const L = [];
  for (let i = 0; i < M; i += 12) { if (Z[i] < 560 || Z[i] > 1420 || Y[i] < 60) continue; const y = Y[i] + 2.2; let n = 0; for (const tx of [-900, -450, 0, 450, 900]) { const dx = tx - X[i], dz = 2700 - Z[i]; let ok = 1; for (let f = 0.012; f < 0.95 && ok; f += 0.006) if (terr(X[i] + dx * f, Z[i] + dz * f) > y + (12 - y) * f) ok = 0; n += ok; } if (n >= 3) L.push([n + Y[i] / 400, i]); }
  L.sort((a, b) => b[0] - a[0]); for (const [, i] of L) { if (EYES.length > 7) break; if (EYES.some((e) => Math.hypot(e.x - X[i], e.z - Z[i]) < 130)) continue; EYES.push({ x: X[i], z: Z[i], y: Y[i] + 1.1, deep: 420, wide: 0.6, side: 16 }); } return EYES;
}
export const inView = (x, z, y, h) => EYES.some((e) => { const dz = z - e.z; if (dz < 0 || dz > e.deep || Math.abs(x - e.x) > e.side + dz * e.wide) return false; const l = e.y - ((e.y - 8) * dz) / (2310 - e.z); return y < l && y + h > l; });
export function pass(host, p, yaw, mdpl) {
  const g = new Geo(), y = p.y - 0.14, s = Math.sin(yaw), c = Math.cos(yaw), at = (a, b) => [p.x + c * a + s * b, p.z - s * a + c * b], W = c3('#efece2'), R = c3('#4a2e20'), D = c3('#2c211b'), S = c3('#8f887b'), T = c3('#7a5432'), P = c3('#b3ab9b'), I = c3('#d9dcda');
  g.box(31, 0.5, 13, 0, -0.42, 8.6, P); // paved deck
  for (let i = -15; i <= 15; i += 2.5) g.box(0.12, 1.15, 0.12, i, 0, 14.8, I); for (const h of [0.45, 0.78, 1.1]) g.box(30.2, 0.07, 0.07, 0, h, 14.8, I); for (const k of [-1, 1]) for (const h of [0.45, 0.78, 1.1]) g.box(0.07, 0.07, 6, k * 15.1, h, 11.9, I); g.box(30.6, 1.6, 0.5, 0, -1.55, 15.1, S); // rail and retaining wall
  { const x = -10.2, z = 5.2; g.box(9.6, 0.5, 8, x, -0.2, z, S); g.box(9, 3.1, 7.2, x, 0.3, z, W); g.box(9.3, 0.25, 7.5, x, 3.2, z, D); g.roof(11.6, 3.9, 10, x, 3.4, z, R, 0.45); g.box(1.1, 2.4, 1.1, x - 3, 4.6, z - 1.5, W); for (const q of [-3.1, 0, 3.1]) { g.box(0.16, 2.1, 0.12, x + q + 1.35, 0.9, z + 3.62, T); g.box(0.16, 2.1, 0.12, x + q - 1.35, 0.9, z + 3.62, T); } g.box(1.3, 2.3, 0.12, x + 2.8, 0.3, z - 3.64, T); g.roof(4.4, 1.5, 3, x + 2.8, 2.9, z - 4.2, R, 0.4);
    const L = new THREE.MeshStandardMaterial({ color: 0x3c4a50, roughness: 0.2, emissive: 0xffb765 }), Q = []; for (const q of [-3.1, 0, 3.1]) Q.push(new THREE.PlaneGeometry(2.5, 1.9).translate(x + q, 1.9, z + 3.63)); for (const q of [-3, -0.6]) Q.push(new THREE.PlaneGeometry(1.7, 1.4).rotateY(Math.PI).translate(x + q, 1.9, z - 3.63)); for (const q of [-1.8, 1.4]) Q.push(new THREE.PlaneGeometry(1.8, 1.5).rotateY(Math.PI / 2).translate(x + 4.53, 1.9, z + q));
    for (const q of Q) { const o = new THREE.Mesh(q, L); o.position.set(p.x, y, p.z); o.rotation.y = yaw; L.onBeforeRender = () => { L.emissiveIntensity = night.value * 0.8; }; host.add(o); } host.solid(...at(x - 2.4, z), 3.9); host.solid(...at(x + 2.4, z), 3.9); }
  for (const [x, z, k] of [[-3.2, 11.4, '#b5302a'], [0.6, 9.4, '#e9e6da'], [-1.6, 6.6, '#2f6d4a']]) { g.cyl(0.55, 0.55, 0.06, x, 0.72, z, T, 14); g.cyl(0.05, 0.05, 2.5, x, 0, z, I, 6); g.add(new THREE.ConeGeometry(1.45, 0.55, 8), new THREE.Matrix4().makeTranslation(x, 2.55, z), c3(k)); for (const q of [0.4, 2.5, 4.6]) g.cyl(0.2, 0.17, 0.45, x + Math.cos(q) * 0.95, 0.05, z + Math.sin(q) * 0.95, T, 8); host.solid(...at(x, z), 0.7); } // tables with parasols
  for (const x of [3.6, 12.2]) { g.cyl(0.07, 0.1, 1.15, x, 0, 13.9, S, 8); g.box(0.34, 0.24, 0.42, x, 1.12, 13.9, c3('#2f6d8a')); for (const q of [-0.09, 0.09]) g.box(0.1, 0.1, 0.2, x + q, 1.2, 14.18, D); } // coin telescopes
  for (const x of [5.6, 9.8]) { g.box(1.9, 0.09, 0.5, x, 0.45, 12.9, T); for (const q of [-0.7, 0.7]) g.box(0.12, 0.45, 0.4, x + q, 0, 12.9, S); }
  { const o = letters('PUNCAK PASS', { h: 1.25, max: 11, col: '#f4f4f0', depth: 0.3 }), w = o.wide, x = 8.6, z = 3.4; const [a, b] = at(x, z); o.position.set(a, y + 0.62, b); o.rotation.y = yaw + Math.PI; host.add(o); g.box(w + 1.2, 1, 1.1, x, -0.4, z, S); g.box(w + 1.5, 0.12, 1.4, x, 0.52, z, P); for (let q = -w / 2; q <= w / 2; q += 1.6) host.solid(...at(x + q, z), 0.8);
    const l = letters(mdpl + ' mdpl', { h: 0.34, font: '800 150px "Barlow Condensed","Arial Narrow",sans-serif', col: '#f3c24a', depth: 0.05 }), [e, f] = at(x + w / 2 - 1.2, z - 0.62); l.position.set(e, y + 0.03, f); l.rotation.y = yaw + Math.PI; host.add(l); }
  for (const x of [-4.4, 2.6, 14.4]) { g.cyl(0.05, 0.08, 3.6, x, 0, 14.3, D, 8); g.box(0.36, 0.14, 0.36, x, 3.6, 14.3, D); host.items.push({ type: 'pju', k: 0.6, p: new THREE.Vector3(...[at(x, 14.3)[0], y + 3.5, at(x, 14.3)[1]]), m: new THREE.Matrix4().setPosition(at(x, 14.3)[0], y + 3.5, at(x, 14.3)[1]) }); }
  const o = stoneMesh(g.build()); o.position.set(p.x, y, p.z); o.rotation.y = yaw; host.add(o); for (let x = -15; x <= 15; x += 1.5) host.solid(...at(x, 14.9), 0.75);
}

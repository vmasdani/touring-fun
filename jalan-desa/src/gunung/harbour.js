// Harbour at the end of a side road: quay, ticket gates, terminal and a ferry with an open bow. The rider crosses by riding into the ferry.
import * as THREE from 'three';
import { Props } from '../props.js';
import { TUN, TLEN, APRON, placeName } from './terrain.js';
export function buildHarbour(host, L, at, yaw, add, board) {
  const P = new Props(), v = new THREE.Vector3(), [mx, mz] = at(TUN, 0), G = [0.66, 0.66, 0.64], W = [0.93, 0.94, 0.94], B = [0.05, 0.17, 0.36], K = [0.05, 0.07, 0.09], S = [0.34, 0.37, 0.39], R = [0.72, 0.1, 0.07], Y = [0.95, 0.68, 0.06]; P.at(v.set(mx, L.y1, mz), yaw); // +z = out to sea, +x = -w
  const box = (x, y, z, w, h, l, c, reg = 'white') => P.box(x, y, z, w, h, l, reg, c), solid = (x, z, r) => { const [a, b] = at(TUN + z, -x); host.solid(a, b, r); };
  const sign = (txt, x, y, z, ry, w, h, bg = '#0b3f7a') => { const b = add(board([txt], bg, '#fff', w, h), 900), [a, c] = at(TUN + z, -x); b.position.set(a, L.y1 + y, c); b.rotation.y = yaw + ry; b.updateMatrix(); };
  // quay
  box(0, -9, -APRON / 2, 30, 8.98, APRON, G, 'conc'); for (const k of [-1, 1]) { for (let x = 6; x < 15; x += 2.4) { box(k * x, 0, -0.35, 1.2, 0.34, 0.5, Y); box(k * (x + 1.2), 0, -0.35, 1.2, 0.34, 0.5, K); solid(k * x, -0.4, 0.8); solid(k * (x + 1.2), -0.4, 0.8); box(k * x, -2.6, 0.2, 0.7, 2.2, 0.4, K); } for (let z = -APRON + 1; z < 0; z += 2.4) { P.pole(k * 14.7, z, 0.05, 0, 1.05, 'white', W); solid(k * 14.7, z, 0.8); solid(k * 14.7, z + 1.2, 0.8); } for (const y of [0.55, 1.02]) box(k * 14.7, y, -APRON / 2, 0.06, 0.06, APRON - 1, W); for (const z of [-3, -APRON + 4]) { P.pole(k * 13.6, z, 0.12, 0, 8, 'white', [0.5, 0.52, 0.53]); box(k * 12.7, 7.9, z, 1.9, 0.14, 0.34, W); } }
  // ticket gates with a roof, and the name over the road
  const g = -APRON + 3; for (const k of [-1, 1]) { box(k * 6.3, 0, g, 1.7, 2.7, 2.6, W); box(k * 6.3, 1.1, g, 1.76, 0.95, 2.1, K); box(k * 6.3, 0, g - 2.6, 0.5, 1, 0.5, Y); box(k * 7.9, 0, g, 0.3, 5.1, 0.3, W); solid(k * 6.3, g, 1.2); solid(k * 6.3, g - 1.6, 0.8); solid(k * 7.9, g, 0.3); } box(0, 5.1, g, 17, 0.3, 5, W); box(0, 5.4, g, 17, 1.7, 0.4, [0.04, 0.25, 0.48]); sign(('Pelabuhan ' + L.port).toUpperCase(), 0, 6.25, g - 0.24, Math.PI, 11, 1.5); sign('SELAMAT DATANG', 0, 6.25, g + 0.24, 0, 11, 1.5);
  // terminal
  box(11, 0, -9.5, 6, 3.6, 11, [0.95, 0.93, 0.87], 'plaster'); box(11, 1, -9.5, 6.08, 1.5, 9.4, K); for (let z = -13.5; z < -5; z += 2) box(11, 0.9, z, 6.14, 1.7, 0.22, W); box(10.6, 3.6, -9.5, 7.6, 0.3, 12.4, [0.05, 0.3, 0.55]); box(10.9, 3.9, -9.5, 5.6, 0.8, 10, [0.07, 0.36, 0.62]); for (let z = -14; z < -4; z += 1.6) solid(8.6, z, 1); sign('TERMINAL PENUMPANG', 7.92, 3.1, -9.5, -Math.PI / 2, 6, 0.7);
  landingCraft(P, L, at, yaw, add, sign, solid);
  for (const o of P.build()) add(o);
}
// Every crossing uses an open landing craft (model by Sea Land Air, see CREDITS.md), each route with its own ship name. lct.bin: vertex count, positions in 1/400 m, colours (square root).
const SHIP = { Ketapang: 'KMP NUSANTARA II', Gilimanuk: 'KMP NUSANTARA II', Padangbai: 'KMP SELAT LOMBOK', Lembar: 'KMP SELAT LOMBOK', Jangkar: 'KMP LAUT BALI' }; let craft;
Object.assign(SHIP, { Merak: 'KMP SELAT SUNDA', Bakauheni: 'KMP SELAT SUNDA' });
Object.assign(SHIP, { 'Ulee Lheue': 'KMP TELUK SABANG', Balohan: 'KMP TELUK SABANG' });
const loadCraft = () => (craft ||= fetch('assets/models/lct.bin').then((r) => r.arrayBuffer()).then((b) => {
  const n = new Uint32Array(b, 0, 1)[0], g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(new Int16Array(b, 4, n * 3), (v) => v / 400), 3)); g.setAttribute('color', new THREE.BufferAttribute(Float32Array.from(new Uint8Array(b, 4 + n * 6, n * 3), (v) => (v / 255) ** 2), 3)); g.computeVertexNormals(); return g; }));
function landingCraft(P, L, at, yaw, add, sign, solid) {
  const Z = -1, box = (x, y, z, w, h, l, c) => P.box(x, y, z, w, h, l, 'white', c), rust = [0.2, 0.075, 0.03], black = [0.03, 0.03, 0.032];
  loadCraft().then((g) => { const m = new THREE.Mesh(g.clone(), new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.62, metalness: 0.1 })), [x, z] = at(TUN + Z, 0); m.position.set(x, L.y1 + 0.03, z); m.rotation.y = yaw; m.castShadow = m.receiveShadow = true; m.updateMatrix(); add(m, 1200); }).catch(() => {});
  box(0, 0.02, Z + 4.6, 7.6, 0.06, 9.3, [0.2, 0.21, 0.22]); for (let z = 0; z < 9; z += 0.75) box(0, 0.08, Z + 0.5 + z, 7.4, 0.02, 0.1, [0.11, 0.12, 0.12]); // steel ramp with grip bars
  box(0, -5, Z + 34, 9.4, 2.75, 38, [0.24, 0.03, 0.022]); // hull below the waterline
  for (const k of [-1, 1]) {
    for (let z = 14; z < 58; z += 5.5) { box(k * 5.74, -1.1, Z + z, 0.24, 1.0, 1.0, black); box(k * 5.72, -2.1 + (z % 3) * 0.2, Z + z + 2.4, 0.05, 1.1, 0.22, rust); }
    for (let z = 22; z < 38; z += 5) box(k * 4.62, 2.2, Z + z, 0.12, 0.7, 0.7, [0.85, 0.2, 0.04]); // life buoys
    sign(SHIP[L.to === 'banyuwangi' && L.id === 'lombok' ? 'Jangkar' : L.port], k * 5.86, 0.55, Z + 47, (k * Math.PI) / 2, 11, 1.1, '#0c2b5c');
    for (let z = 12; z < 24; z += 1.5) solid(k * 4.7, Z + z, 0.7);
  }
}

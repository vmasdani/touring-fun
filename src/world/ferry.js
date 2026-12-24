import * as THREE from 'three';
import { Geo, col, mat4, vcMaterial } from '../util.js';
import { roadById, HALF } from './roads.js';
import { islandSD } from './map.js';
import { addPad } from './pads.js';
import { detailMaterial, texturesReady } from '../materials.js';

export const piers = [];
export const ferries = [];

function nearest(r, x, z) {
  let best = Infinity, bi = 0;
  for (let i = 0; i < r.n; i++) { const d = (r.x[i] - x) ** 2 + (r.z[i] - z) ** 2; if (d < best) { best = d; bi = i; } }
  return bi;
}

function boatGeo() {
  const g = new Geo();
  g.box(12, 3.2, 44, 0, 0.4, 0, col('#f2f2ee'));
  g.box(12.2, 0.8, 44.2, 0, -0.9, 0, col('#2a4f8a'));
  g.box(12.3, 0.4, 44.3, 0, 1.2, 0, col('#c63a2e'));
  g.box(9, 3, 12, 0, 3.5, -10, col('#f8f8f4'));
  g.box(9.2, 0.8, 12.2, 0, 4.6, -10, col('#3b5f7a'));
  g.box(6, 2.4, 6, 0, 6.3, -12, col('#f8f8f4'));
  g.box(6.2, 0.6, 6.2, 0, 6.9, -12, col('#3b5f7a'));
  g.add(new THREE.CylinderGeometry(0.9, 1.1, 4, 8), mat4(0, 8.5, -15), col('#c63a2e'));
  g.box(11, 0.2, 6, 0, 2.1, 21, col('#7d7d7a'), 0, 0.15); // ramp
  return g.build();
}

function pierGeo(len) {
  const g = new Geo();
  g.box(9, 0.6, len, 0, -0.3, len / 2, col('#a29d92'));
  for (let z = 4; z < len; z += 8) for (const x of [-4, 4]) g.box(0.8, 10, 0.8, x, -5.3, z, col('#6b675f'));
  g.box(0.25, 1.0, len, -4.4, 0.4, len / 2, col('#d4c24a'));
  g.box(0.25, 1.0, len, 4.4, 0.4, len / 2, col('#d4c24a'));
  return g.build();
}

const DEFS = [
  { a: { road: 'pantura', near: [8150, -150], name: 'Ketapang' }, b: { road: 'bali', near: [8620, -420], name: 'Gilimanuk' }, label: 'Bali' },
  { a: { road: 'bali', near: [10150, 300], name: 'Padangbai' }, b: { road: 'lombok', near: [10830, 250], name: 'Lembar' }, label: 'Lombok' },
];

export function placeFerries(scene) {
  const mat = texturesReady() ? detailMaterial({ top: 'concrete_floor_worn_001_diff', topScale: 0.3, sideScale: 0.3, doubleSide: true, strength: 0.7 }) : vcMaterial();
  const bg = boatGeo();
  const mk = (p) => {
    const r = roadById(p.road);
    const i = nearest(r, p.near[0], p.near[1]);
    const rx = -r.tz[i], rz = r.tx[i];
    // seaward side
    const side = islandSD(r.x[i] + rx * 100, r.z[i] + rz * 100) < islandSD(r.x[i] - rx * 100, r.z[i] - rz * 100) ? 1 : -1;
    const dx = rx * side, dz = rz * side;
    const sx = r.x[i] + dx * (HALF + 1), sz = r.z[i] + dz * (HALF + 1);
    // length until deep water
    let len = 40;
    while (len < 220 && islandSD(sx + dx * len, sz + dz * len) > -30) len += 10;
    const yaw = Math.atan2(dx, dz);
    const h = Math.max(r.h[i] - 0.1, 2.2);
    const pm = new THREE.Mesh(pierGeo(len), mat);
    pm.position.set(sx, h, sz); pm.rotation.y = yaw; pm.receiveShadow = true;
    scene.add(pm);
    const boat = new THREE.Mesh(bg, mat);
    boat.position.set(sx + dx * (len + 24) + rx * 0, 0.3, sz + dz * (len + 24));
    boat.rotation.y = yaw;
    boat.castShadow = true;
    scene.add(boat);
    addPad(r.x[i] + dx * 10, r.z[i] + dz * 10, 6, h, 10);
    const pier = { name: p.name, road: r, i, x: r.x[i], z: r.z[i], h, boat, dx, dz };
    piers.push(pier);
    return pier;
  };
  for (const d of DEFS) {
    const A = mk(d.a), B = mk(d.b);
    A.to = B; B.to = A;
    A.label = 'Naik kapal ke ' + B.name; B.label = 'Naik kapal ke ' + A.name;
    ferries.push({ A, B });
  }
  return piers;
}

export function nearestPier(x, z, maxD = 20) {
  for (const p of piers) if (Math.hypot(p.x - x, p.z - z) < maxD) return p;
  return null;
}

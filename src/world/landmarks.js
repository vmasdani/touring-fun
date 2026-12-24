import * as THREE from 'three';
import { Geo, col, mat4, vcMaterial, textTexture, mulberry32 } from '../util.js';
import { roadById, HALF, nearestOnRoads } from './roads.js';
import { addPad } from './pads.js';
import { islandSD, VOLCANOES, LAKES } from './map.js';
import { baseHeight, rawBase } from './height.js';
import { detailMaterial, texturesReady } from '../materials.js';

export const landmarks = [];

const STONE = col('#9a9284'), STONE2 = col('#a89f8f'), STONE3 = col('#857e72');
const WHITE = col('#efeee8'), GOLD = col('#e3b341'), THATCH = col('#2b2620'), BRICK = col('#a0533a');

function cyl(rt, rb, h, seg = 8) { return new THREE.CylinderGeometry(rt, rb, h, seg); }

function borobudur() {
  const g = new Geo();
  g.box(60, 6, 60, 0, -2.6, 0, STONE3);
  for (let k = 0; k < 6; k++) {
    const s = 56 - k * 7, y = k * 2.6;
    g.box(s, 2.6, s, 0, y + 1.3, 0, k & 1 ? STONE : STONE2);
    // parapet niches
    const e = s / 2 - 0.6, n = Math.max(4, Math.floor(s / 5));
    for (let i = 0; i < n; i++) {
      const t = -e + (2 * e * (i + 0.5)) / n;
      for (const [x, z] of [[t, e], [t, -e], [e, t], [-e, t]]) g.add(new THREE.ConeGeometry(0.55, 1.6, 4), mat4(x, y + 3.4, z, Math.PI / 4), STONE2);
    }
  }
  // stairs on 4 sides
  for (let a = 0; a < 4; a++) {
    const ry = (a * Math.PI) / 2;
    for (let k = 0; k < 7; k++) {
      const d = 28 - k * 3.5 + 1.2;
      g.box(3.2, 2.6 * k + 1, 2.2, Math.sin(ry) * d, (2.6 * k + 1) / 2, Math.cos(ry) * d, STONE3, ry);
    }
  }
  const top = 6 * 2.6;
  const rings = [[16, 32], [12.5, 24], [9, 16]];
  rings.forEach(([R, n], k) => {
    const y = top + k * 1.5;
    g.add(cyl(R + 1.5, R + 1.8, 1.5, 24), mat4(0, y + 0.75, 0), k & 1 ? STONE : STONE2);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const x = Math.cos(a) * R, z = Math.sin(a) * R;
      g.add(new THREE.SphereGeometry(1.0, 7, 5, 0, Math.PI * 2, 0, Math.PI / 1.7), mat4(x, y + 1.5, z, 0, 1, 1.25, 1), STONE);
      g.add(new THREE.ConeGeometry(0.25, 1.1, 4), mat4(x, y + 3.0, z), STONE3);
    }
  });
  const yt = top + 4.5;
  g.add(new THREE.SphereGeometry(4.2, 10, 7, 0, Math.PI * 2, 0, Math.PI / 1.8), mat4(0, yt, 0, 0, 1, 1.1, 1), STONE2);
  g.add(cyl(0.9, 1.4, 3, 8), mat4(0, yt + 5.5, 0), STONE);
  g.add(new THREE.ConeGeometry(0.8, 5, 8), mat4(0, yt + 9, 0), STONE3);
  return g;
}

function candi(g, s, x, z, colA = STONE, colB = STONE2) {
  // stacked tower with corner spires
  g.box(14 * s, 2.5 * s, 14 * s, x, 1.25 * s - 1, z, colB);
  g.box(10 * s, 9 * s, 10 * s, x, 2.5 * s + 4.5 * s - 1, z, colA);
  let y = 11.5 * s - 1, w = 9.5 * s;
  for (let k = 0; k < 6; k++) {
    g.box(w, 2.1 * s, w, x, y + 1.05 * s, z, k & 1 ? colA : colB);
    for (const [cx, cz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) g.add(new THREE.ConeGeometry(0.6 * s, 2.2 * s, 4), mat4(x + (cx * w) / 2, y + 2.6 * s, z + (cz * w) / 2, Math.PI / 4), colB);
    y += 2.1 * s; w *= 0.82;
  }
  g.add(new THREE.ConeGeometry(w * 0.55, 7 * s, 4), mat4(x, y + 3.5 * s, z, Math.PI / 4), colA);
  // stair
  g.box(2.4 * s, 4 * s, 6 * s, x, 2 * s - 1, z + 7 * s, colB);
}

function prambanan() {
  const g = new Geo();
  g.box(70, 3, 46, 0, -0.8, 0, STONE3);
  candi(g, 1.45, 0, 0);
  candi(g, 1.0, -22, 0);
  candi(g, 1.0, 22, 0);
  for (const x of [-22, 0, 22]) candi(g, 0.65, x, -18);
  for (let i = 0; i < 12; i++) {
    const t = -30 + i * 5.45;
    candi(g, 0.22, t, 20);
  }
  return g;
}

function arjuna() {
  const g = new Geo();
  g.box(40, 0.6, 18, 0, -0.2, 0, col('#6b7a5a'));
  [-13, -4.5, 4.5, 13].forEach((x, i) => candi(g, i === 0 ? 0.42 : 0.34, x, 0, col('#5d5b52'), col('#6a675d')));
  return g;
}

function monas() {
  const g = new Geo();
  g.box(110, 0.4, 110, 0, -0.1, 0, col('#7fae4a'));
  g.box(34, 5, 34, 0, 0, 0, WHITE);
  g.add(cyl(9.5 * Math.SQRT2, 13 * Math.SQRT2, 6, 4), mat4(0, 5.5, 0, Math.PI / 4), WHITE);
  g.add(cyl(1.7 * Math.SQRT2, 3.1 * Math.SQRT2, 56, 4), mat4(0, 36.5, 0, Math.PI / 4), WHITE);
  g.box(6.5, 1.2, 6.5, 0, 65, 0, WHITE);
  g.add(cyl(1.4, 0.8, 1.6, 8), mat4(0, 66.4, 0), GOLD);
  g.add(new THREE.ConeGeometry(1.5, 5.5, 7), mat4(0, 69.8, 0), GOLD);
  for (const a of [0, 1, 2, 3]) g.box(4, 0.3, 50, Math.sin((a * Math.PI) / 2) * 28, 0.15, Math.cos((a * Math.PI) / 2) * 28, col('#bdb8ac'), (a * Math.PI) / 2);
  return g;
}

function gedungSate() {
  const g = new Geo();
  g.box(80, 0.3, 50, 0, -0.1, 12, col('#7fae4a'));
  g.box(48, 14, 12, 0, 3, 0, WHITE);
  g.add(cyl(18, 26, 4, 4), mat4(0, 12, 0, Math.PI / 4, 1, 1, 0.33), col('#5a4e44'));
  g.box(9, 7, 9, 0, 13.5, 0, WHITE);
  g.add(cyl(4, 7.5, 3, 4), mat4(0, 18.5, 0, Math.PI / 4), col('#5a4e44'));
  g.add(cyl(2.5, 4.2, 2.6, 4), mat4(0, 21.2, 0, Math.PI / 4), col('#5a4e44'));
  g.add(cyl(0.12, 0.12, 10, 5), mat4(0, 27, 0), col('#3a3a3a'));
  for (let k = 0; k < 6; k++) g.add(new THREE.IcosahedronGeometry(0.55, 0), mat4(0, 23.5 + k * 1.2, 0), col('#4a4a48'));
  for (let i = -5; i <= 5; i++) g.box(1.6, 2.2, 0.1, i * 4, 4, 6.05, col('#3c4a55'));
  return g;
}

function tugu() {
  const g = new Geo();
  g.add(cyl(7, 7, 0.4, 16), mat4(0, 0, 0), col('#7fae4a'));
  g.box(3.2, 2.4, 3.2, 0, 1.2, 0, WHITE);
  g.add(cyl(0.8, 1.0, 9, 8), mat4(0, 6.9, 0), WHITE);
  g.add(cyl(1.2, 1.2, 0.6, 8), mat4(0, 11.7, 0), GOLD);
  g.add(new THREE.ConeGeometry(0.9, 3.4, 8), mat4(0, 13.7, 0), GOLD);
  return g;
}

function meru(g, x, y, z, tiers, r0, colRoof = THATCH) {
  g.box(r0 * 1.6, 3, r0 * 1.6, x, y + 1.5, z, BRICK);
  let r = r0, yy = y + 3;
  for (let k = 0; k < tiers; k++) {
    g.add(cyl(r * 0.55, r, 0.7, 4), mat4(x, yy + 0.35, z, Math.PI / 4), colRoof);
    g.box(r * 0.6, 0.5, r * 0.6, x, yy + 0.95, z, col('#3a332c'));
    yy += 1.0; r *= 0.9;
  }
  g.add(new THREE.ConeGeometry(r * 0.4, 1.2, 4), mat4(x, yy + 0.5, z, Math.PI / 4), GOLD);
}

function tanahLot() {
  const g = new Geo();
  g.add(new THREE.IcosahedronGeometry(16, 1), mat4(0, -2, 0, 0, 1, 0.75, 0.85), col('#4d4438'));
  g.add(new THREE.IcosahedronGeometry(9, 0), mat4(-2, 8, 2, 0, 1, 0.35, 1), col('#4f8a36'));
  meru(g, 2, 9, -1, 3, 3.2);
  meru(g, -5, 9, 3, 5, 2.4);
  g.add(new THREE.IcosahedronGeometry(2.5, 0), mat4(-7, 12, -4), col('#3f7a2e'));
  return g;
}

function ulunDanu() {
  const g = new Geo();
  g.box(14, 5, 10, 0, -2, 0, col('#b9b2a2'));
  meru(g, -3, 0.5, 0, 11, 3.6);
  meru(g, 4, 0.5, 1, 3, 2.6);
  return g;
}

function gwk() {
  const g = new Geo();
  const bronze = col('#8c6a3f'), pat = col('#5f8f7e');
  g.box(26, 14, 26, 0, 3, 0, col('#d6c7a4'));
  g.add(cyl(3.2, 4.4, 20, 8), mat4(0, 20, 0), bronze);
  g.add(new THREE.IcosahedronGeometry(2.6, 0), mat4(0, 32, 0), bronze);
  g.add(new THREE.ConeGeometry(1.4, 4, 6), mat4(0, 35.5, 0), GOLD);
  g.box(2.2, 13, 2.2, 0, 14, 4, pat, 0, 0.5);
  for (const s of [-1, 1]) {
    g.box(16, 1.2, 5, s * 10, 26, -1, pat, 0, 0, s * 0.45);
    g.box(10, 0.9, 4, s * 18, 31, -1.5, pat, 0, 0, s * 0.8);
  }
  g.box(5, 3, 9, 0, 13, 6, pat, 0, -0.3);
  return g;
}

function candiBentar() {
  const g = new Geo();
  for (const s of [-1, 1]) {
    const x = s * (HALF + 2.2);
    let w = 2.6, y = 0;
    for (let k = 0; k < 7; k++) {
      const hh = k === 0 ? 3 : 1.2;
      g.box(w, hh, 3, x + s * (2.6 - w) * 0.5, y + hh / 2, 0, k & 1 ? col('#b8b0a0') : BRICK);
      y += hh; w *= 0.84;
    }
    g.add(new THREE.ConeGeometry(0.5, 1.4, 4), mat4(x + s * 0.6, y + 0.7, 0, Math.PI / 4), col('#b8b0a0'));
  }
  return g;
}

function viewpoint(name) {
  const g = new Geo();
  g.box(12, 0.25, 10, 0, -0.05, 0, col('#9b968a'));
  for (const [x, z] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) g.box(0.2, 2.6, 0.2, x, 1.3, z, col('#6b4e2e'));
  g.add(new THREE.ConeGeometry(3.6, 1.8, 4), mat4(0, 3.3, 0, Math.PI / 4), col('#6b5232'));
  g.box(4, 0.4, 4, 0, 0.5, 0, col('#8a6a44'));
  g.box(0.15, 2, 0.15, 4.5, 1, 4, col('#555'));
  return { g, sign: name };
}

// ---------------- placement ----------------
function nearRoad(roadId, x, z) {
  const r = roadById(roadId);
  let best = Infinity, bi = 0;
  for (let i = 0; i < r.n; i++) { const d = (r.x[i] - x) ** 2 + (r.z[i] - z) ** 2; if (d < best) { best = d; bi = i; } }
  return { r, i: bi };
}
function sideToward(r, i, mode) {
  const rx = -r.tz[i], rz = r.tx[i];
  const a = islandSD(r.x[i] + rx * 80, r.z[i] + rz * 80), b = islandSD(r.x[i] - rx * 80, r.z[i] - rz * 80);
  if (mode === 'inland') return a > b ? 1 : -1;
  return a > b ? -1 : 1; // sea
}

const DEFS = [
  { name: 'Candi Arjuna', build: arjuna, road: 'dieng', near: [500, -760], side: 1, off: 34, pad: 24 },
  { name: 'Borobudur', build: borobudur, road: 'kledung', near: [2080, 760], side: -1, off: 95, pad: 46 },
  { name: 'Prambanan', build: prambanan, road: 'prambanan', near: [3100, 1100], side: -1, off: 62, pad: 40 },
  { name: 'Tugu Jogja', build: tugu, road: 'kledung', near: [2560, 1160], side: 1, off: 16, pad: 8 },
  { name: 'Monas', build: monas, road: 'pantura', near: [-4450, -1830], side: 'inland', off: 140, pad: 58 },
  { name: 'Gedung Sate', build: gedungSate, road: 'puncak', near: [-3460, -120], side: -1, off: 45, pad: 30 },
  { name: 'Tanah Lot', build: tanahLot, road: 'bali', near: [9020, 760], side: 'sea', off: 175, pad: 0, sea: true },
  { name: 'Garuda Wisnu Kencana', build: gwk, road: 'bali', near: [9330, 980], side: 'inland', off: 55, pad: 26 },
  { name: 'Pantai Mandalika', build: () => viewpoint('Mandalika'), road: 'lombok', near: [11250, 640], side: 'sea', off: 14, pad: 9 },
  { name: 'Bukit Sikunir', build: () => viewpoint('Sikunir'), road: 'dieng', near: [420, -900], side: -1, off: 14, pad: 9 },
  { name: 'Penanjakan Bromo', build: () => viewpoint('Penanjakan'), road: 'bromo', near: [6150, -380], side: 1, off: 14, pad: 9 },
  { name: 'Kawah Putih', build: () => viewpoint('Kawah Putih'), road: 'puncak', near: [-3620, 620], side: -1, off: 14, pad: 9 },
  { name: 'Pantai Klayar', build: () => viewpoint('Klayar'), road: 'pansela', near: [3900, 1900], side: 'sea', off: 14, pad: 9 },
];

export function placeLandmarks(scene) {
  landmarks.length = 0;
  const mat = texturesReady() ? detailMaterial({ top: 'rock_wall_08_diff', topScale: 0.4, sideScale: 0.4, doubleSide: true, strength: 0.85 }) : vcMaterial();
  for (const d of DEFS) {
    const { r, i } = nearRoad(d.road, d.near[0], d.near[1]);
    const side = typeof d.side === 'number' ? d.side : sideToward(r, i, d.side);
    const rx = -r.tz[i], rz = r.tx[i];
    const x = r.x[i] + rx * side * d.off, z = r.z[i] + rz * side * d.off;
    let y = r.h[i] - 0.3;
    if (d.sea) y = 0;
    if (d.pad) addPad(x, z, d.pad, y, 22);
    const yaw = Math.atan2(-rx * side, -rz * side);
    const built = d.build();
    const geo = built.g ? built.g : built;
    const mesh = new THREE.Mesh(geo.build(), mat);
    mesh.castShadow = true; mesh.receiveShadow = true;
    mesh.position.set(x, y, z);
    mesh.rotation.y = yaw;
    scene.add(mesh);
    if (built.sign) {
      const sm = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.8), new THREE.MeshLambertMaterial({ map: textTexture(built.sign, '#1d5a3a', '#ffffff', 512, 128, 'bold 64px sans-serif'), side: THREE.DoubleSide }));
      sm.position.set(4.5, 2.2, 4);
      mesh.add(sm);
    }
    landmarks.push({ name: d.name, x, z, y, mesh, road: r, i });
  }
  // Ulun Danu on Lake Beratan shore
  {
    const L = LAKES.find((l) => l.name === 'Danau Beratan');
    const x = L.x + L.r * 0.8, z = L.z + 10;
    const mesh = new THREE.Mesh(ulunDanu().build(), mat);
    mesh.position.set(x, L.level, z); mesh.rotation.y = -Math.PI / 2;
    mesh.castShadow = true;
    scene.add(mesh);
    landmarks.push({ name: 'Pura Ulun Danu Beratan', x, z, y: L.level, mesh });
  }
  // Bali candi bentar gates along the loop + bedugul road
  {
    const g = candiBentar().build();
    const rb = roadById('bali');
    const rnd = mulberry32(77);
    const list = [];
    for (let s = 200; s < rb.length; s += 900 + rnd() * 700) list.push([rb, Math.floor(s / rb.step)]);
    const bd = roadById('bedugul');
    list.push([bd, 40], [bd, bd.n - 60]);
    const im = new THREE.InstancedMesh(g, mat, list.length);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    list.forEach(([r, i], k) => {
      q.setFromAxisAngle(up, Math.atan2(r.tx[i], r.tz[i]));
      m4.compose(new THREE.Vector3(r.x[i], r.h[i] - 0.2, r.z[i]), q, one);
      im.setMatrixAt(k, m4);
    });
    im.castShadow = true;
    im.computeBoundingSphere();
    scene.add(im);
  }
  // volcano smoke
  smoke.length = 0;
  const smokeMat = new THREE.MeshLambertMaterial({ color: 0xd8d8d8, transparent: true, opacity: 0.55, depthWrite: false, flatShading: true });
  for (const v of VOLCANOES) {
    if (!v.smoke) continue;
    const top = rawBase(v.x, v.z) + v.h * 0.1;
    const puffs = [];
    for (let k = 0; k < 9; k++) {
      const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), smokeMat);
      m.userData.t = k / 9;
      scene.add(m);
      puffs.push(m);
    }
    smoke.push({ x: v.x, z: v.z, y: top, puffs });
  }
  return landmarks;
}

const smoke = [];
export function updateLandmarks(dt, time) {
  for (const s of smoke) {
    for (const p of s.puffs) {
      p.userData.t = (p.userData.t + dt * 0.02) % 1;
      const t = p.userData.t;
      const sc = 8 + t * 40;
      p.scale.set(sc, sc * 0.7, sc);
      p.position.set(s.x + t * 120 + Math.sin(t * 9 + s.x) * 10, s.y + t * 140, s.z - t * 40);
    }
  }
  void time;
}

// nearest landmark for UI
export function nearestLandmark(x, z, maxD) {
  let b = null, bd = maxD;
  for (const l of landmarks) { const d = Math.hypot(l.x - x, l.z - z); if (d < bd) { bd = d; b = l; } }
  return b;
}
void baseHeight; void nearestOnRoads;

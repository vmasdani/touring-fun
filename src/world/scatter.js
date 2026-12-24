import * as THREE from 'three';
import { Geo, col, mat4, mulberry32, hash2i, fbm, noise2, vcMaterialFront, shade } from '../util.js';
import { roads, HALF } from './roads.js';
import { inPad } from './pads.js';
import { TOWNS } from './map.js';
import { foliageMaterial, detailMaterial, texturesReady } from '../materials.js';
import * as F from './foliage.js';

// ---------------- models ----------------
function cone(r, h, seg) { return new THREE.ConeGeometry(r, h, seg); }
function cyl(r0, r1, h, seg) { return new THREE.CylinderGeometry(r0, r1, h, seg); }
function ico(r) { return new THREE.IcosahedronGeometry(r, 0); }

export const nightWindowMat = new THREE.MeshBasicMaterial({ color: 0x2a3036 });

function makeModels() {
  const M = {};
  const trunk = col('#6e5539');
  { const g = new Geo();
    g.add(cyl(0.18, 0.28, 3.4, 5), mat4(0, 1.7, 0), trunk);
    g.add(cone(2.3, 4.2, 7), mat4(0, 4.6, 0), col('#2c5a34'));
    g.add(cone(1.8, 3.6, 7), mat4(0, 6.8, 0), col('#30623a'));
    g.add(cone(1.15, 3.0, 7), mat4(0, 8.8, 0), col('#346b3e'));
    M.pine = g.build(); }
  { const g = new Geo();
    g.add(cyl(0.22, 0.35, 4.2, 5), mat4(0, 2.1, 0), trunk);
    g.add(ico(2.9), mat4(0, 5.8, 0, 0, 1, 0.78, 1), col('#477f33'));
    g.add(ico(2.0), mat4(1.6, 5.0, 0.6, 0.6, 1, 0.8, 1), col('#4f8a37'));
    g.add(ico(1.8), mat4(-1.3, 6.5, -0.8, 1.1, 1, 0.8, 1), col('#41762f'));
    M.tree = g.build(); }
  { const g = new Geo();
    const tc = col('#8a7556');
    let x = 0, y = 0;
    for (let k = 0; k < 5; k++) {
      const lean = 0.06 + k * 0.05;
      g.add(cyl(0.17, 0.22, 1.9, 5), mat4(x, y + 0.95, 0, 0, 1, 1, 1, 0, -lean), tc);
      x += Math.sin(lean) * 1.9; y += Math.cos(lean) * 1.85;
    }
    const fc = col('#5c9431');
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * Math.PI * 2;
      const m = new THREE.Matrix4().compose(
        new THREE.Vector3(x + Math.cos(a) * 1.3, y - 0.2, Math.sin(a) * 1.3),
        new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5, -a + Math.PI / 2, 0, 'YXZ')),
        new THREE.Vector3(1, 1, 1));
      g.add(new THREE.BoxGeometry(0.6, 0.06, 3.0), m, fc);
    }
    g.add(ico(0.45), mat4(x, y, 0), col('#6b5a2a'));
    M.palm = g.build(); }
  { const g = new Geo();
    g.add(cyl(0.18, 0.24, 2.4, 5), mat4(0, 1.2, 0), col('#7f8a3c'));
    const lc = col('#6aaf40');
    for (let k = 0; k < 6; k++) {
      const a = (k / 6) * Math.PI * 2 + 0.3;
      const m = new THREE.Matrix4().compose(
        new THREE.Vector3(Math.cos(a) * 0.9, 2.6, Math.sin(a) * 0.9),
        new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.7, -a + Math.PI / 2, 0, 'YXZ')),
        new THREE.Vector3(1, 1, 1));
      g.add(new THREE.BoxGeometry(0.9, 0.05, 2.4), m, lc);
    }
    M.banana = g.build(); }
  { const g = new Geo();
    g.add(ico(0.8), mat4(0, 0.35, 0, 0, 1.25, 0.75, 1.7), col('#3c7b32'));
    M.tea = g.build(); }
  { const g = new Geo();
    g.add(ico(1), mat4(0, 0.3, 0, 0, 1.2, 0.7, 1), col('#7a756b'));
    M.rock = g.build(); }
  { const g = new Geo();
    for (let k = 0; k < 7; k++) {
      const a = k * 2.4, rr = 0.3 + (k % 3) * 0.2;
      g.add(cyl(0.07, 0.09, 6, 4), mat4(Math.cos(a) * rr, 3, Math.sin(a) * rr, 0, 1, 1, 1, Math.cos(a) * 0.1, Math.sin(a) * 0.1), col('#7f9a3a'));
    }
    g.add(ico(1.5), mat4(0, 5.0, 0, 0, 1.3, 2.2, 1.3), col('#5f8e33'));
    g.add(ico(1.2), mat4(0.9, 7.4, 0.3, 0.5, 1.0, 1.8, 1.0), col('#6a9a38'));
    g.add(ico(1.1), mat4(-0.8, 7.0, -0.5, 1.2, 1.0, 1.7, 1.0), col('#58852f'));
    M.bamboo = g.build(); }
  // house: body (tinted by instance color), roof, windows
  { const g = new Geo();
    g.box(6, 6.2, 7, 0, 0.0, 0, col('#ffffff'));
    g.box(1.1, 2.1, 0.08, 0, 1.25, 3.52, col('#8a6a4a'));
    g.box(6.6, 0.15, 1.5, 0, 2.9, 4.1, col('#d8d2c4'));
    M.houseBody = g.build();
    const r = new Geo();
    const roof = new THREE.ConeGeometry(5.3, 2.4, 4);
    r.add(roof, mat4(0, 4.3, 0, Math.PI / 4, 1, 1, 1.2), col('#b5502f'));
    M.houseRoof = r.build();
    const w = new Geo();
    w.box(1.0, 1.0, 0.1, -1.9, 1.7, 3.53, [1, 1, 1]);
    w.box(1.0, 1.0, 0.1, 1.9, 1.7, 3.53, [1, 1, 1]);
    w.box(0.1, 1.0, 1.0, 3.03, 1.7, 0, [1, 1, 1]);
    M.houseWin = w.build();
  }
  // ruko (shophouse): 2 floors, shutter, awning
  { const g = new Geo();
    g.box(5.4, 11, 11, 0, 2.2, 0, col('#ffffff'));
    g.box(4.6, 2.8, 0.1, 0, 1.4, 5.52, col('#8c9094'));
    g.box(5.6, 0.12, 1.8, 0, 3.3, 6.3, col('#3a6fa8'), 0, -0.25);
    g.box(5.0, 1.0, 0.2, 0, 4.25, 5.6, col('#f2e8c8'));
    g.box(5.6, 0.6, 11.2, 0, 7.9, 0, col('#d9d4c6'));
    M.rukoBody = g.build();
    const w = new Geo();
    w.box(1.3, 1.4, 0.1, -1.4, 5.8, 5.53, [1, 1, 1]);
    w.box(1.3, 1.4, 0.1, 1.4, 5.8, 5.53, [1, 1, 1]);
    M.rukoWin = w.build();
  }
  return M;
}
let MODELS = null;
export function models() {
  if (!MODELS) {
    MODELS = makeModels();
    if (texturesReady()) {
      MODELS.real = true;
      MODELS.pine = F.pine(2); MODELS.tree = F.broadleaf(1); MODELS.palm = F.palm(3); MODELS.banana = F.banana(4);
      MODELS.tea = F.teaBush(5); MODELS.bamboo = F.broadleaf(9, true); MODELS.grass = F.grassTuft(6);
      MODELS.fol = foliageMaterial();
      MODELS.plaster = detailMaterial({ top: 'white_plaster_rough_01_diff', topScale: 0.5, sideScale: 0.5, strength: 0.8 });
      MODELS.roofMat = detailMaterial({ top: 'clay_roof_tiles_diff', topScale: 0.45, sideScale: 0.45, mode: 1, gain: 1.9 });
      // roofs take their color from the tile texture
      const c = MODELS.houseRoof.attributes.color;
      for (let i = 0; i < c.count; i++) c.setXYZ(i, 0.55, 0.55, 0.55);
    }
  }
  return MODELS;
}

const PASTELS = ['#f3efe4', '#f6e3b8', '#d8ecd9', '#cfe0f0', '#f2d2c8', '#ffffff', '#e9e1f2', '#f7f0c0', '#e0e0d8'].map(col);
const RUKO = ['#f4f1ea', '#f7d7a0', '#bfe3d0', '#c8daf2', '#f3c1b6', '#fff2a8', '#d7f0b4', '#e4e4e4'].map(col);

// ---------------- per-chunk scatter ----------------
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _e = new THREE.Euler(), _c = new THREE.Color();

class Batch {
  constructor() { this.items = []; }
  push(x, y, z, ry, s, sy = s, color = null, tilt = 0) { this.items.push(x, y, z, ry, s, sy, tilt, color ? color[0] : -1, color ? color[1] : 0, color ? color[2] : 0); }
  build(geo, mat, x0, z0, shadow, vary = false) {
    const n = this.items.length / 10;
    if (!n) return null;
    const im = new THREE.InstancedMesh(geo, mat, n);
    let hasColor = false;
    for (let k = 0; k < n; k++) {
      const o = k * 10, it = this.items;
      _p.set(it[o] - x0, it[o + 1], it[o + 2] - z0);
      _e.set(it[o + 6], it[o + 3], 0, 'YXZ');
      _q.setFromEuler(_e);
      _s.set(it[o + 4], it[o + 5], it[o + 4]);
      _m.compose(_p, _q, _s);
      im.setMatrixAt(k, _m);
      if (it[o + 7] >= 0) { hasColor = true; _c.setRGB(it[o + 7], it[o + 8], it[o + 9]); im.setColorAt(k, _c); }
      else if (vary) { hasColor = true; const f = 0.78 + ((k * 7919) % 97) / 97 * 0.4; _c.setRGB(f * (0.95 + ((k * 31) % 11) / 100), f, f * 0.9); im.setColorAt(k, _c); }
    }
    if (hasColor && im.instanceColor) im.instanceColor.needsUpdate = true;
    im.castShadow = !!shadow;
    im.receiveShadow = true;
    im.computeBoundingSphere();
    return im;
  }
}

export function buildScatter(x0, z0, size, data) {
  const M = models();
  const { H, W, res, info } = data;
  const N = W - 1;
  const rnd = mulberry32(hash2i(Math.round(x0 / size) + 977, Math.round(z0 / size) - 331));
  const hAt = (x, z) => {
    const fx = (x - x0) / res, fz = (z - z0) / res;
    const i = Math.min(N - 1, Math.max(0, Math.floor(fx))), j = Math.min(N - 1, Math.max(0, Math.floor(fz)));
    const u = fx - i, v = fz - j;
    const a = H[j * W + i], b = H[j * W + i + 1], c = H[(j + 1) * W + i], d = H[(j + 1) * W + i + 1];
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  };
  const infoAt = (x, z, o) => {
    const i = Math.min(N, Math.max(0, Math.round((x - x0) / res))), j = Math.min(N, Math.max(0, Math.round((z - z0) / res)));
    return info[(j * W + i) * 3 + o];
  };
  const B = { pine: new Batch(), tree: new Batch(), palm: new Batch(), banana: new Batch(), tea: new Batch(), rock: new Batch(), bamboo: new Batch(), house: new Batch(), roof: new Batch(), ruko: new Batch(), grass: new Batch() };

  // natural scatter on a jittered grid
  const G = 8;
  for (let gz = 0; gz < size; gz += G) for (let gx = 0; gx < size; gx += G) {
    const x = x0 + gx + rnd() * G, z = z0 + gz + rnd() * G;
    const roadD = infoAt(x, z, 0), sd = infoAt(x, z, 1), terr = infoAt(x, z, 2);
    if (roadD < HALF + 4.5 || terr < 0) continue;
    const h = hAt(x, z);
    if (h < 1.0) continue;
    const sl = Math.abs(hAt(x + 2, z) - hAt(x - 2, z)) + Math.abs(hAt(x, z + 2) - hAt(x, z - 2));
    if (sl > 4.5) { if (rnd() < 0.02) B.rock.push(x, h - 0.3, z, rnd() * 6, 0.8 + rnd() * 1.6); continue; }
    const forest = fbm(x / 280 - 3, z / 280 + 9, 2);
    const r = rnd();
    const townHere = infoAt(x, z, 0) < 40 && isTown(x, z);
    if (townHere) continue;
    if (h < 4.5 && sd < 220) { if (r < 0.22) B.palm.push(x, h, z, rnd() * 6, 0.8 + rnd() * 0.5); continue; }
    if (h > 330) { if (r < 0.015) B.rock.push(x, h - 0.3, z, rnd() * 6, 1 + rnd() * 2); continue; }
    if (h > 150) {
      const tm = fbm(x / 300 + 5, z / 300 - 3, 2);
      if (tm > 0.12) continue; // tea handled below
      const p = forest > 0.05 ? 0.42 : 0.07;
      if (r < p) B.pine.push(x, h - 0.2, z, rnd() * 6, 0.75 + rnd() * 0.6);
      else if (r < p + 0.01) B.rock.push(x, h - 0.3, z, rnd() * 6, 0.6 + rnd());
      continue;
    }
    if (terr > 0.3) { if (r < 0.006) B.palm.push(x, h, z, rnd() * 6, 0.8 + rnd() * 0.4); continue; }
    const sav = x > 5600 && x < 8400;
    if (sav) { if (r < (forest > 0.2 ? 0.12 : 0.025)) B.tree.push(x, h - 0.2, z, rnd() * 6, 0.7 + rnd() * 0.5, 0.6 + rnd() * 0.3); continue; }
    const pf = forest > 0.05 ? 0.34 : 0.05;
    if (r < pf * 0.55) B.tree.push(x, h - 0.2, z, rnd() * 6, 0.7 + rnd() * 0.6);
    else if (r < pf * 0.7) B.bamboo.push(x, h - 0.2, z, rnd() * 6, 0.8 + rnd() * 0.4);
    else if (r < pf * 0.85 + 0.015) B.banana.push(x, h - 0.1, z, rnd() * 6, 0.8 + rnd() * 0.5);
    else if (r < pf + 0.03 && sd < 900) B.palm.push(x, h, z, rnd() * 6, 0.8 + rnd() * 0.5);
  }

  // grass tufts near roads (realistic mode)
  if (M.real) {
    let gc = 0;
    for (let gz = 0; gz < size && gc < 2600; gz += 3.2) for (let gx = 0; gx < size && gc < 2600; gx += 3.2) {
      const x = x0 + gx + rnd() * 3, z = z0 + gz + rnd() * 3;
      const roadD = infoAt(x, z, 0), sd = infoAt(x, z, 1), terr = infoAt(x, z, 2);
      if (roadD < HALF + 1.6 || roadD > 70 || terr > 0.3 || terr < 0 || sd < 150) continue;
      const h = hAt(x, z);
      if (h < 3 || h > 330 || rnd() < 0.35) continue;
      if (isTown(x, z) && roadD < 30) continue;
      B.grass.push(x, h - 0.05, z, rnd() * 6, 0.55 + rnd() * 0.5, 0.5 + rnd() * 0.6);
      gc++;
    }
  }

  // tea rows (near roads only, highlands)
  let tea = 0;
  for (let gz = 0; gz < size && tea < 3800; gz += 2.0) {
    for (let gx = (gz / 2) % 2 ? 0.8 : 0; gx < size; gx += 1.7) {
      const x = x0 + gx, z = z0 + gz;
      const roadD = infoAt(x, z, 0);
      if (roadD < HALF + 4 || roadD > 130) continue;
      const h = hAt(x, z);
      if (h < 150 || h > 330) continue;
      const tm = fbm(x / 300 + 5, z / 300 - 3, 2);
      if (tm < 0.14) continue;
      if (inPad(x, z, 4)) continue;
      B.tea.push(x, h - 0.1, z, 0, 0.85 + noise2(x, z) * 0.15);
      tea++;
    }
  }

  // buildings along roads (towns dense, villages sparse)
  for (const r of roads) {
    // cheap reject: does this road pass near the chunk?
    for (let i = 0; i < r.n; i += 2) {
      const sx = r.x[i], sz = r.z[i];
      if (sx < x0 - 40 || sx > x0 + size + 40 || sz < z0 - 40 || sz > z0 + size + 40) { i += 10; continue; }
      const town = r.town[i] > 0;
      const vil = !town && fbm(sx / 420 + 40, sz / 420 - 12, 2) > 0.18 && r.h[i] < 260 && r.h[i] > 3;
      if (!town && !vil) continue;
      const rr = mulberry32(hash2i(r.idx * 7919 + i, 4242));
      for (const side of [-1, 1]) {
        const rows = town ? [11.8, 25, 38] : [13 + rr() * 6];
        for (let ri = 0; ri < rows.length; ri++) {
          if (!town && rr() > 0.35) continue;
          if (town && ri > 0 && rr() > 0.7) continue;
          const lat = side * (rows[ri] + (ri ? rr() * 3 : 0));
          const rx = -r.tz[i], rz = r.tx[i];
          const bx = sx + rx * lat, bz = sz + rz * lat;
          if (bx < x0 || bx >= x0 + size || bz < z0 || bz >= z0 + size) continue;
          if (infoAt(bx, bz, 0) < Math.abs(lat) - 2.5) continue; // another road closer
          if (infoAt(bx, bz, 2) < 0 || inPad(bx, bz, 8)) continue;
          const h = Math.min(hAt(bx, bz), r.h[i] - 0.2 + (ri ? 5 : 0));
          const yaw = Math.atan2(-rx * side, -rz * side); // face the road
          if (town && ri === 0) {
            B.ruko.push(bx, h, bz, yaw, 1, 0.9 + rr() * 0.35, RUKO[Math.floor(rr() * RUKO.length)]);
          } else {
            const y = Math.min(hAt(bx, bz), h + 2);
            B.house.push(bx, y, bz, yaw + (ri ? (rr() - 0.5) * 0.6 : 0), 0.9 + rr() * 0.25, 1, PASTELS[Math.floor(rr() * PASTELS.length)]);
          }
        }
      }
    }
  }
  // roof batch mirrors houses
  {
    const it = B.house.items;
    for (let k = 0; k < it.length; k += 10) {
      const f = 0.85 + ((k * 37) % 30) / 100;
      B.roof.push(it[k], it[k + 1], it[k + 2], it[k + 3], it[k + 4], it[k + 5], shade([1, 1, 1], f));
    }
  }

  const g = new THREE.Group();
  g.position.set(x0, 0, z0);
  const mat = vcMaterialFront();
  const add = (im) => { if (im) g.add(im); };
  const fol = M.real ? M.fol : mat, v = !!M.real;
  add(B.pine.build(M.pine, fol, x0, z0, true, v));
  add(B.tree.build(M.tree, fol, x0, z0, true, v));
  add(B.palm.build(M.palm, fol, x0, z0, true, v));
  add(B.banana.build(M.banana, fol, x0, z0, true, v));
  add(B.bamboo.build(M.bamboo, fol, x0, z0, true, v));
  add(B.tea.build(M.tea, fol, x0, z0, false, v));
  if (M.real) add(B.grass.build(M.grass, fol, x0, z0, false, true));
  add(B.rock.build(M.rock, mat, x0, z0, false));
  add(B.house.build(M.houseBody, M.real ? M.plaster : mat, x0, z0, true));
  add(B.roof.build(M.houseRoof, M.real ? M.roofMat : mat, x0, z0, true));
  add(B.house.build(M.houseWin, nightWindowMat, x0, z0, false));
  add(B.ruko.build(M.rukoBody, M.real ? M.plaster : mat, x0, z0, true));
  add(B.ruko.build(M.rukoWin, nightWindowMat, x0, z0, false));
  return g;
}

function isTown(x, z) {
  for (const t of TOWNS) { const dx = x - t.x, dz = z - t.z; if (dx * dx + dz * dz < t.r * t.r) return true; }
  return false;
}

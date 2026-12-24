import * as THREE from 'three';
import { baseHeight, last, biomeColor, W4 } from './height.js';
import { terrainMaterial } from '../materials.js';
import { roadQuery, HALF } from './roads.js';
import { smoothstep, fbm } from '../util.js';
import { buildScatter } from './scatter.js';
import { pads } from './pads.js';
export { pads, addPad } from './pads.js';

export const T = { sd: 0, terr: 0, volc: 0, caldera: 0, roadD: 1e9, town: 0, lake: null, roadH: 0, onRoad: false };

// final terrain height (rice terraces, pads, road corridor)
export function terrainHeight(x, z) {
  let h = baseHeight(x, z);
  const sd = last.sd;
  T.sd = sd; T.volc = last.volc; T.caldera = last.caldera; T.lake = last.lake;
  T.terr = 0;
  if (h > 8 && h < 145 && sd > 160 && !last.lake) {
    const m = smoothstep(0.02, 0.22, fbm(x / 450 + 11, z / 450 - 7, 2)) * smoothstep(8, 22, h) * (1 - smoothstep(115, 145, h)) * (1 - smoothstep(60, 140, last.volc));
    if (m > 0) {
      const st = 2.2;
      const hq = Math.floor(h / st) * st;
      h += (hq - h) * Math.min(1, m * 1.2);
      T.terr = m;
    }
  }
  for (let k = 0; k < pads.length; k++) {
    const p = pads[k];
    const dx = x - p.x, dz = z - p.z;
    const R = p.r + p.fall;
    if (dx > R || dx < -R || dz > R || dz < -R) continue;
    const d = Math.sqrt(dx * dx + dz * dz);
    if (d < R) { const t = smoothstep(p.r, R, d); h = p.h + (h - p.h) * t; if (d < p.r) T.terr = 0; }
  }
  const q = roadQuery(x, z);
  T.roadD = 1e9; T.town = 0; T.onRoad = false;
  if (q) {
    T.roadD = q.d; T.town = q.town; T.roadH = q.h;
    const rh = q.h - 0.45;
    const cut = h > rh;
    let flat, fall;
    if (q.town) { flat = HALF + 12; fall = cut ? 10 : 18; }
    else if (cut) { flat = HALF + 1.2; fall = 12; }
    else { flat = HALF + 3.5; fall = 28; }
    if (q.d < flat + fall) {
      const t = smoothstep(flat, flat + fall, q.d);
      h = rh + (h - rh) * t;
      if (t < 0.5) T.terr = 0;
    }
    T.onRoad = q.d < HALF + 0.35;
  }
  return h;
}

// ground for vehicles: exact road surface on the road
export function groundHeight(x, z) {
  const h = terrainHeight(x, z);
  if (T.onRoad) return T.roadH;
  return h;
}

// ---------------- chunks ----------------
export const CHUNK = 384;


function buildChunkGeometry(cx, cz, res) {
  const N = Math.round(CHUNK / res);
  const x0 = cx * CHUNK, z0 = cz * CHUNK;
  const W = N + 1;
  const H = new Float32Array(W * W);
  const CL = new Float32Array(W * W * 3);
  const info = new Float32Array(W * W * 3); // roadD, sd, terr
  let minH = Infinity, maxH = -Infinity;
  for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) {
    const x = x0 + i * res, z = z0 + j * res;
    const h = terrainHeight(x, z);
    const k = j * W + i;
    H[k] = h;
    info[k * 3] = T.roadD; info[k * 3 + 1] = T.sd; info[k * 3 + 2] = T.lake ? -1 : T.terr;
    // stash biome inputs in color array temporarily (computed after slopes)
    CL[k * 3] = T.terr; CL[k * 3 + 1] = T.volc + (T.caldera > 0.5 ? 10000 : 0); CL[k * 3 + 2] = T.town;
    if (h < minH) minH = h; if (h > maxH) maxH = h;
  }
  if (maxH < -2.5) return null; // all under the sea
  // colors + texture weights per vertex
  const colors = new Float32Array(W * W * 3);
  const weights = new Float32Array(W * W * 4);
  const normals = new Float32Array(W * W * 3);
  for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) {
    const k = j * W + i;
    const hl = H[j * W + Math.max(0, i - 1)], hr = H[j * W + Math.min(N, i + 1)];
    const hd = H[Math.max(0, j - 1) * W + i], hu = H[Math.min(N, j + 1) * W + i];
    const sx = (hr - hl) / ((i > 0 && i < N ? 2 : 1) * res), sz = (hu - hd) / ((j > 0 && j < N ? 2 : 1) * res);
    const inv = 1 / Math.sqrt(1 + sx * sx + sz * sz);
    normals[k * 3] = -sx * inv; normals[k * 3 + 1] = inv; normals[k * 3 + 2] = -sz * inv;
    const slope = 1 - inv;
    const vv = CL[k * 3 + 1];
    const cal = vv >= 10000 ? 1 : 0;
    const c = biomeColor(x0 + i * res, z0 + j * res, H[k], slope * 2.2, info[k * 3 + 1], info[k * 3], CL[k * 3], vv - cal * 10000, cal, CL[k * 3 + 2]);
    colors[k * 3] = c[0]; colors[k * 3 + 1] = c[1]; colors[k * 3 + 2] = c[2];
    weights[k * 4] = W4[0]; weights[k * 4 + 1] = W4[1]; weights[k * 4 + 2] = W4[2]; weights[k * 4 + 3] = W4[3];
  }
  // indexed smooth grid + skirt ring
  const skirtN = N * 4;
  const vCount = W * W + skirtN;
  const pos = new Float32Array(vCount * 3), col = new Float32Array(vCount * 3), nor = new Float32Array(vCount * 3), wt = new Float32Array(vCount * 4);
  for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) {
    const k = j * W + i;
    pos[k * 3] = i * res; pos[k * 3 + 1] = H[k]; pos[k * 3 + 2] = j * res;
  }
  col.set(colors); nor.set(normals); wt.set(weights);
  const idx = [];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const a = j * W + i, b = a + 1, c = a + W + 1, d = a + W;
    if ((i + j) & 1) idx.push(a, d, b, b, d, c); else idx.push(a, d, c, a, c, b);
  }
  // skirts: duplicate border vertices dropped by 6 m
  let s = W * W;
  const ring = [];
  for (let i = 0; i < N; i++) ring.push(i);                       // top edge  j=0
  for (let j = 0; j < N; j++) ring.push(j * W + N);               // right edge i=N
  for (let i = N; i > 0; i--) ring.push(N * W + i);               // bottom edge
  for (let j = N; j > 0; j--) ring.push(j * W);                   // left edge
  const sk = [];
  for (const k of ring) {
    pos[s * 3] = pos[k * 3]; pos[s * 3 + 1] = pos[k * 3 + 1] - 6; pos[s * 3 + 2] = pos[k * 3 + 2];
    col[s * 3] = col[k * 3]; col[s * 3 + 1] = col[k * 3 + 1]; col[s * 3 + 2] = col[k * 3 + 2];
    nor[s * 3] = nor[k * 3]; nor[s * 3 + 1] = nor[k * 3 + 1]; nor[s * 3 + 2] = nor[k * 3 + 2];
    for (let q = 0; q < 4; q++) wt[s * 4 + q] = wt[k * 4 + q];
    sk.push(s); s++;
  }
  for (let r = 0; r < ring.length; r++) {
    const a = ring[r], b = ring[(r + 1) % ring.length], a2 = sk[r], b2 = sk[(r + 1) % ring.length];
    idx.push(a, b, b2, a, b2, a2);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geo.setAttribute('aW', new THREE.BufferAttribute(wt, 4));
  geo.setIndex(idx);
  geo.computeBoundingSphere();
  return { geo, H, W, res, info, minH, maxH };
}
export class TerrainManager {
  constructor(scene) {
    this.scene = scene;
    this.chunks = new Map();
    this.range = 1750;
    this.detailRange = 760;
    this.scatterRange = 700;
  }
  key(cx, cz) { return cx + ',' + cz; }
  update(px, pz, budgetMs = 6) {
    const t0 = performance.now();
    const R = this.range;
    const c0x = Math.floor((px - R) / CHUNK), c1x = Math.floor((px + R) / CHUNK);
    const c0z = Math.floor((pz - R) / CHUNK), c1z = Math.floor((pz + R) / CHUNK);
    const want = [];
    for (let cx = c0x; cx <= c1x; cx++) for (let cz = c0z; cz <= c1z; cz++) {
      const mx = (cx + 0.5) * CHUNK, mz = (cz + 0.5) * CHUNK;
      const d = Math.max(0, Math.hypot(mx - px, mz - pz) - CHUNK * 0.7);
      if (d > R) continue;
      const lod = d < this.detailRange ? 0 : 1;
      want.push({ cx, cz, d, lod, scatter: d < this.scatterRange });
    }
    want.sort((a, b) => a.d - b.d);
    let changed = 0;
    for (const w of want) {
      const k = this.key(w.cx, w.cz);
      let c = this.chunks.get(k);
      const needBuild = !c || c.lod !== w.lod;
      const needScatter = c && !c.empty && w.scatter && !c.scatter && c.lod === 0;
      if ((needBuild || needScatter) && performance.now() - t0 > budgetMs && changed > 0) break;
      if (needBuild) {
        if (c) this.disposeChunk(c);
        c = this.buildChunk(w.cx, w.cz, w.lod);
        this.chunks.set(k, c);
        changed++;
      }
      if (!c.empty && w.scatter && !c.scatter && c.lod === 0) {
        c.scatter = buildScatter(w.cx * CHUNK, w.cz * CHUNK, CHUNK, c.data);
        this.scene.add(c.scatter);
        changed++;
      } else if (c.scatter && !w.scatter) {
        this.disposeScatter(c);
      }
      c.seen = true;
    }
    // remove far chunks
    for (const [k, c] of this.chunks) {
      const mx = (c.cx + 0.5) * CHUNK, mz = (c.cz + 0.5) * CHUNK;
      const d = Math.hypot(mx - px, mz - pz) - CHUNK * 0.7;
      if (d > R + 400) { this.disposeChunk(c); this.chunks.delete(k); }
      else if (c.scatter && d > this.scatterRange + 150) this.disposeScatter(c);
    }
    return changed;
  }
  buildChunk(cx, cz, lod) {
    const res = lod === 0 ? 6 : 16;
    const data = buildChunkGeometry(cx, cz, res);
    const c = { cx, cz, lod, empty: !data, mesh: null, scatter: null, data };
    if (data) {
      const m = new THREE.Mesh(data.geo, terrainMaterial());
      m.position.set(cx * CHUNK, 0, cz * CHUNK);
      m.receiveShadow = true;
      m.matrixAutoUpdate = false;
      m.updateMatrix();
      this.scene.add(m);
      c.mesh = m;
    }
    return c;
  }
  disposeScatter(c) {
    if (!c.scatter) return;
    this.scene.remove(c.scatter);
    c.scatter.traverse((o) => { if (o.isInstancedMesh) o.dispose(); });
    c.scatter = null;
  }
  disposeChunk(c) {
    this.disposeScatter(c);
    if (c.mesh) { this.scene.remove(c.mesh); c.mesh.geometry.dispose(); c.mesh = null; }
  }
}

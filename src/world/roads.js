import * as THREE from 'three';
import { ISLANDS, TOWNS, islandSD } from './map.js';
import { baseHeight, smoothBase } from './height.js';
import { Geo, col, shade, clamp, smoothstep, noise2, vcMaterial, lerp } from '../util.js';
import { detailMaterial } from '../materials.js';
let _roadMat = null;
const roadMaterial = () => _roadMat || (_roadMat = detailMaterial({ top: 'asphalt_02_diff', side: 'concrete_floor_worn_001_diff', topScale: 0.22, sideScale: 0.35, doubleSide: true, roughness: 0.92, strength: 0.9 }));

export const HALF = 3.5; // half road width (two lanes)
export const STEP = 3; // sample spacing (m)
const CELL = 48;

export const roads = [];
const grid = new Map();
const gkey = (cx, cz) => (cx + 2000) * 8192 + (cz + 2000);

// ---------------- road definitions ----------------
function range(a, b) { const r = []; for (let i = a; i <= b; i++) r.push(i); return r; }

function inwardNormal(pts, i, closed) {
  const n = pts.length;
  const a = pts[closed ? (i - 1 + n) % n : Math.max(0, i - 1)];
  const b = pts[closed ? (i + 1) % n : Math.min(n - 1, i + 1)];
  let tx = b[0] - a[0], tz = b[1] - a[1];
  const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
  let nx = -tz, nz = tx;
  const p = pts[i];
  if (islandSD(p[0] + nx * 60, p[1] + nz * 60) < islandSD(p[0] - nx * 60, p[1] - nz * 60)) { nx = -nx; nz = -nz; }
  return [nx, nz];
}

// coastal road: polygon vertices offset inland, subdivided with lateral wiggles, kept on land
function coastRoad(isl, idxs, off, amp, sub, minIn, seed, closed) {
  const P = isl.pts;
  const base = idxs.map((i) => {
    const [nx, nz] = inwardNormal(P, i, true);
    return [P[i][0] + nx * off, P[i][1] + nz * off];
  });
  const out = [];
  const m = closed ? base.length : base.length - 1;
  for (let k = 0; k < m; k++) {
    const a = base[k], b = base[(k + 1) % base.length];
    out.push(a);
    let tx = b[0] - a[0], tz = b[1] - a[1];
    const l = Math.hypot(tx, tz); tx /= l; tz /= l;
    for (let j = 1; j < sub; j++) {
      const f = j / sub;
      const w = noise2(seed + k * 1.37 + f * 2.1, seed * 0.7) * amp;
      let q = [a[0] + (b[0] - a[0]) * f - tz * w, a[1] + (b[1] - a[1]) * f + tx * w];
      for (let it = 0; it < 12 && islandSD(q[0], q[1]) < minIn; it++) {
        // push inland
        const sx = islandSD(q[0] + 20, q[1]) - islandSD(q[0] - 20, q[1]);
        const sz = islandSD(q[0], q[1] + 20) - islandSD(q[0], q[1] - 20);
        const sl = Math.hypot(sx, sz) || 1;
        q = [q[0] + (sx / sl) * 20, q[1] + (sz / sl) * 20];
      }
      out.push(q);
    }
  }
  if (!closed) out.push(base[base.length - 1]);
  return out;
}

const JAVA = ISLANDS[0], BALI = ISLANDS[1], LOMBOK = ISLANDS[2];

const DEFS = [
  { id: 'pantura', name: 'Jalan Pantura', kind: 'trunk', pts: () => coastRoad(JAVA, range(1, 21), 115, 22, 2, 70, 3.1, false) },
  { id: 'pansela', name: 'Jalan Pansela', kind: 'coast', joinStart: true, pts: () => coastRoad(JAVA, range(21, 39), 150, 60, 3, 80, 7.7, false) },
  { id: 'ujungkulon', name: 'Jalan Ujung Kulon', kind: 'coast', joinStart: true, joinEnd: true, pts: () => coastRoad(JAVA, [39, 40, 0, 1], 150, 40, 2, 80, 11.2, false) },
  {
    id: 'dieng', name: 'Jalan Dieng', kind: 'pass', joinStart: true,
    pts: () => [[450, -1985], [500, -1800], [380, -1650], [560, -1520], [400, -1400], [580, -1270], [430, -1150], [520, -1020],
      [420, -900], [500, -760], [600, -620], [560, -480], [400, -400], [280, -310], [350, -210], [560, -160], [690, -60],
      [640, 60], [480, 120], [420, 250], [450, 420]],
  },
  {
    id: 'wonosobo', name: 'Jalan Wonosobo–Pantai', kind: 'pass', joinStart: true, joinEnd: true,
    pts: () => [[450, 420], [400, 600], [500, 800], [420, 1000], [520, 1200], [450, 1400], [600, 1600], [650, 1820]],
  },
  {
    id: 'kledung', name: 'Jalan Kledung', kind: 'pass', joinStart: true, joinEnd: true,
    pts: () => [[450, 420], [700, 380], [950, 250], [1150, 120], [1320, 70], [1500, 120], [1700, 280], [1850, 450], [1950, 600],
      [2100, 800], [2300, 980], [2500, 1120], [2620, 1220], [2600, 1450], [2500, 1680], [2450, 1880]],
  },
  {
    id: 'prambanan', name: 'Jalan Prambanan–Gunungkidul', kind: 'pass', joinStart: true, joinEnd: true,
    pts: () => [[2620, 1220], [2850, 1180], [3100, 1100], [3350, 1200], [3500, 1400], [3450, 1600], [3600, 1850]],
  },
  {
    id: 'puncak', name: 'Jalan Puncak', kind: 'pass', joinStart: true, joinEnd: true,
    pts: () => [[-4450, -1830], [-4300, -1600], [-4150, -1350], [-4050, -1100], [-3900, -880], [-4000, -700], [-3850, -560],
      [-3700, -420], [-3550, -260], [-3450, -150], [-3500, 50], [-3600, 250], [-3550, 450], [-3620, 620], [-3550, 850],
      [-3400, 1100], [-3300, 1350], [-3250, 1620]],
  },
  {
    id: 'citorek', name: 'Jalan Citorek', kind: 'pass', joinStart: true, joinEnd: true,
    pts: () => [[-6150, -1880], [-6050, -1600], [-6300, -1350], [-6150, -1100], [-6400, -850], [-6200, -600], [-6400, -350],
      [-6250, -100], [-6450, 150], [-6300, 400], [-6450, 650], [-6300, 900], [-6250, 1200]],
  },
  {
    id: 'bromo', name: 'Jalan Bromo', kind: 'pass', joinStart: true,
    pts: () => [[5900, -1600], [6000, -1350], [5900, -1100], [6100, -900], [6000, -700], [6200, -520], [6150, -380],
      [6080, -290], [6220, -200], [6280, -40], [6240, 130]],
  },
  { id: 'bali', name: 'Jalan Lingkar Bali', kind: 'coast', closed: true, pts: () => coastRoad(BALI, range(0, BALI.pts.length - 1), 115, 30, 2, 70, 21.5, true) },
  {
    id: 'bedugul', name: 'Jalan Bedugul', kind: 'pass', joinStart: true, joinEnd: true,
    pts: () => [[9500, 560], [9420, 300], [9300, 100], [9320, -80], [9250, -300], [9300, -500], [9250, -700]],
  },
  { id: 'lombok', name: 'Jalan Lingkar Lombok', kind: 'coast', closed: true, pts: () => coastRoad(LOMBOK, range(0, LOMBOK.pts.length - 1), 115, 30, 2, 70, 33.3, true) },
];

const KIND_DENSITY = { trunk: 1, coast: 0.75, pass: 0.6 };

// ---------------- building ----------------
export function nearestOnRoads(x, z, exclude) {
  let best = Infinity, br = null, bi = 0;
  for (const r of roads) {
    if (r === exclude) continue;
    for (let i = 0; i < r.n; i++) {
      const dx = r.x[i] - x, dz = r.z[i] - z;
      const d = dx * dx + dz * dz;
      if (d < best) { best = d; br = r; bi = i; }
    }
  }
  return br ? { road: br, i: bi, x: br.x[bi], z: br.z[bi], d: Math.sqrt(best) } : null;
}

function smoothArr(a, rad, passes, closed) {
  const n = a.length;
  let src = a, dst = new Float32Array(n);
  for (let p = 0; p < passes; p++) {
    // running sum box filter
    for (let i = 0; i < n; i++) {
      let s = 0, c = 0;
      for (let k = -rad; k <= rad; k += 3) {
        let j = i + k;
        if (closed) j = (j + n) % n; else j = j < 0 ? 0 : j >= n ? n - 1 : j;
        s += src[j]; c++;
      }
      dst[i] = s / c;
    }
    const t = src; src = dst; dst = t === a ? new Float32Array(n) : t;
  }
  return src;
}

function buildRoad(def, idx) {
  const pts = def.pts().map((p) => [p[0], p[1]]);
  const r = { id: def.id, name: def.name, kind: def.kind, closed: !!def.closed, idx, junctions: [], startJoin: null, endJoin: null };
  if (def.joinStart) {
    const q = nearestOnRoads(pts[0][0], pts[0][1]);
    if (q) { pts[0] = [q.x, q.z]; r.startJoin = { road: q.road, i: q.i }; }
  }
  if (def.joinEnd) {
    const L = pts.length - 1;
    const q = nearestOnRoads(pts[L][0], pts[L][1]);
    if (q) { pts[L] = [q.x, q.z]; r.endJoin = { road: q.road, i: q.i }; }
  }
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], 0, p[1])), r.closed, 'centripetal');
  curve.arcLengthDivisions = pts.length * 250;
  const len = curve.getLength();
  let n = Math.max(4, Math.round(len / STEP));
  const sp = curve.getSpacedPoints(n);
  if (r.closed) sp.pop(); // drop duplicate of first
  n = sp.length;
  r.n = n;
  r.step = len / (r.closed ? n : n - 1);
  r.length = len;
  r.x = new Float32Array(n); r.z = new Float32Array(n); r.tx = new Float32Array(n); r.tz = new Float32Array(n);
  r.curv = new Float32Array(n); r.town = new Uint8Array(n);
  for (let i = 0; i < n; i++) { r.x[i] = sp[i].x; r.z[i] = sp[i].z; }
  const at = (i) => (r.closed ? (i + n) % n : clamp(i, 0, n - 1));
  for (let i = 0; i < n; i++) {
    const a = at(i - 1), b = at(i + 1);
    let tx = r.x[b] - r.x[a], tz = r.z[b] - r.z[a];
    const l = Math.hypot(tx, tz) || 1;
    r.tx[i] = tx / l; r.tz[i] = tz / l;
  }
  for (let i = 0; i < n; i++) {
    const a = at(i - 4), b = at(i + 4);
    const dot = clamp(r.tx[a] * r.tx[b] + r.tz[a] * r.tz[b], -1, 1);
    r.curv[i] = Math.acos(dot) / (8 * r.step);
    for (let t = 0; t < TOWNS.length; t++) {
      const T = TOWNS[t];
      if (Math.abs(r.x[i] - T.x) < T.r && Math.abs(r.z[i] - T.z) < T.r && Math.hypot(r.x[i] - T.x, r.z[i] - T.z) < T.r) { r.town[i] = t + 1; break; }
    }
  }
  // elevation
  let h = new Float32Array(n);
  for (let i = 0; i < n; i++) h[i] = Math.max(smoothBase(r.x[i], r.z[i]), 2.4);
  h = smoothArr(h, 27, 3, r.closed);
  for (let i = 0; i < n; i++) h[i] = Math.max(h[i], 2.4);
  const K = 30;
  if (r.startJoin) {
    const ht = r.startJoin.road.h[r.startJoin.i];
    for (let i = 0; i < Math.min(K, n); i++) h[i] = ht + (h[i] - ht) * smoothstep(0, K, i);
  }
  if (r.endJoin) {
    const ht = r.endJoin.road.h[r.endJoin.i];
    for (let i = 0; i < Math.min(K, n); i++) { const j = n - 1 - i; h[j] = ht + (h[j] - ht) * smoothstep(0, K, i); }
  }
  r.h = h;
  // walls / rails
  r.cutL = new Float32Array(n); r.cutR = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const rx = -r.tz[i], rz = r.tx[i];
    const o = HALF + 8;
    r.cutR[i] = baseHeight(r.x[i] + rx * o, r.z[i] + rz * o) - h[i];
    r.cutL[i] = baseHeight(r.x[i] - rx * o, r.z[i] - rz * o) - h[i];
  }
  r.cutL = smoothArr(r.cutL, 6, 1, r.closed);
  r.cutR = smoothArr(r.cutR, 6, 1, r.closed);
  r.density = KIND_DENSITY[r.kind] || 0.2;
  // junction bookkeeping
  if (r.startJoin) r.startJoin.road.junctions.push({ i: r.startJoin.i, road: r, end: 0 });
  if (r.endJoin) r.endJoin.road.junctions.push({ i: r.endJoin.i, road: r, end: 1 });
  // spatial hash
  const segs = r.closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const j = (i + 1) % n;
    const x0 = Math.floor(Math.min(r.x[i], r.x[j]) / CELL), x1 = Math.floor(Math.max(r.x[i], r.x[j]) / CELL);
    const z0 = Math.floor(Math.min(r.z[i], r.z[j]) / CELL), z1 = Math.floor(Math.max(r.z[i], r.z[j]) / CELL);
    for (let cx = x0; cx <= x1; cx++) for (let cz = z0; cz <= z1; cz++) {
      const k = gkey(cx, cz);
      let list = grid.get(k);
      if (!list) { list = []; grid.set(k, list); }
      list.push(idx, i);
    }
  }
  return r;
}

export function buildRoadNetwork() {
  roads.length = 0; grid.clear();
  for (const def of DEFS) roads.push(buildRoad(def, roads.length));
  for (const r of roads) r.junctions.sort((a, b) => a.i - b.i);
  return roads;
}
export const roadById = (id) => roads.find((r) => r.id === id);

// ---------------- queries ----------------
const Q = { d: 0, h: 0, road: null, i: 0, t: 0, lat: 0, tx: 0, tz: 0, town: 0, s: 0 };
export function roadQuery(x, z, maxD = CELL) {
  const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL);
  let best = maxD * maxD, found = false;
  let bri = 0, bi = 0, bt = 0, bpx = 0, bpz = 0;
  for (let ox = -1; ox <= 1; ox++) for (let oz = -1; oz <= 1; oz++) {
    const list = grid.get(gkey(cx + ox, cz + oz));
    if (!list) continue;
    for (let k = 0; k < list.length; k += 2) {
      const r = roads[list[k]], i = list[k + 1];
      const j = i + 1 === r.n ? 0 : i + 1;
      const ax = r.x[i], az = r.z[i];
      const ex = r.x[j] - ax, ez = r.z[j] - az;
      let t = ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez);
      t = t < 0 ? 0 : t > 1 ? 1 : t;
      const px = ax + ex * t, pz = az + ez * t;
      const dx = x - px, dz = z - pz;
      const d2 = dx * dx + dz * dz;
      if (d2 < best) { best = d2; found = true; bri = list[k]; bi = i; bt = t; bpx = px; bpz = pz; }
    }
  }
  if (!found) return null;
  const r = roads[bri];
  const j = bi + 1 === r.n ? 0 : bi + 1;
  Q.road = r; Q.i = bi; Q.t = bt;
  Q.d = Math.sqrt(best);
  Q.h = r.h[bi] + (r.h[j] - r.h[bi]) * bt;
  let tx = r.x[j] - r.x[bi], tz = r.z[j] - r.z[bi];
  const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
  Q.tx = tx; Q.tz = tz;
  Q.lat = (x - bpx) * -tz + (z - bpz) * tx; // + = right of road direction
  Q.town = r.town[bi];
  Q.s = (bi + bt) * r.step;
  return Q;
}

// sample a road at arc length s; writes into out {x,z,h,tx,tz,i}
export function sampleRoad(r, s, out) {
  const n = r.n;
  let f = s / r.step;
  if (r.closed) { f = ((f % n) + n) % n; } else f = clamp(f, 0, n - 1.0001);
  const i = Math.floor(f), t = f - i;
  const j = i + 1 >= n ? (r.closed ? 0 : n - 1) : i + 1;
  out.x = r.x[i] + (r.x[j] - r.x[i]) * t;
  out.z = r.z[i] + (r.z[j] - r.z[i]) * t;
  out.h = r.h[i] + (r.h[j] - r.h[i]) * t;
  out.tx = r.tx[i] + (r.tx[j] - r.tx[i]) * t;
  out.tz = r.tz[i] + (r.tz[j] - r.tz[i]) * t;
  const l = Math.hypot(out.tx, out.tz) || 1; out.tx /= l; out.tz /= l;
  out.i = i;
  out.town = r.town[i];
  out.curv = r.curv[i];
  return out;
}

// ---------------- rendering (lazy pieces) ----------------
const PIECE = 200;
export const nightMats = {
  lamp: new THREE.MeshBasicMaterial({ color: 0x777777 }),
  pool: new THREE.MeshBasicMaterial({ color: 0xffc97a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }),
};
const wireMat = new THREE.LineBasicMaterial({ color: 0x222222 });

const C = {
  asphalt: col('#3a3a3d'), asphalt2: col('#444447'), asphaltPatch: col('#333335'),
  white: col('#e8e8e2'), yellow: col('#e2b52a'), curbB: col('#202022'), curbW: col('#e6e6e0'), curbG: col('#9d9b94'),
  wall: col('#77746c'), wall2: col('#8a867d'), wallTop: col('#9b978e'), rail: col('#b6babd'), post: col('#8f9396'),
  pole: col('#8b8580'), kmW: col('#f0f0ea'), kmR: col('#c8312b'), kmY: col('#e2b52a'), lampPole: col('#5d6266'),
  disc: col('#3d3d40'),
};

function buildPiece(r, i0, i1) {
  const g = new Geo();
  const lamps = new Geo();
  const pools = new Geo();
  const wire = [];
  const n = r.n;
  const painted = r.kind === 'pass' || r.kind === 'coast';
  const hx = (i) => r.x[i], hz = (i) => r.z[i];
  const P = (i, lat, dy) => [r.x[i] - r.tz[i] * lat, r.h[i] + dy, r.z[i] + r.tx[i] * lat];
  const skipStart = r.startJoin ? 3 : -1;
  const skipEnd = r.endJoin ? n - 4 : n + 1;
  let lastPole = null;
  for (let i = i0; i < i1; i++) {
    let j = i + 1;
    if (j >= n) { if (r.closed) j = 0; else break; }
    const skip = i < skipStart || i > skipEnd;
    const town = r.town[i] > 0;
    if (!skip) {
      // asphalt
      const pn = noise2(r.x[i] / 23, r.z[i] / 23);
      const ac = pn > 0.45 ? C.asphaltPatch : (pn < -0.5 ? C.asphalt2 : C.asphalt);
      g.quad(P(i, -HALF, 0), P(i, HALF, 0), P(j, HALF, 0), P(j, -HALF, 0), ac);
      // edge lines
      for (const s of [-1, 1]) {
        const a = s * (HALF - 0.35), b = s * (HALF - 0.21);
        g.quad(P(i, a, 0.025), P(i, b, 0.025), P(j, b, 0.025), P(j, a, 0.025), C.white);
      }
      // center line: solid on bends, dashed on straights
      const solid = r.curv[i] > 0.011 || town;
      if (solid || (i % 4) < 2) g.quad(P(i, -0.07, 0.026), P(i, 0.07, 0.026), P(j, 0.07, 0.026), P(j, -0.07, 0.026), C.yellow);
      // curbs
      const cc = painted || town ? ((i & 1) ? C.curbB : C.curbW) : C.curbG;
      for (const s of [-1, 1]) {
        const a = s * HALF, b = s * (HALF + 0.3);
        g.quad(P(i, a, 0.12), P(i, b, 0.12), P(j, b, 0.12), P(j, a, 0.12), cc);
        g.quad(P(i, a, 0), P(i, a, 0.12), P(j, a, 0.12), P(j, a, 0), cc);
        g.quad(P(i, b, 0.12), P(i, b, -0.9), P(j, b, -0.9), P(j, b, 0.12), shade(cc, 0.8));
      }
    }
    // retaining walls / guardrails
    for (const s of [-1, 1]) {
      const cut = s < 0 ? r.cutL[i] : r.cutR[i];
      const cutj = s < 0 ? r.cutL[j] : r.cutR[j];
      if (skip) continue;
      if (cut > 2.2 && cutj > 2.2) {
        const lat = s * (HALF + 1.0);
        const wh = Math.min(cut - 0.3, 7), whj = Math.min(cutj - 0.3, 7);
        const wc = ((i >> 1) & 1) ? C.wall : C.wall2;
        g.quad(P(i, lat, -0.4), P(i, lat, wh), P(j, lat, whj), P(j, lat, -0.4), wc);
        g.quad(P(i, lat, wh), P(i, lat + s * 0.7, wh + 0.2), P(j, lat + s * 0.7, whj + 0.2), P(j, lat, whj), C.wallTop);
      } else if (!town && (cut < -2.0 || (cut < -0.8 && r.curv[i] > 0.009))) {
        const lat = s * (HALF + 0.75);
        g.quad(P(i, lat, 0.45), P(i, lat, 0.8), P(j, lat, 0.8), P(j, lat, 0.45), C.rail);
        g.quad(P(i, lat, 0.8), P(i, lat + s * 0.1, 0.8), P(j, lat + s * 0.1, 0.8), P(j, lat, 0.8), C.rail);
        if ((i & 1) === 0) {
          const p = P(i, lat + s * 0.15, 0);
          g.box(0.12, 1.4, 0.12, p[0], p[1] + 0.05, p[2], C.post);
        }
      }
    }
    // power poles + wires (left side)
    if (i % 13 === 0 && !(r.cutL[i] > 6)) {
      const lean = noise2(i * 0.31, r.idx) * 0.05;
      const p = P(i, -(HALF + 2.4), -0.5);
      const ry = Math.atan2(r.tx[i], r.tz[i]);
      g.box(0.24, 8.6, 0.24, p[0], p[1] + 4.3, p[2], C.pole, ry, lean, 0);
      const top = [p[0], p[1] + 8.3, p[2]];
      g.box(1.4, 0.12, 0.12, top[0], top[1] - 0.3, top[2], C.pole, ry);
      const rgx = -r.tz[i], rgz = r.tx[i];
      if (lastPole) {
        for (const o of [-0.6, 0, 0.6]) {
          const a = [lastPole[0] + lastPole[3] * o, lastPole[1] - 0.3, lastPole[2] + lastPole[4] * o];
          const b = [top[0] + rgx * o, top[1] - 0.3, top[2] + rgz * o];
          let prev = a;
          for (let k = 1; k <= 4; k++) {
            const f = k / 4;
            const sag = Math.sin(f * Math.PI) * 0.9;
            const q = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - sag, a[2] + (b[2] - a[2]) * f];
            wire.push(prev[0], prev[1], prev[2], q[0], q[1], q[2]);
            prev = q;
          }
        }
      }
      lastPole = [top[0], top[1], top[2], rgx, rgz];
    }
    // km posts
    if (i % 167 === 5 && !town) {
      const p = P(i, HALF + 1.3, -0.3);
      const ry = Math.atan2(r.tx[i], r.tz[i]);
      g.box(0.3, 0.8, 0.16, p[0], p[1] + 0.4, p[2], C.kmW, ry);
      g.box(0.3, 0.22, 0.17, p[0], p[1] + 0.85, p[2], (i / 167) & 1 ? C.kmY : C.kmR, ry);
    }
    // street lamps in towns
    if (town && i % 10 === 0) {
      const s = (i / 10) & 1 ? 1 : -1;
      const p = P(i, s * (HALF + 1.6), -0.3);
      const ry = Math.atan2(r.tx[i], r.tz[i]);
      g.box(0.16, 7, 0.16, p[0], p[1] + 3.5, p[2], C.lampPole, ry);
      const arm = P(i, s * (HALF + 0.4), 6.8);
      const mid = [(p[0] + arm[0]) / 2, arm[1], (p[2] + arm[2]) / 2];
      g.box(0.1, 0.1, 1.4, mid[0], mid[1], mid[2], C.lampPole, ry + Math.PI / 2);
      lamps.box(0.5, 0.14, 0.3, arm[0], arm[1] - 0.12, arm[2], [1, 1, 1], ry);
      const c = P(i, s * (HALF - 1.0), 0.04);
      const R = 4.5;
      for (let k = 0; k < 10; k++) {
        const a0 = (k / 10) * Math.PI * 2, a1 = ((k + 1) / 10) * Math.PI * 2;
        pools.tri(c, [c[0] + Math.cos(a0) * R, c[1], c[2] + Math.sin(a0) * R], [c[0] + Math.cos(a1) * R, c[1], c[2] + Math.sin(a1) * R], [1, 1, 1]);
      }
    }
  }
  // junction discs (where other roads join this one)
  for (const jn of r.junctions) {
    if (jn.i < i0 || jn.i >= i1) continue;
    const cx = r.x[jn.i], cz = r.z[jn.i], cy = r.h[jn.i] - 0.03;
    const R = HALF + 4;
    for (let k = 0; k < 16; k++) {
      const a0 = (k / 16) * Math.PI * 2, a1 = ((k + 1) / 16) * Math.PI * 2;
      g.tri([cx, cy, cz], [cx + Math.cos(a0) * R, cy, cz + Math.sin(a0) * R], [cx + Math.cos(a1) * R, cy, cz + Math.sin(a1) * R], C.disc);
    }
  }
  const group = new THREE.Group();
  if (!g.empty) {
    const m = new THREE.Mesh(g.build(), roadMaterial());
    m.receiveShadow = true;
    group.add(m);
  }
  if (!lamps.empty) group.add(new THREE.Mesh(lamps.build(), nightMats.lamp));
  if (!pools.empty) { const pm = new THREE.Mesh(pools.build(), nightMats.pool); pm.renderOrder = 2; group.add(pm); }
  if (wire.length) {
    const wg = new THREE.BufferGeometry();
    wg.setAttribute('position', new THREE.Float32BufferAttribute(wire, 3));
    group.add(new THREE.LineSegments(wg, wireMat));
  }
  return group;
}

export class RoadRenderer {
  constructor(scene) {
    this.scene = scene;
    this.pieces = [];
    for (const r of roads) {
      for (let i0 = 0; i0 < r.n; i0 += PIECE) {
        const i1 = Math.min(r.n, i0 + PIECE + 1);
        // bounding circle
        let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
        for (let i = i0; i < i1; i++) { x0 = Math.min(x0, r.x[i]); x1 = Math.max(x1, r.x[i]); z0 = Math.min(z0, r.z[i]); z1 = Math.max(z1, r.z[i]); }
        this.pieces.push({ r, i0, i1, cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, rad: Math.hypot(x1 - x0, z1 - z0) / 2, obj: null });
      }
    }
    this.range = 1700;
  }
  update(px, pz, maxBuild = 2) {
    let built = 0;
    for (const p of this.pieces) {
      const d = Math.hypot(p.cx - px, p.cz - pz) - p.rad;
      if (d < this.range) {
        if (!p.obj && built < maxBuild) {
          p.obj = buildPiece(p.r, p.i0, p.i1);
          this.scene.add(p.obj);
          built++;
        }
      } else if (p.obj && d > this.range + 300) {
        this.scene.remove(p.obj);
        p.obj.traverse((o) => { if (o.geometry) o.geometry.dispose(); });
        p.obj = null;
      }
    }
    return built;
  }
}

// Leaf-card vegetation using the foliage atlas (see materials.js). One geometry per plant type, one material.
import * as THREE from 'three';
import { uvRect } from '../materials.js';
import { mulberry32 } from '../util.js';

class FGeo {
  constructor() { this.p = []; this.n = []; this.uv = []; this.i = []; }
  v(p, n, uv) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.uv.push(uv[0], uv[1]); return this.p.length / 3 - 1; }
  // quad from 4 corners (a,b,c,d ccw) with per-vertex normals and region uvs (u along a->b)
  quad(a, b, c, d, na, nb, nc, nd, R) {
    const [u0, v0, u1, v1] = R;
    const ia = this.v(a, na, [u0, v0]), ib = this.v(b, nb, [u1, v0]), ic = this.v(c, nc, [u1, v1]), id = this.v(d, nd, [u0, v1]);
    this.i.push(ia, ib, ic, ia, ic, id);
  }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// trunk along a polyline of points with radii
function trunk(G, pts, radii, R, seg = 6) {
  const [u0, v0, u1, v1] = R;
  let len = 0;
  const L = [0];
  for (let k = 1; k < pts.length; k++) { len += pts[k].distanceTo(pts[k - 1]); L.push(len); }
  const rings = [];
  for (let k = 0; k < pts.length; k++) {
    const ring = [];
    for (let s = 0; s <= seg; s++) {
      const a = (s / seg) * Math.PI * 2;
      const n = V(Math.cos(a), 0.1, Math.sin(a)).normalize();
      const p = pts[k].clone().add(V(Math.cos(a) * radii[k], 0, Math.sin(a) * radii[k]));
      ring.push(G.v(p, n, [u0 + (u1 - u0) * (s / seg), v0 + (v1 - v0) * ((L[k] / Math.max(len, 1)) * 0.98)]));
    }
    rings.push(ring);
  }
  for (let k = 0; k < rings.length - 1; k++) for (let s = 0; s < seg; s++) {
    const a = rings[k][s], b = rings[k][s + 1], c = rings[k + 1][s + 1], d = rings[k + 1][s];
    G.i.push(a, d, c, a, c, b);
  }
}

// a card facing roughly outward from a center, normals bent outward (soft canopy lighting)
function card(G, center, pos, size, R, rnd, outward = true, tiltDown = 0) {
  const out = pos.clone().sub(center); if (out.lengthSq() < 1e-4) out.set(0, 1, 0); out.normalize();
  // random orientation biased to face outward
  const nrm = out.clone().add(V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).multiplyScalar(1.4)).normalize();
  let t1 = V(0, 1, 0).cross(nrm); if (t1.lengthSq() < 1e-4) t1 = V(1, 0, 0); t1.normalize();
  const t2 = nrm.clone().cross(t1).normalize();
  const rot = rnd() * Math.PI * 2;
  const ax = t1.clone().multiplyScalar(Math.cos(rot)).add(t2.clone().multiplyScalar(Math.sin(rot))).multiplyScalar(size / 2);
  const ay = t2.clone().multiplyScalar(Math.cos(rot)).sub(t1.clone().multiplyScalar(Math.sin(rot))).multiplyScalar(size / 2);
  const a = pos.clone().sub(ax).sub(ay), b = pos.clone().add(ax).sub(ay), c = pos.clone().add(ax).add(ay), d = pos.clone().sub(ax).add(ay);
  const nn = (p) => (outward ? p.clone().sub(center).normalize().lerp(V(0, 1, 0), 0.3).normalize() : nrm);
  G.quad(a, b, c, d, nn(a), nn(b), nn(c), nn(d), R);
  void tiltDown;
}

export function broadleaf(seed = 1, small = false) {
  const rnd = mulberry32(seed);
  const G = new FGeo();
  const H = small ? 2.6 : 4.4;
  trunk(G, [V(0, -0.3, 0), V(0.15, H * 0.5, 0.05), V(0.05, H, -0.1)], [0.32, 0.24, 0.17], uvRect('barkDark'));
  // branches
  for (let b = 0; b < 3; b++) {
    const a = b * 2.1 + rnd();
    trunk(G, [V(0.05, H * 0.85, -0.1), V(Math.cos(a) * 1.6, H + 1.3, Math.sin(a) * 1.6)], [0.12, 0.06], uvRect('barkDark'), 4);
  }
  const C = V(0, H + 1.9, 0), RX = small ? 2.1 : 3.4, RY = small ? 1.7 : 2.5;
  const R = uvRect('leaf');
  const n = small ? 20 : 36;
  for (let k = 0; k < n; k++) {
    const th = rnd() * Math.PI * 2, ph = Math.acos(rnd() * 1.6 - 0.6), r = 0.55 + rnd() * 0.45;
    const p = V(Math.sin(ph) * Math.cos(th) * RX * r, Math.cos(ph) * RY * r, Math.sin(ph) * Math.sin(th) * RX * r).add(C);
    card(G, C.clone().add(V(0, -1, 0)), p, (small ? 1.9 : 2.8) * (0.8 + rnd() * 0.4), R, rnd);
  }
  return G.build();
}

export function pine(seed = 2) {
  const rnd = mulberry32(seed);
  const G = new FGeo();
  trunk(G, [V(0, -0.3, 0), V(0, 6, 0), V(0, 11.5, 0)], [0.28, 0.16, 0.04], uvRect('barkDark'));
  const R = uvRect('pine');
  const tiers = 9;
  for (let t = 0; t < tiers; t++) {
    const y = 2.4 + t * 1.05, rad = 3.1 * (1 - t / tiers) + 0.5;
    const n = 8;
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2 + rnd() * 0.6 + t;
      const dir = V(Math.cos(a), 0, Math.sin(a));
      const base = V(0, y, 0), tip = dir.clone().multiplyScalar(rad).add(V(0, -rad * 0.4, 0)).add(base);
      const up = dir.clone().multiplyScalar(0.6).add(V(0, 1, 0)).normalize();
      // two crossed cards per branch (flat + upright) so it reads from every angle; u runs base -> tip
      const sideA = V(-dir.z, 0, dir.x).multiplyScalar(rad * 0.55 + 0.4);
      const sideB = V(0, 1, 0).multiplyScalar(rad * 0.4 + 0.3);
      for (const side of [sideA, sideB]) {
        const a0 = base.clone().sub(side.clone().multiplyScalar(0.5)), b0 = tip.clone().sub(side), c0 = tip.clone().add(side), d0 = base.clone().add(side.clone().multiplyScalar(0.5));
        G.quad(a0, b0, c0, d0, up, up, up, up, R);
      }
    }
  }
  for (let k = 0; k < 2; k++) {
    const a = k * Math.PI / 2, dx = Math.cos(a) * 0.5, dz = Math.sin(a) * 0.5;
    const up = V(0, 1, 0);
    G.quad(V(-dx, 10.5, -dz), V(-dx, 12.4, -dz), V(dx, 12.4, dz), V(dx, 10.5, dz), up, up, up, up, R);
  }
  return G.build();
}

export function palm(seed = 3) {
  const rnd = mulberry32(seed);
  const G = new FGeo();
  const lean = 0.08 + rnd() * 0.12;
  const pts = [], radii = [];
  for (let k = 0; k <= 6; k++) { const t = k / 6; pts.push(V(Math.sin(lean) * 9 * t * t, t * 9, 0)); radii.push(0.24 - t * 0.07); }
  trunk(G, pts, radii, uvRect('bark'), 7);
  const top = pts[pts.length - 1];
  const R = uvRect('frond');
  const [u0, v0, u1, v1] = R;
  const fronds = 11;
  for (let f = 0; f < fronds; f++) {
    const a = (f / fronds) * Math.PI * 2 + rnd() * 0.3;
    const dir = V(Math.cos(a), 0, Math.sin(a)), side = V(-dir.z, 0, dir.x);
    const L = 3.6 + rnd() * 1.0, rise = 0.6 + rnd() * 0.6, droop = 2.2 + rnd() * 1.2;
    const segs = 6;
    let prev = null;
    for (let s = 0; s <= segs; s++) {
      const t = s / segs;
      const c = top.clone().add(dir.clone().multiplyScalar(L * t)).add(V(0, rise * t - droop * t * t, 0));
      const w = 0.75 * Math.sin(Math.min(1, t * 1.25 + 0.12) * Math.PI);
      const l = c.clone().add(side.clone().multiplyScalar(w)).add(V(0, -w * 0.25, 0)), r = c.clone().sub(side.clone().multiplyScalar(w)).add(V(0, -w * 0.25, 0));
      const nUp = V(0, 1, 0).add(dir.clone().multiplyScalar(t * 0.5)).normalize();
      const u = u0 + (u1 - u0) * t;
      const il = G.v(l, nUp, [u, v1]), ir = G.v(r, nUp, [u, v0]);
      if (prev) G.i.push(prev[0], prev[1], ir, prev[0], ir, il);
      prev = [il, ir];
    }
  }
  return G.build();
}

export function banana(seed = 4) {
  const rnd = mulberry32(seed);
  const G = new FGeo();
  trunk(G, [V(0, -0.2, 0), V(0, 2.4, 0)], [0.17, 0.13], uvRect('bark'), 6);
  const R = uvRect('banana');
  const [u0, v0, u1, v1] = R;
  for (let f = 0; f < 7; f++) {
    const a = (f / 7) * Math.PI * 2 + rnd() * 0.4;
    const dir = V(Math.cos(a), 0, Math.sin(a)), side = V(-dir.z, 0, dir.x);
    const L = 2.0 + rnd() * 0.6;
    let prev = null;
    for (let s = 0; s <= 5; s++) {
      const t = s / 5;
      const c = V(0, 2.3, 0).add(dir.clone().multiplyScalar(L * t)).add(V(0, 1.1 * t - 1.3 * t * t, 0));
      const w = 0.42;
      const l = c.clone().add(side.clone().multiplyScalar(w)), r = c.clone().sub(side.clone().multiplyScalar(w));
      const n = V(0, 1, 0);
      const u = u0 + (u1 - u0) * t;
      const il = G.v(l, n, [u, v1]), ir = G.v(r, n, [u, v0]);
      if (prev) G.i.push(prev[0], prev[1], ir, prev[0], ir, il);
      prev = [il, ir];
    }
  }
  return G.build();
}

export function teaBush(seed = 5) {
  const rnd = mulberry32(seed);
  const G = new FGeo();
  const C = V(0, 0.35, 0);
  for (let k = 0; k < 16; k++) {
    const th = rnd() * Math.PI * 2, r = rnd();
    const p = V(Math.cos(th) * 0.75 * r, 0.25 + rnd() * 0.55, Math.sin(th) * 1.1 * r);
    card(G, C.clone().add(V(0, -0.5, 0)), p, 0.9, uvRect('tea'), rnd);
  }
  return G.build();
}

export function grassTuft(seed = 6) {
  const rnd = mulberry32(seed);
  const G = new FGeo();
  const R = uvRect('grass');
  for (let k = 0; k < 3; k++) {
    const a = (k / 3) * Math.PI + rnd() * 0.3;
    const dx = Math.cos(a) * 0.5, dz = Math.sin(a) * 0.5;
    const up = V(0, 1, 0);
    G.quad(V(-dx, 0, -dz), V(dx, 0, dz), V(dx, 0.75, dz), V(-dx, 0.75, -dz), up, up, up, up, [R[0], R[1], R[2], R[3]]);
  }
  return G.build();
}

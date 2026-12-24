// Pools: many copies of one shape in ONE draw call. The copies are sorted into squares of land; whenever the camera has moved or turned, the squares that matter
// (close enough, and in view or close beside the rider for their shadows) are copied together. Used for buildings, roofs, lamp posts and small street things.
import * as THREE from 'three';
const POOLS = [], last = { x: 1e9, z: 0, fx: 0, fz: 1, k: 0 }, F = new THREE.Vector3(), SH = 95; // SH: metres around the camera inside which copies may throw a shadow into the picture
let hooked = null;
export class Kolam {
  // L: [{ x, z, r (reach), m (Matrix4), c (colour), e (values of the extra attribute) }]; far / near: metres between which a square is shown; extra: [name, size]
  constructor(scene, geo, mat, L, { far = 400, near = 0, cell = 100, shadow = true, receive = true, extra = null } = {}) {
    const C = new Map(); for (const q of L) { const k = Math.floor(q.x / cell) + ',' + Math.floor(q.z / cell); (C.get(k) || C.set(k, []).get(k)).push(q); } const n = L.length, M = new Float32Array(n * 16), K = new Float32Array(n * 3), E = extra && new Float32Array(n * extra[1]), c = new THREE.Color(); this.C = []; this.src = [M, K, E]; this.far = far; this.near = near; this.shadow = shadow; let i = 0;
    for (const [k, Q] of C) { const [a, b] = k.split(',').map(Number), o = { i, n: Q.length, x: (a + 0.5) * cell, z: (b + 0.5) * cell, r: 0 }; for (const q of Q) { q.m.toArray(M, i * 16); c.set(q.c ?? 0xffffff).toArray(K, i * 3); if (E) E.set(q.e, i * extra[1]); o.r = Math.max(o.r, Math.hypot(q.x - o.x, q.z - o.z) + (q.r || 2)); i++; } this.C.push(o); }
    const g = extra ? geo.clone() : geo, o = (this.o = new THREE.InstancedMesh(g, mat, n)); o.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); if (extra) g.setAttribute(extra[0], (this.ex = new THREE.InstancedBufferAttribute(new Float32Array(n * extra[1]), extra[1]))); this.dst = [o.instanceMatrix, o.instanceColor, this.ex]; for (const d of this.dst) d?.setUsage(THREE.DynamicDrawUsage);
    o.count = 0; o.frustumCulled = false; o.castShadow = shadow; o.receiveShadow = receive; o.matrixAutoUpdate = false; if (shadow) { o.onBeforeShadow = () => { this.all = o.count; o.count = this.close; }; o.onAfterShadow = () => { o.count = this.all; }; } scene.add(o); POOLS.push(this); hook(scene);
  }
  fill(p, w) { // w: half angle of the view
    let n = 0; const put = (c) => { this.src.forEach((s, k) => { if (!s) return; const z = k ? (k === 1 ? 3 : this.ex.itemSize) : 16; this.dst[k].array.set(s.subarray(c.i * z, (c.i + c.n) * z), n * z); }); n += c.n; }, late = [];
    for (const c of this.C) { const dx = c.x - p.x, dz = c.z - p.z, d = Math.hypot(dx, dz); if (d - 70 > this.far || (this.near && d - 70 <= this.near)) continue; if (d - c.r < SH) { put(c); continue; } if (Math.abs(Math.atan2(dx * last.fz - dz * last.fx, dx * last.fx + dz * last.fz)) < w + Math.asin(Math.min(1, c.r / d))) late.push(c); }
    this.close = n; for (const c of late) put(c); this.o.count = n; this.o.visible = n > 0; if (n) for (const d of this.dst) if (d) { d.clearUpdateRanges(); d.addUpdateRange(0, n * d.itemSize); d.needsUpdate = true; }
  }
}
// before every picture of the scene, with the camera that draws it
function hook(scene) {
  if (hooked === scene) return; hooked = scene; const old = scene.onBeforeRender; scene.onBeforeRender = function (r, s, cam, t) {
    old?.call(this, r, s, cam, t); if (!cam.isPerspectiveCamera) return; const p = cam.position; cam.getWorldDirection(F); const l = Math.hypot(F.x, F.z), down = l < 0.5, fx = down ? last.fx : F.x / l, fz = down ? last.fz : F.z / l, key = POOLS.length + cam.fov + cam.aspect * 100 + (down ? 1e4 : 0) + Math.round(p.y / 60);
    if (Math.hypot(p.x - last.x, p.z - last.z) < 7 && fx * last.fx + fz * last.fz > 0.9962 && key === last.k) return; last.x = p.x; last.z = p.z; last.fx = fx; last.fz = fz; last.k = key; const w = down ? 4 : Math.atan((Math.tan((cam.fov * Math.PI) / 360) * Math.hypot(cam.aspect, 0.35)) / Math.max(0.4, l)) + 0.14; for (const q of POOLS) q.fill(p, w); };
}

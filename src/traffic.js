import * as THREE from 'three';
import { Geo, col, mat4, vcMaterialFront, clamp, mulberry32 } from './util.js';
import { roads, roadQuery, sampleRoad, HALF } from './world/roads.js';
import { TOWNS } from './world/map.js';
import { vehicle, GLBRider, riderClone, fitBike, JACKETS, HELMETS } from './models.js';
import { SPECS } from './bike/bikes.js';

const ANGKOT = ['#2e9b4f', '#2a62b0', '#e0b820', '#c0392b', '#8e44ad', '#16a085', '#e67e22'];
const CARC = ['#e8e8e8', '#202020', '#8a8f96', '#b03030', '#1f4f8a', '#c0c0c0', '#f2f2f2', '#5a5f66'];
const MODEL_POOL = {
  angkot: [['minibus', ANGKOT], ['van', ANGKOT], ['van', CARC]],
  car: [['car1', CARC], ['car2', CARC], ['suv', CARC], ['hatchback', null], ['pickup', null]],
  truck: [['boxtruck', null], ['truck', null], ['pickup', null]],
  bus: [['bus', null]],
  moto: [['moped', null], ['moped', null], ['scooter', null], ['scooter', null], ['sport', null]],
};
const MOTO_SPEC = { moped: 'bebek', scooter: 'matic', sport: 'sport' };

// ---------- vehicle models ----------
function wheels(g, xs, zs, r, w) {
  for (const x of xs) for (const z of zs) g.add(new THREE.CylinderGeometry(r, r, w, 10), mat4(x, r, z, 0, 1, 1, 1, 0, Math.PI / 2), col('#161616'));
}
function angkot(color) {
  const g = new Geo();
  g.box(1.65, 1.25, 4.2, 0, 1.15, 0, col(color));
  g.box(1.6, 0.55, 1.0, 0, 0.75, 2.45, col(color));
  g.box(1.55, 0.6, 0.06, 0, 1.45, 2.11, col('#26323c'), 0, -0.25);
  g.box(1.67, 0.5, 3.0, 0, 1.45, -0.4, col('#2c3a44'));
  g.box(1.7, 0.1, 4.25, 0, 0.55, 0, col('#222'));
  g.box(1.5, 0.12, 2.4, 0, 1.84, -0.5, col('#555'));
  wheels(g, [-0.78, 0.78], [-1.3, 1.6], 0.33, 0.22);
  return g.build();
}
function car(color) {
  const g = new Geo();
  g.box(1.75, 0.7, 4.3, 0, 0.75, 0, col(color));
  g.box(1.6, 0.6, 2.2, 0, 1.4, -0.3, col(color));
  g.box(1.62, 0.45, 2.0, 0, 1.4, -0.3, col('#24303a'));
  g.box(1.78, 0.12, 4.32, 0, 0.42, 0, col('#1c1c1c'));
  wheels(g, [-0.8, 0.8], [-1.35, 1.35], 0.32, 0.22);
  return g.build();
}
function truck(cab, cargo) {
  const g = new Geo();
  g.box(2.1, 1.9, 1.8, 0, 1.75, 2.6, col(cab));
  g.box(2.0, 0.7, 0.06, 0, 2.15, 3.51, col('#25313b'));
  g.box(2.3, 2.4, 4.8, 0, 2.15, -0.9, col(cargo));
  g.box(2.2, 0.3, 6.4, 0, 0.75, 0.2, col('#2a2a2a'));
  wheels(g, [-0.95, 0.95], [-2.4, -1.4, 2.6], 0.45, 0.3);
  return g.build();
}
function bus() {
  const g = new Geo();
  g.box(2.4, 2.6, 10, 0, 1.9, 0, col('#f0f0ea'));
  g.box(2.42, 0.9, 9.4, 0, 2.4, -0.1, col('#26323c'));
  g.box(2.44, 0.35, 10.02, 0, 1.2, 0, col('#2a7ab8'));
  g.box(2.44, 0.2, 10.02, 0, 1.5, 0, col('#e0a020'));
  wheels(g, [-1.05, 1.05], [-3.4, 3.2], 0.5, 0.3);
  return g.build();
}
function moto(color, jacket) {
  const g = new Geo();
  g.add(new THREE.CylinderGeometry(0.3, 0.3, 0.09, 10), mat4(0, 0.3, 0.62, 0, 1, 1, 1, 0, Math.PI / 2), col('#161616'));
  g.add(new THREE.CylinderGeometry(0.3, 0.3, 0.09, 10), mat4(0, 0.3, -0.62, 0, 1, 1, 1, 0, Math.PI / 2), col('#161616'));
  g.box(0.32, 0.4, 1.2, 0, 0.62, -0.1, col(color));
  g.box(0.4, 0.55, 0.12, 0, 0.72, 0.42, col(color), 0, -0.25);
  g.box(0.28, 0.1, 0.7, 0, 0.86, -0.3, col('#1d1d1d'));
  g.box(0.4, 0.55, 0.25, 0, 1.25, -0.25, col(jacket), 0, 0.3);
  g.add(new THREE.SphereGeometry(0.16, 8, 6), mat4(0, 1.68, -0.12), col(['#e9e9e6', '#c03030', '#202020', '#2a62b0'][Math.floor(Math.random() * 4)]));
  g.box(0.16, 0.5, 0.16, 0.16, 0.82, -0.02, col('#3b5a8a'), 0, 1.2);
  g.box(0.16, 0.5, 0.16, -0.16, 0.82, -0.02, col('#3b5a8a'), 0, 1.2);
  g.box(0.6, 0.04, 0.04, 0, 1.05, 0.38, col('#111'));
  return g.build();
}

const KINDS = {
  angkot: { len: 5, r: 2.0, lane: 1.75, v: 1.0, w: 6 },
  car: { len: 4.5, r: 2.0, lane: 1.75, v: 1.1, w: 4 },
  truck: { len: 7, r: 3.0, lane: 1.8, v: 0.8, w: 2 },
  bus: { len: 10, r: 3.6, lane: 1.8, v: 0.9, w: 1 },
  moto: { len: 2, r: 0.9, lane: 2.5, v: 1.05, w: 8 },
};

let GEOS = null;
function geos() {
  if (GEOS) return GEOS;
  GEOS = {
    angkot: ['#2e9b4f', '#2a62b0', '#e0b820', '#c0392b', '#8e44ad', '#16a085'].map(angkot),
    car: ['#e8e8e8', '#202020', '#8a8f96', '#b03030', '#1f4f8a', '#c0c0c0'].map(car),
    truck: [truck('#e2b52a', '#2f6fb0'), truck('#2a8a4a', '#d9d9d9'), truck('#c63a2e', '#e8d090'), truck('#e8e8e8', '#e67e22')],
    bus: [bus()],
    moto: [['#b3161d', '#2b2f36'], ['#202020', '#4a6b3a'], ['#e8e8e8', '#8a2b22'], ['#2a62b0', '#3a3a3a'], ['#3a4554', '#6b4e8a']].map(([a, b]) => moto(a, b)),
  };
  return GEOS;
}

const lightMat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 1, depthWrite: false });

export class Traffic {
  constructor(scene) {
    this.scene = scene;
    this.list = [];
    this.timer = 0;
    this.rnd = mulberry32(99);
    this.density = 1;
    this.mat = vcMaterialFront();
    // lights: one instanced mesh of small quads; 4 per vehicle
    const lg = new THREE.PlaneGeometry(0.28, 0.16);
    this.maxLights = 4 * 90;
    this.lights = new THREE.InstancedMesh(lg, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false }), this.maxLights);
    this.lights.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.lights.frustumCulled = false;
    this.lights.count = 0;
    scene.add(this.lights);
    this.tmp = {};
    this.night = 0;
    void lightMat;
  }
  cap(px, pz) {
    // low on mountain passes, moderate near towns, a bit more on Pantura
    let town = 0;
    for (const t of TOWNS) { const d = Math.hypot(t.x - px, t.z - pz); if (d < t.r + 700) town = Math.max(town, 1 - Math.max(0, d - t.r) / 700); }
    const q = roadQuery(px, pz);
    const trunk = q && q.road.kind === 'trunk' ? 1 : 0;
    // density 1 = medium: ~12 around you on a mountain pass, ~30 in town, more on Pantura
    return Math.round((12 + town * 18 + trunk * 10) * this.density);
  }
  makeMesh(kind) {
    const rnd = this.rnd;
    const pool = MODEL_POOL[kind];
    const [key, colors] = pool[Math.floor(rnd() * pool.length)];
    const tint = colors ? colors[Math.floor(rnd() * colors.length)] : null;
    const obj = vehicle(key, tint);
    if (!obj) return null;
    let len = obj.userData.size ? obj.userData.size.z : KINDS[kind].len;
    if (kind === 'moto') {
      const rid = this.motoRider(key);
      if (rid) {
        const g = new THREE.Group();
        obj.scale.multiplyScalar(rid.scale);
        g.add(obj);
        g.add(riderClone(rid.rider, JACKETS[Math.floor(rnd() * JACKETS.length)]));
        return { obj: g, len: len * rid.scale };
      }
    }
    return { obj, len };
  }
  motoRider(key) {
    this.riders = this.riders || {};
    if (!(key in this.riders)) {
      const r = new GLBRider({ helmet: HELMETS[Math.floor(this.rnd() * HELMETS.length)] });
      if (r.ok) { const bk = vehicle(key); r.pose('ride', bk ? fitBike(bk, SPECS[MOTO_SPEC[key]].pose) : SPECS[MOTO_SPEC[key]].pose); this.riders[key] = { rider: r, scale: bk ? bk.scale.x : 1 }; } else this.riders[key] = null;
    }
    return this.riders[key];
  }
  spawnOne(px, pz, camFwd) {
    const rnd = this.rnd;
    const ang = rnd() * Math.PI * 2, dist = 90 + rnd() * 520;
    const x = px + Math.cos(ang) * dist, z = pz + Math.sin(ang) * dist;
    const q = roadQuery(x, z);
    if (!q || q.d > 30) return;
    const r = q.road;
    // keep pop-in out of view when close
    const dx = x - px, dz = z - pz;
    if (dist < 240 && camFwd && (dx * camFwd.x + dz * camFwd.z) / dist > 0.45) return;
    const town = q.town > 0;
    const dens = town ? 1 : r.density;
    if (rnd() > dens) return;
    for (const v of this.list) if (v.road === r && Math.abs(v.s - q.s) < 30) return;
    // pick kind
    const pool = town ? ['angkot', 'angkot', 'car', 'moto', 'moto', 'moto', 'moto', 'car'] : r.kind === 'trunk' ? ['truck', 'truck', 'bus', 'car', 'car', 'moto', 'moto', 'angkot'] : ['moto', 'moto', 'moto', 'car', 'car', 'angkot', 'truck'];
    const kind = pool[Math.floor(rnd() * pool.length)];
    let mesh, mlen = null;
    const made = this.makeMesh(kind);
    if (made) { mesh = made.obj; mlen = made.len; }
    else {
      const G = geos()[kind];
      mesh = new THREE.Mesh(G[Math.floor(rnd() * G.length)], this.mat);
      mesh.castShadow = true;
    }
    this.scene.add(mesh);
    const K = mlen ? { ...KINDS[kind], len: mlen } : KINDS[kind];
    const dir = rnd() < 0.5 ? 1 : -1;
    const base = r.kind === 'trunk' ? 19 : r.kind === 'coast' ? 15 : 13;
    const v = { kind, K, mesh, road: r, s: q.s, dir, speed: base * K.v * 0.8, base: base * K.v * (0.85 + rnd() * 0.3), lat: 0, x, z, yaw: 0 };
    this.list.push(v);
  }
  remove(v) {
    this.scene.remove(v.mesh);
    const i = this.list.indexOf(v);
    if (i >= 0) this.list.splice(i, 1);
  }
  clear() { for (const v of [...this.list]) this.remove(v); }
  update(dt, player, camFwd) {
    const px = player.x, pz = player.z;
    this.timer -= dt;
    const cap = this.cap(px, pz);
    if (this.timer <= 0) {
      this.timer = 0.2;
      if (this.list.length < cap) for (let k = 0; k < 12 && this.list.length < cap; k++) this.spawnOne(px, pz, camFwd);
    }
    const S = this.tmp;
    for (const v of [...this.list]) {
      const r = v.road;
      // target speed: road kind, town, curvature ahead
      let tgt = v.base;
      if (r.town[Math.floor(clamp(v.s / r.step, 0, r.n - 1))]) tgt = Math.min(tgt, 9.5 * v.K.v);
      let maxCurv = 0;
      for (let a = 6; a <= 45; a += 13) {
        sampleRoad(r, v.s + v.dir * a, S);
        maxCurv = Math.max(maxCurv, S.curv);
      }
      tgt = Math.min(tgt, Math.sqrt(3.2 / Math.max(maxCurv, 0.0005)));
      // follow vehicle ahead (same road, same direction)
      let gap = Infinity;
      for (const o of this.list) {
        if (o === v || o.road !== r || o.dir !== v.dir) continue;
        let ds = (o.s - v.s) * v.dir;
        if (r.closed) { if (ds < 0) ds += r.length; if (ds > r.length / 2) continue; }
        if (ds > 0 && ds < gap && Math.abs(o.K.lane - v.K.lane) < 0.6) gap = ds;
      }
      // player ahead in our lane
      const pdx = px - v.x, pdz = pz - v.z;
      const fx = Math.sin(v.yaw), fz = Math.cos(v.yaw);
      const along = pdx * fx + pdz * fz, side = Math.abs(pdx * fz - pdz * fx);
      if (along > 0 && along < 30 && side < 2.2) gap = Math.min(gap, along);
      const need = v.K.len + 6;
      if (gap < need + 25) tgt = Math.min(tgt, Math.max(0, (gap - need) * 0.6));
      v.speed += clamp(tgt - v.speed, -6 * dt, 2.2 * dt);
      v.s += v.speed * v.dir * dt;
      if (r.closed) v.s = ((v.s % r.length) + r.length) % r.length;
      // ends / junctions
      if (!r.closed && (v.s < 0 || v.s > r.length)) {
        const atStart = v.s < 0;
        const j = atStart ? r.startJoin : r.endJoin;
        if (j) {
          v.road = j.road; v.s = j.i * j.road.step; v.dir = this.rnd() < 0.5 ? 1 : -1; v.justTurned = 3;
        } else { this.remove(v); continue; }
      } else if (r.junctions.length && this.rnd() < 0.5) {
        // possibly turn into a side road when passing its junction
        const i = Math.floor(v.s / r.step);
        for (const jn of r.junctions) {
          if (Math.abs(jn.i - i) <= 0 && !v.justTurned) {
            if (this.rnd() < 0.35) {
              v.road = jn.road; v.dir = jn.end === 0 ? 1 : -1; v.s = jn.end === 0 ? 4 : jn.road.length - 4;
              v.justTurned = 3;
            }
            break;
          }
        }
      }
      if (v.justTurned) { v.justTurned -= dt; if (v.justTurned <= 0) v.justTurned = 0; }
      sampleRoad(v.road, v.s, S);
      const rx = -S.tz, rz = S.tx;
      const lat = -v.dir * v.K.lane; // keep left
      v.lat += (lat - v.lat) * Math.min(1, dt * 2);
      v.x = S.x + rx * v.lat; v.z = S.z + rz * v.lat;
      const tx = S.tx * v.dir, tz = S.tz * v.dir;
      v.yaw = Math.atan2(tx, tz);
      const h0 = S.h;
      sampleRoad(v.road, v.s + v.dir * v.K.len * 0.5, S);
      const pitch = Math.atan2(S.h - h0, v.K.len * 0.5);
      v.mesh.position.set(v.x, h0 + 0.02, v.z);
      v.mesh.rotation.set(-pitch, v.yaw, 0, 'YXZ');
      if (v.kind === 'moto') v.mesh.rotation.z = clamp(-v.speed * (S.curv || 0) * 0.5, -0.4, 0.4) * (v.dir);
      if (Math.hypot(v.x - px, v.z - pz) > 800) this.remove(v);
    }
    // collisions with the player: push player, bleed speed
    for (const v of this.list) {
      const dx = px - v.x, dz = pz - v.z;
      const fx = Math.sin(v.yaw), fz = Math.cos(v.yaw);
      const along = dx * fx + dz * fz, side = dx * fz - dz * fx;
      const hl = v.K.len / 2 + 0.5, hw = (v.kind === 'moto' ? 0.5 : v.kind === 'truck' || v.kind === 'bus' ? 1.3 : 1.0) + 0.4;
      if (Math.abs(along) < hl && Math.abs(side) < hw) {
        const pushSide = hw - Math.abs(side), pushAlong = hl - Math.abs(along);
        if (pushSide < pushAlong) { const s = Math.sign(side) || 1; player.x += fz * s * pushSide; player.z += -fx * s * pushSide; }
        else { const s = Math.sign(along) || 1; player.x += fx * s * pushAlong; player.z += fz * s * pushAlong; }
        player.speed *= 0.9;
        player.bumped = 0.5;
      }
    }
    this.updateLights();
  }
  setNight(n) { this.night = n; }
  updateLights() {
    const n = this.night;
    if (n < 0.05) { this.lights.count = 0; return; }
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(1, 1, 1), e = new THREE.Euler();
    const c = new THREE.Color();
    let k = 0;
    for (const v of this.list) {
      if (k + 4 > this.maxLights) break;
      const fx = Math.sin(v.yaw), fz = Math.cos(v.yaw), rx = fz, rz = -fx;
      const hw = v.kind === 'moto' ? 0 : 0.6, hl = v.K.len / 2 + 0.03;
      const y = v.mesh.position.y + (v.kind === 'moto' ? 0.95 : v.kind === 'truck' || v.kind === 'bus' ? 1.2 : 0.8);
      const items = v.kind === 'moto' ? [[0, 1], [0, -1]] : [[hw, 1], [-hw, 1], [hw, -1], [-hw, -1]];
      for (const [o, f] of items) {
        p.set(v.x + rx * o + fx * hl * f, y, v.z + rz * o + fz * hl * f);
        e.set(0, v.yaw + (f > 0 ? 0 : Math.PI), 0);
        q.setFromEuler(e);
        m.compose(p, q, s);
        this.lights.setMatrixAt(k, m);
        if (f > 0) c.setRGB(1.6 * n, 1.5 * n, 1.2 * n); else c.setRGB(1.4 * n, 0.08, 0.05);
        this.lights.setColorAt(k, c);
        k++;
      }
    }
    this.lights.count = k;
    this.lights.instanceMatrix.needsUpdate = true;
    if (this.lights.instanceColor) this.lights.instanceColor.needsUpdate = true;
  }
}
void HALF;

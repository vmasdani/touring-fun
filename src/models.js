// Loads third-party GLB models (see CREDITS.md), normalizes them (+Z forward, ground at y=0, real size)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';

const BASE = 'assets/models/';
// rot: extra yaw (radians) applied after auto-aligning the longest axis to Z, so the front points to +Z
export const MODEL_DEFS = {
  moped: { url: 'quaternius-man/../s1pierro-scooter/moped.glb', len: 1.98, rot: 0 },
  scooter: { url: 'google-scooter/scooter.glb', len: 1.92, rot: 0 },
  sport: { url: 'jeremy-motorcycle/motorcycle.glb', len: 2.05, rot: 0 },
  car1: { url: 'quaternius-vehicles/car1.glb', len: 4.3, rot: 0, tint: 'Blue' },
  car2: { url: 'quaternius-vehicles/car2.glb', len: 4.3, rot: 0, tint: 'LightBlue' },
  suv: { url: 'quaternius-vehicles/suv.glb', len: 4.6, rot: 0, tint: 'White' },
  pickup: { url: 'quaternius-vehicles/pickup.glb', len: 5.0, rot: 0 },
  truck: { url: 'quaternius-vehicles/truck.glb', len: 6.4, rot: 0 },
  hatchback: { url: 'kaylousberg-hatchback/hatchback.glb', len: 3.9, rot: 0 },
  minibus: { url: 'jeremy-van/minibus.glb', len: 5.0, rot: 0, tint: 'FFFFFF' },
  van: { url: 'pukkbumxdd-van/van.glb', len: 4.9, rot: Math.PI, tint: 'bodywork' },
  boxtruck: { url: 'google-boxtruck/boxtruck.glb', len: 6.6, rot: 0 },
  bus: { url: 'google-bus/bus.glb', len: 11, rot: 0 },
  man: { url: 'quaternius-man/man.glb', height: 1.72, rigged: true },
};
MODEL_DEFS.moped.url = 's1pierro-scooter/moped.glb';

export const T = {}; // loaded templates
export const RIDER_ANIMS = {};

function prepMaterials(root) {
  root.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true; o.receiveShadow = true;
      const ms = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of ms) {
        if (m.metalness !== undefined) { m.metalness = Math.min(m.metalness, 0.15); m.roughness = Math.max(m.roughness ?? 1, 0.55); }
        if (m.name === 'Windows' || m.name === 'glass') { m.color.multiplyScalar(0.6); }
      }
    }
  });
}

function normalizeVehicle(scene, def) {
  const holder = new THREE.Group();
  const inner = new THREE.Group();
  inner.add(scene);
  holder.add(inner);
  scene.updateMatrixWorld(true);
  let box = new THREE.Box3().setFromObject(scene);
  const size = box.getSize(new THREE.Vector3());
  if (size.x > size.z) inner.rotation.y = -Math.PI / 2; // +X -> +Z
  inner.rotation.y += def.rot || 0;
  inner.updateMatrixWorld(true);
  box = new THREE.Box3().setFromObject(inner);
  const s2 = box.getSize(new THREE.Vector3());
  const k = def.len / s2.z;
  inner.scale.setScalar(k);
  inner.updateMatrixWorld(true);
  box = new THREE.Box3().setFromObject(inner);
  const c = box.getCenter(new THREE.Vector3());
  inner.position.set(-c.x, -box.min.y, -c.z);
  holder.userData.size = box.getSize(new THREE.Vector3());
  return holder;
}

export async function loadModels(onProgress) {
  const loader = new GLTFLoader();
  const keys = Object.keys(MODEL_DEFS);
  let done = 0;
  await Promise.all(keys.map(async (k) => {
    const def = MODEL_DEFS[k];
    try {
      const g = await loader.loadAsync(BASE + def.url);
      prepMaterials(g.scene);
      if (def.rigged) {
        T[k] = { scene: g.scene, animations: g.animations };
      } else {
        T[k] = normalizeVehicle(g.scene, def);
      }
    } catch (e) {
      console.warn('model failed', k, e && e.message);
    }
    done++;
    onProgress && onProgress(done / keys.length);
  }));
  // optional user-supplied bikes: assets/models/custom/<bebek|matic|sport>.glb (+ optional .json {"rot":3.14,"len":1.9})
  await Promise.all(['bebek', 'matic', 'sport'].map(async (id) => {
    try {
      const g = await loader.loadAsync(BASE + 'custom/' + id + '.glb');
      let cfg = {};
      try { cfg = await (await fetch(BASE + 'custom/' + id + '.json')).json(); } catch { /* optional */ }
      prepMaterials(g.scene);
      MODEL_DEFS['custom_' + id] = { len: cfg.len || (id === 'sport' ? 2.05 : 1.95), rot: cfg.rot || 0 };
      T['custom_' + id] = normalizeVehicle(g.scene, MODEL_DEFS['custom_' + id]);
    } catch { /* no custom model */ }
  }));
  return T;
}

// clone a vehicle template; optional body tint color
export function vehicle(key, tintHex) {
  const t = T[key];
  if (!t) return null;
  const o = t.clone(true);
  const def = MODEL_DEFS[key] || {};
  if (tintHex != null && def.tint) {
    o.traverse((m) => {
      if (!m.isMesh) return;
      if (Array.isArray(m.material)) m.material = m.material.map((x) => tintMat(x, def.tint, tintHex));
      else m.material = tintMat(m.material, def.tint, tintHex);
    });
  }
  o.userData.size = t.userData.size;
  return o;
}
const tintCache = new Map();
function tintMat(m, name, hex) {
  if (m.name !== name) return m;
  const key = m.uuid + hex;
  let c = tintCache.get(key);
  if (!c) { c = m.clone(); c.color.set(hex); tintCache.set(key, c); }
  return c;
}

// ---------------- rider ----------------
const _q = new THREE.Quaternion(), _wq = new THREE.Quaternion(), _pq = new THREE.Quaternion();
const _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3();

// rotate `bone` (in world space) so that the direction to `childNow` points at `goal`
function aim(bone, childNow, goal) {
  const p = bone.getWorldPosition(new THREE.Vector3());
  const from = childNow.clone().sub(p), to = goal.clone().sub(p);
  if (from.lengthSq() < 1e-10 || to.lengthSq() < 1e-10) return;
  _q.setFromUnitVectors(from.normalize(), to.normalize());
  bone.getWorldQuaternion(_wq);
  bone.parent.getWorldQuaternion(_pq);
  _wq.premultiply(_q);
  bone.quaternion.copy(_pq.invert().multiply(_wq));
  bone.updateMatrixWorld(true);
}
// analytic two-bone IK with a pole target (knee / elbow bend direction)
function twoBone(upper, lower, end, target, pole) {
  const A = upper.getWorldPosition(_v1.clone()), B = lower.getWorldPosition(_v2.clone()), C = end.getWorldPosition(_v3.clone());
  const l1 = A.distanceTo(B), l2 = B.distanceTo(C);
  let d = target.distanceTo(A);
  d = Math.min(Math.max(d, Math.abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3);
  const dir = target.clone().sub(A).normalize();
  const cosA = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d);
  const pl = pole.clone().sub(A);
  pl.sub(dir.clone().multiplyScalar(pl.dot(dir)));
  if (pl.lengthSq() < 1e-8) pl.set(0, 0, 1);
  pl.normalize();
  const M = A.clone().add(dir.clone().multiplyScalar(cosA * l1)).add(pl.multiplyScalar(Math.sqrt(Math.max(0, 1 - cosA * cosA)) * l1));
  aim(upper, B, M);
  const C2 = end.getWorldPosition(new THREE.Vector3());
  const T2 = A.clone().add(dir.multiplyScalar(d));
  aim(lower, C2, T2);
}
function rotateWorld(bone, axis, angle) {
  _q.setFromAxisAngle(axis, angle);
  bone.getWorldQuaternion(_wq); bone.parent.getWorldQuaternion(_pq);
  _wq.premultiply(_q);
  bone.quaternion.copy(_pq.invert().multiply(_wq));
  bone.updateMatrixWorld(true);
}

// Scale a bike model so its seat is at a real-world height (~0.8 m), then measure rider targets
export function fitBike(model, base) {
  let P = measureBike(model, base);
  if (P.seatH) {
    const k = Math.min(1.15, Math.max(0.75, 0.8 / P.seatH));
    if (Math.abs(k - 1) > 0.02) {
      model.scale.multiplyScalar(k);
      if (model.userData.size) model.userData.size = model.userData.size.clone().multiplyScalar(k);
      P = measureBike(model, base);
    }
  }
  return P;
}

// Measure seat, handlebar grips and foot rests from a bike model (in its own space, ground y=0, +Z forward)
export function measureBike(obj, base) {
  const P = JSON.parse(JSON.stringify(base));
  obj.updateMatrixWorld(true);
  // measure in the model's parent space so the model's own scale counts
  const inv = obj.parent ? obj.parent.matrixWorld.clone().invert() : new THREE.Matrix4();
  const meshes = [];
  obj.traverse((o) => { if (o.isMesh) meshes.push(o); });
  const rc = new THREE.Raycaster();
  const down = new THREE.Vector3(0, -1, 0);
  const hitY = (x, z) => {
    rc.set(new THREE.Vector3(x, 4, z).applyMatrix4(obj.matrixWorld), down);
    const h = rc.intersectObjects(meshes, false)[0];
    return h ? h.point.applyMatrix4(inv).y : null;
  };
  const size = obj.userData.size || new THREE.Vector3(0.7, 1.2, 1.9);
  const half = size.z / 2;
  // seat: highest surface around the seat position
  let seat = null;
  for (const dz of [-0.08, 0, 0.08]) { const y = hitY(0, P.seat.z + dz); if (y != null && y < 1.2) seat = Math.max(seat ?? -1, y); }
  if (seat != null) { P.seat.y = seat + 0.07; P.seatH = seat; }
  // grips: widest point in the upper front region
  let best = null;
  const v = new THREE.Vector3(), m = new THREE.Matrix4();
  for (const me of meshes) {
    m.multiplyMatrices(inv, me.matrixWorld);
    const pos = me.geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(m);
      if (v.z < half * 0.15 || v.z > half * 0.9 || v.y < P.seat.y - 0.05 || v.y > P.seat.y + 0.55) continue;
      if (!best || Math.abs(v.x) > Math.abs(best.x)) best = v.clone();
    }
  }
  if (best) {
    const gx = Math.min(0.4, Math.max(0.24, Math.abs(best.x) * 0.92));
    P.handL = [gx, best.y + 0.02, best.z - 0.03]; P.handR = [-gx, best.y + 0.02, best.z - 0.03];
  }
  // feet: floorboard (step-through) or pegs
  const floor = hitY(0.15, P.seat.z + 0.45);
  if (floor != null && floor < P.seat.y - 0.35 && floor > 0.15) {
    P.footL = [0.17, floor + 0.04, P.seat.z + 0.5]; P.footR = [-0.17, floor + 0.04, P.seat.z + 0.5];
  }
  return P;
}
const JACKETS = ['#3a4048', '#3a3f2c', '#5a1f1b', '#1e2b45', '#4a4a4a', '#6b4e2e'];
const HELMETS = [0xe9e9e6, 0x111111, 0xb3161d, 0x2a62b0, 0xe0b820];

export class GLBRider {
  constructor(opts = {}) {
    const t = T.man;
    this.ok = !!t;
    if (!this.ok) return;
    this.root = skClone(t.scene);
    this.group = new THREE.Group();
    this.scaler = new THREE.Group();
    this.scaler.add(this.root);
    this.group.add(this.scaler);
    // scale to real height (bind pose)
    this.root.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(this.root);
    const h = box.max.y - box.min.y;
    this.scaler.scale.setScalar(1.72 / h);
    this.bones = {};
    this.root.traverse((o) => { if (o.isBone || /_end$/.test(o.name)) this.bones[o.name] = o; });
    // clothes
    const jacket = opts.jacket || JACKETS[0];
    this.root.traverse((o) => {
      if (!o.isMesh) return;
      o.frustumCulled = false;
      const recolor = (m) => {
        const c = m.clone();
        if (m.name === 'Shirt') c.color.set(jacket);
        else if (m.name === 'Pants') c.color.set('#3b5a8a');
        else if (m.name === 'Socks') c.color.set('#1a1a1a');
        else if (m.name === 'Skin') c.color.set('#1b1b1b'); // gloves; face is hidden by the helmet
        else if (m.name === 'Hair' || m.name === 'Eyes') c.visible = false; // under the helmet
        c.roughness = 0.85; c.metalness = 0;
        return c;
      };
      o.material = Array.isArray(o.material) ? o.material.map(recolor) : recolor(o.material);
    });
    this.mixer = new THREE.AnimationMixer(this.root);
    this.clips = {};
    for (const a of t.animations) this.clips[a.name.split('|').pop()] = a;
    // full-face helmet: glossy shell, chin bar, dark curved visor
    this.helmet = new THREE.Group();
    const shellMat = new THREE.MeshStandardMaterial({ color: opts.helmet ?? HELMETS[0], roughness: 0.25, metalness: 0.05 });
    const shell = new THREE.Mesh(new THREE.SphereGeometry(0.15, 24, 18), shellMat);
    shell.scale.set(1.0, 1.06, 1.14);
    const chin = new THREE.Mesh(new THREE.SphereGeometry(0.135, 20, 10, 0, Math.PI * 2, Math.PI * 0.55, Math.PI * 0.45), shellMat);
    chin.position.set(0, -0.02, 0.025); chin.scale.set(1, 1.1, 1.18);
    const visor = new THREE.Mesh(new THREE.SphereGeometry(0.154, 24, 12, Math.PI / 2 - 0.85, 1.7, 1.12, 0.52),
      new THREE.MeshStandardMaterial({ color: 0x050608, roughness: 0.04, metalness: 0.6 }));
    visor.scale.set(1.0, 1.06, 1.15);
    const vent = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.012, 0.05), new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.6 }));
    vent.position.set(0, 0.155, 0.04);
    for (const m of [shell, chin, visor]) { m.castShadow = true; }
    this.helmet.add(shell, chin, visor, vent);    this.group.add(this.helmet);
  }
  setClip(name, t = 0.4) {
    this.mixer.stopAllAction();
    const c = this.clips[name];
    if (!c) return;
    const a = this.mixer.clipAction(c);
    a.reset(); a.play();
    this.mixer.setTime(Math.min(t, c.duration * 0.999));
    // reset non-animated drift
  }
  // P: targets in the bike's space (+Z forward, +X = rider's left); the group is posed at identity
  pose(name, P) {
    if (!this.ok) return;
    this.group.position.set(0, 0, 0); this.group.rotation.set(0, 0, 0);
    const saveParent = this.group.parent;
    if (saveParent) saveParent.remove(this.group);
    const B = this.bones;
    this.setClip(name === 'ride' ? 'Man_Sitting' : 'Man_Idle', name === 'ride' ? 1.0 : 0.2);
    this.scaler.position.set(0, 0, 0);
    this.group.updateMatrixWorld(true);
    const hips = B.Hips || B.Body;
    const hp = hips.getWorldPosition(new THREE.Vector3());
    if (name === 'ride') this.scaler.position.set(P.seat.x - hp.x, P.seat.y - hp.y, P.seat.z - hp.z);
    else {
      const feet = B.FootL.getWorldPosition(new THREE.Vector3());
      this.scaler.position.set(-0.85 - hp.x, -feet.y + 0.02, 0.1 - hp.z);
    }
    this.group.updateMatrixWorld(true);
    const X = new THREE.Vector3(1, 0, 0);
    const V3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
    const at = (bone, dx, dy, dz) => bone.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(dx, dy, dz));
    if (name === 'ride') {
      // upright the sitting clip's torso, then lean toward the bars
      if (B.Abdomen) rotateWorld(B.Abdomen, X, (P.lean || 0.15));
      if (B.Head) rotateWorld(B.Head, X, -(P.lean || 0.15) * 0.8);
      for (const [s, k] of [[1, 'L'], [-1, 'R']]) {
        this.leg(k, V3(s > 0 ? P.footL : P.footR), at(B['UpperLeg' + k], s * 0.25, 0.35, 1.2));
        twoBone(B['UpperArm' + k], B['LowerArm' + k], B['Palm' + k], V3(s > 0 ? P.handL : P.handR), at(B['UpperArm' + k], s * 0.6, -0.6, -0.2));
      }
      // foot-down variant for standstill: left foot on the ground beside the bike
      const legs = ['UpperLegL', 'LowerLegL'];
      this.rideQ = legs.map((n) => B[n].quaternion.clone());
      this.rideFoot = B.FootL.position.clone();
      this.leg('L', new THREE.Vector3(0.36, 0.1, P.seat.z + 0.3), at(B.UpperLegL, 0.4, 0.3, 1.2));
      this.stopQ = legs.map((n) => B[n].quaternion.clone());
      this.stopFoot = B.FootL.position.clone();
      legs.forEach((n, i) => B[n].quaternion.copy(this.rideQ[i]));
      B.FootL.position.copy(this.rideFoot);
      this.legBones = legs.map((n) => B[n]);
    } else if (name === 'peace') {
      const s = B.ShoulderR.getWorldPosition(new THREE.Vector3());
      twoBone(B.UpperArmR, B.LowerArmR, B.PalmR, new THREE.Vector3(s.x - 0.1, s.y + 0.4, s.z + 0.12), at(B.UpperArmR, -0.6, -0.2, 0));
    } else if (name === 'lean') {
      twoBone(B.UpperArmL, B.LowerArmL, B.PalmL, new THREE.Vector3(-0.25, P.seat.y + 0.05, P.seat.z), at(B.UpperArmL, 0.5, -0.5, -0.3));
    }
    if (name !== 'ride') this.legBones = null;
    this.group.updateMatrixWorld(true);
    // helmet on the head
    const head = B.Head;
    const hw = head.getWorldPosition(new THREE.Vector3());
    const hEnd = (B.Head_end || head).getWorldPosition(new THREE.Vector3());
    this.helmet.position.copy(hw.clone().lerp(hEnd, 0.55));
    this.helmet.position.z += 0.01;
    this.helmet.quaternion.identity();
    this.helmet.scale.setScalar(Math.max(1.0, hw.distanceTo(hEnd) / 0.2));
    this.group.rotation.y = name === 'ride' ? 0 : -0.5;
    if (saveParent) saveParent.add(this.group);
  }
  // leg IK: the rig's foot bones are separate IK targets, so solve thigh+shin to the ankle and then move the foot
  leg(k, target, pole) {
    const B = this.bones;
    const ankle = B['LowerLeg' + k + '_end'];
    if (!ankle) return;
    twoBone(B['UpperLeg' + k], B['LowerLeg' + k], ankle, target, pole);
    const foot = B['Foot' + k];
    const p = ankle.getWorldPosition(new THREE.Vector3());
    foot.parent.updateMatrixWorld(true);
    foot.position.copy(foot.parent.worldToLocal(p));
    foot.updateMatrixWorld(true);
  }
  // 0 = riding, 1 = left foot on the ground (stopped)
  footDown(t) {
    if (!this.legBones || Math.abs((this._fd ?? -1) - t) < 0.01) return;
    this._fd = t;
    this.legBones.forEach((b, i) => b.quaternion.slerpQuaternions(this.rideQ[i], this.stopQ[i], t));
    this.bones.FootL.position.lerpVectors(this.rideFoot, this.stopFoot, t);
  }
}

export function riderClone(src, jacketHex) {
  // copy of an already-posed rider for traffic (shares geometry)
  const g = skClone(src.group);
  g.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    if (o.material.name === 'Shirt' && jacketHex) { o.material = o.material.clone(); o.material.color.set(jacketHex); }
  });
  return g;
}
export { JACKETS, HELMETS };
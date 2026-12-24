import * as THREE from 'three';

import { T, vehicle, fitBike } from '../models.js';

// pose: rider targets in bike space (+Z forward, +X = rider's left)
export const SPECS = {
  bebek: {
    id: 'bebek', name: 'Bebek 125 (cub)', short: 'Bebek 125', model: 'moped', fallback: 'supra',
    vmax: 108 / 3.6, accel: 6.4, brake: 10, turn: 2.1, leanMax: 0.5, leanRate: 6,
    wheelR: 0.3, wheelbase: 1.24, gears: [0, 34, 58, 84, 108], cvt: false,
    seatY: 0.8, seatZ: -0.28, hand: [0.3, 1.02, 0.4], knee: [0.2, 0.74, 0.12], foot: [0.21, 0.33, -0.02], torsoLean: 0.32,
    pose: { seat: { x: 0, y: 0.92, z: -0.3 }, handL: [0.3, 1.02, 0.42], handR: [-0.3, 1.02, 0.42], footL: [0.2, 0.3, 0.12], footR: [-0.2, 0.3, 0.12], lean: 0.25 },
  },
  matic: {
    id: 'matic', name: 'Matic 160 (scooter)', short: 'Matic 160', model: 'scooter', fallback: 'pcx',
    vmax: 118 / 3.6, accel: 6.0, brake: 10, turn: 1.95, leanMax: 0.46, leanRate: 5.5,
    wheelR: 0.28, wheelbase: 1.32, gears: null, cvt: true,
    seatY: 0.8, seatZ: -0.25, hand: [0.33, 1.06, 0.36], knee: [0.21, 0.78, 0.26], foot: [0.19, 0.44, 0.22], torsoLean: 0.12,
    pose: { seat: { x: 0, y: 0.9, z: -0.3 }, handL: [0.32, 1.05, 0.4], handR: [-0.32, 1.05, 0.4], footL: [0.18, 0.4, 0.25], footR: [-0.18, 0.4, 0.25], lean: 0.08 },
  },
  sport: {
    id: 'sport', name: 'Sport 250', short: 'Sport 250', model: 'sport', fallback: 'supra',
    vmax: 155 / 3.6, accel: 8.6, brake: 11, turn: 2.0, leanMax: 0.56, leanRate: 6.5,
    wheelR: 0.32, wheelbase: 1.38, gears: [0, 45, 72, 98, 120, 140, 155], cvt: false,
    seatY: 0.82, seatZ: -0.3, hand: [0.33, 1.02, 0.38], knee: [0.2, 0.76, 0.1], foot: [0.2, 0.35, -0.1], torsoLean: 0.4,
    pose: { seat: { x: 0, y: 0.95, z: -0.3 }, handL: [0.33, 1.02, 0.4], handR: [-0.33, 1.02, 0.4], footL: [0.2, 0.36, -0.05], footR: [-0.2, 0.36, -0.05], lean: 0.4 },
  },
};
export const BIKE_ORDER = ['bebek', 'matic', 'sport'];

const M = {};
function mats() {
  if (M.ready) return M;
  M.black = new THREE.MeshLambertMaterial({ color: 0x1a1a1c });
  M.tire = new THREE.MeshLambertMaterial({ color: 0x151515 });
  M.grey = new THREE.MeshLambertMaterial({ color: 0x77797c });
  M.chrome = new THREE.MeshPhongMaterial({ color: 0xc8ccd0, shininess: 90, specular: 0xffffff });
  M.seat = new THREE.MeshLambertMaterial({ color: 0x202022 });
  M.red = new THREE.MeshPhongMaterial({ color: 0xb3161d, shininess: 70, specular: 0x666666 });
  M.white = new THREE.MeshPhongMaterial({ color: 0xeeeeea, shininess: 60, specular: 0x555555 });
  M.pcx = new THREE.MeshPhongMaterial({ color: 0x3a4554, shininess: 40, specular: 0x333333 });
  M.pcx2 = new THREE.MeshPhongMaterial({ color: 0x9aa0a8, shininess: 70, specular: 0x666666 });
  M.head = new THREE.MeshBasicMaterial({ color: 0xdddddd });
  M.tail = new THREE.MeshBasicMaterial({ color: 0x661010 });
  M.glass = new THREE.MeshPhongMaterial({ color: 0x223344, transparent: true, opacity: 0.55, shininess: 100 });
  M.ready = true;
  return M;
}

function box(w, h, d, mat, x, y, z, rx = 0, ry = 0, rz = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
  m.castShadow = true;
  return m;
}
function cylX(r, w, mat, x, y, z, seg = 14) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, w, seg), mat);
  m.rotation.z = Math.PI / 2; m.position.set(x, y, z); m.castShadow = true;
  return m;
}
function wheel(r, w, spokes) {
  const g = new THREE.Group();
  g.add(cylX(r, w, M.tire, 0, 0, 0, 16));
  g.add(cylX(r * 0.74, w + 0.012, spokes ? M.chrome : M.grey, 0, 0, 0, 16));
  g.add(cylX(r * 0.2, w + 0.05, M.grey, 0, 0, 0, 8));
  if (spokes) {
    for (let k = 0; k < 6; k++) {
      const s = new THREE.Mesh(new THREE.BoxGeometry(0.012, r * 1.4, 0.012), M.chrome);
      s.rotation.x = (k / 6) * Math.PI; s.position.x = w / 2 + 0.008;
      g.add(s);
    }
  } else {
    for (let k = 0; k < 5; k++) {
      const s = new THREE.Mesh(new THREE.BoxGeometry(0.03, r * 1.35, 0.05), M.black);
      s.rotation.x = (k / 5) * Math.PI; s.position.x = w / 2 + 0.01;
      g.add(s);
    }
  }
  return g;
}

export function buildBike(id) {
  mats();
  const spec = SPECS[id];
  const root = new THREE.Group();     // position + yaw
  const pitch = new THREE.Group();    // terrain pitch
  const lean = new THREE.Group();     // roll
  root.add(pitch); pitch.add(lean);
  const body = new THREE.Group();
  lean.add(body);
  const steer = new THREE.Group();
  const R = spec.wheelR, hb = spec.wheelbase / 2;
  let fw, rw;
  const model = T['custom_' + id] ? vehicle('custom_' + id) : spec.model && T[spec.model] ? vehicle(spec.model) : null;
  if (model) {
    body.add(model);
    fw = new THREE.Group(); rw = new THREE.Group();
    const fwPivot = new THREE.Group();
    body.add(fwPivot, rw, steer);
    const pose = fitBike(model, spec.pose);
    return { id, spec, root, pitch, lean, body, steer, fw, rw, fwPivot, wheelR: R, glb: true, pose };
  }
  const shape = spec.fallback || id;
  if (shape === 'supra') {
    rw = wheel(R, 0.09, true); rw.position.set(0, R, -hb);
    fw = wheel(R, 0.08, true);
    steer.position.set(0, 0.95, hb - 0.22);
    // fork (in steer space, rake)
    steer.rotation.x = -0.45;
    fw.position.set(0, R - 0.95, 0.22 / Math.cos(0.45) * 0 + 0.0);
    const forkL = box(0.035, 0.72, 0.035, M.chrome, 0.07, -0.34, 0); const forkR = forkL.clone(); forkR.position.x = -0.07;
    steer.add(forkL, forkR);
    steer.add(box(0.25, 0.14, 0.2, M.red, 0, 0.06, 0.05));                         // headlamp cowl
    const hl = box(0.14, 0.09, 0.03, M.head, 0, 0.06, 0.16); steer.add(hl);
    steer.add(cylX(0.012, 0.66, M.black, 0, 0.12, -0.04));                          // handlebar
    steer.add(box(0.08, 0.05, 0.05, M.black, 0.3, 0.12, -0.04), box(0.08, 0.05, 0.05, M.black, -0.3, 0.12, -0.04));
    steer.add(box(0.01, 0.2, 0.01, M.black, 0.22, 0.24, -0.06), box(0.01, 0.2, 0.01, M.black, -0.22, 0.24, -0.06));
    steer.add(box(0.08, 0.05, 0.02, M.chrome, 0.22, 0.35, -0.06), box(0.08, 0.05, 0.02, M.chrome, -0.22, 0.35, -0.06));
    steer.add(box(0.13, 0.04, 0.32, M.red, 0, -0.42, 0.05, 0.4));                 // front fender
    // re-place front wheel relative to steer to sit at ground
    body.add(steer);
    body.add(box(0.42, 0.55, 0.07, M.red, 0, 0.66, 0.36, -0.25));                 // legshield
    body.add(box(0.36, 0.3, 0.06, M.white, 0, 0.5, 0.39, -0.25));
    body.add(box(0.07, 0.07, 0.55, M.black, 0, 0.55, 0.12, 0.35));                 // underbone
    body.add(box(0.26, 0.24, 0.36, M.grey, 0, 0.33, -0.02));                       // engine
    body.add(box(0.3, 0.26, 0.72, M.red, 0, 0.66, -0.36));                         // side body
    body.add(box(0.31, 0.06, 0.6, M.white, 0, 0.62, -0.36));
    body.add(box(0.28, 0.1, 0.72, M.seat, 0, 0.84, -0.32));                        // seat
    body.add(box(0.22, 0.1, 0.25, M.red, 0, 0.76, -0.78, 0.2));                    // tail
    const tl = box(0.16, 0.06, 0.03, M.tail, 0, 0.76, -0.91); body.add(tl);
    body.add(box(0.05, 0.05, 0.6, M.black, 0.1, 0.32, -0.38), box(0.05, 0.05, 0.6, M.black, -0.1, 0.32, -0.38)); // swingarm
    const ex = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.75, 8), M.chrome);
    ex.rotation.x = Math.PI / 2 - 0.12; ex.position.set(-0.17, 0.3, -0.4); body.add(ex);
    body.add(box(0.5, 0.025, 0.05, M.black, 0, 0.33, 0.02));                       // footpegs
    body.add(box(0.1, 0.32, 0.22, M.red, 0, 0.58, -0.64, -0.5));                   // rear fender
    body.add(box(0.05, 0.36, 0.05, M.black, 0.12, 0.55, -0.6, 0.4), box(0.05, 0.36, 0.05, M.black, -0.12, 0.55, -0.6, 0.4)); // shocks
    M.headMesh = hl;
  } else {
    rw = wheel(R, 0.11, false); rw.position.set(0, R, -hb);
    fw = wheel(R, 0.1, false);
    steer.position.set(0, 0.98, hb - 0.3);
    steer.rotation.x = -0.42;
    const forkL = box(0.04, 0.76, 0.04, M.grey, 0.075, -0.36, 0); const forkR = forkL.clone(); forkR.position.x = -0.075;
    steer.add(forkL, forkR);
    steer.add(box(0.5, 0.12, 0.16, M.pcx, 0, 0.12, -0.03));                         // bar cover
    steer.add(cylX(0.014, 0.7, M.black, 0, 0.14, -0.06));
    steer.add(box(0.36, 0.3, 0.02, M.glass, 0, 0.3, 0.06, -0.35));                  // screen
    steer.add(box(0.11, 0.04, 0.34, M.pcx, 0, -0.42, 0.05, 0.4));
    body.add(steer);
    body.add(box(0.52, 0.62, 0.2, M.pcx, 0, 0.72, 0.52, -0.38));                   // front apron
    const hl = box(0.34, 0.07, 0.04, M.head, 0, 0.88, 0.66, -0.38); body.add(hl);
    body.add(box(0.44, 0.5, 0.12, M.pcx2, 0, 0.66, 0.32, -0.15));                  // inner panel
    body.add(box(0.42, 0.07, 0.48, M.black, 0, 0.42, 0.1));                         // floorboard
    body.add(box(0.44, 0.42, 0.95, M.pcx, 0, 0.6, -0.42));                         // rear body
    body.add(box(0.36, 0.13, 0.82, M.seat, 0, 0.86, -0.36));                       // seat
    body.add(box(0.4, 0.05, 0.4, M.pcx2, 0, 0.66, -0.4));
    const tl = box(0.3, 0.06, 0.04, M.tail, 0, 0.72, -0.9); body.add(tl);
    body.add(box(0.14, 0.18, 0.62, M.grey, 0.12, 0.3, -0.35));                      // engine/CVT case
    const ex = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.06, 0.55, 8), M.black);
    ex.rotation.x = Math.PI / 2; ex.position.set(-0.2, 0.32, -0.5); body.add(ex);
    body.add(box(0.06, 0.06, 0.12, M.chrome, -0.2, 0.32, -0.8));
    M.headMesh = hl;
  }
  // front wheel: attach to body at axle position so it stays on ground; rotate with steer yaw manually
  const fwPivot = new THREE.Group();
  fwPivot.position.set(0, R, hb);
  fwPivot.add(fw); fw.position.set(0, 0, 0);
  body.add(fwPivot);
  body.add(rw);
  root.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return { id, spec, root, pitch, lean, body, steer, fw, rw, fwPivot, wheelR: R, seat: new THREE.Vector3(0, spec.seatY, spec.seatZ) };
}

export function disposeBike(b) {
  if (b.glb) return; // shared template geometry
  b.root.traverse((o) => { if (o.isMesh) o.geometry.dispose(); });
}

export const headlightMat = () => mats().head;
export const tailMat = () => mats().tail;

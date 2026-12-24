import * as THREE from 'three';
import { Geo, col, mat4, mulberry32, textTexture } from '../util.js';
import { roads, HALF, roadQuery } from './roads.js';
import { addPad, pads } from './pads.js';
import { baseHeight } from './height.js';
import { detailMaterial, texturesReady } from '../materials.js';

export const stops = [];

const TYPES = {
  serbamart: { label: 'SerbaMart', kind: 'minimarket', rest: 'Jajan dulu di SerbaMart...', items: ['es krim', 'air mineral dingin', 'roti sobek', 'kopi kaleng', 'keripik singkong'] },
  tokomart: { label: 'TokoMart', kind: 'minimarket', rest: 'Mampir TokoMart dulu...', items: ['teh botol', 'onigiri', 'susu kotak', 'cokelat', 'es teh'] },
  warung: { label: 'Warung', kind: 'warung', rest: 'Ngopi dulu...', items: ['kopi tubruk', 'teh manis panas', 'mie rebus telur', 'gorengan', 'pisang goreng', 'indomie... eh, mi instan'] },
  spbu: { label: 'Bensinku', kind: 'spbu', rest: 'Istirahat sebentar di Bensinku...', items: ['angin ban', 'toilet bersih', 'mushola', 'kopi sachet'] },
};

function prefabMinimarket(a, b, c) {
  const g = new Geo();
  g.box(16, 0.25, 18, 0, -0.05, 1, col('#9a9890'));             // lot slab
  g.box(13, 9, 9, 0, 0.5, -4.5, col('#f2f0ea'));                // building (extends down)
  g.box(11, 2.7, 0.12, 0, 1.45, 0.02, col('#27384a'));            // glass
  g.box(1.6, 2.4, 0.14, 0, 1.25, 0.06, col('#6d8aa0'));           // door
  g.box(13.2, 0.45, 0.4, 0, 3.25, 0.1, col(a));
  g.box(13.2, 0.45, 0.4, 0, 3.7, 0.1, col(b));
  g.box(13.2, 0.45, 0.4, 0, 4.15, 0.1, col(c));
  g.box(13.4, 0.3, 9.4, 0, 5.05, -4.5, col('#cfcac0'));
  g.box(0.25, 5, 0.25, 6.2, 2.4, 7.5, col('#8b8f93'));            // pole sign
  g.box(2.2, 1.4, 0.3, 6.2, 5.2, 7.5, col(b));
  return g.build();
}
function prefabWarung(tarp) {
  const g = new Geo();
  g.box(10, 0.2, 10, 0, -0.05, 0, col('#8f8a7c'));
  for (const [x, z] of [[-2.8, -2], [2.8, -2], [-2.8, 2], [2.8, 2]]) g.box(0.14, 2.7, 0.14, x, 1.25, z, col('#6b4e2e'));
  g.box(6.4, 0.08, 5, 0, 2.6, 0, col(tarp), 0, 0.12);                      // tarp roof
  g.box(4.5, 1.0, 0.8, 0, 0.5, -1.4, col('#a8743f'));                       // counter
  g.box(4.5, 0.1, 1.0, 0, 1.05, -1.4, col('#d9c9a8'));
  g.box(3.6, 0.45, 0.4, 0, 0.45, 1.0, col('#7a5a36'));                      // bench
  g.box(0.12, 0.45, 0.12, -1.6, 0.22, 1.0, col('#5a4026')); g.box(0.12, 0.45, 0.12, 1.6, 0.22, 1.0, col('#5a4026'));
  for (const [x, z, cc] of [[-2, 2.8, '#d23b3b'], [-1, 3.2, '#2f6fc0'], [1.4, 2.9, '#d23b3b']]) g.add(new THREE.CylinderGeometry(0.2, 0.17, 0.45, 6), mat4(x, 0.22, z), col(cc));
  // gerobak (cart)
  g.box(1.8, 0.9, 0.9, 4.0, 0.95, 1.5, col('#3f8f6a'));
  g.box(1.8, 0.7, 0.05, 4.0, 1.75, 1.95, col('#bfe6ff'));
  g.add(new THREE.CylinderGeometry(0.35, 0.35, 0.08, 10), mat4(3.4, 0.35, 2.0, 0, 1, 1, 1, 0, Math.PI / 2), col('#222'));
  g.add(new THREE.CylinderGeometry(0.35, 0.35, 0.08, 10), mat4(4.6, 0.35, 2.0, 0, 1, 1, 1, 0, Math.PI / 2), col('#222'));
  g.box(5.5, 3.2, 0.12, 0, 1.6, -2.1, col('#9fb0b8'));                      // zinc back wall
  return g.build();
}
function prefabSpbu() {
  const g = new Geo();
  g.box(22, 0.25, 18, 0, -0.05, 0, col('#9e9c95'));
  for (const [x, z] of [[-5, -2.5], [5, -2.5], [-5, 2.5], [5, 2.5]]) g.box(0.5, 5, 0.5, x, 2.5, z, col('#e8e8e8'));
  g.box(15, 0.9, 9, 0, 5.3, 0, col('#e8e8e8'));
  g.box(15.1, 0.35, 9.1, 0, 5.0, 0, col('#c52b2b'));
  for (const x of [-3.5, 3.5]) {
    g.box(1.2, 0.25, 5, x, 0.12, 0, col('#d8d8d0'));
    for (const z of [-1.4, 1.4]) { g.box(0.7, 1.6, 0.5, x, 1.05, z, col('#d63636')); g.box(0.72, 0.4, 0.52, x, 1.6, z, col('#f4f4f4')); }
  }
  g.box(8, 7, 5, 0, 0.6, -7.5, col('#f2efe8'));                              // kiosk
  g.box(8.2, 0.5, 0.3, 0, 3.0, -4.9, col('#c52b2b'));
  g.box(0.5, 7, 0.5, 9.5, 3.5, 7.5, col('#c9c9c9'));                          // sign tower
  g.box(2.4, 2.4, 0.5, 9.5, 7.2, 7.5, col('#c52b2b'));
  return g.build();
}

const SIGNS = {
  serbamart: { text: 'SerbaMart', bg: '#1f4fa8', fg: '#ffd23a', w: 9, h: 1.1, x: 0, y: 4.6, z: 0.34 },
  tokomart: { text: 'TokoMart', bg: '#d52c2c', fg: '#ffffff', w: 9, h: 1.1, x: 0, y: 4.6, z: 0.34 },
  warung: { text: 'WARUNG KOPI', bg: '#f4d03f', fg: '#7a1f1f', w: 4.5, h: 0.9, x: 0, y: 3.0, z: 2.55 },
  spbu: { text: 'Bensinku', bg: '#c52b2b', fg: '#ffffff', w: 7, h: 0.9, x: 0, y: 5.3, z: 4.56 },
};

export function placeStops(scene) {
  stops.length = 0;
  const rnd = mulberry32(20261124);
  for (const r of roads) {
    let s = 300 + rnd() * 500;
    let k = 0;
    while (s < r.length - 200) {
      const i = Math.floor(s / r.step);
      const town = r.town[i] > 0;
      let type;
      const u = rnd();
      if (town) type = u < 0.35 ? 'serbamart' : u < 0.65 ? 'tokomart' : 'warung';
      else type = u < 0.5 ? 'warung' : u < 0.72 ? 'spbu' : u < 0.86 ? 'serbamart' : 'tokomart';
      const side = rnd() < 0.7 ? -1 : 1;
      const rx = -r.tz[i], rz = r.tx[i];
      const off = HALF + (type === 'spbu' ? 12 : 10.5);
      const x = r.x[i] + rx * side * off, z = r.z[i] + rz * side * off;
      const q = roadQuery(x, z);
      let ok = r.curv[i] < 0.02 && baseHeight(x, z) > 1.5 && (!q || q.d > off - 1.5);
      if (ok) for (const p of pads) if (Math.hypot(p.x - x, p.z - z) < p.r + 30) { ok = false; break; }
      if (ok) {
        const yaw = Math.atan2(-rx * side, -rz * side);
        const h = r.h[i] - 0.3;
        addPad(x, z, type === 'spbu' ? 13 : 10, h, 16);
        stops.push({ x, z, h, yaw, type, ...TYPES[type], road: r, i, side });
        k++;
      }
      s += town ? 350 + rnd() * 400 : 900 + rnd() * 900;
    }
  }
  // build instanced meshes
  const geos = {
    serbamart: prefabMinimarket('#d52c2c', '#1f4fa8', '#ffd23a'),
    tokomart: prefabMinimarket('#ffd23a', '#d52c2c', '#2b8a3e'),
    warung: prefabWarung('#2f6fc0'),
    spbu: prefabSpbu(),
  };
  const mat = texturesReady() ? detailMaterial({ top: 'concrete_floor_worn_001_diff', side: 'white_plaster_rough_01_diff', topScale: 0.3, sideScale: 0.5, strength: 0.8 }) : new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  for (const type of Object.keys(geos)) {
    const list = stops.filter((s) => s.type === type);
    if (!list.length) continue;
    const im = new THREE.InstancedMesh(geos[type], mat, list.length);
    const sg = SIGNS[type];
    const signGeo = new THREE.PlaneGeometry(sg.w, sg.h);
    signGeo.translate(sg.x, sg.y, sg.z);
    const signMat = new THREE.MeshLambertMaterial({ map: textTexture(sg.text, sg.bg, sg.fg, 512, 64, 'bold 44px sans-serif') });
    const sm = new THREE.InstancedMesh(signGeo, signMat, list.length);
    list.forEach((s, k) => {
      q4.setFromAxisAngle(up, s.yaw);
      m4.compose(new THREE.Vector3(s.x, s.h, s.z), q4, one);
      im.setMatrixAt(k, m4);
      sm.setMatrixAt(k, m4);
    });
    im.castShadow = true; im.receiveShadow = true;
    im.computeBoundingSphere(); sm.computeBoundingSphere();
    scene.add(im); scene.add(sm);
  }
  return stops;
}

export function nearestStop(x, z, maxD = 14) {
  let best = null, bd = maxD;
  for (const s of stops) {
    const d = Math.hypot(s.x - x, s.z - z);
    if (d < bd) { bd = d; best = s; }
  }
  // also allow being on the road right next to it
  if (!best) {
    for (const s of stops) {
      const d = Math.hypot(s.x - x, s.z - z);
      if (d < 17) { best = s; break; }
    }
  }
  return best;
}

import * as THREE from 'three';
import { LAKES } from './map.js';
import { baseHeight } from './height.js';
import { TEX } from '../materials.js';

export class Water {
  constructor(scene) {
    const geo = new THREE.PlaneGeometry(9000, 9000, 1, 1);
    geo.rotateX(-Math.PI / 2);
    const nm = TEX.waternormals;
    this.nm = nm;
    if (nm) { nm.repeat.set(900, 900); }
    this.mat = new THREE.MeshStandardMaterial({
      color: 0x0f4f63, roughness: 0.06, metalness: 0.0, transparent: true, opacity: 0.88,
      normalMap: nm || null, normalScale: new THREE.Vector2(0.35, 0.35), envMapIntensity: 1.2,
    });
    this.sea = new THREE.Mesh(geo, this.mat);
    this.sea.renderOrder = 1;
    this.sea.receiveShadow = true;
    scene.add(this.sea);
    this.lakes = [];
    for (const l of LAKES) {
      const g = new THREE.CircleGeometry(l.r * 1.12, 40);
      g.rotateX(-Math.PI / 2);
      const lm = this.mat.clone();
      lm.color.set(l.color).multiplyScalar(0.55);
      if (nm) { lm.normalMap = nm.clone(); lm.normalMap.repeat.set(l.r / 10, l.r / 10); lm.normalMap.needsUpdate = true; }
      const m = new THREE.Mesh(g, lm);
      m.position.set(l.x, l.level, l.z);
      scene.add(m);
      this.lakes.push(m);
    }
    this.t = 0;
  }
  update(cam, dt = 0.016) {
    this.sea.position.x = Math.round(cam.position.x / 10) * 10;
    this.sea.position.z = Math.round(cam.position.z / 10) * 10;
    this.t += dt;
    if (this.nm) {
      // keep the pattern fixed in world space while the plane follows the camera, plus slow drift
      const k = 900 / 9000;
      this.nm.offset.set((this.sea.position.x * k) + this.t * 0.012, (-this.sea.position.z * k) + this.t * 0.008);
    }
  }
}

// water level at a point (sea = 0, lakes) or null if dry
export function waterLevelAt(x, z, groundH) {
  for (const l of LAKES) {
    const dx = x - l.x, dz = z - l.z;
    if (dx * dx + dz * dz < l.r * l.r * 1.1 && groundH < l.level) return l.level;
  }
  if (groundH < -0.2) return 0;
  return null;
}
void baseHeight;

import * as THREE from 'three';
import { clamp, damp, wrapAngle } from './util.js';
import { terrainHeight } from './world/terrain.js';

export class ChaseCam {
  constructor(camera) {
    this.cam = camera;
    this.yaw = 0; this.orbitYaw = 0; this.orbitPitch = 0.14; this.idle = 10;
    this.dist = 5.4; this.ready = false;
    this.pos = new THREE.Vector3(); this.look = new THREE.Vector3();
    this.baseFov = 62;
  }
  reset() { this.orbitYaw = 0; this.orbitPitch = 0.14; this.ready = false; }
  update(dt, b, act) {
    let input = false;
    if (act.dragging && (act.mouseDX || act.mouseDY)) {
      this.orbitYaw -= act.mouseDX * 0.006; this.orbitPitch += act.mouseDY * 0.004; input = true;
    }
    if (Math.abs(act.camX) > 0 || Math.abs(act.camY) > 0) {
      this.orbitYaw -= act.camX * 2.6 * dt; this.orbitPitch += act.camY * 1.4 * dt; input = true;
    }
    if (act.wheel) this.dist = clamp(this.dist + act.wheel * 0.6, 3.2, 14);
    this.orbitPitch = clamp(this.orbitPitch, -0.15, 1.1);
    this.idle = input ? 0 : this.idle + dt;
    if (this.idle > 1.6 && Math.abs(b.speed) > 1) {
      this.orbitYaw = damp(wrapAngle(this.orbitYaw), 0, 2.2, dt);
      this.orbitPitch = damp(this.orbitPitch, 0.14, 2, dt);
    }
    const targetYaw = b.speed < -0.5 ? b.yaw : b.yaw;
    if (!this.ready) this.yaw = targetYaw;
    this.yaw += wrapAngle(targetYaw - this.yaw) * (1 - Math.exp(-5 * dt));
    const Y = this.yaw + this.orbitYaw;
    const d = this.dist * (1 + Math.min(1, Math.abs(b.speed) / 30) * 0.12);
    const cp = Math.cos(this.orbitPitch), spch = Math.sin(this.orbitPitch);
    const want = new THREE.Vector3(b.x - Math.sin(Y) * d * cp, b.y + 1.55 + d * spch, b.z - Math.cos(Y) * d * cp);
    const gh = terrainHeight(want.x, want.z) + 0.7;
    if (want.y < gh) want.y = gh;
    if (!this.ready) { this.pos.copy(want); this.ready = true; }
    this.pos.x = damp(this.pos.x, want.x, 14, dt);
    this.pos.y = damp(this.pos.y, want.y, 10, dt);
    this.pos.z = damp(this.pos.z, want.z, 14, dt);
    const fx = Math.sin(b.yaw), fz = Math.cos(b.yaw);
    this.look.set(b.x + fx * 1.6, b.y + 1.15, b.z + fz * 1.6);
    this.cam.position.copy(this.pos);
    this.cam.lookAt(this.look);
    this.cam.rotateZ(-b.lean * 0.1);
    const fov = this.baseFov + Math.min(Math.abs(b.speed) * 3.6, 120) * 0.09;
    if (Math.abs(this.cam.fov - fov) > 0.05) { this.cam.fov = damp(this.cam.fov, fov, 3, dt); this.cam.updateProjectionMatrix(); }
  }
}

export class PhotoCam {
  constructor(camera) { this.cam = camera; this.yaw = 0; this.pitch = 0; this.fov = 50; }
  begin(center) {
    this.center = center.clone();
    const dir = new THREE.Vector3();
    this.cam.getWorldDirection(dir);
    this.yaw = Math.atan2(dir.x, dir.z);
    this.pitch = Math.asin(clamp(dir.y, -1, 1));
    this.fov = this.cam.fov;
  }
  update(dt, act) {
    if (act.dragging) { this.yaw -= act.mouseDX * 0.004; this.pitch -= act.mouseDY * 0.004; }
    this.yaw -= act.camX * 1.8 * dt; this.pitch -= act.camY * 1.2 * dt;
    this.pitch = clamp(this.pitch, -1.4, 1.4);
    const sp = (act.shift ? 14 : 5) * dt;
    const fx = Math.sin(this.yaw), fz = Math.cos(this.yaw);
    const p = this.cam.position;
    p.x += (fx * act.moveZ - fz * act.moveX) * sp;
    p.z += (fz * act.moveZ + fx * act.moveX) * sp;
    p.y += act.moveY * sp;
    const off = new THREE.Vector3().subVectors(p, this.center);
    if (off.length() > 30) { off.setLength(30); p.copy(this.center).add(off); }
    const gh = terrainHeight(p.x, p.z) + 0.3;
    if (p.y < gh) p.y = gh;
    const cp = Math.cos(this.pitch);
    this.cam.lookAt(p.x + fx * cp, p.y + Math.sin(this.pitch), p.z + fz * cp);
    if (Math.abs(this.cam.fov - this.fov) > 0.01) { this.cam.fov = this.fov; this.cam.updateProjectionMatrix(); }
  }
}

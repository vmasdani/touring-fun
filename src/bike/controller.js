import { groundHeight, T } from '../world/terrain.js';
import { waterLevelAt } from '../world/water.js';
import { clamp, damp } from '../util.js';
import { MAP_BOUNDS } from '../world/map.js';

export class Controller {
  constructor() {
    this.x = 0; this.z = 0; this.y = 0; this.yaw = 0;
    this.speed = 0; this.lean = 0; this.pitch = 0; this.steerS = 0;
    this.gear = 1; this.rpm = 1500; this.shiftT = 0; this.onRoad = true;
    this.throttle = 0; this.wheelRot = 0; this.blocked = 0;
  }
  place(x, z, yaw) {
    this.x = x; this.z = z; this.yaw = yaw;
    this.y = groundHeight(x, z);
    this.speed = 0; this.lean = 0; this.gear = 1; this.steerS = 0;
  }
  get kmh() { return Math.abs(this.speed) * 3.6; }
  update(dt, act, spec) {
    const thr = act.throttle, brk = act.brake;
    this.throttle = thr;
    const v = this.speed;
    const vmax = spec.vmax * (this.onRoad ? 1 : 0.55);
    let a = 0;
    // engine
    if (this.shiftT > 0) this.shiftT -= dt;
    const drive = this.shiftT > 0 ? 0.15 : 1;
    if (v >= -0.1) {
      const r = v / vmax;
      const p = clamp(1 - r * r * r, -1, 1);
      a += thr * spec.accel * p * drive;
    }
    // brakes / reverse walk
    if (brk > 0.05) {
      if (v > 0.3) a -= brk * spec.brake;
      else if (v < -0.3) a += brk * spec.brake * 0.5;
      else if (thr < 0.1 && brk > 0.5) a -= 1.5;
    }
    // drag, engine braking, off-road resistance, slope
    a -= 0.0016 * v * Math.abs(v);
    if (thr < 0.05) a -= 0.6 * Math.sign(v);
    if (!this.onRoad) a -= 0.8 * Math.sign(v) * clamp(Math.abs(v), 0, 1);
    a -= 9.81 * Math.sin(this.pitch) * 0.55;
    let nv = v + a * dt;
    if (v > 0 && nv < 0 && !(brk > 0.5 && thr < 0.1)) nv = 0;
    if (v < 0 && nv > 0 && thr < 0.1) nv = 0;
    nv = clamp(nv, -2.2, spec.vmax * 1.05);
    this.speed = nv;

    // steering
    this.steerS = damp(this.steerS, act.steer, 6, dt);
    const sp = Math.abs(nv);
    const turnRate = spec.turn / (1 + 0.065 * sp);
    const yawRate = -this.steerS * turnRate * clamp(sp / 2, 0, 1) * Math.sign(nv || 1);
    this.yaw += yawRate * dt;
    const leanT = clamp(Math.atan((nv * -yawRate) / 9.81) * 0.7, -spec.leanMax, spec.leanMax);
    this.lean = damp(this.lean, leanT, spec.leanRate, dt);

    // move
    const fx = Math.sin(this.yaw), fz = Math.cos(this.yaw);
    let nx = this.x + fx * nv * dt, nz = this.z + fz * nv * dt;
    nx = clamp(nx, MAP_BOUNDS.x0, MAP_BOUNDS.x1); nz = clamp(nz, MAP_BOUNDS.z0, MAP_BOUNDS.z1);
    const g = groundHeight(nx, nz);
    const onRoad = T.onRoad;
    const wl = waterLevelAt(nx, nz, g);
    if (wl !== null && wl - g > 0.35) {
      this.speed = 0;
      this.blocked = 1.5;
    } else {
      this.x = nx; this.z = nz; this.onRoad = onRoad;
    }
    if (this.blocked > 0) this.blocked -= dt;
    // ground & pitch
    const hb = spec.wheelbase / 2;
    const hF = groundHeight(this.x + fx * hb, this.z + fz * hb);
    const hR = groundHeight(this.x - fx * hb, this.z - fz * hb);
    const target = (hF + hR) / 2;
    this.y = this.y < target - 1.5 ? target : damp(this.y, target, 22, dt);
    if (this.y < target) this.y = Math.max(this.y, target - 0.05);
    this.pitch = damp(this.pitch, Math.atan2(hF - hR, spec.wheelbase), 14, dt);
    this.wheelRot += (nv / spec.wheelR) * dt;

    // engine rpm / gears
    const kmh = sp * 3.6;
    if (spec.cvt) {
      const t = 1600 + thr * 5200 * (0.55 + 0.45 * Math.min(1, kmh / 60)) + kmh * 22;
      this.rpm = damp(this.rpm, Math.min(t, 8600), 4, dt);
      this.gear = 0;
    } else {
      const G = spec.gears;
      const rpmFor = (gear) => 1400 + (kmh / G[gear]) * 7600;
      if (this.gear < G.length - 1 && rpmFor(this.gear) > 8600 && thr > 0.2) { this.gear++; this.shiftT = 0.15; }
      else if (this.gear > 1 && rpmFor(this.gear) < 3600) { this.gear--; }
      if (this.gear > 1 && kmh < G[this.gear - 1] * 0.45) this.gear = Math.max(1, this.gear - 1);
      let r = rpmFor(this.gear);
      if (sp < 0.5) r = 1400 + thr * 3000;
      r = Math.min(r, 9300);
      this.rpm = damp(this.rpm, r, this.shiftT > 0 ? 18 : 10, dt);
    }
  }
}

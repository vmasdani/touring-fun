// Two-way traffic. Vehicles live in road coordinates (s along, d across) and keep a safe gap to whatever overlaps them laterally.
import { section, halfWidth, four, LEN, SHOULDER, RIVER } from './road.js';
const MIX = [['m_supra', 12], ['m_supra2', 10], ['m_vino', 9], ['m_nmax', 9], ['m_pulsar', 8], ['avanza', 8], ['xenia', 5], ['innova', 5], ['fortuner', 3], ['pajero', 2], ['trooper', 2], ['sedan', 3], ['l300', 6], ['boxcar', 4], ['angkot', 5], ['mikrolet', 4], ['truk1', 2], ['truk2', 5], ['truk3', 1.5], ['truk4', 5], ['truk5', 4], ['dutro', 4], ['bus', 3]];
const TOTAL = MIX.reduce((a, m) => a + m[1], 0), COL = [0xffffff, 0xffffff, 0xc4c8cc, 0x1d2024, 0x6d1518, 0x4d5763, 0x9a8a70, 0x18365e];
const LIMIT = { desa: 11.5, pasar: 5.2, sawah: 17, bukit: 16.5, kebun: 17, jembatan: 13 };
const DENS = { desa: 2.1, pasar: 4.2, sawah: 1.8, bukit: 2.6, kebun: 1.8, jembatan: 1.9 }; // vehicles per 100 m and direction
export class Traffic {
  constructor(fleet) { this.f = fleet; this.v = []; this.density = 1; this.id = 0; }
  make(s, dir, type) {
    if (!type) { let x = Math.random() * TOTAL; for (const [n, w] of MIX) if ((x -= w) <= 0) { type = n; break; } type ||= 'avanza'; }
    const t = this.f.T[type], truck = /truk|dutro|bus|l300|boxcar/.test(type), moto = !!t.moto;
    return { id: this.id++, type, s, dir, d: 0, dd: 0, l: t.l, w: moto ? 0.62 : t.w - 0.18, moto, truck, angkot: /angkot|mikrolet/.test(type), v: 8, want: (truck ? 0.68 : moto ? 0.92 : 0.95) + Math.random() * 0.3, lane: truck || Math.random() < 0.55 ? 1 : 0, off: moto ? (Math.random() < 0.65 ? -0.75 : 0.7) + (Math.random() - 0.5) * 0.3 : (Math.random() - 0.5) * 0.25, brake: 0, stopT: 0, nextStop: 6 + Math.random() * 20, aside: 0, tint: COL[Math.floor(Math.random() * COL.length)], wob: Math.random() * 9, yaw: 0, passed: false, sein: 0 };
  }
  laneD(c, s = c.s) { // positive result = distance from the centreline into the own half
    const hw = halfWidth(s); let x = hw > 6.4 ? (c.lane ? hw * 0.74 : hw * 0.26) : Math.min(hw * 0.52, 2.05); if (c.truck && hw < 6.4) x = Math.max(1.5, x);
    x -= c.off * (c.moto ? 1 : 0.6); if (c.aside > 0) x += c.moto ? 0.6 : 0.5; if (c.stopT > 0 || c.pull) x = hw + SHOULDER * 0.42; return x;
  }
  free(s, dir, l, gap) { return !this.v.some((o) => o.dir === dir && Math.abs(o.s - s) < (o.l + l) / 2 + gap); }
  fill(p) { this.v = []; for (let s = p + 32; s < p + 780; s += 6) for (const dir of [1, -1]) this.trySpawn(s, dir, 8); }
  trySpawn(s, dir, ds) {
    if (s < 40 || s > LEN - 60) return; const dens = DENS[section(s).type] * this.density * (four(s) ? 1.35 : 1); if (Math.random() > (dens * ds) / 100) return;
    const c = this.make(s, dir); if (!this.free(s, dir, c.l, four(s) ? 3 : 5)) return; c.d = -dir * this.laneD(c); c.v = LIMIT[section(s).type] * c.want * 0.8; this.v.push(c);
  }
  update(dt, P) { // P: player { s, d, v, w, l }
    const V = this.v; this.acc = (this.acc || 0) + dt;
    if (this.acc > 0.4) { this.acc = 0; this.v = this.v.filter((c) => c.s > P.s - 170 && c.s < P.s + 830 && c.s < LEN - 20 && c.s > -40);
      const n = (a, b, dir) => this.v.reduce((k, c) => k + (c.dir === dir && c.s > a && c.s < b), 0);
      const want = (a, b) => { let q = 0; for (let s = a; s < b; s += 50) q += DENS[section(s).type] * 0.5 * (four(s) ? 1.35 : 1); return q * this.density; };
      if (n(P.s + 560, P.s + 820, -1) < want(P.s + 560, P.s + 820)) this.trySpawn(P.s + 790 + Math.random() * 25, -1, 90);
      if (n(P.s + 480, P.s + 820, 1) < want(P.s + 480, P.s + 820)) this.trySpawn(P.s + 640 + Math.random() * 170, 1, 90);
      if (n(P.s - 170, P.s, 1) < 2 && P.v < 12) this.trySpawn(P.s - 130, 1, 60); }
    for (const c of V) {
      const ty = section(c.s).type; let v0 = LIMIT[ty] * c.want; if (c.aside > 0) c.aside -= dt; const ahead = section(c.s + c.dir * 45).type; v0 = Math.min(v0, Math.max(LIMIT[ahead] * c.want, 6)); 
      // public minibuses pull over for passengers
      if (c.angkot) { if (c.stopT > 0) { c.stopT -= dt; v0 = 0; if (c.stopT <= 0) { c.pull = false; c.nextStop = 14 + Math.random() * 24; } } else if (c.pull) { v0 = Math.min(v0, 4); if (Math.abs(c.d) > halfWidth(c.s) + 0.2) c.stopT = 2.5 + Math.random() * 4; } else if ((c.nextStop -= dt) < 0 && ty !== 'jembatan' && Math.abs(c.s - RIVER) > 90) c.pull = true; }
      const tgt = -c.dir * this.laneD(c, c.s + c.dir * Math.max(4, c.v * 1.1)); let lead = null, gap = 1e9;
      const see = (o, os, ol, ow, od, ov) => { const g = (os - c.s) * c.dir - (ol + c.l) / 2; if (g < -Math.min(ol, c.l) * 0.7 || g > 70 || (os - c.s) * c.dir <= 0) return; const lat = (c.w + ow) / 2 + (c.moto ? 0.12 : 0.25); if (Math.abs(od - c.d) < lat || (Math.abs(od - tgt) < lat && g < 28)) if (g < gap) { gap = g; lead = ov; } };
      for (const o of V) if (o !== c && o.dir === c.dir) see(o, o.s, o.l, o.w, o.d, o.v); see(null, P.s, P.l, P.w, P.d, c.dir > 0 ? P.v : -P.v);
      const b = c.truck ? 2.2 : 3.4, a0 = c.truck ? 0.9 : c.moto ? 2.4 : 1.6; let a = v0 > 0.1 ? a0 * (1 - Math.pow(c.v / v0, 4)) : -3; if (lead !== null) { const ss = (c.moto ? 1.3 : 2) + Math.max(0, c.v * (c.moto ? 0.8 : 1.15) + (c.v * (c.v - lead)) / (2 * Math.sqrt(a0 * b))); a -= a0 * Math.pow(ss / Math.max(gap, 0.35), 2); }
      a = Math.max(-8, a); c.v = Math.max(0, c.v + a * dt); c.s += c.v * c.dir * dt; c.brake += ((a < -0.7 || c.v < 0.4 ? 1 : 0) - c.brake) * Math.min(1, dt * 9);
      // motorbikes filter past slower vehicles when stuck
      if (c.moto) { if (lead !== null && gap < 9 && lead < v0 * 0.75) { c.stuck = (c.stuck || 0) + dt; if (c.stuck > 1.6) { c.off = c.off > 0 ? -1.45 : 1.45; c.stuck = -2.5; } } else c.stuck = Math.max(0, c.stuck || 0); }
      else if (four(c.s) && four(c.s + c.dir * 60) && !c.truck && lead !== null && gap < 22 && lead < v0 * 0.7) { c.stuck = (c.stuck || 0) + dt; if (c.stuck > 1.5) { const L = 1 - c.lane, y = -c.dir * halfWidth(c.s) * (L ? 0.74 : 0.26); if (!V.some((o) => o !== c && o.dir === c.dir && Math.abs(o.d - y) < 1.8 && Math.abs(o.s - c.s) < (o.l + c.l) / 2 + 6) && !(Math.abs(P.d - y) < 1.4 && Math.abs(P.s - c.s) < c.l / 2 + 7)) c.lane = L; c.stuck = 0; } }
      const e = tgt - c.d, mx = Math.min(1.5, 0.25 + c.v * 0.16), dd = Math.max(-mx, Math.min(mx, e * 1.3)) * Math.min(1, c.v * 0.6); c.dd += (dd - c.dd) * Math.min(1, dt * 4); 
      // do not drift sideways into the player
      const nd = c.d + c.dd * dt, side = V.some((o) => o !== c && o.dir === c.dir && Math.abs(o.s - c.s) < (o.l + c.l) / 2 + 0.4 && Math.abs(o.d - nd) < (o.w + c.w) / 2 + 0.12 && Math.abs(o.d - nd) < Math.abs(o.d - c.d));
      if (side) c.dd = 0; else if (!(Math.abs(P.s - c.s) < (P.l + c.l) / 2 + 0.6 && Math.abs(P.d - nd) < (P.w + c.w) / 2 + 0.35 && Math.abs(P.d - nd) < Math.abs(P.d - c.d))) c.d = nd;
      c.yaw += ((-Math.atan2(c.dd, Math.max(4, c.v)) * c.dir) - c.yaw) * Math.min(1, dt * 6); c.lean = c.moto ? c.dd * 0.16 * c.dir : 0; c.sein = c.pull || c.stopT > 0 ? 2 : 0;
    }
  }
  horn(P) { let n = 0; for (const c of this.v) if (c.dir > 0 && c.s > P.s && c.s - P.s < 26 && Math.abs(c.d - P.d) < 2.2 && Math.random() < 0.75) { c.aside = 3.5; n++; } return n; }
}

// Circuit modes: free practice with lap times, and a race against a small field that follows the ideal line.
import * as THREE from 'three';
import { K, DS, pos, wrap } from './terrain.js';
import { racingLine } from './site.js';
import { bahasa, koma } from './bahasa.js';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), NAMES = ['Raka', 'Dimas', 'Bagus', 'Wahyu', 'Gilang', 'Fajar', 'Yoga'], SUITS = ['#1446a8', '#f0b400', '#1d7a3a', '#e8590c', '#e9e9e4', '#6a2c91', '#0f8f9a'], HELMS = ['#f2f3f1', '#101113', '#f0b400', '#1446a8', '#b5120f', '#f2f3f1', '#1d7a3a'], SEC = 8;
// Levels of the opponents: label and pace. Speeds scale with the pace and accelerations with its square, so a lap takes 1 / pace of the time at 'sulit' for every bike and circuit.
export const TINGKAT = { mudah: ['Mudah', 0.873], sedang: ['Sedang', 0.935], sulit: ['Sulit', 1] };
export const time = (t) => (t == null || !isFinite(t) ? '--' : Math.floor(t / 60) + (bahasa === 'en' ? ':' : '.') + koma((t % 60).toFixed(2).padStart(5, '0')));
export class Race {
  constructor() { this.mode = null; this.list = []; this.phase = 'idle'; }
  get on() { return this.mode !== null; }
  stop() { this.mode = null; this.list = []; this.phase = 'idle'; }
  // B: data of the player's bike, best: stored best lap or null, level: key of TINGKAT
  begin(st, mode, laps, n, B, best, level = 'sulit') {
    this.pace = TINGKAT[level][1]; this.top = B.top * this.pace; this.acc = B.acc * this.pace ** 2; // what the opponents may use of the player's bike
    Object.assign(this, { st, mode, laps, B, best, line: racingLine(st), t: 0, phase: mode === 'race' ? 'count' : 'run', wait: 4.2, lamp: 0, lapT: 0, last: null, lap: -1, sec: SEC, u: 0, u0: 0, valid: false, mine: null, event: null, finish: 0 }); this.list = []; this.safe = mode === 'race' ? st.startS + this.slot(n).u + (this.slot(n).u < 0 ? st.L : 0) : null; this.cut = 0;
    if (mode === 'race') for (let k = 0; k < n; k++) { const g = this.slot(k), f = n > 1 ? k / (n - 1) : 0; this.list.push({ race: true, k, name: NAMES[k], suit: SUITS[k], helm: HELMS[k], u: g.u, d: g.d, v: 0, lean: 0, steer: 0, tuck: 0, brk: 0, foot: 1, l: 1.95, w: 0.55, dir: 1, rpm: 1700, gear: 1, thr: 0, shiftT: 0, skill: 0.95 - 0.1 * f, off: 0, seed: k * 1.7, go: 0.12 + ((k * 7) % 5) * 0.06, p: new THREE.Vector3(), end: null }); }
    this.me = { u: this.slot(n).u, d: this.slot(n).d, v: 0, l: 1.95, w: 0.55 }; for (const o of this.list) this.place(o);
  }
  slot(k) { return { u: -(k * 7 + 9.3), d: (k + 1) % 2 ? this.st.hw * 0.42 : -this.st.hw * 0.42 }; } // the painted grid boxes
  start() { return this.st.startS + this.slot(this.list.length).u; }
  idx(u) { const n = this.st.n; return ((Math.round((this.st.startS + u) / DS) - this.st.b) % n + n) % n; }
  place(o) { const L = this.st.L, q = ((o.u % L) + L) % L, i = this.idx(q); o.s = this.st.startS + q; pos(o.s, o.d, 0, o.p); o.yaw = this.line.yaw[i]; }
  // called once per physics step; P is the rider
  update(dt, P) {
    if (!this.on) return; const { st, line } = this, L = st.L; this.event = null; this.me.v = P.v; this.me.d = P.d;
    if (this.phase === 'count') for (const o of this.list) { o.nb = (o.nb ?? 0.2 + ((o.k * 5) % 7) * 0.22) - dt; if (o.nb < -0.2) o.nb = 0.7 + ((o.k * 3 + this.lamp * 2) % 5) * 0.3; const b = this.wait < 0.8 ? 0.6 : o.nb < 0 ? 0.8 : 0; o.thr += (b - o.thr) * Math.min(1, dt * 12); o.rpm += (1700 + 4200 * b - o.rpm) * Math.min(1, dt * (b ? 9 : 3.5)); } // short blips on the grid, steady revs just before the start
    if (this.phase === 'count') { const w = this.wait; this.wait -= dt; const n = this.wait > 3.2 ? 0 : this.wait > 0 ? Math.ceil(4 - this.wait - 0.8) : 4; if (n !== this.lamp) { this.lamp = n; this.event = n === 4 ? 'go' : 'lamp'; } if (w > 0 && this.wait <= 0) { this.phase = 'run'; this.lamp = 4; this.t = 0; this.lap = -1; } return; }
    this.t += dt; if (this.lap >= 0) this.lapT += dt;
    // progress of the player: the lap counts only if its eight parts were passed in order
    const loc = (((P.s - st.startS) % L) + L) % L, sec = Math.min(SEC - 1, Math.floor((loc / L) * SEC));
    if (sec === this.sec && this.sec < SEC) this.sec++; else if (this.sec === SEC && sec === 0) { if (this.lap >= 0) { this.last = this.lapT; if (this.best == null || this.lapT < this.best) { this.best = this.lapT; this.record = true; } else this.record = false; if (this.mine == null || this.lapT < this.mine) this.mine = this.lapT; this.event = 'lap'; } this.lap++; this.lapT = this.lap === 0 && this.mode === 'race' ? this.t : 0; this.sec = 1; }
    this.me.u = this.lap * L + (sec < this.sec ? loc : Math.min(loc, (this.sec * L) / SEC)); if (this.lap < 0 && loc < L / 2) this.me.u = 0; if (this.phase === 'run' && this.mode === 'race' && this.lap >= this.laps) { this.phase = 'done'; this.finish = this.t; this.event = 'done'; }
    // the other riders
    const all = [...this.list, this.me]; for (const o of this.list) {
      if (this.t < o.go && this.lap < 1 && o.u < 0) continue; const i = this.idx(o.u), B = this.B, gap = clamp((this.me.u - o.u) / 160, -1, 1), pace = o.skill * (1 + (gap > 0 ? 0.04 : 0.075) * gap) + 0.012 * Math.sin(this.t * 0.13 + o.seed), n = st.n, Top = this.top;
      const ahead = (i + Math.round((o.v * 0.12) / DS)) % n, top = Top * (0.985 + 0.03 * gap), vt = Math.min(top, line.v[ahead] * this.pace * pace * 1.03); let vmax = vt, want = 0;
      for (const q of all) { if (q === o) continue; let f = q.u - o.u; f = ((f % L) + L) % L; if (f > L / 2) f -= L; const dd = q.d - o.d; if (f > -2.2 && f < 5 + o.v * 0.55) { const side = Math.abs(dd) < 0.15 ? (o.k % 2 ? 1 : -1) : -Math.sign(dd); if (f > 0.2 && o.v > q.v - 1.5 && Math.abs(dd) < 1.7) want = clamp(want + side * (1.7 - Math.abs(dd)) * 1.6, -2.6, 2.6); if (f > 0.4 && Math.abs(dd) < 0.95) vmax = Math.min(vmax, Math.max(0, q.v + (f - 2.6) * 1.3)); if (f <= 2.2 && f > -2.2 && Math.abs(dd) < 1.3) want = clamp(want + side * 1.2, -2.6, 2.6); } }
      o.off += (want - o.off) * Math.min(1, dt * 1.6); const lim = st.hw - 0.75, target = clamp(line.o[i] * (0.93 - 0.05 * Math.sin(o.seed)) + o.off, -lim, lim), blend = Math.min(1, dt * (o.v < 14 && this.lap < 1 ? 0.35 : 1.5)) * Math.min(1, o.v / 5); const d0 = o.d; o.d += clamp(target - o.d, -4.5 * dt, 4.5 * dt) * Math.min(1, blend * 12);
      const a = vmax > o.v ? Math.min((vmax - o.v) * 3, this.acc * Math.max(0, 1 - (o.v / (Top * 1.02)) ** 2)) : Math.max((vmax - o.v) * 5, -9); o.v = Math.max(0, o.v + a * dt); o.u += (o.v * dt) / Math.max(0.4, 1 + K[wrap(st.b + i)] * o.d);
      { const n = B.gears || 6, span = B.top / n; o.thr += ((a > 0.15 || o.v > Top * 0.93 ? 1 : 0) - o.thr) * Math.min(1, dt * 10); if (o.shiftT > 0) o.shiftT -= dt; if (o.v > o.gear * span * 0.94 && o.gear < n) { o.gear++; o.shiftT = 0.14; } else if (o.gear > 1 && o.v < (o.gear - 1) * span * 0.76) o.gear--; o.rpm += (Math.max(1500 + (o.v / (o.gear * span)) * 7600, o.v < 4 ? 4200 * o.thr : 1500) - o.rpm) * Math.min(1, dt * 11); } // for the engine sound
      const lean = clamp(Math.atan((-line.k[i] * o.v * o.v) / 9.81) + clamp((o.d - d0) / dt, -4, 4) * 0.035, -0.95, 0.95); o.lean += (lean - o.lean) * Math.min(1, dt * 6); o.steer = o.lean / 0.9; o.brk += (clamp(-a / 7, 0, 1) - o.brk) * Math.min(1, dt * 7); o.tuck += ((a > -1 && o.v > Top * 0.55 ? 1.2 * (1 - Math.min(1, Math.abs(o.lean) * 1.6)) : a > 1 ? 0.8 : 0.15) - o.tuck) * Math.min(1, dt * 4); o.foot += ((o.v < 1 ? 1 : 0) - o.foot) * Math.min(1, dt * 5); o.brake = o.brk; this.place(o); o.dyaw = Math.atan2(-(o.d - d0) / dt, Math.max(6, o.v)) * 0.35; if (this.mode === 'race' && o.end == null && o.u >= this.laps * L) o.end = this.t;
    }
  }
  rank() { let r = 1; for (const o of this.list) if (this.phase === 'done' ? o.end != null && o.end < this.finish : o.u > this.me.u) r++; return r; }
  // final table; riders still on track get an estimated time
  table() { const L = this.st.L; return [{ name: 'Kamu', me: true, t: this.finish }, ...this.list.map((o) => ({ name: o.name, suit: o.suit, t: o.end ?? this.t + (this.laps * L - o.u) / Math.max(15, (o.u + 9) / this.t) }))].sort((a, b) => a.t - b.t); }
}

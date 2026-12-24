// Two-way traffic in a moving window around the rider. Vehicles keep their lane and distance and slow down for bends.
import { SITES, loopLen, LEN, mod, curv, halfW, pos, DS, wrap, LIM, ZN, CITY, lanes, laneD } from './terrain.js';
const MIX = ['m_cub', 'm_cub', 'm_ola', 'm_vino', 'm_nmax', 'm_pulsar', 'avanza', 'ace', 'carter', 'urban', 'pajero', 'conquer', 'kiri', 'shvan', 'mikrolet', 'truk_dump', 'truk_lct95', 'truk_lct07', 'truk_dump', 'bus', 'truk_lct07'], TOWN = ['m_cub', 'm_cub', 'm_ola', 'm_ola', 'm_vino', 'm_nmax', 'm_pulsar', 'm_nmax', 'avanza', 'avanza', 'ace', 'carter', 'urban', 'pajero', 'kiri', 'kiri', 'conquer', 'mikrolet', 'mikrolet', 'bus', 'truk_lct07', 'shvan'], COL = [0xffffff, 0xffffff, 0xc4c8cc, 0x1d2024, 0x6d1518, 0x4d5763];
let LP = LEN; const rel = (a) => { a = ((a % LP) + LP) % LP; return a > LP / 2 ? a - LP : a; }, circuit = (s) => s > LEN + 2000 && SITES.some((t) => t.kind === 'track' && s >= t.s0 - 500 && s < t.s0 + t.L + 500), zone = (s) => ZN[wrap(Math.round(s / DS))], R = 620;
export class Traffic {
  constructor(fleet) { this.f = fleet; this.v = []; this.n = 0; this.last = 0; }
  // n: the menu setting, the number of vehicles on a mountain stretch of 6 km
  want(s) { return circuit(s) ? 0 : Math.round(this.n * (zone(s) >= CITY ? 1.5 : 0.42)); }
  make(s, dir) {
    s = mod(s); const city = zone(s) >= CITY, L = city ? TOWN : MIX, type = L[Math.floor(Math.random() * L.length)], t = this.f.T[type], big = /truk|bus/.test(type), n = lanes(s), lane = big ? 0 : Math.floor(Math.random() * n), k = Math.max(0, n - 1 - lane);
    const c = { type, s, dir, l: t.l, w: t.w - 0.15, moto: !!t.moto, big, want: big ? 12 : 15, k: 0.88 + Math.random() * 0.3, lane, d: -dir * laneD(s, n > 1 ? k : 0), v: 7, brake: 0, tint: COL[Math.floor(Math.random() * COL.length)] };
    for (const o of this.v) if (o.dir === dir && Math.abs(rel(o.s - s)) < (o.l + c.l) / 2 + 5 && Math.abs(o.d - c.d) < 2.4) return null; c.p = pos(c.s, c.d); return c;
  }
  fill(n, s0 = 0) { LP = loopLen(s0); this.v = []; this.n = n; this.last = s0; for (let i = 0, k = this.want(s0); i < k * 3 && this.v.length < k; i++) { const s = s0 + (Math.random() * 2 - 1) * R; if (Math.abs(s - s0) < 45) continue; const c = this.make(s, i % 2 ? 1 : -1); if (c) this.v.push(c); } }
  update(dt, P) { // P: { s, d, v along the road, near }
    if (P.s !== undefined) this.last = P.s; const at = this.last; LP = loopLen(at);
    if (this.n) { this.v = this.v.filter((c) => Math.abs(rel(c.s - at)) < R + 60); if (this.v.length < this.want(at) && Math.random() < dt * 6) { const e = Math.random() < 0.5 ? 1 : -1, c = this.make(at + e * (R + 20), Math.random() < 0.5 ? 1 : -1); if (c) this.v.push(c); } }
    for (const c of this.v) {
      let kmax = 0; for (let a = 0; a <= 30; a += 6) kmax = Math.max(kmax, Math.abs(curv(c.s + c.dir * a)) * (1 - a / 60)); const i = wrap(Math.round(c.s / DS)), v0 = Math.min(c.want * c.k, LIM[i] * c.k, Math.sqrt((c.big ? 2.3 : c.moto ? 4 : 3.3) / Math.max(kmax, 0.002)));
      const n = Math.min(lanes(c.s), lanes(c.s + c.dir * 40), lanes(c.s + c.dir * Math.max(40, c.v * 7))), narrow = n === 1; /* looks 7 s ahead for the end of a lane: a change of lane takes about 5 s */ let gap = 1e9, lv = 0;
      const see = (s, l, v, d, w) => { const f = rel(s - c.s) * c.dir, g = f - (l + c.l) / 2; if (f > 0 && g < gap && g < 60 && (narrow || Math.abs(d - c.d) < (w + c.w) / 2 + 0.35)) { gap = g; lv = v; } };
      for (const o of this.v) if (o !== c && o.dir === c.dir) see(o.s, o.l, o.v, o.d, o.w); if (P.near && Math.abs(P.d - c.d) < (c.w + 0.7) / 2 + 0.3) { const f = rel(P.s - c.s) * c.dir, g = f - (1.9 + c.l) / 2; if (f > 0 && g < gap && g < 60) { gap = g; lv = P.v * c.dir; } }
      let a = 1.5 * (1 - Math.pow(c.v / Math.max(v0, 0.5), 4)); if (gap < 1e8) { const q = 2.2 + Math.max(0, c.v * 1.3 + (c.v * (c.v - lv)) / 4.4); a -= 1.5 * (q / Math.max(gap, 0.4)) ** 2; } a = Math.max(-7, a); c.v = Math.max(0, c.v + a * dt); c.s = mod(c.s + (c.v * c.dir * dt) / (1 + curv(c.s) * c.d)); c.brake += ((a < -0.8 || c.v < 0.3 ? 1 : 0) - c.brake) * Math.min(1, dt * 8);
      const hw = halfW(c.s), t = -c.dir * (n > 1 ? laneD(c.s, Math.max(0, n - 1 - c.lane)) + (c.moto ? 0.7 * Math.sin(c.k * 40) : 0) : hw > 7 ? laneD(c.s, 0) : c.moto ? hw * 0.6 : Math.max(hw * 0.5, c.w / 2 + 0.25));
      { // a change of lane: the turn signal goes on, a second later the vehicle moves over at about 1 m/s, nose turned into the move. Small corrections need no signal.
        const e = t - c.d, far = Math.abs(e) > 1; if (far && !c.sein) { c.sein = e * c.dir < 0 ? 1 : -1; c.sg = 0; } if (c.sein) { c.sg += dt; if (Math.abs(e) < 0.2 && c.sg > 1.2) c.sein = 0; } // 1: left, -1: right
        const want = c.sein && c.sg < 1 ? 0 : Math.max(-1, Math.min(1, e * 0.9)) * (c.moto ? 1.5 : 1.1) * Math.min(1, c.v / 4); c.vd = (c.vd || 0) + (want - (c.vd || 0)) * Math.min(1, dt * 2.5); c.d += c.vd * dt; c.ya = Math.atan2(-c.vd * c.dir, Math.max(c.v, 3));
      }
      const lean = c.moto ? Math.atan((-curv(c.s) * c.dir * c.v * c.v) / 9.8) : 0; c.lean = (c.lean || 0) + (lean - (c.lean || 0)) * Math.min(1, dt * 5); c.p = pos(c.s, c.d, 0, c.p);
    }
  }
}

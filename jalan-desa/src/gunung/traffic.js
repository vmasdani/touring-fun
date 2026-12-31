// Two-way traffic in a moving window around the rider. Vehicles keep their lane and distance, slow down for bends and overtake: on a road with one lane a side over the oncoming lane, or in the lane beside the slower vehicle.
// How an overtake goes: held up -> `lihat` looks whether there is room -> signal (sl 1) -> out and past (sl 2) -> back in (sl 3), or given up and back behind the slower one (sl 4). `galak` (0 to 1) says how bold the drivers are.
// Which vehicles there are and where each of them should be comes from the timetable (jadwal.js), the same for every player at the same moment. A vehicle appears at the edge of the window, or out of sight, when its slot is there; what holds it up (the riders, a queue) makes it
// fall behind its slot, and it catches up a little faster than its own pace (c.e: metres behind, c.f: factor on its pace). The riders of online mode count like the player: the others are in `lain`.
// Across the road everything here is counted in x: metres from the centre line to the vehicle's own (left) side, below 0 on the oncoming side; d = -dir * x.
import { SITES, SPURS, LINKS, M, W, loopLen, LEN, mod, curv, halfW, pos, DS, wrap, ZN, MED, VIL, CITY, lanes, laneD, LANE, elev, head, locate } from './terrain.js';
import { H } from './hemat.js';
import { R, RAMAI, wilayah, Jam, gelap, kejar, titik, lajurDi, galakDi, LAJU, BERANI, LAJUR } from './jadwal.js';
const NOL = { x: 0, y: 0, z: 0 }, _t = { x: 0, y: 0, z: 0 }, _l = {}, _j = { vb: 0, v0: 0 }, LEPAS = 180, LUAR = 120; // LUAR: metres beyond the window in which a vehicle may begin on a winding road; LEPAS: metres behind its slot from which a vehicle out of sight is put back on it
let LP = LEN; const rel = (a) => { a = ((a % LP) + LP) % LP; return a > LP / 2 ? a - LP : a; }, clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
// samples where nobody overtakes over the oncoming lane: two lanes a side, a median, and 45 m on both sides of a junction with a side road
let _tabu = null; const tabu = (s) => { if (!_tabu) { const T = (_tabu = new Uint8Array(W.length)), n = Math.round(45 / DS), cat = (i) => { for (let j = i - n; j <= i + n; j++) T[wrap(j)] = 1; }; for (const st of [{ b: 0, n: M }, ...SITES]) for (let i = st.b; i < st.b + st.n; i++) if (W[i] > 6.9 || MED[i]) { T[i] = 1; if (!(W[wrap(i - 1)] > 6.9) || !(W[wrap(i + 1)] > 6.9)) cat(i); } for (const L of SPURS) cat(L.i); for (const L of LINKS) { cat(L.i); cat(L.j); } } return _tabu[wrap(Math.round(s / DS))]; };
// metres of road a driver at s sees ahead: a bend hides the road behind its inner bank, a crest hides what lies beyond
const pandang = (s, dir, max) => { const e = elev(s) + 1.4; let turn = 0, m = -9; for (let a = 12; a < max; a += 12) { turn += curv(s + dir * a) * 12; if (Math.abs(turn) * a > 56) return a; const y = elev(s + dir * a) - e; if ((y + 1.1) / a < m) return a; m = Math.max(m, y / a); } return max; };
// seconds to gain S metres on something, with v0 of speed difference now, vm at most and acceleration a
const lama = (S, v0, vm, a) => { if (S <= 0) return 0; v0 = Math.min(v0, vm); const t = (vm - v0) / a, q = v0 * t + (a * t * t) / 2; return q >= S ? (Math.sqrt(v0 * v0 + 2 * a * S) - v0) / a : t + (S - q) / vm; };
export class Traffic {
  constructor(fleet) { this.f = fleet; this.v = []; this.n = 0; this.last = 0; this.q = []; this.me = { rider: 1, l: 1.9, w: 0.7, s: 0, d: 0, v: 0, dir: 1, r: 0, sl: 0, x: 0, tx: 0 }; this.lain = new Map(); this.rd = []; this.jam = new Jam(); this.A = null; this.hidup = []; this.tp = 0; this.st = null; this.th = 0; this.hit = { mulai: 0, selesai: 0, batal: 0 };
    this.klakson = null; /* klakson(vehicle): set by main.js, sounds a short horn */ this.teman = null; /* teman(): set by main.js, the other riders of online mode (net.riders) or null */ }
  // how bold the drivers are here, 0 to 1: the region and the amount of traffic
  galak(s) { const i = Math.round(s / DS); if (i < M + 1000) this.st = null; else if (!this.st || i < this.st.b - 1000 || i >= this.st.b + this.st.n + 1000) this.st = SITES.find((t) => i < t.b + t.n + 1000) || null; return galakDi(this.st) * (0.3 + 0.7 * Math.min(1, this.n / RAMAI)); }
  // the vehicle of slot q at s, or up to `mundur` metres behind it when the place is taken; null when there is no room. aman: metres to keep from the player
  make(q, s, mundur = 60, aman = 0, semua = true) {
    const t = this.f.T[q.type], big = q.kls > 1, dir = q.dir; for (let a = 0; a <= mundur; a += 12) {
      const u = mod(s - dir * a), n = lanes(u), lane = big ? 0 : LAJUR[q.q], k = LAJU[q.q] + q.no * 1e-7, d = -dir * this.lajur(u, n, halfW(u), lane, !!t.moto, t.w - 0.15, k), city = ZN[wrap(Math.round(u / DS))] >= CITY; if (aman && Math.abs(rel(u - this.last)) < aman) continue; if (a && !semua && Math.abs(rel(u - this.last)) < R && !this.gelap(u)) return null; let ok = true;
      for (const o of this.v) if ((o.dir === dir || o.sl) && Math.abs(rel(o.s - u)) < (o.l + t.l) / 2 + (city ? 5 : 10) && Math.abs(o.d - d) < 2.4) { ok = false; break; } if (ok) for (const o of this.lain.values()) if (o.on && Math.abs(rel(o.s - u)) < 14 && Math.abs(o.d - d) < 2.4) { ok = false; break; } if (!ok) continue;
      this.A.laju(q.kls, q.q, dir, this.contoh(u), _j); const c = { no: q.no, type: q.type, kls: q.kls, qq: q.q, slot: q, s: u, dir, l: t.l, w: t.w - 0.15, moto: !!t.moto, big, bus: q.type === 'bus', k, lane, d, v: _j.v0 * 0.96, brake: 0, tint: q.tint, e: a, f: 1, ac: q.acak,
        r: 0, x: 0, tx: 0, vd: 0, ya: 0, sein: 0, sg: 0, lean: 0, p: null, sl: 0, tg: null, xp: 0, b: BERANI[q.q], g: 0, tc: 0, v0: _j.v0, vb: _j.vb, n: 1, hw: 3.5, nx: 1, sb: 0, mg: 0, dl: 0, dk: 0, yd: 0, rem: 1e9, kilat: 0, tr: 0, th: 99, ts: 0, beri: 0, bv: 0 }; c.x = c.tx = -dir * d; c.r = rel(u - this.last); c.nx += this.acak(c) * 2; c.p = pos(c.s, c.d); return c; }
    return null;
  }
  acak(c) { c.ac = (Math.imul(c.ac, 1664525) + 1013904223) | 0; return (c.ac >>> 0) / 4294967296; } // a driver's own row of random numbers, the same on every device
  contoh(s) { const A = this.A; let i = (Math.round(s / DS) - A.b) % A.n; return i < 0 ? i + A.n : i; } // sample of s, counted from the start of the area
  // metres from the centre line at which a vehicle keeps its lane
  lajur(s, n, hw, lane, moto, w, k) { return n > 1 ? laneD(s, lajurDi(n, lane)) + (moto ? 0.7 * Math.sin(k * 40) : 0) : hw > 7 ? laneD(s, 0) : moto ? hw * 0.6 : Math.max(hw * 0.5, w / 2 + 0.25); }
  // everybody on his slot at once: only where the picture changes anyway (start, map jump, crossing, the menu setting, after a long pause)
  fill(n, s0 = 0) { this.n = Math.min(n, H.mobil); this.last = s0; this.jam.setel(); this.tata(); }
  tata() { const s0 = this.last; LP = loopLen(s0); this.v = []; this.tp = 0; if (!this.n) return; this.A = wilayah(s0); this.isi(true); }
  // the slots that belong into the window now: those that are missing are made, at its edge or out of sight (semua: anywhere). A vehicle whose slot has gone, or that is far behind it, leaves or goes back when nobody sees it
  isi(semua) {
    const A = this.A, at = this.last, V = this.v, H = this.hidup, S = A.slot, b = A.bagian(this.n), kuota = A.kuota, m = Math.min(S.length, Math.ceil(S.length * b)), t = this.jam.t; H.length = S.length; H.fill(null); for (const c of V) if (S[c.no] === c.slot) H[c.no] = c;
    let k = 0; for (let i = 0; i < V.length; i++) { const c = V[i], s = A.N ? A.tempat(c.slot, t) : 0, r = rel(s - at), ada = (Math.abs(r) < R + 60 || (Math.abs(r) < R + LUAR + 40 && this.dekat(s))) && c.no < kuota[this.contoh(s)] * b, e = rel(s - c.s) * c.dir; if ((ada && Math.abs(e) < LEPAS) || H[c.no] !== c) { if (H[c.no] === c) V[k++] = c; continue; }
      if (this.gelap(c.s) && this.sepi(c) && (!ada || this.boleh(s, r))) { H[c.no] = null; continue; } V[k++] = c; } V.length = k;
    for (let i = 0; i < m; i++) { if (H[i]) continue; const q = S[i], s = A.tempat(q, t), r = rel(s - at); if (Math.abs(r) > (semua ? R : R + LUAR) || i >= kuota[this.contoh(s)] * b || (!semua && !this.boleh(s, r))) continue; const c = this.make(q, s, semua ? 132 : 60, semua ? 45 : 0, semua); if (c) { V.push(c); H[i] = c; } }
  }
  dekat(s) { titik(s, _t); titik(this.last, NOL); return (_t.x - NOL.x) ** 2 + (_t.z - NOL.z) ** 2 < 260000; } // less than 510 m from the player, as the crow flies
  gelap(s) { return gelap(titik(s, _t), this.f.cam, this.f.fwd, titik(this.last, NOL)); } // nobody sees a vehicle at s
  // may a vehicle begin at s, r metres from the player? Out of sight, or at the edge of the window. On a winding road the edge can be near as the crow flies: there it begins farther out, where a hill hides it
  boleh(s, r) { const a = Math.abs(r); if (a > R + 20) return this.dekat(s) && this.gelap(s); return a > R - 60 || this.gelap(s); }
  sepi(c) { for (const o of this.lain.values()) if (o.on && Math.abs(rel(o.s - c.s)) < 250) return false; return true; } // no other rider near c, who would see it go
  // the other riders of online mode that are on this road near the player, as their pictures show them (teman.js): pseudo-vehicles like `me`
  temani(at) {
    const L = this.lain, N = this.teman && this.teman(); if (!N || !N.size) { if (L.size) { for (const o of L.values()) o.on = false; L.clear(); } return; } titik(at, NOL); for (const [id, o] of L) if (!N.has(id)) { o.on = false; L.delete(id); }
    for (const r of N.values()) { let o = L.get(r.id); const p = r.p; if (!p || Math.abs(p.x - NOL.x) + Math.abs(p.z - NOL.z) > 1000) { if (o) o.on = false; continue; } const l = locate(p.x, p.z, _l); if (!l || Math.abs(l.d) > halfW(l.s) + 0.5 || Math.abs(p.y - elev(l.s)) > 2.5) { if (o) o.on = false; continue; }
      if (!o) L.set(r.id, (o = { rider: 1, l: 1.9, w: 0.7, s: 0, d: 0, v: 0, dir: 1, r: 0, sl: 0, x: 0, tx: 0, on: true })); const v = (r.v || 0) * Math.cos(r.yaw - head(l.s)); o.on = true; o.s = l.s; o.d = l.d; o.dir = Math.abs(v) > 2.5 ? Math.sign(v) : l.d > 0 ? -1 : 1; o.v = Math.max(0, v * o.dir); o.x = o.tx = -o.dir * l.d; }
  }
  // room left on the oncoming side for vehicle o, seen from c: metres from the centre line to its nearest edge, now or (edge) when it has moved over as far as it can. The rider is only expected in the left half of the lane
  sisa(o, hw, edge) { return o.rider ? Math.min(o.x, hw / 2) - 0.35 : o.sl ? Math.min(o.x, o.tx) - o.w / 2 : edge ? hw - o.w - 0.25 : Math.min(o.x, o.tx) - o.w / 2; }
  // May c (at place i of the row) overtake T now? Sets c.tg, the last vehicle to pass before there is a gap to move into, and c.xp, the line on which it passes
  lihat(c, i, T) {
    const q = this.q, dir = c.dir, g = c.g, hw = c.hw; let z = T, f = rel(T.s - c.s) * dir, vT = T.v, xp = 9, row = 0; if (f <= 0 || T.sl) return false;
    for (let j = i + dir; j >= 0 && j < q.length; j += dir) { // the vehicles to pass in one go
      const o = q[j], fo = (o.r - c.r) * dir; if (fo > 170) break; if (o.dir !== dir || fo < f - 0.01) continue; if (o.sl) { if (g < 0.6 || o.sl === 4) return false; continue; }
      if (row && fo - f - (o.l + z.l) / 2 >= c.l + 4.5 + (0.75 - 0.4 * g) * vT + (z.rider ? 3 : 0)) break; if (++row > (g > 0.75 ? 4 : g > 0.45 ? 3 : 2)) return false; z = o; f = fo; vT = Math.max(vT, o.v);
      const xo = o.rider ? o.x : Math.max(o.x, hw - o.w / 2 - 0.13); xp = Math.min(xp, xo - o.w / 2 - (o.rider ? (c.moto ? 0.65 : 0.85) : c.moto ? 0.32 : 0.42) - c.w / 2); }
    if (!row || xp - c.w / 2 < 0.3 - hw) return false; if (z.rider) vT += 1;
    let vp = c.vb * (c.moto ? 1.18 : 1.12) * (1 + 0.12 * g), S = f + (z.l + c.l) / 2 + this.potong(c, z), a = this.tenaga(c) * 0.8, len = (vp * S) / Math.max(1.2, vp - vT) + 20; if (len > 420) return false;
    const lat = (c.big ? 2.5 : c.moto ? 4.6 : 3.7) * (1 + 0.25 * g); for (let b = 0; b < len; b += 11) { if (tabu(c.s + dir * b)) return false; const k = Math.abs(curv(c.s + dir * b)); if (k > 0.012) vp = Math.min(vp, Math.sqrt(lat / k)); }
    const dv = vp - vT; if (dv < (c.moto ? 1.3 : 1.8)) return false; const t = lama(S, Math.max(0, c.v - vT), dv, a) + 0.7, ex = c.w / 2 + 0.08 - xp; /* ex: metres that c reaches over the centre line */
    if (640 - c.r * dir < (vp + 17) * t) return false; // too near the end of the window: who comes from there does not exist yet
    for (let j = i + dir, far = (vp + 24) * t * 1.35 + 70; j >= 0 && j < q.length; j += dir) { const o = q[j], D = (o.r - c.r) * dir - (o.l + c.l) / 2; if (D > far) break; if (o.dir === dir) continue;
      if (ex + (o.rider ? 0.12 : 0.3) <= this.sisa(o, hw, false)) continue; const vo = o.rider ? Math.max(o.v * 1.1, 20) : Math.max(o.v, o.v0), u = vp + vo; if (D > u * t * (1.05 + 0.3 * (1 - g)) + 8 + 45 * (1 - g) + (o.rider ? 18 : 0)) continue;
      if (c.big && o.rider) return false; if (o.sl || g < (c.moto ? 0.22 : 0.5) || ex + (o.rider ? 0.12 : 0.2) > this.sisa(o, hw, true)) return false; if (D < u * (o.rider ? 3.2 - 0.6 * g : 2.9 - 0.8 * g)) return false; if (o.rider && pandang(c.s, dir, D) < D) return false; } // three side by side
    for (let j = i - dir; j >= 0 && j < q.length; j -= dir) { const o = q[j], D = (c.r - o.r) * dir - (o.l + c.l) / 2; if (D > 55) break; if (o.dir !== dir) continue; if (o.sl && D < 6 + Math.max(0, o.v - c.v + 2) * 3) return false; if (o.rider && (o.x < c.x - 0.3 || o.v > c.v + 1.5) && D < 7 + Math.max(0, o.v - c.v + 1) * 3.5) return false; } // somebody is coming past already
    if (ex > 0.15) { const need = Math.min(400, (vp + 15) * t), k = g < 0.55 ? 1 : 1 - (0.8 * (g - 0.55)) / 0.45; if (pandang(c.s, dir, need * k) < need * k - 12) return false; } c.tg = z; c.xp = xp; c.vp = vp; c.ts = 0; return true;
  }
  potong(c, z) { return z.rider ? 4 + 0.3 * z.v : 2 + 0.45 * (1 - 0.6 * c.g) * z.v; } // metres ahead of the overtaken one before c moves back in
  tenaga(c) { return c.moto ? 2.8 : c.big ? (c.bus ? 1.5 : 1.1) : 2.3; }
  lampuTin(c, p) { c.kilat = 0.55; if (this.th <= 0 && this.acak(c) < p && this.klakson && Math.abs(c.r) < 90) { this.th = 3.5 + this.acak(c) * 3; this.klakson(c); } }
  // every frame while c is out: who comes toward it, does it still work out, is it past? Sets the metres in which it has to stand still (c.rem)
  salip(c, i, dt) {
    const q = this.q, dir = c.dir, z = c.tg, hw = c.hw, fz = z.rider && !z.on ? -99 : rel(z.s - c.s) * dir, S = fz + (z.l + c.l) / 2 + this.potong(c, z); c.tr = 0; let sesak = false; if (c.sl === 2 && (c.ts += dt) > 30) { c.sl = 4; this.hit.batal++; } /* does not get past: back in behind */ c.th = 99;
    for (let j = i + dir; j >= 0 && j < q.length; j += dir) { const o = q[j], f = (o.r - c.r) * dir; if (f > 230) break; if (o.dir === dir) { if (!o.rider && !o.sl && f < 26) { o.mg = 0.9; if (c.sl === 2) o.dl = 0.4; } continue; }
      const D = f - (o.l + c.l) / 2, u = c.v + o.v + 0.5, tt = D / u, ex = c.w / 2 + 0.08 - (tt > 1.5 ? Math.max(c.x, c.xp) : c.x); if (D < 0) continue; if (tt < 6) { c.tr = 1; if (!o.rider) o.mg = 0.7; else if (tt < 4.5 && ex > 0.3 && c.g > 0.5 && c.kd !== o) { c.kd = o; this.lampuTin(c, 0.35); } }
      if (ex + 0.1 <= this.sisa(o, hw, tt > 1.5 && !o.sl)) continue; const left = lama(S, Math.max(0.3, c.v - z.v), Math.max(1.5, c.vp - z.v), this.tenaga(c) * 0.8) + 0.9; if (c.sl === 2 && D > u * left + 5) continue; sesak = true;
      if (c.sl === 2) { if (fz > -c.l * 0.2 || S > 9) { c.sl = 4; this.hit.batal++; } else if (!z.rider && S > 1 && z.v > 3) z.yd = 0.3; } // too late to go on: back behind it. Nearly past: the other one lets it in
      const h = o.rider ? D - 2 - o.v * 0.8 : o.v < 0.6 ? D - 1.5 : c.sl === 2 ? D / 2 - 1 : D / 2 + 1; if ((c.v * c.v) / 9 + 3 > h) c.rem = Math.min(c.rem, Math.max(0.3, h)); if (!o.rider && (o.v * o.v) / 9 + (c.big ? 12 : 7) > D / 2) o.rem = Math.min(o.rem, Math.max(0.3, D / 2 - (c.big ? 9 : 4))); } /* the one that comes toward c stops further off: c needs the road to get back in */
    for (let j = i - dir; j >= 0 && j < q.length; j -= dir) { const o = q[j]; if ((c.r - o.r) * dir > 12) break; if (o.dir === dir && !o.rider && !o.sl) o.mg = 0.6; }
    if (c.sl === 2 && (S <= 0 || (sesak && S - this.potong(c, z) < -0.7))) { // past: in, or on past the next one
      let N = null; for (let j = i + dir; j >= 0 && j < q.length; j += dir) { const o = q[j]; if ((o.r - c.r) * dir > 90) break; if (o.dir === dir) { N = o; break; } }
      if (N) { const G = (N.r - c.r) * dir - (N.l + c.l) / 2; if (N.v < c.vb - 1 && G < c.v * 1.1 && c.g > 0.4 && this.lihat(c, i, N)) return; if (G < 2.5 + Math.max(0, c.v * c.v - N.v * N.v) / 7) { c.ts += dt * 4; c.th = Math.max(0, N.v + (G - 4) * 0.6); if (!z.rider) { z.beri = 0.3; z.bv = c.v - 1.5; } return; } } /* no gap yet: it fits its speed to the one in front and waits beside the gap, which the one behind opens */ c.sl = 3; c.sein = 1; c.sg = 0; this.hit.selesai++; if (this.catat) this.catat(c, z); }
  }
  update(dt, P) { // P: { s, d, v along the road, near }
    if (P.s !== undefined) this.last = P.s; const at = this.last, q = this.q, me = this.me; LP = loopLen(at); this.th -= dt; const G = this.galak(at);
    this.temani(at); const J = this.jam.maju(dt, P.s === undefined /* the menu */); if (this.n) { if (J === 2 || this.A !== wilayah(at)) this.tata(); else if ((this.tp -= dt) <= 0 || J) { this.tp = 0.25; this.isi(false); } }
    // everybody in the order of the road, the rider among them: neighbours are found by walking along the row. The list hardly changes between frames, so sorting by insertion costs next to nothing
    const V = this.v; let m = 0; for (const c of V) { c.r = rel(c.s - at); c.x = -c.dir * c.d; q[m++] = c; } me.on = !!P.near && Math.abs(P.d) < halfW(at) + 0.5; if (me.on) { me.s = P.s; me.d = P.d; me.dir = Math.abs(P.v) > 2.5 ? Math.sign(P.v) : P.d > 0 ? -1 : 1; /* at walking pace the lane says which way: the rider can push back */ me.v = Math.max(0, P.v * me.dir); me.r = 0; me.x = me.tx = -me.dir * P.d; q[m++] = me; } for (const o of this.lain.values()) if (o.on) { o.r = rel(o.s - at); if (Math.abs(o.r) < R + 60) q[m++] = o; } q.length = m;
    for (let i = 1; i < m; i++) { const c = q[i]; let j = i - 1; while (j >= 0 && q[j].r > c.r) { q[j + 1] = q[j]; j--; } q[j + 1] = c; } const rd = this.rd; rd.length = 0; for (let i = 0, k = 0; i < m; i++) if (q[i].rider) rd.push(q[i]); else V[k++] = q[i]; const A = this.A, jam = this.jam.t;
    for (let i = 0; i < m; i++) {
      const c = q[i]; if (c.rider) continue; const dir = c.dir; c.nx -= dt; const detak = Math.floor(jam / 1.5 + c.no * 0.37), ketuk = detak !== c.dk; c.dk = detak; c.mg -= dt; c.dl -= dt; c.yd -= dt; c.kilat -= dt; c.beri -= dt; c.tc -= dt;
      if (c.tc <= 0) { // ten times a second is enough for the road: bends, limit, lanes
        c.tc = 0.1; const z = ZN[wrap(Math.round(c.s / DS))]; c.g = z >= CITY ? 0 : clamp(G * c.b * (c.big ? (c.bus && this.st?.pulau === 'sumatera' ? 1.05 : 0.5) : c.moto ? 1.1 : 1), 0, 1) * (z === VIL ? 0.55 : 1);
        c.e = rel(A.tempat(c.slot, jam) - c.s) * dir; const f = (c.f = kejar(c.e)); A.laju(c.kls, c.qq, dir, this.contoh(c.s), _j); c.vb = _j.vb * f; c.v0 = _j.v0 * f; c.hw = Math.min(halfW(c.s), halfW(c.s + dir * 12), halfW(c.s + dir * 26)); c.n = Math.min(lanes(c.s), lanes(c.s + dir * 40), lanes(c.s + dir * Math.max(40, c.v * 7))); /* looks 7 s ahead for the end of a lane: a change of lane takes about 5 s */ }
      const n = c.n, hw = c.hw, g = c.g, lane = this.lajur(c.s, n, hw, c.lane, c.moto, c.w, c.k);
      let tx = lane, vt = c.v0, acc = 1.5, near = false; if (c.sl && n > 1) c.sl = 3; if (c.mg > 0 && !c.sl && n === 1) tx = Math.max(lane, hw - c.w / 2 - 0.13);
      if (c.sl === 1) { c.sg += dt; if (!c.t0.rider) c.t0.mg = 0.9; if (c.sg > (c.moto ? 0.25 : 0.45) + 0.7 * (1 - g)) { if (this.lihat(c, i, c.t0)) { c.sl = 2; c.kd = null; this.hit.mulai++; } else { c.sl = 0; c.sein = 0; c.nx = 0.4; } } }
      if (c.sl > 1) this.salip(c, i, dt);
      if (c.sl === 2) { tx = c.tr ? c.xp : Math.max(c.w / 2 + 0.3 - hw, c.xp - (c.moto ? 0.3 : 0.55) * (1.4 - g)); vt = Math.min(c.vp, c.th, c.v0 < c.vb ? c.v0 * 1.07 : 99); acc = this.tenaga(c); }
      else if (c.sl === 4) { const z = c.tg, f = z.rider && !z.on ? 99 : rel(z.s - c.s) * dir, half = (z.l + c.l) / 2; c.sein = 1; if (f < -half - 1.5) c.sl = 3; else if (f < half + 0.8) { near = true; vt = f < 0 && z.v < 2 ? 3 : Math.max(0, z.v - 4); } } // drops back beside it before it moves in
      c.tx = tx; if (near) tx = Math.max(c.xp, c.x - 0.3); if ((c.sl === 3 || c.sl === 4) && !near && Math.abs(c.x - lane) < 0.3) { c.sl = 0; c.sein = 0; c.tg = null; c.nx = 0.6 + this.acak(c) * (1.8 - g); }
      // the one in front: whoever is in the strip between where c is and where it wants to be
      let gap = 1e9, lv = 0, L = null, lo = -99, hi = 99; { const e = c.sl === 2 ? 0.2 : 0.3, a = Math.min(c.x, tx, c.tx) - c.w / 2 - e, b = Math.max(c.x, tx, c.tx) + c.w / 2 + e; for (let j = i + dir; j >= 0 && j < m; j += dir) { const o = q[j], f = (o.r - c.r) * dir, gp = f - (o.l + c.l) / 2; if (f > 68) break; if ((o.dir !== dir && !o.rider) || gp >= gap || gp > 60) continue; const ox = o.dir === dir ? o.x : -o.x, wx = o.dir !== dir || (o.sl === 4 && gp < 0) ? ox : o.tx; /* one that has given up and stands beside c lets c go by first */ if (Math.min(ox, wx) - o.w / 2 < b && Math.max(ox, wx) + o.w / 2 > a) { gap = gp; lv = o.dir === dir ? o.v : -o.v; L = o; if (o.dir !== dir && !c.sl) c.mg = 0.5; } /* also the rider who comes toward c on its side */ } }
      if (n === 1 && !c.sl) for (const o of rd) if (o.dir === dir && o.x < c.x - 0.8 && o.v > c.v && Math.abs(c.r - o.r) < 14) c.mg = c.dl = 0.5; // a rider comes past: room, and no racing
      const held = L && L.dir === dir && !c.sl && gap < 12 + 1.5 * c.v && lv < c.vb - (c.moto ? 0.9 : 1.4); c.sb = held ? c.sb + dt : Math.max(0, c.sb - dt * 2);
      if (held && ketuk && c.nx <= 0 && g > 0 && c.sb > (1 - g) * (c.moto ? 6 : c.big ? 12 : 9)) { c.nx = 0.25 + this.acak(c) * 0.3; if (n === 1) { if (c.mg <= 0 && c.dl <= 0 && this.lihat(c, i, L)) { c.sl = 1; c.t0 = L; c.sein = -1; c.sg = 0; if (g > 0.5) this.lampuTin(c, L.rider ? 0.6 : 0.2 * g); } } else if (this.st && c.lane < n - 1 && (!c.big || g > 0.4) && this.bebas(c, i, c.x - LANE)) { c.lane++; c.nx = 5; } }
      else if (n > 1 && this.st && c.lane > 0 && c.nx <= -4 && !held && gap > 45 && this.bebas(c, i, c.x + LANE, 40)) { c.lane--; c.nx = 3; } // two lanes a side: past in the right one, then back to the left one
      const T = c.sl === 2 ? (L && L.sl ? 1 : 0.35) : held && n === 1 ? Math.max(L.rider ? 0.95 : 0.5, 1.3 - 0.85 * g) : 1.3; if (c.beri > 0) vt = Math.min(vt, Math.max(2, c.bv)); if (c.dl > 0) vt = Math.min(vt, Math.max(c.v, c.vb * 0.8));
      let a = acc * (1 - Math.pow(c.v / Math.max(vt, 0.5), c.sl === 2 ? 7 : 4)); if (gap < 1e8) { const h = (c.sl === 2 ? 1.4 : 2.2) + Math.max(0, c.v * T + (c.v * (c.v - lv)) / 4.4); a -= 1.5 * (h / Math.max(gap, 0.4)) ** 2; } if (c.yd > 0) a = Math.min(a, -3); if (c.rem < 1e8) { if (c.v > 1.2 || c.rem < 1) a = Math.min(a, (-c.v * c.v) / (2 * c.rem) - 0.5); c.rem = 1e9; }
      a = Math.max(gap < c.v * 0.5 ? -9 : -7, a); c.v = Math.max(0, c.v + a * dt); { const u = (c.v * dir * dt) / (1 + curv(c.s) * c.d); c.s = mod(c.s + u); c.r += u; } c.brake += ((a < -0.8 || c.v < 0.3 ? 1 : 0) - c.brake) * Math.min(1, dt * 8);
      // nobody is pushed aside: while another vehicle is beside c, its body is the limit of the move
      for (let e = -1; e < 2; e += 2) for (let j = i + e; j >= 0 && j < m; j += e) { const o = q[j], f = Math.abs(o.r - c.r); if (f > 12) break; if (f > (o.l + c.l) / 2 + 0.5 + (o.dir === dir ? Math.max(0, (o.r > c.r ? 1 : -1) * dir * (c.v - o.v)) * 0.7 : 0)) continue; /* also one that is about to be beside it */ const ox = o.dir === dir ? o.x : -o.x, w = (o.w + c.w) / 2 + (o.rider ? 0.5 : 0.24); if (ox > c.x) hi = Math.min(hi, ox - w); else lo = Math.max(lo, ox + w); } tx = lo > hi ? c.x : clamp(tx, lo, hi);
      { // a change of lane: the turn signal goes on, a second later the vehicle moves over at about 1 m/s, nose turned into the move. An overtake has its own signal and is quicker. Small corrections need no signal.
        const e = tx - c.x, own = !c.sl && c.mg <= 0; if (own) { if (Math.abs(e) > 1 && !c.sein) { c.sein = e > 0 ? 1 : -1; c.sg = 0; } if (c.sein) { c.sg += dt; if (Math.abs(e) < 0.2 && c.sg > 1.2) c.sein = 0; } } else if (c.sl === 2 && c.sein && Math.abs(e) < 0.3) c.sein = 0; // 1: left, -1: right
        const want = (own && c.sein && c.sg < 1) || c.sl === 1 ? 0 : clamp(e * 0.9, -1, 1) * (c.sl ? (c.moto ? 1.7 + 0.7 * g : 1.3 + 0.7 * g) : c.moto ? 1.5 : 1.1) * Math.min(1, (c.v + (c.sl > 2 ? 0.8 : 0)) / 4); c.vd += (want - c.vd) * Math.min(1, dt * (c.sl ? 5 : 2.5)); c.x += c.vd * dt; c.d = -dir * c.x; c.ya = Math.atan2(c.vd, Math.max(c.v, 3)); // vd: metres a second to the left
      }
      const lean = c.moto ? Math.atan((-curv(c.s) * dir * c.v * c.v) / 9.8) : 0; c.lean += (lean - c.lean) * Math.min(1, dt * 5); c.p = pos(c.s, c.d, 0, c.p);
    }
  }
  // is the lane at x of a road with two lanes a side free beside c?
  bebas(c, i, x, front = 18) { const q = this.q; for (let e = -1; e < 2; e += 2) for (let j = i + e; j >= 0 && j < q.length; j += e) { const o = q[j], f = (o.r - c.r) * c.dir; if (Math.abs(f) > 70) break; if (o.dir !== c.dir || Math.min(o.x, o.tx) - o.w / 2 > x + c.w / 2 + 0.3 || Math.max(o.x, o.tx) + o.w / 2 < x - c.w / 2 - 0.3) continue; const D = Math.abs(f) - (o.l + c.l) / 2; if (f > 0 ? D < front : D < 6 + Math.max(0, o.v - c.v) * 4) return false; } return true; }
}

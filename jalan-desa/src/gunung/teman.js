// Online mode, the drawing side: the other riders ("teman") as ghosts. They have no collisions, names or sounds.
// They are drawn a little in the past, between two known positions, with the bikes and riders of the race opponents (rival() and drawRider() in main.js).
import * as THREE from 'three';
import { frameTime } from './net.js';
import { bacaAwak } from './awak.js';
import { bacaBaju } from './baju.js';
import { bacaHelm } from './helm.js';
const LATE = 250, AHEAD = 500, GONE = 5000, NEAR = 400, MOST = 8; // ms, ms, ms, metres, riders
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), diff = (a) => Math.atan2(Math.sin(a), Math.cos(a)), own = (o, k, d) => (typeof k === 'string' && Object.hasOwn(o, k) ? k : d);
export class Teman {
  // g: { net, bikes, helms, jackets, suits (tables whose keys may come in as a look), rival(bike), wear(kit, jacket), cat(kit, word) paints the bike, sosok(kit, kind) gives the rider the build of that kind, draw(kit, state, y, pitch, dt), lamps(kit, state), bonceng(kit, rider) draws the rider's passenger (rider.as.bonceng, rider.as.helmB) right after draw() }; a kit is { b, r, c, u, k (bike), show(on) }, and here also who (the rider it stands for)
  constructor(g) { this.g = g; this.kits = []; this.near = []; this.on = false; this.last = 0; }

  // look comes from another player's computer: only known words count
  read(l) { const g = this.g; const jaket = own(g.jackets, l.j, 'pelindung'); return { bike: own(g.bikes, l.b, 'r3'), helm: own(g.helms, l.h, 'putih'), jaket, ...bacaBaju(l.s, jaket, g.jackets) /* celana, sepatu, jaketB, celanaB, sepatuB (baju.js); `s` is the suit's colour only in the suit */, suit: own(g.suits, l.s, 'merah'), cat: typeof l.c === 'string' ? l.c : '' /* the colour of the bike's paint, a word of modif.js kataCat */, ...bacaAwak(l.o, g.helms) /* diri, bonceng, helmB */, ...bacaHelm(l) /* helmJ, helmJB: the kinds of helmet */ }; }

  // works out where rider r is now (r.p and the pose); null when there is nothing to show
  place(r, now, dt) {
    const S = r.S, n = S.length; if (!n) return (r.p = null); const e = S[n - 1]; if (Math.abs(e.v) >= 0.3 && now - r.at > GONE) return (r.p = null);
    if (!r.p) { r.p = new THREE.Vector3(); r.offs = r.off; r.foot = e.flags & 8 ? 1 : 0; r.steer = r.tuck = r.brk = r.pitch = 0; } r.offs = Math.abs(r.offs - r.off) > 400 ? r.off : r.offs + (r.off - r.offs) * Math.min(1, dt * 3);
    const T = now - r.offs - LATE; let i = n - 1; while (i > 0 && S[i].t > T) i--; const a = S[i], b = S[i + 1]; let climb = 0, run = 0;
    if (!b || T <= a.t) { const s = b ? 0 : clamp(T - a.t, 0, AHEAD) / 1000; r.p.set(a.x + Math.sin(a.yaw) * a.v * s, a.y, a.z + Math.cos(a.yaw) * a.v * s); r.yaw = a.yaw; r.lean = a.lean; r.v = b || T - a.t < AHEAD ? a.v : 0; }
    else { // a curve that leaves and arrives in the direction of travel
      const D = b.t - a.t, k = (T - a.t) / D, k2 = k * k, k3 = k2 * k, h = Math.min(D, 400) / 1000, p = 2 * k3 - 3 * k2 + 1, q = (k3 - 2 * k2 + k) * a.v * h, w = (k3 - k2) * b.v * h;
      r.p.set(p * a.x + (1 - p) * b.x + q * Math.sin(a.yaw) + w * Math.sin(b.yaw), a.y + (b.y - a.y) * k, p * a.z + (1 - p) * b.z + q * Math.cos(a.yaw) + w * Math.cos(b.yaw));
      r.yaw = a.yaw + diff(b.yaw - a.yaw) * k; r.lean = a.lean + (b.lean - a.lean) * k; r.v = a.v + (b.v - a.v) * k; climb = b.y - a.y; run = Math.hypot(b.x - a.x, b.z - a.z) * Math.sign(r.v || 1);
    }
    const f = (r.flags = a.flags), ease = (x, to, q) => x + (to - x) * Math.min(1, dt * q), v = Math.abs(r.v); if (Math.abs(run) > 0.4) r.pitch = ease(r.pitch, Math.atan(climb / run), 6);
    r.foot = ease(r.foot, f & 8 ? 1 : 0, 6); r.brk = ease(r.brk, f & 4 ? clamp(v * 0.1, 0, 1) : 0, 7); r.rem = ease(r.rem || 0, f & 4 ? 1 : 0, f & 4 ? 16 : 9); /* brake lamp: on or off, with a short fade */ r.steer = ease(r.steer, clamp(r.lean / 0.75, -1, 1), 8); r.tuck = ease(r.tuck, f & 4 ? 0 : clamp((v / this.g.bikes[r.as.bike].top - 0.35) * 1.8, 0, 1), 4); return r.p;
  }

  // called once per picture, with the camera's position and direction and the player's position
  update(cam, F, P) {
    const riders = this.g.net.riders; if (!riders.size) { if (this.on) { this.on = false; for (const k of this.kits) this.free(k); } return; } this.on = true;
    const now = frameTime(), dt = Math.min(0.1, (now - this.last) / 1000), L = this.near; this.last = now; /* its own time: the others ride on while this game is paused */ L.length = 0; for (const r of riders.values()) { if (r.seen !== r.look) { r.seen = r.look; r.as = this.read(r.look); } if (this.place(r, now, dt) && (r.far = Math.hypot(r.p.x - P.x, r.p.z - P.z)) < NEAR) L.push(r); }
    L.sort((a, b) => a.far - b.far); if (L.length > MOST) L.length = MOST; for (const k of this.kits) if (k.who && (!L.includes(k.who) || k.k !== k.who.as.bike)) this.free(k);
    for (const r of L) {
      const f = this.kits.find((k) => k.who === r) || this.take(r); if (!f) continue; if (f.as !== r.as) { f.as = r.as; f.u.uHelm.value.set(this.g.helms[r.as.helm][1]); f.u.uSuit.value.set(this.g.suits[r.as.suit][1]); this.g.baju(f, r.as); this.g.wear(f, r.as.jaket); this.g.cat(f, r.as.cat); this.g.sosok(f, r.as.diri); }
      const show = (r.p.x - cam.x) * F.x + (r.p.z - cam.z) * F.z > -25; f.show(show); if (show) { this.g.draw(f, r, r.p.y, r.pitch, dt); this.g.lamps(f, r); this.g.bonceng(f, r); }
    }
  }

  free(k) { k.who = null; k.show(false); }

  // a bike and rider for r: one that is not in use now, else a new one (its files are loaded once per model); one at a time, so that a group of riders does not stop the picture
  take(r) {
    const k = r.as.bike, f = this.kits.find((q) => !q.who && q.k === k); if (f) { f.who = r; return f; }
    if (!this.busy) { this.busy = true; this.g.rival(k).then((q) => { q.show(false); this.kits.push(q); this.busy = false; }, () => setTimeout(() => { this.busy = false; }, 5000)); } return null;
  }
}

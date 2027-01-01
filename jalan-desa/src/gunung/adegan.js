// Two short scenes of career mode, played while the ride holds still: `derek` (out of fuel: a pickup takes the bike to the petrol station) and `tolong` (out of energy: people of the place help the rider to the nearest stall).
// A scene plays its first half where the rider stopped, goes black, lets the caller move rider and bike (hitam), plays its second half there and is over. It looks only: what it costs and where it ends is the caller's business.
// G.state 'adegan' is a pause like photo mode (foto.js): the loop makes no steps and draws with dt 0, so a scene has its own clock. draw() of main.js calls susun() after the places of bike and rider are set and aim() for the camera.
// While the rider is off the bike the game's own state of the parked bike (parkir) is used: the figure on foot wears the rider's clothes, and the engine is silent.
import * as THREE from 'three';
import { groundAt, halfW, head, locate, pos } from './terrain.js';
import { trunkHit } from './world.js';
import { poseDuduk } from './bonceng.js';
import { bahanRupa, gabung, tabung, warnai } from './muatan.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), jepit = THREE.MathUtils.clamp, halus = THREE.MathUtils.smoothstep, tunggu = (ms) => new Promise((r) => setTimeout(r, ms)), GELAP = 300; // ms of a fade
const PICKUP = 'conquer', BAK = { lantai: 0.595, depan: -0.37, belakang: -2.3, sumbu: 1.45 }; // the pickup of the traffic: floor of its bed, where the bed begins behind the cab and ends at the tailgate (z), half its wheelbase
const di = (o, kiri, maju) => [o.x + Math.cos(o.yaw) * kiri + Math.sin(o.yaw) * maju, o.z - Math.sin(o.yaw) * kiri + Math.cos(o.yaw) * maju]; // a point beside (left) and ahead of o

export class Adegan {
  // g: { P, G, camera, scene, fleet, people, parkir, aku, bikeRoot, riderRoot, Mx matrix of the bike, show, pakaian() paints the figure on foot, naik(), sepeda() => geometry of the bike, lampu() => 0..1, segar() the ride camera starts anew }
  constructor(g) {
    this.g = g; this.on = false; this.babak = null; this.sembunyi = false; this.t = 0; this.manual = false; // manual: the clock only moves by maju(dt) (for pictures)
    for (const e of ['keydown', 'pointerdown']) addEventListener(e, (q) => { if (!this.on) return; q.stopImmediatePropagation(); if (q.cancelable) q.preventDefault(); if (!q.repeat) this.lewati(); }, { capture: true, passive: false });
  }
  lewati() { if (this.babak) this.babak.akhir = true; } // any key, button or tap: on to the black, or to the end
  maju(dt) { this.t += dt; }
  // ---------- called by draw() ----------
  aim() { const b = this.babak, c = this.g.camera; if (!b) return; const k = halus(this.t, 0, b.lama), d = b.kamera, o = this.g.camera; c.position.set(d.a[0] + (d.b[0] - d.a[0]) * k, d.a[1] + (d.b[1] - d.a[1]) * k, d.a[2] + (d.b[2] - d.a[2]) * k); o.up.set(0, 1, 0); c.lookAt(...d.ke); c.fov = d.fov * (c.aspect < 1 ? 1.35 : 1); }
  susun() {
    const b = this.babak; if (!b) return; const now = performance.now(), dt = this.manual ? 0 : Math.min(0.05, (now - (this.kini ?? now)) / 1000); this.kini = now; this.t += dt; this.pad(); const t = this.t; for (const o of b.orang) { const C = this.g.people.clips[o.clip]; if (C) o.f = ((t + o.geser) * C.fps) % C.n; } this.g.aku.f = t * (this.g.people.clips[this.g.aku.clip]?.fps || 8);
    b.gerak(Math.min(t, b.lama)); if (b.akhir || t >= b.lama) { b.akhir = true; b.selesai(); }
  }
  pad() { const now = [...(navigator.getGamepads?.() || [])].some((p) => p?.connected !== false && p?.buttons.some((b) => b.pressed)); if (now && this.dulu === false) this.lewati(); this.dulu = now; }
  // ---------- parts ----------
  tirai() { if (!this.layar) { const e = (this.layar = document.createElement('div')); e.style.cssText = `position:fixed;inset:0;background:#0b0f0c;opacity:0;pointer-events:none;transition:opacity ${GELAP}ms`; const f = document.getElementById('fade'); f ? f.before(e) : document.body.append(e); e.innerHTML = '<svg viewBox="0 0 24 24" width="30" height="30" style="position:absolute;right:max(18px,env(safe-area-inset-right));bottom:18px;opacity:.6" fill="#efe9da"><path d="M4 5l8 7-8 7zM12 5l8 7-8 7z"/></svg>'; } return this.layar; }
  async gelap(v) { const e = this.tirai(); void e.offsetWidth; e.style.opacity = v ? 1 : 0; await tunggu(GELAP + 20); }
  // where a vehicle stands m metres ahead of o (on a road: along it), on the ground and tilted with it
  tempat(o, m) { const l = locate(o.x, o.z); let x, z, yaw = o.yaw; if (l && Math.abs(l.d) < halfW(l.s) + 1.6) { const h = head(l.s), a = Math.cos(o.yaw - h); if (Math.abs(a) > 0.9) { const s = l.s + Math.sign(a) * m, p = pos(s, l.d); x = p.x; z = p.z; yaw = head(s) + (a < 0 ? Math.PI : 0); } } if (x === undefined) [x, z] = di(o, 0, m); return this.rata({ x, z, yaw }); }
  rata(q) { const c = BAK.sumbu, [a, b] = di(q, 0, c), [d, e] = di(q, 0, -c), h1 = groundAt(a, b), h2 = groundAt(d, e); q.y = (h1 + h2) / 2; q.pitch = Math.atan2(h1 - h2, 2 * c); return q; }
  matriks(q, m = new THREE.Matrix4()) { return m.makeRotationFromEuler(new THREE.Euler(-(q.pitch || 0), q.yaw, 0, 'YXZ')).setPosition(q.x, q.y, q.z); }
  // is there room for a vehicle from q on? Trees, walls and posts count, and land that falls away
  lapang(o, m) { for (let i = -2; i <= 2; i++) { const q = this.tempat(o, m + i * 1.1); if (trunkHit(q.x, q.z, 1.05, q.y) || Math.abs(q.y - groundAt(o.x, o.z)) > 1.1) return false; } return true; }
  // the first of the cameras [degrees round o (0 = ahead, 90 = left), height, distance] that sees the point `ke` past trees, walls and banks; the last one when none does
  kamera(o, ke, L, fov, geser = 0.5) {
    const y0 = groundAt(o.x, o.z), T = [di(o, ke[0], ke[2])].map(([x, z]) => [x, y0 + ke[1], z])[0]; let a; for (const [g, h, d] of L) { const r = (g * Math.PI) / 180, [x, z] = [T[0] + Math.sin(o.yaw + r) * d, T[2] + Math.cos(o.yaw + r) * d]; a = [x, Math.max(y0 + h, groundAt(x, z) + 0.6), z, r]; let bebas = true; for (let i = 1; i <= 8 && bebas; i++) { const k = i / 8, px = T[0] + (x - T[0]) * k, pz = T[2] + (z - T[2]) * k, py = T[1] + (a[1] - T[1]) * k; if (groundAt(px, pz) > py - 0.25 || (k > 0.3 && trunkHit(px, pz, 0.35, y0))) bebas = false; } if (bebas) break; }
    const [x, y, z, r] = a, s = o.yaw + r + Math.PI / 2; return { a: [x - Math.sin(s) * geser, y, z - Math.cos(s) * geser], b: [x + Math.sin(s) * geser, y, z + Math.cos(s) * geser], ke: T, fov }; // a slow move sideways
  }
  orang(x, z, yaw, kind, clip) { const o = { x, z, y: groundAt(x, z), yaw, kind, clip, f: 0, rate: 1, geser: kind * 1.7 }; this.g.people.list.push(o); this.babakOrang.push(o); return o; }
  bubar() { const L = this.g.people.list; for (const o of this.babakOrang || []) { const i = L.indexOf(o); if (i >= 0) L.splice(i, 1); } this.babakOrang = []; }
  turun(q, x, z, yaw, clip) { const { parkir, P, aku } = this.g; Object.assign(parkir, { on: true, x: q.x, y: q.y, z: q.z, yaw: q.yaw, pitch: q.pitch || 0, view: 0 }); Object.assign(P, { x, z, y: groundAt(x, z), yaw, v: 0, lean: 0, steer: 0, pitch: 0 }); aku.clip = clip; aku.f = 0; }
  diri(o) { const { P, parkir } = this.g; parkir.on = false; Object.assign(P, { x: o.x, z: o.z, y: groundAt(o.x, o.z), yaw: o.yaw, v: 0, vy: 0, lean: 0, steer: 0, down: 0, air: false, throttle: 0, brake: 0, squat: 0, body: 0, tuck: 0, foot: 1, walk: 0, pd: undefined, ...this.lereng(o) }); }
  lereng(o) { const [a, b] = di(o, 0, 0.7), [c, d] = di(o, 0, -0.7); return { pitch: Math.atan2(groundAt(a, b) - groundAt(c, d), 1.4) }; }
  // plays one half: gerak(t) sets every place for the time t
  main(lama, kamera, gerak) { return new Promise((r) => { this.t = 0; this.kini = undefined; this.babak = { lama, kamera, gerak, orang: this.babakOrang, akhir: false, selesai: () => r() }; }); }
  potong(kamera) { this.babak.kamera = kamera; }

  // ---------- the two scenes ---------- o: { dari: { x, z, yaw }, ke: { x, z, yaw }, hitam() }. Returns true when the scene was played, false when only the fade was
  derek(o) { return this.jalankan(o, () => !!this.g.fleet.T?.[PICKUP]?.meshes?.length, (q, n) => (n ? this.derekTiba(q) : this.derekAngkut(q))); }
  tolong(o) { return this.jalankan(o, () => !!this.g.people.kinds && !!this.g.people.clips?.sit, (q, n) => (n ? this.tolongTiba(q) : this.tolongDatang(q))); }
  async jalankan({ dari, ke, hitam }, siap, babak) {
    const { G, P, camera, show, parkir, naik, segar } = this.g, simpan = { fov: camera.fov, padam: G.padam }; let bisa = !this.on && G.state === 'play'; try { bisa &&= siap(); } catch { bisa = false; } if (!bisa) { if (this.on) return false; await this.gelap(true); try { await hitam?.(); } finally { await this.gelap(false); } return false; }
    const separuh = async (q, n) => { try { await babak(q, n); } catch (e) { console.warn('adegan', e); } }, beres = () => { this.babak = null; this.sembunyi = false; this.bubar(); parkir.on = false; this.truk = null; G.padam = simpan.padam; this.tali?.removeFromParent(); }, tahan = () => { G.state = 'adegan'; show('adegan'); G.view = 0; };
    if (parkir.on) naik(true); simpan.view = G.view; this.on = true; this.dulu = undefined; this.babakOrang = []; try {
      tahan(); this.diri(dari); await separuh(dari, 0); await this.gelap(true); beres(); this.diri(dari); G.state = 'play'; show(null); G.state = 'adegan'; try { await hitam?.(); } finally { tahan(); }
      const p = ke || { x: P.x, z: P.z, yaw: P.yaw }; this.diri(p); const main = separuh(p, 1); await tunggu(60); await this.gelap(false); await main; await this.gelap(true); beres(); this.diri(p);
    } finally { beres(); this.on = false; G.view = simpan.view; camera.fov = simpan.fov; camera.up.set(0, 1, 0); segar(); G.state = 'play'; show(null); await this.gelap(false); } return true;
  }

  // ---------- out of fuel ----------
  lukisTruk(q, o = {}) { const L = this.g.lampu(); this.g.fleet.draw(PICKUP, this.matriks(q, (this.mt ||= new THREE.Matrix4())), { tint: 0x8fa0a3, lamp: L, brake: o.rem || 0, roll: o.roll || 0 }); }
  // the bike upright on the bed of the pickup at q, its front wheel at the cab, held by a strap over the seat
  muatMotor(q) {
    const { bikeRoot, riderRoot, people, Mx, sepeda, parkir } = this.g, g = sepeda(); if (!g.boundingBox) g.computeBoundingBox(); const b = g.boundingBox, z = BAK.depan - 0.03 - b.max.z; this.matriks(q, Mx).multiply(new THREE.Matrix4().makeTranslation(0, BAK.lantai, z)); bikeRoot.matrix.copy(Mx); bikeRoot.matrixWorldNeedsUpdate = true; riderRoot.visible = false; this.g.G.padam = true; people.aku = this.berdiri ? people.aku : null; Object.assign(parkir, { x: q.x, z: q.z, yaw: q.yaw });
    if (!this.tali || this.tali.userData.g !== g) { this.tali?.removeFromParent(); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ side: 2 })), ray = new THREE.Raycaster(), zs = -0.42; let y = 0; for (const x of [0, 0.06, -0.06]) { ray.set(V(x, 2, zs), V(0, -1, 0)); y = Math.max(y, ray.intersectObject(m)[0]?.point.y || 0); } const a = 0.72, h = 0.36; this.tali = new THREE.Mesh(gabung([warnai(tabung([[-a, h, zs + 0.12], [-0.17, y - 0.03, zs], [-0.09, y + 0.014, zs], [0.09, y + 0.014, zs], [0.17, y - 0.03, zs], [a, h, zs + 0.12]], 0.013, 30, 5), '#b0703c', 0.8)]), (this.bahan ||= bahanRupa('barang'))); this.tali.userData.g = g; } if (!this.tali.parent) bikeRoot.add(this.tali);
  }
  derekAngkut(o) { // the pickup backs up to the rider; then the bike is on it, nobody is left standing, and it drives off
    const d = this.lapang(o, 5.3) ? 5.3 : this.lapang(o, -5.3) ? -5.3 : 5.3, arah = d > 0 ? 0 : Math.PI, hadap = { ...o, yaw: o.yaw + arah }, dek = Math.abs(d), POTONG = 1.5, LAMA = 3; let kedua = false; this.berdiri = false; // no room ahead: behind the bike, tailgate to it all the same
    const A = this.kamera(hadap, [0, 0.95, 2.4], [[148, 1.9, 6.4], [-148, 1.9, 6.4], [172, 2.5, 7.5]], 42), B = this.kamera(hadap, [0, 1, dek], [[132, 2.3, 6.2], [-132, 2.3, 6.2], [170, 2.8, 7]], 42, 0.25);
    return this.main(LAMA, A, (t) => {
      if (t < POTONG && !this.babak.akhir) { const k = 1 - halus(t, 0, POTONG * 0.72), m = dek + 3.2 * k; return this.lukisTruk(this.tempat(hadap, m), { roll: -m, rem: k < 0.25 ? 1 : 0 }); }
      if (!kedua) { kedua = true; this.sembunyi = true; this.potong(B); const q = this.tempat(hadap, dek); this.turun(q, o.x, o.z, o.yaw, 'idle'); } const u = Math.max(0, t - POTONG), m = dek + 1.1 * Math.max(0, u - 0.25) ** 2, q = this.tempat(hadap, m); this.lukisTruk(q, { roll: m, rem: u < 0.25 ? 1 : 0 }); this.muatMotor(q);
    });
  }
  derekTiba(o) { // at the petrol station: the pickup has stopped, the bike still on it, the rider beside the bed
    const d = this.lapang(o, 4.4) ? 4.4 : this.lapang(o, -4.4) ? -4.4 : 4.4, hadap = { ...o, yaw: o.yaw + (d > 0 ? 0 : Math.PI) }, D = Math.abs(d), q0 = this.tempat(hadap, D), kiri = trunkHit(...di(q0, 1.75, -1.5), 0.35, q0.y) ? -1 : 1, K = kiri > 0 ? [[128, 2, 6], [60, 2, 6], [165, 2.4, 6.6]] : [[-128, 2, 6], [-60, 2, 6], [-165, 2.4, 6.6]], [x, z] = di(q0, kiri * 1.72, -1.9); this.berdiri = true; this.sembunyi = true;
    this.g.pakaian(); this.turun(q0, x, z, q0.yaw + kiri * 0.95, 'idle'); return this.main(2.8, this.kamera(q0, [kiri * 0.7, 1.05, -1.2], K, 42), (t) => { const m = D - 0.9 * (1 - halus(t, -0.4, 0.9)), q = this.tempat(hadap, m); this.lukisTruk(q, { roll: m, rem: t > 0.3 && t < 1.5 ? 1 : 0 }); this.muatMotor(q); });
  }

  // ---------- out of energy ----------
  // the pose of the rider on the back of one of them, written once into the free row of the people's table (people.js): hips at the other's waist, legs round him, arms over his shoulders
  digendong() { if (this.sudahPose) return; this.sudahPose = true; const p = this.g.people, t = p.asal[1].pal, D = t.image.data, B = t.image.width / 3, row = p.clips.digendong.row, { S } = poseDuduk({ jok: [0.9, -0.27], kaki: [0.24, 0.52, 0.16], tangan: [0.08, 1.31, 0.13], lutut: [1, 0.35, 0.5] }, 1, -0.06); for (let b = 0; b < B; b++) { const e = S[b].elements, o = (row * B + b) * 12; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) D[o + i * 4 + j] = e[j * 4 + i]; } t.needsUpdate = true; }
  tolongDatang(o) { // people of the place come up to the rider; then one of them carries the rider away on his back, the others beside him
    const { P } = this.g, L = [[0, 1.05, 0.25, 1], [5, -1.1, 0.55, -0.6], [2, 0.95, -0.75, 1.3]].map(([kind, a, b], i) => { const r = Math.atan2(a, b), jauh = 1.75 + i * 0.3, ke = di(o, a, b), A = di(o, a + Math.sin(r) * jauh, b + Math.cos(r) * jauh), yaw = Math.atan2(ke[0] - A[0], ke[1] - A[1]); return { ke, A, v: 1.35, jauh, o: this.orang(A[0], A[1], yaw, kind, 'walk2') }; }), POTONG = 1.75, LAMA = 3.6, jalur = { ...o, yaw: o.yaw + 0.5 }, mulai = di(o, 1.05, 0.5), B = this.kamera({ x: mulai[0], z: mulai[1], yaw: jalur.yaw }, [0, 1.1, 1.2], [[32, 2.15, 4.2], [-32, 2.15, 4.2], [60, 2.15, 4.2], [-60, 2.15, 4.2], [140, 2.3, 4.4]], 42, 0.3), [, bapak, kawan] = L, diam = [L[0]]; let kedua = false;
    this.digendong(); this.g.pakaian();
    const cam = this.kamera(o, [0, 1.05, 0], [[38, 1.75, 4.9], [-38, 1.75, 4.9], [75, 1.8, 5], [-75, 1.8, 5], [150, 2.2, 5]], 42, 0.35);
    return this.main(LAMA, cam, (t) => {
      if (t >= POTONG) { if (!kedua) { kedua = true; this.sembunyi = true; this.potong(B); this.turun({ ...o, y: groundAt(o.x, o.z), ...this.lereng(o) }, mulai[0], mulai[1], jalur.yaw, 'digendong'); bapak.o.clip = 'gendong'; kawan.o.clip = 'walk2'; } const m = (t - POTONG) * 1.25, j = { x: mulai[0], z: mulai[1], yaw: jalur.yaw }, taruh = (q, kiri, maju) => { const [x, z] = di(j, kiri, maju + m); Object.assign(q, { x, z, y: groundAt(x, z), yaw: j.yaw }); }; taruh(bapak.o, 0, 0); taruh(kawan.o, -0.75, -0.15); Object.assign(P, { x: bapak.o.x, z: bapak.o.z, y: bapak.o.y + 0.018 * Math.sin(t * 11), yaw: j.yaw }); this.g.aku.clip = 'digendong'; diam[0].o.clip = 'idle'; return; }
      for (const q of L) { const s = jepit((t * q.v) / q.jauh, 0, 1), x = q.A[0] + (q.ke[0] - q.A[0]) * s, z = q.A[1] + (q.ke[1] - q.A[1]) * s; Object.assign(q.o, { x, z, y: groundAt(x, z) }); if (s >= 1 && q.o.clip === 'walk2') q.o.clip = q.o.kind === 0 ? 'talk' : 'listen'; }
    });
  }
  tolongTiba(o) { // at the stall: the rider sits on a chair, the helpers stand by, the bike is parked
    const pilih = [[2.1, -0.3], [-2.1, -0.3], [1.9, 1.6], [-1.9, 1.6]].find(([a, b]) => { const [x, z] = di(o, a, b); return !trunkHit(x, z, 0.8, groundAt(o.x, o.z)) && Math.abs(groundAt(x, z) - groundAt(o.x, o.z)) < 0.5; }) || [2.1, -0.3], sisi = Math.sign(pilih[0]), [x, z] = di(o, ...pilih), yaw = o.yaw + sisi * 0.5, k = { x, z, yaw }, kursi = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, groundAt(x, z), z);
    this.g.pakaian(); this.turun({ ...o, y: groundAt(o.x, o.z), ...this.lereng(o) }, x, z, yaw, 'sit'); for (const [kind, a, b, clip] of [[0, 0.95, 0.45, 'talk'], [5, -0.95, 0.3, 'listen'], [2, 0.75, -0.7, 'idle']]) { const [px, pz] = di(k, a, b); this.orang(px, pz, Math.atan2(x - px, z - pz), kind, clip); }
    return this.main(2.9, this.kamera(k, [0, 0.95, 0], [[22, 1.55, 4], [-30, 1.55, 4], [60, 1.6, 4], [-60, 1.6, 4], [0, 1.6, 3.6]], 42, 0.35), () => this.g.fleet.draw('w_kursi', kursi, {}));
  }
}

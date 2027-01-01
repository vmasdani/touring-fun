// Photo mode (F, the Foto button, or D-pad up while riding): the ride holds still and a free camera flies around it.
// L, L3 or the button Lampu switches the lamps of the own bike off for the picture (G.padam, read in draw() of main.js); they are on again when the mode is left.
// G.state 'foto' is a pause like the map: the loop makes no steps, holds the sounds and draws with dt 0. draw() works out the
// ride camera as always and aim() then puts the free one in its place, so vehicles and people are drawn for the free camera
// and the ride camera is there again, unchanged, in the first picture afterwards.
import * as THREE from 'three';
import { tulis } from './bahasa.js';
const RANGE = 80, FLOOR = 0.35, SEA = 0, WIDE = 90, TELE = 15, $ = (id) => document.getElementById(id), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const HOLD = { KeyW: 'maju', ArrowUp: 'maju', KeyS: 'mundur', ArrowDown: 'mundur', KeyA: 'kiri', ArrowLeft: 'kiri', KeyD: 'kanan', ArrowRight: 'kanan', Space: 'naik', KeyC: 'turun', ShiftLeft: 'cepat', ShiftRight: 'cepat', KeyQ: 'lebar', KeyE: 'dekat', KeyZ: 'miringKiri', KeyX: 'miringKanan', Digit1: 'jamMundur', Digit2: 'jamMaju' }; // no Ctrl: Ctrl + W would close the page
export class Foto {
  // g: { P, G, camera, canvas, eye, groundAt, show, toast, draw, race, busy(), jam(hours to add) => text of the new time, kaki() => the rider is on foot }
  constructor(g) {
    this.g = g; this.on = this.clean = false; this.pos = new THREE.Vector3(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.held = new Set(); this.ids = new Map(); this.prev = []; this.note = 0; this.was = null;
    // these come after the key handler of the game, which knows no keys in this state: Esc only leaves photo mode and does not open the map as well
    addEventListener('keydown', (e) => this.key(e)); addEventListener('keyup', (e) => this.held.delete(e.code)); addEventListener('blur', () => { this.held.clear(); this.ids.clear(); });
    // before the handlers of the game, so that dragging does not turn the ride camera
    addEventListener('pointerdown', (e) => this.down(e), true); addEventListener('pointermove', (e) => this.move(e), true); for (const k of ['pointerup', 'pointercancel']) addEventListener(k, (e) => this.up(e), true);
    g.canvas.addEventListener('wheel', (e) => { if (!this.on) return; e.preventDefault(); this.zoom(e.deltaY * (e.deltaMode ? 20 : 1) * 0.001); }, { passive: false });
    const click = (id, f) => { const b = $(id); b.onmousedown = (e) => e.preventDefault(); b.onclick = f; }; // a button never takes the focus: Space would press it again
    click('fb', () => this.enter()); click('fKembali', () => this.leave()); click('fSimpan', () => this.save()); click('fSembunyi', () => this.hide(true)); click('fLampu', () => this.lamp());
    for (const [id, k] of [['fMaju', 'KeyW'], ['fMundur', 'KeyS'], ['fJamM', 'Digit1'], ['fJamP', 'Digit2']]) { const b = $(id); b.onpointerdown = () => this.held.add(k); b.onpointerup = b.onpointercancel = b.onpointerleave = () => this.held.delete(k); }
  }
  enter() {
    const { G, race, camera, show, toast, busy } = this.g; if (this.on || G.state !== 'play' || busy() || G.wet) return; if (race.mode === 'race') return toast('Mode foto', 'Tidak bisa saat balapan');
    this.was = { fov: camera.fov, view: G.view, pos: camera.position.clone(), q: camera.quaternion.clone() }; this.pos.copy(camera.position); this.e.setFromQuaternion(camera.quaternion, 'YXZ'); this.fov = camera.fov; if (this.g.kaki()) { const { P } = this.g, s = Math.sin(P.yaw), c = Math.cos(P.yaw); this.pos.set(P.x + s * 1.0 - c * 0.3, P.y + 1.74, P.z + c * 1.0 + s * 0.3); this.e.set(-0.1, P.yaw - 0.22, 0); this.fov = 68; this.keep(); } // on foot: a selfie, the camera at arm's length in front of the helmet, a little to the right and above it
    this.held.clear(); this.ids.clear(); this.fresh = true; if (G.view === 2) G.view = 0; /* the rider is not drawn in the view from the saddle */ this.on = true; G.state = 'foto'; show('foto'); this.hide(false); document.body.classList.add('foto'); this.say('');
  }
  leave() {
    if (!this.on) return; const { G, camera, show } = this.g, w = this.was; this.on = false; G.padam = false; this.hide(false); document.body.classList.remove('foto'); G.view = w.view; camera.fov = w.fov; camera.position.copy(w.pos); camera.quaternion.copy(w.q); camera.updateProjectionMatrix(); G.state = 'play'; show(null);
  }
  hide(v) { this.clean = v; document.body.classList.toggle('fotoBersih', v); }
  lamp() { const G = this.g.G; G.padam = !G.padam; this.say(G.padam ? 'Lampu motor mati' : 'Lampu motor nyala'); }
  say(t) { tulis($('fJudul'), t || 'Mode Foto'); this.note = t ? 3 : 0; }
  zoom(k) { this.fov = clamp(this.fov * Math.exp(k), TELE, WIDE); }
  turn(dx, dy) { this.e.y += dx; this.e.x = clamp(this.e.x + dy, -1.5, 1.5); }
  // dx to the right, dy up, dz along the view
  fly(dx, dy, dz) { const a = this.e.y, c = Math.cos(this.e.x); this.pos.x += Math.cos(a) * dx - Math.sin(a) * c * dz; this.pos.y += dy + Math.sin(this.e.x) * dz; this.pos.z += -Math.sin(a) * dx - Math.cos(a) * c * dz; }
  key(e) {
    if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return; const c = e.code; if (!this.on) { if (c === 'KeyF') this.enter(); return; }
    if (HOLD[c]) this.held.add(c); else if (c === 'KeyF' || c === 'Escape' || c === 'KeyP') this.leave(); else if (c === 'KeyT') this.e.z = 0; else if (c === 'KeyH') this.hide(!this.clean); else if (c === 'KeyL') this.lamp(); else if (c === 'Enter' || c === 'NumpadEnter') { e.preventDefault(); this.save(); }
  }
  // drag to look, as in the ride; two fingers: pinch to zoom, move together to slide the camera
  down(e) { if (!this.on || e.target !== this.g.canvas) return; e.stopImmediatePropagation(); if (e.pointerType === 'mouse' && e.button) return; this.g.canvas.setPointerCapture(e.pointerId); this.ids.set(e.pointerId, { x: e.clientX, y: e.clientY, far: 0 }); }
  move(e) {
    if (!this.on) return; e.stopImmediatePropagation(); const p = this.ids.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y, k = (this.fov * Math.PI) / 180 / innerHeight, o = this.ids.size > 1 && [...this.ids.values()].find((q) => q !== p);
    if (o) { const a = Math.hypot(p.x - o.x, p.y - o.y), b = Math.hypot(e.clientX - o.x, e.clientY - o.y); if (a > 20 && b > 20) this.zoom(Math.log(a / b)); this.fly(-dx * 0.01, dy * 0.01, 0); } else this.turn(dx * k, dy * k); p.x = e.clientX; p.y = e.clientY; p.far += Math.abs(dx) + Math.abs(dy);
  }
  up(e) { const p = this.ids.get(e.pointerId); this.ids.delete(e.pointerId); if (this.on && this.clean && p && p.far < 8 && e.pointerType === 'touch') this.hide(false); } // without a keyboard a tap brings the buttons back
  // Called once per picture after the input of the game, which has then already seen the buttons pressed now: B leaves here without also being "back to the road".
  update(dt) {
    const L = [...(navigator.getGamepads?.() || [])].filter((p) => p && p.connected !== false), pad = L.find((p) => p.mapping === 'standard') || L[0], now = pad ? pad.buttons.map((b) => b.pressed) : [], hit = (i) => now[i] && !this.prev[i], b = (i) => pad?.buttons[i]?.value || 0, ax = (i) => { const v = pad?.axes[i] || 0; return Math.abs(v) > 0.15 ? v : 0; };
    if (!this.on) { if (hit(12)) this.enter(); this.prev = now; return; } if (hit(1) || hit(9)) this.leave(); if (hit(2)) this.save(); if (hit(3)) this.hide(!this.clean); if (hit(10)) this.lamp(); if (hit(11)) this.e.z = 0; this.prev = now; if (!this.on) return;
    if (!now[12]) this.fresh = false; const h = {}; for (const c of this.held) h[HOLD[c]] = 1; const d = (p, m) => (h[p] || 0) - (h[m] || 0), sp = (h.cepat ? 18 : 5) * dt, k = (this.fov / 60) * 2 * dt;
    this.turn(-ax(2) * k, -ax(3) * k); this.fly((d('kanan', 'kiri') + ax(0)) * sp, (d('naik', 'turun') + Math.max(b(0), b(7)) - b(6)) * sp, (d('maju', 'mundur') - ax(1)) * sp);
    this.zoom((d('lebar', 'dekat') + b(13) - (this.fresh ? 0 : b(12))) * dt * 0.9); { const j = d('jamMaju', 'jamMundur') + b(5) - b(4); if (j) this.say(['Jam {0}', this.g.jam(j * dt * (h.cepat ? 6 : 2))]); } /* the time of day: 2 hours a second, 6 with the fast key; on a gamepad LB turns it back and RB forward */ this.e.z = clamp(this.e.z + (d('miringKiri', 'miringKanan') + b(14) - b(15)) * dt * 0.6, -Math.PI, Math.PI);
    this.keep(); if (this.note > 0 && (this.note -= dt) <= 0) this.say('');
  }
  // near the rider and above the ground; under a flyover the street counts, and the deck only once the camera is up there
  keep() {
    const { P, eye, groundAt } = this.g, p = this.pos, d = Math.hypot(p.x - P.x, p.y - P.y, p.z - P.z); if (d > RANGE) { const k = RANGE / d; p.set(P.x + (p.x - P.x) * k, P.y + (p.y - P.y) * k, P.z + (p.z - P.z) * k); }
    const y = eye.y; eye.y = p.y - 2; const g = groundAt(p.x, p.z); eye.y = y; p.y = Math.max(p.y, Math.max(g, Math.min(SEA, P.y - 1)) + FLOOR);
  }
  aim() { const c = this.g.camera; c.position.copy(this.pos); c.quaternion.setFromEuler(this.e); c.fov = this.fov; }
  // The picture is drawn and copied in one go, because the browser clears the canvas after showing it. The copy lies on black like the page, so it has no see-through parts.
  save() {
    const hasil = this.jepret?.(); /* a job may ask for a picture (tugas.js); what it says stands a little longer than the name of the file */ if (hasil) setTimeout(() => { if (this.on) this.say(hasil); }, 900);
    this.g.draw(0); const s = this.g.canvas, c = document.createElement('canvas'); c.width = s.width; c.height = s.height; c.getContext('2d', { alpha: false }).drawImage(s, 0, 0); const t = new Date(), n = (v) => String(v).padStart(2, '0'), name = `touring-fun-${t.getFullYear()}-${n(t.getMonth() + 1)}-${n(t.getDate())}-${n(t.getHours())}${n(t.getMinutes())}${n(t.getSeconds())}.png`;
    c.toBlob((b) => { if (!b) return this.say('Gagal menyimpan'); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); this.say(['Tersimpan: {0}', name]); }, 'image/png');
  }
}

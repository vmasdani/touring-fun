import * as THREE from 'three';
import { World } from './world.js';
import { Fleet, loadModel, TYPES, LOKAL } from './fleet.js';
import { Traffic } from './traffic.js';
import { AudioSys } from './audio.js';
import { SECTIONS, FINISH, SHOULDER, RIVER, secIndex, section, halfWidth, four, pos, head, elev, curv, grade, ground, smooth } from './road.js';

const $ = (id) => document.getElementById(id), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), KMH = 3.6;
// acc in m/s², top in m/s, turn = lateral agility
export const BIKES = {
  supra: { name: 'Honda Supra X 125', note: 'Bebek sejuta umat. Lincah dan irit.', top: 29, acc: 4.6, turn: 1.08, cvt: false, gears: 4, l: 1.92, tail: [0.74, -0.86], lamp: [0.86, 0.75] },
  vino: { name: 'Yamaha Vino', note: 'Skuter retro. Pelan tapi paling gesit.', top: 25, acc: 4.2, turn: 1.2, cvt: true, l: 1.68, tail: [0.53, -0.79], lamp: [0.83, 0.62] },
  nmax: { name: 'Yamaha NMax 155', note: 'Matic besar, stabil di tanjakan.', top: 33, acc: 5.2, turn: 0.98, cvt: true, l: 1.95, tail: [0.75, -0.86], lamp: [0.8, 0.78] },
  pulsar: { name: 'Bajaj Pulsar 135', note: 'Motor laki buat jarak jauh.', top: 35, acc: 5.6, turn: 0.95, cvt: false, gears: 5, l: 2.0, tail: [0.98, -0.9], lamp: [0.95, 0.75] },
  r3: { name: 'Yamaha YZF-R3', note: 'Kencang sekali. Jangan nyungsep.', top: 45, acc: 7.6, turn: 0.88, cvt: false, gears: 6, l: 2.05, tail: [0.9, -0.88], lamp: [0.85, 0.85] },
};
const store = { get: (k, d) => { try { return JSON.parse(localStorage.getItem('jalan-desa'))?.[k] ?? d; } catch { return d; } }, set: (k, v) => { try { localStorage.setItem('jalan-desa', JSON.stringify({ ...JSON.parse(localStorage.getItem('jalan-desa') || '{}'), [k]: v })); } catch { /* private mode */ } } };
if (!(await LOKAL).has('supra')) delete BIKES.supra; // its model may not be shared: only a copy that still has the file offers it (see fleet.js)
const opt = { bike: store.get('bike', BIKES.supra ? 'supra' : 'vino'), sky: store.get('sky', 'mendung'), dens: store.get('dens', 1), mode: store.get('mode', 'waktu'), mute: store.get('mute', false) };
if (!BIKES[opt.bike]) opt.bike = BIKES.supra ? 'supra' : 'vino';

const canvas = $('c'), renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 1, 0.12, 2600), world = new World(scene, renderer), fleet = new Fleet(scene), traffic = new Traffic(fleet), audio = new AudioSys();
const maxPR = Math.min(devicePixelRatio || 1, 1.5); let pr = maxPR;
function resize() { renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

const P = { s: 40, d: -1.9, v: 0, psi: 0, lean: 0, steer: 0, w: 0.62, l: 1.95, throttle: 0, brake: 0, rpm: 1500, gear: 1, shiftT: 0, down: 0, safe: 0, pitch: 0 };
const G = { state: 'load', time: 0, clock: 0, points: 0, combo: 0, comboT: 0, sec: 0, passed: 0, near: 0, crashes: 0, view: 0, shake: 0, t: 0 };
const bikeRoot = new THREE.Group(), riderRoot = new THREE.Group(); scene.add(bikeRoot, riderRoot); const cache = {};
const spot = new THREE.SpotLight(0xffe2b0, 0, 70, 0.5, 0.65, 1.6); scene.add(spot, spot.target);
async function setBike(k) {
  opt.bike = k; store.set('bike', k); if (!cache[k]) { const [b, r] = await Promise.all([loadModel('p_' + k), loadModel('r_' + k, 'r_supra')]); cache[k] = [b, r].map((m) => { const o = new THREE.Mesh(m.L[0], m.mat); o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; return o; }); }
  if (opt.bike !== k) return; bikeRoot.clear(); riderRoot.clear(); bikeRoot.add(cache[k][0]); riderRoot.add(cache[k][1]); P.l = BIKES[k].l;
}

// ---------- input: keyboard, gamepad, touch ----------
const keys = {}, touch = { x: 0, y: 0, brake: false, on: false }; let padPrev = [];
addEventListener('keydown', (e) => { if (e.target.tagName === 'INPUT') return; if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) e.preventDefault(); if (e.repeat) return; keys[e.code] = true; press(e.code); });
addEventListener('keyup', (e) => { keys[e.code] = false; }); addEventListener('blur', () => { for (const k in keys) keys[k] = false; if (G.state === 'play') pause(true); });
function press(c) { if (c === 'KeyH' || c === 'Space') horn(); if (c === 'KeyC') G.view = (G.view + 1) % 3; if (c === 'KeyM') mute(); if (c === 'Escape' || c === 'KeyP') { if (G.state === 'play') pause(true); else if (G.state === 'pause') pause(false); } if (c === 'Enter' && (G.state === 'menu' || G.state === 'end') && document.activeElement?.tagName !== 'BUTTON') start(); if (c === 'KeyR' && G.state === 'play') reset(); }
function input() {
  let x = (keys.ArrowRight || keys.KeyD ? 1 : 0) - (keys.ArrowLeft || keys.KeyA ? 1 : 0), g = keys.ArrowUp || keys.KeyW ? 1 : 0, b = keys.ArrowDown || keys.KeyS || touch.brake ? 1 : 0;
  if (touch.on) { x = x || touch.x; g = Math.max(g, touch.brake ? 0 : clamp(0.72 - touch.y * 0.6, 0, 1)); }
  const pad = [...(navigator.getGamepads?.() || [])].find(Boolean); if (pad) { const ax = Math.abs(pad.axes[0]) > 0.12 ? pad.axes[0] : 0; x = x || ax * Math.abs(ax) * 0.4 + ax * 0.6; g = Math.max(g, pad.buttons[7]?.value || 0, pad.buttons[0]?.pressed ? 1 : 0); b = Math.max(b, pad.buttons[6]?.value || 0, pad.buttons[1]?.pressed ? 1 : 0); const now = pad.buttons.map((q) => q.pressed), hit = (i) => now[i] && !padPrev[i]; if (hit(2)) horn(); if (hit(3)) press('KeyC'); if (hit(9)) { if (G.state === 'menu' || G.state === 'end') start(); else press('Escape'); } padPrev = now; }
  if (G.auto) return G.auto(); return { x: clamp(x, -1, 1), g, b };
}
let hornT = 0; function horn() { if (G.state !== 'play' || G.t < hornT) return; hornT = G.t + 0.35; audio.horn(); traffic.horn(P); }

// ---------- game flow ----------
const bonus = (i) => { const q = SECTIONS[i], e = SECTIONS[i + 1]?.at ?? FINISH; return Math.round((e - q.at) / (q.type === 'pasar' ? 10 : q.type === 'bukit' ? 17 : 15.2)) + 3; };
async function start() {
  if (G.busy) return; G.busy = true; document.activeElement?.blur?.(); if (!opt.mute) audio.start(); Object.assign(P, { s: 40, d: -1.9, v: 0, psi: 0, lean: 0, steer: 0, down: 0, safe: 0, gear: 1, rpm: 1500 });
  Object.assign(G, { time: bonus(0) + 6, clock: 0, points: 0, combo: 0, comboT: 0, sec: 0, passed: 0, near: 0, crashes: 0, shake: 0 }); traffic.density = opt.dens; traffic.fill(P.s); world.prewarm(P.s, camera.position); cam.init = false;
  show(null); G.state = 'play'; G.busy = false; toast('GAS!', 'Lajur kiri, ya. Hati-hati truk.');
}
function pause(on) { if (on && G.state === 'play') { G.state = 'pause'; show('pause'); } else if (!on && G.state === 'pause') { G.state = 'play'; show(null); } }
function finish(ok) {
  G.state = 'end'; if (ok) { G.points += G.mode === 'santai' ? 1000 : 1000 + Math.round(G.time) * 20; audio.chime(); } G.points = Math.round(G.points); const best = store.get('best', 0), rec = G.points > best; if (rec) store.set('best', G.points);
  $('eTitle').textContent = ok ? 'Sampai Tirtasari!' : 'Waktu habis'; $('eSub').textContent = ok ? (rec ? 'Rekor baru. Matur nuwun, Mas/Mbak!' : 'Istirahat dulu, ngopi di warung.') : `Berhenti di ${section(P.s).name}, ${((FINISH - P.s) / 1000).toFixed(1).replace('.', ',')} km lagi.`;
  $('ePts').textContent = num(G.points); $('eBest').textContent = num(Math.max(best, G.points)); $('eTime').textContent = mmss(G.clock); $('eNear').textContent = G.near; $('ePass').textContent = G.passed; $('eCrash').textContent = G.crashes; show('end');
}
function reset() { P.d = -1.9; P.psi = 0; P.v = 4; P.down = 0; P.safe = 2.5; P.lean = 0; traffic.v = traffic.v.filter((c) => !(Math.abs(c.s - P.s) < 9 && Math.abs(c.d - P.d) < 2)); }
function crash(hard, c) { if (P.safe > 0 || P.down > 0) return; G.crashes++; G.combo = 0; P.down = hard ? 2.1 : 1.5; P.fall = P.lean >= 0 ? 1 : -1; P.v *= hard ? 0.35 : 0.6; G.shake = 1; thud(); toast('NYUNGSEP!', c?.truck ? 'Truk dilawan...' : 'Kurang jauh jaraknya.', 'bad'); }
function score(n, title, sub) { G.combo = G.comboT > 0 ? Math.min(G.combo + 1, 9) : 1; G.comboT = 4; const p = n * G.combo; G.points += p; if (title) toast(title, `+${p}${G.combo > 1 ? '  x' + G.combo : ''}${sub ? '  ' + sub : ''}`); }
function thud() { if (!audio.ctx) return; const c = audio.ctx, t = c.currentTime, o = c.createOscillator(), g = c.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(35, t + 0.35); g.gain.setValueAtTime(0.35, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.45); o.connect(g); g.connect(audio.master); o.start(t); o.stop(t + 0.5); }

function step(dt) {
  G.t += dt; G.clock += dt; const B = BIKES[opt.bike], I = P.down > 0 ? { x: 0, g: 0, b: 1 } : input(), hw = halfWidth(P.s), ad = Math.abs(P.d);
  P.throttle += (I.g - P.throttle) * Math.min(1, dt * 7); P.brake += (I.b - P.brake) * Math.min(1, dt * 12); P.steer += (I.x - P.steer) * Math.min(1, dt * (I.x ? 5.5 : 8)); if (P.safe > 0) P.safe -= dt; if (P.shiftT > 0) P.shiftT -= dt;
  const off = ad > hw + SHOULDER, sh = ad > hw + 0.1, top = off ? 7 : sh ? Math.min(B.top, 17) : B.top; let a = P.throttle * B.acc * (1 - Math.pow(Math.min(1.2, P.v / top), 2.2)) * (P.shiftT > 0 ? 0.3 : 1) - P.brake * 9.2 - 0.25 - 0.0016 * P.v * P.v * 0.3 - grade(P.s) * 6; if (P.v > top) a -= (P.v - top) * (off ? 2.4 : 1.1);
  const v0 = P.v; P.v = Math.max(0, P.v + a * dt); P.pitch += (clamp((v0 - P.v) / dt / 9, -0.6, 1) * 0.045 - P.pitch) * Math.min(1, dt * 7);
  // gearbox, only for sound and the display
  if (B.cvt) P.rpm += (1700 + P.throttle * 3300 + (P.v / B.top) * 3200 - P.rpm) * Math.min(1, dt * 6); else { const span = B.top / B.gears, up = P.gear * span * 0.94, dn = (P.gear - 1) * span * 0.76; if (P.v > up && P.gear < B.gears) { P.gear++; P.shiftT = 0.16; } else if (P.v < dn && P.gear > 1) P.gear--; const target = 1500 + (P.v / (P.gear * span)) * 7600; P.rpm += (Math.max(target, 1500 + P.throttle * (P.v < 3 ? 2500 : 0)) - P.rpm) * Math.min(1, dt * 11); }
  // lateral motion: quick at town speed, calmer when fast, with a slight outward push in bends
  const k = curv(P.s), lat = P.steer * B.turn * Math.min(P.v * 0.62, 5.6 - P.v * 0.045); P.vd = (P.vd || 0) + (lat - (P.vd || 0)) * Math.min(1, dt * 6.5); const drift = clamp(k * P.v * P.v * 0.1, -0.9, 0.9) * smooth(9, 24, P.v);
  if (P.down <= 0) P.d += (P.vd + drift) * dt; P.psi += (-Math.atan2(P.vd, Math.max(6, P.v)) * 0.8 - P.psi) * Math.min(1, dt * 8); P.lean += (clamp((P.steer * Math.min(1, P.v / 7) * 0.46) - Math.atan((k * P.v * P.v) / 9.8), -0.8, 0.8) - P.lean) * Math.min(1, dt * 7);
  const lim = Math.abs(P.s - RIVER) < 46 ? hw + SHOULDER - 0.45 : hw + SHOULDER + 1.7; if (Math.abs(P.d) > lim) { P.d = Math.sign(P.d) * lim; if (Math.abs(P.vd) > 2.6 && P.v > 14) crash(false); P.vd = 0; P.v *= 1 - dt * 1.5; }
  if (sh) G.shake = Math.max(G.shake, Math.min(0.3, P.v * 0.012) * (off ? 1.4 : 0.5)); G.shake *= Math.exp(-dt * 5);
  const s0 = P.s; P.s += (P.v * dt) / (1 + k * P.d); if (P.down > 0) { P.down -= dt; if (P.down <= 0) reset(); }
  traffic.update(dt, P); hits();
  G.points += (P.s - s0) * 0.5 * (P.v > 11 ? 1 : 0.4); if (G.comboT > 0) G.comboT -= dt; else G.combo = 0;
  const si = secIndex(P.s); if (si > G.sec) { G.sec = si; const b = bonus(si); if (opt.mode === 'waktu') G.time += b; G.points += 250; audio.chime(); toast(SECTIONS[si].name, opt.mode === 'waktu' ? `Waktu +${b} detik` : '+250', 'place'); }
  if (opt.mode === 'waktu') { G.time -= dt; if (G.time <= 0) { G.time = 0; finish(false); } } if (P.s >= FINISH && G.state === 'play') finish(true);
}
function hits() {
  for (const c of traffic.v) {
    const ds = c.s - P.s, L = (c.l + P.l) / 2, dl = Math.abs(c.d - P.d), Wd = (c.w + P.w) / 2, cv = c.v * c.dir, rel = P.v - cv;
    if (Math.abs(ds) < L - 0.08 && dl < Wd - 0.06) { if (P.down > 0 || P.safe > 0) continue; const side = L - Math.abs(ds) > Wd - dl; // side contact is a scrape, end contact is a crash
      if (side && Math.abs(rel) < 26) { const q = Math.sign(P.d - c.d) || 1; P.d = c.d + q * (Wd + 0.03); if (Math.abs(rel) > 11) crash(false, c); else { P.vd = q * 1.2; P.v = Math.max(0, P.v - 1.2); if (G.shake < 0.3) { thud(); G.shake = 0.5; G.combo = 0; toast('SENGGOLAN', 'Awas spion!', 'bad'); } } }
      else if (ds * 1 > 0 || c.dir < 0) { if (rel > 5.5) crash(rel > 13, c); else { P.v = Math.max(0, Math.min(P.v, cv - 0.4)); P.s = Math.min(P.s, c.s - L); } } }
    if (!c.passed && P.down <= 0 && ds < 0 && ds > -14 && P.v > 5) { c.passed = true; const gap = dl - Wd; if (c.dir > 0) { G.passed++; if (gap < 0.62 && rel > 2.5) { G.near++; score(50, 'NYELIP!', gap < 0.3 ? 'tipis banget' : ''); } else { G.points += 10; } } else if (gap < 0.75) { G.near++; score(100, 'MEPET!', 'lawan arah'); } }
  }
}

// ---------- drawing ----------
const cam = { p: new THREE.Vector3(), t: new THREE.Vector3(), d: -1.9, init: false }, E = new THREE.Euler(0, 0, 0, 'YXZ'), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), ONE = new THREE.Vector3(1, 1, 1), A = new THREE.Vector3(), F = new THREE.Vector3();
function yAt(s, d) { const e = halfWidth(s) + SHOULDER, a = Math.abs(d); return a < e ? -0.012 * a : ground(s, d); }
function matrixFor(s, d, dir, yaw, lean, pitch, out) { E.set(-Math.atan(grade(s)) * dir + pitch, head(s) + (dir < 0 ? Math.PI : 0) + yaw, lean); return out.compose(pos(s, d, yAt(s, d), A), Q.setFromEuler(E), ONE); }
function draw(dt) {
  const W = world.weather, menu = G.state === 'menu' || G.state === 'load', B = BIKES[opt.bike];
  if (menu) { G.t += dt; const a = head(P.s) + Math.PI + 0.62 + Math.sin(G.t * 0.16) * 0.5, narrow = innerWidth < 760, R = narrow ? 5.2 : 4.1; pos(P.s, P.d, 0.72, cam.t); camera.position.set(cam.t.x + Math.sin(a) * R, cam.t.y + 0.62, cam.t.z + Math.cos(a) * R); camera.lookAt(cam.t); if (narrow) camera.translateY(-0.9); else camera.translateX(-0.95); camera.fov = 46; camera.updateProjectionMatrix(); }
  else {
    const fast = P.v / 40, V = [[4.5, 1.95, 1.05], [7.0, 2.9, 1.1], [0.02, 1.42, 1.2]][G.view]; cam.d += (P.d - cam.d) * Math.min(1, dt * 7); if (!cam.init) { cam.d = P.d; cam.init = true; }
    if (G.view === 2) { pos(P.s + 0.28, P.d + Math.sin(P.lean) * 1.3, V[1] * Math.cos(P.lean), camera.position); pos(P.s + 14, P.d + P.steer * 1.4, 0.75, cam.t); } else { pos(P.s - V[0] - fast * 0.9, cam.d * 0.94, V[1], camera.position); pos(P.s + 9, cam.d * 0.9 + P.steer * 0.35, V[2] - 0.05, cam.t); }
    camera.position.y = Math.max(camera.position.y, 0.6 + camera.position.y - V[1] + V[1] * 0.4); if (G.shake > 0.02) { camera.position.x += (Math.random() - 0.5) * G.shake * 0.09; camera.position.y += (Math.random() - 0.5) * G.shake * 0.09; }
    camera.lookAt(cam.t); camera.rotateZ(-P.lean * (G.view === 2 ? 0.45 : 0.1)); const fv = (G.view === 2 ? 74 : 60) + fast * 16 + (camera.aspect < 1 ? 12 : 0); camera.fov += (fv - camera.fov) * Math.min(1, dt * 4); camera.updateProjectionMatrix();
  }
  camera.updateMatrixWorld(); camera.getWorldDirection(F); fleet.begin(camera.position, F);
  const fallen = P.down > 0 ? smooth(0, 0.35, (P.fall0 ||= P.down) - P.down) : ((P.fall0 = 0), 0); matrixFor(P.s, P.d, 1, P.psi + fallen * 0.7 * (P.fall || 1), P.lean + fallen * 1.38 * (P.fall || 1) * (Math.abs(P.lean) > 1 ? 0 : 1), P.pitch, M); const blink = P.safe > 0 && ((P.safe * 8) | 0) % 2 === 0;
  bikeRoot.matrixAutoUpdate = riderRoot.matrixAutoUpdate = false; bikeRoot.matrix.copy(M); riderRoot.matrix.copy(M); if (fallen) riderRoot.matrix.multiply(new THREE.Matrix4().makeTranslation(0, 0.05 * fallen, 0.75 * fallen)); bikeRoot.matrixWorldNeedsUpdate = riderRoot.matrixWorldNeedsUpdate = true; bikeRoot.visible = !blink; riderRoot.visible = !blink && G.view !== 2;
  const flat = matrixFor(P.s, P.d, 1, P.psi, 0, 0, new THREE.Matrix4()); fleet.shadow(flat, 0.8 + Math.abs(P.lean) * 0.5, P.l * 1.08); if (!blink) { fleet.lampAt(M, 0, B.tail[0], B.tail[1], 0.2 + P.brake * 0.34, 1, 0.045, 0.02, 0.35 + P.brake * 1.1 + W.lamp * 0.3); if (menu) fleet.lampAt(M, 0, B.lamp[0], B.lamp[1] + 0.05, 0.4, 1, 0.92, 0.75, 0.5); }
  for (const c of traffic.v) { matrixFor(c.s, c.d, c.dir, c.yaw, c.lean, 0, M); fleet.draw(c.type, M, { brake: c.brake, lamp: W.lamp, tint: c.tint, sein: c.sein && G.t * 3 % 2 < 1 ? 2 : 0 }); }
  for (const i of world.statics) if (i.type !== 'lampu') fleet.draw(i.type, i.m, i); else if (W.night && Math.abs(i.s - P.s - 90) < 130) fleet.lampAt(i.m, 0, 2.15, 1.2, 0.75, 1, 0.72, 0.36, 0.85); fleet.end();
  if (W.night) { spot.intensity = (900 * 0.62) / renderer.toneMappingExposure; pos(P.s + 0.9, P.d, 0.95, spot.position); pos(P.s + 17, P.d + P.steer * 2, 0.1, spot.target.position); } else spot.intensity = 0;
  pos(P.s + 9, 0, 0, A); world.aimSun(A); world.update(P.s, camera.position, dt); renderer.render(scene, camera);
}

// ---------- HUD ----------
const num = (n) => Math.round(n).toLocaleString('id-ID'), mmss = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`; let toastT = 0; const dial = $('dial').getContext('2d');
function toast(a, b = '', k = '') { const e = $('toast'); e.className = 'on ' + k; $('tA').textContent = a; $('tB').textContent = b; toastT = G.t + 1.7; e.style.animation = 'none'; void e.offsetWidth; e.style.animation = ''; }
function hud() {
  $('time').textContent = opt.mode === 'waktu' ? mmss(Math.ceil(G.time)) : mmss(G.clock); $('time').classList.toggle('low', opt.mode === 'waktu' && G.time < 10); $('pts').textContent = num(G.points); const f = clamp(P.s / FINISH, 0, 1) * 100; $('fill').style.width = f + '%'; $('me').style.left = f + '%'; $('place').textContent = section(P.s).name; $('left').textContent = (Math.max(0, FINISH - P.s) / 1000).toFixed(1).replace('.', ',') + ' km lagi'; $('combo').textContent = G.combo > 1 ? 'x' + G.combo : ''; if (G.t > toastT) $('toast').className = '';
  const g = dial, W = 320, B = BIKES[opt.bike], mx = Math.ceil((B.top * KMH) / 20) * 20, a0 = Math.PI * 0.78, a1 = Math.PI * 2.22, kmh = P.v * KMH; g.clearRect(0, 0, W, W); g.save(); g.translate(W / 2, W / 2); g.fillStyle = 'rgba(16,20,18,.74)'; g.beginPath(); g.arc(0, 0, 152, 0, 7); g.fill(); g.lineWidth = 11; g.strokeStyle = 'rgba(255,255,255,.14)'; g.beginPath(); g.arc(0, 0, 134, a0, a1); g.stroke(); g.strokeStyle = '#f4b41a'; g.beginPath(); g.arc(0, 0, 134, a0, a0 + (a1 - a0) * Math.min(1, kmh / mx)); g.stroke(); g.fillStyle = '#dfe5de'; g.strokeStyle = '#dfe5de'; g.font = '600 20px "Barlow Condensed",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let q = 0; q <= mx; q += 20) { const a = a0 + ((a1 - a0) * q) / mx, c = Math.cos(a), s = Math.sin(a); g.lineWidth = 3; g.beginPath(); g.moveTo(c * 124, s * 124); g.lineTo(c * 113, s * 113); g.stroke(); g.fillText(q, c * 95, s * 95); }
  g.font = '700 92px "Barlow Condensed",sans-serif'; g.fillStyle = '#fff'; g.fillText(Math.round(kmh), 0, 4); g.font = '600 24px "Barlow Condensed",sans-serif'; g.fillStyle = '#aab5ac'; g.fillText('km/j', 0, 60); if (!B.cvt) { g.fillStyle = '#f4b41a'; g.fillText('gigi ' + P.gear, 0, 94); } g.restore();
}
function show(id) { for (const k of ['menu', 'pause', 'end', 'load']) $(k).classList.toggle('on', k === id); document.body.classList.toggle('playing', id === null || id === 'pause'); }
function mute() { opt.mute = !opt.mute; store.set('mute', opt.mute); audio.setVolume(opt.mute ? 0 : 0.6); if (!opt.mute && G.state !== 'menu') audio.start(); $('mute').textContent = opt.mute ? 'Suara: mati' : 'Suara: nyala'; }

function buildMenu() {
  $('bikes').replaceChildren(...Object.entries(BIKES).map(([k, b]) => { const e = document.createElement('button'); e.dataset.k = k; e.setAttribute('aria-pressed', k === opt.bike); e.innerHTML = '<b></b><span></span><i></i>'; e.children[0].textContent = b.name; e.children[1].textContent = b.note; e.children[2].textContent = Math.round(b.top * KMH) + ' km/j'; e.onclick = () => { setBike(k); for (const q of $('bikes').children) q.setAttribute('aria-pressed', q.dataset.k === k); }; return e; }));
  for (const [id, key] of [['sky', 'sky'], ['dens', 'dens'], ['mode', 'mode']]) for (const e of $(id).querySelectorAll('button')) { const val = key === 'dens' ? +e.value : e.value; e.setAttribute('aria-pressed', val === opt[key]); e.onclick = async () => { opt[key] = val; store.set(key, val); for (const q of $(id).querySelectorAll('button')) q.setAttribute('aria-pressed', q === e); if (key === 'sky') await world.setWeather(val); if (key === 'dens') { traffic.density = val; traffic.fill(P.s); } }; }
  $('go').onclick = start; $('again').onclick = start; $('resume').onclick = () => pause(false); for (const b of document.querySelectorAll('.toMenu')) b.onclick = toMenu; $('mute').onclick = mute; $('mute').textContent = opt.mute ? 'Suara: mati' : 'Suara: nyala'; $('bp').onclick = () => pause(true);
  $('cps').replaceChildren(...SECTIONS.slice(1).map((q) => { const e = document.createElement('i'); e.style.left = (q.at / FINISH) * 100 + '%'; return e; }));
  if (matchMedia('(pointer:coarse)').matches || 'ontouchstart' in window) { document.body.classList.add('touch'); touch.on = true; }
  const st = $('stick'), kn = $('knob'); let id = null; const mv = (e) => { const r = st.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const m = Math.hypot(x, y); if (m > 1) { x /= m; y /= m; } touch.x = x; touch.y = y; kn.style.transform = `translate(${x * 60}%,${y * 60}%)`; }; st.onpointerdown = (e) => { id = e.pointerId; st.setPointerCapture(id); mv(e); }; st.onpointermove = (e) => { if (e.pointerId === id) mv(e); }; st.onpointerup = st.onpointercancel = () => { id = null; touch.x = touch.y = 0; kn.style.transform = ''; };
  const br = $('rem'); br.onpointerdown = (e) => { br.setPointerCapture(e.pointerId); touch.brake = true; }; br.onpointerup = br.onpointercancel = () => { touch.brake = false; }; $('klakson').onpointerdown = horn; addEventListener('contextmenu', (e) => { if (e.target.closest('.pad')) e.preventDefault(); });
}
function toMenu() { G.state = 'menu'; Object.assign(P, { s: 372, d: -(halfWidth(372) + 0.75), v: 0, psi: 0.25, lean: 0, steer: 0, down: 0, safe: 0, brake: 0, pitch: 0 }); world.prewarm(P.s, camera.position); traffic.density = opt.dens; traffic.fill(P.s - 40); $('mBest').textContent = num(store.get('best', 0)); show('menu'); }

let last = 0, slow = 0, frames = 0, acc = 0;
function loop(t) {
  requestAnimationFrame(loop); const dt = Math.min(0.05, (t - last) / 1000 || 0.016), raw = (t - last) / 1000; last = t; if (G.manual) return; if (G.state === 'pause' || G.state === 'end') input();
  if (G.state === 'play') { let q = dt; while (q > 0) { const h = Math.min(q, 1 / 60); if (G.state === 'play') step(h); q -= h + 1e-9; } hud(); } else if (G.state === 'menu') { input(); traffic.update(dt, P); }
  audio.update(dt, { rpm: P.rpm, throttle: P.throttle, speed: P.v, shiftT: P.shiftT }, BIKES[opt.bike], { cur: { rain: 0 }, night: world.weather.night }, G.state !== 'play'); draw(G.state === 'pause' ? 0 : dt);
  // lower the resolution on slow graphics hardware, raise it again when there is headroom
  if (raw < 0.25) { acc += raw; frames++; } if (acc > 1.5) { const f = frames / acc; G.fps = f; if (f < 42 && pr > 0.62) slow++; else if (f > 57 && pr < maxPR) slow -= 0.34; else slow *= 0.5; if (slow >= 2) { pr = Math.max(0.6, pr * 0.85); slow = 0; resize(); } else if (slow <= -2) { pr = Math.min(maxPR, pr * 1.1); slow = 0; resize(); } acc = frames = 0; }
}
(async () => {
  let n = 0; const total = Object.keys(TYPES).length + 5, tick = () => { $('bar').style.width = Math.min(100, (++n / total) * 100) + '%'; };
  try { await Promise.all([world.load(tick), fleet.load(tick), setBike(opt.bike).then(tick), world.setWeatherReady]); await world.setWeather(opt.sky); tick(); buildMenu(); toMenu(); window.__g = { P, G, opt, world, fleet, traffic, step, draw, hud, start, renderer, scene, camera, setBike, cam, toMenu, finish }; requestAnimationFrame(loop); }
  catch (e) { console.error(e); $('lMsg').textContent = 'Gagal memuat: ' + (e.message || e) + '. Jalankan lewat serve.ps1, bukan dibuka langsung sebagai file.'; window.__err = String(e.stack || e); }
})();

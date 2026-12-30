// Engine sound from recordings: loops at eight engine speeds, crossfaded and pitched to the current one.
// Two more sets of loops have files of their own, fetched when a bike that needs them is first shown: `duatak` (two-stroke bikes) and `balap` (four-stroke bikes with the racing exhaust). Until a set is there, and when it cannot be loaded, the standard loops play with the treatment of knalpot().
// The synthesized engine of the base class stays as a fallback when the files cannot be loaded.
import { AudioSys } from '../audio.js';
import { Suasana } from './suasana.js';
export class Sound extends AudioSys {
  // The synthesized engine stays silent while the recordings load: its oscillators would slide down from 440 Hz at the start.
  start() { const fresh = !this.ctx; super.start(); if (!fresh) return; this.eGain.disconnect(); this.ready = this.load().catch((e) => { console.warn('engine sound', e); this.eGain.connect(this.master); }); }
  // browsers keep sound blocked until the page gets a key press, click or touch
  constructor() { super(); this.place = new Suasana(); this.files = Promise.all([fetch('assets/sound/engine.json').then((r) => r.json()), fetch('assets/sound/engine.wav').then((r) => r.arrayBuffer())]); this.files.catch(() => {}); for (const e of ['keydown', 'pointerdown', 'touchend']) addEventListener(e, () => this.wake());
    const key = (e) => e.code === 'KeyH' || e.code === 'Space'; addEventListener('keydown', (e) => { if (key(e)) this.hornHeld = true; }, true); addEventListener('keyup', (e) => { if (key(e)) this.hornHeld = false; }, true); addEventListener('blur', () => { this.hornHeld = false; }); }
  // Horn: one electric disc horn as on a small motorcycle, a buzzing tone near 440 Hz with a bright ring around 2 to 3 kHz.
  // A tap gives one short honk and it keeps sounding while H or Space is held. The old horn was two square-wave beeps that started again on every key repeat.
  horn() {
    if (!this.ctx || this.hornOsc) return; const c = this.ctx, t = c.currentTime, f = 438;
    if (!this.hornEnv) { const F = (type, freq, q, gain = 0) => { const b = c.createBiquadFilter(); b.type = type; b.frequency.value = freq; b.Q.value = q; b.gain.value = gain; return b; }, sh = c.createWaveShaper(), k = new Float32Array(257); for (let i = 0; i < 257; i++) k[i] = Math.tanh(1.3 * (i / 128 - 1) + 0.3) - Math.tanh(0.3); sh.curve = k; // the bent curve adds the harsh even overtones of a vibrating steel disc
      this.hornIn = c.createGain(); this.hornEnv = c.createGain(); this.hornEnv.gain.value = 0; const chain = [this.hornIn, sh, F('highpass', 360, 0.7), F('peaking', 2300, 1.1, 10), F('peaking', 3300, 1.6, 6), F('lowpass', 6000, 0.5), this.hornEnv, this.master]; chain.forEach((n, i) => { if (i) chain[i - 1].connect(n); }); }
    this.hornOsc = [['sawtooth', 1, 0.5], ['sawtooth', 1.0035, 0.34], ['square', 1, 0.22]].map(([type, m, a]) => { const o = c.createOscillator(), g = c.createGain(); o.type = type; g.gain.value = a; o.frequency.setValueAtTime(f * m * 0.93, t); o.frequency.exponentialRampToValueAtTime(f * m, t + 0.045); o.connect(g); g.connect(this.hornIn); o.start(t); return o; }); // the disc needs a moment to reach its pitch
    const e = this.hornEnv.gain; e.cancelScheduledValues(t); e.setValueAtTime(0, t); e.linearRampToValueAtTime(0.075, t + 0.008); this.hornT = t;
    const padX = () => [...(navigator.getGamepads?.() || [])].some((p) => p?.buttons[2]?.pressed); // X on the gamepad is the horn button
    const hold = () => { if ((this.hornHeld || padX()) && c.currentTime - this.hornT < 4) setTimeout(hold, 30); else this.hornOff(); }; setTimeout(hold, 190);
  }
  hornOff() { if (!this.hornOsc) return; const t = this.ctx.currentTime, e = this.hornEnv.gain; e.cancelScheduledValues(t); e.setValueAtTime(0.075, t); e.linearRampToValueAtTime(0, t + 0.05); for (const o of this.hornOsc) { o.frequency.cancelScheduledValues(t); o.frequency.setTargetAtTime(o.frequency.value * 0.95, t, 0.03); o.stop(t + 0.08); } this.hornOsc = null; }
  // Horn of another vehicle, a short quiet tap: dist in metres, pan -1 (left) to 1, pitch (a truck is lower, a motorcycle higher)
  tin(dist, pan, pitch) {
    if (!this.ctx || this.ctx.state !== 'running') return; const c = this.ctx, t = c.currentTime, g = c.createGain(), low = c.createBiquadFilter(), p = c.createStereoPanner(), top = 0.022 / (1 + (dist / 16) ** 1.3), n = Math.random() < 0.5 ? 2 : 1; low.type = 'lowpass'; low.frequency.value = 900 + 1700 / (1 + dist / 30); p.pan.value = Math.max(-0.8, Math.min(0.8, pan)); g.gain.value = 0; g.connect(low); low.connect(p); p.connect(this.master);
    for (let k = 0; k < n; k++) { const a = t + k * 0.19; g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(top, a + 0.012); g.gain.setValueAtTime(top, a + 0.1); g.gain.linearRampToValueAtTime(0, a + 0.14); }
    [410, 512].forEach((f, k) => { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * pitch; o.connect(g); o.start(t); o.stop(t + n * 0.19 + 0.02); if (!k) o.onended = () => p.disconnect(); });
  }
  wake() { if (this.ctx?.state === 'suspended') this.ctx.resume().catch(() => {}); }
  async load() {
    const ctx = this.ctx, [meta, raw] = await this.files, buf = await ctx.decodeAudioData(raw.slice(0));
    this.low = ctx.createBiquadFilter(); this.low.type = 'lowpass'; this.low.Q.value = 0.5; this.low.frequency.value = 1500; this.body = ctx.createBiquadFilter(); this.body.type = 'peaking'; this.body.frequency.value = 170; this.body.Q.value = 0.9; this.body.gain.value = 3;
    this.eng = ctx.createGain(); this.eng.gain.value = 0; this.thin = ctx.createBiquadFilter(); this.thin.type = 'highpass'; this.thin.Q.value = 0.5; this.thin.frequency.value = 30; // small engines have less bass
    this.even = ctx.createDynamicsCompressor(); Object.entries({ threshold: -34, knee: 6, ratio: 12, attack: 0.0005, release: 0.012 }).forEach(([k, v]) => { this.even[k].value = v; }); this.soft = ctx.createGain(); this.hard = ctx.createGain(); this.soft.gain.value = 0; // evens out the single firing pulses: a smoother engine
    this.low.connect(this.thin); this.thin.connect(this.body); this.body.connect(this.hard); this.body.connect(this.even); this.even.connect(this.soft); this.hard.connect(this.eng); this.soft.connect(this.eng); this.rainTop = ctx.createBiquadFilter(); this.rainTop.type = 'lowpass'; this.rainTop.frequency.value = 2400; this.rainTop.Q.value = 0.3; this.rainF.frequency.value = 300; this.rainF.disconnect(); this.rainF.connect(this.rainTop); this.rainTop.connect(this.rainGain);
    this.knalpot(); // eng -> gate (uneven firing of a two-stroke) -> hollow (racing exhaust) -> master
    this.asal = ctx.createGain(); this.asal.connect(this.low); this.kumpul = { '': { pintu: this.asal } }; this.pakai = ''; // the gates of the sets of loops; only the one in use is connected
    this.loops = meta.loops.map((l) => { const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = buf; s.loop = true; s.loopStart = l.at / meta.rate; s.loopEnd = (l.at + l.n) / meta.rate; g.gain.value = 0; s.playbackRate.value = 1575 / l.rpm; s.connect(g); g.connect(this.asal); s.start(0, s.loopStart); return { s, g, rpm: l.rpm }; });
    this.buf = buf; this.meta = meta; this.voices = []; this.rGain = ctx.createGain(); this.rGain.gain.value = 0; const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -20; lim.ratio.value = 6; lim.attack.value = 0.004; lim.release.value = 0.2; this.rGain.connect(lim); lim.connect(this.master); // engines of the opponents
    // wind: a low rumble. The band of the base class reached into the high tones and sounded like rain.
    this.wind.type = 'lowpass'; this.wind.Q.value = 0.3; this.wind2 = ctx.createBiquadFilter(); this.wind2.type = 'lowpass'; this.wind2.Q.value = 0.3; this.wind.disconnect(); this.wind.connect(this.wind2); this.wind2.connect(this.windGain);
    this.eGain.disconnect(); this.whineGain.disconnect(); this.mechGain.disconnect();
  }
  // A set of loops from its own files (see `loops` in load()); `set` in the json tells the loops apart that are played on the throttle and off it
  async muat(nm) {
    const K = (this.kumpul[nm] ||= { coba: 0 }), c = this.ctx; if (K.pintu || K.muat || c.currentTime < K.coba) return; K.muat = true;
    try {
      const [meta, raw] = await Promise.all([fetch('assets/sound/' + nm + '.json'), fetch('assets/sound/' + nm + '.wav')].map((p, i) => p.then((r) => { if (!r.ok) throw new Error(r.status); return i ? r.arrayBuffer() : r.json(); }))), buf = await c.decodeAudioData(raw), pintu = c.createGain(), t = c.currentTime + 0.05; pintu.gain.value = 0; K.L = { tutup: [], gas: [] };
      for (const l of meta.loops) { const s = c.createBufferSource(), g = c.createGain(); s.buffer = buf; s.loop = true; s.loopStart = l.at / meta.rate; s.loopEnd = (l.at + l.n) / meta.rate; g.gain.value = 0; s.playbackRate.value = 1575 / l.rpm; s.connect(g); g.connect(pintu); s.start(t, s.loopStart); K.L[l.set || 'tutup'].push({ s, g, rpm: l.rpm }); } pintu.connect(this.low); K.pintu = pintu; K.lepas = t + 0.5;
    } catch (e) { console.warn('engine sound', nm, e); K.coba = c.currentTime + 60; } K.muat = false;
  }
  // changes to the loops this bike needs (their gates cross over); a set that is not in use is taken off the graph half a second later, so that it costs nothing
  gantiSet(nm, t) {
    if (nm && !this.kumpul[nm]?.pintu) { this.muat(nm); nm = ''; }
    if (nm !== this.pakai) { const a = this.kumpul[this.pakai], b = this.kumpul[nm]; a.pintu.gain.setTargetAtTime(0, t, 0.05); a.lepas = t + 0.5; if (b.lepas < 0) b.pintu.connect(this.low); b.lepas = 0; b.pintu.gain.setTargetAtTime(1, t, 0.05); this.pakai = nm; }
    for (const k in this.kumpul) { const q = this.kumpul[k]; if (q.lepas > 0 && t > q.lepas) { q.pintu.disconnect(); q.lepas = -1; } }
  }
  // sets the loops L to engine speed x at loudness w; between a and b the idle gives way to the first steady loop; rho: how alike two neighbours are
  main(L, x, w, t, a, b, rho) {
    let i = 0; while (i < L.length - 2 && L[i + 1].rpm < x) i++; const u = Math.max(0, Math.min(1, b && !i ? (x - a) / (b - a) : Math.log(x / L[i].rpm) / Math.log(L[i + 1].rpm / L[i].rpm))), even = w / Math.sqrt((1 - u) ** 2 + u ** 2 + 2 * (b && !i ? 0 : rho) * u * (1 - u));
    L.forEach((l, k) => { l.g.gain.setTargetAtTime((k === i ? 1 - u : k === i + 1 ? u : 0) * even, t, 0.025); l.s.playbackRate.setTargetAtTime(x / l.rpm, t, 0.025); });
  }
  // Two-stroke voice and racing exhaust: made once, neutral (gain 1, 0 dB) or silent while the bike has neither.
  // Two-stroke, as long as its own recording is not there: beside the four-stroke loops runs a branch of its own: `cincin`, two narrow bands that follow the engine speed (the ring of the expansion chamber), and `serak`, a bent copy without lows (rasp).
  // `letup` is a loop with one pulse per firing, uneven in strength and time: it strikes the ring ("ding") and moves the gate, both only at idle and on a closed throttle.
  knalpot() {
    const c = this.ctx, sr = c.sampleRate, G = (v) => { const g = c.createGain(); g.gain.value = v; return g; }, F = (type, f, q) => { const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.gain.value = 0; return b; };
    this.gate = G(1); this.rongga = F('peaking', 400, 1.3); this.eng.connect(this.gate); this.gate.connect(this.rongga); this.rongga.connect(this.master);
    const n = Math.round(sr / 25), N = 90, buf = c.createBuffer(1, n * N, sr), d = buf.getChannelData(0); let ting = 0; for (let k = 0; k < N; k++) { const q = Math.random(), a = (ting = q < 0.36 && !ting ? 1 : 0) ? 0.1 + 0.15 * Math.random() : q > 0.82 ? 1 : 0.45 + 0.3 * Math.random(), at = Math.floor(k * n + (Math.random() * 0.24) * n); for (let i = 0; i < n * 0.74; i++) d[at + i] = a * Math.min(1, i / 40) * Math.exp(-i / (n * 0.2)) * (1 - i / (n * 0.74)); } // 25 firings a second; a weak one is never followed by another
    this.letup = c.createBufferSource(); this.letup.buffer = buf; this.letup.loop = true; this.goyang = G(0); this.pukul = G(0); this.letup.connect(this.goyang); this.goyang.connect(this.gate.gain); this.letup.connect(this.pukul); this.letup.start();
    this.cincin = [F('bandpass', 700, 7), F('bandpass', 1500, 6)]; this.dering = [G(0), G(0)]; this.cincin.forEach((b, i) => { this.body.connect(b); this.pukul.connect(b); b.connect(this.dering[i]); this.dering[i].connect(this.eng); });
    const sh = c.createWaveShaper(), k = new Float32Array(513), hp = F('highpass', 750, 0.6); for (let i = 0; i < 513; i++) k[i] = Math.tanh(5 * (i / 256 - 1) + 0.5) - Math.tanh(0.5); sh.curve = k; this.serak = G(0); this.body.connect(sh); sh.connect(hp); hp.connect(this.serak); this.serak.connect(this.eng);
    const s2 = c.createWaveShaper(), k2 = new Float32Array(513), b2 = F('bandpass', 720, 0.6); for (let i = 0; i < 513; i++) k2[i] = Math.tanh(3.5 * (i / 256 - 1) + 0.25) - Math.tanh(0.25); s2.curve = k2; this.kasar = G(0); this.body.connect(s2); s2.connect(b2); b2.connect(this.kasar); this.kasar.connect(this.eng); // racing exhaust: a bent copy of the middle tones, raw without much more peak level
    // crackles of the racing exhaust: one short burst of noise, played a few times when the throttle closes at high engine speed
    const m = Math.round(sr * 0.05), pop = (this.pop = c.createBuffer(1, m, sr)), e = pop.getChannelData(0); for (let i = 0; i < m; i++) e[i] = (Math.random() * 2 - 1) * Math.min(1, i / 30) * Math.exp(-i / (m * 0.16)); this.letusan = F('bandpass', 620, 0.6); this.letusan.connect(this.master); this.gas = 0; this.jeda = 0;
  }
  letus(t, keras) { const c = this.ctx, n = 3 + Math.floor(Math.random() * 3); let a = t + 0.07; for (let i = 0; i < n; i++) { const s = c.createBufferSource(), g = c.createGain(); s.buffer = this.pop; s.playbackRate.value = 0.7 + Math.random() * 0.6; g.gain.value = keras * (0.45 + 0.55 * Math.random()) * (1 - i * 0.12); s.connect(g); g.connect(this.letusan); s.start(a); s.onended = () => g.disconnect(); a += 0.05 + Math.random() * 0.13; } }
  // Passing traffic: at most four voices, each with the recorded engine (idle and middle speed), made higher, lower or duller by the kind of vehicle, and the noise of tyres and air. A vehicle keeps its voice; the voice fades out before it goes to another one.
  // pitch: engine speed the recording is played for, [standing, more per m/s]; the recording has one cylinder, so a car with four is played far above its real engine speed. low, high: filter in Hz; mesin, ban: loudness of engine and tyres
  jenisSuara(o) { const J = Sound.LALIN; return o.big ? J.truk : !o.moto ? J.mobil : /ola/.test(o.type) ? J.listrik : J.motor; }
  static LALIN = { motor: { x: [1900, 330], low: 2100, high: 170, mesin: 0.5, ban: 0.55, nada: 1250 }, mobil: { x: [3300, 260], low: 430, high: 45, mesin: 0.42, ban: 1, nada: 850 }, truk: { x: [2500, 170], low: 620, high: 40, mesin: 0.95, ban: 1.25, nada: 560 }, listrik: { x: [2000, 0], low: 500, high: 100, mesin: 0, ban: 0.6, nada: 1250 } };
  lajur(k) {
    const c = this.ctx, F = (type, f, q) => { const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; return b; }, G = () => { const g = c.createGain(); g.gain.value = 0; return g; }; if (!this.lalin) { this.lalin = c.createGain(); this.lalin.gain.value = 0.66; this.lalin.connect(this.master); const b = (this.desis = c.createBuffer(1, c.sampleRate * 3, c.sampleRate)), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const low = F('lowpass', 800, 0.5), high = F('highpass', 60, 0.5), g = G(), pan = c.createStereoPanner(), nada = F('bandpass', 900, 0.45), ban = G(), s = c.createBufferSource(); low.connect(high); high.connect(g); g.connect(pan); s.buffer = this.desis; s.loop = true; s.connect(nada); nada.connect(ban); ban.connect(pan); pan.connect(this.lalin); s.start(0, k * 0.7);
    const L = [this.meta.loops[0], this.meta.loops[2]].map((l) => { const s = c.createBufferSource(), a = G(), t0 = l.at / this.meta.rate, len = l.n / this.meta.rate; s.buffer = this.buf; s.loop = true; s.loopStart = t0; s.loopEnd = t0 + len; s.connect(a); a.connect(low); s.start(0, t0 + ((k * 0.37 + 0.29) % 1) * len); return { s, a, rpm: l.rpm }; }); return { o: null, sisa: 0, d: 0, away: 0, low, high, g, pan, nada, ban, L };
  }
  bersuara(o) { const V = this.jalur; if (V) for (const v of V) if (v.o === o && !v.sisa) return true; return false; }
  // list: { o: the vehicle (its v, moto, big, type), dist, pan -1..1 }, the nearest first, four at most; called every frame after update()
  lewat(list) {
    if (!this.loops || (!this.jalur && !list.length)) return; const V = (this.jalur ||= [0, 1, 2, 3].map((k) => this.lajur(k))), t = this.ctx.currentTime, dt = Math.max(0.001, this.dt || 0.016), hujan = this.hujan || 0;
    for (const v of V) { if (!v.o) continue; let q = null; for (const e of list) if (e.o === v.o) q = e; if (!q && !v.sisa) { v.sisa = 0.45; v.g.gain.setTargetAtTime(0, t, 0.09); v.ban.gain.setTargetAtTime(0, t, 0.09); } else if (v.sisa && (v.sisa -= dt) <= 0) { v.sisa = 0; v.o = null; } } // fading out takes 0.45 s, then the voice is free
    for (const e of list) {
      let v = null, baru = false; for (const q of V) if (q.o === e.o) v = q; if (v?.sisa) continue; if (!v) { for (const q of V) if (!q.o) { v = q; break; } if (!v) continue; baru = true; v.o = e.o; v.away = 0; v.d = e.dist; }
      const o = e.o, J = this.jenisSuara(o), sp = Math.abs(o.v || 0), kc = Math.min(1, sp / 14), set = (p, x, k) => { if (baru) { p.cancelScheduledValues(t); p.setValueAtTime(x, t); } else p.setTargetAtTime(x, t, k); };
      const laju = (e.dist - v.d) / dt; v.d = e.dist; if (Math.abs(laju) < 90) v.away += (Math.max(-45, Math.min(45, laju)) - v.away) * Math.min(1, dt * 14); const geser = 343 / (343 + v.away), near = 1 / (1 + (e.dist / 10) ** 1.5) * Math.max(0, 1 - e.dist / 85), x = Math.max(900, (J.x[0] + J.x[1] * sp) * (0.94 + 0.12 * ((o.k ?? 1) % 0.1) * 10)) * geser, u = Math.max(0, Math.min(1, (x - 2000) / 1200));
      set(v.L[0].s.playbackRate, x / v.L[0].rpm, 0.03); set(v.L[1].s.playbackRate, x / v.L[1].rpm, 0.03); set(v.L[0].a.gain, Math.sqrt(1 - u), 0.05); set(v.L[1].a.gain, Math.sqrt(u), 0.05); set(v.high.frequency, J.high, 0.1); set(v.low.frequency, J.low * (0.45 + 0.75 * near + 0.25 * kc), 0.06); set(v.nada.frequency, J.nada * (0.55 + 0.7 * near) * geser * (1 + 0.35 * hujan), 0.06); set(v.pan.pan, e.pan, 0.06);
      v.g.gain.setTargetAtTime(J.mesin * near * (0.4 + 0.6 * kc), t, baru ? 0.15 : 0.05); v.ban.gain.setTargetAtTime(J.ban * 0.2 * near * kc ** 1.5 * (1 + 0.6 * hujan), t, baru ? 0.15 : 0.05);
    }
  }
  // Engine of one opponent: two recordings (middle and high engine speed), muffled and quieter with distance, placed left or right.
  voice(k) {
    if (this.voices[k]) return this.voices[k]; const c = this.ctx, low = c.createBiquadFilter(), g = c.createGain(), pan = c.createStereoPanner(); low.type = 'lowpass'; low.Q.value = 0.4; low.frequency.value = 800; g.gain.value = 0; low.connect(g); g.connect(pan); pan.connect(this.rGain);
    const L = [this.meta.loops[0], this.meta.loops[2], this.meta.loops[5]].map((l) => { const s = c.createBufferSource(), a = c.createGain(), t0 = l.at / this.meta.rate, len = l.n / this.meta.rate; s.buffer = this.buf; s.loop = true; s.loopStart = t0; s.loopEnd = t0 + len; a.gain.value = 0; s.connect(a); a.connect(low); s.start(0, t0 + ((k * 0.37 + 0.13) % 1) * len); return { s, a, rpm: l.rpm }; }); return (this.voices[k] = { low, g, pan, L });
  }
  // list: { dist, pan -1..1, away: speed at which it moves away (m/s), rpm, thr 0..1, dip, pitch }; an empty list silences them
  rivals(list) {
    if (!this.rGain) return; const t = this.ctx.currentTime; this.rGain.gain.setTargetAtTime(list.length ? 1 : 0, t, 0.08); if (!list.length) return;
    list.forEach((o, k) => { const v = this.voice(k), x = Math.max(1500, o.rpm) * o.pitch * (343 / (343 + Math.max(-60, Math.min(60, o.away)))), u = Math.max(0, Math.min(1, (x - 4700) / 2700)), idle = 1 - Math.max(0, Math.min(1, (x - 2100) / 1100)), near = 1 / (1 + (o.dist / 14) ** 1.5) * Math.max(0, 1 - o.dist / 220);
      v.L.forEach((l, i) => { l.s.playbackRate.setTargetAtTime(x / l.rpm, t, 0.03); l.a.gain.setTargetAtTime(i === 0 ? Math.sqrt(idle) : Math.sqrt((i === 2 ? u : 1 - u) * (1 - idle)), t, 0.04); }); v.g.gain.setTargetAtTime(1.7 * near * (0.35 + 0.65 * o.thr) * o.dip, t, 0.05); v.low.frequency.setTargetAtTime(700 + 3600 / (1 + o.dist / 25) + o.thr * 500, t, 0.06); v.pan.pan.setTargetAtTime(o.pan, t, 0.06); });
    for (let k = list.length; k < this.voices.length; k++) this.voices[k].g.gain.setTargetAtTime(0, t, 0.05);
  }
  update(dt, bike, spec, env, paused) {
    super.update(dt, bike, spec, env, paused); this.dt = dt; this.hujan = env.cur.rain; if (!this.ctx) return; if (bike.mati && !paused) for (const q of [this.eGain, this.whineGain, this.mechGain]) q?.gain.setTargetAtTime(0, this.ctx.currentTime, 0.08); /* bike.mati: the engine is off (the rider walks) */ this.place.update(this.ctx, this.master, env, bike.speed, paused || !this.volume); if (this.place.b.serangga?.buf && !paused) { const q = this.crGain.gain, t = this.ctx.currentTime; q.cancelScheduledValues(t); q.setTargetAtTime(0, t, 1); } /* recorded insects take the place of the synthesized cricket */ if (!this.loops) return; const t = this.ctx.currentTime; this.gantiSet(spec.tak === 2 ? 'duatak' : bike.racing ? 'balap' : '', t); const set = this.pakai, S = set === 'duatak' ? spec.rekam || spec : spec; /* S: the sound keys of the bike */ if (paused) { this.eng.gain.setTargetAtTime(0, t, 0.08); return; }
    const v = Math.abs(bike.speed), gust = 1 + 0.18 * Math.sin(t * 1.1) + 0.12 * Math.sin(t * 2.7 + 1), wf = 130 + v * 7; this.wind.frequency.cancelScheduledValues(t); this.wind.frequency.setTargetAtTime(wf, t, 0.2); this.wind2.frequency.setTargetAtTime(wf * 1.3, t, 0.2); this.windGain.gain.cancelScheduledValues(t); this.windGain.gain.setTargetAtTime(Math.min(0.3, v * v * 0.00024) * gust, t, 0.2);
    this.rainGain.gain.cancelScheduledValues(t); this.rainGain.gain.setTargetAtTime(env.cur.rain * 0.06 * (1 + 0.15 * Math.sin(t * 0.37) + 0.1 * Math.sin(t * 0.91 + 2)), t, 0.6); // soft patter that stays behind the engine
   
    const w = t * 6.28, rough = 1 + (Math.sin(t * 1.3) + Math.sin(t * 3.1)) * 0.0015, x = Math.max(900, bike.rpm * (S.pitch || 1) * rough), L = this.loops; let i = 0; while (i < L.length - 2 && L[i + 1].rpm < x) i++;
    let u = Math.max(0, Math.min(1, Math.log(x / L[i].rpm) / Math.log(L[i + 1].rpm / L[i].rpm))); if (!i) u = Math.max(0, Math.min(1, (x - 2000) / 1200)); // no recording between idle and 4000: a short change, so that neither one is stretched far
    const even = 1 / Math.sqrt((1 - u) ** 2 + u ** 2 + 2 * (i ? 0.75 : 0) * u * (1 - u)); // the loops run in phase, so this keeps the loudness level between them
    if (!set) L.forEach((l, k) => { l.g.gain.setTargetAtTime((k === i ? 1 - u : k === i + 1 ? u : 0) * even, t, 0.025); l.s.playbackRate.setTargetAtTime(x / l.rpm, t, 0.025); });
    else if (set === 'balap') this.main(this.kumpul.balap.L.tutup, x, 1, t, 2000, 3200, 0.85);
    else { const K = this.kumpul.duatak.L, q = Math.max(0, Math.min(1, (bike.throttle - 0.08) / 0.5)) * Math.max(0, Math.min(1, (x - 6000) / 1500)), n = 1 / Math.sqrt((1 - q) ** 2 + q ** 2 + 0.6 * q * (1 - q)); this.main(K.tutup, x, (1 - q) * n, t, 2200, 2900, 0.45); this.main(K.gas, x, q * n, t, 0, 0, 0.45); } // q: from the closed throttle to the open one; below 6000 (100 firings a second) there are only recordings of the closed one
    this.on0 ||= t; const dua = spec.tak === 2 && !set ? 1 : 0, rac = bike.racing ? 1 : 0, calm0 = S.calm || 0, calm = calm0 * (rac ? 0.4 : 1), tone = (S.tone || 1) * (1 + 0.8 * rac); this.thin.frequency.setTargetAtTime(set === 'balap' ? Math.max(80, S.thin || 0) : S.thin || 30, t, 0.1); this.body.gain.setTargetAtTime((S.body ?? 3) + rac * 1.5 * calm0, t, 0.1); this.soft.gain.setTargetAtTime(calm * 0.75 * (1 - 0.25 * dua), t, 0.1); this.hard.gain.setTargetAtTime((1 - calm) * (1 - 0.25 * dua), t, 0.1); this.kasar.gain.setTargetAtTime(rac * (0.3 - 0.15 * calm0) * (set === 'balap' ? 1.3 + 0.3 * bike.throttle : 1 - 0.4 * bike.throttle) * (spec.tak === 2 ? 0.5 : 1), t, 0.1); this.rongga.gain.setTargetAtTime(rac * 5, t, 0.1); const thr = bike.throttle, dip = bike.shiftT > 0 ? 0.4 : 1; this.eng.gain.setTargetAtTime(bike.mati ? 0 : (0.42 + 0.75 * thr) * dip * (S.vol || 1) * (1 + rac * ((set ? (set === 'balap' ? 0.02 : 0) : 0.12 - 0.24 * (1 - calm0) ** 3) - 0.8 * calm0 * (1 - calm0))), t, t - this.on0 < 0.8 ? 0.3 : 0.04); this.low.frequency.setTargetAtTime((1000 + bike.rpm * 0.13 + thr * 1900) * tone, t, 0.05);
    // rac above: one recipe for every bike; calm0 in it only brings loud and quiet engines to about the same gain in loudness
    { const p = Math.max(0, Math.min(1, (bike.rpm - 4200) / 2600)), tutup = dua * Math.max(0, 1 - thr * 4), f = (480 + bike.rpm * 0.09) * (spec.cincin || 1); this.letup.playbackRate.setTargetAtTime(x / 3000, t, 0.025); this.cincin[0].frequency.setTargetAtTime(f, t, 0.04); this.cincin[1].frequency.setTargetAtTime(f * 2.15, t, 0.04); // p: the power band
      this.dering[0].gain.setTargetAtTime(dua * (1 + 0.3 * rac) * (2.2 + 1.4 * p * thr), t, 0.05); this.dering[1].gain.setTargetAtTime(dua * (0.4 + 0.12 * p * thr), t, 0.05); this.serak.gain.setTargetAtTime(dua * (0.03 + 0.025 * thr), t, 0.05); this.pukul.gain.setTargetAtTime(tutup * (4.6 - 1.2 * rac) * Math.min(1, (1700 / Math.max(900, bike.rpm)) ** 0.75), t, 0.06); this.goyang.gain.setTargetAtTime(tutup * 2.6, t, 0.06); this.gate.gain.setTargetAtTime(1 - 0.78 * tutup, t, 0.06); }
    this.gas = Math.max(thr, this.gas - dt * 1.2); this.jeda -= dt; if (thr < 0.12 && this.gas > 0.45) { this.gas = 0; if (rac && !bike.mati && bike.rpm > 5000 && this.jeda <= 0) { this.jeda = 1.5; this.letus(t, 0.5); } } // the throttle was just closed.
  }
}

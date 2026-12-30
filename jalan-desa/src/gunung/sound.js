// Engine sound from recordings: loops at eight engine speeds, crossfaded and pitched to the current one.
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
    this.low.connect(this.thin); this.thin.connect(this.body); this.body.connect(this.hard); this.body.connect(this.even); this.even.connect(this.soft); this.hard.connect(this.eng); this.soft.connect(this.eng); this.rainTop = ctx.createBiquadFilter(); this.rainTop.type = 'lowpass'; this.rainTop.frequency.value = 2400; this.rainTop.Q.value = 0.3; this.rainF.frequency.value = 300; this.rainF.disconnect(); this.rainF.connect(this.rainTop); this.rainTop.connect(this.rainGain); this.eng.connect(this.master);
    this.loops = meta.loops.map((l) => { const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = buf; s.loop = true; s.loopStart = l.at / meta.rate; s.loopEnd = (l.at + l.n) / meta.rate; g.gain.value = 0; s.playbackRate.value = 1575 / l.rpm; s.connect(g); g.connect(this.low); s.start(0, s.loopStart); return { s, g, rpm: l.rpm }; });
    this.buf = buf; this.meta = meta; this.voices = []; this.rGain = ctx.createGain(); this.rGain.gain.value = 0; const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -20; lim.ratio.value = 6; lim.attack.value = 0.004; lim.release.value = 0.2; this.rGain.connect(lim); lim.connect(this.master); // engines of the opponents
    // wind: a low rumble. The band of the base class reached into the high tones and sounded like rain.
    this.wind.type = 'lowpass'; this.wind.Q.value = 0.3; this.wind2 = ctx.createBiquadFilter(); this.wind2.type = 'lowpass'; this.wind2.Q.value = 0.3; this.wind.disconnect(); this.wind.connect(this.wind2); this.wind2.connect(this.windGain);
    this.eGain.disconnect(); this.whineGain.disconnect(); this.mechGain.disconnect();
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
    super.update(dt, bike, spec, env, paused); if (!this.ctx) return; if (bike.mati && !paused) for (const q of [this.eGain, this.whineGain, this.mechGain]) q?.gain.setTargetAtTime(0, this.ctx.currentTime, 0.08); /* bike.mati: the engine is off (the rider walks) */ this.place.update(this.ctx, this.master, env, bike.speed, paused || !this.volume); if (this.place.b.serangga?.buf && !paused) { const q = this.crGain.gain, t = this.ctx.currentTime; q.cancelScheduledValues(t); q.setTargetAtTime(0, t, 1); } /* recorded insects take the place of the synthesized cricket */ if (!this.loops) return; const t = this.ctx.currentTime; if (paused) { this.eng.gain.setTargetAtTime(0, t, 0.08); return; }
    const v = Math.abs(bike.speed), gust = 1 + 0.18 * Math.sin(t * 1.1) + 0.12 * Math.sin(t * 2.7 + 1), wf = 130 + v * 7; this.wind.frequency.cancelScheduledValues(t); this.wind.frequency.setTargetAtTime(wf, t, 0.2); this.wind2.frequency.setTargetAtTime(wf * 1.3, t, 0.2); this.windGain.gain.cancelScheduledValues(t); this.windGain.gain.setTargetAtTime(Math.min(0.3, v * v * 0.00024) * gust, t, 0.2);
    this.rainGain.gain.cancelScheduledValues(t); this.rainGain.gain.setTargetAtTime(env.cur.rain * 0.06 * (1 + 0.15 * Math.sin(t * 0.37) + 0.1 * Math.sin(t * 0.91 + 2)), t, 0.6); // soft patter that stays behind the engine
   
    const w = t * 6.28, rough = 1 + (Math.sin(t * 1.3) + Math.sin(t * 3.1)) * 0.0015, x = Math.max(900, bike.rpm * (spec.pitch || 1) * rough), L = this.loops; let i = 0; while (i < L.length - 2 && L[i + 1].rpm < x) i++;
    let u = Math.max(0, Math.min(1, Math.log(x / L[i].rpm) / Math.log(L[i + 1].rpm / L[i].rpm))); if (!i) u = Math.max(0, Math.min(1, (x - 2000) / 1200)); // no recording between idle and 4000: a short change, so that neither one is stretched far
    const even = 1 / Math.sqrt((1 - u) ** 2 + u ** 2 + 2 * (i ? 0.75 : 0) * u * (1 - u)); // the loops run in phase, so this keeps the loudness level between them
    L.forEach((l, k) => { l.g.gain.setTargetAtTime((k === i ? 1 - u : k === i + 1 ? u : 0) * even, t, 0.025); l.s.playbackRate.setTargetAtTime(x / l.rpm, t, 0.025); });
    this.on0 ||= t; const calm = spec.calm || 0, tone = spec.tone || 1; this.thin.frequency.setTargetAtTime(spec.thin || 30, t, 0.1); this.body.gain.setTargetAtTime(spec.body ?? 3, t, 0.1); this.soft.gain.setTargetAtTime(calm * 0.75, t, 0.1); this.hard.gain.setTargetAtTime(1 - calm, t, 0.1); const thr = bike.throttle, dip = bike.shiftT > 0 ? 0.4 : 1; this.eng.gain.setTargetAtTime(bike.mati ? 0 : (0.42 + 0.75 * thr) * dip * (spec.vol || 1), t, t - this.on0 < 0.8 ? 0.3 : 0.04); this.low.frequency.setTargetAtTime((1000 + bike.rpm * 0.13 + thr * 1900) * tone, t, 0.05);
  }
}

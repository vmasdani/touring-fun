// Synthesized engine, wind, rain, crickets and horn (WebAudio, no files).
export class AudioSys {
  constructor() { this.ctx = null; this.volume = 0.6; }
  start() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const ctx = (this.ctx = new (window.AudioContext || window.webkitAudioContext)());
    this.master = ctx.createGain(); this.master.gain.value = this.volume; this.master.connect(ctx.destination);
    // engine: two oscillators + noise -> lowpass -> AM (firing pulses)
    this.eGain = ctx.createGain(); this.eGain.gain.value = 0;
    this.eFilter = ctx.createBiquadFilter(); this.eFilter.type = 'lowpass'; this.eFilter.frequency.value = 600; this.eFilter.Q.value = 2;
    this.am = ctx.createGain(); this.am.gain.value = 0.6;
    this.o1 = ctx.createOscillator(); this.o1.type = 'sawtooth';
    this.o2 = ctx.createOscillator(); this.o2.type = 'square';
    const g2 = ctx.createGain(); g2.gain.value = 0.35;
    this.o1.connect(this.eFilter); this.o2.connect(g2); g2.connect(this.eFilter);
    this.lfo = ctx.createOscillator(); this.lfo.type = 'square';
    this.lfoGain = ctx.createGain(); this.lfoGain.gain.value = 0.4;
    this.lfo.connect(this.lfoGain); this.lfoGain.connect(this.am.gain);
    this.eFilter.connect(this.am); this.am.connect(this.eGain); this.eGain.connect(this.master);
    // CVT whine
    this.whine = ctx.createOscillator(); this.whine.type = 'triangle';
    this.whineGain = ctx.createGain(); this.whineGain.gain.value = 0;
    this.whine.connect(this.whineGain); this.whineGain.connect(this.master);
    // noise buffer
    const nb = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const d = nb.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const noise = () => { const s = ctx.createBufferSource(); s.buffer = nb; s.loop = true; s.start(); return s; };
    // wind
    this.wind = ctx.createBiquadFilter(); this.wind.type = 'bandpass'; this.wind.frequency.value = 500; this.wind.Q.value = 0.5;
    this.windGain = ctx.createGain(); this.windGain.gain.value = 0;
    noise().connect(this.wind); this.wind.connect(this.windGain); this.windGain.connect(this.master);
    // engine mechanical noise
    this.mech = ctx.createBiquadFilter(); this.mech.type = 'bandpass'; this.mech.frequency.value = 1800; this.mech.Q.value = 1.2;
    this.mechGain = ctx.createGain(); this.mechGain.gain.value = 0;
    noise().connect(this.mech); this.mech.connect(this.mechGain); this.mechGain.connect(this.am);
    // rain
    this.rainF = ctx.createBiquadFilter(); this.rainF.type = 'highpass'; this.rainF.frequency.value = 1200;
    this.rainGain = ctx.createGain(); this.rainGain.gain.value = 0;
    noise().connect(this.rainF); this.rainF.connect(this.rainGain); this.rainGain.connect(this.master);
    // crickets (night)
    this.cr = ctx.createOscillator(); this.cr.frequency.value = 4400; this.cr.type = 'sine';
    this.crAm = ctx.createGain(); this.crAm.gain.value = 0;
    this.crLfo = ctx.createOscillator(); this.crLfo.frequency.value = 28; this.crLfo.type = 'square';
    this.crLfoG = ctx.createGain(); this.crLfoG.gain.value = 0.5;
    this.crLfo.connect(this.crLfoG); this.crLfoG.connect(this.crAm.gain);
    this.crGain = ctx.createGain(); this.crGain.gain.value = 0;
    this.cr.connect(this.crAm); this.crAm.connect(this.crGain); this.crGain.connect(this.master);
    [this.o1, this.o2, this.lfo, this.whine, this.cr, this.crLfo].forEach((o) => o.start());
  }
  setVolume(v) { this.volume = v; if (this.master) this.master.gain.value = v; }
  update(dt, bike, spec, env, paused) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime, k = 0.06;
    if (paused) {
      this.eGain.gain.setTargetAtTime(0, t, 0.1); this.windGain.gain.setTargetAtTime(0, t, 0.1);
      this.whineGain.gain.setTargetAtTime(0, t, 0.1); this.rainGain.gain.setTargetAtTime(0, t, 0.2); this.crGain.gain.setTargetAtTime(0, t, 0.2);
      return;
    }
    const rpm = bike.rpm, thr = bike.throttle, v = Math.abs(bike.speed);
    const fire = rpm / 60; // rev/s
    const dip = bike.shiftT > 0 ? 0.35 : 1;
    if (spec.cvt) {
      this.o1.frequency.setTargetAtTime(fire * 0.5, t, k);
      this.o2.frequency.setTargetAtTime(fire, t, k);
      this.lfo.frequency.setTargetAtTime(fire * 0.5, t, k);
      this.lfoGain.gain.setTargetAtTime(0.15, t, 0.1);
      this.eFilter.frequency.setTargetAtTime(260 + rpm * 0.07 + thr * 200, t, k);
      this.whine.frequency.setTargetAtTime(500 + rpm * 0.12, t, k);
      this.whineGain.gain.setTargetAtTime(0.008 + thr * 0.012, t, 0.1);
      this.eGain.gain.setTargetAtTime(0.12 + thr * 0.12, t, 0.08);
      this.mechGain.gain.setTargetAtTime(0.02, t, 0.1);
    } else {
      this.o1.frequency.setTargetAtTime(fire * 0.5, t, k * 0.5);
      this.o2.frequency.setTargetAtTime(fire, t, k * 0.5);
      this.lfo.frequency.setTargetAtTime(fire * 0.5, t, k * 0.5);
      this.lfoGain.gain.setTargetAtTime(0.45, t, 0.1);
      this.eFilter.frequency.setTargetAtTime(320 + rpm * 0.12 + thr * 500, t, k);
      this.whineGain.gain.setTargetAtTime(0, t, 0.1);
      this.eGain.gain.setTargetAtTime((0.11 + thr * 0.17) * dip, t, 0.03);
      this.mechGain.gain.setTargetAtTime(0.04 + thr * 0.05, t, 0.1);
    }
    this.windGain.gain.setTargetAtTime(Math.min(0.35, v * v * 0.00045), t, 0.2);
    this.wind.frequency.setTargetAtTime(300 + v * 25, t, 0.2);
    this.rainGain.gain.setTargetAtTime(env.cur.rain * 0.12, t, 0.5);
    this.crGain.gain.setTargetAtTime(env.night * (1 - env.cur.rain) * 0.012, t, 1);
    void dt;
  }
  horn() {
    if (!this.ctx) return;
    const ctx = this.ctx, t = ctx.currentTime;
    for (const [st, dur] of [[0, 0.13], [0.2, 0.16]]) {
      const g = ctx.createGain(); g.gain.value = 0; g.connect(this.master);
      for (const f of [415, 520]) {
        const o = ctx.createOscillator(); o.type = 'square'; o.frequency.value = f;
        o.connect(g); o.start(t + st); o.stop(t + st + dur + 0.05);
      }
      g.gain.setValueAtTime(0, t + st);
      g.gain.linearRampToValueAtTime(0.09, t + st + 0.01);
      g.gain.setValueAtTime(0.09, t + st + dur);
      g.gain.linearRampToValueAtTime(0, t + st + dur + 0.03);
    }
  }
  tick(hi) { // relay of the turn signal: very soft
    if (!this.ctx) return; const ctx = this.ctx, t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'square'; o.frequency.value = hi ? 1900 : 1500; o.connect(g); g.connect(this.master); g.gain.setValueAtTime(0.012, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.03); o.start(t); o.stop(t + 0.04);
  }
  chime() {
    if (!this.ctx) return;
    const ctx = this.ctx, t = ctx.currentTime;
    [880, 1320].forEach((f, i) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.value = f; o.type = 'sine'; o.connect(g); g.connect(this.master);
      g.gain.setValueAtTime(0.0001, t + i * 0.12); g.gain.exponentialRampToValueAtTime(0.08, t + i * 0.12 + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + i * 0.12 + 0.6);
      o.start(t + i * 0.12); o.stop(t + i * 0.12 + 0.7);
    });
  }
}

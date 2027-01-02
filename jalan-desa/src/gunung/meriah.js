// The lively side of the career mode: what moves and rings when something was earned, paid, filled, finished or found. Nothing here decides anything: no pay, no rule, and nothing is random. In casual mode, and with the setting `mati`, this file does nothing at all.
// The modules of the career call it at their events: catat() for every booking (from karier.ubah), kerja() a job done, beres() a random event ended well, motor() a bike bought, isi() a gauge that fills, cap() a place found, warta() news of the travel book, runtun() and putus() the streak. main.js calls hud() for every picture, which compares one number.
// The setting `efek` (start menu, Grafik, shown in career mode only): penuh, hemat (numbers that roll and sounds; no stamps, cards, glints, banners or vibration), mati (as the game was before this file). Everything that moves is a CSS animation of transform and opacity; only the roll of the wallet uses requestAnimationFrame, for its 0.7 s.
// Career save: `runtun`, the number of jobs done in a row without a fall, a late delivery or a job given up. It is only shown.
import { ikon, tambahIkon, rupiah } from './karier.js';
import { jenis, siluet, namai } from './siluet.js';
import { tulis, simpul, atribut } from './bahasa.js';
const $ = (id) => document.getElementById(id), buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; }, lagi = (e, c) => { e.classList.remove(c); void e.offsetWidth; e.classList.add(c); };
const KECIL = 5e4 /* rupiah: below it a coin, from it on the cash register */, KUMPUL = 600 /* ms that the first booking waits for others, with its sum shown under the wallet */, LAGI = 450 /* ms that the sum of a roll that goes on stays before it flies in too */, GULIR = 700 /* ms of a roll */, SATU = 2000 /* ms in which bookings of one direction share a roll and a sound */, JEDA = 600 /* ms between two rings */, BARIS = 130 /* ms between two lines of the tally */;
const HENING = new Set(['bensin', 'cas', 'baterai', 'makan', 'beli']); // spending that has a sound of its own: the gauge that fills, the fanfare of a new bike
HENING.add('bengkel'); // a part fitted has its own sound, mod()
const LEVEL = ['penuh', 'hemat', 'mati'], TANGGA = [0, 4, 7, 12, 16, 19]; // semitones of the rising ticks
tambahIkon({ bintang: '<path fill="currentColor" stroke="none" d="M12 2l3 6.700 7.200.800-5.400 4.900 1.500 7.100L12 17.900 5.700 21.500l1.500-7.100L1.800 9.500 9 8.700z"/>', api: '<path fill="currentColor" stroke="none" d="M13 1.500c.5 4-4.500 6-5.500 10.200-.9-.7-1.400-1.700-1.400-3C3.700 11 3 13.200 3 15a9 7.700 0 0 0 18 0c0-5-5.500-7.500-8-13.500zM12 20.500c-2.200 0-3.700-1.400-3.700-3.300 0-2.400 2.500-3.200 3.500-5.700 2 1.500 3.900 3.300 3.900 5.700 0 1.900-1.500 3.300-3.700 3.300z"/>' });

// ---------- sounds ---------- All recorded pieces lie one after the other in assets/sound/meriah.wav (built by tools/suara_meriah.py; sources in CREDITS.md): [start, length in seconds, loudness]. Until the file is there, or without it, the synthesized ones below play
export const REKAM = { kas: [0, 0.7, 0.095], koin: [0.71, 0.22, 0.1], tuk: [0.94, 0.18, 0.1], cap: [1.13, 0.36, 0.085], naik: [1.5, 0.1, 0.07], ding: [1.609, 0.65, 0.055], motor: [2.269, 0.8, 0.065], gelar: [3.079, 1, 0.065], putus: [4.09, 0.42, 0.045] };
const CINCIN = new Set(['kas', 'ding', 'motor', 'gelar']); // what rings: never two at once
// c: the context, t: when, out: where to; nada: [semitones from the piece as it is, seconds later, share of the loudness], for a piece that is played as several notes
const nada = (c, out, t, f, a, len, type = 'sine', f1 = f) => { const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f1 !== f) o.frequency.exponentialRampToValueAtTime(f1, t + len * 0.7); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(a, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + len); o.connect(g); g.connect(out); o.start(t); o.stop(t + len + 0.02); };
const desis = (c, out, t, type, f, q, a, len) => { if (desis.c !== c) { desis.c = c; const b = (desis.b = c.createBuffer(1, Math.round(c.sampleRate * 0.2), c.sampleRate)), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = desis.b; b.type = type; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(a, t); g.gain.exponentialRampToValueAtTime(0.0001, t + len); s.connect(b); b.connect(g); g.connect(out); s.start(t); s.stop(t + len + 0.02); };
export const TIRUAN = {
  koin: (c, o, t) => { nada(c, o, t, 1976, 0.03, 0.09); nada(c, o, t + 0.05, 2637, 0.035, 0.2); },
  kas: (c, o, t) => { desis(c, o, t, 'bandpass', 2600, 1.2, 0.05, 0.035); desis(c, o, t + 0.06, 'bandpass', 1700, 1, 0.05, 0.04); for (const [f, a, l] of [[2093, 0.022, 0.5], [2637, 0.022, 0.55], [3143, 0.016, 0.45], [4699, 0.01, 0.3]]) nada(c, o, t + 0.11, f, a, l); },
  tuk: (c, o, t) => { nada(c, o, t, 170, 0.07, 0.13, 'sine', 80); desis(c, o, t, 'lowpass', 420, 0.5, 0.04, 0.05); },
  cap: (c, o, t) => { nada(c, o, t, 125, 0.065, 0.15, 'sine', 55); desis(c, o, t, 'bandpass', 900, 0.7, 0.045, 0.06); },
  naik: (c, o, t, p) => { nada(c, o, t, 784 * p, 0.032, 0.09, 'triangle'); },
  ding: (c, o, t) => { nada(c, o, t, 1568, 0.035, 0.6); nada(c, o, t, 3136, 0.012, 0.35); },
  motor: (c, o, t) => { for (const [i, f, l] of [[0, 523, 0.16], [1, 659, 0.16], [2, 784, 0.55]]) { nada(c, o, t + i * 0.13, f, 0.042, l, 'triangle'); nada(c, o, t + i * 0.13, f * 2, 0.014, l); } },
  gelar: (c, o, t) => { for (const [i, f] of [523, 659, 784, 1047].entries()) nada(c, o, t + i * 0.018, f, 0.024, 1, 'triangle'); },
  putus: (c, o, t) => { nada(c, o, t, 208, 0.06, 0.38, 'triangle', 147); desis(c, o, t, 'bandpass', 2400, 1.5, 0.02, 0.03); },
};

export class Meriah {
  // g: what main.js lends: store, audio, opt (mute), karier, BIKES
  constructor(g) {
    this.g = g; this.k = g.karier; this.k.meriah = this; this.tingkat = this.awal(); this.gul = this.antri = null; this.tahanT = 0; this.bunyiU = null; /* the last sound of money: { t, arah, besar } */ this.cincinT = -1e9; this.cincinA = false; this.jam = new Set(); this.nT = -1; this.retak = 0; this.raf = 0; this.rekam = null; this.minta = false;
    const b = this.k.g.bunyi; this.k.g.bunyi = () => { if (this.hidup && this.gul?.fase === 'tunggu' && performance.now() - this.gul.t0 < 60) return; b(); }; // the plain chime of an event that has just booked money: the money has its own sound
  }
  awal() { const v = this.g.store.get('efek', null); return LEVEL.includes(v) ? v : matchMedia('(prefers-reduced-motion: reduce)').matches ? 'hemat' : 'penuh'; }
  atur(v) { if (!LEVEL.includes(v)) return; this.tingkat = v; this.g.store.set('efek', v); if (v !== 'penuh') this.bersih(); this.lampu(); this.nT = -1; }
  lampu() { for (const q of $('efek').children) q.setAttribute('aria-pressed', q.value === this.tingkat); }
  get hidup() { return this.k.on && !!this.k.s && this.tingkat !== 'mati'; } get penuh() { return this.hidup && this.tingkat === 'penuh'; }
  get terlihat() { const b = document.body.classList; return b.contains('playing') && !b.contains('foto'); } // the HUD is on the screen
  nanti(f, ms, selalu) { const s = this.k.s, j = setTimeout(() => { this.jam.delete(j); if (selalu || (this.hidup && this.k.s === s)) f(); }, ms); this.jam.add(j); } // not when the career was left or wiped meanwhile; selalu: what clears away
  bersih() { for (const j of this.jam) clearTimeout(j); this.jam.clear(); cancelAnimationFrame(this.raf); this.raf = 0; this.gul = this.antri = null; this.tahanT = 0; this.cincinA = false; $('mrK')?.replaceChildren(); $('mrG')?.replaceChildren(); $('kNaik').replaceChildren(); this.retak = 0; this.k.tampil = ''; for (const e of document.querySelectorAll('.kW')) e.classList.remove('untung', 'rugi', 'gulir'); this.tulisU(this.k.s?.uang || 0); }

  // ---------- sounds ---------- bunyi() asks for one: nothing when muted, before the first gesture (main.js starts the sound then) or while the browser holds it
  muat() { const a = this.g.audio; if (this.minta || !a.ctx || this.g.opt.mute) return; this.minta = true; fetch('assets/sound/meriah.wav').then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(r.status))).then((b) => a.ctx.decodeAudioData(b)).then((b) => { this.rekam = b; }).catch(() => {}); } // once, at the first ride in career mode, so that the service worker has it for a ride without a network
  bunyi(n, i = 0) {
    if (!this.hidup) return; const now = performance.now(); if (CINCIN.has(n)) { const sisa = this.cincinT + JEDA - now; if (sisa > 0) { if (this.cincinA) return; this.cincinA = true; return this.nanti(() => { this.cincinA = false; this.cincinT = -1e9; this.bunyi(n, i); }, sisa); } this.cincinT = now; } // a second ring waits for the first, a third is dropped
    const a = this.g.audio, c = a.ctx; if (this.g.opt.mute || !c || c.state !== 'running') return; this.main(n, i, c, a.master);
  }
  main(n, i, c, out, rekam = this.rekam) { const p = 2 ** ((TANGGA[i] ?? 24) / 12), R = rekam && REKAM[n], t = c.currentTime + 0.005; if (!R) return TIRUAN[n](c, out, t, p); for (const [s, d, k] of R[3] || [[0, 0, 1]]) { const q = c.createBufferSource(), g = c.createGain(); q.buffer = rekam; q.playbackRate.value = p * 2 ** (s / 12); g.gain.value = R[2] * k; q.connect(g); g.connect(out); q.start(t + d, R[0], R[1]); q.onended = () => g.disconnect(); } }
  getar(ms) { if (this.penuh && navigator.vibrate && navigator.userActivation?.hasBeenActive !== false) try { navigator.vibrate(ms); } catch { /* not allowed here */ } }

  // ---------- money ---------- gul: the roll { dari, ke: rupiah shown at its start and its end, n: the sum of its bookings, t0: of the first booking, t1: start of the movement, fase }; antri: the sum of bookings that wait for it, the other way round. The balance itself is booked at once; only the number on the screen follows
  get nilai() { const u = this.k.s?.uang || 0, G = this.gul; if (!G || G.s !== this.k.s || !this.hidup) return u; if (G.fase === 'tunggu') return G.dari; const x = Math.min(1, (performance.now() - G.t1) / GULIR); return x >= 1 ? G.ke : Math.round((G.ke + (G.dari - G.ke) * (1 - x) ** 3) / 100) * 100; }
  catat(n, sebab) { // from karier.ubah, after the booking
    if (!this.hidup || sebab === 'modal') return; if (this.gul && this.gul.s !== this.k.s) this.gul = this.antri = null; const now = performance.now(), G = this.gul; if (this.antri) { this.antri.n += n; return; } if (G && this.tahanT > now) { this.antri = { n, sebab }; return; } /* the pay of a card waits for its stamp, also while an earlier sum still rolls */
    if (!G) return this.mulaiG(n, sebab, this.k.s.uang - n, this.k.s.uang); if (G.fase === 'tunggu') { if (G.n && Math.sign(n) !== Math.sign(G.n)) { this.antri = { n, sebab }; return; } /* money in and money out are never one sum */ G.n += n; G.ke += n; G.hening &&= HENING.has(sebab); this.naikE(G); return; } if (Math.sign(n) !== Math.sign(G.n)) { this.antri = { n, sebab }; return; } G.dari = this.nilai; G.n += n; G.ke += n; G.t1 = now; this.naikE(G, LAGI); // while it rolls: it rolls on, without another sound
  }
  mulaiG(n, sebab, dari, ke) { const now = performance.now(), G = (this.gul = { s: this.k.s, dari, ke, n, t0: now, t1: 0, fase: 'tunggu', hening: HENING.has(sebab) }); this.naikE(G); this.nanti(() => { if (this.gul === G) this.gulir(G); }, Math.max(KUMPUL, this.tahanT - now)); }
  gulir(G) {
    G.fase = 'gulir'; G.t1 = performance.now(); const masuk = G.n > 0, besar = G.n >= KECIL, U = this.bunyiU, lalu = U && U.arah === Math.sign(G.n) && G.t1 - U.t < SATU && (U.besar || !besar); if (!G.n) { this.gul = null; return; }
    if (!G.hening && !lalu) { this.bunyi(masuk ? (besar ? 'kas' : 'koin') : 'tuk'); this.bunyiU = { t: G.t1, arah: Math.sign(G.n), besar }; } if (masuk && !G.hening) this.getar(besar ? [20, 50, 30] : 15); this.naikE(G, 0);
    for (const e of this.dompet()) { e.classList.add('gulir'); if (this.penuh) { e.classList.remove('untung', 'rugi'); lagi(e, masuk ? 'untung' : 'rugi'); } }
    const putar = () => { this.raf = 0; if (this.gul !== G) return; if (!this.hidup || G.s !== this.k.s) { this.gul = this.antri = null; return; } const u = this.nilai; this.tulisU(u); if (performance.now() - G.t1 < GULIR) { this.raf = requestAnimationFrame(putar); return; } this.gul = null; const A = this.antri; this.antri = null; if (A && A.n) this.mulaiG(A.n, A.sebab, this.k.s.uang - A.n, this.k.s.uang); this.nanti(() => { if (!this.gul) for (const e of this.dompet()) e.classList.remove('untung', 'rugi', 'gulir'); }, 250, true); }; putar();
  }
  dompet() { return [$('kHud').firstElementChild, $('kAtas').querySelector('.kW')].filter(Boolean); } // the wallet of the HUD and the one of an open panel
  tulisU(u) { const [h, a] = [$('kHud').firstElementChild, $('kAtas').querySelector('.kW')], x = rupiah(u, true), y = a && rupiah(u, !!a.closest('[data-v=hp]')); if (h && h.lastElementChild.textContent !== x) h.lastElementChild.textContent = x; if (a && a.lastElementChild.textContent !== y) a.lastElementChild.textContent = y; }
  naikE(G, ms) { // the sum under the wallet, one for all bookings of a roll, money in and money out: it pops up when the booking comes and flies into the wallet when the number rolls. ms: how long until it flies (0: now; none: gulir() will say)
    const N = $('kNaik'); if (!G.n || !this.terlihat || $('mrK').childElementCount) return; let e = N.firstElementChild; if (!e || G.e !== e || e.classList.contains('masuk')) { e = G.e = buat('b', 'mrD'); e.onanimationend = (v) => { if (v.animationName === 'mrDmasuk') e.remove(); }; N.replaceChildren(e); setTimeout(() => e.remove(), 6000); /* never left behind */ }
    e.textContent = (G.n > 0 ? '+' : '') + rupiah(G.n); e.classList.toggle('rugi', G.n < 0); if (ms === undefined) return; clearTimeout(G.tm); const masuk = () => e.classList.add('masuk'); if (ms) G.tm = setTimeout(masuk, ms); else masuk();
  }

  // ---------- cards ---------- one at a time, in the corner under the strip; ms: how long it stays. A new one takes the place of the old one
  kartu(ms, c, ...isi) { const e = buat('div', 'mrK ' + c, ...isi); $('mrK').replaceChildren(e); $('kNaik').replaceChildren(); this.nanti(() => { e.classList.add('pergi'); this.nanti(() => e.remove(), 220, true); }, ms, true); return e; }
  stempel(x) { return kata('em', 'mrC', x); }
  kerja(L, n) { // a job done. L: what the pay is made of [[icon, rupiah]], n: the sum, which is booked right after this call
    if (!this.penuh || !this.terlihat || !(n > 0)) return; const t = 60 + L.length * BARIS + 60, e = this.kartu(1500, 'mrT', ...L.map(([i, u], m) => { const b = buat('span', u < 0 ? 'kurang' : '', ikon(i), buat('b', '', (u < 0 ? '-' : m ? '+' : '') + rupiah(Math.abs(u)))); b.style.animationDelay = 60 + m * BARIS + 'ms'; return b; }), ...(L.length > 1 ? [buat('span', 'jml', ikon('dompet'), buat('b', '', rupiah(n)))] : []), this.stempel('LUNAS'));
    if (L.length > 1) e.querySelector('.jml').style.animationDelay = t + 'ms'; e.querySelector('.mrC').style.animationDelay = t + 'ms'; L.forEach((_, m) => this.nanti(() => this.bunyi('naik', m), 60 + m * BARIS)); this.tahanT = performance.now() + t + 110; this.nanti(() => { this.bunyi('cap'); this.getar(25); e.classList.add('guncang'); }, t + 90); // the stamp hits 90 ms after it begins to fall, and the money goes to the wallet
  }
  beres(n) { if (!this.penuh || !this.terlihat || !(n > 0)) return; const e = this.kartu(1500, 'mrB', ikon('centang'), this.stempel('BERES')); this.tahanT = performance.now() + 420; this.nanti(() => { this.bunyi('cap'); this.getar(25); e.classList.add('guncang'); }, 90); } // a random event that ended well; its pay is booked right after
  motor(k) { // a bike bought: shown when the ride is back, on which the dealer's screen closes in the same moment
    if (!this.hidup) return; this.nanti(() => { this.bunyi('motor'); if (!this.penuh || !this.terlihat) return; const b = buat('b', ''); namai(b, k, this.g.BIKES[k].name); this.kartu(2400, 'mrM', siluet(jenis(k)), ikon('kunci'), b, this.stempel('LUNAS')); this.nanti(() => this.getar(25), 360); }, 90);
  }
  mod(e, dari, ke) { // a part fitted in the workshop: the index e of the bike rolls to its new value with one sound. Another bike on the screen (e.dataset.n is its index) ends the roll
    if (!this.hidup) return; this.bunyi('cap'); this.getar(25); const t0 = performance.now(), putar = () => { if (e.dataset.n !== String(ke) || !e.offsetParent) return; const x = Math.min(1, (performance.now() - t0) / GULIR); e.textContent = Math.round(ke + (dari - ke) * (1 - x) ** 3); if (x < 1) requestAnimationFrame(putar); }; putar();
  }
  // ---------- a gauge that fills ---------- e: the gauge, from v0 to v1 in lama seconds: quarter after quarter, a tick at each, a ding when full
  isi(e, v0, v1, lama) {
    if (!this.hidup || v1 <= v0) return; const ini = this.k.sibuk, L = [0.25, 0.5, 0.75].filter((x) => x > v0 + 0.02 && x < v1 - 0.02); L.push(v1); const saat = (x) => (x - v0) / (v1 - v0), n0 = Math.floor(v0 * 4);
    if (this.penuh) e.querySelector('u').animate([v0, ...L].map((x) => ({ offset: saat(x), transform: `scaleX(${x.toFixed(3)})`, easing: 'cubic-bezier(.3,.9,.4,1)' })), { duration: lama * 1000 }); L.forEach((x, i) => this.nanti(() => { if (this.k.sibuk !== ini) return; if (x > 0.985) this.bunyi('ding'); else this.bunyi('naik', n0 + i); }, saat(x) * lama * 1000));
  }
  // ---------- the travel book ---------- cap(): a place found, after its toast was put up: the toast becomes a stamp. Returns nothing; in casual mode the toast stays as it is
  cap(nama, [n, N], daerah) { if (!this.hidup) return; this.nanti(() => this.bunyi('cap'), 70); if (!this.penuh) return; $('toast').className = 'on capM'; $('tB').replaceChildren(ikon('t_tujuan'), simpul(['{0} {1}/{2}', daerah, n, N])); }
  warta(q, toast) { // one piece of news on its turn; true: it was shown here
    if (!this.hidup || q[0] !== 'Gelar baru') return false; this.bunyi('gelar'); if (!this.penuh) { toast(...q); return true; } const e = buat('div', 'mrG', ikon('piala'), kata('b', '', q[1]), ikon('piala')); atribut(e, 'aria-label', q[0]); e.onanimationend = (v) => { if (v.target === e) e.remove(); }; $('mrG').replaceChildren(e); return true;
  }
  // ---------- the streak ----------
  get deret() { const n = this.k.s?.runtun; return Number.isInteger(n) && n > 0 ? n : 0; }
  runtun(baik) { if (!this.k.on || !this.k.s) return; if (!baik) return this.putus(); this.k.s.runtun = this.deret + 1; this.k.kotor = true; } // a job is over
  putus() { const n = this.deret; if (!n) return; this.k.s.runtun = 0; this.k.kotor = true; if (n < 2 || !this.hidup) return; this.bunyi('putus'); if (this.penuh && this.e && !this.e.hidden) { this.retak = performance.now() + 900; this.e.classList.add('pecah'); } }
  hud() { // in every picture of a ride: nothing but this comparison unless the number has changed
    const n = this.hidup ? this.deret : 0; if (n === this.nT && !this.retak && this.minta) return; if (this.hidup) this.muat(); if (this.retak) { if (performance.now() < this.retak && n < 2) return; this.retak = 0; this.nT = -1; } if (n === this.nT) return; const e = this.e, naik = this.nT > 0 && n > this.nT; this.nT = n; e.classList.remove('pecah', 'muncul'); e.hidden = n < 2; if (n < 2) return; e.lastElementChild.textContent = 'x' + n; e.dataset.n = Math.min(5, n); atribut(e, 'aria-label', ['{0} tugas beruntun', n]); if (naik && this.penuh) lagi(e, 'muncul');
  }
  pasang() { // once, when the menus are built
    this.e = buat('span', 'kU mrS', ikon('api'), buat('b', '')); this.e.hidden = true; $('kHud').append(this.e); for (const id of ['mrK', 'mrG']) { const e = buat('div', ''); e.id = id; $('hud').append(e); } for (const b of $('efek').children) b.onclick = () => this.atur(b.value); this.lampu();
  }
}

// Random events of the career mode: now and then something happens beside the road, and the rider may help or ride on. Nothing in here does anything in casual mode. Ignoring an event costs nothing, no event ever takes money, and a reload, a jump on the map, a rescue or another area ends it quietly.
// An event is one entry of ACARA: how often it comes (bobot), when it can (boleh), how it begins (mulai: false when there is no room for it here) and its steps, asked four times a second (detak). Its state is Kejadian.kini { jenis, tahap, ... } and is never stored; karier.s.kejadian counts the events helped.
// jambret: a bag snatcher on a motorcycle. He is only followed, never rammed: staying near fills a bar, then he gives up and drops the bag, which goes back to its owner. temuan: a wallet beside the road and its owner farther on. tumpangan: a short lift for somebody at the roadside.
// The snatcher is no part of the traffic (that is a timetable, the same for every player): he is one vehicle of his own (maling) with the fields that fleet.draw needs, moved here along the road and drawn by main.js after the traffic. He sees the vehicles, they do not see him, so he rides near the edge and makes room.
// main.js calls jalan() in every step, hud() for every picture, aksi() for the prompt and gambar() when he is drawn. What shows in the world goes through g.dunia, as for the jobs; marks and the line on the maps go through tugas.js (tanda, arah, penumpang).
import { DS, SH, BAR, DK, Y, siteAt, spurAt, wrap, pos, head, halfW, curv, grade, mod, loopLen, terr, groundAt } from './terrain.js';
import { Arah } from './arah.js';
import { ikon, tambahIkon, rupiah, TANDA } from './karier.js';
import { atribut, saat } from './bahasa.js';
const $ = (id) => document.getElementById(id), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), hyp = Math.hypot, buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, bulat = (n, k = 1000) => Math.round(n / k) * k, antara = (a, b) => a + Math.random() * (b - a);

// ---------- numbers ---------- metres, seconds, metres a second, rupiah
export const ANGKA = {
  AWAL: [240, 540], JEDA: [480, 900], // seconds of riding before the first event of a session, and between the end of one and the next
  DEKAT: 60, IKUT: 40, KURAS: 150, JAUH: 250, HILANG: 15, LARI: 3000, KENA: 2.5, // the snatcher: near enough, seconds near him that fill the bar, seconds far off that would empty it, too far, seconds too far until he is lost, the length of his flight, touched
  LAJU: 13.5, GUGUP: 1.2, // his pace and how much it wavers: 44 to 53 km/h, which the slowest bike of the career can hold
  UPAH: { jambret: [15e4, 60, 25e4], temuan: [5e4, 70, 1e5], tumpangan: [4e4, 40, 12e4] }, // at least, per metre of the way back, at most
};
const UPAH_MAKS = Math.max(...Object.values(ANGKA.UPAH).map((q) => q[2]));
const A = ANGKA, upah = (n, m) => { const [a, b, c] = A.UPAH[n]; return bulat(Math.min(c, a + b * m)); };

Object.assign(TANDA, { // marks for the maps; the shapes are icons of the strip and the card as well (t_...)
  jambret: { kata: 'Jambret', isi: 'M4 22V11a8 8 0 0 1 16 0v11zM6.500 9.500v5h11v-5zM8 11h2.600v2H8zM13.400 11H16v2h-2.600z' }, // a hood with a slit for the eyes
  tas: { kata: 'Tas', isi: 'M2 8h20v4.500l-7 2.300V13H9v1.800l-7-2.300zM2 14.700l7 2.300v1.500h6V17l7-2.300V21H2z', garis: 'M8.200 8V4.500h7.600V8' }, dompet: { kata: 'Dompet', isi: 'M3 6h15v3h3.500v11H3zM15 12.500v4h5v-4z' },
});
tambahIkon(Object.fromEntries(['jambret', 'tas', 'dompet'].map((n) => ['t_' + n, `<path fill="currentColor" stroke="none" fill-rule="evenodd" d="${TANDA[n].isi}"/>` + (TANDA[n].garis ? `<path d="${TANDA[n].garis}"/>` : '')])));
const KASIH = { // who thanks when an event ends well, and with which words
  jambret: ['t_tas', 'Pemilik tas', ['Tas saya kembali! Terima kasih banyak, Kak. Untung tidak ada yang terluka.', 'Isi tasnya masih lengkap. Terima kasih banyak sudah membantu, Kak!']], temuan: ['t_dompet', 'Pemilik dompet', ['Dompet saya! Isinya masih lengkap. Terima kasih sudah jujur, Kak.', 'Saya baru sadar dompetnya jatuh. Terima kasih banyak, Kak!']],
  tumpangan: ['t_ojek', 'Penumpang', ['Terima kasih tumpangannya, Kak. Ini sedikit tanda terima kasih.', 'Sudah sampai. Terima kasih banyak, hati-hati di jalan, Kak!']],
};
const JANGAN = 'Jangan ditabrak. Rider yang bertanggung jawab cukup mengikuti dari jarak aman.'; // the card after he was touched

// ---------- the events ---------- K: the Kejadian, a: its state (K.kini)
const ACARA = {
  jambret: { bobot: 3,
    mulai(K) { const q = K.depan(180, 300), dir = K.dir; if (!q) return null; const orang = K.orang(q, 'talk'); if (!orang) return null; K.hadir(q, orang, 'seru'); const s = mod(q.s + dir * 5); K.maling = { type: 'm_pulsar', moto: 1, s, dir, x: halfW(s) - 0.45, v: 0, vt: 0, brake: 1, lean: 0, ya: 0, k: 0.5, sein: 0, tempuh: 0, cT: 0, xt: 0, p: pos(s, 0), ta: null }; K.letak(); K.maling.ta = K.g.dunia.penanda('seru', K.maling.p.x, K.maling.p.y + 2.1, K.maling.p.z); return { tahap: 'siap', dari: q, isi: 0, jauh: 0, t: 0 }; },
    detak(K, a, dt) {
      const m = K.maling, P = K.P; a.t += dt;
      if (a.tahap === 'siap') { const d = K.ke(a.dari); if (d < 130) { m.lari = true; K.tahap('kejar'); K.catat('t_jambret', 'Jambret', ['Tas seseorang dijambret di dekat {0}!', K.tugas.dekat(a.dari, K.w)], 'Ikuti motornya dari jarak aman, jangan ditabrak.', 7000); } else if (d > 420 || a.t > 90) K.habis(); return; }
      if (a.tahap === 'kejar') { const d = (a.d = K.jarakM()); if (d < A.DEKAT) { a.ikut = true; a.isi = Math.min(1, a.isi + dt / A.IKUT); } else a.isi = Math.max(0, a.isi - dt / A.KURAS); a.jauh = d > A.JAUH ? a.jauh + dt : 0; if (a.isi >= 1) { m.serah = true; return K.tahap('serah'); } if (a.jauh > A.HILANG || m.tempuh > A.LARI) { m.pergi = true; K.habis(a.ikut ? 'hilang' : null); } return; } // who never followed has ridden on, and hears nothing of it
      if (a.tahap === 'serah') { a.d = K.jarakM(); if (m.v < 0.15) { const d = -m.dir * (halfW(m.s) + SH + 0.15), p = pos(m.s, d); a.tas = { x: p.x, z: p.z }; K.benda('tas', a.tas); m.tunggu = 1.6; m.ta?.lepas(); m.ta = null; K.arah.tuju(a.tas); a.t = 0; K.tahap('tas'); K.catat('t_tas', 'Jambret', 'Penjambretnya menyerah dan menjatuhkan tasnya.', 'Berhenti di sampingnya untuk mengambil.'); } return; }
      if (a.tahap === 'tas') { if (K.sampai(a.tas)) { K.lepasBenda(); a.m = K.tugas.jauh(a.tas, a.dari); K.hadir(a.dari, null, 'tujuan'); K.arah.tuju(a.dari); a.t = 0; K.tahap('kembali'); K.catat('t_tas', 'Jambret', ['Kembalikan {0} ke pemiliknya di dekat {1}.', 'tas', K.tugas.dekat(a.dari, K.w)]); } else if (a.d > 800 || a.t > 240) K.habis(); return; }
      if (K.sampai(a.dari, a.dari.r)) K.bayar(upah('jambret', a.m)); else if (a.t > 900) K.habis();
    } },
  temuan: { bobot: 2,
    mulai(K) { const q = K.depan(150, 260, 0.35); if (!q) return null; const ke = K.depan(q.m + 300, q.m + 800); if (!ke) return null; K.benda('dompet', q); return { tahap: 'ada', barang: q, ke, t: 0, dekat: false }; },
    detak(K, a, dt) {
      a.t += dt; if (a.tahap === 'ada') { const d = (a.d = K.ke(a.barang)); if (d < 150 && !a.dekat) { a.dekat = true; K.k.g.bunyi(); K.tugas.tandai(); K.catat('t_dompet', 'Dompet', ['Ada dompet jatuh di pinggir jalan, {0} lagi.', K.k.jauh(d)], 'Berhenti di sampingnya untuk mengambil.'); } if (a.ketemu || K.sampai(a.barang)) { a.ketemu = true; K.ketemu(a); } else if (d > (a.dekat ? 190 : 420) || a.t > 120) K.habis(); return; }
      if (!K.tokoh?.h && K.ke(a.ke) < 350) K.hadir(a.ke, K.orang(a.ke, 'breathe'), 'tujuan'); if (K.sampai(a.ke, a.ke.r)) K.bayar(upah('temuan', a.m)); else if (a.t > 900) K.habis();
    } },
  tumpangan: { bobot: 2, boleh: (K) => K.g.bisaOjek() && !K.tugas.aktif && !K.tugas.muatan,
    mulai(K) { const q = K.depan(160, 280); if (!q) return null; const ke = K.depan(q.m + 1000, q.m + 1900); if (!ke) return null; const siapa = Math.floor(Math.random() * 12), orang = K.orang(q, 'talk', siapa); if (!orang) return null; K.hadir(q, orang, 'ojek'); const m = K.tugas.jauh(q, ke); return { tahap: 'ada', dari: q, ke, siapa, m, upah: upah('tumpangan', m), t: 0, dekat: false }; },
    detak(K, a, dt) {
      const P = K.P; a.t += dt; if (a.tahap === 'ada') { const d = (a.d = K.ke(a.dari)); if (d < 150 && !a.dekat) { a.dekat = true; K.k.g.bunyi(); K.tugas.tandai(); K.catat('t_ojek', 'Tumpangan', ['Ada yang butuh tumpangan ke dekat {0}.', K.tugas.dekat(a.ke, K.w)], ['Berhenti di dekatnya kalau mau mengantar. Upahnya {0}.', () => rupiah(a.upah)]); } K.ajak = d < a.dari.r && Math.abs(P.v) < 2.6 && P.down <= 0 && !K.g.kaki() && !K.tugas.aktif && !K.tugas.muatan ? { tombol: 'pakai', text: ['{0}, {1}', 'Tumpangan', rupiah(a.upah)], run: () => K.naik() } : null; if (d > (a.dekat ? 190 : 420) || a.t > 150) K.habis(); return; }
      if (P.down > 0) { K.k.antre.push(['Jatuh. Penumpang turun', '', 2.6]); return K.habis('gagal'); } if (!K.g.bisaOjek()) return K.habis('gagal'); if (K.ke(a.ke) < a.ke.r && Math.abs(P.v) < 1.2) { const q = a.ke, s = a.siapa; K.bayar(a.upah); K.turun(q, s); } else if (a.t > 900) K.habis();
    } },
};
export const JENIS_KEJADIAN = Object.keys(ACARA);

export class Kejadian {
  // g: what main.js lends: karier, tugas, P, dunia (as for the jobs), kaki() on foot, bisaOjek() the bike has a passenger seat, kendaraan() the lists of vehicles, lowong(x, z) nothing stands there
  constructor(g) { this.g = g; this.k = g.karier; this.tugas = g.tugas; this.P = g.P; this.arah = new Arah(g.P); this.tunggu = antara(...A.AWAL); this.coba = 0; this.tt = 0; this.kini = null; this.maling = null; this.tokoh = null; this.barang = null; this.tinggal = []; this.ajak = null; this.kartu = null; this.kilas = null; this.sj = Infinity; this.ada = false; this.tampil = ''; this.tx = 0; this.petaM = { st: '', L: ['jambret'], x: 0, z: 0, l: 2 }; this.tugas.kejadian = this; }
  get dir() { return this.P.vs < 0 ? -1 : 1; } // along the road or against it
  get penumpang() { return this.kini?.tahap === 'bawa' ? this.kini.siapa : null; } // who sits behind the rider (tugas.js puts them there)
  ke(q) { return hyp(q.x - this.P.x, q.z - this.P.z); }
  rel(s) { const L = loopLen(this.P.s); let d = (s - this.P.s) % L; if (d > L / 2) d -= L; else if (d < -L / 2) d += L; return d; }
  jarakM() { const d = this.ke(this.maling.p); return this.P.near ? Math.max(d, Math.abs(this.rel(this.maling.s))) : d; } // metres to the snatcher by road: a hairpin is no short cut
  sampai(q, r) { return this.P.down <= 0 && Math.abs(this.P.v) < 2.6 && this.ke(q) < (r || (this.g.kaki() ? 2.6 : 6.5)); }

  // ---------- places ---------- a free spot on the rider's own side of the road, m0 to m1 metres ahead
  depan(m0, m1, lebih = SH + 0.9) { for (let m = m0; m <= m1; m += 10) { const q = this.tepi(mod(this.P.s + this.dir * m), this.dir, lebih); if (q) { q.m = m; return q; } } return null; }
  tepi(s, dir, lebih) { // no rail, no bridge, level, clear of side roads, shops, walls and trees, and of whoever waits with a job
    const d = -dir * (halfW(s) + lebih), b = Math.sign(d), i = wrap(Math.round(s / DS)), p = pos(s, d), st = siteAt(p.x, p.z); if (BAR[b > 0 ? 1 : 0][i] || DK[i] || Math.abs(terr(p.x, p.z) - Y[i]) > 1.2 || groundAt(p.x, p.z) < 0.3) return null;
    const L = spurAt(st, p.x, p.z); if (L && L.d < 6) return null; if (this.k.titik(st).some((q) => hyp(q.x - p.x, q.z - p.z) < q.pad + 14) || this.tugas.tanda.some((q) => q !== this.petaM && hyp(q.x - p.x, q.z - p.z) < 35) || !this.g.lowong(p.x, p.z)) return null; return { ...this.tugas.titik(p, s, b, ''), s };
  }

  // ---------- what stands in the world ----------
  orang(q, gaya, siapa = Math.floor(Math.random() * 12)) { const h = this.g.dunia.orang(q.x, q.z, q.yaw, siapa); h?.gaya?.(gaya); return h; }
  hadir(q, h, tanda) { const t = this.tokoh; t?.t?.lepas(); this.tokoh = { q, h: h || (t?.q === q ? t.h : null), t: this.g.dunia.penanda(tanda, q.x, groundAt(q.x, q.z) + 2.35, q.z) }; } // the person of the event with the mark above; without h the one who stands there stays
  benda(jenis, q) { this.lepasBenda(); this.barang = this.g.dunia.barang(jenis, q.x, q.z); } lepasBenda() { this.barang?.lepas(); this.barang = null; }
  turun(q, siapa) { const h = this.orang(q, 'breathe', siapa); if (h) this.tinggal.push({ q, h }); } // the passenger has got off and stays there
  tuntas() { const t = this.tokoh; if (t) { t.t?.lepas(); if (t.h) this.tinggal.push({ q: t.q, h: t.h }); this.tokoh = null; } this.lepasBenda(); this.maling?.ta?.lepas(); if (this.maling) this.maling.ta = null; } // the marks go at once, a person stays until nobody is near
  hapusMaling() { this.maling?.ta?.lepas(); this.maling = null; }
  bersih() { this.k.ucap.hapus('kejadian'); this.kini = null; this.tuntas(); for (const t of this.tinggal) t.h.lepas(); this.tinggal.length = 0; this.hapusMaling(); this.arah.tuju(null); this.ajak = this.kartu = this.kilas = null; this.ada = false; this.tampil = ''; if (this.k.on) { this.tugas.sinkron(); this.tugas.tandai(); } /* in casual mode the jobs have tidied up themselves */ this.hud(); } // as if none of this were there

  // ---------- the course ----------
  tahap(n) { this.kini.tahap = n; this.k.g.bunyi(); this.segar(); }
  segar() { this.tugas.tandai(); this.tampil = ''; this.tx = 0; this.hud(); }
  mulai(jenis) { if (this.kini || (ACARA[jenis].boleh && !ACARA[jenis].boleh(this))) return false; this.hapusMaling(); const a = ACARA[jenis].mulai(this); if (!a) { this.tuntas(); this.hapusMaling(); return false; } this.kini = { jenis, ...a }; this.sj = this.k.sejak; this.segar(); return true; }
  habis(akhir = null, n = 0) { // over. akhir: null without a word, 'ok', 'hilang' (he got away), 'kena' (touched), 'gagal'
    if (!this.kini) return; this.k.ucap.hapus('kejadian'); if (akhir === 'hilang') this.catat('t_jambret', 'Jambret', 'Kali ini penjambretnya lolos.', 'Tidak apa-apa, lain kali lebih dekat lagi.', 5000); if (akhir) this.kilas = { akhir, n, jenis: this.kini.jenis, t: performance.now() + 2600 }; if (this.maling) this.maling.pergi = true; this.kini = null; this.ajak = null; this.tuntas(); this.arah.tuju(null); this.tunggu = antara(...A.JEDA); this.tugas.sinkron(); this.segar();
  }
  catat(ik, judul, a, b = null, ms = 6000) { this.k.ucap.catatan(ik, judul, a, b, ms, 'kejadian'); } // a note at each turn of an event
  ketemu(a) { // the wallet: a card with what is written in it, then to its owner
    const q = this.tugas.alamat(a.ke, this.w); this.k.ucap.buka({ ikon: 't_dompet', siapa: ['{0} ketemu', 'Dompet'], teks: ['Di dalam dompet ada kartu nama. Alamat pemiliknya di dekat {0}, HP 0812-xxxx-xxxx.', q], lagi: 'Pemiliknya pasti sedang mencari.', tombol: 'Antar', run: () => { if (this.kini !== a) return; this.lepasBenda(); a.m = this.tugas.jauh(a.barang, a.ke); this.hadir(a.ke, this.orang(a.ke, 'breathe'), 'tujuan'); this.arah.tuju(a.ke); a.t = 0; this.tahap('kembali'); this.catat('t_dompet', 'Dompet', ['Kembalikan {0} ke pemiliknya di dekat {1}.', 'dompet', this.tugas.dekat(a.ke, this.w)]); } });
  }
  // The pay of an event waits in the save (karier.s.titip: { j: kind, n: rupiah }) until the button of the thanks is pressed. An event itself is never stored: after a reload the card comes again at the next ride, and the pay is booked once, when the entry goes
  sangu() {
    const s = this.k.s, q = s.titip, K = KASIH[q?.j], n = Math.min(Math.round(q?.n), UPAH_MAKS); if (!K || !(n > 0)) { delete s.titip; return; }
    this.k.ucap.buka({ ikon: K[0], siapa: K[1], teks: K[2][Math.round(n / 1000) % K[2].length], upah: n, tombol: 'Sama-sama', run: () => { if (this.k.s !== s || s.titip !== q) return; delete s.titip; this.k.meriah?.beres(n); this.k.terima(n, 'kejadian'); this.kilas = { akhir: 'ok', n, jenis: q.j, t: performance.now() + 2600 }; this.segar(); this.k.simpan(true); } });
  }
  bayar(n) { const s = this.k.s; s.kejadian = (Number.isFinite(s.kejadian) ? s.kejadian : 0) + 1; s.titip = { j: this.kini.jenis, n }; this.k.kotor = true; this.habis(); this.k.simpan(true); this.sangu(); }
  naik() { const a = this.kini; if (a?.jenis !== 'tumpangan' || a.tahap !== 'ada') return; this.ajak = null; this.tokoh?.h?.lepas(); this.tokoh?.t?.lepas(); this.tokoh = null; a.t = 0; a.tahap = 'bawa'; this.tugas.sinkron(); if (this.kini !== a) return; this.hadir(a.ke, null, 'tujuan'); this.arah.tuju(a.ke); this.tahap('bawa'); this.catat('t_ojek', 'Tumpangan', ['Antar penumpang ke dekat {0}.', this.tugas.dekat(a.ke, this.tugas.wil(a.ke.x, a.ke.z))]); }
  aksi() { return this.k.on && this.ajak && Math.abs(this.P.v) < 2.6 ? this.ajak : null; } // for the action prompt
  // may one begin now? On an open road, at speed, with nothing else going on that has a clock or a passenger
  bolehMulai() { const { P, k } = this, a = this.tugas.aktif; return !this.g.kaki() && P.near && P.onRoad && P.down <= 0 && Math.abs(P.vs) > 5 && !k.mati && !k.adegan && k.isi > 0.12 && k.tenaga > 0.12 && !this.tugas.ajak && !this.kartu && !(a && (a.batas || a.jenis === 'ojek')); }
  undi() { const L = JENIS_KEJADIAN.filter((n) => !ACARA[n].boleh || ACARA[n].boleh(this)); let u = Math.random() * L.reduce((q, n) => q + ACARA[n].bobot, 0); for (const n of L) if ((u -= ACARA[n].bobot) < 0) return n; return L[0]; }
  jalan(dt) { if (!this.k.on) { if (this.ada) this.bersih(); return; } this.ada = true; if (this.maling) this.gerak(dt); if ((this.tt += dt) >= 0.25) { this.detak(this.tt); this.tt = 0; } } // every step, on the bike and on foot
  detak(dt) {
    const { P, k } = this, w = this.tugas.wil(P.x, P.z); if (this.w !== w) { if (this.w !== undefined && (this.kini || this.maling || this.tinggal.length)) this.bersih(); this.ada = true; this.w = w; } if (!w) return; if (k.sejak < this.sj && (this.kini || this.maling)) { this.bersih(); this.ada = true; } this.sj = k.sejak; // another area, a circuit, a jump on the map or a rescue
    for (let i = this.tinggal.length; i--; ) if (this.ke(this.tinggal[i].q) > 220) { this.tinggal[i].h.lepas(); this.tinggal.splice(i, 1); }
    if (k.s?.titip) return this.sangu(); // the thanks could not show yet, or a reload took them away
    if (this.kartu && k.diam > 0.7 && k.g.di() && !k.adegan) { const q = this.kartu; this.kartu = null; return k.buka('pesan', q); }
    if (this.kini) { ACARA[this.kini.jenis].detak(this, this.kini, dt); this.arah.detak(dt); return; }
    if (Math.abs(P.v) > 1) this.tunggu -= dt; if (this.tunggu <= 0 && (this.coba -= dt) <= 0) { this.coba = 2; if (this.bolehMulai()) this.mulai(this.undi()); }
  }

  // ---------- the snatcher ---------- x: metres from the centre line to his own (left) side, as in traffic.js
  letak() { const m = this.maling; pos(m.s, -m.dir * m.x, 0, m.p); m.p.y = groundAt(m.p.x, m.p.z); }
  gerak(dt) {
    const m = this.maling, P = this.P, dir = m.dir, hw = halfW(m.s); if ((m.cT -= dt) <= 0) { m.cT = 0.1; this.lihat(m, hw); }
    if (m.tunggu > 0 && (m.tunggu -= dt) <= 0) { m.serah = false; m.pergi = true; }
    const a = clamp((m.vt - m.v) * 2, -4.5, 2.7), diam = m.v; m.v = Math.max(0, m.v + a * dt); m.brake += ((a < -0.8 || m.v < 0.3 ? 1 : 0) - m.brake) * Math.min(1, dt * 8); const u = (m.v * dir * dt) / (1 + curv(m.s) * -dir * m.x); m.s = mod(m.s + u); m.tempuh += Math.abs(u);
    const vx = clamp((m.xt - m.x) * 1.2, -1.6, 1.6) * Math.min(1, diam / 3); m.x += vx * dt; m.ya = Math.atan2(vx, Math.max(m.v, 3)); m.lean += (Math.atan((-curv(m.s) * dir * m.v * m.v) / 9.8) - m.lean) * Math.min(1, dt * 5); this.letak(); this.petaP();
    const a0 = this.kini; if (a0?.tahap === 'kejar' && Math.abs(P.v) > 2 && this.ke(m.p) < A.KENA) { P.v = Math.sign(P.v) * Math.min(Math.abs(P.v), Math.max(0, m.v - 1.5)); this.kartu = { ikon: 't_jambret', teks: JANGAN }; this.k.g.bunyi(); this.habis('kena'); } // touched: no fall and no fight, it is simply over
    if (m.pergi && this.ke(m.p) > 230) this.hapusMaling();
  }
  petaP() { const m = this.maling, q = this.petaM, dekat = this.ke(m.p) < 45; q.l = dekat ? 0 : 2; q.x = dekat ? 1e7 : m.p.x; q.z = m.p.z; } // his mark on the maps; in plain sight it goes, it would lie on the rider's own arrow
  lihat(m, hw) { // ten times a second: how fast he may go and where on the road, from the bends, the slope, the vehicles round him and the rider
    const dir = m.dir, P = this.P, h = head(m.s) + (dir < 0 ? Math.PI : 0), sh = Math.sin(h), ch = Math.cos(h); let k = 0; for (let b = 0; b < 42; b += 7) k = Math.max(k, Math.abs(curv(m.s + dir * b)) * (1 - b / 120)); const jauh = this.jarakM();
    let v = !m.lari && !m.pergi ? 0 : m.pergi ? 19 : A.LAJU + A.GUGUP * Math.sin(m.tempuh / 37) + (jauh < 22 ? 1 : jauh > 110 ? -2 : 0), xt = hw - 0.45 - (m.v > 8 ? 0.25 * (1 + Math.sin(m.tempuh / 23)) : 0); v = Math.min(v, Math.max(5, Math.sqrt(3.3 / Math.max(k, 1e-4)))) * (1 - 1.3 * clamp(grade(m.s) * dir, 0, 0.2)); const i = wrap(Math.round(m.s / DS)), rel = BAR[dir > 0 ? 0 : 1][i] || DK[i];
    if (m.serah) { if (m.henti || (m.v < 9.5 && this.tepi(mod(m.s + dir * 14), dir, SH + 0.15))) { m.henti = true; v = 0; xt = rel ? hw - 0.4 : hw + 0.35; } else v = Math.min(v, 9); }
    const dekat = (o, x, z, w, l, vo, yaw) => { const dx = x - m.p.x, dz = z - m.p.z; if (dx * dx + dz * dz > 2500) return; const f = dx * sh + dz * ch, r = dx * ch - dz * sh, vf = vo * Math.cos(yaw - h), g = Math.abs(f) - (l + 1.9) / 2; if (Math.abs(r) > (w + 0.6) / 2 + 0.3) return; if (f > 0) { v = Math.min(v, Math.max(0, vf + (g - 2.5) * 0.6)); if (vf < 0 && !rel) xt = hw + 0.3; if (o === P && vo < 4 && g < 16) { v = Math.max(v, 4); xt = m.x + r - 1.9; } } else if (g < 12 && vf > m.v - 1 && o !== P && !rel) xt = hw + 0.35; }; // ahead: not faster than that one; behind or coming toward him: out of its way. A rider who stands before him is passed on the right
    for (const V of this.g.kendaraan()) for (const o of V) if (o.p && Math.abs(o.p.y - m.p.y) < 2.5) dekat(o, o.p.x, o.p.z, o.w, o.l, o.v, o.yw ?? head(o.s) + (o.dir < 0 ? Math.PI : 0)); dekat(P, P.x, P.z, 0.7, 1.9, Math.abs(P.v), P.yaw); m.vt = v; m.xt = xt;
  }
  gambar() { const m = this.maling; if (!m || !this.k.on) return null; m.ta?.pindah(m.p.x, m.p.y + 2.1, m.p.z); return m; } // for a picture: where he is now, his mark with him

  // ---------- the maps ---------- marks for tugas.js, in the form of its own
  tanda() {
    const a = this.kini; if (!a) return []; const di = (q) => siteAt(q.x, q.z)?.id || 'puncak', satu = (n, q, l = 3) => [{ st: di(q), L: [n], x: q.x, z: q.z, l }]; if (a.tahap === 'siap') return []; if (a.tahap === 'kejar' || a.tahap === 'serah') { this.petaM.st = di(this.maling.p); this.petaP(); return [this.petaM]; }
    if (a.tahap === 'tas') return satu('tas', a.tas); if (a.tahap === 'ada') return !a.dekat ? [] : a.jenis === 'temuan' ? satu('dompet', a.barang, 0) : satu('ojek', a.dari, 0); return satu('tujuan', a.dari && a.tahap !== 'bawa' ? a.dari : a.ke);
  }

  // ---------- the HUD ---------- one item of the strip: an icon, a bar while he is followed, metres. Nothing is written unless it has changed
  hud() {
    const e = this.e; if (!e || (!this.k.on && e.hidden)) return; const now = performance.now(); if (now < this.tx && this.tampil) return; this.tx = now + 200; const a = this.k.on ? this.kini : null, F = !a && this.k.on && this.kilas && now < this.kilas.t ? this.kilas : null; if (!F) this.kilas = null;
    const lihat = a && a.tahap !== 'siap' && (a.tahap !== 'ada' || a.dekat), kejar = a?.tahap === 'kejar' || a?.tahap === 'serah', d = !lihat ? 0 : kejar ? a.d || 0 : a.tahap === 'ada' ? a.d : Number.isFinite(this.arah.sisa) ? this.arah.sisa : this.ke(a.tahap === 'tas' ? a.tas : a.ke || a.dari), m = this.k.jauh(d), v = kejar ? Math.round(a.isi * 50) : -1, l = a?.tahap !== 'kejar' ? 0 : d > A.JAUH ? 2 : d > A.DEKAT ? 1 : 0, ik = !a ? '' : kejar ? 't_jambret' : a.jenis === 'jambret' ? 't_tas' : a.jenis === 'temuan' ? 't_dompet' : 't_ojek';
    const key = [lihat, F?.akhir, F?.t, ik, m, v, l].join(); if (key === this.tampil) return; this.tampil = key; e.hidden = !lihat && !F; if (e.hidden) return;
    if (F) { e.dataset.l = F.akhir === 'ok' ? 4 : F.akhir === 'hilang' ? 1 : 2; e.replaceChildren(...(F.akhir === 'ok' ? [ikon('centang'), buat('b', '', '+' + rupiah(F.n))] : [ikon(F.jenis === 'tumpangan' ? 't_ojek' : 't_jambret'), ikon('silang')])); return; }
    e.replaceChildren(ikon(ik), ...(v >= 0 ? [buat('i', 'kB', buat('u', ''))] : []), buat('b', '', m)); if (v >= 0) this.k.setel(e, v / 50); e.dataset.l = l; atribut(e, 'aria-label', { jambret: 'Jambret', temuan: 'Dompet', tumpangan: 'Tumpangan' }[a.jenis]);
  }
  pasang() { this.e = buat('span', 'kU kKj'); this.e.id = 'kKejadian'; this.e.hidden = true; $('kHud').append(this.e); saat(() => { this.tampil = ''; this.hud(); }); } // once, when the menus are built
}

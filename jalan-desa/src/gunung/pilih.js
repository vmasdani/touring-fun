// Bike selection (screen #pilih), opened from the start menu: one bike stands large in the world, left and right step through all bikes, up and down (or the shoulder buttons) jump to the next kind.
// The page never waits for a model: a bike is loaded only after the choice has rested for a moment, its silhouette stands there until then, and afterwards the files of the next one are fetched. Only "Pilih" stores the choice.
// Below the bike three tabs change what it looks like: Warna (colour and finish of its paint), Modifikasi (parts of modif.js) and Bagasi (luggage, one choice for all bikes). A tab shows its rows in place of the bike's figures.
// C or Y opens the tabs: the arrows then walk the rows and every choice shows on the bike at once; Esc or B leaves them again. "Kembali" puts back what was there when the screen opened.
import { Vector3 } from 'three';
import { t, tulis, atribut, koma } from './bahasa.js';
import { JENIS, URUT, jenis, siluet, namai } from './siluet.js';
import { WARNA, LAPIS, KACA, GUARD, KNALPOT, VESPA } from './modif.js';
import { KINDS } from './boks.js';
import { bisaBonceng } from './bonceng.js';
import { TANPA } from './awak.js';
import { ikon, rupiah, spek, banding, AWAL, MODAL } from './karier.js';
const $ = (id) => document.getElementById(id), JK = Object.keys(JENIS), DIAM = 220; // ms of rest before a model is loaded
const _p = new Vector3(), garis = (v) => { const e = document.createElement('i'); e.style.setProperty('--v', v); return e; };
const PAKAI = { 0: ['Tanpa'], 1: ['Pakai'] }, SUDUT = { warna: 0.95, modif: 0.5, bagasi: 2.45 }, SUDUT_KNALPOT = -2.15; // SUDUT: from where the camera looks at the bike for each tab (rad from straight ahead, toward its left); the exhaust is at the right
// Four ways to open it (this.cara): 'awal' the first bike of a career, free, one of three, in front of the dealer (karier.js sambut, main.js dealerAwal); '' casual, every bike to choose from; 'garasi' the career's own bikes, from the start menu, nothing about money; 'dealer' at a dealer in the world: every bike, with prices, buying and selling, and back to the ride.
export class Pilih {
  // g: { BIKES, G, opt, ada(k) model ready, muat(k) fetches the files, pasang(k, simpan) puts the bike in the world, show, select, tetangga (false: do not fetch the next one),
  //      modifOf(k) colour and parts of bike k, setModif(k, o) changes and stores them, cocok(k) which parts fit it, simpan() what the bikes and the luggage look like now, pulih(s) puts that back, pas() fits the parts again }
  constructor(g) {
    this.g = g; this.on = false; this.cara = ''; this.k = null; this.siap = false; this.jam = 0; this.tab = null; this.akhir = 'warna'; this.a = SUDUT.warna; this.y = 0.3;
    const V = Object.values(g.BIKES), maks = (f) => Math.max(...V.map(f)); this.skala = { top: maks((b) => b.top), acc: maks((b) => b.acc), flick: maks((b) => b.flick) };
    $('pJenis').replaceChildren(...JK.map((j) => { const e = document.createElement('button'), s = document.createElement('span'); e.dataset.j = j; e.tabIndex = -1; tulis(s, JENIS[j][0]); atribut(e, 'title', JENIS[j][0]); e.append(siluet(j), s); e.onclick = () => { if (jenis(this.k) !== j) this.ke(this.milik(j)[0]); this.rumah(); }; return e; }));
    $('pKiri').onclick = () => { this.geser(-1); this.rumah(); }; $('pKanan').onclick = () => { this.geser(1); this.rumah(); }; $('pOk').onclick = () => this.pilih(); $('pBatal').onclick = () => this.batal(); $('pJual').onclick = () => this.jual(); this.tombol();
    for (const e of $('pTab').querySelectorAll('button')) { const t = e.value; e.setAttribute('aria-pressed', false); e.onclick = (ev) => (this.tab === t && ev.detail ? this.selesai() : this.bukaTab(t)); /* a real click on the open tab closes it; A or Enter on it does not */ e.onpick = () => { if (this.tab && this.tab !== t) this.bukaTab(t); }; }
    // a row of choices: every button sets one value, by a click and already when the arrows reach it
    const baris = (id, L, key, buat) => $(id).replaceChildren(...Object.entries(L).map(([v, [n]]) => { const e = document.createElement('button'), val = isNaN(v) ? v : +v; e.dataset.k = v; buat ? buat(e, v, n) : tulis(e, n); e.onclick = e.onpick = () => this.atur(key, val); return e; }));
    baris('pWarna', WARNA, 'warna', (e, v, n) => { atribut(e, 'title', n); if (WARNA[v][1]) { atribut(e, 'aria-label', n); e.style.setProperty('--c', WARNA[v][1]); } else tulis(e, n); });
    baris('pLapis', LAPIS, 'lapis'); baris('pKaca', KACA, 'kaca'); baris('pGuard', PAKAI, 'guard'); baris('pTembak', PAKAI, 'tembak'); baris('pTank', PAKAI, 'tank'); baris('pKnalpot', KNALPOT, 'knalpot');
    for (const [id, di] of [['pMuatB', 'boks'], ['pMuatS', 'samping']]) { const e = document.createElement('span'); e.id = id; e.hidden = true; e.style.color = 'var(--dim)'; $(di).parentElement.append(e); } // said in place of luggage that this bike cannot carry
    baris('pGuardW', GUARD, 'warnaGuard', (e, v, n) => { atribut(e, 'title', n); atribut(e, 'aria-label', n); e.style.setProperty('--c', GUARD[v][1]); });
  }
  // the bikes on show, all or of one kind, and the kinds that have one
  milik(j) { const L = j ? JENIS[j][1] : URUT; return this.cara === 'awal' ? L.filter((k) => AWAL.includes(k)) : this.cara === 'garasi' ? L.filter((k) => this.g.karier.punya(k)) : L; } get jenisnya() { return JK.filter((j) => this.milik(j).length); }
  // the button in the start menu: kind, name and what it does. In career mode it is the garage, with the number of bikes in it
  tombol() { const K = this.g.karier, G = $('motorG'); G.hidden = !K?.on; if (K?.on) G.replaceChildren(ikon('garasi'), document.createTextNode(K.jumlah())); const k = this.g.opt.bike, b = this.g.BIKES[k], e = $('motorGo'); namai($('motorN'), k, b.name); tulis($('motorJ'), K?.on ? 'Garasi' : JENIS[jenis(k)][0]); atribut(e, 'title', K?.on ? 'Garasi' : b.note); if (e.dataset.j !== jenis(k)) { e.dataset.j = jenis(k); e.querySelector('.slt')?.remove(); e.prepend(siluet(jenis(k))); } e.onclick = () => this.buka(); }
  buka(cara = this.g.karier?.on ? 'garasi' : '') { const { G, opt, show } = this.g; this.cara = cara; this.bukaT = performance.now();  this.lama = this.k = opt.bike; this.awal = this.g.simpan(); this.on = true; G.state = 'pilih'; this.tutupTab(); show('pilih'); this.g.pas(); /* on a circuit the parts are off: here they show */ if (cara === 'awal') return this.ke(AWAL[0]); this.lukis(); this.tunggu(!this.g.ada(this.k)); }
  tutup() { const { G, show, select } = this.g; clearTimeout(this.jam); this.on = false; this.tutupTab(); if (this.cara === 'awal') return; /* main.js goes on from here */ this.tombol(); if (this.cara === 'dealer') { this.g.pas(); this.g.karier.g.tutup(); return; } /* back to the ride, on the bike that stands there */ G.state = 'menu'; show('menu'); this.g.pas(); select($('motorGo')); }
  pilih() { if (this.cara === 'awal') return this.ambil(); if (!this.on || (this.cara === 'dealer' && performance.now() - this.bukaT < 300) /* the tap that opened the dealer */ || !this.boleh()) return; const k = this.k; Promise.resolve(this.g.pasang(k, true)).catch(() => this.g.pasang(this.lama, true)).then(() => this.tombol()); this.tutup(); }
  batal() { if (!this.on) return; if (this.cara === 'awal') { if (this.g.karier.g.sibuk()) return; /* still dark */ this.tutup(); Promise.resolve(this.g.pasang(this.lama, false)).catch(() => {}); return void this.g.karier.g.batalAwal(); } this.g.pulih(this.awal); if (this.g.opt.bike !== this.lama) this.g.pasang(this.lama, false); this.tutup(); }
  mundur() { if (this.tab) this.selesai(); else this.batal(); } // Esc and B: out of the tabs first, then out of the screen
  rumah() { if (!this.tab) this.g.select($('pOk')); }
  geser(dx) { const L = this.milik(); if (L.length > 1) this.ke(L[(L.indexOf(this.k) + dx + L.length) % L.length]); }
  // arrows and D-pad. With no tab open: sideways the next bike, up and down the next kind. With a tab open the caller walks the buttons of the tabs itself (false).
  langkah(dx, dy) { if (this.tab) return false; if (dx) this.geser(dx); else if (dy) { const J = this.jenisnya; if (J.length > 1) this.ke(this.milik(J[(J.indexOf(jenis(this.k)) + dy + J.length) % J.length])[0]); } return true; }
  ke(k) { this.k = k; this.lukis(); clearTimeout(this.jam); if (this.g.ada(k)) this.muat(k); else { this.tunggu(true); this.jam = setTimeout(() => this.muat(k), DIAM); } }
  async muat(k) {
    try { await this.g.muat(k); if (!this.on || this.k !== k) return; await this.g.pasang(k, false); if (!this.on || this.k !== k) return; this.tunggu(false); }
    catch { if (this.on && this.k === k) tulis($('pTeks'), 'Motor ini belum bisa dimuat'); return; }
    this.jam = setTimeout(() => { const U = this.milik(), n = U[(U.indexOf(k) + 1) % U.length]; if (this.on && this.k === k && !this.g.ada(n)) Promise.resolve(this.g.muat(n)).catch(() => {}); }, 700);
  }
  tunggu(ya) { this.siap = !ya; $('pTunggu').hidden = !ya; if (!ya) return; tulis($('pTeks'), 'Memuat…'); const e = $('pTunggu'), j = jenis(this.k); if (e.dataset.j !== j) { e.dataset.j = j; e.querySelector('.slt')?.remove(); e.prepend(siluet(j)); } }
  // ---- the tabs ----
  ubah() { if (!this.on || this.cara === 'awal') return; if (this.tab) return this.selesai(); this.bukaTab(this.akhir); this.g.select($('pTab').querySelector('[aria-pressed=true]')); } // C or Y
  bukaTab(t) { this.tab = this.akhir = t; this.kanan = false; const e = $('pilih'); e.classList.add('ubah'); e.dataset.t = t; for (const b of $('pTab').querySelectorAll('button')) b.setAttribute('aria-pressed', b.value === t); this.isi(); }
  tutupTab() { this.tab = null; const e = $('pilih'); e.classList.remove('ubah'); delete e.dataset.t; for (const b of $('pTab').querySelectorAll('button')) b.setAttribute('aria-pressed', false); }
  selesai() { this.tutupTab(); if (this.on) this.g.select($('pOk')); }
  bahu(d) { if (!this.tab) return this.langkah(0, d); const T = Object.keys(SUDUT); this.bukaTab(T[(T.indexOf(this.tab) + d + T.length) % T.length]); this.g.select($('pTab').querySelector('[aria-pressed=true]')); } // LB, RB
  // arrows and D-pad with a tab open: the button to go to from `el`. The tabs are the first row, every group of choices below is one more; up and down change the row and land on its choice, sideways walks the row.
  arah(el, dx, dy) {
    const lihat = (L) => [...L].filter((b) => b.offsetParent && !b.disabled), R = [lihat($('pTab').querySelectorAll('button')), ...[...$('pUbah').querySelectorAll(`.pU[data-t=${this.tab}] [role=group], .pU[data-t=${this.tab}] .seg`)].map((g) => lihat(g.children)).filter((L) => L.length)];
    const i = R.findIndex((L) => L.includes(el)), kini = (L) => L.find((b) => b.getAttribute('aria-pressed') === 'true') || L[0]; if (i < 0) return kini(R[0]);
    if (dx) { const L = R[i]; return L[Math.min(L.length - 1, Math.max(0, L.indexOf(el) + dx))]; } return kini(R[Math.min(R.length - 1, Math.max(0, i + dy))]);
  }
  atur(key, v) { const k = this.k; this.kanan = key === 'knalpot'; /* the camera goes round to the exhaust while its row is in use */ if (this.g.modifOf(k)[key] === v) return; this.g.setModif(k, { [key]: v }); this.isi(); }
  // what the open tab shows for this bike: the choice made, and only the parts that fit it
  isi() {
    const k = this.k, m = this.g.modifOf(k), c = this.g.cocok(k), tekan = (id, v) => { for (const e of $(id).children) e.setAttribute('aria-pressed', e.dataset.k === String(v)); }, ada = (id, ya) => { $(id).hidden = !ya; $(id).previousElementSibling.hidden = !ya; };
    tekan('pWarna', m.warna); tekan('pLapis', m.lapis); ada('pLapis', m.warna !== 'asli'); tekan('pKaca', m.kaca); tekan('pGuard', m.guard); tekan('pTembak', m.tembak); tekan('pTank', m.tank); tekan('pKnalpot', m.knalpot); ada('pKnalpot', c.knalpot);
    ada('pKaca', c.kaca); ada('pGuard', c.guard); ada('pTembak', c.tembak); ada('pTank', c.tank); $('pKosong').hidden = c.kaca || c.guard || c.tembak || c.tank || c.knalpot;
    tekan('pGuardW', m.warnaGuard); ada('pGuardW', c.guard && !!m.guard); tulis($('pTank').previousElementSibling, VESPA.includes(k) ? 'Rak depan' : 'Tank bag');
    const kotak = !c.boks && KINDS.Boks.some((v) => v[0] === this.g.opt.boks); $('pMuatB').hidden = !kotak; if (kotak) tulis($('pMuatB'), 'Boks tidak muat di motor ini'); $('boks2').hidden = kotak || !$('boks2').children.length; for (const e of $('boks').children) e.style.opacity = !c.boks && e.value === 'Boks' ? 0.5 : ''; // the choice is one for all bikes: it stays, and is only not carried here
    const tas = this.g.opt.bonceng !== TANPA && bisaBonceng(k); if (tas && !kotak && KINDS[Object.keys(KINDS).find((n) => n !== 'Boks' && n !== 'Tanpa' && KINDS[n].some((v) => v[0] === this.g.opt.boks))]) { $('pMuatB').hidden = false; tulis($('pMuatB'), 'Tidak dipasang: tempatnya dipakai penumpang'); } if (tas) for (const e of $('boks').children) if (e.value !== 'Boks' && e.value !== 'Tanpa') e.style.opacity = 0.5; // a soft bag lies where the passenger sits: it stays chosen and is left off as long as somebody rides along
    $('samping').hidden = !c.samping; $('samping2').hidden = !c.samping || !$('samping2').children.length; $('pMuatS').hidden = c.samping; if (!c.samping) tulis($('pMuatS'), 'Tidak muat di motor ini');
  }
  lukis() {
    const k = this.k, b = this.g.BIKES[k], j = jenis(k), L = this.milik(j), S = this.skala; namai($('pNama'), k, b.name); tulis($('pNote'), b.note); tulis($('pKel'), JENIS[j][0]); $('pUrut').textContent = `${L.indexOf(k) + 1}/${L.length}`; const o = $('pLogo'); if (o.dataset.j !== j) { o.dataset.j = j; o.replaceChildren(siluet(j)); }
    { const J = this.jenisnya, satu = this.milik().length < 2; for (const e of $('pJenis').children) e.hidden = !J.includes(e.dataset.j); $('pKiri').hidden = $('pKanan').hidden = satu; }
    for (const e of $('pJenis').children) { const ini = e.dataset.j === j; e.setAttribute('aria-pressed', ini); if (ini) e.scrollIntoView({ block: 'nearest', inline: 'center' }); }
    const angka = [['pTop', b.top / S.top, () => Math.round(b.top * 3.6) + ' km/h'], ['pAcc', b.acc / S.acc, () => koma(b.acc.toFixed(1)) + ' m/s\u00b2'], ['pLin', b.flick / S.flick, '']]; for (const [id, v, t] of angka) { const e = $(id); if (!e.firstChild) e.append(garis(v), document.createElement('b')); e.firstChild.style.setProperty('--v', v.toFixed(3)); tulis(e.lastChild, t); }
    tulis($('pGigi'), b.cvt ? 'Otomatis' : ['{0} gigi', b.gears]); if (this.tab) this.isi(); this.yakin = ''; this.dagang(); this.bandingkan();
  }
  // ---- the comparison ---- at a dealer, at the side of the bike: how far on a full one, what 100 km cost, how long filling up takes, each as a bar against the longest on offer, amber or red where it is poor; for the first bike also its price, the money to start with and one line
  bandingkan() {
    const e = (this.panel ||= (() => { const e = document.createElement('div'); e.id = 'pBanding'; $('pilih').append(e); return e; })()), awal = this.cara === 'awal', on = awal || this.cara === 'dealer'; $('pilih').classList.toggle('awal', awal); $('pilih').classList.toggle('banding', on); if (!on) return;
    const k = this.k, b = banding(k), S = (this.maks ||= {})[this.cara] ||= this.milik().map(banding).reduce((a, q) => ({ km: Math.max(a.km, q.km), biaya: Math.max(a.biaya, q.biaya), lama: Math.max(a.lama, q.lama) })), baris = (ik, n, v, l, x) => { const r = document.createElement('div'), B = document.createElement('i'), u = document.createElement('u'), q = document.createElement('b'); r.className = 'bR'; r.dataset.l = l; r.title = t(n); /* not atribut(): it would keep every row ever made */ if (v != null) { B.className = 'kB'; u.style.transform = `scaleX(${v.toFixed(3)})`; B.append(u); } tulis(q, x); r.append(...[].concat(ik).map((i) => ikon(i)), ...(v != null ? [B] : []), q); return r; };
    const isi = b.listrik ? 'colok' : 'pompa', R = [baris('jauh', 'Jarak sekali isi', b.km / S.km, b.km < 13 ? 2 : b.km < 20 ? 1 : 0, koma(String(b.km)) + ' km'), baris(isi, 'Biaya per 100 km', b.biaya / S.biaya, b.biaya >= 4e5 ? 2 : b.biaya >= 1e5 ? 1 : 0, () => rupiah(Math.round(b.biaya / 1e3) * 1e3) + ' / 100 km'), baris('detik', 'Lama isi penuh', b.lama / S.lama, b.lama > 5 ? 1 : 0, ['{0} {1}', () => koma(String(b.lama)), 'dtk'])];
    if (awal) { const g = baris('jual', 'Harga motor', null, 4, 'Gratis'), m = baris('dompet', 'Uang awal', null, 4, () => '+' + rupiah(MODAL)), d = document.createElement('div'), p = document.createElement('p'); d.className = 'bD'; d.append(g, m); tulis(p, b.listrik ? 'Jarak pendek, isi murah' : 'Jarak jauh, bensin mahal'); R.push(d, p); } e.replaceChildren(...R);
  }
  ambil() { if (!this.on || this.g.karier.g.sibuk() || performance.now() - this.bukaT < 300) return; if (!this.siap) { const e = $('pOk'); e.classList.remove('goyang'); void e.offsetWidth; e.classList.add('goyang'); return; } const k = this.k; this.tutup(); this.g.karier.mulai(k); } // the free first bike: only one that stands there
  // ---- career mode ---- At a dealer every bike is shown; one that is not owned has its price on the button, which buys it, and an owned one can be sold. Both take a second press (yakin). In the garage the line shows what is in the tank and the way to a dealer
  dagang() {
    const K = this.g.karier, on = !!this.cara && this.cara !== 'awal', beli = this.cara === 'dealer', k = this.k, e = $('pOk'), w = e.firstElementChild; $('pKar').hidden = !on; $('pilih').classList.toggle('dagang', on); if (!beli && this.toko) { this.toko = false; $('pKunci').replaceChildren(); e.classList.remove('takbisa'); tulis(w, 'Pilih'); } $('pUang').hidden = !beli; $('pDealer').hidden = beli; if (!on) return;
    const punya = K.punya(k), b = spek(k), T = [ikon(b.listrik ? 'colok' : 'pompa')]; if (punya) { const u = document.createElement('u'), B = document.createElement('i'), v = K.s.punya[k].isi; B.className = 'kB'; u.style.transform = `scaleX(${v.toFixed(3)})`; if (v < 0.25) u.style.background = v < 0.1 ? '#ff4a2e' : '#ffb41f'; B.append(u); T.push(B); } $('pTangki').replaceChildren(...T, document.createTextNode(`${koma(String(b.isi))} ${b.listrik ? 'kWh' : 'L'} \u00b7 ${koma(String(b.km))} km`));
    if (!beli) { $('pJual').hidden = true; const q = K.keDealer(), s = document.createElement('span'); if (q) tulis(s, q.nama || K.jauh(q.d)); $('pDealer').hidden = !q; if (q) $('pDealer').replaceChildren(ikon('dealer'), s); return; }
    this.toko = true; const h = K.harga(k), j = K.hargaJual(k), rp = (n) => () => rupiah(n, 1e6); e.classList.toggle('takbisa', !punya && !(h && K.uang >= h)); $('pKunci').replaceChildren(...(punya ? [] : [ikon('gembok')])); tulis(w, punya ? 'Pilih' : !h ? '\u2013' : this.yakin === 'beli' ? ['Beli {0}?', rp(h)] : rp(h));
    $('pUang').replaceChildren(ikon('dompet'), document.createTextNode(rupiah(K.uang, true))); $('pUang').classList.toggle('utang', K.uang < 0); const q = $('pJual'); q.hidden = !j; if (j) tulis(q.querySelector('span'), this.yakin === 'jual' ? ['Jual {0}?', rp(j)] : rp(j));
  }
  ya(apa) { const now = performance.now(); if (this.yakin === apa && now - this.yakinT > 250) { this.yakin = ''; return true; } if (this.yakin !== apa) { this.yakin = apa; this.yakinT = now; } this.dagang(); return false; } // the second press counts, a double click does not
  boleh() { const K = this.g.karier, k = this.k, h = K?.harga(k), e = $('pOk'); if (!this.cara || K.punya(k)) return true; if (this.cara !== 'dealer') return false; if (!h || K.uang < h) { e.classList.remove('goyang'); void e.offsetWidth; e.classList.add('goyang'); return false; } return this.ya('beli') && K.beli(k); }
  jual() { const K = this.g.karier; if (!this.on || this.tab || this.cara !== 'dealer' || !K.hargaJual(this.k)) return; if (this.ya('jual') && K.jual(this.k)) { this.lama = K.s.motor; this.dagang(); this.rumah(); } }
  // called for every picture while the screen is open: the bike alone, larger than in the start menu, above the text. An open tab turns the camera to the part of the bike it changes.
  kamera(camera, P, putar, tanah) {
    const pipa = this.tab === 'modif' && this.kanan, ke = pipa ? SUDUT_KNALPOT : SUDUT[this.tab] ?? SUDUT.warna, beda = ke - this.a; this.a += (beda - 2 * Math.PI * Math.round(beda / (2 * Math.PI))) * 0.07; /* the short way round */ const tuju = pipa ? 0.42 - (1 - ($('pJenis').getBoundingClientRect().bottom + $('pTab').getBoundingClientRect().top) / innerHeight) * 4.1 * 0.31 * Math.max(1, (1.45 * innerHeight) / innerWidth) : 0.3; this.y += (tuju - this.y) * 0.07; /* the exhaust sits low: on a phone the rows would cover it, so the middle of the free part of the screen looks at it */ const a = P.yaw + this.a + putar, r = 4, l = innerWidth / innerHeight; camera.fov = 2 * Math.atan(0.31 * Math.max(1, 1.45 / l)) * 180 / Math.PI;
    camera.position.set(P.x + Math.sin(a) * r, Math.max(P.y + 1.2, tanah(P.x + Math.sin(a) * r, P.z + Math.cos(a) * r) + 0.7), P.z + Math.cos(a) * r); camera.lookAt(P.x, P.y + this.y, P.z);
    if (this.panel?.offsetWidth && !this.tab && l > 1) { const d = camera.position.distanceTo(_p.set(P.x, P.y + this.y, P.z)); camera.translateX((this.panel.offsetWidth / innerHeight) * Math.tan((camera.fov * Math.PI) / 360) * d); } /* the comparison covers the right side: the bike stands in the middle of what is left */
  }
}

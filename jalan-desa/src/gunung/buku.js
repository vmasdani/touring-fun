// The travel book (screen #buku): what the rider has found so far, area by area. The places come from the list `found` of main.js; this file adds the day a place was found, the tunnels and ferries ridden, the circuits lapped and the distance ridden, a stamp for an area with every place found, and a title for the share of everything found.
// Nothing in the game is locked by it. Everything is kept in the same local storage as the options: kapan (place id: day as 20261228), lewat (links as 'a,b'), putar (circuit ids), km (metres: '' in all, a_<area>, b_<bike>).
import { t, tulis, koma, bahasa } from './bahasa.js';
const GELAR = [[0, 'Pemula'], [0.1, 'Pelancong'], [0.3, 'Penjelajah'], [0.6, 'Petualang'], [1, 'Legenda Touring']]; // title from this share of all there is to find
const buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; };
const hariIni = () => { const d = new Date(); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); }, tanggal = (n) => new Date(Math.floor(n / 10000), (Math.floor(n / 100) % 100) - 1, n % 100).toLocaleDateString(bahasa === 'en' ? 'en-GB' : 'id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
export const kunci = (a, b) => [a, b].sort().join();
// daerah: [{ id, nama, pendek, tempat: [place], sirkuit: [{ id, nama }] }] in the order of the area buttons; tautan: [[area id, area id, by sea]]; di(): area id of the rider now; motor(): key of the bike
export class Buku {
  constructor({ store, found, daerah, tautan, di, motor }) {
    Object.assign(this, { store, found, daerah, tautan, di, motor, m: 0, tunda: 0 }); this.kapan = store.get('kapan', {}); this.km = store.get('km', {}); this.rumah = new Map(); for (const d of daerah) for (const p of d.tempat) this.rumah.set(p.id, d);
    const jalan = new Set(tautan.map(([a, b]) => kunci(a, b))), lintas = new Set(daerah.flatMap((d) => d.sirkuit.map((s) => s.id))); this.lewatS = new Set(store.get('lewat', []).filter((k) => jalan.has(k))); this.putarS = new Set(store.get('putar', []).filter((k) => lintas.has(k))); this.tingkat = this.gelar().i;
  }
  // [found, all] of one area's places; of everything: places, links, circuits
  bagian(id) { const d = this.daerah.find((q) => q.id === id); return d ? [d.tempat.filter((p) => this.found.has(p.id)).length, d.tempat.length] : [0, 0]; }
  lengkap(id) { const [n, N] = this.bagian(id); return N > 0 && n === N; }
  hitung() { const tempat = [0, 0]; for (const d of this.daerah) { const [n, N] = this.bagian(d.id); tempat[0] += n; tempat[1] += N; } const jalan = [this.lewatS.size, this.tautan.length], putar = [this.putarS.size, this.daerah.reduce((n, d) => n + d.sirkuit.length, 0)]; return { tempat, jalan, putar, cap: [this.daerah.filter((d) => this.lengkap(d.id)).length, this.daerah.length], n: tempat[0] + jalan[0] + putar[0], N: tempat[1] + jalan[1] + putar[1] }; }
  gelar() { const { n, N } = this.hitung(), perlu = (f) => Math.ceil(f * N); let i = 0; while (i + 1 < GELAR.length && n >= perlu(GELAR[i + 1][0])) i++; const L = GELAR[i + 1]; return { i, nama: GELAR[i][1], lanjut: L ? L[1] : null, kurang: L ? perlu(L[0]) - n : 0, n, N }; }
  // news after something was found: a list of [title, text] for toasts. A new title comes last
  naik(L) { const g = this.gelar(); if (g.i > this.tingkat) L.push(['Gelar baru', g.nama]); this.tingkat = g.i; return L; }
  temu(p) { const L = [], d = this.rumah.get(p.id); if (!this.kapan[p.id]) { this.kapan[p.id] = hariIni(); this.store.set('kapan', this.kapan); } if (d && this.lengkap(d.id)) L.push(['Daerah lengkap', ['Cap {0} masuk buku perjalanan', d.pendek]]); return this.naik(L); }
  lewat(a, b) { const k = kunci(a, b); if (this.lewatS.has(k) || !this.tautan.some(([p, q]) => kunci(p, q) === k)) return []; this.lewatS.add(k); this.store.set('lewat', [...this.lewatS]); return this.naik([['Rute baru', ['{0} dari {1} terowongan dan feri', this.lewatS.size, this.tautan.length]]]); }
  putar(id) { const s = this.daerah.flatMap((d) => d.sirkuit).find((q) => q.id === id); if (!s || this.putarS.has(id)) return []; this.putarS.add(id); this.store.set('putar', [...this.putarS]); return this.naik([['Sirkuit baru', ['Putaran penuh pertama di {0}', s.nama]]]); }
  // metres ridden: booked on the area and the bike every 200 m, written to storage every 2 km and when the page is left
  jalan(m) { this.m += m; if (this.m < 200) return; const a = this.di(), b = this.motor(), k = this.km; k[''] = (k[''] || 0) + this.m; k['a_' + a] = (k['a_' + a] || 0) + this.m; k['b_' + b] = (k['b_' + b] || 0) + this.m; this.tunda += this.m; this.m = 0; if (this.tunda > 2000) this.simpan(); }
  simpan() { if (!this.tunda) return; this.tunda = 0; for (const k in this.km) this.km[k] = Math.round(this.km[k]); this.store.set('km', this.km); }
  jarak(k = '') { return koma(((this.km[k] || 0) / 1000).toFixed((this.km[k] || 0) < 99950 ? 1 : 0)) + ' km'; }
  // takes in a save that was fetched (simpanan.js): what is found, the days, links, circuits and distances are replaced, in storage too. kenal(link, circuit): does this version of the game have it?
  kenal(k, id) { return id ? this.daerah.some((d) => d.sirkuit.some((s) => s.id === id)) : this.tautan.some(([a, b]) => kunci(a, b) === k); }
  muat({ found, kapan, lewat, putar, km }) { this.found.clear(); for (const id of found) this.found.add(id); this.kapan = kapan; this.km = km; this.lewatS = new Set(lewat.filter((k) => this.kenal(k))); this.putarS = new Set(putar.filter((k) => this.kenal(null, k))); this.m = this.tunda = 0; this.tingkat = this.gelar().i; for (const [k, v] of [['found', [...this.found]], ['kapan', kapan], ['lewat', [...this.lewatS]], ['putar', [...this.putarS]], ['km', km]]) this.store.set(k, v); }
  // one line for the start menu and the map screen
  ringkas() { const g = this.gelar(); return ['{0}: {1} dari {2} ditemukan', g.nama, g.n, g.N]; }
  // ---------- the screen ----------
  // fills #buku and shows the area `id`; pilih(button) is select() of main.js. The area buttons show their page when they get the selection
  buka({ gelar, angka, daftar, isi }, id, tunjuk) {
    const h = this.hitung(), g = this.gelar(); this.simpan(); tulis(gelar, g.lanjut ? ['{0}. {1} lagi menuju {2}', g.nama, g.kurang, g.lanjut] : g.nama);
    angka.replaceChildren(...[['Tempat', h.tempat], ['Terowongan dan feri', h.jalan], ['Sirkuit', h.putar], ['Cap daerah', h.cap]].map(([k, [n, N]]) => buat('span', n === N ? 'ada' : '', kata('span', '', k), buat('b', '', n + '/' + N))), buat('span', '', kata('span', '', 'Jarak'), buat('b', '', this.jarak())));
    daftar.replaceChildren(...this.daerah.map((d) => { const [n, N] = this.bagian(d.id), b = buat('button', n === N ? 'cap' : '', kata('b', '', d.pendek), buat('span', '', n + '/' + N)); b.dataset.id = d.id; b.style.setProperty('--p', (N ? (n / N) * 100 : 0) + '%'); b.onpick = b.onfocus = b.onclick = () => { if (this.kini === d.id) return; this.kini = d.id; for (const q of daftar.children) q.setAttribute('aria-pressed', q === b); this.halaman(isi, d); }; return b; }));
    this.kini = null; const b = [...daftar.children].find((q) => q.dataset.id === id) || daftar.firstElementChild; b.onpick(); tunjuk?.(b);
  }
  halaman(isi, d) {
    const [n, N] = this.bagian(d.id), penuh = n === N, baris = (x, ada, ket) => buat('div', 'bkB' + (ada ? ' ada' : ''), kata('b', '', x), kata('span', '', ket));
    const tempat = d.tempat.map((p) => { const ada = this.found.has(p.id), e = buat('div', 'bkT' + (ada ? ' ada' : ''), kata('b', '', ada ? p.name : '???'), kata('span', '', ada ? p.note : 'Belum ditemukan')); if (ada && this.kapan[p.id]) e.append(buat('i', '', tanggal(this.kapan[p.id]))); return e; });
    const jalan = this.tautan.filter(([a, b]) => a === d.id || b === d.id).map(([a, b, laut]) => { const ke = this.daerah.find((q) => q.id === (a === d.id ? b : a)), ada = this.lewatS.has(kunci(a, b)); return baris([laut ? 'Feri ke {0}' : 'Terowongan ke {0}', ke ? ke.pendek : ''], ada, ada ? 'sudah dilewati' : 'belum dilewati'); });
    const lintas = d.sirkuit.map((s) => { const ada = this.putarS.has(s.id); return baris(s.nama, ada, ada ? 'satu putaran penuh' : 'belum ada putaran penuh'); });
    isi.replaceChildren(buat('div', 'bkJ', kata('h3', '', d.nama), kata('span', '', ['{0} dari {1} tempat', n, N]), ...(penuh ? [kata('em', 'capT', 'Lengkap')] : [])), buat('div', 'bkG', ...tempat), ...(jalan.length ? [kata('h4', '', 'Terowongan dan feri'), buat('div', 'bkG', ...jalan)] : []), ...(lintas.length ? [kata('h4', '', 'Sirkuit'), buat('div', 'bkG', ...lintas)] : []), kata('p', 'bkK', ['Jarak di daerah ini: {0}', this.jarak('a_' + d.id)])); isi.scrollTop = 0;
  }
}

// Career mode: money, owned bikes, fuel or charge, and the energy of the rider. The stored option `mode` chooses between `santai` (casual: nothing in this file does anything) and `karier`.
// Everything of the career is one entry `karier` of the stored settings (see baru()). Every change of the balance goes through ubah(amount, reason), which also writes the ledger; nothing else may write it.
// main.js calls jalan() in every step of the ride, hud() for every picture, aksi() for the action prompt, and temu(), lewat(), putar(), lompat() when a place, a link, a lap or a jump happened. The panels (screen #karier) have four views: awal (the free first bike), titik (services), kosong (empty tank), pesan (a card after a tow or after passing out).
// What a place offers is the table TITIK of lists of LAYANAN: a later stage (jobs, events) adds a service there, with an icon, a name and what it costs and does.
import { X, Z, siteAt, SITES, DEALER, parentOf } from './terrain.js';
import { JENIS, jenis, siluet, LISTRIK } from './siluet.js';
import { t, tulis, atribut, koma, saat } from './bahasa.js';
import { rute } from './arah.js';
import { jarakNyata, gerbang, NYATA } from './pindah.js';
import { rapi, rakitSpek, biaya, nilai, bengkelKarier, MAKS } from './bengkel.js';
const $ = (id) => document.getElementById(id), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; };

// ---------- numbers ----------
export const HARGA = { grand: 4, win: 5, revo: 7, jupiterz: 8, suprax: 9, kirana: 6, ybr: 10, cub: 12, sonic: 14, mxking: 20, supragtr: 19, satria: 22, mio: 5, beat: 8, vino: 14, vario: 16, skywave125: 7, aerok: 24, nmax: 28, pcx: 30, srgt: 32, skywave: 35, xmax: 60, forza: 75, xadv: 450, volta: 5, raya: 7, gesits: 8, kurir: 9, siam: 10, foxr: 14, alva: 18, fox350: 18, tx3000: 20, ola: 22, cervo: 26, omo: 34, fox500: 40, pulsar: 12, thunder: 9, tiger: 14, cb125: 15, bros: 22, ninjar: 24, rxk: 28, xsr: 30, cb150x: 30, ninjarr: 30, mt: 32, xsrcafe: 33, r15v2: 28, r15: 36, cbrkyj: 38, cbr: 45, vstrom: 50, cb: 55, versys: 58, bandit: 60, r3: 65, sprint: 35, ss180: 60, es2: 90, naked: 220, zx6r: 280, iron: 300, gs: 550, glide: 650, wing: 750 }; // million rupiah; a bike that is missing here is not for sale
// [litres or kWh, km on a full one] by kind, and bikes that differ. Sizes and distances are real ones since 2027-01-02 (kilometres as shown, NYATA of pindah.js): petrol by what a bike of that class really uses (an underbone about 50 km on a litre, a big tourer under 20), electric by what the maker of each says (docs/AGENT_GUIDE.md has the sources)
const TANGKI = { bebek: [4, 200], skuter: [5, 225], maxi: [8, 300], listrik: [2.8, 110], harian: [12, 480], klasik: [9, 315], cruiser: [18, 325], naked: [12, 360], fairing: [13, 360], trail: [12, 360] };
const KHUSUS = { mio: [4.2, 200], beat: [4.2, 230], cub: [3.7, 220], satria: [4.9, 190], sonic: [4, 170], sprint: [7, 270], ss180: [8, 220], aerok: [5.5, 220], nmax: [7, 280], forza: [12, 360], xmax: [13, 390], skywave: [12, 340], srgt: [12, 400], xadv: [13, 350], win: [9, 400], rxk: [9.5, 240], ninjar: [10.8, 240], ninjarr: [10.8, 240], es2: [14, 350], naked: [14, 250], zx6r: [17, 290], iron: [12.5, 250], glide: [22.7, 380], wing: [21, 350], gs: [20, 400], vstrom: [17, 510], versys: [17, 470], volta: [2.7, 120], siam: [2.7, 110], gesits: [2.9, 100], raya: [2.9, 120], kurir: [2.9, 110], foxr: [3.7, 130], alva: [5.4, 140], fox350: [3.7, 130], tx3000: [3.4, 120], cervo: [3.6, 125], ola: [4, 135], omo: [5.4, 160], fox500: [3.9, 130] }; // the electric ones: the maker's range, with both battery packs where two fit
export { NYATA };
export const spek = (k) => { const [isi, km] = KHUSUS[k] || TANGKI[jenis(k)]; return { isi, km, listrik: LISTRIK.includes(k) }; };
const MODAL = 5e5, LANTAI = -2e5, AWAL = ['grand', 'mio', 'volta'], JUAL = 0.6, BENSIN = 1e4, LISTRIK_KWH = 2500, ECERAN = 13e3, TUKAR = 15e3, DEREK = 75e3, PINGSAN = 5e4, DORONG = 400 /* m */, TAHAN = 28 * 60 /* seconds of riding from full energy to none */, GAS = 0.2 /* this much more is used at full throttle */, DEKAT = 5 /* m round the forecourt */;
const BAYAR = { tempat: 25e3, lewat: 5e4, putar: 1e5, cap: 25e4 }, KUNING = 0.25, MERAH = 0.1, SEJAK = 150; // SEJAK: metres to ride after a jump before a place counts as reached by riding
export const BATAS = 99_999_999_999; // rupiah: the most a balance can be, so that an edited save neither overflows a sum nor leaves its box on the screen
export const rupiah = (n, pendek) => { const a = Math.abs(n), s = n < 0 ? '-' : ''; return pendek && a >= 9995e5 ? s + 'Rp ' + koma(String(a >= 1e10 ? Math.round(a / 1e9) : Math.round(a / 1e8) / 10)) + ' ' + t('M') /* miliar */ : pendek && a >= (pendek === true ? 1e7 : pendek) ? s + 'Rp ' + koma(String(a >= 1e8 ? Math.round(a / 1e6) : Math.floor(a / 1e5) / 10)) + ' ' + t('jt') : s + 'Rp ' + String(Math.round(a)).replace(/\B(?=(\d{3})+$)/g, '.'); };
const tingkat = (v) => (v < MERAH ? 2 : v < KUNING ? 1 : 0);
// The condition of a gauge in five steps, for the colour of its bar and for its word on the phone (hp.js): 4 and 3 green, 2 yellow, 1 amber (below KUNING), 0 red (below MERAH). Colour and word only: what the game does about a low gauge still goes by tingkat()
export const kondisi = (v) => (v < MERAH ? 0 : v < KUNING ? 1 : v < 0.5 ? 2 : v < 0.75 ? 3 : 4);
export const KONDISI = { isi: ['Sekarat', 'Hampir habis', 'Tinggal sedikit', 'Banyak', 'Penuh'], tenaga: ['Bahaya', 'Lemas', 'Lelah', 'Masih kuat', 'Fit'] };

// ---------- icons ---------- line drawings in a box of 24, in the colour of the text
const IKON = {
  dompet: '<path d="M16.500 7V4H5.500A2 2 0 0 0 3.500 6v11.500a2 2 0 0 0 2 2H20.500V7.500h-15M20.500 11.500H16a2 2 0 0 0 0 4h4.500"/>', pompa: '<path d="M5 20V5.500A1.500 1.500 0 0 1 6.500 4h6A1.500 1.500 0 0 1 14 5.500V20M3 20.500h13M14 11.500h1a1.500 1.500 0 0 1 1.500 1.500v3a1.800 1.800 0 0 0 3.600 0V9l-3-3.500"/><path fill="currentColor" stroke="none" d="M7 6.500h5v4H7z"/>',
  baterai: '<path d="M2.500 7h16.500v10H2.500zM21.700 10.300v3.400"/><path fill="currentColor" stroke="none" d="M12 8.200l-4.500 4.600h2.900l-1 3.200 4.600-4.800h-3z"/>', colok: '<path d="M9 2.500v5M15 2.500v5M12 16.500v5"/><path fill="currentColor" d="M6.500 8h11v3a5.500 5.500 0 0 1-11 0z"/>',
  mangkuk: '<path d="M9 7.500q1.500-1.700 0-4M14.500 7.500q1.500-1.700 0-4M9 20.500h6"/><path fill="currentColor" d="M3.500 11.500h17a8.500 7 0 0 1-17 0z"/>', nasi: '<path d="M4.500 13q0-7.500 7.500-7.500t7.500 7.500M9 10h.01M12.500 8.700h.01M15 10.800h.01"/><path fill="currentColor" d="M2.500 13.500h19l-3.300 6.500H5.800z"/>', roti: '<path d="M5 19.500V11C2.500 9.500 3.300 5 7 5h10c3.700 0 4.500 4.500 2 6v8.500z"/><path d="M9.500 9.500v3.500M14.500 9.500v3.500"/>',
  air: '<path d="M10 2.800h4V6l2.300 3v11a1.200 1.200 0 0 1-1.200 1.200H8.900A1.200 1.200 0 0 1 7.700 20V9L10 6z"/><path d="M7.700 12.500q2.200-1.600 4.300 0t4.300 0"/>', kopi: '<path d="M5 9.500h11.500V15a4.500 4.500 0 0 1-4.500 4.500H9.500A4.500 4.500 0 0 1 5 15zM16.500 11H18a2.300 2.300 0 0 1 0 4.700h-1.700M8.700 6.500q1.200-1.300 0-3M12.700 6.500q1.200-1.300 0-3"/>',
  rehat: '<path fill="currentColor" d="M18.500 15.500A8 8 0 1 1 9.500 4.500a6.500 6.500 0 0 0 9 11z"/><path d="M15 3.500h5l-5 6h5"/>', botol: '<path d="M10 2.800h4v4l3 3.500V20a1.200 1.200 0 0 1-1.200 1.200H8.200A1.200 1.200 0 0 1 7 20v-9.700l3-3.500z"/><path fill="currentColor" stroke="none" d="M8.500 13h7v6.700h-7z"/>',
  tukar: '<path d="M8.300 8h7.400v10.500H8.300zM10.500 8V5.800h3V8M3.500 12a8.500 8.500 0 0 1 2.300-5.800M2.800 5.600l3.200.3.100 3.200M20.500 12.500a8.500 8.500 0 0 1-2.300 5.800M21.200 18.900l-3.200-.3-.1-3.200"/><path fill="currentColor" stroke="none" d="M12.700 9.300l-3 4h2l-.6 3.400 3.200-4.200h-2z"/>',
  dorong: '<circle cx="5.500" cy="4.500" r="2"/><path d="M5.500 9L4 14.500 2.500 20.500M4 14.500l3 2.500v3.500M5.700 9.500l5.800 1.500"/><circle cx="12.300" cy="17.800" r="2.700"/><circle cx="20" cy="17.800" r="2.700"/><path d="M12.300 17.800l3-4.300h3l1.700 4.300M18.300 13.500l-1-3h-2"/>', derek: '<path d="M7.300 17.500h6.400M18 17.500h3.500v-4.300H10.500L8 8.500H2.500v9H3M10.500 13.200V8.500M11.500 13L19 4.500v4.700"/><circle cx="5.200" cy="17.800" r="2.100"/><circle cx="15.900" cy="17.800" r="2.100"/>',
  gembok: '<path fill="currentColor" d="M5.500 11h13v9.500h-13z"/><path d="M8.500 11V7.500a3.500 3.500 0 0 1 7 0V11"/>', jual: '<path d="M3.500 3.500H11l9.500 9.500-7.500 7.500L3.500 11z"/><circle cx="7.700" cy="7.700" r="1.300"/>',
};
export const tambahIkon = (o) => Object.assign(IKON, o); // more icons, from tugas.js
Object.assign(IKON, { // the dealer, the garage
  dealer: '<path d="M2.500 9.500L5 4h14l2.500 5.500M4 9.500v11h16v-11"/><circle cx="8.300" cy="16.500" r="1.700"/><circle cx="15.700" cy="16.500" r="1.700"/><path d="M8.300 16.500l2.200-3h3l2.200 3M13.500 13.500l-.8-2.200h-1.500"/>', garasi: '<path d="M2.500 10L12 3.500 21.500 10M4.500 9v11.500h15V9M7.500 20.500V12h9v8.500M7.500 15h9M7.500 18h9"/>',
});
export const ikon = (n, c = '') => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); for (const [a, v] of Object.entries({ class: 'ik ' + c, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'aria-hidden': 'true' })) s.setAttribute(a, v); s.innerHTML = IKON[n]; return s; };

// ---------- marks on the maps ---------- small plates with a light shape, for the small map of the HUD and the large map. One entry per kind of mark: what is filled and what is a line, in a box of 24, few and thick parts because they are read at 12 to 16 px; kata: the word in the legend. A new kind (a parcel, a passenger) is one more entry here, and its places go into Karier.tandaLain
export const TANDA = {
  pompa: { kata: 'Bensin', isi: 'M4 3.500h10.500V20.500H4zM6.700 6.300v4h5v-4z', garis: 'M14.500 11.500h2v5.500q0 1.500 1.700 1.500t1.700-1.500V8.500L17 5.500' }, colok: { kata: 'Cas', isi: 'M5 8h14v4a7 6 0 0 1-14 0z', garis: 'M9 3.500v5M15 3.500v5M12 17v4.500' },
  dealer: { kata: 'Dealer', isi: 'M1.500 8h7l2.500 2h3l1-3.500h-2.500V4h5.500l3 9-3.500.500-3 4h-5L7 13 1.500 12.500z', garis: 'M9.300 17.800a3.400 3.400 0 1 1-6.800 0a3.400 3.400 0 1 1 6.800 0M21.800 17.800a3.400 3.400 0 1 1-6.800 0a3.400 3.400 0 1 1 6.800 0' },
  toko: { kata: 'Toko', isi: 'M4 3.500h16l2.500 7.500h-21zM4 13h16v8h-4.500v-5.500h-5V21H4z' }, mangkuk: { kata: 'Warung', isi: 'M2.500 11.500h19a9.500 8 0 0 1-19 0zM8 20h8v2H8z', garis: 'M9 8.500q2-2.300 0-5M15 8.500q2-2.300 0-5' },
  // jobs (tugas.js): one mark for each kind, then where the next point of the job is, and the sign to turn round
  paket: { kata: 'Paket', isi: 'M2 4h20v4.500H2zM3.500 10h17v10.500h-17zM9 12v2.500h6V12z' }, makanan: { kata: 'Antar makanan', isi: 'M3 16a9 9 0 0 1 18 0zM2 17.800h20v2.700H2zM10.300 3.300h3.400v3.200h-3.400z' }, ojek: { kata: 'Ojek', isi: 'M2.500 14a9.500 9.500 0 0 1 19-1v3.500h-8.500l-1.500 4H6a3.500 3.500 0 0 1-3.500-3.500zM12.500 9.500v3.500h6q-.7-3.200-3.200-3.500z' },
  hilang: { kata: 'Barang hilang', isi: 'M9 8.700h2.600v2.600H9z', garis: 'M4 10a6.200 6.200 0 1 0 12.400 0a6.200 6.200 0 1 0-12.400 0M15 15l6 6' }, beli: { kata: 'Titip beli', isi: 'M4 8h16l1 13H3z', garis: 'M8.500 8V6.500a3.500 3.500 0 0 1 7 0V8' }, foto: { kata: 'Foto', isi: 'M2 7h5.500L9 4h6l1.500 3H22v13H2zM12 9.300a4 4 0 1 0 0 8 4 4 0 0 0 0-8z' }, tolong: { kata: 'Tolong', isi: 'M5 8h10.500l3.500 3.500V21.500H5zM8 12.500v5.500h2.500v-5.500zM6.500 3h7v3.500h-7z' },
  tujuan: { kata: 'Tujuan', isi: 'M12 1.500a8 8 0 0 1 8 8C20 15.500 12 23 12 23S4 15.500 4 9.500a8 8 0 0 1 8-8zM12 6.300a3.200 3.200 0 1 0 0 6.400 3.200 3.200 0 0 0 0-6.400z' }, balik: { kata: 'Putar balik', isi: 'M12 14h9.500L16.800 21z', garis: 'M6 21V9.500a5.300 5.300 0 0 1 10.700 0V14' },
};
Object.assign(TANDA, { // what a jump on the map costs: money, a ferry, and an area where the rider has not been
  koin: { kata: 'Ongkos', isi: 'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zM12 4.500a7.500 7.500 0 1 1 0 15 7.500 7.500 0 0 1 0-15zM12 6.300a5.700 5.700 0 1 0 0 11.400 5.700 5.700 0 0 0 0-11.400zM10.800 9h2.400v6h-2.400z' }, feri: { kata: 'Feri', isi: 'M1.500 12.500h21L19 18.500H5zM5.500 7.500h13v4h-13zM12.500 3h3.500v3.500h-3.500z', garis: 'M3 21.500q2.200-1.500 4.500 0t4.500 0 4.500 0 4.500 0' }, kunci: { kata: 'Belum pernah ke sana', isi: 'M5 11h14v10H5z', garis: 'M8.500 11V7.500a3.500 3.500 0 0 1 7 0V11' },
});
for (const [n, q] of Object.entries(TANDA)) IKON['t_' + n] = `<path fill="currentColor" stroke="none" fill-rule="evenodd" d="${q.isi}"/>` + (q.garis ? `<path d="${q.garis}"/>` : ''); // the same shapes as icons for the panels
const PLAT = [['#171d19', '#f1f3ec', 'rgba(255,255,255,.75)'], ['#ffb41f', '#10150f', '#10150f'], ['#dc2f14', '#fff', '#fff']], cap = {}; PLAT.push(['#2f8dff', '#fff', '#fff']); /* 3: the next point of the job */ // plate, shape, rim for a quiet mark, an amber and a red one; cap: every mark is drawn once and then stamped
// draws the marks L (keys of TANDA, side by side) round x, y; r: half the height of a plate in pixels of the canvas, l: 0 quiet, 1 amber, 2 red (those are drawn larger)
export function capTanda(g, L, x, y, r, l = 0) {
  if (l) r *= 1.4; r = Math.round(r); const key = L.join() + r + '_' + l, c = (cap[key] ||= (() => { const c = document.createElement('canvas'), h = r * 2, q = c.getContext('2d'), [dasar, isi, tepi] = PLAT[l], w = h * L.length - (L.length - 1) * r * 0.3; c.width = w + 4; c.height = h + 4; q.fillStyle = dasar; q.fillRect(1, 1, w + 2, h + 2); q.lineWidth = 2; q.strokeStyle = tepi; q.strokeRect(1, 1, w + 2, h + 2); L.forEach((n, i) => { q.save(); q.translate(2 + i * r * 1.7 + r * 0.2, 2 + r * 0.2); q.scale((r * 1.6) / 24, (r * 1.6) / 24); q.fillStyle = q.strokeStyle = isi; q.lineWidth = 2.6; q.lineCap = q.lineJoin = 'round'; q.fill(new Path2D(TANDA[n].isi), 'evenodd'); if (TANDA[n].garis) q.stroke(new Path2D(TANDA[n].garis)); q.restore(); }); return c; })()); g.drawImage(c, Math.round(x - c.width / 2), Math.round(y - c.height / 2));
}

// A mark that falls on the dot of a place stands above that dot, so that both show. T: x, y, radius of n dots, one after the other; W, w: half the width and height of the plate; putar: the map turns, so the test is a circle (a mark must not hop while it does); batas(x, y): is there no room above? NAIK keeps the plates moved for this picture, so that two on one dot stand over each other. Returns the new y, and its x in naikX
const NAIK = new Float64Array(160); let naikN = 0, naikX = 0;
function atasTitik(T, n, x, y, W, w, putar, batas) {
  naikX = x; let b = -1, d = 1e9; for (let i = 0; i < n; i++) { const q = i * 3, dx = Math.abs(T[q] - x), dy = Math.abs(T[q + 1] - y), e = putar ? Math.hypot(dx, dy) - Math.hypot(W, w) * 0.95 : Math.hypot(Math.max(0, dx - W), Math.max(0, dy - w)), f = dx * dx + dy * dy; if (e < T[q + 2] && f < d) { d = f; b = q; } } if (b < 0) return y;
  const arah = batas(T[b], T[b + 1] - T[b + 2] - w * 2) ? 1 : -1; x = naikX = T[b]; y = T[b + 1] + arah * (T[b + 2] + w + 1);
  for (let k = 0, lagi = true; lagi && k < 4; k++) { lagi = false; for (let i = 0; i < n; i++) { const q = i * 3; if (Math.hypot(Math.max(0, Math.abs(T[q] - x) - W), Math.max(0, Math.abs(T[q + 1] - y) - w)) < T[q + 2]) { y = T[q + 1] + arah * (T[q + 2] + w + 1); lagi = true; } } for (let i = 0; i < naikN; i += 4) if (Math.abs(NAIK[i] - x) < W + NAIK[i + 2] && Math.abs(NAIK[i + 1] - y) < w + NAIK[i + 3]) { y = NAIK[i + 1] + arah * (NAIK[i + 3] + w + 1); lagi = true; } }
  if (naikN < 160) { NAIK[naikN] = x; NAIK[naikN + 1] = y; NAIK[naikN + 2] = W; NAIK[naikN + 3] = w; naikN += 4; } return y;
}

// ---------- what a place offers ----------
// hitung(k) tells what one press would do now: { ukur: 'isi' (tank or battery) or 'tenaga', ke: the level after it, harga, kredit: given although the money is missing, bisa, info, lama: seconds the gauge takes }
const makan = (ik, nama, harga, naik) => ({ ikon: ik, nama, sebab: 'makan', hitung: (k) => { const murah = k.uang < 4e3 && harga === 4e3 && k.tenaga < MERAH; return { ukur: 'tenaga', ke: Math.min(1, k.tenaga + naik), harga, kredit: murah, bisa: k.tenaga < 0.99 && (k.uang >= harga || murah), lama: 0.7 }; } }); // the cheapest help is given on credit to a hungry rider without money
const LAYANAN = {
  bensin: { ikon: 'pompa', nama: 'Bensin', sebab: 'bensin', untuk: (b) => !b.listrik, hitung: (k) => k.takar(BENSIN, 'L', 3.5) },
  cas: { ikon: 'colok', nama: 'Cas', sebab: 'cas', untuk: (b) => b.listrik, hitung: (k) => k.takar(LISTRIK_KWH, 'kWh', 8) },
  eceran: { ikon: 'botol', nama: 'Bensin eceran', sebab: 'bensin', untuk: (b) => !b.listrik, hitung: (k) => { const b = k.spek(), utang = k.uang < ECERAN && k.isi < MERAH; return { ukur: 'isi', ke: Math.min(1, k.isi + 1 / b.isi), harga: ECERAN, kredit: utang, bisa: k.isi < 1 - 0.3 / b.isi && (k.uang >= ECERAN || utang), info: '1 L', lama: 1 }; } },
  tukar: { ikon: 'tukar', nama: 'Tukar baterai', sebab: 'baterai', untuk: (b) => b.listrik, hitung: (k) => { const utang = k.uang < TUKAR && k.isi < MERAH; return { ukur: 'isi', ke: 1, harga: TUKAR, kredit: utang, bisa: k.isi < 0.98 && (k.uang >= TUKAR || utang), lama: 0.5 }; } },
  nasi: makan('nasi', 'Nasi bungkus', 15e3, 1), roti: makan('roti', 'Roti', 8e3, 0.4), air: makan('air', 'Air minum', 4e3, 0.15), kopi: makan('kopi', 'Kopi', 5e3, 0.2),
  istirahat: { ikon: 'rehat', nama: 'Istirahat', hitung: (k) => ({ ukur: 'tenaga', ke: Math.max(k.tenaga, Math.min(0.5, k.tenaga + 0.25)), harga: 0, bisa: k.tenaga < 0.495, lama: 0.7 }), gelap: 0.5 }, // gelap: a dark screen, and the clock goes on by so many hours. Rest alone never lifts the energy above one half
};
// what a bike costs and gives, for the comparison in the bike screen (pilih.js): { isi, km, listrik } of spek, biaya: rupiah for 100 km, lama: seconds the gauge takes from empty to full at ESPEBEU, harga: of the bike. Read from the service itself, so a changed price shows here too
export const banding = (k, b = spek(k)) => { const u = LAYANAN[b.listrik ? 'cas' : 'bensin'].hitung({ takar: (harga, satuan, penuh) => ({ harga, penuh }) }); return { ...b, biaya: (b.isi / b.km) * 100 * u.harga, lama: u.penuh, harga: (HARGA[k] || 0) * 1e6 }; };
export { AWAL, MODAL };
Object.assign(IKON, { jauh: '<circle cx="5" cy="18.500" r="2.500"/><path d="M7.500 18.500H16a3.500 3.500 0 0 0 0-7H9a3.500 3.500 0 0 1 0-7h3"/><path fill="currentColor" stroke="none" d="M18 1a4 4 0 0 1 4 4c0 2.500-4 6-4 6s-4-3.500-4-6a4 4 0 0 1 4-4z"/>', detik: '<circle cx="12" cy="13.500" r="7.500"/><path d="M12 9.500v4l2.500 2M9.500 2.500h5M12 2.500V6"/>', lanjut: '<path stroke-width="3" d="M5 12h13M12.500 6l6 6-6 6"/>' });
export const TITIK = { spbu: ['bensin', 'cas', 'istirahat'], mart: ['eceran', 'tukar', 'nasi', 'roti', 'air', 'kopi', 'istirahat'], warung: ['eceran', 'nasi', 'roti', 'air', 'kopi', 'istirahat'], dealer: [] };
export const NAMA = { dealer: 'Dealer motor', spbu: 'ESPEBEU', mart: 'MAMPIRMART', warung: 'Warpat Puncak' }, PARKIR = { spbu: [3.5, 1.5], mart: [2.6, 4.6], dealer: [2.6, 3.6] }; // PARKIR: where the bike is put down, metres to the side and to the front of the middle of the forecourt

const geser = (q, min) => { const d = q.yaw == null ? 0 : Math.max(0, min - 19); return [q.x - Math.sin(q.yaw || 0) * d, q.z - Math.cos(q.yaw || 0) * d]; }; // a service point for the maps: at least min metres from the road (it lies about 19 m from its middle), clear of the dot of the place there

export class Karier {
  // g: what main.js lends: store, BIKES, P (rider), places (PLACES), buku, found, di() state is 'play', daring() online, motor(k) puts a bike in the world, rangka() position of the bike, buka(dari) / tutup() / menu() change the screen, select, pesan(a, b, s) shows a toast unless one is there, bunyi() chime,
  //    gelap(text, f, tuju) runs f behind a dark screen and puts the bike at tuju, maju(h) moves the player's own clock on
  constructor(g) {
    bengkelKarier(this); /* setelan(k) asks here for the parts */ this.g = g; this.s = this.baca(g.store.get('karier', null)); this.on = g.store.get('mode', 'santai') === 'karier' && !!this.s; this.daftar = new Map(); this.sirkuit = false; this.tampil = ''; this.tx = 0; this.simpanT = 0; this.kotor = false; this.nol(); this.sejak = Infinity; this.antre = []; this.lihat = null; this.sibuk = 0; this.adegan = false; this.tandaLain = []; this.petaT = -1;
    const simpan = () => this.simpan(true); addEventListener('pagehide', simpan); document.addEventListener('visibilitychange', () => { if (document.hidden) simpan(); }); document.body.classList.toggle('karier', this.on);
  }
  nol() { this.m = this.mg = this.td = this.tt = 0; this.diam = 0; this.tawar = false; this.warna = this.s ? [tingkat(this.isi), tingkat(this.tenaga)] : [0, 0]; }
  // ---- storage ---- uang: rupiah, punya: bike → { isi: 0..1 }, motor: the bike in use, tenaga: 0..1, dibayar: what was paid already (place ids, links 'a,b', circuits, areas), buku: ledger [time, amount, reason], the newest first
  baru(k) { return { v: 1, uang: 0, punya: { [k]: { isi: 1 } }, motor: k, tenaga: 1, dibayar: { tempat: [], lewat: [], putar: [], cap: [] }, buku: [] }; }
  baca(s) { // an entry of another shape is mended rather than thrown away
    if (!s || typeof s !== 'object' || !(s.v >= 1)) return null; const B = this.g.BIKES, a01 = (v, d) => (Number.isFinite(v) ? clamp(v, 0, 1) : d), L = (v) => (Array.isArray(v) ? v : []), o = { ...this.baru('grand'), ...s }; o.punya = {}; for (const k in s.punya || {}) if (B[k]) o.punya[k] = { isi: a01(s.punya[k]?.isi, 1) }; if (!Object.keys(o.punya).length) o.punya.grand = { isi: 1 };
    for (const k in o.punya) { const m = rapi(s.punya?.[k]?.mod); if (m) o.punya[k].mod = m; } // parts of the workshop (bengkel.js); a save from before them has none
    if (!o.punya[o.motor]) o.motor = Object.keys(o.punya)[0]; o.uang = Number.isFinite(s.uang) ? Math.round(s.uang) : 0; o.tenaga = a01(s.tenaga, 1); o.dibayar = Object.fromEntries(Object.keys(BAYAR).map((k) => [k, L(s.dibayar?.[k])])); o.buku = L(s.buku); return this.batasi(o);
  }
  // numbers of an edited save: kept inside what the game can sum and show. A save the game wrote itself passes unchanged
  batasi(o) {
    const n = (v, a, b) => clamp(Math.round(v), a, b), B = (v) => Number.isFinite(v) && v >= 0, hitung = (v) => (B(v) ? n(v, 0, 9999) : 0); o.uang = n(o.uang, LANTAI, BATAS); o.buku = o.buku.filter((q) => Array.isArray(q) && B(q[0]) && q[0] < 8e15 && Number.isFinite(q[1])).slice(0, 50).map((q) => [q[0], n(q[1], -BATAS, BATAS), String(q[2]).slice(0, 12)]);
    for (const k of ['runtun', 'kejadian']) if (k in o) o[k] = hitung(o[k]); if ('ajak' in o) o.ajak = Array.isArray(o.ajak) ? o.ajak.filter(Number.isSafeInteger) : []; const J = o.tugas?.jumlah; if (J && typeof J === 'object') for (const k in J) J[k] = hitung(J[k]); return o;
  }
  simpan(kini) { if (!this.s || !this.kotor || (!kini && performance.now() < this.simpanT)) return; this.kotor = false; this.simpanT = performance.now() + 5000; const s = this.s; s.tenaga = +s.tenaga.toFixed(4); for (const k in s.punya) s.punya[k].isi = +s.punya[k].isi.toFixed(4); this.g.store.set('karier', s); }
  // takes in a fetched save (simpanan.js): s is the stored entry, or null for a player who never had a career. Everything that is kept about the old one is dropped. awal: the game is still loading, and main.js takes the bike from here itself
  async muat(s, awal) {
    const dulu = this.s?.motor; this.s = this.baca(s); this.kotor = false; this.antre.length = 0; this.petaL = null; this.nol(); this.g.store.set('karier', this.s); if (awal) { if (this.on && !this.s) this.on = false; return; } const on = this.on; if (on || !this.s) this.aktif(on && !!this.s); else this.menu(); if (!on || (this.on && this.s.motor === dulu)) return;
    try { await this.g.motor(this.on ? this.s.motor : null); } catch { if (!this.on) return; if (this.punya(dulu)) this.pakai(dulu); else this.aktif(false); } // the model of its bike could not be fetched: the one on the screen, or casual
  }
  get uang() { return this.s.uang; } get tenaga() { return this.s.tenaga; } get isi() { return this.s.punya[this.s.motor].isi; } get listrik() { return LISTRIK.includes(this.s.motor); }
  get mati() { return this.on && !this.sirkuit && this.isi <= 0; } // no drive
  // the one place where the balance changes
  ubah(jumlah, sebab) { jumlah = clamp(Math.round(jumlah), -BATAS, BATAS); if (!this.s || !jumlah) return; const dulu = this.s.uang; this.s.uang = clamp(dulu + jumlah, LANTAI, BATAS); this.catatHit(jumlah, sebab); this.s.buku.unshift([Date.now(), jumlah, sebab]); this.s.buku.length = Math.min(50, this.s.buku.length); this.kotor = true; if (this.s.uang !== dulu) this.meriah?.catat(this.s.uang - dulu, sebab); }
  darurat(n) { return Math.min(n, Math.max(0, this.uang - LANTAI)); } // what an emergency costs: down to the floor of the debt, and nothing below it
  // ---- numbers of this visit for the owner's statistics ---- (message st, server/README.md). hit: { b: reason → [bookings, rupiah], r: [tows, pushes, faints] }, in memory only. A rescue counts by itself: at the floor of the debt it costs nothing and is no booking
  get hitung() { return (this.hit ||= { b: new Map(), r: [0, 0, 0] }); }
  catatHit(n, sebab) { const B = this.hitung.b, q = B.get(sebab) || [0, 0]; if (!/^[a-z0-9_]{1,12}$/.test(sebab) || (!B.has(sebab) && B.size >= 24)) return; B.set(sebab, [Math.min(1e4, q[0] + 1), clamp(q[1] + n, -BATAS, BATAS)]); }
  catatBantu(nama) { const i = ['adeganDerek', 'adeganDorong', 'adeganPingsan'].indexOf(nama); if (i >= 0) this.hitung.r[i]++; }
  // detik: seconds ridden in the career in this visit. Without any career in the visit only the zero. kp: step of the balance, bikes owned, levels of the parts on the bike in use (mod, perhaps absent)
  statistik(detik) {
    const o = { ks: Math.round(detik) || 0 }, s = this.s, h = this.hit; if (!s || (!o.ks && !h)) return o; const mod = s.punya[s.motor]?.mod || {}, lv = (k, m) => (Number.isInteger(mod[k]) ? clamp(mod[k], 0, m) : 0);
    if (h) { o.kb = Object.fromEntries(h.b); o.kt = h.r; } o.kp = [s.uang < 0 ? 0 : [1e6, 5e6, 2e7, 1e8, 5e8, Infinity].findIndex((x) => s.uang < x) + 1, this.jumlah(), ['mesin', 'otak', 'napas', 'gir', 'energi', 'ban'].map((k) => lv(k, k === 'gir' ? 2 : 3)).join('')]; return o;
  }
  terima(jumlah, sebab) { this.ubah(jumlah, sebab); if (this.meriah?.hidup) return; /* it shows and rings there */ this.g.bunyi(); const e = kata('b', '', '+' + rupiah(jumlah)), n = $('kNaik'); e.style.animationDelay = n.children.length * 0.7 + 's'; e.onanimationend = () => e.remove(); n.append(e); }
  // ---- bikes ----
  harga(k) { return HARGA[k] && this.g.BIKES[k] ? HARGA[k] * 1e6 : null; } punya(k) { return !!this.s?.punya[k]; } jumlah() { return Object.keys(this.s.punya).length; } hargaJual(k) { return this.punya(k) && this.jumlah() > 1 && this.harga(k) ? Math.round((this.harga(k) + nilai(HARGA[k], this.modOf(k))) * JUAL) : null; }
  beli(k) { const h = this.harga(k); if (!h || this.punya(k) || this.uang < h) return false; this.ubah(-h, 'beli'); this.s.punya[k] = { isi: 1 }; this.simpan(true); this.meriah?.motor(k); return true; }
  jual(k) { const h = this.hargaJual(k); if (!h) return false; delete this.s.punya[k]; if (this.s.motor === k) { this.s.motor = Object.keys(this.s.punya)[0]; this.nol(); } this.ubah(h, 'jual'); this.simpan(true); return true; }
  // the workshop (bengkel.js): the parts of an owned bike; its tank or battery and its range with them; what part b at level lv costs now (null: not possible); and fitting it, with the levels below it. Never on credit
  modOf(k) { return this.s?.punya[k]?.mod || null; }
  spek(k = this.s.motor) { const m = this.modOf(k); if (!m) return spek(k); if (this.spekM !== m || this.spekK !== k) { this.spekM = m; this.spekK = k; this.spekH = rakitSpek(k, m, spek(k)); } return this.spekH; }
  hargaMod(k, b, lv) { return this.punya(k) && this.harga(k) && MAKS[b] ? biaya(HARGA[k], b, this.modOf(k)?.[b] || 0, lv) : null; }
  pasangMod(k, b, lv) {
    const h = this.hargaMod(k, b, lv); if (!this.on || h === null || (h && this.uang < h)) return false; const q = this.s.punya[k], isi = q.isi * this.spek(k).isi, m = rapi({ ...q.mod, [b]: lv }); this.ubah(-h, 'bengkel'); if (m) q.mod = m; else delete q.mod;
    if (b === 'energi') { q.isi = clamp(isi / this.spek(k).isi, 0, 1); if (k === this.s.motor) this.warna = [tingkat(this.isi), tingkat(this.tenaga)]; } /* the same litres or kWh in a larger tank */ this.tampil = ''; this.kotor = true; this.simpan(true); return true;
  }
  pakai(k) { if (!this.punya(k) || this.s.motor === k) return; this.s.motor = k; this.nol(); this.kotor = true; this.simpan(true); } // the bike in use; one that is only looked at does not change it
  // the way to a dealer, for the garage: { d } metres when this area has one, or { nama } of the area with the fewest links to it
  keDealer() {
    const r = this.g.rangka(), st = siteAt(r.x, r.z), q = this.terdekat(['dealer']), ada = (id) => this.titik(SITES.find((s) => s.id === id)).some((t) => t.jenis === 'dealer'); if (q) return { d: q.d }; const L = [st?.kind === 'track' ? parentOf(st.id) : st?.id || 'puncak'], T = this.g.buku.tautan;
    for (let i = 0; i < L.length; i++) { if (ada(L[i])) return { nama: this.g.buku.daerah.find((d) => d.id === L[i])?.nama }; for (const [a, b] of T) for (const n of a === L[i] ? [b] : b === L[i] ? [a] : []) if (!L.includes(n)) L.push(n); } return null;
  }
  // ---- mode ----
  async pilihMode(m) { // the row in the start menu
    if ((m === 'karier') === this.on) return; if (m === 'karier' && !this.s) return this.buka('awal'); const dulu = this.on; this.aktif(!dulu); try { await this.g.motor(this.on ? this.s.motor : null); } catch { this.aktif(dulu); this.g.motor(dulu ? this.s.motor : null)?.catch?.(() => {}); } // the model could not be fetched: as it was
  }
  aktif(on) { this.simpan(true); this.on = on; this.nol(); this.g.store.set('mode', on ? 'karier' : 'santai'); document.body.classList.toggle('karier', on); this.tampil = ''; this.menu(); this.hud(); }
  menu() { for (const b of $('gaya').children) b.setAttribute('aria-pressed', (b.value === 'karier') === this.on); $('kSaldo').hidden = !this.on; this.saldo(); }
  saldo() { if (!this.on) return; const n = this.uang; $('kSaldo').lastElementChild.textContent = rupiah(n, true); $('kSaldo').classList.toggle('utang', n < 0); } // the balance in the start menu, also when it was opened after a ride
  async mulai(k) { // the free first bike
    if (this.sibuk) return; this.sibuk = 1; this.s = this.baru(k); this.ubah(MODAL, 'modal'); this.aktif(true); try { await this.g.motor(k); } catch { this.s = null; this.kotor = false; this.g.store.set('karier', null); this.aktif(false); this.g.motor(null)?.catch?.(() => {}); } this.sibuk = 0; this.simpan(true); if (this.on) this.g.berangkat(); else this.g.batalAwal();
  }
  // the welcome (view `awal`): what the career is about, as a sentence and four pictures with a title and a sentence each (the user asked for words here, 2027-01-02). Its button leads to the dealer, where the first bike is chosen (pilih.js, 'awal')
  sambut(J, G) {
    const bar = (c) => buat('i', 'kB ' + c, buat('u', '')), K = [[['t_paket', 't_ojek', 'lanjut', ['dompet', 'untung']], 'Kerja, dapat uang', 'Antar paket, bonceng penumpang, cari barang hilang: kerjaan ada di HP. Tempat baru yang kamu temukan juga dibayar.'], [['pompa', 'baterai', bar('habis')], 'Tangki bisa kosong', 'Bensin atau baterai berkurang selama jalan. Isi ulang di ESPEBEU sebelum habis.'], [['mangkuk', bar('habis lapar')], 'Lapar dan capek', 'Tenaga pengendara ikut turun, dan ia bisa pingsan kalau habis. Makan dan minum di MAMPIRMART.'], [['derek', 'lanjut', 'pompa', bar('penuh')], 'Bantuan selalu datang', 'Mogok atau uang habis? Derek, dorongan dan bensin eceran boleh diutang dulu. Karier tidak pernah buntu.']];
    tulis(J, 'Karier'); const go = buat('button', 'go kGo', kata('span', '', 'Pilih motor pertama'), ikon('lanjut'), buat('kbd', 'gp A', 'A')); go.dataset.l = 'lanjut'; go.onclick = () => { if (performance.now() - this.bukaT > 300) this.g.dealerAwal(); };
    G.replaceChildren(kata('p', 'kSp', 'Mulai dengan satu motor kecil dan uang saku. Cari uang di jalan, jaga motor dan badan, lalu beli motor yang lebih baik dan jelajahi daerah lain.'), ...K.map(([I, n, x]) => buat('div', 'kS', buat('span', 'kSi', ...I.map((i) => (i instanceof Element ? i : Array.isArray(i) ? ikon(...i) : ikon(i, i === 'lanjut' ? 'panah' : '')))), kata('b', '', n), kata('p', '', x))), go);
  }
  // ---- the ride ----
  lompat() { this.sejak = 0; } // a jump on the map, a tow: what lies here was not reached by riding
  jalan(v, dt) { // every step on the bike; the work is done four times a second
    if (!this.on) return; const d = v * dt; this.m += d; this.mg += d * this.g.P.throttle; this.sejak += d; if (v > 0.5) this.td += dt; this.tt += dt; if (this.tt >= 0.25) this.detak();
  }
  detak() {
    const { P } = this.g, dt = this.tt, st = siteAt(P.x, P.z); this.sirkuit = st?.kind === 'track'; if (!this.sirkuit && this.m > 0) { const b = this.spek(), q = this.s.punya[this.s.motor]; q.isi = Math.max(0, q.isi - ((this.m * (1 - GAS / 2) + this.mg * GAS) * NYATA) / (b.km * 1000)); this.s.tenaga = Math.max(0, this.s.tenaga - this.td / TAHAN); this.kotor = true; }
    if (this.g.P.down > 0) this.meriah?.putus(); // a fall ends the streak
    this.m = this.mg = this.td = this.tt = 0; if (!this.g.di() || this.adegan) return; if (!this.sirkuit) { if (this.tenaga <= 0) return this.pingsan(); this.awas(); }
    this.diam = Math.abs(P.v) < 0.4 && P.down <= 0 ? this.diam + dt : 0; if (!this.mati) this.tawar = false; else if (this.diam > 0.7 && !this.tawar) { this.tawar = true; this.bantuan(); } // the empty bike has rolled out
    if (this.antre.length && this.g.pesan(...this.antre[0])) this.antre.shift(); this.simpan();
  }
  awas() { // one chime and one short message when a gauge turns amber, and again when it turns red
    const L = [tingkat(this.isi), tingkat(this.tenaga)], W = this.warna; for (const i of [0, 1]) { if (L[i] > W[i]) { this.g.bunyi(); this.antre.push(i ? (L[1] === 2 ? ['Hampir pingsan', this.arah(['mart', 'warung']), 3.5] : ['Capek atau ngantuk?', 'Minggir dulu, minum air, tidur sejenak, baru lanjutkan perjalanan.', 5.5]) : [this.listrik ? (L[0] === 2 ? 'Baterai hampir habis' : 'Baterai menipis') : L[0] === 2 ? 'Bensin hampir habis' : 'Bensin menipis', this.arah(['spbu', 'mart']), 3.5]); } W[i] = L[i]; }
  }
  arah(J) { const q = this.terdekat(J); return q ? ['{0}, {1}', NAMA[q.jenis], this.jauh(q.d)] : ''; } jauh(d, nyata) { if (!nyata) d *= NYATA; return d < 950 ? Math.round(d / 10) * 10 + ' m' : koma((d / 1000).toFixed(d < 99950 ? 1 : 0)) + ' km'; } // d: metres of the game, shown at the scale NYATA; nyata: d is a real distance already
  // ---- service points ---- all of the area st, from the data the world is built from: { jenis, x, z, pad, yaw, layanan, s }
  titik(st) {
    const id = st?.id || 'puncak'; if (!this.daftar.has(id)) this.daftar.set(id, st ? (st.spots || []).filter((q) => q.kind === 'spbu' || q.kind === 'mart' || q.kind === 'dealer').map((q) => ({ jenis: q.kind, x: q.x, z: q.z, pad: q.pad, yaw: q.yaw, layanan: TITIK[q.kind] })) : [...this.g.places, ...DEALER].filter((p) => !p.site && (p.shop || p.id === 'warung')).map((p) => { const j = p.shop || 'warung'; return { jenis: j, x: p.x, z: p.z, pad: p.r, yaw: Math.atan2(X[p.i] - p.x, Z[p.i] - p.z), layanan: TITIK[j] }; })); return this.daftar.get(id);
  }
  terdekat(J) { const { x, z } = this.g.rangka(); let b = null; for (const q of this.titik(siteAt(x, z))) { const d = Math.hypot(q.x - x, q.z - z); if (J.includes(q.jenis) && (!b || d < b.d)) b = { ...q, d }; } return b; }
  sini() { const q = this.terdekat(['spbu', 'mart', 'warung', 'dealer']); return q && q.d < q.pad + DEKAT ? q : null; }
  bisaIsi(q) { return q.layanan.some((l) => LAYANAN[l].untuk?.(spek(this.s.motor))); }
  aksi() { // for the action prompt
    const { P } = this.g; if (!this.on || this.sirkuit || Math.abs(P.v) > 2.5 || P.down > 0) return null; const q = this.sini(); if (q && Math.hypot(P.x - q.x, P.z - q.z) < q.pad + DEKAT && !(q.jenis === 'dealer' && this.mati) /* an empty tank needs help first */) return { tombol: 'pakai', text: NAMA[q.jenis], run: () => (q.jenis === 'dealer' ? this.g.dealer(q) : this.buka('titik', q)) }; return this.mati && this.diam > 0.7 ? { tombol: 'pakai', text: 'untuk cari bantuan', run: () => this.buka('kosong') } : null;
  }
  bantuan() { const q = this.sini(); if (q && this.bisaIsi(q)) this.buka('titik', q); else this.buka('kosong'); }
  // the marks of the area st for the maps: [{ L: keys of TANDA, x, z, l, yaw }], worked out again twice a second. While a gauge is amber or red, the nearest place that helps is marked in its colour (the last in the list, so that it lies on top)
  peta(st) {
    const now = performance.now(), id = st?.id || 'puncak'; if (this.petaL && id === this.petaI && now < this.petaT) return this.petaL; this.petaT = now + 500; this.petaI = id; const r = this.g.rangka(), sini = (siteAt(r.x, r.z)?.id || 'puncak') === id, Q = this.titik(st), L = Q.map((q) => ({ L: q.jenis === 'spbu' ? (this.listrik ? ['pompa', 'colok'] : ['pompa']) : [{ mart: 'toko', dealer: 'dealer' }[q.jenis] || 'mangkuk'], x: q.x, z: q.z, yaw: q.yaw, l: 0 }));
    if (sini && !this.sirkuit) for (const [v, f] of [[this.isi, (q) => this.bisaIsi(q)], [this.tenaga, (q) => q.layanan.includes('nasi')]]) { const l = tingkat(v); if (!l) continue; let b = -1, d = 1e9; Q.forEach((q, i) => { const e = Math.hypot(q.x - r.x, q.z - r.z); if (f(q) && e < d) { d = e; b = i; } }); if (b >= 0) L[b].l = Math.max(L[b].l, l); }
    for (const q of this.tandaLain) if (q.st === id) L.push(q); return (this.petaL = L.sort((a, b) => a.l - b.l));
  }
  semua(st) { const L = this.peta(st), T = this.tugas?.tanda || []; if (!T.length) return L; if (L === this.semuaL && T === this.semuaT) return this.semuaM; this.semuaL = L; this.semuaT = T; return (this.semuaM = [...L, ...T.filter((q) => q.st === (st?.id || 'puncak'))].sort((a, b) => a.l - b.l)); } // with the marks of the jobs (tugas.js)
  // small map: k pixels per metre, a its turn, cx and cy the rider on it, R its radius. A mark in colour stays at the rim while its place is further away, and so shows the way
  // T: the n dots of the places already on it (x, y, radius), which stay visible
  petaKecil(g, st, k, a, cx, cy, S, R, r, T, n) { const P = this.g.P, c = Math.cos(a), s = Math.sin(a), batas = (x, y) => Math.hypot(x - S / 2, y - S / 2) > R; naikN = 0; for (const q of this.semua(st)) { const w = r * (q.l ? 1.4 : 1), W = w * (q.L.length * 0.85 + 0.15), [x, z] = geser(q, Math.min(40, 11 + Math.hypot(W, w) * 0.95) / k), dx = (P.x - x) * k, dy = (P.z - z) * k, u = dx * c - dy * s + cx - S / 2, v = dx * s + dy * c + cy - S / 2, D = Math.hypot(u, v), e = R - (q.l === 3 ? r * 2.25 : 24) /* room for the arrow of the way at the rim */, f = D > e ? e / D : 1; if (f < 1 && !q.l) continue; const y = atasTitik(T, n, S / 2 + u * f, S / 2 + v * f, W, w, true, batas); capTanda(g, q.L, naikX, y, r, q.l); } }
  // large map: sx, sy turn metres into pixels, k pixels per metre, T the dots on it (x, y, radius); draws the legend at the bottom left and returns the boxes of it and of the marks, which the names of the places keep clear of. The marks themselves are in K.cap for capBesar(), after the dots and names
  capBesar(g, K) { for (const [L, x, y, r, l] of K.cap || []) capTanda(g, L, x, y, r, l); }
  petaBesar(g, st, sx, sy, k, S, r, T) {
    this.petaT = -1; naikN = 0; const K = [], ada = new Set(), L = this.semua(st), batas = (x, y) => y < 0; K.cap = []; for (const q of L) { const [x, z] = geser(q, (r + 13) / k), w = r * (q.l ? 1.4 : 1); let a = sx(x), b = sy(z); for (const n of q.L) ada.add(n); if (a < -r || a > S + r || b < -r || b > S + r) continue; b = atasTitik(T, T.length / 3, a, b, w * (q.L.length * 0.85 + 0.15), w, false, batas); a = naikX; K.cap.push([q.L, a, b, r, q.l]); K.push([a - w * q.L.length, b - w, a + w * q.L.length, b + w]); }
    const N = Object.keys(TANDA).filter((n) => ada.has(n)), h = r * 2.5, y0 = S - N.length * h - 10, px = Math.round(r * 1.75); g.font = `700 ${px}px "Barlow Condensed",sans-serif`; const w = Math.max(...N.map((n) => g.measureText(t(TANDA[n].kata)).width)) + r * 3.4; if (!N.length) return K; g.fillStyle = 'rgba(8,11,9,.72)'; g.fillRect(8, y0 - 4, w, N.length * h + 6); g.textAlign = 'left'; g.textBaseline = 'middle'; N.forEach((n, i) => { const y = y0 + h * (i + 0.5); capTanda(g, [n], 12 + r * 1.1, y, r); g.fillStyle = '#fff'; g.fillText(t(TANDA[n].kata), 12 + r * 2.5, y + 1); }); K.push([8, y0 - 4, 8 + w, S]); return K;
  }
  // ---- a jump on the map ---- costs the petrol or the charge for its kilometres on the bike in use, and the fares of the ferries on the way; the tank, the battery and the rider's energy stay as they were. Only to an area where the rider has been.
  // Without the money there is no jump, in debt neither, nor with an empty tank or a flat battery (a cheap jump to ESPEBEU would undercut the tow): that is no dead end, riding, the push and the tow go on as ever, on credit if need be. Free stay the tow, passing out, a race from the menu and every jump of casual mode
  rumah(x, z) { const st = siteAt(x, z); return st?.kind === 'track' ? parentOf(st.id) : st?.id || 'puncak'; } // the area of a point; a circuit belongs to the area its side road leaves from
  kenal(id) { // has the rider been in this area? Read from the travel book: a link ridden there, a place found there, kilometres ridden there. Circuits do not count, a race from the menu leads there without a ride
    const b = this.g.buku, d = b.daerah.find((q) => q.id === id); if (!d || this.rumah(this.g.P.x, this.g.P.z) === id) return !!d; for (const k of b.lewatS) if (k.split(',').includes(id)) return true; return d.tempat.some((p) => p.site?.kind !== 'track' && b.found.has(p.id)) || (!d.sirkuit.length && b.km['a_' + id] > 0);
  }
  ongkos(q) { // what a jump to the point q = { x, z, belum: a place not found yet, or the road at its door } costs: { kenal, km: kilometres as shown (real ones), bensin, tiket, harga, kosong: the tank or battery is empty, bisa }
    const P = this.g.P, a = this.rumah(P.x, P.z), b = this.rumah(q.x, q.z), h = { kenal: this.kenal(b) && !q.belum, km: 0, bensin: 0, tiket: 0, harga: 0, kosong: false, bisa: false }; if (!h.kenal) return h; const sa = siteAt(P.x, P.z), sb = siteAt(q.x, q.z);
    if (a !== b) { const d = jarakNyata(a, b, this.g.buku.tautan); if (!d) return { ...h, kenal: false }; h.km = d.km; h.tiket = d.tiket; } // between areas: the real distance
    else if (sa !== sb || sa?.kind !== 'track') { const p = sa?.kind === 'track' ? gerbang(sa.id) : P, t = sb?.kind === 'track' ? gerbang(sb.id) : q; h.km = (Math.max(rute(p, t).m, Math.hypot(p.x - t.x, p.z - t.z)) / 1000) * NYATA; } // inside one: by the road of the game, as the route guide counts and shows it. On the same circuit nothing is used
    const s = this.spek(); h.bensin = Math.ceil((h.km * s.isi * (s.listrik ? LISTRIK_KWH : BENSIN)) / s.km / 100 - 0.01) * 100; h.harga = h.bensin + h.tiket; h.kosong = h.harga > 0 && this.isi <= 0; h.bisa = !h.harga || (!h.kosong && this.uang >= h.harga); return h;
  }
  ikonOngkos(h) { return h.kosong ? (this.listrik ? 'colok' : 'pompa') : 'koin'; } // the pump or the plug instead of the coin: fill up first
  bayarPindah(h) { this.ubah(-h.harga, 'pindah'); this.simpan(true); }
  tarif(b, q) { // the price, the fare or the lock on the button b of a place
    const h = this.ongkos(q), e = buat('em', 'tarif'), isi = () => e.replaceChildren(...(h.kenal ? [buat('span', '', ikon('t_' + this.ikonOngkos(h)), rupiah(h.bensin)), ...(h.tiket ? [buat('span', '', ikon('t_feri'), rupiah(h.tiket))] : [])] : [buat('span', '', ikon('t_kunci'))])); isi(); e.dataset.l = h.bisa ? 0 : h.kenal ? 1 : 3; if (!h.bisa) b.setAttribute('aria-disabled', true); b.append(e);
    b.tolak = () => { b.classList.remove('goyang'); void b.offsetWidth; b.classList.add('goyang'); if (h.kenal) return; e.dataset.l = 1; e.replaceChildren(buat('span', '', ikon('t_kunci'), t('Datangi dulu'))); clearTimeout(b.tolakT); b.tolakT = setTimeout(() => { e.dataset.l = 3; isi(); }, 2500); };
  }
  labelPindah(g, x, y, h, S, r) { // the same on the large map, in a plate at the point x, y that was tapped; returns its box
    const B = h.kenal ? [[this.ikonOngkos(h), rupiah(h.bensin)], ...(h.tiket ? [['feri', rupiah(h.tiket)]] : []), ...(h.bisa ? [['', t('Ketuk lagi')]] : [])] : [['kunci', t('Datangi dulu')]], px = Math.round(r * 1.75), b = r * 2.4, H = B.length * b + r * 0.6, warna = h.bisa ? '#fff' : '#ffb41f'; g.save(); g.font = `700 ${px}px "Barlow Condensed",sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle';
    const w = Math.max(...B.map(([i, s]) => g.measureText(s).width + (i ? r * 2.2 : 0))) + r * 1.6, x0 = clamp(x - w / 2, 4, S - w - 4), y0 = y - H - r * 1.5 > 4 ? y - H - r * 1.5 : y + r * 1.5; g.fillStyle = warna; g.strokeStyle = '#10150f'; g.lineWidth = 3; g.beginPath(); g.arc(x, y, r * 0.55, 0, 7); g.fill(); g.stroke(); g.fillStyle = 'rgba(8,11,9,.92)'; g.fillRect(x0, y0, w, H); g.strokeStyle = warna; g.strokeRect(x0, y0, w, H);
    B.forEach(([i, s], n) => { const c = y0 + r * 0.3 + b * (n + 0.5); let a = x0 + r * 0.8; g.fillStyle = g.strokeStyle = i ? warna : '#4fe07a'; if (i) { const T = TANDA[i], m = (r * 1.8) / 24; g.save(); g.translate(a, c - r * 0.9); g.scale(m, m); g.lineWidth = 2.6; g.lineCap = g.lineJoin = 'round'; g.fill(new Path2D(T.isi), 'evenodd'); if (T.garis) g.stroke(new Path2D(T.garis)); g.restore(); a += r * 2.2; } g.fillText(s, a, c + 1); }); g.restore(); return [x0, y0, x0 + w, y0 + H];
  }
  // ---- income ----
  temu(p) { // a place within reach while riding
    if (!this.on || this.sejak < SEJAK) return; const D = this.s.dibayar; if (D.tempat.includes(p.id)) return; D.tempat.push(p.id); this.terima(BAYAR.tempat, 'tempat'); const d = this.g.buku.daerah.find((q) => q.tempat.includes(p)); if (d && !D.cap.includes(d.id) && d.tempat.every((q) => D.tempat.includes(q.id))) { D.cap.push(d.id); this.terima(BAYAR.cap, 'cap'); }
  }
  lewat(a, b) { if (!this.on) return; const k = [a, b].sort().join(), D = this.s.dibayar.lewat; if (D.includes(k) || !this.g.buku.tautan.some(([p, q]) => [p, q].sort().join() === k)) return; D.push(k); this.terima(BAYAR.lewat, 'rute'); }
  putar(id) { if (!this.on || this.s.dibayar.putar.includes(id)) return; this.s.dibayar.putar.push(id); this.terima(BAYAR.putar, 'sirkuit'); }
  // ---- emergencies ----
  tempatkan(q) { const [a, b] = PARKIR[q.jenis] || [0, 0], s = Math.sin(q.yaw), c = Math.cos(q.yaw); return PARKIR[q.jenis] ? { x: q.x + c * a + s * b, z: q.z - s * a + c * b, yaw: q.yaw } : { x: q.x, z: q.z }; } // without a yaw: at the edge of the road beside it
  // The three rescues. Each takes dari (where the bike stands: x, z, yaw), ke (where it ends: x, z, yaw or none) and hitam, which must be called exactly once while the screen is black: it books the bill and the clock, and returns what to do when the picture is back (the card). The tow and the passing out are short scenes of adegan.js when main.js hands one over (g.adegan), the push is the dark screen. this.adegan is true from the start until hitam has run
  adeganDerek(dari, ke, hitam) { (this.g.adegan || ((n, t, f, d, k) => this.g.gelap(t, f, k)))(Math.random() < 0.5 ? 'stut' : 'derek', 'Diderek…', hitam, dari, ke); } // a pickup takes the bike, or another rider pushes it with his foot (adegan.js); the bill is the same
  adeganDorong(dari, ke, hitam) { this.g.gelap('Mendorong motor…', hitam, ke); }
  adeganPingsan(dari, ke, hitam) { (this.g.adegan || ((n, t, f, d, k) => this.g.gelap(t, f, k)))('tolong', 'Pingsan…', hitam, dari, ke); } // people of the place help the rider
  tolong(nama, q, hitam) { if (this.adegan || this.g.sibuk()) return; this.adegan = true; const { x, z, yaw } = this.g.rangka(); this[nama]({ x, z, yaw }, q && this.tempatkan(q), () => { this.adegan = false; this.catatBantu(nama); this.nol(); this.lompat(); const f = hitam(); this.kotor = true; this.simpan(true); return f; }); }
  pingsan() { const q = this.terdekat(['mart', 'warung']) || this.terdekat(['spbu']); this.tolong('adeganPingsan', q, () => { const n = this.darurat(PINGSAN); this.ubah(-n, 'pingsan'); this.s.tenaga = 0.6; this.warna[1] = 0; this.g.maju(2); return () => this.buka('pesan', { ikon: 'mangkuk', teks: 'Capek atau ngantuk? Minggir dulu, minum air, tidur sejenak, baru lanjutkan perjalanan.', harga: n }); }); }
  antar(nama, q, harga, jam) { // the bike is pushed or towed to q
    const ls = this.listrik; this.tolong(nama, q, () => { const n = this.darurat(harga); this.ubah(-n, 'derek'); this.tawar = true; this.g.maju(jam); if (!q) this.s.punya[this.s.motor].isi = Math.min(1, 1 / this.spek().isi); /* an area without a station: the tow truck brings a litre */ return () => this.buka('pesan', { ikon: ls ? 'baterai' : 'pompa', teks: ls ? 'Baterai habis. Rider yang bertanggung jawab selalu memperhatikan isi baterai.' : 'Kehabisan bensin. Rider yang bertanggung jawab selalu memperhatikan isi tangki.', harga: n, lalu: q }); });
  }
  // ---- the panels ----
  buka(lihat, data) { if (this.g.sibuk()) return; this.lihat = lihat; this.data = data; this.sibuk = 0; this.g.buka(lihat === 'awal' ? 'menu' : data?.dari || 'ride'); this.lukis(); this.bukaT = performance.now(); }
  mundur() { if (this.g.sibuk() || this.lihat === null) return; const L = this.lihat, d = this.data; this.lihat = null; this.sibuk = 0; this.simpan(true); if (L === 'awal') return this.g.menu(); if (L === 'pesan' && d.lalu) return this.buka('titik', d.lalu); if (this.tugas?.mundur(L, d)) return; this.g.tutup(); }
  takar(harga, satuan, penuh) { // fills up as far as the money goes; an almost empty tank gets one litre or kWh on credit
    const b = this.spek(), kurang = (1 - this.isi) * b.isi, uang = Math.max(0, this.uang), utang = this.isi < MERAH && uang < harga, n = utang ? Math.min(1, kurang) : Math.min(kurang, uang / harga), ke = n >= kurang ? 1 : this.isi + n / b.isi;
    return { ukur: 'isi', ke, harga: utang ? Math.round(n * harga) : Math.min(uang, Math.ceil((n * harga) / 100 - 0.01) * 100), kredit: utang, bisa: n >= 0.05 && ke > this.isi, info: koma(n.toFixed(1)) + ' ' + satuan, lama: Math.max(0.8, (ke - this.isi) * penuh) };
  }
  alat(ukur, c = '') { const e = buat('span', 'kU ' + c, ikon(ukur === 'isi' ? (this.listrik ? 'baterai' : 'pompa') : 'mangkuk'), buat('i', 'kB', buat('u', ''))); this.setel(e, ukur === 'isi' ? this.isi : this.tenaga); return e; }
  setel(e, v, lama = 0) { const u = e.querySelector('u'); u.style.transition = lama ? `transform ${lama}s linear` : 'none'; u.style.transform = `scaleX(${v.toFixed(3)})`; e.dataset.l = tingkat(v); }
  uangE(n = this.meriah?.nilai ?? this.uang) { const e = buat('span', 'kU kW', ikon('dompet'), buat('b', '', rupiah(n))); e.dataset.l = n < 0 ? 3 : 0; return e; }
  ubin(id, ik, nama, h, f) { // one big button: icon, name, what it adds to a gauge, price
    const now = h.ukur === 'isi' ? this.isi : h.ukur ? this.tenaga : 0, b = buat('button', 'kT' + (h.bisa ? '' : ' mati'), ikon(ik), kata('b', '', nama)); b.dataset.l = id; if (!h.bisa) b.setAttribute('aria-disabled', true);
    if (h.ukur) { const g = buat('i', 'kB', buat('u', 'tambah'), buat('u', '')); g.children[0].style.transform = `scaleX(${h.ke.toFixed(3)})`; g.children[1].style.transform = `scaleX(${now.toFixed(3)})`; b.append(g); } if (h.info) b.append(kata('small', '', h.info)); const n = h.kredit ? this.darurat(h.harga) : h.harga; b.append(n ? buat('span', 'kH' + (h.kredit ? ' utang' : ''), rupiah(n)) : kata('span', 'kH bebas', 'Gratis')); b.onclick = () => { if (performance.now() - this.bukaT > 300) f(b); }; return b;
  }
  lukis() {
    const A = $('kAtas'), G = $('kPilih'), L = this.lihat, d = this.data, J = $('kJudul'), S = $('karier'); S.dataset.v = L; $('kTutup').hidden = false; tulis($('kTutupT'), L === 'pesan' ? 'Siap' : 'Kembali'); A.replaceChildren();
    if (L === 'hp') return this.g.select(this.hp.lukis(d, A, G, J)); // the phone (hp.js)
    if (L === 'ucap') return this.g.select(this.ucap.lukis(d, G)); // who speaks at a job or an event (ucap.js)
    if (L === 'tugas' || L === 'oleh') { this.tugas.lukis(L, d, A, G, J); return this.g.select((L === 'tugas' && !d.tawar ? null : G.querySelector('button:not(.mati)')) || $('kTutup')); /* giving up is never the first choice */ } // the job card and the trade (tugas.js)
    if (L === 'awal') this.sambut(J, G);
    else if (L === 'pesan') { tulis(J, ''); G.replaceChildren(buat('div', 'kP', ikon(d.ikon), kata('p', '', d.teks), ...(d.harga ? [buat('span', 'kH utang', '-' + rupiah(d.harga))] : []))); }
    else {
      A.append(this.uangE(), this.alat('isi'), this.alat('tenaga')); if (L === 'titik') { tulis(J, NAMA[d.jenis]); const b = spek(this.s.motor); G.replaceChildren(...d.layanan.filter((l) => !LAYANAN[l].untuk || LAYANAN[l].untuk(b)).map((l) => this.ubin(l, LAYANAN[l].ikon, LAYANAN[l].nama, LAYANAN[l].hitung(this), () => this.layani(l)))); }
      else { tulis(J, this.listrik ? 'Baterai habis' : 'Bensin habis'); G.replaceChildren(...this.ubinBantuan()); }
    }
    if (L === 'titik') this.tugas?.ubin(d, G); // what a job asks for here, and the souvenirs
    this.g.select(G.querySelector('button:not(.mati)') || $('kTutup'));
  }
  ubinBantuan(boleh = true) { // the push and the tow as tiles, for the panel of an empty tank and for the phone (hp.js); boleh false: shown, but they do nothing
    const dekat = this.terdekat(this.listrik ? ['mart'] : ['mart', 'warung']), spbu = this.terdekat(['spbu']), n = this.darurat(DEREK), ya = (f) => (e) => { if (boleh) return f(); e.classList.remove('goyang'); void e.offsetWidth; e.classList.add('goyang'); };
    return [...(dekat && dekat.d <= DORONG ? [this.ubin('dorong', 'dorong', 'Dorong', { bisa: boleh, harga: 0, info: this.arah(this.listrik ? ['mart'] : ['mart', 'warung']) }, ya(() => this.antar('adeganDorong', dekat, 0, 0.5)))] : []), this.ubin('derek', 'derek', 'Derek', { bisa: boleh, harga: n, info: spbu ? this.arah(['spbu']) : '' }, ya(() => this.antar('adeganDerek', spbu, DEREK, 1)))];
  }
  // wipes the career and nothing else (the travel book stays) and begins anew with the welcome. The save in the cloud follows: simpanan.js sees the change as any other, and dibuang tells it that this one is meant
  async hapus() {
    if (!this.s || this.sibuk || this.g.sibuk() || this.adegan) return false; this.tugas?.kejadian?.bersih(); this.tugas?.bersih(); this.lihat = null; const p = this.muat(null); this.petaT = -1; this.g.dibuang?.(); this.g.awal?.(); this.buka('awal'); await p; return true;
  }
  layani(id) { // one press on a service
    if (this.sibuk || this.g.sibuk()) return; const L = LAYANAN[id], h = L.hitung(this), e = $('kPilih').querySelector(`[data-l=${id}]`); if (!h.bisa) { e.classList.remove('goyang'); void e.offsetWidth; e.classList.add('goyang'); return; }
    const isi = () => { const n = h.kredit ? this.darurat(h.harga) : h.harga; if (n) this.ubah(-n, L.sebab); if (h.ukur === 'isi') this.s.punya[this.s.motor].isi = h.ke; else this.s.tenaga = h.ke; this.warna = [tingkat(this.isi), tingkat(this.tenaga)]; this.simpan(true); }, A = $('kAtas'), ukur = () => A.children[h.ukur === 'isi' ? 1 : 2];
    if (L.gelap) return void this.g.gelap(L.nama, () => { isi(); this.g.maju(L.gelap); this.lukis(); return () => this.g.select($('kPilih').querySelector(`[data-l=${id}]`)); });
    const dulu = h.ukur === 'isi' ? this.isi : this.tenaga;
    isi(); /* paid and booked at once: what follows is only the picture of it, and may be left */ const ini = (this.sibuk = performance.now()), S = $('karier'); A.children[0].replaceWith(this.uangE()); void ukur().offsetWidth; this.setel(ukur(), h.ke, h.lama); ukur().classList.add('naik'); S.classList.add('sibuk'); e.classList.add('kerja');
    this.meriah?.isi(ukur(), dulu, h.ke, h.lama);
    setTimeout(() => { S.classList.remove('sibuk'); if (this.sibuk !== ini || this.lihat !== 'titik') return; this.sibuk = 0; if (!this.meriah?.hidup) this.g.bunyi(); this.lukis(); this.g.select($('kPilih').querySelector(`[data-l=${id}]`)); }, h.lama * 1000 + 80);
  }
  // ---- the strip in the HUD ---- nothing is written unless what it shows has changed
  hud() {
    if (!this.on) return; const now = performance.now(); if (now < this.tx && this.tampil) return; this.tx = now + 200; const q = [this.uang, Math.round(this.isi * 50), Math.round(this.tenaga * 50), this.sirkuit, this.listrik, this.sirkuit ? 0 : Math.round(clamp((0.15 - this.tenaga) / 0.15, 0, 1) * 30)], key = q.join(); if (key === this.tampil) return; this.tampil = key;
    const H = $('kHud'), [W, I, T] = H.children; W.lastElementChild.textContent = rupiah(this.meriah?.nilai ?? this.uang, true); W.dataset.l = this.uang < 0 ? 3 : 0; I.hidden = T.hidden = this.sirkuit; if (I.dataset.e !== String(this.listrik)) { I.dataset.e = this.listrik; I.firstElementChild.replaceWith(ikon(this.listrik ? 'baterai' : 'pompa')); } this.setel(I, q[1] / 50); I.dataset.l = tingkat(this.isi); I.dataset.k = kondisi(this.isi); this.setel(T, q[2] / 50); T.dataset.l = tingkat(this.tenaga); T.dataset.k = kondisi(this.tenaga); const k = $('kantuk'); k.hidden = !q[5]; k.style.opacity = q[5] / 30;
  }
  pasang() { // once, when the menus are built
    $('kSaldo').prepend(ikon('dompet')); $('kTutup').onclick = () => this.mundur(); const H = $('kHud'); H.append(buat('span', 'kU kW', ikon('dompet'), buat('b', '')), buat('span', 'kU', ikon('pompa'), buat('i', 'kB', buat('u', ''))), buat('span', 'kU', ikon('mangkuk'), buat('i', 'kB', buat('u', '')))); for (const b of $('gaya').children) b.onclick = () => this.pilihMode(b.value);
    saat(() => { this.tampil = ''; this.menu(); this.hud(); });
  }
}

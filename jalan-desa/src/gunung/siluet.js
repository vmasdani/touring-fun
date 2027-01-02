// Kinds of motorcycle: which bikes belong to each, and a small silhouette for each kind, drawn here (side view, nose to the right). Also the lightning mark of the electric ones.
// Used by the bike selection (pilih.js) and the start menu. All of it is inline SVG in the colour of the text, so nothing is loaded.
import { simpul } from './bahasa.js';
// two wheels: x of both axles, height, radius, thickness of the tyre
const roda = (a, b, y, r, w = 3) => `<g fill="none" stroke="currentColor" stroke-width="${w}"><circle cx="${a}" cy="${y}" r="${r}"/><circle cx="${b}" cy="${y}" r="${r}"/></g>`, isi = (d) => `<path d="${d}"/>`, garis = (d, w = 2.4) => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
// [name, bikes in the order they are shown, drawing in a box of 72 by 44]
export const JENIS = {
  bebek: ['Bebek', ['cub', 'grand', 'revo', 'suprax', 'kirana', 'jupiterz', 'mxking', 'supragtr', 'satria', 'sonic'], roda(14, 58, 33, 8.4, 2.4) + isi('M20 14.5q8-2 17 0l1 4H19z') + isi('M8 22q4-4 14-4h15q2 6 5 8 4 1 6-3l3-10 3.5.6-2 13q-2 7-8 8H28q-3-6-8-9-6-3-12-3.6z') + garis('M53 14l5 19M53 14l-1.5-5-6-1', 2.6) + isi('M52 8.5h5l1 4.5h-5z')],
  skuter: ['Skuter', ['vino', 'mio', 'beat', 'vario', 'skywave125', 'ss180', 'sprint'], roda(15, 57, 34.5, 6.4, 3.4) + isi('M12 15.5q8-3 22-.5l2 3.5H12z') + isi('M6.5 27q1-8 7-8H35l2 11h9l5-19 5 1 1 8q6 2 7 7l-9-1-5 5-2 4H25q-1-9-10-9-5 0-8.5 1z') + garis('M53 12l-2-5-5-1', 2.6) + isi('M51 6h5.5l1 5h-5z')],
  maxi: ['Skuter maxi', ['nmax', 'aerok', 'pcx', 'forza', 'xmax', 'skywave', 'srgt', 'xadv'], roda(13, 60, 34.5, 6.8, 3.8) + isi('M3 17l7-3.5 9 .5 6 3 13 1 3 6h5l6-10 5-7 3 1-1 8 8 9 1 4-9 1-6 7H24q-1-9-11-9-4 0-6 1.5L9 23z') + garis('M50 11l-4-2', 2.4)],
  listrik: ['Listrik', ['omo', 'gesits', 'raya', 'foxr', 'fox350', 'fox500', 'volta', 'alva', 'cervo', 'tx3000', 'ola', 'siam', 'kurir'], roda(14, 58, 35, 5.8, 3.8) + isi('M10 14.5h22q3 0 4 3H11z') + isi('M12 19h21l3 13h9l7-22 4 1 3 14 6 4-8 0-6 8H27q-2-8-12-9z') + garis('M54 11l-1.5-5h-6', 2.6) + '<path d="M25.5 20.5l-6 6.3h3.6l-1.6 5.7 6.3-7h-3.7z" fill="var(--kilat,#10150f)"/>'],
  harian: ['Harian', ['ybr', 'thunder', 'win', 'tiger', 'pulsar'], roda(14, 58, 33, 8.2, 2.8) + isi('M5 15.5l11-.5 16 2 3-4q8-4 13-1l3 5-6 5H33l-12-1z') + isi('M31 24h13l3 8-4 4H31l-3-6z') + garis('M14 33l16-1M49 9l9 24M49 9l-6-1.5', 2.6) + '<circle cx="54.5" cy="14.5" r="3.4"/>' + garis('M34 37H17', 2.4)],
  klasik: ['Klasik', ['cb125', 'es2', 'rxk', 'xsrcafe'], roda(14, 58, 33, 8.6, 2) + isi('M9 15q12-2.5 24 0l1 3.5H10z') + isi('M34 18q0-6 8-6.5 7 0 9 4-2 4-8 4.5z') + isi('M31 24h11l2 9-3 3H31z') + garis('M14 33l17-9M14 33l6-14M42 22l6-4M31 35L42 24', 1.8) + garis('M50 9l8 24M50 9l-7-3', 2.2) + '<circle cx="56" cy="14" r="4"/>' + garis('M40 37H8', 2.8)],
  cruiser: ['Cruiser', ['iron', 'glide', 'wing'], roda(13, 60, 34, 7.6, 3) + '<circle cx="13" cy="34" r="7.4" fill="none" stroke="currentColor" stroke-width="4.6"/>' + isi('M2 27q3-8 12-8 8 .3 12 5l12-.5v3l-14 .5q-4-5-10-5-7 0-10 6z') + isi('M13 18.5q0-4.5 4-4 2 4 8 4 5 0 9-3l2 7-12 1q-5-4-11-5z') + isi('M34 21q0-8 10-10 6-.6 7 3-1 6-9 7.5z') + isi('M31 24h13l1 11-3 3H29l-1-5z') + garis('M48 9.5l12 24.5M48 9.5q-2-3-9-2.5', 2.4) + '<circle cx="54.5" cy="14" r="3.4"/>' + garis('M44 35L30 38.5H8', 2.8)],
  naked: ['Sport naked', ['ninjar', 'mt', 'xsr', 'bandit', 'cb', 'naked'], roda(14, 58, 33, 8, 3.8) + isi('M7 9.5l14 4 10 4 4-6q7-4 12-1l4 6-4 6-3 9-7 5h-8l-5-9-10-7z') + garis('M15 33l15-3M49 11l9 22', 3) + garis('M50 9.5l-6-2', 2.4) + isi('M52 10l7 1 1 5-5 3-4-3z')],
  fairing: ['Sport fairing', ['r15', 'r15v2', 'ninjarr', 'cbr', 'cbrkyj', 'r3', 'zx6r'], roda(14, 58, 33, 8, 3.8) + isi('M4 7.5l17 5 10 5 5-6q6-3 10-2l6-6 5 5 6 7-3 4-5-.5-3 7-8 9H31l-6-9-9-9z') + garis('M15 33l14-3M55 19l3 14', 3)],
  trail: ['Trail', ['bros', 'cb150x', 'versys', 'vstrom', 'gs'], roda(13, 59, 32, 9.6, 2.2) + isi('M2 10l16 1 14 2.5 5-3q6-3 11-1l3 4-5 8-4 6-8 3h-6l-4-8-9-6z') + isi('M50 14q10-2 19 5l-1 1q-9-4-17-2z') + garis('M13 32l16-5M50 7l9 25M50 7l-7-3', 2.4) + isi('M50 6l5 2 1 6-5 0z')],
};
const milik = {}; for (const [j, [, L]] of Object.entries(JENIS)) for (const k of L) milik[k] = j;
export const jenis = (k) => milik[k] || 'harian', LISTRIK = JENIS.listrik[1]; // kind of a bike
export const URUT = Object.values(JENIS).flatMap((v) => v[1]); // all bikes, kind by kind
const svg = (kelas, kotak, isinya) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('class', kelas); s.setAttribute('viewBox', kotak); s.setAttribute('fill', 'currentColor'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = isinya; return s; };
export const siluet = (j) => svg('slt', '0 0 72 44', JENIS[j][2]);
export const kilat = () => svg('klt', '0 0 14 22', '<path d="M9.5 0L0 12.5h5.6L3.8 22 14 8.5H8z"/>');
// fills an element with the name of a bike, the electric ones with the lightning mark after it
export function namai(el, k, nama) { el.replaceChildren(simpul(nama), ...(LISTRIK.includes(k) ? [kilat()] : [])); }

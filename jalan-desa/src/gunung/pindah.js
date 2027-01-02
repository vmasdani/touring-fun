// What a jump on the map costs in career mode. The areas of the game are small models of places that are far apart, so between areas the real distance counts: the kilometres by road from the middle of one place to the middle of the next, for each link (tunnel or ferry) between two areas, added up along the shortest way.
// At sea the engine is off: the entry of a ferry in KM counts only the road to the harbour and from the other one. FERI has the fare, and the kilometres at sea, which count when ways are compared.
// Every link of the travel book (`tautan`) needs an entry here; a missing one counts as LUPA km, and tools/cek_pindah.js names it.
import { SPURS } from './terrain.js';
import { kunci } from './buku.js';
const LUPA = 150;
// Kilometres shown for one kilometre of the game's roads (the user's figure, 2027-01-02): the road from Puncak to Jakarta is 22 km long in the game and about 55 km in the world. Every distance that is shown or counted goes through it (the trip, the travel book, the day's distance on the board, what a job or a route guide says), and the bikes use fuel by it (karier.js), so a tank lasts as far as a real one. Circuits are at their real size and are not scaled. The speedometer is not scaled either.
// Between areas there is no road in the game: a jump there counts the real kilometres of KM as they are.
export const NYATA = 2.5;
// approximate: real road distances, rounded to 5 or 10 km (the lake of Maninjau to 5). Keys as in the travel book: the two area ids in the order of the alphabet
export const KM = {
  'puncak,subang': 90, 'dieng,subang': 335, 'dieng,jogja': 115, 'bromo,jogja': 415, 'banyuwangi,bromo': 205, 'banten,puncak': 80, 'bromo,malang': 120, 'bali,balitimur': 80, 'jogja,lawu': 125, 'jogja,merbabu': 60, 'jogja,pacitan': 115, 'lawu,malang': 240,
  'malang,suramadu': 90, 'dieng,merbabu': 110, 'pangandaran,subang': 225, 'banten,ciletuh': 135, 'lawu,pacitan': 90, 'pacitan,tulungagung': 135, 'malang,tulungagung': 115, 'lampung,sumbar': 1080, 'sumbar,toba': 560, 'maninjau,sumbar': 30, 'aceh,toba': 750, 'medan,toba': 170, 'aceh,medan': 580,
  'bali,banyuwangi': 145, 'bali,lombok': 80, 'banyuwangi,lombok': 60, 'banten,lampung': 185, 'aceh,sabang': 15, // by ferry
};
// approximate: [rupiah for a motorcycle with its rider on an ordinary ship, as published 2023 to 2026, rounded; kilometres at sea]
export const FERI = { 'bali,banyuwangi': [32e3, 10], 'bali,lombok': [170e3, 75], 'banyuwangi,lombok': [255e3, 230], 'banten,lampung': [62e3, 30], 'aceh,sabang': [68e3, 35] };
const T = new Map(), ada = new Set(); // area id → [[the next area, key of the link]]; circuits are no areas of their own
function bangun(tautan) { for (const [a, b] of tautan) { const k = kunci(a, b); if (ada.has(k)) continue; ada.add(k); for (const [p, q] of [[a, b], [b, a]]) T.set(p, [...(T.get(p) || []), [q, k]]); } }
// the shortest way from area a to area b through known and unknown areas alike: { km, tiket: rupiah for its ferries }; null when there is none
export function jarakNyata(a, b, tautan) {
  if (!T.size) bangun(tautan); const D = new Map([[a, { km: 0, laut: 0, tiket: 0 }]]), jauh = (q) => D.get(q).km + D.get(q).laut, sisa = new Set([a]), beres = new Set();
  while (sisa.size) { let n = null; for (const q of sisa) if (!n || jauh(q) < jauh(n)) n = q; sisa.delete(n); beres.add(n); const d = D.get(n); if (n === b) return d; for (const [q, k] of T.get(n) || []) { if (beres.has(q)) continue; const [tiket, l] = FERI[k] || [0, 0], e = { km: d.km + (KM[k] ?? LUPA), laut: d.laut + l, tiket: d.tiket + tiket }; if (!D.has(q) || e.km + e.laut < jauh(q)) { D.set(q, e); sisa.add(q); } } } return null;
}
export const gerbang = (id) => { const L = SPURS.find((k) => k.to === id); return L ? { x: L.ax, z: L.az } : null; }; // where the side road to a circuit leaves the road of its area

// World map: Java, Madura, Bali and Lombok with their real coastline (OpenStreetMap, see pulau.js). Latitude is stretched so that the long islands fill the picture.
import { DARAT, JAUH } from './pulau.js';
import { t as kata, bahasa } from './bahasa.js';
const GUNUNG = [106.73, -6.72, 107.6, -6.77, 107.73, -7.32, 108.4, -6.89, 109.21, -7.24, 110.03, -7.34, 110.44, -7.5, 110.88, -6.62, 111.19, -7.63, 111.76, -7.81, 112.31, -7.93, 112.59, -7.76, 112.92, -8.11, 113.57, -7.97, 114.05, -8.12, 115.09, -8.33, 115.51, -8.34, 116.47, -8.41]; // Salak, Tangkuban Parahu, Papandayan, Ciremai, Slamet, Sindoro and Sumbing, Merapi, Muria, Lawu, Wilis, Kelud, Arjuno, Semeru, Argopuro, Raung, Batukaru, Agung, Rinjani
// position of each area; the label goes to the left (-1), right (1), above (2) or below (-2); a fourth value 1 puts the circuit badge on the right, a fifth moves 'Kamu di sini' sideways, clear of the ships and of the dots and labels of the neighbours
export const TITIK = { banten: [106.3, -6.5, 2], puncak: [107, -6.7, -2, 0, 110], subang: [107.76, -6.57, 1], dieng: [109.91, -7.21, 2], jogja: [110.37, -7.8, -2, 0, -80], bromo: [112.95, -7.94, -2, 0, 40], banyuwangi: [114.25, -7.95, 2], bali: [115.15, -8.38, 2, 0, 30], lombok: [116.3, -8.65, 2, 1] };
TITIK.malang = [112.3, -8.17, -2]; TITIK.bromo[0] = 113.27; // Malang left of Bromo, its label below (the west is Pacitan's); both a little apart, or its dot covers the label of Bromo
// sea links: the road to the harbour, the ferry line (the sea lanes of OpenStreetMap, simplified) and the road on the other side; k = where the ship is drawn
const LAUT = { 'bali,banyuwangi': { a: 'banyuwangi', b: 'bali', darat: [114.36, -8.03, 114.4, -8.143], laut: [114.4, -8.143, 114.437, -8.162], tiba: [114.437, -8.162, 114.65, -8.33, 114.95, -8.43], k: [114.52, -7.99] }, 'bali,lombok': { a: 'bali', b: 'lombok', darat: [115.3, -8.47, 115.4, -8.52, 115.509, -8.533], laut: [115.509, -8.533, 116.014, -8.702, 116.077, -8.73], tiba: [116.077, -8.73, 116.18, -8.67], k: [115.77, -8.62] }, 'banyuwangi,lombok': { a: 'banyuwangi', b: 'lombok', darat: [114.2, -7.82, 114.211, -7.717], laut: [114.211, -7.717, 115.5, -7.99, 115.9, -8.3, 115.98, -8.62, 116.077, -8.73], tiba: [116.077, -8.73, 116.18, -8.67], k: [114.52, -7.77] } };
TITIK.balitimur = [115.6, -8.3, 2, 0, 50]; TITIK.bali = [115.15, -8.38, -1]; TITIK.lombok = [116.3, -8.65, -2, 1]; // East Bali beside Bali: the labels of Bali (left) and Lombok (below) make room
TITIK.lawu = [111.19, -7.66, 1];
TITIK.pangandaran = [108.65, -7.68, -2];
TITIK.merbabu = [110.5, -7.4, 1, 0, 215]; // Merbabu and Merapi, north of Jogja; its label and Lawu's go east, between the dots of Dieng, Jogja and Surabaya
TITIK.ciletuh = [106.45, -7.25, -2];
TITIK.pacitan = [111.1, -8.2, -2];
TITIK.suramadu = [112.78, -7.18, 2];
const NAMA = { puncak: 'Puncak dan Jakarta' };
export const DW = 1600, DH = 1000; const px = (lon) => 40 + (lon - 105) * 129, py = (lat) => 155 + (-5.88 - lat) * 228;
export const at = (id) => [px(TITIK[id][0]), py(TITIK[id][1])];
function shape(a) { const p = new Path2D(); for (let i = 0; i < a.length; i += 2) p.lineTo(px(a[i]), py(a[i + 1])); p.closePath(); return p; }
function line(a) { const p = new Path2D(), n = a.length / 2, q = (i) => [px(a[i * 2]), py(a[i * 2 + 1])]; p.moveTo(...q(0)); for (let i = 1; i < n - 1; i++) { const [x, y] = q(i), [u, v] = q(i + 1), e = i === n - 2; p.quadraticCurveTo(x, y, e ? u : (x + u) / 2, e ? v : (y + v) / 2); } if (n === 2) p.lineTo(...q(1)); return p; }
let base = null, baseB = ''; // the painted map, and the language of the names in it
function paint() {
  const c = document.createElement('canvas'); c.width = DW; c.height = DH; const g = c.getContext('2d'), land = DARAT.map(shape), jauh = JAUH.map(shape); g.fillStyle = '#1f4453'; g.fillRect(0, 0, DW, DH); g.lineJoin = 'round';
  for (const [w, s] of [[64, '#234c5c'], [34, '#2a5767'], [14, '#356777']]) { g.lineWidth = w; g.strokeStyle = s; for (const p of [...land, ...jauh]) g.stroke(p); }
  g.fillStyle = '#3d5749'; for (const p of jauh) g.fill(p);
  for (const p of land) { g.save(); g.clip(p); g.fillStyle = '#587f4c'; g.fillRect(0, 0, DW, DH);
    for (let i = 0; i < GUNUNG.length; i += 2) { const x = px(GUNUNG[i]), y = py(GUNUNG[i + 1]), r = g.createRadialGradient(x, y, 4, x, y, 88); r.addColorStop(0, 'rgba(44,74,44,.85)'); r.addColorStop(1, 'rgba(44,74,44,0)'); g.fillStyle = r; g.fillRect(x - 90, y - 90, 180, 180); }
    g.restore(); g.lineWidth = 3; g.strokeStyle = '#d8cc98'; g.stroke(p); }
  for (let i = 0; i < GUNUNG.length; i += 2) { const x = px(GUNUNG[i]), y = py(GUNUNG[i + 1]) - 6, k = 13; g.fillStyle = '#9db585'; g.beginPath(); g.moveTo(x - k * 1.5, y + k); g.lineTo(x, y - k); g.lineTo(x + k * 1.5, y + k); g.fill(); g.fillStyle = '#4b6b48'; g.beginPath(); g.moveTo(x, y - k); g.lineTo(x + k * 1.5, y + k); g.lineTo(x + 2, y + k); g.lineTo(x + 5, y + 2); g.fill(); }
  g.fillStyle = 'rgba(214,232,236,.6)'; g.textAlign = 'center'; g.font = '600 30px "Barlow Condensed",sans-serif'; g.fillText(kata('Laut Jawa'), px(110.6), py(-6.05)); g.fillText(kata('Samudra Hindia'), px(107.6), py(-8.7));
  g.textAlign = 'right'; g.font = '500 27px "Barlow Condensed",sans-serif'; g.fillText('© OpenStreetMap contributors', DW - 18, DH - 20); return c; // the credit that the licence of the coastline (ODbL) asks for
}
// links: pairs of ids. here = area of the player, sel = highlighted area, seen(id) = already visited
export function drawWorld(g, { links, here, sel, seen, circuit, checker, name, bagian }) {
  if (!base || baseB !== bahasa) { baseB = bahasa; base = paint(); document.fonts?.ready.then(() => { base = paint(); }); } g.clearRect(0, 0, DW, DH); g.drawImage(base, 0, 0); g.lineCap = g.lineJoin = 'round'; g.textBaseline = 'middle'; const ships = [];
  const stroke = (p, sea, on) => { g.setLineDash(sea ? [2, 13] : []); g.lineWidth = sea ? 8 : 13; g.strokeStyle = 'rgba(13,20,17,.7)'; g.stroke(p); g.lineWidth = sea ? 5 : 7; g.strokeStyle = on ? '#f4b41a' : sea ? '#bfe3ee' : '#f6f3ea'; g.stroke(p); }, lit = (l) => sel && (l[0] === sel || l[1] === sel);
  for (const l of [...links].sort((p, q) => lit(p) - lit(q))) { const [a, b, sea] = l, S = sea && LAUT[[a, b].sort().join()], on = lit(l); // the lit links come last: two ferries leave from the same area
    if (S) { stroke(line([...TITIK[S.a].slice(0, 2), ...S.darat]), false, on); stroke(line([...S.tiba, ...TITIK[S.b].slice(0, 2)]), false, on); stroke(line(S.laut), true, on); ships.push([px(S.k[0]), py(S.k[1])]); continue; }
    const [x, y] = at(a), [u, v] = at(b), p = new Path2D(); p.moveTo(x, y); p.quadraticCurveTo((x + u) / 2 + (v - y) * 0.12, (y + v) / 2 - (u - x) * 0.07, u, v); stroke(p, sea, on); if (sea) ships.push([(x + u) / 2, (y + v) / 2 - 4]); }
  g.setLineDash([]); for (const [x, y] of ships) { g.fillStyle = '#fff'; g.strokeStyle = 'rgba(12,20,17,.85)'; g.lineWidth = 4; const p = new Path2D('M-20 2H20L13 13H-14ZM-10 -6H11V2H-10ZM-3 -13H4V-6H-3Z'); g.save(); g.translate(x, y); g.stroke(p); g.fill(p); g.restore(); }
  for (const id in TITIK) {
    const [x, y] = at(id), on = id === sel, r = 22 + (on ? 6 : 0), side = TITIK[id][2]; g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = on ? '#f4b41a' : seen(id) ? '#1e7a4c' : '#c0261f'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#fff'; g.stroke(); { const [n, N] = bagian ? bagian(id) : [0, 0]; if (n) { g.beginPath(); g.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + (n / N) * Math.PI * 2); g.lineWidth = 7; g.strokeStyle = n === N ? '#6fe39a' : '#ffc533'; g.stroke(); } } // the rim fills with the share of its places found
    if (circuit(id)) checker(g, x + (TITIK[id][3] || -1) * (r + 12), y + (side === 2 ? r + 8 : -r - 8), 17, on); // this area has a circuit
    if (id === here) { g.lineWidth = 4; g.strokeStyle = '#fff'; g.beginPath(); g.arc(x, y, r + 13, 0, 7); g.stroke(); }
    g.font = `700 52px "Barlow Condensed",sans-serif`; const off = r + (id === here ? 24 : 14), tx = x + (Math.abs(side) === 1 ? side * off : 0), ty = y + (Math.abs(side) === 2 ? -Math.sign(side) * (off + 22) : 0); g.textAlign = side === 1 ? 'left' : side === -1 ? 'right' : 'center';
    const t = kata(NAMA[id] || name(id)), sini = kata('Kamu di sini'); let lx = tx; if (side === -1 || Math.abs(side) === 2) { const w = g.measureText(t).width; lx = side === -1 ? Math.max(tx, w + 12) : Math.min(DW - 14 - w / 2, Math.max(tx, w / 2 + 14)); } g.lineWidth = 8; g.strokeStyle = 'rgba(12,20,17,.85)'; g.strokeText(t, lx, ty); g.fillStyle = on ? '#ffd470' : '#fff'; g.fillText(t, lx, ty);
    if (id === here) { const y2 = ty + (side === 2 ? -48 : 46), hx = lx + (TITIK[id][4] || 0); g.font = '600 36px "Barlow Condensed",sans-serif'; g.lineWidth = 6; g.strokeText(sini, hx, y2); g.fillStyle = '#ffd470'; g.fillText(sini, hx, y2); }
  }
}
// area under a point of the picture
export function pick(x, y) { let b = 70, id = null; for (const k in TITIK) { const [u, v] = at(k), d = Math.hypot(u - x, v - y); if (d < b) { b = d; id = k; } } return id; }

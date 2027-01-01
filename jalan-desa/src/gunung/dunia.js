// World map: Sumatra, Java, Madura, Bali and Lombok with their real coastline (OpenStreetMap, see pulau.js), one scale both ways. Malaya, Kalimantan and Sumbawa are far land without areas.
import { DARAT, JAUH } from './pulau.js';
import { t as kata, bahasa } from './bahasa.js';
import { SITES } from './terrain.js';
const GUNUNG = [97.17, 3.76, 98.39, 3.17, 99.98, 0.08, 101.26, -1.7, 103.13, -4.03, 106.73, -6.72, 107.6, -6.77, 107.73, -7.32, 108.4, -6.89, 109.21, -7.24, 110.03, -7.34, 110.44, -7.5, 110.88, -6.62, 111.19, -7.63, 111.76, -7.81, 112.31, -7.93, 112.59, -7.76, 112.92, -8.11, 113.57, -7.97, 114.05, -8.12, 115.09, -8.33, 115.51, -8.34, 116.47, -8.41]; // Leuser, Sinabung, Talamau, Kerinci, Dempo, Salak, Tangkuban Parahu, Papandayan, Ciremai, Slamet, Sindoro and Sumbing, Merapi, Muria, Lawu, Wilis, Kelud, Arjuno, Semeru, Argopuro, Raung, Batukaru, Agung, Rinjani
// each area: longitude and latitude of its dot, then its label: x and y in the picture and which part of the text lies there (-1 its end, 0 its middle, 1 its start). A label that stands away from its dot gets a line to it. A sixth value [dx, dy] is the place of the circuit badge.
// Java is small on this map: its labels stand in rows in the sea north and south of it. Placed with the real text widths (tools/cek_dunia.js tests every label, dot, line, ship and 'Kamu di sini' against each other); move one and run that test.
export const TITIK = {
  sabang: [95.3, 5.9, 135, 24, -1], aceh: [95.5, 5.35, 203, 57, 1], toba: [98.85, 2.62, 404, 221, 1], sumbar: [100.45, -0.35, 500, 385, 1], lampung: [105.3, -5.3, 745, 696, -1],
  banten: [106.2, -6.45, 799, 752, -1], ciletuh: [106.5, -7.2, 828, 842, -1], puncak: [106.95, -6.7, 870, 880, -1, [17, 17]], subang: [107.7, -6.6, 912, 736, 0, [19, 15]], pangandaran: [108.6, -7.65, 966, 874, 0],
  dieng: [109.9, -7.2, 1035, 768, 0], merbabu: [110.5, -7.25, 1115, 706, 0], jogja: [110.38, -7.92, 1070, 908, 0], lawu: [111.25, -7.58, 1130, 768, 0], pacitan: [111.1, -8.2, 1096, 941, 0],
  malang: [112.45, -8.1, 1212, 904, 0], suramadu: [112.8, -7.2, 1290, 768, -1], bromo: [113.2, -7.9, 1262, 914, 1], banyuwangi: [114.2, -7.95, 1300, 782, 1], bali: [115.0, -8.45, 1362, 934, 1],
  maninjau: [99.93, -0.32, 424, 397, -1],
  medan: [98.67, 3.59, 420, 150, 1],
  tulungagung: [111.76, -8.29, 1158, 976, 1], balitimur: [115.6, -8.3, 1398, 848, 1], lombok: [116.3, -8.62, 1451, 895, 1, [6, 24]],
};
// sea links: the road to the harbour, the ferry line (the sea lanes of OpenStreetMap, simplified) and the road on the other side; k = where the ship is drawn
const LAUT = {
  'bali,banyuwangi': { a: 'banyuwangi', b: 'bali', darat: [114.36, -8.03, 114.4, -8.143], laut: [114.4, -8.143, 114.437, -8.162], tiba: [114.437, -8.162, 114.65, -8.33], k: [114.45, -8.45] },
  'bali,lombok': { a: 'bali', b: 'lombok', darat: [115.3, -8.47, 115.4, -8.52, 115.509, -8.533], laut: [115.509, -8.533, 116.014, -8.702, 116.077, -8.73], tiba: [116.077, -8.73, 116.18, -8.67], k: [115.8, -8.8] },
  'banyuwangi,lombok': { a: 'banyuwangi', b: 'lombok', darat: [114.2, -7.82, 114.211, -7.717], laut: [114.211, -7.717, 115.5, -7.99, 115.9, -8.3, 115.98, -8.62, 116.077, -8.73], tiba: [116.077, -8.73, 116.18, -8.67], k: [115.35, -7.8] },
  'banten,lampung': { a: 'banten', b: 'lampung', darat: [106.1, -6.2, 105.996, -5.931], laut: [105.996, -5.931, 105.989, -5.924, 105.869, -5.894, 105.766, -5.868, 105.755, -5.871], tiba: [105.755, -5.871, 105.6, -5.65], k: [106.1, -5.62] }, // Merak to Bakauheni
  'aceh,sabang': { a: 'aceh', b: 'sabang', darat: [95.4, 5.48, 95.295, 5.565], laut: [95.295, 5.565, 95.297, 5.576, 95.34, 5.719, 95.353, 5.798, 95.348, 5.827], tiba: [95.348, 5.827, 95.33, 5.86], k: [95.92, 5.95] }, // Ulee Lheue to Balohan
};
const NAMA = { puncak: 'Puncak dan Jakarta', sumbar: 'Sumatera Barat' }, ADA = (id) => id === 'puncak' || SITES.some((s) => s.id === id); // an area that is not built yet is left out
export const DW = 1600, DH = 1000; const KP = 60, R = 13, px = (lon) => (lon - 92.5) * KP, py = (lat) => (6.3 - lat) * KP, HURUF = '"Barlow Condensed",sans-serif';
export const at = (id) => [px(TITIK[id][0]), py(TITIK[id][1])];
function shape(a) { const p = new Path2D(); for (let i = 0; i < a.length; i += 2) p.lineTo(px(a[i]), py(a[i + 1])); p.closePath(); return p; }
function line(a) { const p = new Path2D(), n = a.length / 2, q = (i) => [px(a[i * 2]), py(a[i * 2 + 1])]; p.moveTo(...q(0)); for (let i = 1; i < n - 1; i++) { const [x, y] = q(i), [u, v] = q(i + 1), e = i === n - 2; p.quadraticCurveTo(x, y, e ? u : (x + u) / 2, e ? v : (y + v) / 2); } if (n === 2) p.lineTo(...q(1)); return p; }
let base = null, baseB = '', KOTAK = {}; // the painted map, the language of the names in it, and the boxes of the labels as last drawn
function paint() {
  const c = document.createElement('canvas'); c.width = DW; c.height = DH; const g = c.getContext('2d'), land = DARAT.map(shape), jauh = JAUH.map(shape); g.fillStyle = '#1c2f38'; g.fillRect(0, 0, DW, DH); g.lineJoin = 'round';
  for (const [w, s] of [[38, '#20353f'], [20, '#253c47'], [8, '#2c4652']]) { g.lineWidth = w; g.strokeStyle = s; for (const p of [...land, ...jauh]) g.stroke(p); }
  g.fillStyle = '#363f3b'; for (const p of jauh) g.fill(p);
  g.fillStyle = '#56635b'; for (const p of land) g.fill(p); g.save(); const semua = new Path2D(); for (const p of land) semua.addPath(p); g.clip(semua);
  for (let i = 0; i < GUNUNG.length; i += 2) { const x = px(GUNUNG[i]), y = py(GUNUNG[i + 1]), r = g.createRadialGradient(x, y, 2, x, y, 36); r.addColorStop(0, 'rgba(34,42,38,.6)'); r.addColorStop(1, 'rgba(34,42,38,0)'); g.fillStyle = r; g.fillRect(x - 46, y - 46, 92, 92); }
  g.restore(); g.lineWidth = 1.6; g.strokeStyle = 'rgba(255,255,255,.5)'; for (const p of land) g.stroke(p);
  for (let i = 0; i < GUNUNG.length; i += 2) { const x = px(GUNUNG[i]), y = py(GUNUNG[i + 1]) - 3, k = 6.5; g.fillStyle = '#98a39c'; g.beginPath(); g.moveTo(x - k * 1.5, y + k); g.lineTo(x, y - k); g.lineTo(x + k * 1.5, y + k); g.fill(); g.fillStyle = '#3d4742'; g.beginPath(); g.moveTo(x, y - k); g.lineTo(x + k * 1.5, y + k); g.lineTo(x + 1, y + k); g.lineTo(x + 2.5, y + 1); g.fill(); }
  g.fillStyle = 'rgba(214,232,236,.6)'; g.textAlign = 'center'; g.font = '600 28px ' + HURUF; g.fillText(kata('Laut Jawa'), px(113.1), py(-5.15)); g.fillText(kata('Samudra Hindia'), px(98.6), py(-4.6)); g.fillStyle = 'rgba(214,232,236,.34)'; g.fillText('Kalimantan', px(113.6), py(-1.2));
  g.fillStyle = 'rgba(214,232,236,.6)'; g.textAlign = 'left'; g.font = '500 24px ' + HURUF; g.fillText('© OpenStreetMap contributors', 18, DH - 18); return c; // the credit that the licence of the coastline (ODbL) asks for
}
const kena = (a, b, m = 0) => a[0] < b[2] + m && b[0] < a[2] + m && a[1] < b[3] + m && b[1] < a[3] + m, titikKotak = (id, r) => { const [x, y] = at(id); return [x - r, y - r, x + r, y + r]; };
function tali(id, K) { const b = K[id], [x, y] = at(id), cx = Math.min(Math.max(x, b[0]), b[2]), cy = Math.min(Math.max(y, b[1]), b[3]), d = Math.hypot(cx - x, cy - y); return d < R + 12 ? null : [x + ((cx - x) / d) * (R + 3), y + ((cy - y) / d) * (R + 3), cx - ((cx - x) / d) * 3, cy - ((cy - y) / d) * 3]; } // the line from a dot to its label, when the label stands away
function garisKena(L, b) { for (let i = 0; i <= 20; i++) { const x = L[0] + ((L[2] - L[0]) * i) / 20, y = L[1] + ((L[3] - L[1]) * i) / 20; if (x > b[0] - 2 && x < b[2] + 2 && y > b[1] - 2 && y < b[3] + 2) return true; } return false; }
// where 'Kamu di sini' goes: the first free spot below, above, after or before the label, then round the dot; clear of every label, dot, line and ship
function sini(id, ids, K, w, h, kapal) {
  const b = K[id], [x, y] = at(id), mx = (b[0] + b[2]) / 2, my = (b[1] + b[3]) / 2, C = [];
  for (const dy of [b[3] + 3, b[1] - 3 - h]) C.push([mx - w / 2, dy, mx + w / 2, dy + h], [b[0], dy, b[0] + w, dy + h], [b[2] - w, dy, b[2], dy + h]);
  C.push([b[2] + 10, my - h / 2, b[2] + 10 + w, my + h / 2], [b[0] - 10 - w, my - h / 2, b[0] - 10, my + h / 2]);
  for (const d of [44, 62, 82]) for (const k of [0, 6, 3, 9, 1, 5, 7, 11, 2, 4, 8, 10]) { const u = Math.sin((k * Math.PI) / 6), v = -Math.cos((k * Math.PI) / 6), cx = x + u * (d + (w / 2 - 14) * Math.abs(u)), cy = y + v * d; C.push([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]); }
  return C.find((c) => c[0] > 6 && c[2] < DW - 6 && c[1] > 6 && c[3] < DH - 6 && !ids.some((o) => kena(c, K[o], o === id ? 1 : 3) || kena(c, titikKotak(o, o === id ? R + 16 : R + 3)) || (K[o].tali && garisKena(K[o].tali, c))) && !kapal.some(([u, v]) => kena(c, [u - 12, v - 9, u + 12, v + 9]))) || C[0];
}
// links: pairs of ids. here = area of the player, sel = highlighted area, seen(id) = already visited
export function drawWorld(g, { links, here, sel, seen, circuit, checker, name, bagian }) {
  if (!base || baseB !== bahasa) { baseB = bahasa; base = paint(); document.fonts?.ready.then(() => { base = paint(); }); } g.clearRect(0, 0, DW, DH); g.drawImage(base, 0, 0); g.lineCap = g.lineJoin = 'round'; g.textBaseline = 'middle'; const ships = [], ids = Object.keys(TITIK).filter(ADA), K = {};
  g.font = '700 34px ' + HURUF; const f = Math.min(1, 162 / g.measureText('Pangandaran').width), F1 = `700 ${34 * f}px ${HURUF}`, F2 = `600 ${24 * f}px ${HURUF}`; // a wider stand-in font (offline) is drawn smaller, so that every label keeps its room
  g.font = F1; for (const id of ids) { const [, , lx, ly, al] = TITIK[id], t = kata(NAMA[id] || name(id)), m = g.measureText(t), w = m.width, x0 = lx - (al < 0 ? w : al ? 0 : w / 2); K[id] = [x0, ly - m.actualBoundingBoxAscent - 1, x0 + w, ly + m.actualBoundingBoxDescent + 1]; K[id].t = t; } /* the box of the ink: a name with g or j reaches lower */ for (const id of ids) K[id].tali = tali(id, K); KOTAK = K;
  const stroke = (p, sea, on) => { g.setLineDash(sea ? [1.5, 7] : []); g.lineWidth = sea ? 5 : 7.5; g.strokeStyle = 'rgba(13,20,17,.7)'; g.stroke(p); g.lineWidth = sea ? 3 : 4; g.strokeStyle = on ? '#f4b41a' : sea ? '#bfe3ee' : '#f6f3ea'; g.stroke(p); }, lit = (l) => sel && (l[0] === sel || l[1] === sel);
  for (const l of [...links].sort((p, q) => lit(p) - lit(q))) { const [a, b, sea] = l, S = sea && LAUT[[a, b].sort().join()], on = lit(l); if (!ADA(a) || !ADA(b) || !TITIK[a] || !TITIK[b]) continue; // the lit links come last: two ferries leave from the same area
    if (S) { stroke(line([...TITIK[S.a].slice(0, 2), ...S.darat]), false, on); stroke(line([...S.tiba, ...TITIK[S.b].slice(0, 2)]), false, on); stroke(line(S.laut), true, on); ships.push([px(S.k[0]), py(S.k[1])]); continue; }
    const [x, y] = at(a), [u, v] = at(b), p = new Path2D(); p.moveTo(x, y); p.quadraticCurveTo((x + u) / 2 + (v - y) * 0.12, (y + v) / 2 - (u - x) * 0.07, u, v); stroke(p, sea, on); if (sea) ships.push([(x + u) / 2, (y + v) / 2 - 4]); }
  g.setLineDash([]); for (const [x, y] of ships) { g.fillStyle = '#fff'; g.strokeStyle = 'rgba(12,20,17,.85)'; g.lineWidth = 5; const p = new Path2D('M-20 2H20L13 13H-14ZM-10 -6H11V2H-10ZM-3 -13H4V-6H-3Z'); g.save(); g.translate(x, y); g.scale(0.52, 0.52); g.stroke(p); g.fill(p); g.restore(); }
  for (const id of ids) { const L = K[id].tali; if (!L) continue; const p = new Path2D(); p.moveTo(L[0], L[1]); p.lineTo(L[2], L[3]); g.lineWidth = 4.5; g.strokeStyle = 'rgba(12,20,17,.7)'; g.stroke(p); g.lineWidth = 2; g.strokeStyle = id === sel ? '#ffd470' : '#fff'; g.stroke(p); }
  for (const id of ids) {
    const [x, y] = at(id), on = id === sel, r = R + (on ? 3 : 0); g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = on ? '#f4b41a' : seen(id) ? '#1e7a4c' : '#c0261f'; g.fill(); g.lineWidth = 3; g.strokeStyle = '#fff'; g.stroke(); { const [n, N] = bagian ? bagian(id) : [0, 0]; if (n) { g.beginPath(); g.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + (n / N) * Math.PI * 2); g.lineWidth = 4.5; g.strokeStyle = n === N ? '#6fe39a' : '#ffc533'; g.stroke(); } } // the rim fills with the share of its places found
    if (circuit(id)) { const [dx, dy] = TITIK[id][5] || [17, -17]; checker(g, x + dx, y + dy, 9.5, on); } // this area has a circuit
    if (id === here) { g.lineWidth = 3; g.strokeStyle = '#fff'; g.beginPath(); g.arc(x, y, r + 8, 0, 7); g.stroke(); }
  }
  g.textAlign = 'left'; g.font = F1; for (const id of ids) { const b = K[id]; g.lineWidth = 7; g.strokeStyle = 'rgba(12,20,17,.85)'; g.strokeText(b.t, b[0], TITIK[id][3]); g.fillStyle = id === sel ? '#ffd470' : '#fff'; g.fillText(b.t, b[0], TITIK[id][3]); }
  if (K[here]) { const t = kata('Kamu di sini'); g.font = F2; const m = g.measureText(t), c = sini(here, ids, K, m.width, 2 * Math.max(m.actualBoundingBoxAscent, m.actualBoundingBoxDescent) + 2, ships); g.lineWidth = 5; g.strokeStyle = 'rgba(12,20,17,.85)'; g.strokeText(t, c[0], (c[1] + c[3]) / 2); g.fillStyle = '#ffd470'; g.fillText(t, c[0], (c[1] + c[3]) / 2); }
}
// area under a point of the picture: its dot or its label
export function pick(x, y) { let b = 34, id = null; for (const k in KOTAK) { const [u, v] = at(k), d = Math.hypot(u - x, v - y); if (d < b) { b = d; id = k; } } if (!id) for (const k in KOTAK) { const q = KOTAK[k]; if (x > q[0] - 6 && x < q[2] + 6 && y > q[1] - 4 && y < q[3] + 4) id = k; } return id; }

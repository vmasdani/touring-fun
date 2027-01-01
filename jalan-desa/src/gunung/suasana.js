// Sounds of the place: quiet recorded loops that fade in by where the rider is (files in assets/sound/tempat, all CC0, see CREDITS.md).
// They stay well below the engine. A file is fetched the first time its place comes near, never before the first key or click; without it that sound is simply missing.
import { siteAt, shore, tea, terr, locate, PLACES, ZN, VIL, CITY, CITY0, WALL } from './terrain.js';
import { smooth } from '../road.js';
// gain: loudness at full weight (all files have the same level, -24 dB); len: seconds of the loop, which starts PAD seconds into the file
export const BEDS = { ombak: { gain: 0.24, len: 34 }, angin: { gain: 0.23, len: 19 }, rimba: { gain: 0.15, len: 30, kicau: 0.7 } /* kicau: loudness of its bird calls beside its cicadas */, burung: { gain: 0.05, len: 34 } /* the field birds were too loud for the user (2027-01-01); forest and insects stay */, serangga: { gain: 0.13, len: 24 }, ramai: { gain: 0.2, len: 28 } }; const PAD = 0.1, DIR = 'assets/sound/tempat/';
const BUSY = new Set(['warung', 'pantjoran', 'pik', 'hi', 'malioboro', 'tugu', 'bandung', 'subang', 'lembang', 'kuta', 'ubud', 'mataram', 'sade', 'borobudur', 'gilimanuk', 'wonosobo', 'tosari', 'banyuwangi', 'situbondo', 'ketapang', 'grandbatavia', 'cadaskukun', 'citorek']), WOODS = { subang: 0.9, dieng: 0.8, jogja: 0.7, bromo: 0.5, bali: 0.85, lombok: 0.4, banyuwangi: 0.8, banten: 0.8 };
WOODS.malang = 0.8; for (const id of ['batu', 'tugumalang', 'jodipan', 'balekambang']) BUSY.add(id);
WOODS.balitimur = 0.8; for (const k of ['tirtagangga', 'besakih', 'candidasa']) BUSY.add(k); // East Bali
WOODS.lawu = 0.9; for (const k of ['tawangmangu', 'sarangan', 'cemorosewu']) BUSY.add(k); // Gunung Lawu
BUSY.add('plaosan'); // the vegetable market on the side of Magetan
WOODS.pangandaran = 0.8; for (const k of ['pangandaran', 'pananjung', 'batukaras']) BUSY.add(k);
WOODS.merbabu = 0.75; for (const k of ['ketep', 'selo', 'ambarawa', 'sidomukti', 'rawapening']) BUSY.add(k); // Merbabu and Merapi
WOODS.ciletuh = 0.8; for (const k of ['karanghawu', 'palabuhanratu', 'palangpang', 'puncakdarma']) BUSY.add(k); // Ciletuh dan Pelabuhan Ratu
WOODS.pacitan = 0.8; for (const k of ['telengria', 'klayar', 'goagong', 'watukarung']) BUSY.add(k); // Pacitan
WOODS.suramadu = 0.4; for (const k of ['tugupahlawan', 'jembatanmerah', 'bangkalan', 'kenjeran', 'siringkemuning']) BUSY.add(k); // Surabaya and Madura
WOODS.lampung = 0.8; for (const k of ['bakauheni', 'canti', 'kalianda', 'bandarlampung', 'monumenkrakatau', 'dermagaketapang']) BUSY.add(k); // Lampung
WOODS.toba = 0.75; for (const k of ['berastagi', 'parapat', 'tomok', 'tuktuk', 'siallagan']) BUSY.add(k); // Danau Toba
WOODS.sumbar = 0.8; BUSY.add('jamgadang'); // Sumatera Barat
WOODS.sabang = 0.85; for (const k of ['balohan', 'iboih', 'gapang', 'kotasabang', 'sumurtiga', 'kilometernol']) BUSY.add(k); // Sabang
WOODS.aceh = 0.8; for (const k of ['baiturrahman', 'museumaceh', 'uleelheue', 'lampuuk']) BUSY.add(k); // Banda Aceh
WOODS.tulungagung = 0.75; for (const k of ['prigi', 'gemah', 'watulimo', 'karanggongso']) BUSY.add(k);
WOODS.maninjau = 0.8; for (const k of ['kampungmaninjau', 'bayur', 'linggai']) BUSY.add(k);
WOODS.medan = 0.8; for (const k of ['kantorposmedan', 'titigantung', 'tjongafie', 'almashun', 'istanamaimun', 'penatapan']) BUSY.add(k); // Medan
const RAYS = Array.from({ length: 12 }, (_, i) => [Math.sin(i * 0.5236), Math.cos(i * 0.5236)]), _l = {};
function seaDist(x, z) { for (let d = 12; d <= 252; d += 24) for (const [a, b] of RAYS) if (terr(x + a * d, z + b * d) < 0) return d; return 999; } // metres to the sea in a region
const around = (f, x, z) => { let k = 0; for (const r of [0, 50, 110]) for (let i = 0; i < 12; i += 3) if (f(x + RAYS[i][0] * r, z + RAYS[i][1] * r)) k++; return Math.min(1, k / 4); }; // share of the surroundings covered by tea or fields
// how strongly each sound belongs to a place, 0..1; w: speed (m/s), night 0..1, rain 0..1
export function mix(x, z, { v = 0, night = 0, rain = 0, inside = false } = {}) {
  const o = { ombak: 0, angin: 0, rimba: 0, burung: 0, serangga: 0, ramai: 0 }; if (inside) return o; const st = siteAt(x, z), l = locate(x, z, _l), zn = l ? ZN[l.i] : 0; let town = 0, sand = 0, wood = 0, field = 0;
  let busy = 0; for (const p of PLACES) { if ((p.site || null) !== st || p.shop === 'spbu') continue; const d = Math.hypot(x - (p.r ? p.x : p.at[0]), z - (p.r ? p.z : p.at[1])); if (d < 110) busy = Math.max(busy, (BUSY.has(p.id) ? 1 : p.r ? 0.55 : 0.3) * (1 - smooth(25, 110, d))); }
  if (!st) { o.ombak = Math.max(1 - smooth(45, 260, z - shore(x)), 0.35 * smooth(WALL - 130, WALL, z)); town = Math.max(smooth(CITY0 - 40, CITY0 + 120, z), zn === VIL ? 0.6 : 0); field = z < CITY0 ? around(tea, x, z) : 0; wood = z < CITY0 ? 1 - 0.75 * field : 0; }
  else {
    const e = st.cx - x, n = z - st.cz; if (st.sea) o.ombak = 1 - smooth(40, 240, seaDist(x, z)); for (const [a, b, r] of st.towns || []) town = Math.max(town, 1 - smooth(r * 0.75, r * 1.15, Math.hypot(e - a, n - b))); if (zn === VIL) town = Math.max(town, 0.6);
    if (st.id === 'bromo') { sand = Math.max(st.ash?.(e, n) || 0, st.wall?.(e, n) || 0, 0.75 * (st.sabana?.(e, n) || 0)); o.angin = Math.min(1, sand); }
    else if (st.sabana) { sand = 0.75 * st.sabana(e, n); o.angin = sand; } // a savanna without ash
    field = around((a, b) => st.tea?.(a, b) || st.farm?.(a, b) || st.rice?.(a, b), e, n); wood = (WOODS[st.id] ?? 0.3) * (1 - 0.6 * field);
  }
  if (!st && z > WALL && x > 900 && x < 1360) { wood = 0.9; town = Math.min(town, 0.1); } // the mangrove of PIK
  if (st?.hutan) wood = Math.max(wood, st.hutan(st.cx - x, z - st.cz));
  const wild = (1 - 0.8 * town) * (1 - Math.min(1, sand)) * (1 - 0.6 * o.ombak), dry = 1 - 0.8 * rain, slow = 1 - 0.5 * smooth(6, 26, Math.abs(v)); // at speed the wind on the helmet covers the surroundings
  o.rimba = wood * wild * (1 - night) * dry; o.burung = field * wild * (1 - night) * dry; o.serangga = night * dry * (1 - 0.75 * town) * (1 - 0.7 * Math.min(1, sand)) * (1 - 0.4 * o.ombak);
  o.ramai = Math.min(1, Math.max(busy, st ? 0.5 * town : 0.5 * smooth(CITY0, CITY0 + 200, z) * (zn >= CITY ? 1 : 0.7))) * (1 - 0.45 * night) * (1 - 0.6 * rain); for (const k in o) o[k] *= slow; return o;
}
// Birds sing from spots, not from everywhere (the user, 2027-01-01: still too present on a quiet electric bike, "make spatial like a motorcycle passing by"). The land is cut into squares of KISI metres; a square has a spot or not, and where, by its own numbers,
// so a spot is always at the same place. w: how near the nearest spots are (0..1), pan: on which side of the rider they are (-1 left .. 1 right). The cicadas of the forest recording stay everywhere: they are its band round PITA Hz, the calls lie below and above it.
const KISI = 130, DENGAR = 70, ADA = 0.6, PITA = 3480, acak = (i, j, k) => { const q = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return q - Math.floor(q); };
export function sarang(x, z, yaw = 0) {
  const ci = Math.floor(x / KISI), cj = Math.floor(z / KISI), c = Math.cos(yaw), n = Math.sin(yaw); let w = 0, sum = 0, pan = 0;
  for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) { if (acak(i, j, 0) > ADA) continue; const dx = (i + 0.15 + 0.7 * acak(i, j, 1)) * KISI - x, dz = (j + 0.15 + 0.7 * acak(i, j, 2)) * KISI - z, d = Math.hypot(dx, dz); if (d >= DENGAR) continue; const g = (1 - smooth(8, DENGAR, d)) ** 2; w = Math.max(w, g); sum += g; pan -= (g * (dx * c - dz * n)) / Math.max(d, 4); /* +x is west: left of a rider who heads north */ }
  return { w, pan: sum ? Math.max(-0.85, Math.min(0.85, pan / sum)) : 0 };
}
export class Suasana {
  constructor() { this.b = {}; this.next = 0; this.want = {}; }
  start(b, k) { const s = (b.s = this.c.createBufferSource()); s.buffer = b.buf; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + BEDS[k].len; s.connect(b.in || b.g); s.start(0, PAD + Math.random() * BEDS[k].len); }
  bed(k) {
    let b = this.b[k]; if (b) return b; const c = this.c, G = () => { const g = c.createGain(); g.gain.value = 0; return g; }, F = (type, f, Q) => { const q = c.createBiquadFilter(); q.type = type; q.frequency.value = f; q.Q.value = Q; return q; }; b = this.b[k] = { g: G(), idle: 0 };
    if (!this.k) { this.k = { g: G(), p: c.createStereoPanner() }; this.k.g.connect(this.k.p); this.k.p.connect(this.out); } // the birds' way out: as loud as a spot is near, on its side
    if (k === 'rimba') { const a = F('bandpass', PITA, 4), a2 = F('bandpass', PITA, 4), n = F('notch', PITA - 200, 4.5), n2 = F('notch', PITA + 160, 4.5); b.in = c.createGain(); b.g2 = G(); b.in.connect(a); a.connect(a2); a2.connect(b.g); b.g.connect(this.out); b.in.connect(n); n.connect(n2); n2.connect(b.g2); b.g2.connect(this.k.g); } // one recording, two ways: the cicadas everywhere, the calls from the spots
    else b.g.connect(k === 'burung' ? this.k.g : this.out);
    fetch(DIR + k + '.ogg').then((r) => { if (!r.ok) throw new Error(k + ' ' + r.status); return r.arrayBuffer(); }).then((a) => this.c.decodeAudioData(a)).then((a) => { b.buf = a; }).catch((e) => console.warn('place sound', e)); return b;
  }
  // called for every picture; the place is looked up four times a second
  update(ctx, out, env, v, off) {
    this.c = ctx; this.out = out; const t = ctx.currentTime; if (off) { if (this.on) for (const b of Object.values(this.b)) { for (const g of [b.g, b.g2]) if (g) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, 0.12); } if (b.s) { b.s.stop(t + 0.9); b.s = null; } } this.on = false; this.next = 0; return; }
    if (t < this.next || !env.pos || ctx.state !== 'running') return; this.next = t + 0.25; this.on = true; this.want = mix(env.pos.x, env.pos.z, { v, night: env.night || 0, rain: env.cur.rain, inside: env.inside });
    this.kicau = sarang(env.pos.x, env.pos.z, env.pos.yaw || 0); if (this.k) { this.k.g.gain.setTargetAtTime(this.kicau.w, t, 0.35); this.k.p.pan.setTargetAtTime(this.kicau.pan, t, 0.35); }
    for (const k in BEDS) { const w = this.want[k]; if (w < 0.02 && !this.b[k]) continue; const b = this.bed(k); if (!b.buf) continue; if (w >= 0.02) { b.idle = 0; if (!b.s) this.start(b, k); } else if (b.s && ++b.idle > 40) { b.s.stop(); b.s = null; } b.g.gain.setTargetAtTime(w < 0.02 ? 0 : w * BEDS[k].gain, t, 1.3); b.g2?.gain.setTargetAtTime(w < 0.02 ? 0 : w * BEDS[k].gain * BEDS[k].kicau, t, 1.3); }
  }
}

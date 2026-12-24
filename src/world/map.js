// Miniature Java + Bali + Lombok. 1 unit = 1 m. +X east, +Z south.

export const ISLANDS = [
  {
    name: 'Jawa',
    pts: [
      // north coast, west -> east
      [-8100, -600], [-7600, -1500], [-6800, -1900], [-6000, -2000], [-5000, -2100], [-4400, -1950],
      [-3600, -2100], [-2600, -2050], [-1600, -1950], [-600, -2000], [400, -2100], [1400, -2050],
      [2400, -2150], [3400, -2100], [4400, -2150], [5100, -1950], [5900, -1700], [6800, -1500],
      [7600, -1200], [8150, -700], [8250, 0],
      // south coast, east -> west
      [8100, 700], [7500, 1300], [6700, 1650], [5800, 1850], [4800, 1950], [3800, 2050], [2800, 2050],
      [1800, 2100], [800, 2050], [-200, 2000], [-1200, 1950], [-2200, 1900], [-3200, 1800],
      [-4200, 1700], [-5200, 1550], [-6200, 1400], [-7000, 1150], [-7600, 800], [-8300, 450], [-8300, -100],
    ],
    northEnd: 20, // index range 0..20 is north coast
  },
  {
    name: 'Bali',
    pts: [
      [8600, -600], [9300, -800], [10000, -550], [10350, -50], [10050, 450], [9600, 650],
      [9500, 1050], [9200, 1150], [9050, 800], [8800, 450], [8550, 50],
    ],
  },
  {
    name: 'Lombok',
    pts: [
      [10850, -600], [11700, -650], [12150, -100], [11900, 500], [11250, 700], [10800, 420], [10750, -150],
    ],
  },
];

// [x, z, height, radius, opts]
export const VOLCANOES = [
  { name: 'Karang', x: -7000, z: -700, h: 200, r: 700 },
  { name: 'Salak', x: -5200, z: 100, h: 250, r: 700 },
  { name: 'Gede', x: -4550, z: -350, h: 300, r: 800 },
  { name: 'Tangkuban Perahu', x: -3650, z: -950, h: 210, r: 600 },
  { name: 'Patuha', x: -3800, z: 750, h: 170, r: 550, craterLake: true },
  { name: 'Ciremai', x: -2100, z: -800, h: 300, r: 750 },
  { name: 'Slamet', x: -900, z: -200, h: 340, r: 900 },
  { name: 'Sindoro', x: 1250, z: -350, h: 330, r: 650 },
  { name: 'Sumbing', x: 1350, z: 500, h: 320, r: 700 },
  { name: 'Merbabu', x: 2400, z: -500, h: 300, r: 650 },
  { name: 'Merapi', x: 2500, z: 350, h: 330, r: 620, smoke: true },
  { name: 'Lawu', x: 4300, z: 200, h: 300, r: 800 },
  { name: 'Arjuno', x: 5300, z: -550, h: 290, r: 700 },
  { name: 'Kelud', x: 5000, z: 850, h: 190, r: 500 },
  { name: 'Semeru', x: 6550, z: 1050, h: 420, r: 750, smoke: true },
  { name: 'Ijen', x: 7550, z: 150, h: 260, r: 600, craterLake: true },
  { name: 'Batur', x: 9500, z: -300, h: 230, r: 480 },
  { name: 'Agung', x: 9950, z: -150, h: 360, r: 600 },
  { name: 'Bedugul', x: 9100, z: -420, h: 190, r: 450 },
  { name: 'Rinjani', x: 11400, z: -200, h: 400, r: 600, craterLake: true },
];

export const PLATEAUS = [
  { name: 'Dieng', x: 450, z: -650, r: 820, inner: 0.4, h: 170 },
];

// Tengger caldera (Bromo)
export const CALDERAS = [
  { name: 'Tengger', x: 6250, z: 250, r: 620, floor: 205, rim: 250, cone: { x: 6330, z: 300, h: 45, r: 140 } },
];

// lakes: carved into terrain, water disc at level (level = 'auto' -> terrain at center minus 1)
export const LAKES = [
  { name: 'Telaga Warna', x: 230, z: -900, r: 60, color: '#4fae9c' },
  { name: 'Danau Beratan', x: 9150, z: -150, r: 110, color: '#3f7f9a' },
];

// towns: dense buildings + street lamps + moderate traffic
export const TOWNS = [
  { name: 'Wonosobo', x: 450, z: 420, r: 300 },
  { name: 'Magelang', x: 1950, z: 600, r: 220 },
  { name: 'Yogyakarta', x: 2620, z: 1220, r: 330 },
  { name: 'Semarang', x: 450, z: -1950, r: 320 },
  { name: 'Jakarta', x: -4450, z: -1830, r: 520 },
  { name: 'Bandung', x: -3450, z: -150, r: 360 },
  { name: 'Surabaya', x: 4500, z: -2000, r: 360 },
  { name: 'Probolinggo', x: 5900, z: -1560, r: 220 },
  { name: 'Banyuwangi', x: 8030, z: -250, r: 230 },
  { name: 'Cirebon', x: -2100, z: -1850, r: 220 },
  { name: 'Pacitan', x: 4000, z: 1880, r: 180 },
  { name: 'Pelabuhan Ratu', x: -5000, z: 1450, r: 200 },
  { name: 'Serang', x: -6600, z: -1780, r: 220 },
  { name: 'Denpasar', x: 9550, z: 580, r: 300 },
  { name: 'Singaraja', x: 9250, z: -650, r: 200 },
  { name: 'Mataram', x: 10900, z: -60, r: 260 },
];

// named places for the "Selamat datang di ..." banner and fog bias
export const PLACES = [
  { name: 'Dataran Tinggi Dieng', x: 450, z: -700, r: 500, mist: 0.75 },
  { name: 'Kledung', x: 1300, z: 80, r: 250, mist: 0.5 },
  { name: 'Puncak', x: -3950, z: -650, r: 350, mist: 0.7 },
  { name: 'Kawah Putih', x: -3800, z: 750, r: 300, mist: 0.6 },
  { name: 'Citorek', x: -6250, z: -150, r: 500, mist: 0.65 },
  { name: 'Bromo', x: 6250, z: 250, r: 650, mist: 0.4 },
  { name: 'Gunungkidul', x: 3350, z: 1750, r: 500 },
  { name: 'Parangtritis', x: 2450, z: 1900, r: 300 },
  { name: 'Bedugul', x: 9150, z: -200, r: 300, mist: 0.6 },
  { name: 'Uluwatu', x: 9300, z: 1050, r: 250 },
  { name: 'Mandalika', x: 11300, z: 620, r: 300 },
  { name: 'Senggigi', x: 10800, z: -350, r: 250 },
  ...TOWNS.map((t) => ({ name: t.name, x: t.x, z: t.z, r: t.r, town: true })),
];

export const REGIONS = [
  { name: 'Banten', x0: -9000, x1: -5700 },
  { name: 'Jawa Barat', x0: -5700, x1: -1700 },
  { name: 'Jawa Tengah', x0: -1700, x1: 3700 },
  { name: 'Jawa Timur', x0: 3700, x1: 8420 },
  { name: 'Bali', x0: 8420, x1: 10550 },
  { name: 'Nusa Tenggara Barat', x0: 10550, x1: 14000 },
];

export function regionAt(x) {
  for (const r of REGIONS) if (x >= r.x0 && x < r.x1) return r;
  return REGIONS[0];
}

// ---------- island signed distance ----------
for (const isl of ISLANDS) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of isl.pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  isl.bb = [x0, z0, x1, z1];
}

function sdPoly(pts, x, z) {
  let inside = false, best = Infinity;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, zi] = pts[i], [xj, zj] = pts[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
    const ex = xi - xj, ez = zi - zj;
    const l2 = ex * ex + ez * ez;
    let t = ((x - xj) * ex + (z - zj) * ez) / l2;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    const dx = x - (xj + ex * t), dz = z - (zj + ez * t);
    const d = dx * dx + dz * dz;
    if (d < best) best = d;
  }
  best = Math.sqrt(best);
  return inside ? best : -best;
}

// positive inside land. Returns approximate large negative far away.
export function islandSD(x, z) {
  let best = -1e9;
  for (const isl of ISLANDS) {
    const [x0, z0, x1, z1] = isl.bb;
    const m = 600;
    if (x < x0 - m || x > x1 + m || z < z0 - m || z > z1 + m) {
      const dx = Math.max(x0 - x, 0, x - x1), dz = Math.max(z0 - z, 0, z - z1);
      const d = -Math.hypot(dx, dz) - 1;
      if (d > best) best = d;
      continue;
    }
    const d = sdPoly(isl.pts, x, z);
    if (d > best) best = d;
  }
  return best;
}

export function islandAt(x, z) {
  for (const isl of ISLANDS) {
    const [x0, z0, x1, z1] = isl.bb;
    if (x >= x0 - 300 && x <= x1 + 300 && z >= z0 - 300 && z <= z1 + 300) return isl;
  }
  return null;
}

export const MAP_BOUNDS = { x0: -8700, x1: 12500, z0: -2500, z1: 2500 };

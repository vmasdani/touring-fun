import { islandSD, VOLCANOES, PLATEAUS, CALDERAS, LAKES } from './map.js';
import { fbm, noise2, smoothstep, clamp, col, mixc, shade } from '../util.js';

// info about the last baseHeight() call (avoids allocations)
export const last = { sd: 0, volc: 0, cliff: 0, lake: null, caldera: 0 };

function cliffLift(x, z) {
  // Java south coast: mostly cliffs (Pansela), Bali south (Uluwatu), Lombok south
  if (x < 8420) {
    if (z > 300) {
      const n = noise2(x / 1300, 3.7) * 0.8 + 0.5;
      return 3 + 34 * clamp(n, 0, 1);
    }
    return 2.2;
  }
  if (x < 10550) return z > 850 ? 32 : 2.2;
  return z > 400 ? 18 : 2.5;
}

function volcanoH(v, x, z) {
  const dx = x - v.x, dz = z - v.z;
  if (Math.abs(dx) > v.r || Math.abs(dz) > v.r) return 0;
  const d = Math.sqrt(dx * dx + dz * dz);
  if (d >= v.r) return 0;
  const u = 1 - d / v.r;
  let h = v.h * u * u * (1 + 0.16 * noise2(x / 85, z / 85) * (1 - u * 0.5));
  const cr = v.r * 0.075;
  if (d < cr) h -= v.h * 0.12 * (1 - d / cr);
  return h;
}

export function rawBase(x, z) {
  const sd = islandSD(x, z);
  last.sd = sd;
  last.volc = 0;
  last.caldera = 0;
  if (sd < -400) return -26;
  const lift = cliffLift(x, z);
  last.cliff = lift;
  let h;
  if (sd < 0) {
    h = lift > 12 ? -2 + sd * 0.35 : sd * 0.05;
    if (h < -26) h = -26;
    return h;
  }
  const cw = lift > 12 ? 22 : 150;
  h = lift * smoothstep(0, cw, sd);
  h += Math.min(sd, 2200) * 0.032 * smoothstep(0, 500, sd);
  h += 42 * (fbm(x / 650, z / 650, 4) * 0.5 + 0.5) * smoothstep(80, 700, sd);

  for (const p of PLATEAUS) {
    const d = Math.hypot(x - p.x, z - p.z);
    if (d < p.r) {
      const m = smoothstep(p.r, p.r * p.inner, d);
      const top = p.h + 9 * fbm(x / 220, z / 220, 3);
      h = h + (top - h) * m;
    }
  }
  let vsum = 0;
  for (const v of VOLCANOES) vsum += volcanoH(v, x, z);
  h += vsum;
  last.volc = vsum;

  for (const c of CALDERAS) {
    const d = Math.hypot(x - c.x, z - c.z);
    const R = c.r * 1.7;
    if (d < R) {
      let ch;
      if (d < c.r) {
        ch = c.floor + (c.rim - c.floor) * Math.pow(smoothstep(c.r * 0.82, c.r, d), 1.5);
        last.caldera = 1 - smoothstep(c.r * 0.8, c.r * 0.95, d);
      } else {
        ch = c.rim - (c.rim - 60) * smoothstep(c.r, R, d) * 0.9;
      }
      const m = smoothstep(R, c.r * 1.05, d);
      h = d < c.r ? ch : h + (Math.max(h, ch) - h) * m;
      const cd = Math.hypot(x - c.cone.x, z - c.cone.z);
      if (cd < c.cone.r) {
        const u = 1 - cd / c.cone.r;
        let ah = c.cone.h * u * 1.2;
        if (cd < c.cone.r * 0.35) ah = c.cone.h * 1.2 * 0.65 - (c.cone.r * 0.35 - cd) * 0.4;
        h += Math.max(0, ah);
      }
    }
  }
  return h;
}

// lakes are computed relative to raw base at their center (cached)
for (const l of LAKES) {
  l.level = rawBase(l.x, l.z) - 1.2;
}
for (const v of VOLCANOES) {
  if (v.craterLake) {
    const h = rawBase(v.x, v.z);
    LAKES.push({ name: 'Kawah ' + v.name, x: v.x, z: v.z, r: v.r * 0.07, level: h + 1.5, color: v.name === 'Rinjani' ? '#3b8fb0' : '#9fe0d0', crater: true });
  }
}

export function baseHeight(x, z) {
  let h = rawBase(x, z);
  last.lake = null;
  for (const l of LAKES) {
    const dx = x - l.x, dz = z - l.z;
    const R = l.r * 1.5;
    if (Math.abs(dx) > R || Math.abs(dz) > R) continue;
    const d = Math.sqrt(dx * dx + dz * dz);
    if (d < R) {
      const bottom = l.level - 3 - 3 * (1 - d / l.r);
      const t = smoothstep(l.r * 0.85, R, d);
      const lh = l.crater ? Math.min(h, bottom + (h - bottom) * t) : bottom + (h - bottom) * t;
      h = lh;
      if (d < l.r * 1.05) last.lake = l;
    }
  }
  return h;
}

// smoothed base used to derive road elevation profiles
const RING = [];
for (let i = 0; i < 8; i++) RING.push([Math.cos((i / 8) * Math.PI * 2), Math.sin((i / 8) * Math.PI * 2)]);
export function smoothBase(x, z) {
  let s = baseHeight(x, z) * 0.34;
  let a = 0, b = 0;
  for (const [cx, cz] of RING) {
    a += baseHeight(x + cx * 45, z + cz * 45);
    b += baseHeight(x + cx * 95, z + cz * 95);
  }
  s += (a / 8) * 0.38 + (b / 8) * 0.28;
  return s;
}

// ---------- biome colors ----------
const C = {
  seabed: col('#b8a77c'), sand: col('#e2cf98'), wetsand: col('#c9b27c'),
  grass: col('#5b9a38'), grass2: col('#6aa83e'), lowforest: col('#3f7f2e'),
  rice: col('#86c241'), rice2: col('#6fae3a'), paddy: col('#98c86a'),
  highgrass: col('#6b9a48'), tea: col('#3a7a34'), cabbage: col('#7fae78'), soil: col('#6a5236'),
  rock: col('#7a6e60'), rockdark: col('#585249'), ash: col('#8b8275'), volcTop: col('#5e5a52'),
  savanna: col('#a7a04f'), dry: col('#9a9a55'), shoulder: col('#7d6c55'), town: col('#8f8a74'),
  crater: col('#d8d7c8'),
};

// terrain texture weights for the last biomeColor() call: [grass (negative = volcanic ash), rock, dirt, sand]
export const W4 = [1, 0, 0, 0];

// returns linear rgb; slope = 1 - normal.y (0 flat .. 1 vertical)
export function biomeColor(x, z, h, slope, sd, roadD, terr, volc, caldera, town) {
  const n = noise2(x / 37, z / 37) * 0.5 + noise2(x / 9, z / 9) * 0.25;
  let c;
  W4[0] = 1; W4[1] = 0; W4[2] = 0; W4[3] = 0;
  if (h < 0.6 && sd < 300) { c = h < -0.3 ? C.seabed : C.wetsand; W4[0] = 0; W4[3] = 1; }
  else if (h < 3.2 && sd < 170 && slope < 0.35) { c = C.sand; W4[0] = 0; W4[3] = 1; }
  else if (caldera > 0.5) { c = mixc(C.ash, C.rock, clamp(n * 0.5 + 0.3, 0, 1)); W4[0] = -1; }
  else if (slope > 0.55) { c = mixc(C.rock, C.rockdark, clamp(n + 0.5, 0, 1)); W4[0] = 0; W4[1] = 1; }
  else if (volc > 170 || h > 360) { c = mixc(C.ash, C.volcTop, smoothstep(330, 420, h)); W4[0] = -0.7; W4[1] = 0.3; }
  else if (terr > 0.3) {
    const lvl = Math.floor(h / 2.2);
    c = (lvl & 1) ? C.rice : (lvl % 3 === 0 ? C.paddy : C.rice2);
  } else if (h > 150) {
    const tm = fbm(x / 300 + 5, z / 300 - 3, 2);
    if (tm > 0.12) c = C.tea;
    else if (tm < -0.25 && x > -1000 && x < 1500) {
      const soil = !(Math.floor((x + z * 0.3) / 3) & 1);
      c = soil ? C.soil : C.cabbage;
      if (soil) { W4[0] = 0; W4[2] = 1; }
    } else c = C.highgrass;
  } else if (x > 5600 && x < 8400 && h < 150) c = mixc(C.savanna, C.dry, clamp(n + 0.5, 0, 1));
  else c = mixc(C.grass, (n > 0.1 ? C.lowforest : C.grass2), clamp(Math.abs(n) * 1.4, 0, 1));
  if (slope > 0.3 && slope <= 0.55) { const k = (slope - 0.3) * 2; c = mixc(c, C.rock, k); W4[1] = Math.max(W4[1], k); }
  if (town && roadD < 40) { c = mixc(c, C.town, 0.6); W4[2] = Math.max(W4[2], 0.6); }
  if (roadD < 6.5) { c = mixc(c, C.shoulder, 0.75); W4[2] = Math.max(W4[2], 1.5); }
  const f = 0.92 + n * 0.12;
  return shade(c, f);
}
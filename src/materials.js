// Realistic materials: CC0 textures (Poly Haven / ambientCG, see CREDITS.md), triplanar world-space mapping,
// terrain texture blending, procedural foliage atlas built from a real leaf scan, wind sway.
import * as THREE from 'three';

const DIR = 'assets/textures/';
const NAMES = ['leafy_grass_diff', 'rocky_terrain_02_diff', 'rocky_terrain_02_nor', 'forest_ground_04_diff', 'farm_soil_diff',
  'coast_sand_01_diff', 'dry_ground_rocks_diff', 'asphalt_02_diff', 'asphalt_02_nor', 'white_plaster_rough_01_diff',
  'clay_roof_tiles_diff', 'rock_wall_08_diff', 'concrete_floor_worn_001_diff', 'palm_tree_bark_diff',
  'leafset009_color', 'leafset009_opacity', 'waternormals'];

export const TEX = {};
export const IMG = {};
export const LUM = {};
export const shared = { time: { value: 0 }, wind: { value: 1 } };
let ready = false;
export const texturesReady = () => ready;

function srgbToLin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
function avgLum(img) {
  const c = document.createElement('canvas'); c.width = c.height = 32;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0, 32, 32);
  const d = g.getImageData(0, 0, 32, 32).data;
  let s = 0;
  for (let i = 0; i < d.length; i += 4) s += 0.2126 * srgbToLin(d[i]) + 0.7152 * srgbToLin(d[i + 1]) + 0.0722 * srgbToLin(d[i + 2]);
  return s / (d.length / 4);
}

export async function loadTextures(onProgress, anisotropy = 8) {
  const loader = new THREE.ImageLoader();
  let n = 0;
  await Promise.all(NAMES.map(async (name) => {
    try {
      const img = await loader.loadAsync(DIR + name + '.jpg');
      IMG[name] = img;
      const t = new THREE.Texture(img);
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = anisotropy;
      if (!name.endsWith('_nor') && name !== 'waternormals' && name !== 'leafset009_opacity') t.colorSpace = THREE.SRGBColorSpace;
      t.needsUpdate = true;
      TEX[name] = t;
      if (name.endsWith('_diff')) LUM[name] = avgLum(img);
    } catch (e) { console.warn('texture failed', name); }
    onProgress && onProgress(++n / NAMES.length);
  }));
  buildAtlas(anisotropy);
  ready = !!TEX.leafy_grass_diff;
  return ready;
}

// ---------------- triplanar detail material ----------------
const TP_PARS_V = 'varying vec3 vTfWorld;\nvarying vec3 vTfNormal;\n';
const TP_V = `
  vec4 tfW = vec4(transformed, 1.0);
  vec3 tfN = objectNormal;
  #ifdef USE_INSTANCING
    tfW = instanceMatrix * tfW; tfN = mat3(instanceMatrix) * tfN;
  #endif
  tfW = modelMatrix * tfW;
  vTfWorld = tfW.xyz; vTfNormal = normalize(mat3(modelMatrix) * tfN);
`;
const LUMW = 'vec3(0.2126, 0.7152, 0.0722)';

function injectVertex(shader, extraPars = '', extraBegin = '') {
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\n' + TP_PARS_V + extraPars)
    .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + extraBegin)
    .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n' + TP_V);
}

// mode 0: texture luminance modulates the vertex/instance color (keeps palette, adds real surface detail)
// mode 1: texture color * vertex color * gain
export function detailMaterial({ top, side, topScale = 0.25, sideScale = 0.25, mode = 0, strength = 1, gain = 1.6, doubleSide = false, roughness = 0.9, metalness = 0, normalMap = null, vertexColors = true } = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors, roughness, metalness, side: doubleSide ? THREE.DoubleSide : THREE.FrontSide });
  const tTop = TEX[top], tSide = TEX[side || top];
  if (!tTop) return m;
  m.customProgramCacheKey = () => 'detail' + top + (side || '') + mode;
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      tTop: { value: tTop }, tSide: { value: tSide }, uTopScale: { value: topScale }, uSideScale: { value: sideScale },
      uTopLum: { value: LUM[top] || 0.3 }, uSideLum: { value: LUM[side || top] || 0.3 }, uStrength: { value: strength }, uGain: { value: gain },
    });
    injectVertex(shader);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${TP_PARS_V}uniform sampler2D tTop; uniform sampler2D tSide; uniform float uTopScale; uniform float uSideScale; uniform float uTopLum; uniform float uSideLum; uniform float uStrength; uniform float uGain;`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      {
        vec3 n = normalize(vTfNormal);
        vec3 w = pow(abs(n), vec3(6.0)); w /= (w.x + w.y + w.z + 1e-5);
        vec3 p = vTfWorld;
        vec3 tp = texture2D(tTop, p.xz * uTopScale).rgb;
        vec3 sd = (texture2D(tSide, p.zy * uSideScale).rgb * w.x + texture2D(tSide, p.xy * uSideScale).rgb * w.z) / (w.x + w.z + 1e-5);
        ${mode === 0
    ? `float l = mix(dot(sd, ${LUMW}) / uSideLum, dot(tp, ${LUMW}) / uTopLum, w.y);
        diffuseColor.rgb *= mix(1.0, l, uStrength);`
    : `vec3 c = mix(sd, tp, w.y);
        diffuseColor.rgb *= c * uGain;`}
      }`);
  };
  return m;
}

// ---------------- terrain ----------------
let _terrain = null;
export function terrainMaterial() {
  if (_terrain) return _terrain;
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0, side: THREE.DoubleSide });
  if (!TEX.leafy_grass_diff) { m.flatShading = true; _terrain = m; return m; }
  m.customProgramCacheKey = () => 'terrain';
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      tGrass: { value: TEX.leafy_grass_diff }, tRock: { value: TEX.rocky_terrain_02_diff }, tDirt: { value: TEX.farm_soil_diff },
      tSand: { value: TEX.coast_sand_01_diff }, tAsh: { value: TEX.dry_ground_rocks_diff }, tForest: { value: TEX.forest_ground_04_diff },
      uGrassLum: { value: LUM.leafy_grass_diff || 0.2 }, uForestLum: { value: LUM.forest_ground_04_diff || 0.2 },
    });
    injectVertex(shader, 'attribute vec4 aW;\nvarying vec4 vW;\n', 'vW = aW;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${TP_PARS_V}varying vec4 vW;
        uniform sampler2D tGrass, tRock, tDirt, tSand, tAsh, tForest; uniform float uGrassLum, uForestLum;`)
      .replace('#include <color_fragment>', `
      {
        vec3 n = normalize(vTfNormal);
        vec3 p = vTfWorld;
        vec3 gA = texture2D(tGrass, p.xz * 0.19).rgb;
        vec3 gB = texture2D(tGrass, p.xz * 0.031 + 0.37).rgb;
        vec3 fB = texture2D(tForest, p.xz * 0.05).rgb;
        float gl = dot(mix(gA, gB, 0.5), ${LUMW}) / uGrassLum;
        float macro = dot(fB, ${LUMW}) / uForestLum;
        vec3 grass = vColor * mix(gl, gl * macro, 0.35);
        vec3 w3 = pow(abs(n), vec3(5.0)); w3 /= (w3.x + w3.y + w3.z);
        vec3 rock = texture2D(tRock, p.zy * 0.07).rgb * w3.x + texture2D(tRock, p.xz * 0.07).rgb * w3.y + texture2D(tRock, p.xy * 0.07).rgb * w3.z;
        rock *= mix(vec3(1.0), vColor * 2.2, 0.25);
        vec3 dirt = texture2D(tDirt, p.xz * 0.14).rgb * 0.85;
        vec3 sand = texture2D(tSand, p.xz * 0.11).rgb;
        vec3 ash = texture2D(tAsh, p.xz * 0.09).rgb * vec3(0.8, 0.78, 0.76);
        vec4 W = max(vW, 0.0);
        float slope = smoothstep(0.80, 0.58, n.y);
        float breakup = (gB.g - 0.5) * 0.6;
        W.y = max(W.y, slope + breakup * slope);
        float ashW = clamp(-vW.x, 0.0, 1.0); // negative grass weight marks volcanic ash
        W.x = max(vW.x, 0.0);
        float s = W.x + W.y + W.z + W.w + ashW + 1e-4;
        vec3 c = (grass * W.x + rock * W.y + dirt * W.z + sand * W.w + ash * ashW) / s;
        diffuseColor.rgb *= c;
      }`);
  };
  _terrain = m;
  return m;
}

// ---------------- foliage atlas ----------------
// regions in a 2048x1024 canvas: [x, y, w, h]
export const ATLAS = {
  W: 2048, H: 1024,
  leaf: [0, 0, 512, 512], tea: [512, 0, 512, 512], pine: [1024, 0, 512, 512], frond: [1536, 0, 512, 512],
  banana: [0, 512, 512, 512], grass: [512, 512, 512, 512], bark: [1024, 512, 512, 512], barkDark: [1536, 512, 512, 512],
};
export function uvRect(name) {
  const [x, y, w, h] = ATLAS[name];
  const pad = 2;
  return [(x + pad) / ATLAS.W, 1 - (y + h - pad) / ATLAS.H, (x + w - pad) / ATLAS.W, 1 - (y + pad) / ATLAS.H];
}
let atlasTex = null;
function rng(seed) { let s = seed; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }

function leafSprites() {
  const ci = IMG.leafset009_color, oi = IMG.leafset009_opacity;
  if (!ci || !oi) return null;
  const S = 512;
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d');
  g.drawImage(ci, 0, 0, S, S);
  const col = g.getImageData(0, 0, S, S);
  g.clearRect(0, 0, S, S); g.drawImage(oi, 0, 0, S, S);
  const op = g.getImageData(0, 0, S, S);
  for (let i = 0; i < col.data.length; i += 4) col.data[i + 3] = op.data[i];
  g.putImageData(col, 0, 0);
  // 6 leaves in a 3x2 grid
  const cells = [];
  for (let r = 0; r < 2; r++) for (let k = 0; k < 3; k++) cells.push([k * S / 3, r * S / 2, S / 3, S / 2]);
  return { canvas: c, cells };
}

function drawLeafClump(g, region, sprites, { count, size, bright, hue, seed, twigs }) {
  const [x0, y0, w, h] = region;
  const r = rng(seed);
  g.save();
  g.beginPath(); g.rect(x0 + 4, y0 + 4, w - 8, h - 8); g.clip();
  if (twigs) {
    g.strokeStyle = '#4b3a28'; g.lineCap = 'round';
    for (let i = 0; i < twigs; i++) {
      g.lineWidth = 3 + r() * 3;
      g.beginPath(); g.moveTo(x0 + w / 2, y0 + h * 0.95);
      g.quadraticCurveTo(x0 + w * (0.2 + r() * 0.6), y0 + h * 0.6, x0 + w * (0.1 + r() * 0.8), y0 + h * (0.1 + r() * 0.4));
      g.stroke();
    }
  }
  for (let i = 0; i < count; i++) {
    const a = r() * Math.PI * 2, rad = Math.sqrt(r()) * 0.42;
    const cx = x0 + w / 2 + Math.cos(a) * rad * w, cy = y0 + h / 2 + Math.sin(a) * rad * h;
    const cell = sprites.cells[Math.floor(r() * sprites.cells.length)];
    const s = size * (0.7 + r() * 0.6);
    g.save();
    g.translate(cx, cy); g.rotate(r() * Math.PI * 2);
    const b = bright * (0.65 + r() * 0.5);
    g.filter = `brightness(${b.toFixed(2)}) hue-rotate(${(hue + (r() - 0.5) * 14).toFixed(0)}deg) saturate(1.15)`;
    g.drawImage(sprites.canvas, cell[0], cell[1], cell[2], cell[3], -s * 0.33, -s * 0.5, s * 0.66, s);
    g.restore();
  }
  g.restore();
  g.filter = 'none';
}

function buildAtlas(anisotropy) {
  const c = document.createElement('canvas'); c.width = ATLAS.W; c.height = ATLAS.H;
  const g = c.getContext('2d');
  const sp = leafSprites();
  if (sp) {
    drawLeafClump(g, ATLAS.leaf, sp, { count: 140, size: 74, bright: 0.72, hue: 10, seed: 11, twigs: 6 });
    drawLeafClump(g, ATLAS.tea, sp, { count: 230, size: 40, bright: 0.5, hue: 18, seed: 23, twigs: 0 });
  }
  // pine branch: twig + needles
  {
    const [x0, y0, w, h] = ATLAS.pine; const r = rng(5);
    g.save(); g.beginPath(); g.rect(x0 + 4, y0 + 4, w - 8, h - 8); g.clip();
    // one dense conifer branch: tapered needle mass from base (left) to tip (right)
    const cy = y0 + h / 2;
    g.strokeStyle = '#3d2e1f'; g.lineWidth = 7; g.beginPath(); g.moveTo(x0 + 4, cy); g.lineTo(x0 + w - 6, cy); g.stroke();
    for (let i = 0; i < 2600; i++) {
      const t = Math.pow(r(), 0.8); const px = x0 + 8 + t * (w - 20);
      const half = h * 0.46 * (1 - t * 0.85) * (0.75 + r() * 0.25);
      const side = r() < 0.5 ? -1 : 1;
      const py = cy + side * r() * half * 0.35;
      const len = half * (0.45 + r() * 0.6);
      const ang = side * (0.9 + r() * 0.5);
      const shade = r(), gg = 55 + shade * 55;
      g.strokeStyle = `rgb(${18 + shade * 22},${gg},${24 + shade * 18})`; g.lineWidth = 2.2;
      g.beginPath(); g.moveTo(px, py); g.lineTo(px + Math.cos(ang) * len * 0.35 + len * 0.25, py + Math.sin(ang) * len); g.stroke();
    }
    g.restore();
  }
  // palm frond: midrib along x, leaflets drooping both sides
  {
    const [x0, y0, w, h] = ATLAS.frond; const r = rng(9);
    g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, w - 4, h - 4); g.clip();
    const cy = y0 + h / 2;
    g.strokeStyle = '#8a8a3a'; g.lineWidth = 6; g.beginPath(); g.moveTo(x0, cy); g.lineTo(x0 + w, cy); g.stroke();
    for (let i = 0; i < 70; i++) {
      const t = i / 70; const px = x0 + 20 + t * (w - 30);
      const L = h * 0.46 * Math.sin(Math.min(1, t * 1.3 + 0.15) * Math.PI * 0.95);
      for (const s of [-1, 1]) {
        const gg = 110 + r() * 50;
        g.strokeStyle = `rgb(${50 + r() * 30},${gg},${30 + r() * 20})`; g.lineWidth = 5 + r() * 2;
        g.beginPath(); g.moveTo(px, cy); g.quadraticCurveTo(px + 18, cy + s * L * 0.5, px + 30, cy + s * L); g.stroke();
      }
    }
    g.restore();
  }
  // banana leaf
  {
    const [x0, y0, w, h] = ATLAS.banana; const cy = y0 + h / 2;
    g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, w - 4, h - 4); g.clip();
    const grd = g.createLinearGradient(0, y0, 0, y0 + h); grd.addColorStop(0, '#3f7f22'); grd.addColorStop(0.5, '#6dae34'); grd.addColorStop(1, '#3f7f22');
    g.fillStyle = grd; g.beginPath(); g.ellipse(x0 + w / 2, cy, w * 0.48, h * 0.42, 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#c9d17a'; g.lineWidth = 6; g.beginPath(); g.moveTo(x0, cy); g.lineTo(x0 + w, cy); g.stroke();
    g.globalCompositeOperation = 'destination-out'; const r = rng(3);
    for (let i = 0; i < 9; i++) { const px = x0 + 60 + r() * (w - 120); const s = r() < 0.5 ? -1 : 1; g.lineWidth = 3; g.beginPath(); g.moveTo(px, cy + s * 12); g.lineTo(px + 20, cy + s * h * 0.45); g.stroke(); }
    g.globalCompositeOperation = 'source-over';
    g.strokeStyle = 'rgba(30,60,15,0.35)'; g.lineWidth = 1.5;
    for (let i = 0; i < 40; i++) { const px = x0 + 30 + i * 11; g.beginPath(); g.moveTo(px, cy); g.lineTo(px + 26, y0 + 40); g.moveTo(px, cy); g.lineTo(px + 26, y0 + h - 40); g.stroke(); }
    g.restore();
  }
  // grass tuft
  {
    const [x0, y0, w, h] = ATLAS.grass; const r = rng(17);
    g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, w - 4, h - 4); g.clip();
    // tuft: blades fan out from a narrow base, tall in the middle, short at the sides
    for (let i = 0; i < 180; i++) {
      const u = (r() - 0.5) * 2;
      const bx = x0 + w / 2 + u * w * 0.12;
      const bh = h * (0.25 + (1 - Math.abs(u)) * 0.55 * (0.5 + r() * 0.5));
      const lean = u * w * 0.38 + (r() - 0.5) * 40;
      const gg = 85 + r() * 60;
      g.strokeStyle = `rgb(${45 + r() * 45},${gg},${25 + r() * 20})`; g.lineWidth = 2 + r() * 2.5;
      g.beginPath(); g.moveTo(bx, y0 + h - 4); g.quadraticCurveTo(bx + lean * 0.2, y0 + h - bh * 0.6, bx + lean, y0 + h - bh); g.stroke();
    }
    g.restore();
  }
  // bark
  if (IMG.palm_tree_bark_diff) {
    const [x0, y0, w, h] = ATLAS.bark; g.drawImage(IMG.palm_tree_bark_diff, x0, y0, w, h);
    const b = ATLAS.barkDark; g.filter = 'brightness(0.55) saturate(0.8)'; g.drawImage(IMG.palm_tree_bark_diff, b[0], b[1], b[2], b[3]); g.filter = 'none';
  } else { g.fillStyle = '#6e5539'; g.fillRect(...ATLAS.bark); g.fillRect(...ATLAS.barkDark); }
  atlasTex = new THREE.CanvasTexture(c);
  atlasTex.colorSpace = THREE.SRGBColorSpace;
  atlasTex.anisotropy = anisotropy;
}

let _foliage = null;
export function foliageMaterial() {
  if (_foliage) return _foliage;
  const m = new THREE.MeshStandardMaterial({ map: atlasTex, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.85, metalness: 0 });
  m.customProgramCacheKey = () => 'foliage';
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = shared.time;
    shader.uniforms.uWind = shared.wind;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uTime; uniform float uWind;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        {
          float ph = 0.0;
          #ifdef USE_INSTANCING
            ph = instanceMatrix[3].x * 0.13 + instanceMatrix[3].z * 0.07;
          #endif
          float k = max(0.0, position.y - 1.2) * 0.022 * uWind;
          transformed.x += sin(uTime * 1.6 + ph + position.y * 0.4) * k;
          transformed.z += cos(uTime * 1.1 + ph * 1.3 + position.x) * k * 0.7;
        }`);
  };
  _foliage = m;
  return m;
}
export const atlas = () => atlasTex;

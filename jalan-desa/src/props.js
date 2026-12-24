// Houses, stalls, poles, signs and rails. Everything uses one painted atlas so each chunk needs one draw call.
import * as THREE from 'three';
import { SECTIONS } from './road.js';
import { clouds } from './awan.js';
const W = 2048, R = {};
export let propMat = null;
export const WARUNG = ['WARUNG KOPI', 'BAKSO & MIE AYAM', 'TAMBAL BAN 24 JAM', 'PULSA & TOKEN', 'SOTO AYAM', 'KELAPA MUDA'];
export async function initProps(tex, extra) {
  const im = (n) => new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = tex + n + '.jpg'; });
  const [pl, rf, co, wo, br] = await Promise.all(['white_plaster_rough_01_diff', 'clay_roof_tiles_diff', 'concrete_floor_worn_001_diff', 'palm_tree_bark_diff', 'rock_wall_08_diff'].map(im));
  const c = document.createElement('canvas'); c.width = c.height = W; const g = c.getContext('2d'); g.fillStyle = '#888'; g.fillRect(0, 0, W, W);
  const reg = (n, x, y, w, h, f) => { R[n] = [x + 2, y + 2, w - 4, h - 4]; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.translate(x, y); f(w, h); g.restore(); };
  const img = (i, col) => (w, h) => { if (i) g.drawImage(i, 0, 0, w, h); if (col) { g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over'; } };
  const wall = (w, h) => { g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, w, h); if (pl) { g.globalAlpha = 0.55; g.drawImage(pl, 0, 0, w, h); g.globalAlpha = 1; } const k = g.createLinearGradient(0, h * 0.7, 0, h); k.addColorStop(0, 'rgba(90,75,50,0)'); k.addColorStop(1, 'rgba(80,62,40,.55)'); g.fillStyle = k; g.fillRect(0, 0, w, h); const t = g.createLinearGradient(0, 0, 0, h * 0.25); t.addColorStop(0, 'rgba(0,0,0,.4)'); t.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = t; g.fillRect(0, 0, w, h); };
  reg('plaster', 0, 0, 512, 512, wall); reg('roof', 512, 0, 512, 512, img(rf, '#d9a48c')); const grain = (w, h, n, a) => { for (let k = 0; k < n; k++) { g.fillStyle = Math.random() < 0.5 ? `rgba(0,0,0,${a * Math.random()})` : `rgba(255,255,255,${a * Math.random()})`; g.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 6, 2 + Math.random() * 14); } };
  reg('conc', 1024, 0, 512, 512, (w, h) => { g.fillStyle = '#b9b6ac'; g.fillRect(0, 0, w, h); if (co) { g.globalAlpha = 0.25; g.drawImage(co, 0, 0, w, h); g.globalAlpha = 1; } grain(w, h, 2600, 0.1); });
  reg('wood', 1536, 0, 512, 512, (w, h) => { for (let x = 0; x < w; x += 42) { g.fillStyle = `hsl(${26 + Math.random() * 10},${22 + Math.random() * 16}%,${40 + Math.random() * 14}%)`; g.fillRect(x, 0, 42, h); g.fillStyle = 'rgba(20,10,0,.7)'; g.fillRect(x, 0, 3, h); } for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(30,18,8,${Math.random() * 0.22})`; g.fillRect(Math.random() * w, Math.random() * h, 1.5, 20 + Math.random() * 90); } });
  const win = (x, y, w, h) => { g.fillStyle = '#5b3a22'; g.fillRect(x - 6, y - 6, w + 12, h + 12); const k = g.createLinearGradient(x, y, x + w, y + h); k.addColorStop(0, '#5d7078'); k.addColorStop(0.5, '#20292e'); k.addColorStop(1, '#3d4c52'); g.fillStyle = k; g.fillRect(x, y, w, h); g.fillStyle = 'rgba(230,220,200,.55)'; g.fillRect(x, y, w * 0.28, h); g.fillRect(x + w * 0.74, y, w * 0.26, h); g.strokeStyle = '#6b4629'; g.lineWidth = 5; g.beginPath(); g.moveTo(x + w / 2, y); g.lineTo(x + w / 2, y + h); g.moveTo(x, y + h * 0.3); g.lineTo(x + w, y + h * 0.3); g.stroke(); };
  const door = (x, y, w, h, col = '#6d4324') => { g.fillStyle = '#3a2414'; g.fillRect(x - 5, y - 5, w + 10, h + 10); g.fillStyle = col; g.fillRect(x, y, w, h); g.strokeStyle = 'rgba(0,0,0,.4)'; g.lineWidth = 3; g.strokeRect(x + w * 0.15, y + h * 0.08, w * 0.7, h * 0.35); g.strokeRect(x + w * 0.15, y + h * 0.52, w * 0.7, h * 0.38); };
  const fac = [[(w, h) => { win(50, 70, 110, 95); door(215, 60, 76, 190); win(350, 70, 110, 95); }], [(w, h) => { door(60, 60, 76, 190, '#7a5a34'); win(190, 70, 120, 95); win(350, 70, 110, 95); }], [(w, h) => { win(40, 60, 170, 110); door(260, 60, 80, 190, '#355446'); win(385, 70, 85, 95); }], [(w, h) => { win(40, 70, 90, 95); win(150, 70, 90, 95); door(290, 60, 120, 190, '#54382a'); }]];
  fac.forEach(([f], i) => reg('fac' + i, i * 512, 512, 512, 256, (w, h) => { wall(w, h); f(w, h); }));
  const rnd = (() => { let r = 5; return () => (r = (r * 16807) % 2147483647) / 2147483647; })();
  for (let i = 0; i < 4; i++) reg('shop' + i, i * 512, 768, 512, 256, (w, h) => {
    g.fillStyle = '#191512'; g.fillRect(0, 0, w, h); for (let r = 0; r < 4; r++) { g.fillStyle = '#5a4630'; g.fillRect(10, 52 + r * 44, w - 20, 5); for (let x = 14; x < w - 20;) { const bw = 8 + rnd() * 18, bh = 16 + rnd() * 20; const hue = [8, 38, 45, 28, 115, 205, 0][Math.floor(rnd() * 7)], run = 1 + Math.floor(rnd() * 5), nb = bw * 0.62; for (let q = 0; q < run && x < w - 16; q++) { g.fillStyle = `hsl(${hue},${20 + rnd() * 34}%,${34 + rnd() * 24}%)`; g.beginPath(); g.roundRect(x, 52 + r * 44 - bh, nb, bh, 3); g.fill(); g.fillStyle = 'rgba(245,240,225,.5)'; g.fillRect(x + 1, 52 + r * 44 - bh * 0.62, nb - 2, bh * 0.26); x += nb + 1.5; } x += 4; } }
    for (let k = 0; k < 14; k++) { g.fillStyle = `hsl(${[5, 40, 120, 210, 48][k % 5]},55%,50%)`; for (let z = 0; z < 5; z++) g.fillRect(20 + k * 35, z * 11, 10, 9); } const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, 'rgba(0,0,0,.65)'); k.addColorStop(0.5, 'rgba(0,0,0,.12)'); g.fillStyle = k; g.fillRect(0, 0, w, h); g.fillStyle = i % 2 ? '#7b8a4a' : '#8a6a45'; g.fillRect(0, h - 60, w, 60); g.fillStyle = 'rgba(0,0,0,.25)'; for (let x = 0; x < w; x += 32) g.fillRect(x, h - 60, 3, 60); });
  const text = (t, w, y, px, col, weight = 800) => { g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `${weight} ${px}px "Segoe UI",Arial,sans-serif`; while (g.measureText(t).width > w * 0.9 && px > 8) g.font = `${weight} ${--px}px "Segoe UI",Arial,sans-serif`; g.fillText(t, w / 2, y); };
  const bc = [['#c62828', '#fff'], ['#f2c21a', '#b01818'], ['#1f4fa3', '#fff'], ['#0f7a4d', '#ffe14a'], ['#f4f4f0', '#c62828'], ['#e8772e', '#fff']];
  WARUNG.forEach((t, i) => reg('ban' + i, (i % 4) * 512, 1024 + (i >> 2) * 128, 512, 128, (w, h) => { g.fillStyle = bc[i][0]; g.fillRect(0, 0, w, h); g.strokeStyle = bc[i][1]; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); text(t, w, h / 2 + 2, 60, bc[i][1], 900); }));
  reg('zinc', 1024, 1152, 512, 128, (w, h) => { for (let x = 0; x < w; x += 16) { const k = g.createLinearGradient(x, 0, x + 16, 0); k.addColorStop(0, '#7b7d7c'); k.addColorStop(0.5, '#b9bcba'); k.addColorStop(1, '#747674'); g.fillStyle = k; g.fillRect(x, 0, 16, h); } g.fillStyle = 'rgba(130,70,30,.35)'; for (let k = 0; k < 40; k++) g.fillRect(rnd() * w, rnd() * h, 12 + rnd() * 30, 4 + rnd() * 20); });
  reg('stone', 1536, 1152, 512, 128, (w, h) => { if (br) g.drawImage(br, 0, 0, 1024, 256, 0, 0, w, h); });
  const names = SECTIONS.filter((q) => q.type === 'desa' || q.type === 'pasar' || q.type === 'jembatan'); names.forEach((q, i) => { reg('name' + q.at, (i % 4) * 512, 1280 + (i >> 2) * 160, 512, 160, (w, h) => { g.fillStyle = '#0f5d3b'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 5; g.strokeRect(9, 9, w - 18, h - 18); text('SELAMAT DATANG DI', w, 48, 30, '#ffe9a0', 700); text(q.name.toUpperCase(), w, 104, 56, '#fff', 900); }); });
  reg('dir', 512, 1440, 512, 256, (w, h) => { g.fillStyle = '#0b6b45'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20); text('↑  Karangjati    1 km', w, 62, 42, '#fff', 700); text('↑  Wanasari     3 km', w, 128, 42, '#fff', 700); text('↑  Tirtasari      5 km', w, 194, 42, '#fff', 700); });
  const dia = (f) => (w, h) => { g.fillStyle = '#3c3f3c'; g.fillRect(0, 0, w, h); g.fillStyle = '#f5c518'; g.fillRect(4, 4, w - 8, h - 8); g.strokeStyle = '#111'; g.lineWidth = 5; g.strokeRect(14, 14, w - 28, h - 28); g.lineWidth = 16; f(w, h); };
  const arrow = (m) => dia((w, h) => { g.translate(w / 2, h / 2); g.rotate(Math.PI / 4); g.scale(m, 1); g.beginPath(); g.moveTo(-18, 58); g.quadraticCurveTo(-22, -10, 26, -28); g.stroke(); g.fillStyle = '#111'; g.beginPath(); g.moveTo(16, -58); g.lineTo(58, -34); g.lineTo(26, -4); g.fill(); });
  reg('curveR', 1024, 1440, 192, 192, arrow(1)); reg('curveL', 1216, 1440, 192, 192, arrow(-1));
  reg('white', 1408, 1440, 64, 64, (w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); });
  reg('chev', 1472, 1440, 128, 128, (w, h) => { for (let i = 0; i < 4; i++) { g.fillStyle = i % 2 ? '#fff' : '#c21f1f'; g.fillRect(i * 32, 0, 32, h); } });
  const big = (t, sub, col) => (w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h); for (let i = 0; i < 6; i++) for (let j = 0; j < 12; j++) if ((i + j) % 2) { g.fillStyle = '#fff'; g.fillRect(i * 16, j * 16, 16, 16); g.fillRect(w - 96 + i * 16, j * 16, 16, 16); } text(t, w, 78, 96, '#fff', 900); text(sub, w, 156, 38, '#ffe9a0', 700); };
  reg('start', 0, 1712, 1024, 192, big('START SUKAMAJU', 'hati-hati, banyak truk', '#b51f1f')); reg('finish', 1024, 1712, 1024, 192, big('FINISH TIRTASARI', 'matur nuwun, selamat sampai tujuan', '#14633f'));
  reg('leaf', 1600, 1440, 256, 256, (w, h) => { g.fillStyle = '#7b6a45'; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) { g.strokeStyle = `hsl(${35 + rnd() * 15},${25 + rnd() * 20}%,${22 + rnd() * 30}%)`; g.lineWidth = 2; const x = rnd() * w, y = rnd() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd() * 6 - 3, y + 30); g.stroke(); } });
  extra?.({ reg, g, text, wall });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  propMat = new THREE.MeshStandardMaterial({ map: t, vertexColors: true, roughness: 0.88, side: THREE.DoubleSide, envMapIntensity: 0.8 }); weather(propMat);
}
// Age for painted and concrete things: mud near the ground, faint streaks, pale worn edges. aH = metres above the foot, aE = place on the face and its size
// in metres (0 where edges must stay clean, such as signs and poles). It fades out with distance, where it would only flicker.
export function weather(m) {
  m.onBeforeCompile = (q) => { clouds(q); q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nattribute float aH; attribute vec4 aE; varying float vH; varying vec4 vE; varying vec3 vPw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvH=aH; vE=aE; vPw=(modelMatrix*vec4(position,1.)).xyz;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH; varying vec4 vE; varying vec3 vPw;').replace('#include <color_fragment>', `#include <color_fragment>
      { float far=clamp(1.4-length(vViewPosition)/90.,0.,1.); vec2 a=vec2(vPw.x+vPw.z*.8,vPw.y); float n1=cN(a*1.7+3.),n2=cN(a*vec2(9.,.7)),low=1.-smoothstep(-.05,.6,vH+.35*(n1-.5)); vec3 old=diffuseColor.rgb*.45+vec3(.05,.037,.023);
        diffuseColor.rgb=mix(diffuseColor.rgb,old,clamp(low*.5+far*(.26*smoothstep(.5,.95,n2)+.14*(n1-.3)),0.,.7));
        if(min(vE.z,vE.w)>.2){ float e=min(min(vE.x,vE.z-vE.x),min(vE.y,vE.w-vE.y)),w=(1.-smoothstep(.004,.03,e+.028*(cN(vPw.xz*14.+vPw.y*19.)-.35)))*clamp(1.2-fwidth(e)*40.,0.,1.); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.27,.25,.22),w*.55); } }`); };
  return m;
}
const FLAT = { white: 1, conc: 1, loreng: 1 };
const v = new THREE.Vector3(), I4 = new THREE.Matrix4();
export class Props {
  constructor() { this.P = []; this.N = []; this.U = []; this.C = []; this.I = []; this.H = []; this.E = []; this.m = I4; this.wires = []; }
  at(p, yaw, pitch = 0) { this.m = new THREE.Matrix4().makeRotationY(yaw); if (pitch) this.m.multiply(new THREE.Matrix4().makeRotationX(-pitch)); this.m.setPosition(p); return this; }
  quad(a, b, c, d, reg, col = [1, 1, 1], uv = [0, 0, 1, 1]) { // corners counter-clockwise from bottom left
    const i = this.P.length / 3, [x, y, w, h] = R[reg], e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    v.set(e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]).normalize().transformDirection(this.m); const n = [v.x, v.y, v.z], fw = FLAT[reg] && !this.clean ? Math.hypot(...e1) : 0, fh = fw && Math.hypot(...e2);
    [[a, uv[0], uv[1]], [b, uv[2], uv[1]], [c, uv[2], uv[3]], [d, uv[0], uv[3]]].forEach(([p, s, t], j) => { this.H.push(p[1]); this.E.push(j === 1 || j === 2 ? fw : 0, j > 1 ? fh : 0, fw, fh); v.set(...p).applyMatrix4(this.m); this.P.push(v.x, v.y, v.z); this.N.push(...n); this.C.push(...col); this.U.push((x + s * w) / W, 1 - (y + (1 - t) * h) / W); });
    this.I.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
  box(x, y, z, w, h, l, reg, col, faces = {}) { // x,z centre, y bottom
    const a = x - w / 2, b = x + w / 2, c = y + h, e = z - l / 2, f = z + l / 2, r = (k) => faces[k] || reg, k = (u) => [0, 0, Math.min(1, u / 5), Math.min(1, h / 4)], full = [0, 0, 1, 1];
    this.quad([a, y, f], [b, y, f], [b, c, f], [a, c, f], r('front'), col, faces.front ? full : k(w)); this.quad([b, y, e], [a, y, e], [a, c, e], [b, c, e], r('back'), col, faces.back ? full : k(w));
    this.quad([b, y, f], [b, y, e], [b, c, e], [b, c, f], r('side'), col, k(l)); this.quad([a, y, e], [a, y, f], [a, c, f], [a, c, e], r('side'), col, k(l)); this.quad([a, c, f], [b, c, f], [b, c, e], [a, c, e], r('top'), col, k(w));
  }
  pole(x, z, r, y0, y1, reg, col) { const n = 6; this.clean = true; for (let i = 0; i < n; i++) { const a = i / n * 6.2832, b = (i + 1) / n * 6.2832, p = (t, y, q) => [x + Math.sin(t) * q, y, z + Math.cos(t) * q]; this.quad(p(a, y0, r), p(b, y0, r), p(b, y1, r * 0.75), p(a, y1, r * 0.75), reg, col, [i / n, 0, (i + 1) / n, 1]); } this.clean = false; }
  house(q, w, l, o) { // front faces +z
    const h = 2.9, ov = 0.75, col = o.col, rh = o.hip ? 1.9 : 1.7, tr = o.terrace ? 2 : 0; this.box(0, -0.6, tr / 2, w + 0.5, 0.75, l + tr + 0.4, 'conc', [0.8, 0.78, 0.74]);
    this.box(0, 0.15, 0, w, h, l, 'plaster', col, { front: 'fac' + o.f }); const y = h + 0.15, X = w / 2 + ov, F = l / 2 + ov + tr, B = -l / 2 - ov, yf = y - 0.35, yb = y - 0.2, rx = o.hip ? X - 2.2 : X, rc = o.zinc ? [0.8, 0.78, 0.76] : [1, 0.92, 0.88], rr = o.zinc ? 'zinc' : 'roof', top = y + rh, rz = 0;
    this.quad([-X, yf - 0.25, F], [X, yf - 0.25, F], [rx, top, rz], [-rx, top, rz], rr, rc); this.quad([X, yb, B], [-X, yb, B], [-rx, top, rz], [rx, top, rz], rr, rc);
    if (o.hip) { this.quad([X, yf - 0.25, F], [X, yb, B], [rx, top, rz], [rx, top, rz], rr, rc); this.quad([-X, yb, B], [-X, yf - 0.25, F], [-rx, top, rz], [-rx, top, rz], rr, rc); }
    else for (const k of [-1, 1]) this.quad([k * w / 2, y, l / 2], [k * w / 2, y, -l / 2], [k * w / 2, top - 0.15, 0], [k * w / 2, top - 0.15, 0], 'plaster', col, [0, 0.4, 1, 0.8]);
    this.quad([-X, yf - 0.5, F], [X, yf - 0.5, F], [X, yf - 0.22, F], [-X, yf - 0.22, F], 'wood', [0.6, 0.5, 0.4]);
    if (tr) for (const x of [-w / 2 + 0.2, -w / 6, w / 6, w / 2 - 0.2]) this.pole(x, l / 2 + tr - 0.2, 0.11, 0.1, yf - 0.2, 'conc', [1, 0.98, 0.94]);
  }
  stall(k, w = 4.4) { // roadside warung, front +z
    const wd = [0.75, 0.62, 0.48]; this.box(0, 0, -0.9, w, 2.4, 1.8, 'wood', wd, { front: 'shop' + (k % 4) }); this.quad([-w / 2 - 0.4, 2.15, 1.9], [w / 2 + 0.4, 2.15, 1.9], [w / 2 + 0.4, 2.85, -2], [-w / 2 - 0.4, 2.85, -2], k % 3 ? 'zinc' : 'leaf');
    for (const x of [-w / 2 - 0.2, w / 2 + 0.2]) this.pole(x, 1.7, 0.05, -0.3, 2.2, 'wood', wd); this.quad([-w * 0.45, 2.2, 1.95], [w * 0.45, 2.2, 1.95], [w * 0.45, 3.05, 1.85], [-w * 0.45, 3.05, 1.85], 'ban' + (k % 6));
    this.box(-w * 0.2, 0, 1.1, 1.8, 0.45, 0.35, 'wood', wd); this.box(-w * 0.2, 0, 0.45, 1.8, 0.75, 0.5, 'wood', [0.85, 0.72, 0.55]);
  }
  sign(reg, w, h, y, posts = 1) { const g = [0.62, 0.64, 0.64]; if (posts === 1) this.pole(0, -0.06, 0.045, -0.5, y + h, 'conc', g); else for (const x of [-w * 0.4, w * 0.4]) this.pole(x, -0.08, 0.06, -0.5, y + h, 'conc', g); this.quad([-w / 2, y, 0], [w / 2, y, 0], [w / 2, y + h, 0], [-w / 2, y + h, 0], reg); }
  diamond(reg, r, y) { this.pole(0, -0.06, 0.045, -0.5, y, 'conc', [0.6, 0.6, 0.6]); this.quad([0, y - r, 0], [r, y, 0], [0, y + r, 0], [-r, y, 0], reg); }
  build() {
    const out = []; if (this.P.length) { const g = new THREE.BufferGeometry(), A = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); A('position', this.P, 3); A('normal', this.N, 3); A('uv', this.U, 2); A('color', this.C, 3); A('aH', this.H, 1); A('aE', this.E, 4); g.setIndex(this.I); const m = new THREE.Mesh(g, propMat); m.castShadow = m.receiveShadow = true; out.push(m); }
    if (this.wires.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.wires, 3)); out.push(new THREE.LineSegments(g, wireMat)); } return out;
  }
}
const wireMat = new THREE.LineBasicMaterial({ color: 0x14161a, transparent: true, opacity: 0.75 });

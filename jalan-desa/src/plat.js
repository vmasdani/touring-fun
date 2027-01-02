// Number plates of the motorcycles: one picture, drawn once, for the player's bike, the opponents and the motorcycles of the traffic.
import * as THREE from 'three';
const W = 0.275, H = 0.11, TEKS = 'T 0UR1 NG', MASA = '12\u00b729'; // metres, the size of a motorcycle plate in Indonesia; the text is laid out as a real number is: area letter, number, series
// where the rear plate hangs on each motorcycle: [height of its middle, z of its middle (the rear is -z), lean in radians (the top edge toward the front)]
export const PLAT = { cub: [0.413, -0.89, 0.12, 1.15], cb125: [0.575, -0.9, 0.5], vino: [0.43, -0.8, 0.15], ola: [0.375, -0.915, 0.3], nmax: [0.42, -0.955, 0.55], pulsar: [0.8, -0.94, 0.15], cb: [0.57, -1.05, 0.34], naked: [0.76, -0.77, 0.2], mt: [0.65, -0.992, 0.35], rxk: [0.6, -0.975, 0.3], r15: [0.63, -0.96, 0.47], r3: [0.665, -1.005, 0.1] }; // a fourth number makes the plate larger: the model of the Super Cub has a plate of its own, which this one covers
// the front plate: [height of its middle, z of its middle (the front is +z), lean in radians (the top edge toward the rear)]
export const DEPAN = { cub: [0.745, 0.805, 0, 1.05], cb125: [0.69, 0.5, 0.2], vino: [0.62, 0.57, 0.1], ola: [0.6, 0.675, 0.2], nmax: [0.68, 0.795, 0.2], pulsar: [0.69, 0.7, 0.15], cb: [0.655, 0.6, 0.1], naked: [0.69, 0.56, 0.1], mt: [0.69, 0.615, 0.1], rxk: [0.74, 0.575, 0.1], r15: [0.6, 0.855, 0.25], r3: [0.7, 0.85, 0.3] };
// the six newer motorcycles
Object.assign(PLAT, { pcx: [0.495, -0.885, 0.5], skywave: [0.465, -0.97, 0.55], ybr: [0.6, -0.93, 0.5], bros: [0.74, -0.985, 0.6], siam: [0.5, -0.815, 0.6], kurir: [0.5, -0.76, 0.6], mxking: [0.6, -0.91, 0.58] });
Object.assign(DEPAN, { pcx: [0.595, 0.825, 0], skywave: [0.575, 0.95, 0], ybr: [0.7, 0.555, 0.15], bros: [1.025, 0.5, 0.65, 0.9], siam: [0.535, 0.735, 0], kurir: [0.503, 0.8, 0.05], mxking: [0.668, 0.757, 0.2] });
Object.assign(PLAT, { revo: [0.553, -0.866, 0.57] }); Object.assign(DEPAN, { revo: [0.785, 0.54, 0.71] });
Object.assign(PLAT, { suprax: [0.56, -0.885, 0.42] }); Object.assign(DEPAN, { suprax: [0.825, 0.434, 0.75] });
Object.assign(PLAT, { kirana: [0.545, -0.86, 0.45] }); Object.assign(DEPAN, { kirana: [0.742, 0.412, 0.55] });
Object.assign(PLAT, { supragtr: [0.615, -0.925, 0.67] }); Object.assign(DEPAN, { supragtr: [0.868, 0.507, 0.7] });
Object.assign(PLAT, { jupiterz: [0.578, -0.9, 0.42] }); Object.assign(DEPAN, { jupiterz: [0.745, 0.468, 0.75] });
Object.assign(PLAT, { grand: [0.525, -0.91, 0.32] }); Object.assign(DEPAN, { grand: [0.752, 0.405, 0.42] });
Object.assign(PLAT, { ss180: [0.365, -0.885, 0.3], sprint: [0.385, -0.875, 0.4] }); Object.assign(DEPAN, { ss180: [0.505, 0.9, 0.35], sprint: [0.475, 0.925, 0.15] });
Object.assign(PLAT, { xsr: [0.585, -0.994, 0.42] }); Object.assign(DEPAN, { xsr: [0.675, 0.555, 0.1] });
Object.assign(PLAT, { xsrcafe: [0.64, -0.945, 0.3] }); Object.assign(DEPAN, { xsrcafe: [0.675, 0.555, 0.1] });
Object.assign(PLAT, { cbr: [0.672, -1.013, 0.38] }); Object.assign(DEPAN, { cbr: [0.668, 0.748, 0.35] });
Object.assign(PLAT, { r15v2: [0.717, -0.967, 0.305] }); Object.assign(DEPAN, { r15v2: [0.64, 0.75, 0.35] });
Object.assign(PLAT, { cbrkyj: [0.668, -1.0, 0.36] }); Object.assign(DEPAN, { cbrkyj: [0.652, 0.748, 0.35] });
Object.assign(PLAT, { es2: [0.51, -1.108, -0.08] }); Object.assign(DEPAN, { es2: [0.72, 0.545, 0.1] });
Object.assign(PLAT, { win: [0.592, -0.943, 0.54] }); Object.assign(DEPAN, { win: [0.735, 0.505, 0.1] });
Object.assign(PLAT, { tiger: [0.692, -0.957, 0.4] }); Object.assign(DEPAN, { tiger: [0.757, 0.585, 0.15] });
Object.assign(PLAT, { thunder: [0.645, -0.958, 0.5] }); Object.assign(DEPAN, { thunder: [0.728, 0.47, 0.15] });
Object.assign(PLAT, { satria: [0.665, -0.918, 0.72] }); Object.assign(DEPAN, { satria: [0.665, 0.612, 0.5] });
Object.assign(PLAT, { sonic: [0.565, -0.908, 0.72] }); Object.assign(DEPAN, { sonic: [0.655, 0.578, 0.3] });
Object.assign(PLAT, { xadv: [0.655, -0.945, 0.5] }); Object.assign(DEPAN, { xadv: [0.79, 0.803, 0.06] });
Object.assign(PLAT, { srgt: [0.4, -0.945, 0.31] }); Object.assign(DEPAN, { srgt: [0.683, 0.714, 0.1] });
Object.assign(PLAT, { zx6r: [0.7, -1.022, 0.62] }); Object.assign(DEPAN, { zx6r: [0.642, 0.845, 0.35] });
Object.assign(PLAT, { bandit: [0.72, -0.988, 0.46] }); Object.assign(DEPAN, { bandit: [0.7, 0.578, 0.15] });
Object.assign(PLAT, { mio: [0.588, -0.832, 0.62] }); Object.assign(DEPAN, { mio: [0.797, 0.556, 0.9] });
Object.assign(PLAT, { beat: [0.515, -0.912, 0.57] }); Object.assign(DEPAN, { beat: [0.612, 0.7, 0.4, 0.85] });
Object.assign(PLAT, { vario: [0.54, -0.96, 0.36] }); Object.assign(DEPAN, { vario: [0.604, 0.744, 0.85, 0.85] });
Object.assign(PLAT, { skywave125: [0.604, -0.857, 0.74] }); Object.assign(DEPAN, { skywave125: [0.856, 0.514, 0.89, 0.8] });
Object.assign(PLAT, { omo: [0.4, -1.095, 0.244] }); Object.assign(DEPAN, { omo: [0.56, 0.897, 0] });
Object.assign(PLAT, { foxr: [0.5, -0.94, 0.4] }); Object.assign(DEPAN, { foxr: [0.565, 0.856, 0.08] });
Object.assign(PLAT, { alva: [0.4975, -0.957, 0.487] }); Object.assign(DEPAN, { alva: [0.622, 0.768, 0.05, 0.88] });
Object.assign(PLAT, { fox500: [0.585, -1.082, 0.5] }); Object.assign(DEPAN, { fox500: [0.605, 0.815, 0.12] });
Object.assign(PLAT, { gesits: [0.6, -0.895, 0.57] }); Object.assign(DEPAN, { gesits: [0.878, 0.542, 0.82] });
Object.assign(PLAT, { raya: [0.648, -0.966, 0.39] }); Object.assign(DEPAN, { raya: [0.908, 0.552, 0.95] });
Object.assign(PLAT, { cervo: [0.385, -0.966, 0.33] }); Object.assign(DEPAN, { cervo: [1.04, 0.478, 0.55, 0.85] });
Object.assign(PLAT, { fox350: [0.47, -0.99, 0.5] }); Object.assign(DEPAN, { fox350: [0.618, 0.772, 0.15, 0.85] });
Object.assign(PLAT, { tx3000: [0.5, -0.938, 0.496, 0.85] }); Object.assign(DEPAN, { tx3000: [0.815, 0.705, 0.9, 0.8] });
Object.assign(PLAT, { volta: [0.515, -0.902, 0.35] }); Object.assign(DEPAN, { volta: [0.84, 0.564, 0.55, 0.85] });
Object.assign(PLAT, { forza: [0.535, -1.052, 0.3] }); Object.assign(DEPAN, { forza: [0.6, 0.885, 0.1] });
Object.assign(PLAT, { xmax: [0.535, -1.075, 0.5] }); Object.assign(DEPAN, { xmax: [0.674, 0.768, 0.12] });
Object.assign(PLAT, { gs: [0.775, -1.118, 0.38] }); Object.assign(DEPAN, { gs: [0.763, 0.93, 0.12, 0.92] });
Object.assign(PLAT, { glide: [0.49, -1.256, 0.32] }); Object.assign(DEPAN, { glide: [0.752, 0.705, 0.1, 0.85] });
Object.assign(PLAT, { cb150x: [0.725, -0.925, 0.7] }); Object.assign(DEPAN, { cb150x: [0.735, 0.652, 0.1] });
Object.assign(PLAT, { vstrom: [0.668, -1.012, 0.47] }); Object.assign(DEPAN, { vstrom: [1.078, 0.63, 0.35, 0.85] });
Object.assign(PLAT, { versys: [0.741, -1.062, 0.44] }); Object.assign(DEPAN, { versys: [0.788, 0.735, 0.1, 0.85] });
Object.assign(PLAT, { aerok: [0.676, -0.863, 0.53] }); Object.assign(DEPAN, { aerok: [0.612, 0.735, 0.15] });
Object.assign(PLAT, { iron: [0.476, -1.108, 0.33] }); Object.assign(DEPAN, { iron: [0.765, 0.555, 0.5] });
Object.assign(PLAT, { wing: [0.512, -1.25, 0.06] }); Object.assign(DEPAN, { wing: [0.752, 0.852, 0.05] });
Object.assign(PLAT, { ninjar: [0.67, -0.985, 0.55] }); Object.assign(DEPAN, { ninjar: [0.695, 0.715, 0.25] });
Object.assign(PLAT, { ninjarr: [0.675, -0.962, 0.43] }); Object.assign(DEPAN, { ninjarr: [0.66, 0.752, 0.35] });
let geo = null, mat = null;
// white with black letters, as issued since 2022: frame, the number, and below it the month and year until which it is valid. The strip below the plate is dark, for its back
function gambar(c) {
  const g = c.getContext('2d'); g.fillStyle = '#17181a'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#f2f2ec'; g.beginPath(); g.roundRect(3, 3, 506, 199, 16); g.fill(); g.strokeStyle = '#121212'; g.lineWidth = 7; g.beginPath(); g.roundRect(13, 13, 486, 179, 10); g.stroke();
  g.fillStyle = '#101010'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = '700 124px "Barlow Condensed","Arial Narrow",Arial,sans-serif'; const w = g.measureText(TEKS).width, k = Math.min(1.5, 440 / w); g.save(); g.translate(256, 124); g.scale(k, 1); g.fillText(TEKS, 0, 0); g.restore();
  g.font = '700 46px "Barlow Condensed","Arial Narrow",Arial,sans-serif'; g.save(); g.translate(256, 176); g.scale(1.25, 1); g.fillText(MASA, 0, 0); g.restore();
}
export function platMat() {
  if (mat) return mat; const c = document.createElement('canvas'); c.width = 512; c.height = 256; gambar(c); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  mat = new THREE.MeshStandardMaterial({ map: t, roughness: 0.5, metalness: 0 }); document.fonts?.load('700 124px "Barlow Condensed"').then(() => { gambar(c); t.needsUpdate = true; }, () => {}); return mat; // drawn again when the font of the game has arrived
}
// two faces: the plate, read from behind the motorcycle (+x is the rider's left, so the text starts there), and a dark back
export function platGeo() {
  if (geo) return geo; const a = W / 2, b = H / 2, v0 = 1 - 205 / 256, d = 0.004; geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([a, -b, 0, -a, -b, 0, -a, b, 0, a, b, 0, a, -b, d, -a, -b, d, -a, b, d, a, b, d], 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, v0, 1, v0, 1, 1, 0, 1, 0.5, 0.08, 0.5, 0.08, 0.5, 0.08, 0.5, 0.08], 2)); geo.setIndex([0, 1, 2, 0, 2, 3, 4, 6, 5, 4, 7, 6]); return geo;
}
// the place of the rear plate, or with depan the front one, in the space of motorcycle k (a key of PLAT), or null for one without a plate
export function platMatrix(k, depan) { const p = (depan ? DEPAN : PLAT)[k]; if (!p) return null; const m = new THREE.Matrix4().makeRotationX(depan ? -p[2] : p[2]); if (depan) m.multiply(new THREE.Matrix4().makeRotationY(Math.PI)); return m.scale(new THREE.Vector3(p[3] || 1, p[3] || 1, 1)).setPosition(0, p[0], p[1]); }
// both plates as parts of a motorcycle that is drawn by itself
export function pelat(k, mesh) { for (const d of [0, 1]) { const m = platMatrix(k, d); if (!m) continue; const o = new THREE.Mesh(platGeo(), platMat()); o.matrixAutoUpdate = false; o.matrix.copy(m); o.receiveShadow = true; o.name = d ? 'platDepan' : 'plat'; mesh.add(o); } }

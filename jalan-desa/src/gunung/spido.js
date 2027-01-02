// A digital speedometer for every bike to ride, built in code and laid over the bike's own dial: a flat screen in a dark frame (K) or a round one in a chromed cup (B), after the shape of the dial it covers.
// In first person it shows the speed, the gear and the revs; from any other camera it shows one fixed picture with 0 and is never drawn again. Other riders' bikes have none: it cannot be seen from there.
// One small canvas and one texture for all bikes: only the bike that is ridden is drawn. The screen shines by itself (no tone mapping, so no bloom and the same picture at every hour); no light is added.
import * as THREE from 'three';
const K = 0, B = 1, ATAS = 0.006, BAWAH = -0.018, LW = 256, LH = 160; // shapes; the unit stands this far above the dial's face and reaches this far into it (m); size of the canvas
// where the bike's own dial is: [shape, x, y, z, tilt, width, height, side] in the bike's space (m; +x is the rider's left, +z the front). tilt in rad: 0 = the face looks straight up, 1.57 = straight to the rear. B takes the width as its diameter.
// side (may be left out): the x of the face's normal, for a dial at one side that is turned toward the rider.
// Measured with tools/cek_spido.js (pilih=...) and corrected by eye in its pictures. A bike without a row gets a small K where cari() finds a face turned to the rider: good enough to ride with, not to keep.
export const SPIDO = {
  cub: [B, 0, 0.968, 0.282, 0.25, 0.083], cb125: [B, 0, 0.972, 0.375, 0.42, 0.123], revo: [B, 0, 1.066, 0.273, 0.44, 0.064], suprax: [B, 0, 1.01, 0.212, 1.12, 0.061], jupiterz: [B, 0, 0.989, 0.167, 0.81, 0.094], vino: [B, 0, 1.013, 0.297, 0.4, 0.093],
  ola: [K, 0, 1.088, 0.319, 0.42, 0.158, 0.102], nmax: [K, 0, 1.035, 0.323, 0.34, 0.12, 0.066], pulsar: [K, 0, 1.018, 0.504, 0.77, 0.163, 0.064], cb: [K, 0, 0.991, 0.449, 0.93, 0.116, 0.054], mt: [K, 0, 1.031, 0.409, 0.644, 0.17, 0.07], naked: [K, -0.052, 1.031, 0.463, 0.92, 0.158, 0.074], rxk: [B, 0.035, 1.033, 0.374, 0.49, 0.064],
  r15: [K, 0, 0.887, 0.596, 0.9, 0.183, 0.081], r3: [K, 0, 0.947, 0.593, 1.12, 0.181, 0.075], pcx: [K, 0, 0.967, 0.485, 0.7, 0.118, 0.045], skywave: [B, 0.058, 0.947, 0.653, 0.7, 0.086], ybr: [B, 0.071, 1.002, 0.448, 0.87, 0.103], bros: [K, 0.034, 1.041, 0.38, 0.47, 0.093, 0.056],
  r15v2: [B, -0.042, 0.918, 0.572, 0.927, 0.096],
  siam: [K, 0, 1.052, 0.302, 0.42, 0.102, 0.055], kurir: [K, 0, 1.001, 0.377, 0.75, 0.059, 0.059], mxking: [K, 0, 1.077, 0.328, 0.66, 0.126, 0.065], ss180: [B, 0, 1.057, 0.282, 0.44, 0.053], sprint: [B, 0, 1.053, 0.307, 0.58, 0.046], xsr: [B, 0, 0.985, 0.415, 0.74, 0.091],
  xsrcafe: [B, 0, 0.982, 0.41, 0.74, 0.095], cbr: [K, 0, 0.997, 0.485, 0.76, 0.174, 0.05], cbrkyj: [B, 0, 1.013, 0.496, 0.72, 0.1], es2: [B, 0, 1.033, 0.369, 0.43, 0.088], satria: [K, 0, 0.93, 0.401, 0.64, 0.155, 0.065], supragtr: [K, 0, 1.0635, 0.2335, 0.77, 0.166, 0.08], sonic: [B, -0.046, 0.903, 0.402, 0.66, 0.086],
  skywave125: [B, 0.029, 1.026, 0.237, 0.57, 0.086],
  xadv: [K, 0, 1.238, 0.533, 1.24, 0.149, 0.097], srgt: [K, 0, 1.059, 0.408, 0.99, 0.169, 0.083], zx6r: [K, 0, 0.98, 0.565, 0.85, 0.137, 0.073], bandit: [B, 0.052, 1.026, 0.464, 1.08, 0.091], mio: [B, 0, 1.015, 0.243, 0.62, 0.088], beat: [B, 0.015, 1.042, 0.206, 0.91, 0.094],
  omo: [K, 0, 1.035, 0.402, 1.25, 0.275, 0.081], foxr: [K, 0, 1, 0.385, 1.05, 0.102, 0.077], alva: [K, 0, 1.055, 0.439, 1.05, 0.155, 0.067], fox500: [B, 0, 1.051, 0.429, 0.49, 0.09], gesits: [K, 0, 1.058, 0.278, 0.45, 0.18, 0.087], raya: [K, 0, 1.038, 0.321, 0.9, 0.121, 0.069],
  cervo: [K, 0, 1.066, 0.355, 1.04, 0.162, 0.091], fox350: [K, 0, 1.054, 0.413, 0.81, 0.193, 0.142], tx3000: [K, 0, 1.086, 0.247, 0.54, 0.096, 0.082], volta: [K, 0, 1.096, 0.282, 0.66, 0.114, 0.057], forza: [B, 0.073, 1.055, 0.491, 0.9, 0.088], xmax: [B, 0.067, 1.07, 0.404, 0.68, 0.059],
  gs: [K, 0, 1.193, 0.423, 0.9, 0.172, 0.114], glide: [B, 0.061, 1.05, 0.406, 1.09, 0.105], cb150x: [K, 0, 1.114, 0.365, 1.16, 0.13, 0.062], vstrom: [K, 0, 1.137, 0.41, 1.2, 0.089, 0.051], versys: [K, 0, 1.138, 0.455, 0.74, 0.159, 0.081], ninjar: [B, 0, 1.027, 0.431, 0.66, 0.083],
  ninjarr: [B, 0, 0.946, 0.462, 0.77, 0.094], win: [K, 0, 0.983, 0.358, 0.4, 0.145, 0.098], tiger: [B, 0.055, 1.012, 0.447, 0.73, 0.092], grand: [K, 0, 1.03, 0.19, 0.88, 0.149, 0.052], aerok: [K, 0, 1.053, 0.26, 0.64, 0.148, 0.06], iron: [B, 0, 1.077, 0.387, 1.23, 0.105],
  thunder: [B, 0.062, 1.021, 0.401, 0.91, 0.098],
  wing: [B, 0.134, 1.17, 0.398, 1.05, 0.101],
  vario: [K, 0, 1.031, 0.243, 0.44, 0.11, 0.047],
  kirana: [K, 0, 1, 0.199, 0.56, 0.15, 0.092],
};
const kanvas = document.createElement('canvas'); kanvas.width = LW; kanvas.height = LH; const g = kanvas.getContext('2d', { willReadFrequently: true }), tex = new THREE.CanvasTexture(kanvas); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
const layar = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }), HURUF = '"Barlow Condensed",sans-serif', clamp = (v, a, b) => Math.max(a, Math.min(b, v)); let kini = null, kunci = '', lalu = 0; document.fonts?.ready.then(() => { kunci = ''; }); // the font of the HUD; drawn again when it has arrived
// no row: rays from the rider's eye (kokpit.js) in the bike's middle, from the first person look downward; the face that is turned most toward the eye is taken for the dial
function cari(mesh, eye, tunduk) {
  const m = new THREE.Mesh(mesh.geometry, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })), ray = new THREE.Raycaster(), o = new THREE.Vector3(0, eye.y, eye.z), d = new THREE.Vector3(); let best = null, nilai = 0.5;
  for (let a = eye.t + tunduk + 0.12; a < eye.t + tunduk + 0.72; a += 0.04) { ray.set(o, d.set(0, -Math.sin(a), Math.cos(a))); const h = ray.intersectObject(m)[0]; if (!h || h.distance < 0.4 || h.distance > 1.2) continue; const n = h.face.normal.clone(); if (n.dot(d) > 0) n.negate(); if (-n.dot(d) > nilai) { nilai = -n.dot(d); best = [K, 0, h.point.y, h.point.z, Math.atan2(-n.z, n.y), 0.1, 0.055]; } }
  return best;
}
const geo = (P, U) => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); if (U) q.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); q.computeVertexNormals(); return q; };
// the unit in its own space: x to the rider's right, y up the screen, z out of the face. Returns [frame, screen, width and height of the picture on the canvas]
function bentuk(s, w, h) {
  const P = [], S = [], U = [], quad = (L, a, b, c, d) => L.push(...a, ...b, ...c, ...a, ...c, ...d);
  if (s === B) { const R = w / 2, r = R * 0.86, N = 24, pw = LH, at = (i, q, z) => [Math.cos((i / N) * Math.PI * 2) * q, Math.sin((i / N) * Math.PI * 2) * q, z];
    for (let i = 0; i < N; i++) { quad(P, at(i, R * 0.93, BAWAH), at(i + 1, R * 0.93, BAWAH), at(i + 1, R, ATAS - 0.002), at(i, R, ATAS - 0.002)); quad(P, at(i, R, ATAS - 0.002), at(i + 1, R, ATAS - 0.002), at(i + 1, R * 0.96, ATAS), at(i, R * 0.96, ATAS)); quad(P, at(i, R * 0.96, ATAS), at(i + 1, R * 0.96, ATAS), at(i + 1, r, ATAS - 0.0015), at(i, r, ATAS - 0.0015)); // cup, rounded rim, bezel down to the glass
      const p = [[0, 0, ATAS - 0.0015], at(i, r, ATAS - 0.0015), at(i + 1, r, ATAS - 0.0015)]; for (const v of p) { S.push(...v); U.push(((v[0] / r) * 0.5 + 0.5) * (pw / LW), 1 - (0.5 - (v[1] / r) * 0.5) * (pw / LH)); } }
    return [geo(P), geo(S, U), pw, pw]; }
  const a = w / 2, b = h / 2, m = clamp(Math.min(w, h) * 0.1, 0.004, 0.008), c = 0.0025, rasio = (h - 2 * m) / (w - 2 * m), pw = rasio * LW > LH ? Math.round(LH / rasio / 2) * 2 : LW, ph = clamp(Math.round((pw * rasio) / 2) * 2, 64, LH) /* the picture keeps the screen's proportions, so nothing is stretched */, ring = (x, y, z) => [[-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]], R0 = ring(a, b, BAWAH), R1 = ring(a, b, ATAS - c), R2 = ring(a - c, b - c, ATAS), R3 = ring(a - m, b - m, ATAS - 0.001);
  for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; quad(P, R0[i], R0[j], R1[j], R1[i]); quad(P, R1[i], R1[j], R2[j], R2[i]); quad(P, R2[i], R2[j], R3[j], R3[i]); } // sides, chamfer, frame
  quad(S, ...R3); const u = pw / LW, v = 1 - ph / LH; U.push(0, v, u, v, u, 1, 0, v, u, 1, 0, 1); return [geo(P), geo(S, U), pw, ph];
}
// fits the speedometer to the mesh of bike k. eye: of its rider (mata() of kokpit.js); hitam, krom: the materials of the frame
export function spido(k, mesh, eye, tunduk, hitam, krom) {
  for (const o of mesh.children.filter((o) => o.name === 'spido')) { mesh.remove(o); o.geometry.dispose(); } mesh.userData.spido = null; mesh.userData.spidoA = [eye, tunduk, hitam, krom]; kini = null; /* fitted anew by tools/cek_spido.js while a row is tried out */
  const d = SPIDO[k] || cari(mesh, eye, tunduk); if (!d) return; const [s, x, y, z, t, w, h, nx = 0] = d, [rangka, kaca, pw, ph] = bentuk(s, w, h), q = Math.sqrt(1 - nx * nx), n = new THREE.Vector3(nx, Math.cos(t) * q, -Math.sin(t) * q), kanan = new THREE.Vector3(0, Math.sin(t), Math.cos(t)).cross(n).normalize(), M = new THREE.Matrix4().makeBasis(kanan, n.clone().cross(kanan), n).setPosition(x, y, z);
  for (const [q, mat] of [[rangka, s === B ? krom : hitam], [kaca, layar]]) { const o = new THREE.Mesh(q, mat); o.matrixAutoUpdate = false; o.matrix.copy(M); o.receiveShadow = mat !== layar; o.name = 'spido'; mesh.add(o); }
  mesh.userData.spido = { s, pw, ph };
}
// the two looks of the screen (terangSpido): light figures on black, or dark figures on a pale screen like an LCD in daylight. latar the screen, tinta the speed, redup unit and fuel sign, gigi the gear, mati and nyala the bars of the revs, merah the last of them
const GELAP = { latar: '#070a0b', tinta: '#f2f5f1', redup: '#a9b6ac', gigi: '#f4b41a', mati: 'rgba(255,255,255,.14)', nyala: '#f4b41a', merah: '#ff5a3c' }, TERANG = { latar: '#ccd8d7', tinta: '#0f161b', redup: '#39474f', gigi: '#0f161b', mati: 'rgba(15,22,27,.13)', nyala: '#1b3553', merah: '#c2331f' }; let C = TERANG;
export function terangSpido(on) { C = on ? TERANG : GELAP; kini = null; } // the choice of the menu (main.js setSpido); the next tunjuk() draws again
// a fuel pump, h high with its middle at x, y: the flat screen was empty at the left of the speed. A sign only, as on a real dash; the game has no fuel to run out of, so it has no level and is never amber
function pompa(x, y, h) {
  g.save(); g.translate(x, y); g.scale(h, h); g.fillStyle = g.strokeStyle = C.redup; g.beginPath(); g.rect(-0.4, -0.5, 0.5, 0.92); g.rect(-0.47, 0.4, 0.64, 0.1); g.fill(); g.fillStyle = C.latar; g.fillRect(-0.31, -0.39, 0.32, 0.3);
  g.lineWidth = 0.085; g.lineJoin = g.lineCap = 'round'; g.beginPath(); g.moveTo(0.1, 0); g.lineTo(0.22, 0); g.lineTo(0.22, 0.27); g.quadraticCurveTo(0.22, 0.37, 0.31, 0.37); g.quadraticCurveTo(0.4, 0.37, 0.4, 0.27); g.lineTo(0.4, -0.2); g.lineTo(0.25, -0.37); g.stroke(); g.restore();
}
// the picture: speed, unit, gear, revs (0..1). The round one has its revs as an arc, like the dial of the HUD. The flat one as a band of bars that climbs at the left, bends and runs along the top, as on the LCD of a small sport bike; the fuel sign stands left of the climb
function gambar(u, laju, gigi, putar, satuan) {
  const { s, pw: W, ph: H } = u; g.fillStyle = '#000'; g.fillRect(0, 0, LW, LH); g.save(); g.beginPath(); g.rect(0, 0, W, H); g.clip(); g.fillStyle = C.latar; g.fillRect(0, 0, W, H); g.textBaseline = 'middle';
  if (s === B) { const c = W / 2, a0 = Math.PI * 0.78, a1 = Math.PI * 2.22; g.lineWidth = W * 0.055; g.strokeStyle = C.mati; g.beginPath(); g.arc(c, c, W * 0.41, a0, a1); g.stroke(); if (putar > 0) { g.strokeStyle = putar > 0.86 ? C.merah : C.nyala; g.beginPath(); g.arc(c, c, W * 0.41, a0, a0 + (a1 - a0) * putar); g.stroke(); }
    g.textAlign = 'center'; g.fillStyle = C.tinta; g.font = `700 ${W * 0.5}px ${HURUF}`; g.fillText(laju, c, c - W * 0.03); g.fillStyle = C.redup; g.font = `600 ${W * 0.11}px ${HURUF}`; g.fillText(satuan, c, c + W * 0.23); g.fillStyle = C.gigi; g.font = `700 ${W * 0.15}px ${HURUF}`; g.fillText(gigi, c, c + W * 0.36); }
  else { const n = 14, t = Math.max(8, H * 0.14), xl = W * 0.17 + t / 2, yt = H * 0.06 + t / 2, R = Math.max(t * 1.1, H * 0.24), yb = H * 0.95, xr = W * 0.96, panjang = yb - yt - R + (Math.PI * R) / 2 + xr - xl - R, ruas = panjang / n, nyala = Math.round(putar * n); // t: the band's width; xl, yt: the middle line of its climb and of its run along the top; R: the bend
    g.lineWidth = t; g.lineCap = 'butt'; g.beginPath(); g.moveTo(xl, yb); g.lineTo(xl, yt + R); g.arc(xl + R, yt + R, R, Math.PI, Math.PI * 1.5); g.lineTo(xr, yt); for (let i = 0; i < n; i++) { g.setLineDash([ruas - Math.max(2, ruas * 0.2), panjang * 2]); g.lineDashOffset = -i * ruas; g.strokeStyle = i < nyala ? (i >= n - 2 ? C.merah : C.nyala) : C.mati; g.stroke(); } g.setLineDash([]); /* one bar is one dash of the same path, moved along it */
    const kiri = xl + t / 2 + 3, kanan = W * 0.73, y = yt + t / 2 + (H - yt - t / 2) * 0.53; let f = Math.min(H * 0.58, W * 0.36); g.font = `700 ${f}px ${HURUF}`; const lebar = g.measureText('188').width; if (lebar > kanan - kiri) { f *= (kanan - kiri) / lebar; g.font = `700 ${f}px ${HURUF}`; } /* three digits stay clear of the climb */
    g.textAlign = 'right'; g.fillStyle = C.tinta; g.fillText(laju, kanan, y); g.textAlign = 'left'; g.fillStyle = C.redup; g.font = `600 ${f * 0.26}px ${HURUF}`; g.fillText(satuan, kanan + W * 0.03, y + f * 0.27); g.fillStyle = C.gigi; g.font = `700 ${f * 0.46}px ${HURUF}`; g.fillText(gigi, kanan + W * 0.03, y - f * 0.14);
    pompa(W * 0.085, y, Math.min(H * 0.3, W * 0.15)); }
  g.restore(); tex.needsUpdate = true;
}
// every picture of the game. hidup: first person on the bike. Draws only when what is shown has changed, ten times a second at most; with hidup false once, with 0.
// laju km/h, gigi the gear as it is written, putar the revs 0..1, satuan the word for km/h, malam 0..1 dims the screen in the dark
export function tunjuk(mesh, hidup, laju, gigi, putar, satuan, malam) {
  const u = mesh?.userData.spido; if (!u) return; const k = hidup ? Math.round(laju) + '|' + gigi + '|' + Math.round(putar * 14) + '|' + satuan : '0|' + satuan; if (u === kini && k === kunci) return; const t = performance.now(); if (u === kini && hidup && t - lalu < 100) return;
  kini = u; kunci = k; lalu = t; layar.color.setScalar(1 - (C === TERANG ? 0.55 : 0.4) * clamp(malam || 0, 0, 1)); if (hidup) gambar(u, Math.round(laju), gigi, putar, satuan); else gambar(u, 0, '', 0, satuan);
}

// What a rider sees of the jobs in career mode, beside the road: people who give them, marks that float above a person or a spot, and lost things on the ground. Made and taken away by whoever runs the jobs (Rupa in main.js, __g.rupa); nothing here knows a rule.
// People are figures of people.js in its own instanced meshes: no draw call of their own. All marks and glints of the world are one draw call with one small picture, drawn once; they turn to the camera, bob and grow with the distance in the shader. A lost thing is one small mesh.
import * as THREE from 'three';
import { groundAt } from './terrain.js';
import { bahanRupa, contoh, gabung, tabung, warnai } from './muatan.js';
import { soft } from './tas.js';
import { lay, shell } from './boks.js';

// ---------- marks ----------
const PETAK = 128, KOLOM = 4, MAKS = 64, KREM = '#efe9da', GELAP = '#33444c', SINI = '#d08a35', AWAS = '#b1503f'; // SINI: the one accent, "go here"
// the symbols, each drawn in a square of 100 with its middle at 0, 0; c: the colour of the tile behind, for what is cut out
const garis = (g, P, w) => { g.lineWidth = w; g.beginPath(); P.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); }, bulat = (g, x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }, kotak = (g, x, y, w, h, r = 4) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
const SIMBOL = {
  paket: [GELAP, (g, c) => { kotak(g, -32, -12, 64, 42, 4); kotak(g, -37, -30, 74, 15, 4); g.fillStyle = c; g.fillRect(-7, -30, 14, 28); }],
  antarkota: [GELAP, (g, c) => { kotak(g, -38, -12, 46, 36, 4); kotak(g, -42, -28, 54, 13, 4); g.beginPath(); g.moveTo(16, -18); g.lineTo(42, 6); g.lineTo(16, 30); g.closePath(); g.fill(); g.fillStyle = c; g.fillRect(-21, -28, 12, 26); }], // a parcel on its way to another city
  ojek: [GELAP, (g, c) => { g.lineWidth = 8; for (const x of [-24, 24]) { g.beginPath(); g.arc(x, 20, 12, 0, 7); g.stroke(); } garis(g, [[-26, 6], [8, 6], [22, 20]], 10); garis(g, [[18, -8], [26, 20]], 7); for (const [x, y] of [[4, -27], [-20, -27]]) { bulat(g, x, y, 10); garis(g, [[x - 1, y + 14], [x - 3, 2]], 13); } }], // two on a motorcycle
  foto: [GELAP, (g, c) => { kotak(g, -36, -18, 72, 48, 9); kotak(g, -16, -30, 32, 18, 5); g.fillStyle = c; bulat(g, 0, 6, 17); g.fillStyle = KREM; bulat(g, 0, 6, 9); }],
  hilang: [GELAP, (g) => { g.lineWidth = 10; g.beginPath(); g.arc(-7, -8, 21, 0, 7); g.stroke(); garis(g, [[10, 9], [31, 30]], 13); }], // a magnifying glass
  beli: [GELAP, (g, c) => { g.beginPath(); g.moveTo(-26, -12); g.lineTo(26, -12); g.lineTo(31, 33); g.lineTo(-31, 33); g.closePath(); g.fill(); g.lineWidth = 7; g.beginPath(); g.arc(0, -13, 15, Math.PI, 0); g.stroke(); g.strokeStyle = c; g.lineWidth = 5; g.beginPath(); g.arc(0, 1, 11, 0, Math.PI); g.stroke(); }],
  tolong: [GELAP, (g) => { bulat(g, 0, -16, 11); garis(g, [[-30, -34], [-9, 6]], 9); garis(g, [[30, -34], [9, 6]], 9); kotak(g, -12, 0, 24, 20, 6); garis(g, [[-7, 16], [-9, 36]], 9); garis(g, [[7, 16], [9, 36]], 9); }], // somebody waving with both arms
  tujuan: [SINI, (g, c) => { g.beginPath(); g.arc(0, -10, 25, Math.PI * 0.86, Math.PI * 0.14); g.quadraticCurveTo(14, 18, 0, 38); g.quadraticCurveTo(-14, 18, -23.5, 0); g.closePath(); g.fill(); g.fillStyle = c; bulat(g, 0, -10, 10); }],
  seru: [AWAS, (g) => { g.beginPath(); g.moveTo(-10, -36); g.lineTo(10, -36); g.lineTo(6, 12); g.lineTo(-6, 12); g.closePath(); g.fill(); bulat(g, 0, 28, 9); }],
};
export const PENANDA = Object.keys(SIMBOL); const CINCIN = PENANDA.length, KILAU = CINCIN + 1, BARIS = Math.ceil((KILAU + 1) / KOLOM);
// the picture, also for a map or a button: gambarSimbol(g, kind, size) draws one tile with its middle at 0, 0
export function gambarSimbol(g, jenis, sisi = 100, ekor = true) {
  const [warna, lukis] = SIMBOL[jenis]; g.save(); g.scale(sisi / 128, sisi / 128); g.lineJoin = g.lineCap = 'round'; if (ekor) { g.beginPath(); g.moveTo(-13, 42); g.lineTo(13, 42); g.lineTo(0, 62); g.closePath(); g.fillStyle = KREM; g.fill(); } g.fillStyle = KREM; kotak(g, -52, -61, 104, 108, 24); g.fillStyle = warna; kotak(g, -46, -55, 92, 96, 19); if (ekor) { g.beginPath(); g.moveTo(-9, 40); g.lineTo(9, 40); g.lineTo(0, 54); g.closePath(); g.fill(); }
  g.translate(0, -7); g.fillStyle = g.strokeStyle = KREM; lukis(g, warna); g.restore();
}
function lembar() {
  const c = Object.assign(document.createElement('canvas'), { width: PETAK * KOLOM, height: PETAK * BARIS }), g = c.getContext('2d'), di = (i, f) => { g.save(); g.translate(((i % KOLOM) + 0.5) * PETAK, (Math.floor(i / KOLOM) + 0.5) * PETAK); f(); g.restore(); }; PENANDA.forEach((k, i) => di(i, () => gambarSimbol(g, k, PETAK - 2)));
  di(CINCIN, () => { const q = g.createRadialGradient(0, 0, 14, 0, 0, 60); for (const [s, a] of [[0, 0.1], [0.5, 0.16], [0.68, 0.85], [0.8, 0.9], [1, 0]]) q.addColorStop(s, `rgba(255,232,178,${a})`); g.fillStyle = q; g.fillRect(-64, -64, 128, 128); }); // ring on the ground
  di(KILAU, () => { g.fillStyle = 'rgba(255,241,206,1)'; g.beginPath(); for (let i = 0; i < 8; i++) { const a = (i * Math.PI) / 4, r = i % 2 ? 9 : 56; g.lineTo(Math.sin(a) * r, -Math.cos(a) * r); } g.closePath(); g.shadowColor = 'rgba(255,225,160,.9)'; g.shadowBlur = 12; g.fill(); }); // star of light
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2; return t;
}
// a = place, number of the symbol; b = height of the tile near the camera (m), phase of the bob, kind of movement (0 mark, 1 flat on the ground, 2 star)
const VERT = `attribute vec4 a, b; uniform float uT; varying vec2 vU; varying float vA; void main(){ vec2 p=position.xy; float k=b.z, D=distance(cameraPosition,a.xyz), f=clamp(D/9.,1.,7.); vA=1.-smoothstep(130.,170.,D); vec4 m;
  if(k>.5&&k<1.5){ float q=fract(uT*.55+b.y); vA*=1.-q*q*.85; float s=b.x*(.55+.45*q)*mix(1.,f,.7); m=viewMatrix*vec4(a.xyz+vec3(-p.x*s,.03+D*.0012,p.y*s),1.); m.xyz*=1.-.04/max(D,1.); }
  else if(k>1.5){ float q=.5+.5*sin(uT*2.6+b.y*6.3); vA*=.6+.4*q; float j=clamp((D-6.)/24.,0.,1.); m=viewMatrix*vec4(a.xyz+vec3(0.,j*.7,0.),1.); float s=b.x*(.75+.25*q)*f*(1.+j*1.4); /* far off it is larger and stands above the grass */ m.xy+=p*s*.5; }
  else { float s=b.x*f; m=viewMatrix*vec4(a.xyz+vec3(0.,s*.05*(1.+sin(uT*2.2+b.y*6.3)),0.),1.); m.xy+=vec2(p.x,p.y+1.)*s*.5; }
  vU=(vec2(mod(a.w,${KOLOM}.),floor(a.w/${KOLOM}.))+vec2(p.x,-p.y)*.5+.5)/vec2(${KOLOM}.,${BARIS}.); gl_Position=projectionMatrix*m; }`;
const FRAG = 'uniform sampler2D map; varying vec2 vU; varying float vA; void main(){ vec4 c=texture2D(map,vec2(vU.x,1.-vU.y)); c.a*=vA; if(c.a<.02) discard; gl_FragColor=c;\n#include <colorspace_fragment>\n}';

// ---------- lost things ---------- y = 0 is the ground, a little larger than life so that they are found
const V = (a, b, c) => new THREE.Vector3(a, b, c), balok = (w, h, l, x, y, z) => new THREE.BoxGeometry(w, h, l).translate(x, y, z), putarX = (g, a) => g.rotateX(a), HITAM = '#1c1e20', LOGAM = '#a7a59c';
const BARANG = {
  dompet() { // a folding wallet, half open, notes looking out
    const L = [], sisi = (w) => shell(w, 0.15, 0, 0.016, 0.018, 0, 0.005), kulit = '#64493a'; L.push(warnai(sisi(0.2), kulit, 0.5)); L.push(warnai(sisi(0.2).translate(0, 0, 0.075).rotateX(-0.62).translate(0, 0.014, -0.085), '#715443', 0.5)); L.push(warnai(new THREE.CylinderGeometry(0.0095, 0.0095, 0.192, 10).rotateZ(Math.PI / 2).translate(0, 0.01, -0.078), kulit, 0.5));
    L.push(warnai(balok(0.17, 0.003, 0.11, 0.012, 0.0175, 0.018), '#9a6a6c', 0.9)); L.push(warnai(balok(0.168, 0.003, 0.11, 0.004, 0.02, 0.026), '#6f8a92', 0.9)); for (const [x, c] of [[-0.05, '#c8c2b0'], [0.045, '#55707c']]) L.push(warnai(balok(0.075, 0.003, 0.05, x, 0.019, 0.045).translate(0, 0, 0.045).rotateX(-0.62).translate(0, 0.016, -0.085), c, 0.4)); L.push(warnai(balok(0.03, 0.005, 0.04, 0, 0.017, 0.066), HITAM, 0.5)); return L; },
  tas() { // a small shoulder bag with a flap, its strap lying beside it
    const L = [], b = soft(0.36, 0.27, 0.13, 0.04, (q) => { q.z *= 1.08 - 0.3 * (q.y / 0.27); }), kain = '#5d6453'; L.push(warnai(b.g, kain, 0.9, 0, 0.25)); { L.push(warnai(shell(0.345, 0.022, 0, 0.17, 0.009, 0, 0.006).rotateX(-0.09).translate(0, 0.098, 0.062), '#4f5647', 0.9)); } L.push(warnai(shell(0.345, 0.135, 0, 0.026, 0.02, 0, 0.008).translate(0, 0.248, 0.005), '#4f5647', 0.9));
    for (const s of [-1, 1]) L.push(warnai(balok(0.026, 0.13, 0.006, s * 0.09, 0.15, 0.083), '#7c5a3c', 0.6), warnai(balok(0.034, 0.03, 0.01, s * 0.09, 0.09, 0.083), LOGAM, 0.35, 0.7)); const P = [[-0.18, 0.2, 0], [-0.215, 0.1, 0.01], [-0.24, 0.012, 0.06], [-0.2, 0.008, 0.2], [-0.05, 0.008, 0.28], [0.14, 0.008, 0.24], [0.25, 0.01, 0.1], [0.22, 0.1, 0.01], [0.18, 0.2, 0]]; L.push(warnai(tabung(P, 0.01, 50, 5), '#7c5a3c', 0.7)); return L; },
  topi() { // a cap with a curved brim
    const L = [], k = new THREE.SphereGeometry(0.115, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 1.08, 1.12), p = k.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getX(i), p.getZ(i)), r = 1 - 0.012 * Math.abs(Math.cos(a * 3)) ** 8; p.setX(i, p.getX(i) * r); p.setZ(i, p.getZ(i) * r); } k.computeVertexNormals(); L.push(warnai(k, '#4a5866', 0.9, 0, 0.15));
    const S = [], I = [], n = 16, m = 4; for (const t of [0, -0.005]) for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const a = ((i / n) * 2 - 1) * 1.18, r = j / m, x0 = Math.sin(a) * 0.114, z0 = Math.cos(a) * 0.127, u = Math.cos(a / 1.18 * Math.PI / 2) ** 0.55; S.push(x0 * (1 + 0.06 * r * u), 0.012 + t - 3.2 * x0 * x0 * r + 0.012 * r, z0 + 0.105 * r * u); } const q = (n + 1) * (m + 1), id = (i, j, s) => s * q + i * (m + 1) + j; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { I.push(id(i, j, 0), id(i, j + 1, 0), id(i + 1, j, 0), id(i + 1, j, 0), id(i, j + 1, 0), id(i + 1, j + 1, 0)); I.push(id(i, j, 1), id(i + 1, j, 1), id(i, j + 1, 1), id(i + 1, j, 1), id(i + 1, j + 1, 1), id(i, j + 1, 1)); } for (let i = 0; i < n; i++) I.push(id(i, m, 0), id(i, m, 1), id(i + 1, m, 0), id(i + 1, m, 0), id(i, m, 1), id(i + 1, m, 1));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(S, 3)); g.setIndex(I); g.computeVertexNormals(); L.push(warnai(g.translate(0, 0.022, 0), '#a88163', 0.85)); L.push(warnai(new THREE.SphereGeometry(0.011, 10, 6).scale(1, 0.6, 1).translate(0, 0.125, 0), '#a88163', 0.8)); L.push(warnai(new THREE.TorusGeometry(0.116, 0.006, 6, 32).rotateX(Math.PI / 2).scale(1, 1, 1.1).translate(0, 0.006, 0), '#38444f', 0.9)); return L.map((o) => putarX(o, -0.06).translate(0, 0.012, 0)); },
  helm(H) { // the helmet of the people (w_helm.bin), lying on its side; without that file a plain one
    if (!H) return [warnai(new THREE.SphereGeometry(0.15, 24, 16).translate(0, 0.15, 0), '#85625a', 0.35), warnai(new THREE.SphereGeometry(0.153, 24, 10, 0.5, 2.1, 1.1, 0.7).translate(0, 0.15, 0), HITAM, 0.2)];
    const n = H.n, g = new THREE.BufferGeometry(), P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), R = new Float32Array(n * 2), w = new THREE.Color('#85625a'), c = new THREE.Color(); for (let i = 0; i < n * 3; i++) { P[i] = H.p[i]; N[i] = H.nor[i] / 127; } for (let i = 0; i < n; i++) { const k = H.col.subarray(i * 4, i * 4 + 4); c.setRGB(k[0] / 255, k[1] / 255, k[2] / 255); if (k[3] < 128) c.multiply(w); C.set([c.r, c.g, c.b], i * 3); R.set([H.rm[i * 2] / 255, H.rm[i * 2 + 1] / 255], i * 2); }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('uv1', new THREE.BufferAttribute(R, 2)); g.setIndex([...H.ix]); g.translate(0, -1.635, -0.03).rotateZ(1.15).rotateX(0.2); g.computeBoundingBox(); const b = g.boundingBox; g.translate(-(b.min.x + b.max.x) / 2, -b.min.y, -(b.min.z + b.max.z) / 2); return [lay(g, 9)]; },
  kunci() { // a ring with three keys and a tag
    const L = [], di = (g, a, d = 0.05) => g.translate(0, 0, d).rotateY(a), kunci = (a, c, pj) => { const S = []; S.push(new THREE.TorusGeometry(0.024, 0.0075, 6, 18).rotateX(Math.PI / 2).translate(0, 0.008, 0.024)); S.push(balok(0.013, 0.007, pj, 0, 0.008, 0.045 + pj / 2)); for (let i = 0; i < 3; i++) S.push(balok(0.012, 0.006, 0.008, 0.01, 0.008, 0.045 + pj * (0.55 + i * 0.17))); for (const s of S) L.push(warnai(di(s, a), c, 0.32, 0.75)); };
    L.push(warnai(new THREE.TorusGeometry(0.056, 0.005, 6, 30).rotateX(Math.PI / 2).translate(0, 0.008, 0), LOGAM, 0.28, 0.8)); kunci(0.15, '#b9a468', 0.085); kunci(0.75, '#a9aaa6', 0.1); { const k = []; k.push([shell(0.062, 0.075, 0, 0.02, 0.014, 0, 0.005).translate(0, 0, 0.035), HITAM, 0.5]); k.push([balok(0.014, 0.008, 0.07, 0, 0.01, 0.1), LOGAM, 0.3]); for (const [g, c, r] of k) L.push(warnai(di(g, -0.55), c, r)); } /* the key of a motorcycle */
    L.push(warnai(di(shell(0.055, 0.095, 0, 0.012, 0.02, 0, 0.004).translate(0, 0, 0.06), 2.7), '#946658', 0.6)); return L; },
  ponsel() { // a telephone on its back, the screen with a crack
    const L = [], w = 0.1, l = 0.205; L.push(warnai(shell(w, l, 0, 0.013, 0.017, 0, 0.004), '#3d4347', 0.35, 0.4)); L.push(warnai(shell(w - 0.008, l - 0.01, 0.0115, 0.003, 0.014, 0, 0.0012), '#12171b', 0.12)); L.push(warnai(shell(w - 0.018, l - 0.026, 0.0138, 0.0016, 0.009, 0, 0.0006), '#5f8490', 0.15)); for (const [x, z, a, n] of [[0.02, 0.05, 0.9, 0.06], [0.012, 0.02, -0.5, 0.07], [-0.008, 0.045, 2.1, 0.05]]) L.push(warnai(balok(0.0016, 0.001, n, 0, 0, 0).rotateY(a).translate(x, 0.0158, z), '#cfd6d4', 0.6)); for (const z of [-0.05, -0.02]) L.push(warnai(balok(w * 0.6, 0.001, 0.014, 0, 0.0158, z), '#c8d2cf', 0.5)); return L; },
};
export const BENDA = Object.keys(BARANG), ORANG_MAKS = 6;
const SKALA = { dompet: 1.35, tas: 1.15, topi: 1.35, helm: 1.1, kunci: 1.7, ponsel: 1.3 }, GAYA = ['idle', 'text', 'breathe', 'idle', 'text', 'breathe'];

export class Rupa {
  constructor(scene, people) {
    this.scene = scene; this.people = people; this.isi = []; this.orang = new Set(); this.geo = {}; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const k of ['a', 'b']) g.setAttribute(k, (this[k] = new THREE.InstancedBufferAttribute(new Float32Array(MAKS * 4), 4))); g.instanceCount = 0;
    const u = { map: { value: lembar() }, uT: { value: 0 } }; this.tanda = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor })); /* the alpha of the picture is its brightness (pasca.js) and stays */
    Object.assign(this.tanda, { frustumCulled: false, renderOrder: 6, visible: false }); this.tanda.onBeforeRender = () => { u.uT.value = (performance.now() / 1000) % 3600; }; scene.add(this.tanda); // in the scene from the start, so its shader is made behind the loading screen
  }
  get bahan() { return (this.bahan1 ||= bahanRupa('barang')); }
  contoh() { return contoh(this.bahan); } // to make its shader ahead of time
  tulis() { const n = (this.tanda.geometry.instanceCount = Math.min(MAKS, this.isi.length)); this.tanda.visible = n > 0; this.isi.slice(0, n).forEach((o, i) => { this.a.setXYZW(i, o.x, o.y, o.z, o.no); this.b.setXYZW(i, o.besar, o.fase, o.gerak, 0); }); this.a.needsUpdate = this.b.needsUpdate = true; }
  pasang(no, x, y, z, besar, gerak) { const o = { no, x, y, z, besar, gerak, fase: (this.urut = ((this.urut || 0) + 0.37) % 1) }, r = this; this.isi.push(o); this.tulis(); return { lepas() { const i = r.isi.indexOf(o); if (i >= 0) { r.isi.splice(i, 1); r.tulis(); } }, pindah(a, b, c) { o.x = a; o.y = b; o.z = c; r.tulis(); } }; }
  // a mark; y: the height of its tip (orangDi() gives `atas` for one above a head)
  penanda(jenis, x, y, z) { const i = PENANDA.indexOf(jenis); return i < 0 ? null : this.pasang(i, x, y, z, jenis === 'tujuan' || jenis === 'seru' ? 0.92 : 0.76, 0); }
  // a standing person, facing yaw (0 = +z); siapa: a whole number that picks who. null when ORANG_MAKS stand there already. y: another height than the ground's
  orangDi(x, z, yaw, siapa = 0, y = groundAt(x, z)) {
    if (this.orang.size >= ORANG_MAKS) return null; const p = this.people, n = Math.abs(Math.floor(siapa)) || 0, o = { x, y, z, yaw, kind: n % 6, clip: GAYA[(n * 5 + Math.floor(n / 6)) % 6], f: (n * 37) % 90, rate: 0.95 + (n % 4) * 0.04, tugas: true }; p.list.push(o); this.orang.add(o); const r = this;
    return { o, atas: y + 1.94, lepas() { r.orang.delete(o); const i = p.list.indexOf(o); if (i >= 0) p.list.splice(i, 1); }, hadap(a) { o.yaw = a; }, gaya(c) { if (p.clips?.[c]) o.clip = c; }, pindah(a, b, c = o.yaw) { o.x = a; o.z = b; o.yaw = c; o.y = groundAt(a, b); } };
  }
  // a lost thing on the ground with a ring and a star of light round it
  barang(jenis, x, z, yaw = (x * 7.3 + z * 3.1) % 6.28) {
    if (!Object.hasOwn(BARANG, jenis)) return null; const y = groundAt(x, z), g = (this.geo[jenis] ||= gabung(BARANG[jenis](this.people.helm)).scale(...Array(3).fill(SKALA[jenis]))), m = new THREE.Mesh(g, this.bahan), d = 0.25, n = V(groundAt(x - d, z) - groundAt(x + d, z), 2 * d, groundAt(x, z - d) - groundAt(x, z + d)).normalize(); m.quaternion.setFromUnitVectors(V(0, 1, 0), n).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw)); m.position.set(x, y + 0.012, z); m.receiveShadow = true; this.scene.add(m);
    const c = this.pasang(CINCIN, x, y, z, 0.62, 1), k = this.pasang(KILAU, x, y + 0.42, z, 0.24, 2), s = this.scene; return { mesh: m, x, y, z, lepas() { c.lepas(); k.lepas(); s.remove(m); } };
  }
}

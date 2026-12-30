// Colour and modifications of the player's motorcycle, chosen per bike in the bike selection (pilih.js) and kept in the option `modif`.
// Colour: the painted panels are marked in the models (tools/cat_motor.py); catMaterial in main.js draws them in the chosen colour. `asli` keeps the bike's own livery.
// Modifications are built in code and measured on each bike: a windshield on two rods, hand guards, two extra lamps and a tank bag (on a Vespa, which has no tank, a folding rack with a bag on the leg shield). They stay off on the circuits. The racing exhaust is one shape too, placed by hand on each bike (DUDUK); it stays on everywhere.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { soft, cord, fabric } from './tas.js';
// [name, colour]; the first one is the bike as its model comes
export const WARNA = { asli: ['Asli', null], hitam: ['Hitam', '#0d0e10'], putih: ['Putih', '#eef0ee'], perak: ['Perak', '#9aa1a6'], merah: ['Merah', '#b5120f'], oranye: ['Oranye', '#e8590c'], kuning: ['Kuning', '#f0b400'], hijau: ['Hijau', '#1d7a3a'], army: ['Hijau army', '#4b5a34'], biru: ['Biru', '#1446a8'], ungu: ['Ungu', '#5b2a8c'] };
export const LAPIS = { kilap: ['Kilap', 0.26, 0.45], doff: ['Doff', 0.74, 0.08] }; // finish of the paint: name, roughness, metalness
export const KACA = { tanpa: ['Tanpa'], bening: ['Bening'], gelap: ['Gelap'] }; // windshield
export const { asli: _asli, ...GUARD } = WARNA; // colours of the hand guards
export const KNALPOT = { standar: ['Standar'], racing: ['Racing'] }; // exhaust: the bike's own, or a slip-on built in code that takes the place of its silencer; sound.js makes the engine louder and rawer with it
export const DASAR = { warna: 'asli', lapis: 'kilap', kaca: 'tanpa', guard: 0, warnaGuard: 'hitam', tembak: 0, tank: 0, knalpot: 'standar' };
export const VESPA = ['ss180', 'sprint'];
// The racing exhaust on each bike, in the bike's space (+z forward, +x left, so the exhaust side is negative; metres). A bike without a row does not offer it.
// potong: what is left out of the bike's own mesh: [x, y, z of a point on it, limit]: of the connected part nearest to that point go the triangles that lie wholly behind z = limit (never one that turns with a wheel)
// pipa: the link pipe, from inside the header to the can, and its radius last; klem: [radius, length] of the clamp over the joint; kan: [axis from x, y, z, to x, y, z, radius] of cone, can and end cap; gantung: where the strap is bolted to the bike, and how far along the can the strap sits (0..1)
const DUDUK = {
  cub: { potong: [[-0.126, 0.15, -0.774, -0.12]], pipa: [[-0.107, 0.165, -0.1], [-0.11, 0.169, -0.17], 0.013], klem: [0.0155], kan: [-0.114, 0.178, -0.26, -0.122, 0.196, -0.67, 0.033], gantung: [-0.103, 0.25, -0.44] },
  revo: { potong: [[-0.209, 0.29, -0.777, -0.3], [-0.204, 0.251, -0.642, -0.3], [-0.201, 0.281, -0.801, -0.3]], pipa: [[-0.143, 0.21, -0.35], 0.0165], klem: [0.0205], kan: [-0.158, 0.223, -0.42, -0.18, 0.335, -0.79, 0.043], gantung: [-0.101, 0.336, -0.571] },
  mxking: { potong: [[-0.225, 0.512, -0.755, -0.08], [-0.239, 0.502, -0.79, -0.08]], pipa: [[-0.13, 0.233, -0.07], [-0.145, 0.245, -0.18], 0.0165], klem: [0.0195], kan: [-0.173, 0.28, -0.3, -0.2, 0.47, -0.76, 0.047], gantung: [-0.107, 0.395, -0.506] },
  ybr: { potong: [[-0.192, 0.382, -0.752, -0.13], [-0.228, 0.255, -0.455, -0.13]], pipa: [[-0.1, 0.216, -0.14], [-0.128, 0.23, -0.26], 0.018], klem: [0.0215], kan: [-0.155, 0.258, -0.37, -0.178, 0.37, -0.78, 0.046], gantung: [-0.095, 0.384, -0.448] },
  pulsar: { potong: [[-0.2, 0.544, -0.698, -0.18], [-0.195, 0.561, -0.664, 0], [-0.171, 0.314, -0.272, 0], [-0.199, 0.512, -0.599, 0], [-0.187, 0.348, -0.401, 0]], pipa: [[-0.115, 0.262, -0.175], 0.0175], klem: [0.0215], kan: [-0.146, 0.3, -0.29, -0.187, 0.53, -0.7, 0.05], gantung: [-0.114, 0.468, -0.41] },
  cb125: { potong: [[-0.122, 0.182, -0.809, -0.12]], pipa: [[-0.114, 0.2, -0.11], 0.0135], klem: [0.0165], kan: [-0.115, 0.203, -0.22, -0.124, 0.232, -0.7, 0.042], gantung: [-0.093, 0.308, -0.501] },
  rxk: { potong: [[-0.115, 0.24, -0.328, -0.325]], pipa: [[-0.116, 0.252, -0.325], 0.0105], klem: [0.0135, 0.022], kan: [-0.129, 0.285, -0.385, -0.137, 0.475, -0.7, 0.031], gantung: [-0.09, 0.382, -0.448] },
  bros: { potong: [[-0.135, 0.732, -0.762, -0.36], [-0.176, 0.757, -0.703, -0.36], [-0.16, 0.766, -0.808, -0.36]], pipa: [[-0.083, 0.545, -0.34], [-0.084, 0.597, -0.41], 0.019], klem: [0.023], kan: [-0.094, 0.676, -0.51, -0.145, 0.81, -0.87, 0.045], gantung: [-0.083, 0.799, -0.655] },
  mt: { potong: [[-0.041, 0.155, -0.292, -0.29]], pipa: [[-0.13, 0.235, -0.27], 0.026], klem: [0.03], kan: [-0.155, 0.29, -0.36, -0.215, 0.48, -0.68, 0.054], gantung: [-0.119, 0.458, -0.372] },
  cb: { potong: [[-0.129, 0.184, -0.351, -0.07], [-0.063, 0.167, -0.33, 0]], pipa: [[-0.012, 0.226, -0.08], [-0.03, 0.226, -0.19], [-0.122, 0.25, -0.335], 0.024], klem: [0.028], kan: [-0.162, 0.285, -0.41, -0.22, 0.47, -0.74, 0.051], gantung: [-0.097, 0.439, -0.4] },
  naked: { potong: [[-0.18, 0.264, -0.431, -0.2], [-0.192, 0.285, -0.422, -0.2], [-0.178, 0.265, -0.429, -0.2], [-0.079, 0.293, -0.388, -0.2], [-0.194, 0.297, -0.419, -0.2]], pipa: [[-0.075, 0.23, -0.24], 0.027], klem: [0.032], kan: [-0.16, 0.29, -0.37, -0.227, 0.47, -0.7, 0.052], gantung: [-0.122, 0.415, -0.407] },
  r15: { potong: [[-0.287, 0.421, -0.622, -0.17], [-0.265, 0.485, -0.665, 0], [-0.302, 0.414, -0.613, 0], [-0.266, 0.308, -0.353, 0], [-0.22, 0.385, -0.664, 0], [-0.204, 0.456, -0.643, 0], [-0.241, 0.389, -0.422, 0], [-0.257, 0.454, -0.573, 0], [-0.139, 0.218, -0.163, 0], [-0.291, 0.422, -0.638, 0]], pipa: [[-0.11, 0.19, -0.16], 0.017], klem: [0.021], kan: [-0.155, 0.286, -0.335, -0.235, 0.475, -0.69, 0.047], gantung: [-0.12, 0.424, -0.429] },
  r3: { potong: [[-0.218, 0.39, -0.592, -0.22], [-0.246, 0.326, -0.377, 0], [-0.259, 0.359, -0.392, 0]], pipa: [[-0.125, 0.256, -0.21], 0.018], klem: [0.022], kan: [-0.166, 0.3, -0.33, -0.231, 0.49, -0.67, 0.049], gantung: [-0.157, 0.493, -0.443] },
  nmax: { potong: [[-0.214, 0.408, -0.749, -0.34]], pipa: [[-0.167, 0.151, -0.32], 0.0125], klem: [0.0155], kan: [-0.167, 0.205, -0.45, -0.19, 0.415, -0.83, 0.048], gantung: [-0.106, 0.325, -0.56] },
  pcx: { potong: [[-0.22, 0.399, -0.788, -0.33], [-0.232, 0.39, -0.803, -0.33], [-0.2, 0.434, -0.797, -0.33], [-0.159, 0.234, -0.625, -0.33], [-0.144, 0.441, -0.816, -0.33], [-0.229, 0.391, -0.768, -0.33], [-0.224, 0.278, -0.55, -0.33], [-0.192, 0.44, -0.823, -0.33], [-0.172, 0.353, -0.854, -0.33]], pipa: [[-0.168, 0.145, -0.31], 0.014], klem: [0.0175], kan: [-0.166, 0.205, -0.43, -0.186, 0.41, -0.82, 0.047], gantung: [-0.099, 0.293, -0.567] },
  skywave: { potong: [[-0.284, 0.369, -1.008, -0.35], [-0.289, 0.31, -0.762, -0.35]], pipa: [[-0.223, 0.197, -0.345], 0.0185], klem: [0.0225], kan: [-0.21, 0.255, -0.46, -0.215, 0.405, -0.95, 0.058], gantung: [-0.086, 0.35, -0.597] },
  vino: { potong: [[-0.19, 0.254, -0.769, -0.34], [-0.161, 0.242, -0.77, -0.34]], pipa: [[-0.129, 0.134, -0.33], 0.0115], klem: [0.0145], kan: [-0.135, 0.165, -0.42, -0.148, 0.28, -0.76, 0.042], gantung: [-0.076, 0.279, -0.523] },
  ss180: { potong: [], pipa: [[-0.121, 0.198, -0.36], [-0.165, 0.198, -0.405], [-0.201, 0.203, -0.44], [-0.222, 0.215, -0.51], [-0.219, 0.217, -0.62], 0.0115], klem: [0.0165, 0.02], kan: [-0.205, 0.218, -0.7, -0.16, 0.237, -0.96, 0.034], gantung: [-0.128, 0.261, -0.688] },
  sprint: { potong: [], pipa: [[-0.088, 0.243, -0.4], 0.016], klem: [0.0235], kan: [-0.138, 0.22, -0.48, -0.158, 0.238, -0.83, 0.039], gantung: [-0.15, 0.357, -0.707] },
};
// which modifications fit bike k (jenis: its kind, see siluet.js): { kaca, guard, tembak, tank }, and which luggage (one choice for all bikes, so a bike that cannot carry it goes without): { boks: a hard top box, samping: cases or bags at the sides }. The engine cowls of a Vespa are in the way of side cases, the spare wheel of the Sprint in that of a box. The sport bikes have a screen and their grips behind the fairing, the maxi scooters a large screen of their own; a tank bag needs a tank.
export function cocok(k, jenis) { const tangki = ['harian', 'klasik', 'naked', 'fairing', 'trail'].includes(jenis); return { kaca: jenis !== 'fairing' && jenis !== 'maxi', guard: jenis !== 'fairing', tembak: true, tank: tangki || VESPA.includes(k), boks: k !== 'sprint', samping: !VESPA.includes(k), knalpot: Object.hasOwn(DUDUK, k) }; }
// a stored choice made whole and valid for bike k
export function utuh(o, k, jenis) { const m = { ...DASAR, ...(o && typeof o === 'object' ? o : {}) }, c = cocok(k, jenis); if (!WARNA[m.warna]) m.warna = 'asli'; if (!LAPIS[m.lapis]) m.lapis = 'kilap'; if (!KACA[m.kaca] || !c.kaca) m.kaca = 'tanpa'; if (!Object.hasOwn(GUARD, m.warnaGuard)) m.warnaGuard = 'hitam'; for (const q of ['guard', 'tembak', 'tank']) m[q] = m[q] && c[q] ? 1 : 0; if (!Object.hasOwn(KNALPOT, m.knalpot) || !c.knalpot) m.knalpot = 'standar'; return { warna: m.warna, lapis: m.lapis, kaca: m.kaca, guard: m.guard, warnaGuard: m.warnaGuard, tembak: m.tembak, tank: m.tank, knalpot: m.knalpot }; }
// colour and finish as one short word for the look that online riders send each other, and back
export const kataCat = (m) => (m.warna === 'asli' ? 'asli' : m.warna + (m.lapis === 'doff' ? '.d' : '')), bacaCat = (s) => { const [w, d] = String(s || '').split('.'); return { warna: WARNA[w] ? w : 'asli', lapis: d === 'd' ? 'doff' : 'kilap' }; };

// ---------- materials: shared by all bikes. Every corner carries its own colour, roughness and metalness, so that all solid parts of a bike are drawn in one go ----------
const perCorner = (m, key) => { m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 rm; varying vec2 vRm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRm=rm;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRm;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vRm.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vRm.y;'); }; m.customProgramCacheKey = () => key; return m; };
const padat = perCorner(new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'modif-padat'), kain = perCorner(new THREE.MeshStandardMaterial({ vertexColors: true, bumpMap: fabric.bumpMap, bumpScale: 1.1 }), 'modif-kain');
// The see-through sheet: what it reflects is added in full whatever its opacity, it closes up a little at a flat angle and at the rim (attribute `tepi`). Drawn once, not front and back apart, and it writes no depth.
const lembar = (color, opacity, rim) => { const m = new THREE.MeshStandardMaterial({ color, roughness: 0.07, metalness: 0, transparent: true, opacity, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, envMapIntensity: 1.1 }), u = { uTepi: { value: rim } };
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float tepi; varying float vTepi;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvTepi=tepi;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vTepi; uniform float uTepi;').replace('#include <opaque_fragment>', 'float kf=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.), ka=clamp(diffuseColor.a+uTepi*vTepi+.3*kf,0.,.96), ks=max(totalSpecular.r,max(totalSpecular.g,totalSpecular.b));\n#ifdef TONE_MAPPING\nks*=toneMappingExposure;\n#endif\nfloat kb=clamp(ka+(1.-ka)*min(ks,1.),.001,1.); outgoingLight=(totalDiffuse*ka+totalSpecular)/kb; diffuseColor.a=kb;\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'modif-kaca'; return m; };
const kacaMat = { bening: lembar(0xe4edf1, 0.13, 0.75), gelap: lembar(0x14171a, 0.6, 0.3) };
const HITAM = [0x0d0e10, 0.55, 0.1], PLASTIK = [0x17191c, 0.62, 0], BESI = [0xc9ced2, 0.2, 1], ARANG = [0x1d2023, 0.4, 0.7]; // colour, roughness, metalness

// The shield of the hand guards has its colour in uniforms: a corner with a metalness of -1, -2 or -3 takes colour, roughness and metalness of the upper face, the lower face or the edge from there. So a colour needs no shape, material or draw call of its own.
const PERISAI = [[0xffffff, 0.5, -1], [0xffffff, 0.5, -2], [0xffffff, 0.5, -3]], uGuard = { uGuardW: { value: [0, 1, 2].map(() => new THREE.Color()) }, uGuardRM: { value: [0, 1, 2].map(() => new THREE.Vector2()) } };
{ const dasar = padat.onBeforeCompile; padat.onBeforeCompile = (s) => { dasar(s); Object.assign(s.uniforms, uGuard); s.vertexShader = s.vertexShader.replace('varying vec2 vRm;', 'varying vec2 vRm; uniform vec3 uGuardW[3]; uniform vec2 uGuardRM[3];').replace('vRm=rm;', 'vRm=rm; if(rm.y<-.5){ int gi=int(-rm.y-.5); vColor.rgb=uGuardW[gi]; vRm=uGuardRM[gi]; }'); }; }
function warnaPerisai(w) { const c = GUARD[w][1], T = w === 'hitam' ? [PLASTIK, HITAM, ARANG] : [[c, 0.4, 0], [c, 0.46, 0, 0.88], [c, 0.4, 0, 0.7]]; T.forEach(([k, r, m, t = 1], i) => { uGuard.uGuardW.value[i].set(k).multiplyScalar(t); uGuard.uGuardRM.value[i].set(r, m); }); } // black keeps its three tones

// ---------- building blocks ----------
const V = (x, y, z) => new THREE.Vector3(x, y, z), jepit = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp;
const cat = (g, [c, r, m]) => { const n = g.attributes.position.count, C = new THREE.Color(c), a = new Float32Array(n * 3), b = new Float32Array(n * 2); for (let i = 0; i < n; i++) { C.toArray(a, i * 3); b[i * 2] = r; b[i * 2 + 1] = m; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.setAttribute('rm', new THREE.BufferAttribute(b, 2)); return g; };
const polos = (g) => { g.deleteAttribute('uv'); return g; }, satu = (L) => mergeGeometries(L.map((g) => (g.index ? g : (g.setIndex([...Array(g.attributes.position.count).keys()]), g))));
const pipa = (P, r, m, seg = 10, n = 7) => cat(polos(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, false, 'catmullrom', 0.25), seg, r, n)), m), balok = (w, h, l, m) => cat(polos(new THREE.BoxGeometry(w, h, l)), m), silinder = (r, l, m, n = 12) => cat(polos(new THREE.CylinderGeometry(r, r, l, n)), m);
const arah = (g, d) => g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.clone().normalize())); // turns a part that stands along y
const cermin = (g) => { const o = g.clone(), p = o.attributes.position, n = o.attributes.normal, I = o.index.array; for (let i = 0; i < p.count; i++) { p.setX(i, -p.getX(i)); n.setX(i, -n.getX(i)); } for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; } return o; }, kembar = (L) => { const g = satu(L); return satu([g, cermin(g)]); }; // the right side is the mirror image of the left
function kulit(R) { // a skin over rings of points of equal number, closed at both ends
  const n = R[0].length, P = R.flat(), I = []; for (let j = 0; j + 1 < R.length; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + ((i + 1) % n); I.push(a, b, a + n, b, b + n, a + n); } for (const [j, f] of [[0, 1], [R.length - 1, 0]]) for (let i = 1; i + 1 < n; i++) { const a = j * n; f ? I.push(a, a + i + 1, a + i) : I.push(a, a + i, a + i + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P.flatMap((q) => [q.x, q.y, q.z]), 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}

// ---------- measuring: the bike and its rider as maps of 1 cm, one from the front (z over x and y) and one from above (y over x and z); a few ms per bike, once ----------
const Q = 0.01, X0 = -0.6, NX = 120, NV = 300; // the second direction runs from -1 to 2 m
function peta(P, I, up, lim = 9) { // up: true from above, false from the front; lim: what lies higher than this (y) does not count
  const M = new Float32Array(NX * NV).fill(-99), put = (x, v, c) => { const i = Math.floor((x - X0) / Q), j = Math.floor((v + 1) / Q); if (i >= 0 && j >= 0 && i < NX && j < NV && c > M[j * NX + i]) M[j * NX + i] = c; }, b = up ? 2 : 1, c = up ? 1 : 2;
  for (let t = 0; t < I.length; t += 3) { const A = I[t] * 3, B = I[t + 1] * 3, C = I[t + 2] * 3; if (Math.min(P[A + 1], P[B + 1], P[C + 1]) > lim) continue; const n = Math.min(60, 1 + Math.ceil(Math.max(Math.hypot(P[A] - P[B], P[A + b] - P[B + b]), Math.hypot(P[A] - P[C], P[A + b] - P[C + b]), Math.hypot(P[C] - P[B], P[C + b] - P[B + b])) / (Q * 0.8)));
    for (let i = 0; i <= n; i++) for (let j = 0; i + j <= n; j++) { const u = i / n, v = j / n, w = 1 - u - v; if (P[A + 1] * w + P[B + 1] * u + P[C + 1] * v > lim) continue; put(P[A] * w + P[B] * u + P[C] * v, P[A + b] * w + P[B + b] * u + P[C + b] * v, P[A + c] * w + P[B + c] * u + P[C + c] * v); } }
  const at = (x, v) => { const i = Math.floor((x - X0) / Q), j = Math.floor((v + 1) / Q), q = i >= 0 && j >= 0 && i < NX && j < NV ? M[j * NX + i] : -99; return q < -90 ? null : q; };
  return Object.assign(at, { near: (x, v, r = 1) => { let m = null; for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) { const q = at(x + i * Q, v + j * Q); if (q != null && (m == null || q > m)) m = q; } return m; } });
}
const larik = (g, S = []) => { const p = g.attributes.position, n = p.count, o = new Float32Array(n * 3), M = g.morphAttributes.position || []; for (let i = 0; i < n; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); for (const j of S) if (M[j]) { x += M[j].getX(i); y += M[j].getY(i); z += M[j].getZ(i); } o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z; } return o; }; // corners of a model, with some of its shapes fully on
const ukuran = {}; function ukur(k, u) {
  if (ukuran[k]) return ukuran[k]; const B = larik(u.bike), I = u.bike.index.array, r = larik(u.rider), n = r.length; let top = -9, hz = -9; for (let i = 1; i < n; i += 3) top = Math.max(top, r[i]);
  const lengan = (i) => Math.abs(r[i]) > 0.15 && r[i + 1] > 0.8 && r[i + 1] <= top - 0.24; for (let i = 0; i < n; i += 3) if (lengan(i)) hz = Math.max(hz, r[i + 2]); // as in kokpit.js: the hands are the foremost part of the arms
  const h = { x0: 9, x1: 0, y0: 9, y1: 0, z1: hz }; for (let i = 0; i < n; i += 3) if (lengan(i) && r[i + 2] > hz - 0.06) { const x = Math.abs(r[i]); h.x0 = Math.min(h.x0, x); h.x1 = Math.max(h.x1, x); h.y0 = Math.min(h.y0, r[i + 1]); h.y1 = Math.max(h.y1, r[i + 1]); } h.y = (h.y0 + h.y1) / 2; h.z = hz - 0.045; // the grip runs through the middle of the hand
  h.end = h.x1; h.tuas = hz; for (let i = 0; i < B.length; i += 3) { const x = Math.abs(B[i]), dy = Math.abs(B[i + 1] - h.y); if (dy < 0.045 && Math.abs(B[i + 2] - h.z) < 0.05 && x < 0.47) h.end = Math.max(h.end, x); if (dy < 0.05 && x > h.x0 + 0.01 && x < h.x1 && B[i + 2] < h.z + 0.16) h.tuas = Math.max(h.tuas, B[i + 2]); } // end of the bar, and how far the levers stand out in front
  const R = u.rider.index.array, pose = [[], [2, 10], [3]].map((S) => larik(u.rider, S)); // sitting, fully crouched with the elbows in, braking
  return (ukuran[k] = { h, depan: peta(B, I, false), atas: peta(B, I, true, h.y + 0.12), tangki: peta(B, I, true, 1.12), orangDepan: pose.map((p) => peta(p, R, false)) });
}

// ---------- corrections on top of what is measured ----------
// kaca: [up, forward, lean in rad] of the sheet; tembak: [x, y] of the lamps where they stand on the bodywork and not on the fork (z is measured there); tank: [forward, length, height]
const KOREKSI = {
  cub: { tembak: [0.16, 0.6] }, vino: { tembak: [0.15, 0.5] }, ola: { tembak: [0.16, 0.5] }, nmax: { tembak: [0.175, 0.55] }, pcx: { tembak: [0.17, 0.55] }, skywave: { tembak: [0.18, 0.5] }, siam: { tembak: [0.14, 0.52], kaca: [0.095, 0] }, kurir: { tembak: [0.205, 0.6] },
  mxking: { tembak: [0.17, 0.56] },
  ss180: { tembak: [0.17, 0.56] }, sprint: { tembak: [0.17, 0.56] },
  r15: { tank: [0, 0.2, 0.072] }, r3: { tank: [0, 0.2, 0.08] }, // a low bag: the chest comes down on it in the crouch
};

// The parts for bike k with the choice m (see DASAR). u: { bike: geometry of the bike, rider: geometry of its rider with all shapes, lens: [x, y, z] of the headlamp, spec: its row of BIKES, jenis: its kind }
// Returns { parts: objects to add to the bike (in the bike's space, +z forward, +x left), lamps: [[x, y, z], ...] places of the extra lamps that shine }. Parts are kept, so a call with the same choice is cheap.
const jadi = {}, kit = {}; export function makeMods(k, m, u) {
  const parts = [], lamps = [], L = [], bikin = (n, f) => (jadi[k + n] ||= f(k, u, ukur(k, u))); let s = null;
  if (m.kaca !== 'tanpa') { s = bikin('kaca', kaca); L.push('kaca'); } if (m.guard) { warnaPerisai(m.warnaGuard); bikin('guard', guard); L.push('guard'); } if (m.tembak) { lamps.push(...bikin('tembak', tembak).lamps); L.push('tembak'); } if (m.knalpot === 'racing') { jadi[k + 'knalpot'] ||= knalpot(k); /* measures nothing */ L.push('knalpot'); }
  const rakD = m.tank && VESPA.includes(k) ? (L.push('rak'), bikin('rak', rak)) : null;
  if (L.length) parts.push((kit[k + L] ||= jala(L.length > 1 ? mergeGeometries(L.map((n) => jadi[k + n].g)) : jadi[k + L[0]].g, padat))); // all solid parts in one mesh
  if (rakD) parts.push((kit[k + 'tank'] ||= jala(rakD.tas, kain))); else if (m.tank) parts.push((kit[k + 'tank'] ||= jala(bikin('tank', tank).g, kain))); if (s) parts.push((kit[k + m.kaca] ||= Object.assign(new THREE.Mesh(s.lembar, kacaMat[m.kaca]), { renderOrder: 2 })));
  return { parts, lamps };
}
const jala = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; };

// ---------- windshield: the universal kind on two rods ----------
const GARIS = [[0, 0.05], [0.045, 0.042], [0.085, 0.012], [0.115, 0], [0.145, 0.02], [0.17, 0.08], [0.182, 0.16], [0.18, 0.235], [0.165, 0.31], [0.13, 0.372], [0.075, 0.4], [0, 0.408]]; // outline of the right half: x, height along the sheet; the arch at the bottom goes over the headlamp
function kaca(k, u, U) {
  const [du, dz, rad = 0.46] = KOREKSI[k]?.kaca || [0, 0], { h } = U, [, , lz] = u.lens, c = Math.cos(rad), t = Math.tan(rad); let yb = 0; for (let z = lz - 0.12; z <= lz; z += 0.01) for (const x of [0, 0.04]) yb = Math.max(yb, U.atas(x, z) || 0); yb = jepit(yb, h.y - 0.03, h.y + 0.08) - 0.035 + du; // the arch ends just above the headlamp or the gauges
  const curve = new THREE.CatmullRomCurve3([...GARIS.map(([x, y]) => V(x, y, 0)), ...GARIS.slice(1, -1).reverse().map(([x, y]) => V(-x, y, 0))], true), out = curve.getPoints(56).slice(0, 56), mid = V(0, 0.21, 0), bend = (x, v) => -1.75 * x * x - 0.35 * (v - 0.2) ** 2; // how it is bent: strongly across, a little along
  const at = (x, v, d = 0) => V(x, yb + v * c + bend(x, v) * Math.sin(rad), z0 - v * Math.sin(rad) + bend(x, v) * c + d); let z0 = 0, need = -9; // a point of the sheet, v metres up along it
  const S = [[0, 0]]; for (const r of [0.35, 0.7, 1]) for (let i = 0; i < 56; i += 2) S.push([out[i].x * r, lerp(0.21, out[i].y, r)]); S[0][1] = 0.21;
  for (const [x, v] of S) { const q = at(x, v); const a = Math.abs(x) < 0.14 ? U.depan.near(x, q.y) : null; if (a != null) need = Math.max(need, a + 0.012 - q.z); for (const o of U.orangDepan) { const b = o.near(x, q.y, 2); if (b != null) need = Math.max(need, b + 0.03 - q.z); } } z0 = Math.max(need, h.z1 + 0.02) + dz; // pushed forward until nothing of the bike or of the crouching rider touches it
  // the sheet: rings from the middle outwards, then the cut edge, 4 mm thick
  const RR = [0, 0.3, 0.6, 0.85, 0.965, 1], P = [], T = [], I = [], n = 56; for (const r of RR) for (let i = 0; i < n; i++) { const q = at(out[i].x * r, lerp(mid.y, out[i].y, r)); P.push(q.x, q.y, q.z); T.push(r === 1 ? 0.55 : 0); } for (let i = 0; i < n; i++) { const q = at(out[i].x * 1.002, out[i].y, -0.0045); P.push(q.x, q.y, q.z); T.push(1); }
  for (let j = 0; j < RR.length; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + ((i + 1) % n); if (j) I.push(a, b, a + n); I.push(b, b + n, a + n); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('tepi', new THREE.Float32BufferAttribute(T, 1)); g.setIndex(I); g.computeVertexNormals(); { const N = g.attributes.normal, a = V(0, 0, 0), b = V(0, 0, 0); for (let i = 0; i < n; i++) a.add(b.fromBufferAttribute(N, n + i)); a.normalize(); for (let i = 0; i < n; i++) N.setXYZ(i, a.x, a.y, a.z); } // the middle is one point
  // rods: from the foot of the mirror (or the bar inside the hand) up and forward to a small plate with two bolts
  const xs = Math.min(0.2, h.x0 - 0.03), foot = V(xs, h.y, h.z); { let best = 9; for (let z = h.z - 0.08; z < h.z + 0.16; z += 0.01) for (const dx of [-0.01, 0, 0.01]) { const y = U.atas(xs + dx, z); if (y != null && y > h.y - 0.07 && y < h.y + 0.1) { const d = Math.abs(z - h.z - 0.03) + Math.abs(y - h.y - 0.02); if (d < best) { best = d; foot.set(xs + dx, y, z); } } } }
  const a = at(0.118, 0.12, -0.012), b = at(0.128, 0.165, -0.012), L = [], tumpu = foot.clone().add(V(0, -0.008, 0)), q = a.clone().lerp(b, 0.5), knee = V(lerp(foot.x, q.x, 0.35), Math.min(foot.y + 0.055, q.y - 0.01), lerp(foot.z, q.z, 0.4));
  L.push(arah(silinder(0.0165, 0.024, ARANG, 14), V(1, 0, 0)).translate(tumpu.x, tumpu.y, tumpu.z), silinder(0.009, 0.03, ARANG, 6).translate(foot.x, foot.y + 0.012, foot.z), pipa([foot.clone().add(V(0, 0.012, 0)), knee, q.clone().add(V(0, 0, -0.012))], 0.0048, BESI, 12));
  const maju = V(0, Math.sin(rad), c); L.push(arah(balok(0.017, a.distanceTo(b) + 0.022, 0.005, BESI), b.clone().sub(a)).translate(q.x, q.y, q.z)); for (const p of [a, b]) L.push(arah(silinder(0.0085, 0.026, ARANG, 10), maju).translate(p.x, p.y, p.z + 0.008), arah(silinder(0.0065, 0.006, BESI, 6), maju).translate(p.x, p.y + 0.009, p.z + 0.024));
  return { g: kembar(L), lembar: g };
}

// ---------- hand guards ----------
function guard(k, u, U) {
  const { h } = U, zl = Math.max(h.z1, h.tuas) + 0.012, y = h.y + 0.006, ujung = h.end + 0.012, xm = (h.x0 + h.x1) / 2;
  const garis = new THREE.CatmullRomCurve3([V(h.x0 - 0.045, 0, zl - 0.006), V(h.x0 + 0.01, 0, zl + 0.012), V(xm + 0.02, 0, zl + 0.014), V(Math.max(h.x1, ujung - 0.02), 0, zl - 0.012), V(ujung + 0.018, 0, h.z + 0.03)]), N = 16, K = garis.getSpacedPoints(N), tepi = (L, t) => { for (let i = 1; i < L.length; i++) if (t <= L[i][0]) { const [a, p] = L[i - 1], [b, q] = L[i]; return lerp(p, q, (t - a) / (b - a)); } return L.at(-1)[1]; };
  const ATAS = [[0, 0.012], [0.12, 0.03], [0.3, 0.047], [0.55, 0.054], [0.8, 0.042], [1, 0.012]], LIPAT = [[0, 0.002], [0.4, 0.016], [1, 0.0]], BAWAH = [[0, -0.014], [0.15, -0.032], [0.45, -0.05], [0.7, -0.046], [0.88, -0.03], [1, -0.012]]; // upper edge, crease and lower edge along the guard
  const pt = (i, y0, o) => { const p = K[i], a = K[Math.max(0, i - 1)], b = K[Math.min(N, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z); return V(p.x - ((b.z - a.z) / l) * o, y + y0, p.z + ((b.x - a.x) / l) * o); }, L = [];
  const pita = (rows, m, i0 = 0, i1 = N) => { const P = [], I = [], w = rows.length; for (let i = i0; i <= i1; i++) for (const f of rows) P.push(...pt(i, ...f(i / N)).toArray()); for (let i = 0; i < i1 - i0; i++) for (let j = 0; j + 1 < w; j++) { const a = i * w + j, b = a + w; I.push(a, a + 1, b, a + 1, b + 1, b); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); L.push(cat(g, m)); }; // a band along the guard with its own shading, so that the creases stay sharp
  const A = (t) => tepi(ATAS, t), C = (t) => tepi(LIPAT, t), B = (t) => tepi(BAWAH, t), e = 0.004, tebal = -0.0045, [ATASAN, BAWAHAN, PINGGIR] = PERISAI;
  pita([(t) => [A(t), -0.011], (t) => [lerp(A(t), C(t), 0.5), 0.0015], (t) => [C(t), 0.009]], ATASAN); pita([(t) => [C(t), 0.009], (t) => [lerp(B(t), C(t), 0.45), 0.005], (t) => [B(t) + e, -0.006]], BAWAHAN); pita([(t) => [B(t) + e, -0.006], (t) => [B(t), -0.0105], (t) => [B(t) + e, -0.0115]], PINGGIR); // upper face, lower face, lower lip
  pita([(t) => [B(t) + e, -0.0115], (t) => [C(t), 0.009 + tebal], (t) => [lerp(A(t), C(t), 0.5), 0.0015 + tebal], (t) => [A(t) - 0.001, -0.011 + tebal]], BAWAHAN); pita([(t) => [A(t) - 0.001, -0.011 + tebal], (t) => [A(t), -0.011]], PINGGIR); // inside and upper edge
  pita([(t) => [C(t) - 0.007, 0.0098], (t) => [C(t) - 0.0135, 0.0092]], [0xa4abb0, 0.4, 0], 3, 13); // a light line along the crease
  const bar = V(h.x0 - 0.02, h.y, h.z), dalam = K[1], luar = K[N]; // carried by a strip from the end of the bar round to a clamp inside the hand
  L.push(pipa([bar, V(h.x0 - 0.034, h.y, lerp(h.z, zl, 0.6)), V(dalam.x + 0.004, y, dalam.z - 0.004)], 0.006, ARANG, 8), arah(silinder(0.017, 0.02, ARANG, 12), V(1, 0, 0)).translate(bar.x, bar.y, bar.z), pipa([V(h.end - 0.004, h.y, h.z), V(ujung + 0.008, h.y, h.z + 0.008), V(luar.x - 0.003, y, luar.z)], 0.007, ARANG, 8), arah(silinder(0.013, 0.016, ARANG, 10), V(1, 0, 0)).translate(ujung, h.y, h.z));
  return { g: kembar(L) };
}

// ---------- lampu tembak: two small LED lamps low at the front ----------
function garpu(U) { // the outer side of the fork legs: [x, y, z of the front], or null. Seen from the front a leg goes forward by 1 to 5 cm on every 5 cm down
  for (const y of [0.68, 0.64, 0.6, 0.56]) for (let x = 0.135; x > 0.05; x -= 0.01) { const a = U.depan(x, y), b = U.depan(x, y - 0.05), c = U.depan(x, y + 0.04); if (a != null && b != null && c != null && a > 0.4 && a < 0.66 && b - a > 0.008 && b - a < 0.05 && a - c > 0.002 && a - c < 0.05) return [x, y, a]; } return null;
}
function tembak(k, u, U) {
  const t = KOREKSI[k]?.tembak, f = t ? null : garpu(U), L = [], X = Math.max(0.172, f ? f[0] + 0.05 : t ? t[0] : 0.17), y = f ? f[1] : t ? t[1] : 0.6; let z;
  if (f) { z = f[2] + 0.045; const rake = V(0, 1, -0.45).normalize(); L.push(arah(silinder(0.031, 0.026, ARANG, 16), rake).translate(f[0] - 0.02, y, f[2] - 0.026), pipa([V(f[0] + 0.004, y, f[2] - 0.02), V(X - 0.02, y - 0.004, z - 0.05), V(X, y - 0.004, z - 0.045)], 0.0065, ARANG, 8)); } // a clamp round the fork leg and a short arm
  else { const s = U.depan.near(X, y) ?? u.lens[2] - 0.1; z = s + 0.07; L.push(balok(0.034, 0.05, 0.008, ARANG).translate(X, y - 0.004, s + 0.002), balok(0.02, 0.012, 0.05, ARANG).translate(X, y - 0.004, s + 0.022)); }
  const putar = (P, m) => { const g = cat(polos(new THREE.LatheGeometry(P.map((q) => new THREE.Vector2(...q)), 18)), m); return g.rotateX(Math.PI / 2).translate(X, y, z); };
  L.push(putar([[0.0005, -0.034], [0.02, -0.034], [0.02, -0.027], [0.027, -0.027], [0.027, -0.022], [0.022, -0.022], [0.022, -0.017], [0.029, -0.017], [0.029, -0.012], [0.024, -0.012], [0.024, -0.007], [0.0315, -0.007], [0.0325, 0.013], [0.0295, 0.0145], [0.028, 0.009]], HITAM), putar([[0.028, 0.009], [0.018, 0.0095], [0.0005, 0.013]], [0xf4f7ff, 0.12, 0]), putar([[0.0285, 0.0105], [0.027, 0.0125], [0.0255, 0.0105]], BESI));
  return { g: kembar(L), lamps: [[X, y, z + 0.018], [-X, y, z + 0.018]] };
}

// ---------- tank bag ----------
function tank(k, u, U) {
  const [dz, l = 0.23, hh = 0.115] = KOREKSI[k]?.tank || [0], T = (x, z) => U.tangki.near(x, z) ?? 0; let zf = 0.36; for (const x of [0, 0.07]) { let puncak = 0; for (let z = 0; z < zf; z += 0.01) { const y = T(x, z); if (z > 0.06 && (y < puncak - 0.045 || (z > 0.22 && y > T(x, z - 0.03) + 0.022))) { zf = z; break; } puncak = Math.max(puncak, y); } } // the tank ends where it drops, or where the steering head rises
  let perut = -9; for (const o of U.orangDepan) for (const x of [-0.05, 0, 0.05]) { const y = T(0, 0.05); for (const d of [0.04, 0.08]) perut = Math.max(perut, o.near(x, y + d, 2) ?? -9); } // the front of the rider's belly
  let zc = zf - l / 2 - 0.02; for (let i = 0; i < 6 && zc - l / 2 - 0.03 > perut && T(0, zc - l / 2 - 0.01) > T(0, zc) - 0.035; i++) zc -= 0.01; zc += dz; // a little back from there while the tank goes on and the belly stays clear
  const w = 0.18, dasar = (x, z) => { let s = 0, n = 0; const y0 = T(0, z); for (const a of [-0.02, 0, 0.02]) for (const b of [-0.02, 0, 0.02]) { s += Math.max(y0 - 0.07, T(x + a, z + b)); n++; } return s / n; }, G = []; for (let i = 0; i <= 12; i++) for (let j = 0; j <= 14; j++) G.push(dasar((i / 12 - 0.5) * 0.3, zc + (j / 14 - 0.5) * (l + 0.06)));
  const lantai = (x, z) => { const a = jepit((x / 0.3 + 0.5) * 12, 0, 11.999), b = jepit(((z - zc) / (l + 0.06) + 0.5) * 14, 0, 13.999), i = Math.floor(a), j = Math.floor(b), p = a - i, q = b - j, f = (m, o) => G[m * 15 + o]; return lerp(lerp(f(i, j), f(i, j + 1), q), lerp(f(i + 1, j), f(i + 1, j + 1), q), p); };
  const duduk = (g, y0 = 0, naik = -0.009) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i) + y0, z = p.getZ(i) + zc, s = jepit(y / hh, 0, 1); p.setXYZ(i, x, y + lerp(lantai(x, z), lantai(x * 0.25, z), s) + naik, z); } p.needsUpdate = true; g.computeVertexNormals(); return g; }; // laid on the tank: the bottom follows it, the top only its slope
  const helai = (w, h, l, uv) => { const g = new THREE.BoxGeometry(w, h, l, 6, 1, 6).translate(0, h / 2, 0), p = g.attributes.position; for (let i = 0; i < p.count; i++) g.attributes.uv.setXY(i, p.getX(i) * uv, p.getZ(i) * uv); return g; }; // a flat piece; uv 0: without the weave
  const b = soft(w, hh, l, 0.042, (q) => { const v = q.z / l + 0.5; q.y *= 0.72 + 0.28 * v; q.x *= 0.9 + 0.1 * v - 0.1 * (q.y / hh); }), KAIN = [0x1b1d20, 0.88, 0], TALI = [0x0c0d0e, 0.7, 0], ABU = [0x9aa0a4, 0.45, 0], L = [cat(duduk(b.g), KAIN)];
  for (const [y, r, m] of [[hh * 0.8, 0.003, ABU], [hh * 0.5, 0.0024, TALI], [hh * 0.16, 0.004, TALI]]) L.push(cat(duduk(cord(b, y, r)), m)); // piping, zip, seam
  L.push(cat(duduk(helai(w * 0.66, 0.008, l * 0.62, 0), hh * 0.86), [0x0b0e11, 0.16, 0])); // pocket for the map or the phone
  for (const s of [-1, 1]) L.push(cat(duduk(helai(0.1, 0.009, l * 0.55, 4.5).translate(s * (w / 2 + 0.005), 0, 0), 0, 0.002), [0x2b2f33, 0.85, 0])); // side flaps with the magnets
  return { g: satu(L) };
}

// ---------- front rack of a Vespa: hangs on the upper edge of the leg shield, a small shelf folds down in front of it and carries a canvas bag ----------
function rak(k, u, U) {
  const Y0 = 0.7, Y1 = 0.92, W = 0.125, tepi = (y) => { let z = -9; for (const x of [0, 0.03, 0.06, 0.09, 0.12, 0.14]) for (const s of [-1, 1]) z = Math.max(z, U.depan.near(s * x, y) ?? -9); return z; }, a = tepi(Y0), b = tepi(Y1 - 0.01); // the shield seen from the front leans back toward the top
  let geser = 0; const zD = (y) => lerp(a, b, (y - Y0) / (Y1 - Y0)) + 0.013 + geser; for (let y = Y0; y < Y1 - 0.01; y += 0.02) geser = Math.max(geser, tepi(y) + 0.013 - zD(y) + geser); // clear of the ridge and the horn
  const L = [], r = 0.0055, z0 = zD(Y0), D = 0.19, rel = (x) => pipa([V(x, Y0 + 0.004, z0 + 0.002), V(x, Y0 + 0.004, z0 + D)], 0.0042, BESI, 1);
  L.push(pipa([V(-W, Y1, zD(Y1)), V(-W, Y0 + 0.02, zD(Y0 + 0.02)), V(-W + 0.02, Y0, z0), V(W - 0.02, Y0, z0), V(W, Y0 + 0.02, zD(Y0 + 0.02)), V(W, Y1, zD(Y1))], r, BESI, 34), pipa([V(-W, 0.81, zD(0.81)), V(W, 0.81, zD(0.81))], 0.0045, BESI, 1)); // frame on the shield
  L.push(pipa([V(-W, Y0 + 0.004, z0), V(-W, Y0 + 0.004, z0 + D - 0.03), V(-W + 0.03, Y0 + 0.004, z0 + D), V(W - 0.03, Y0 + 0.004, z0 + D), V(W, Y0 + 0.004, z0 + D - 0.03), V(W, Y0 + 0.004, z0)], r, BESI, 34), ...[-0.075, -0.025, 0.025, 0.075].map(rel)); // shelf
  for (const s of [-1, 1]) L.push(pipa([V(s * W, 0.83, zD(0.83)), V(s * (W + 0.004), Y0 + 0.008, z0 + D * 0.72)], 0.0035, BESI, 1), pipa([V(s * W * 0.8, Y1 - 0.004, zD(Y1)), V(s * W * 0.8, Y1 + 0.032, zD(Y1) - 0.012), V(s * W * 0.8, Y1 + 0.036, zD(Y1) - 0.045), V(s * W * 0.8, Y1 + 0.012, zD(Y1) - 0.06)], 0.0055, ARANG, 10)); // stays that hold the shelf, and hooks over the edge of the shield
  // the bag: canvas with a flap, two leather straps and a pocket. It leans on the frame
  const w = 0.27, h = 0.175, l = 0.155, dasar = Y0 + 0.012, mx = (y) => -Math.max(0, zD(Y0) - zD(dasar + y)) * 0.8, b0 = soft(w, h, l, 0.04, (q) => { q.x *= 1 - 0.05 * (q.y / h); }), taruh = (g) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i), p.getY(i) + dasar, p.getZ(i) + z0 + l / 2 + 0.012 + mx(p.getY(i))); g.computeVertexNormals(); return g; };
  const KANVAS = [0x4f4128, 0.9, 0], KULIT = [0x2e1a0f, 0.55, 0], KUNING = [0xa8894a, 0.35, 0.7], T = [cat(taruh(b0.g), KANVAS), cat(taruh(cord(b0, h * 0.74, 0.0028)), KULIT), cat(taruh(cord(b0, h * 0.1, 0.0035)), KULIT)], kotak = (bw, bh, bl, x, y, z, m) => { const g = new THREE.BoxGeometry(bw, bh, bl, 1, 1, 1).translate(x, y, z); g.attributes.uv.array.fill(0); T.push(cat(taruh(g), m)); };
  { const p = soft(w * 0.6, 0.085, 0.03, 0.013); T.push(cat(taruh(p.g.translate(0, 0.022, l / 2 + 0.004)), KANVAS)); } for (const s of [-1, 1]) { const x = s * w * 0.3; kotak(0.018, h * 0.62, 0.004, x, h * 0.6, l / 2 + 0.0085, KULIT); kotak(0.018, 0.004, l * 0.8, x, h + 0.003, 0, KULIT); kotak(0.022, 0.016, 0.006, x, h * 0.42, l / 2 + 0.011, KUNING); }
  return { g: satu(L), tas: satu(T) };
}

// ---------- racing exhaust: link pipe, clamp with a spring, cone, steel can in a strap, black end cap cut off at a slant ----------
const BAJA = [0xb4b9bd, 0.3, 1], RANGKA = [0xd3d7da, 0.18, 1], MULUT = [0x1d1f22, 0.36, 0.6], GELAP = [0x020202, 1, 0]; // brushed steel, polished rims, end cap, inside
function knalpot(k) {
  const { pipa: J, klem: [rk, lk = 0.03], kan: [ax, ay, az, bx, by, bz, r], gantung: [gx, gy, gz, t = 0.5] } = DUDUK[k], A = V(ax, ay, az), B = V(bx, by, bz), rp = J.at(-1), P = J.slice(0, -1).map((q) => V(...q)), Lk = A.distanceTo(B), L = [];
  const d = B.clone().sub(A).normalize(), sisi = d.clone().cross(V(0, 1, 0)).normalize(), atas = sisi.clone().cross(d), M = new THREE.Matrix4().makeBasis(sisi, d, atas).setPosition(A); // the can stands along y while it is built: +z becomes up
  const kerucut = Math.min(0.09, (r - rp) * 2.2 + 0.012), c0 = kerucut + 0.008, tutup = r * 1.15, c1 = Lk - tutup, miring = (a) => (p) => { const q = p.attributes.position; for (let i = 0; i < q.count; i++) q.setY(i, q.getY(i) + q.getZ(i) * a(q.getY(i))); q.needsUpdate = true; p.computeVertexNormals(); return p; }, potongan = 0.5, serong = miring((y) => potongan * jepit((y - c1) / tutup, 0, 1));
  const putar = (Q, m, n = 16, f) => { let g = polos(new THREE.LatheGeometry(Q.map(([a, b]) => new THREE.Vector2(a, b)), n)); if (f) g = f(g); L.push(cat(g, m).applyMatrix4(M)); };
  putar([[rp, -0.004], [rp * 1.16, -0.004], [rp * 1.16, 0.014], [rp * 1.04, 0.016]], RANGKA, 12); putar([[rp * 1.04, 0.01], [r * 0.955, kerucut]], BAJA); // collar and cone
  putar([[r * 0.955, kerucut], [r * 1.035, kerucut], [r * 1.035, c0], [r, c0]], RANGKA); putar([[r, c0], [r, c1 - 0.008]], BAJA); putar([[r, c1 - 0.008], [r * 1.035, c1 - 0.008], [r * 1.035, c1], [r * 0.98, c1]], RANGKA); // rims and can
  putar([[r * 0.99, c1], [r * 0.93, c1 + tutup * 0.45], [r * 0.74, Lk]], MULUT, 16, serong); putar([[r * 0.74, Lk], [r * 0.64, Lk], [r * 0.6, Lk - 0.012]], RANGKA, 16, serong); putar([[r * 0.6, Lk - 0.012], [r * 0.56, c1 + 0.006], [0.0005, c1 + 0.004]], GELAP, 16, serong); // end cap, its lip, and the dark inside
  // strap round the can, and the plate from there to the bike
  const s = lerp(c0 + 0.02, c1 - 0.02, t), G = V(gx, gy, gz); putar([[r, s - 0.011], [r + 0.0035, s - 0.011], [r + 0.0035, s + 0.011], [r, s + 0.011]], ARANG); const S = d.clone().multiplyScalar(s).add(A), ke = G.clone().sub(S); ke.addScaledVector(d, -ke.dot(d)).normalize(); const kaki = S.clone().addScaledVector(ke, r), arahP = G.clone().sub(kaki), lp = arahP.length(); arahP.normalize(); const tebal = arahP.clone().cross(d).normalize(), lebar = tebal.clone().cross(arahP);
  L.push(balok(0.02, lp + 0.016, 0.0045, ARANG).applyMatrix4(new THREE.Matrix4().makeBasis(lebar, arahP, tebal).setPosition(kaki.clone().lerp(G, 0.5)))); for (const q of [kaki.clone().addScaledVector(arahP, 0.006), G]) L.push(arah(silinder(0.0075, 0.013, BESI, 6), tebal).translate(q.x, q.y, q.z));
  // link pipe, the clamp over the joint with the bike's own header, and the spring that holds the can on it
  L.push(pipa([...P, A.clone().addScaledVector(d, -0.02), A.clone().addScaledVector(d, 0.006)], rp, BAJA, 4 + 3 * P.length, 8)); const maju = P[1] ? P[1].clone().sub(P[0]).normalize() : d; L.push(arah(silinder(rk, lk, RANGKA, 12), maju).translate(P[0].x, P[0].y, P[0].z)); { const q = P[0].clone().add(V(0, rk + 0.004, 0)); L.push(arah(balok(0.012, 0.014, lk * 0.7, ARANG), maju).translate(q.x, q.y, q.z)); }
  const pegas = (a, y, z) => V(a, y, z).applyMatrix4(M), p0 = pegas(0, -0.03, 0).addScaledVector(atas, rp + 0.007), p1 = pegas(0, kerucut * 0.7, 0).addScaledVector(atas, lerp(rp, r, 0.7) + 0.006); L.push(pipa([p0, p1], 0.0042, ARANG, 1), arah(silinder(0.0035, 0.018, BESI, 6), atas).translate(p0.x, p0.y - 0.004, p0.z), arah(silinder(0.0035, 0.018, BESI, 6), atas).translate(p1.x, p1.y - 0.004, p1.z));
  return { g: satu(L) };
}
// The bike's mesh without its own silencer: the same corners with a second list of triangles. The full one is left as it is, because race opponents, online riders and the measuring above share it.
const sayat = {}; export function tanpaKnalpot(k, g) {
  if (!DUDUK[k]?.potong.length) return g; if (sayat[k]) return sayat[k]; const p = g.attributes.position.array, w = g.attributes._wheel, I = g.index.array, n = p.length / 3, S = DUDUK[k].potong, zMax = Math.max(...S.map((q) => q[3])), di = new Int32Array(n).fill(-1), kunci = new Map(), T = [], O = [];
  const induk = [], akar = (a) => { while (induk[a] !== a) a = induk[a] = induk[induk[a]]; return a; }, titik = (i) => { if (di[i] < 0) { const q = (Math.round(p[i * 3] * 2000) + 4096) * 67108864 + (Math.round(p[i * 3 + 1] * 2000) + 4096) * 8192 + Math.round(p[i * 3 + 2] * 2000) + 4096; let a = kunci.get(q); if (a == null) { kunci.set(q, (a = induk.length)); induk.push(a); } di[i] = a; } return di[i]; }; // corners in one place are one point
  for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2]; if (Math.max(p[a * 3 + 2], p[b * 3 + 2], p[c * 3 + 2]) > zMax || Math.min(p[a * 3], p[b * 3], p[c * 3]) > 0.06 || Math.max(p[a * 3 + 1], p[b * 3 + 1], p[c * 3 + 1]) > 0.95 || (w && w.getX(a) > 0)) continue; T.push(i); const r = akar(titik(a)); induk[akar(titik(b))] = r; induk[akar(titik(c))] = r; } // only the lower rear right of the bike
  const batas = new Map(); for (const [x, y, z, zb] of S) { let d = 9, m = -1; for (let i = 0; i < n; i++) if (di[i] >= 0) { const e = (p[i * 3] - x) ** 2 + (p[i * 3 + 1] - y) ** 2 + (p[i * 3 + 2] - z) ** 2; if (e < d) { d = e; m = di[i]; } } if (m >= 0) batas.set(akar(m), zb); }
  let t = 0; for (let i = 0; i < I.length; i += 3) { if (T[t] === i) { t++; const zb = batas.get(akar(di[I[i]])); if (zb != null && p[I[i] * 3 + 2] <= zb && p[I[i + 1] * 3 + 2] <= zb && p[I[i + 2] * 3 + 2] <= zb) continue; } O.push(I[i], I[i + 1], I[i + 2]); }
  const h = new THREE.BufferGeometry(); for (const a in g.attributes) h.setAttribute(a, g.attributes[a]); h.setIndex(n > 65535 ? new THREE.Uint32BufferAttribute(O, 1) : new THREE.Uint16BufferAttribute(O, 1)); if (!g.boundingSphere) g.computeBoundingSphere(); h.boundingSphere = g.boundingSphere.clone(); return (sayat[k] = h);
}

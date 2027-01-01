// Two more people made from the four models of people.js without a new download: a middle-aged woman (model 4 with a headscarf and a long blouse of one colour)
// and a middle-aged man (model 2 with grey hair and a batik shirt). They use the skeleton, the clips and the shader of the model they come from.
import * as THREE from 'three';
const KAIN = [74, 104, 102], KERUDUNG = [128, 84, 92]; // blouse, headscarf
// a copy of the picture of a model with every pixel passed through f(r, g, b, u, v) -> [r, g, b] or nothing
function gambar(map, f) {
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(map.image, 0, 0, S, S); const im = x.getImageData(0, 0, S, S), D = im.data;
  for (let i = 0; i < S * S; i++) { const o = f(D[i * 4], D[i * 4 + 1], D[i * 4 + 2], (i % S) / S, Math.floor(i / S) / S); if (o) { D[i * 4] = o[0]; D[i * 4 + 1] = o[1]; D[i * 4 + 2] = o[2]; } } x.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
// the headscarf in the resting pose: a hood round the head, open round the face, and a cape over shoulders and chest. Bones: 5 head, 3 chest
function kerudung(seg) {
  const P = [], I = [], W = [], grid = (rows, at) => { const b = P.length / 3; for (let r = 0; r < rows; r++) for (let s = 0; s < seg; s++) { const [x, y, z, w] = at(r, (s / seg) * Math.PI * 2); P.push(x, y, z); W.push(w); } for (let r = 0; r + 1 < rows; r++) for (let s = 0; s < seg; s++) { const a = b + r * seg + s, c = b + r * seg + ((s + 1) % seg); I.push(a, a + seg, c, c, a + seg, c + seg); } };
  grid(7, (r, a) => { const f = 0.64 + (r / 6) * (Math.PI - 0.64), q = Math.sin(f), down = Math.max(0, -Math.sin(a)); return [Math.cos(a) * q * 0.114, 1.602 + Math.sin(a) * q * (0.132 - 0.012 * down), 0.006 + Math.cos(f) * 0.124 - 0.02 * down * Math.max(0, Math.cos(f)), 1]; });
  const R = [[1.55, 0.098, 0.1, 0.6], [1.485, 0.112, 0.118, 0.35], [1.44, 0.17, 0.128, 0.1], [1.375, 0.243, 0.146, 0], [1.27, 0.262, 0.168, 0]];
  grid(R.length, (r, a) => { const [y, rx, rz, w] = R[r], d = Math.max(0, Math.cos(a)) ** 2; return [-Math.sin(a) * rx, y - d * (r < 2 ? 0.066 : 0.05 + r * 0.02) + (r === 4 ? 0.012 * Math.sin(a * 7) : 0), Math.cos(a) * rz * (r > 2 ? 1 + 0.03 * Math.sin(a * 9) : 1), w]; });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return { p: P, n: g.attributes.normal.array, i: I, w: W };
}
function ibu(L, seg) { // one geometry: the model and the scarf behind it, coloured by one plain patch of the picture
  const k = kerudung(seg), n = L.attributes.position.count, m = k.w.length, g = new THREE.BufferGeometry(), add = { position: k.p, normal: k.n, uv: (i, j) => (j ? 0.8 : 0.3), color: () => 1, uv1: (i, j) => (j ? 0 : 0.85), skinIndex: (i, j) => [5, 3, 0, 0][j], skinWeight: (i, j) => [k.w[i], 1 - k.w[i], 0, 0][j] };
  for (const q in add) { const s = L.attributes[q], z = s.itemSize, a = new (s.array.constructor)((n + m) * z), v = add[q], one = s.normalized ? 255 : 1; for (let i = 0; i < n; i++) for (let j = 0; j < z; j++) a[i * z + j] = s.array[s.isInterleavedBufferAttribute ? i * s.data.stride + s.offset + j : i * z + j]; for (let i = 0; i < m; i++) for (let j = 0; j < z; j++) a[(n + i) * z + j] = (typeof v === 'function' ? v(i, j) : v[i * z + j]) * (q === 'skinIndex' ? 1 : one); g.setAttribute(q, new THREE.BufferAttribute(a, z, s.normalized)); }
  g.setIndex([...L.index.array, ...k.i.map((i) => i + n)]); return g;
}
// The rider on foot (walk mode of main.js, drawn by people.js): a model of the people with the rider's helmet on its head bone. The rider is a figure of the same family, so its picture fits this model as it is.
// The helmet comes from the rider's model, set level on a standing head by tools/helm.py (w_helm.bin); its colours are in the corners, and the shell (alpha 0) takes the colour of the instance.
export function helm(buf) { const [n, ni] = new Uint32Array(buf, 0, 2); let at = 8; const take = (T, k) => { const a = new T(buf, at, k); at += a.byteLength; return a; }, ix = take(Uint16Array, ni); at += at % 4; return { n, ix, p: take(Float32Array, n * 3), nor: take(Int8Array, n * 3), col: take(Uint8Array, n * 4), rm: take(Uint8Array, n * 2) }; }
export function pejalan(L, H) { // the part of the head that the helmet hides is left out: hair would stand through the shell
  const A = L.attributes, n = A.position.count, m = H.n, g = new THREE.BufferGeometry(), hid = (i) => H.buka ? H.tutup?.[i] /* an open helmet (helm.js) shows the face, but for what is under a mask */ : A.skinIndex.getX(i) === 5 && A.skinWeight.getX(i) > 0.95 && A.position.getY(i) > 1.5;
  const add = { position: (i, j) => H.p[i * 3 + j], normal: (i, j) => H.nor[i * 3 + j] / 127, uv: (i, j) => (j ? 0.75 : 0.25) /* the white pixel of the rider's picture */, color: (i, j) => H.col[i * 4 + j] / 255, uv1: (i, j) => H.rm[i * 2 + j] / 255, skinIndex: (i, j) => (j ? 0 : 5), skinWeight: (i, j) => (j ? 0 : 1) };
  for (const q in add) { const s = A[q], z = s.itemSize, a = new (s.array.constructor)((n + m) * z), v = add[q], one = !s.normalized || q === 'skinIndex' ? 1 : a.BYTES_PER_ELEMENT === 1 ? 255 : 65535; for (let i = 0; i < n; i++) for (let j = 0; j < z; j++) a[i * z + j] = s.array[s.isInterleavedBufferAttribute ? i * s.data.stride + s.offset + j : i * z + j]; for (let i = 0; i < m; i++) for (let j = 0; j < z; j++) a[(n + i) * z + j] = v(i, j) * one; g.setAttribute(q, new THREE.BufferAttribute(a, z, s.normalized)); }
  const ix = [], I = L.index.array; for (let t = 0; t < I.length; t += 3) if (!(hid(I[t]) && hid(I[t + 1]) && hid(I[t + 2]))) ix.push(I[t], I[t + 1], I[t + 2]); for (const i of H.ix) ix.push(i + n); g.setIndex(ix); return g;
}
const lum = (r, g, b) => (r * 0.35 + g * 0.5 + b * 0.15) / 255;
export const TURUNAN = [ // kind 4 and 5: the model it comes from, its geometry and its picture
  { dari: 3, geo: (L, lod) => ibu(L, lod ? 10 : 20), peta: (map) => gambar(map, (r, g, b, u, v) => (v > 0.6 && u < 0.5 ? KERUDUNG : u < 0.5 && ((r > g * 1.55 && r > b * 1.55 && v < 0.45) || (u < 0.14 && v > 0.35 && v < 0.425)) ? KAIN.map((c) => c * (0.55 + 1.5 * (r > g * 1.55 ? lum(r, g, b) : 0.3))) : null)) },
  { dari: 1, geo: (L) => L.clone(), peta: (map) => gambar(map, (r, g, b, u, v) => { if (u > 0.5) { if (v > 0.58 || (u > 0.65 && u < 0.845 && v > 0.075 && v < 0.5)) return null; const l = lum(r, g, b), t = Math.min(1, Math.max(0, (0.5 - l) * 5)), h = 40 + l * 330; return l < 0.05 ? null : [r + (h - r) * t, g + (h - g) * t, b + (h * 1.02 - b) * t]; }
    if (b < r * 1.12 || b < 90 || v > 0.45) return null; const l = lum(r, g, b) * 1.45, x = u * 110, y = v * 110, q = Math.abs(Math.sin(x * 1.3) * Math.sin(y * 1.3)), w = Math.abs(Math.sin((x + y) * 1.3)) > 0.93 || q > 0.8; return (w ? [196, 158, 98] : q > 0.55 ? [58, 34, 26] : [112, 62, 38]).map((c) => c * l); }) },
];

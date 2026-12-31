// Keeps the landmarks in sight: wide() is true on the ground between a landmark and the stretch of road from which it should be seen, so houses,
// shops, street trees and forest leave that ground open. Rows: kind of landmark = [metres of road to each side, half width kept open at the landmark, true = also count parts of the road that only come near].
import * as THREE from 'three';
import { rng } from '../road.js';
import { X, Z, DS, wrap, nearestAny, terr, placeAt } from './terrain.js';
import { trunks, tkey } from './world.js';
import { Geo } from './landmarks.js';
import { night } from './city.js';
const JAUH = { borobudur: [300, 58], arjuna: [190, 24], gedungSate: [125, 30], tugu: [80, 7], prambanan: [230, 50], tanahLot: [260, 24], gwk: [420, 18], ulunDanu: [330, 18], pura: [130, 22], masjid: [150, 30], sade: [120, 27] };
Object.assign(JAUH, { alunbatu: [170, 32], tugumalang: [120, 26], singosari: [90, 14] }); // Malang and Batu
Object.assign(JAUH, { besakih: [170, 40], tirta: [130, 34], lempuyang: [110, 24] }); // East Bali
Object.assign(JAUH, { cetho: [150, 40], sukuh: [130, 28], pasarlawu: [90, 24], grojogan: [70, 12] }); // Gunung Lawu
Object.assign(JAUH, { marlin: [120, 14], gerbangcagar: [70, 16], kepalahiu: [90, 14], dermaga: [80, 14], portal: [80, 14] }); // Pangandaran
Object.assign(JAUH, { ketepmb: [120, 20], joglomb: [80, 14], stasiunmb: [130, 30], nagamb: [90, 12], kopengmb: [90, 18] }); // Merbabu and Merapi
Object.assign(JAUH, { tpicl: [90, 18], cimarinjungcl: [80, 14], awangcl: [80, 16], cipanascl: [80, 22] }); // Ciletuh dan Pelabuhan Ratu
Object.assign(JAUH, { gerbanggong: [100, 22], gentong: [70, 14] }); // Pacitan
Object.assign(JAUH, { tugusm: [150, 24], surabaya: [120, 18], mercusuarsm: [170, 16], alunsm: [110, 28], aermata: [80, 16], merahsm: [90, 12] }); // Surabaya and Madura
Object.assign(JAUH, { sigerlp: [200, 24], kaliandalp: [90, 14], bandarlp: [110, 18], dipanggalp: [110, 20] }); // Lampung
Object.assign(JAUH, { istanosb: [130, 40], jamgadangsb: [150, 22], anaisb: [70, 16] }); // Sumatera Barat
Object.assign(JAUH, { tugunolsg: [110, 30] }); // Sabang
Object.assign(JAUH, { posmd: [130, 30], stasiunmd: [120, 44], tjongmd: [120, 24], menaramd: [150, 20], mashunmd: [160, 46], maimunmd: [150, 50] }); // Medan
const C = 6, R = 1200, N = (2 * R) / C;
function grid(site) {
  const st = site.st, G = new Uint8Array(N * N), x0 = st.cx - R, z0 = st.cz - R; for (const m of st.spots) { const [far, half] = JAUH[m.kind] || []; if (!far) continue; const i0 = m.i ?? nearestAny(m.x, m.z).i, n = Math.round(far / DS);
    for (let k = -n; k <= n; k += 2) { const i = wrap(i0 + k), dx = m.x - X[i], dz = m.z - Z[i], L = Math.hypot(dx, dz); if (L > far * 1.3) continue; for (let d = 0; d <= L; d += 4) { const w = 5 + (half - 5) * (d / L), x = X[i] + (dx * d) / L, z = Z[i] + (dz * d) / L, a0 = Math.floor((x - w - x0) / C), a1 = Math.floor((x + w - x0) / C), b0 = Math.floor((z - w - z0) / C), b1 = Math.floor((z + w - z0) / C); for (let b = Math.max(0, b0); b <= Math.min(N - 1, b1); b++) for (let a = Math.max(0, a0); a <= Math.min(N - 1, a1); a++) { const p = x0 + (a + 0.5) * C - x, q = z0 + (b + 0.5) * C - z; if (p * p + q * q <= w * w + 9) G[b * N + a] = 1; } } } }
  return G;
}
export function wide(site, x, z) { const G = (site.lapangG ||= grid(site)), a = Math.floor((x - site.st.cx + R) / C), b = Math.floor((z - site.st.cz + R) / C); return a >= 0 && b >= 0 && a < N && b < N && G[b * N + a] === 1; }
// the lane from the road into a car park: no kerb and no pavement here
export const masuk = (st, x, z, w = 4) => st.spots.some((m) => { if (m.kind !== 'parkir') return false; const dx = x - m.x, dz = z - m.z, c = Math.cos(m.yaw), s = Math.sin(m.yaw), b = s * dx + c * dz; return b > 0 && b < 34 && Math.abs(c * dx - s * dz) < w; });
// The town below Bukit Bintang: a few hundred simple houses among trees and fields, all in one draw call, and at night their windows and street lamps as points of light in another.
export function kotaBawah(site) {
  const st = site.st, r = rng(404), H = [], P = [], C = [], A = [], g3 = () => (r() + r() + r() - 1.5) / 1.5, lamp = (x, y, z, c, s) => { P.push(x, y, z); C.push(...c); A.push(s); }, WARM = [1, 0.7, 0.36], GOLD = [1, 0.82, 0.54], PUTIH = [0.92, 0.95, 1];
  for (let t = 0; t < 2600 && H.length < 620; t++) { const e = 190 + g3() * 270, n = 205 + g3() * 165, x = st.cx - e, z = st.cz + n; if (site.info(x, z) < 24 || site.spot(x, z, 14) || placeAt(x, z, 14) || H.some((h) => Math.abs(h[0] - x) + Math.abs(h[2] - z) < 12)) continue; const y = terr(x, z), big = r() < 0.12; if (Math.abs(terr(x + 5, z) - y) + Math.abs(terr(x, z + 5) - y) > 3) continue; H.push([x, y, z, Math.round(r() * 3) * 1.571 + 0.12 * r(), big ? 13 : 8 + r() * 3, big ? 7 + r() * 4 : 3.3 + r() * 0.8, big ? 11 : 7 + r() * 2]); (trunks.get(tkey(x, z)) || trunks.set(tkey(x, z), []).get(tkey(x, z))).push([x, z, 4.2]);
    const k = r(), a = r() * 6.28; if (k < 0.92) lamp(x + Math.sin(a) * 5.5, y + 2 + r() * (big ? 6 : 1.5), z + Math.cos(a) * 5.5, k < 0.5 ? GOLD : k < 0.75 ? WARM : PUTIH, 1.5 + r() * 0.9); if (r() < 0.75) lamp(x + 7, y + 6, z + 6 * (r() - 0.5), r() < 0.7 ? WARM : PUTIH, 2.8); }
  const g = new Geo(), W = [1, 1, 1], RF = [0.52, 0.25, 0.17]; g.box(1, 1.3, 1, 0, -0.3, 0, W); g.roof(1.16, 0.55, 1.2, 0, 1, 0, RF, 0.5); const o = new THREE.InstancedMesh(g.build(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 }), H.length), M = new THREE.Matrix4(), K = new THREE.Color(), PAL = [0xf4efe2, 0xe9dcc0, 0xdfe7e0, 0xf0d9b8, 0xd9e2ea]; H.forEach(([x, y, z, a, w, h, l], i) => { o.setMatrixAt(i, M.makeRotationY(a).scale(new THREE.Vector3(w, h, l)).setPosition(x - st.cx, y, z - st.cz)); o.setColorAt(i, K.set(PAL[i % 5])); }); o.position.set(st.cx, 0, st.cz); o.computeBoundingSphere(); o.receiveShadow = false; site.root.add(o);
  const q = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', P, 3], ['color', C, 3], ['aS', A, 1]]) q.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); q.computeBoundingSphere();
  const m = new THREE.ShaderMaterial({ uniforms: { uOn: night }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false, vertexShader: 'attribute vec3 color; attribute float aS; uniform float uOn; varying vec3 vC; void main(){ vec4 q = viewMatrix * modelMatrix * vec4(position, 1.); float d = length(q.xyz); q.xyz *= 1. - 6. / max(d, 20.); gl_Position = projectionMatrix * q; float s = aS * 1500. / d; gl_PointSize = clamp(s, 3., 12.); vC = color * min(1., uOn * 9.) * smoothstep(40., 120., d) * exp(-d / 2600.) * min(1.2, .6 + s * .12); if (uOn < .02) gl_Position = vec4(2., 2., 2., 1.); }', fragmentShader: 'varying vec3 vC; void main(){ float r = length(gl_PointCoord - .5) * 2., k = smoothstep(1., .1, r); gl_FragColor = vec4(vC * k * 1.8, 1.); }' });
  const p = new THREE.Points(q, m); p.renderOrder = 3; p.onBeforeRender = () => {}; site.root.add(p);
}

// Landmark models loaded from files, in two detail levels, and how a whole landmark is put together from them and from code-built stone.
// The files (made by .work/tengara/tools/lm.py) hold: number of levels, metres per unit, then vertices and indices of every level, then per level int16 position, int8 normal, uint16 place in the picture, and the indices.
import * as THREE from 'three';
import { VegList } from '../veg.js';
import { rng } from '../road.js';
import { night } from './city.js';
const DIR = 'assets/models/', FILES = {}, PICS = {}, MATS = {};
const pic = (k) => (PICS[k] ||= new THREE.TextureLoader().loadAsync(DIR + k + '.jpg').then((t) => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }));
function read(b) { // -> geometries, near one first
  const d = new DataView(b), n = d.getUint32(0, true), k = d.getFloat32(4, true), L = []; let o = 8 + n * 8;
  for (let i = 0; i < n; i++) { const nv = d.getUint32(8 + i * 8, true), ni = d.getUint32(12 + i * 8, true), P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), U = new Uint16Array(nv * 2), I = nv > 65535 ? new Uint32Array(b.slice(o + nv * 16, o + nv * 16 + ni * 4)) : new Uint16Array(b.slice(o + nv * 16, o + nv * 16 + ni * 2)), s = new Int16Array(b, o, nv * 8), q = new Int8Array(b, o, nv * 16), u = new Uint16Array(b, o, nv * 8);
    for (let v = 0; v < nv; v++) for (let j = 0; j < 3; j++) { P[v * 3 + j] = s[v * 8 + j] * k; N[v * 4 + j] = q[v * 16 + 8 + j]; if (j < 2) U[v * 2 + j] = u[v * 8 + 6 + j]; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); L.push(g); o += nv * 16 + ni * I.BYTES_PER_ELEMENT; o += (4 - (o % 4)) % 4; }
  return L;
}
export const monument = (k) => (FILES[k] ||= fetch(DIR + k + '.bin').then((r) => { if (!r.ok) throw new Error(k + ' ' + r.status); return r.arrayBuffer(); }).then(read));
// Warm lamps at the foot that light a landmark from below at night: no real lights, only a glow in the material. H = height at which it has faded, k = strength.
export function flood(m, H = 20, k = 1, key = 'x') {
  const base = m.onBeforeCompile, uF = { value: new THREE.Vector2(H, k) }; m.onBeforeCompile = (s, r) => { base.call(m, s, r); s.uniforms.uNite = night; s.uniforms.uFl = uF;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vFl;').replace('#include <begin_vertex>', '#include <begin_vertex>\n\nvec4 qFl = vec4(position, 1.);\n#ifdef USE_INSTANCING\nqFl = instanceMatrix * qFl;\n#endif\nvFl = vec2((mat3(modelMatrix) * qFl.xyz).y, abs(normal.y));');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vFl; uniform float uNite; uniform vec2 uFl;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vec3(1., .64, .33) * uNite * uFl.y * mix(1., .22, smoothstep(0., 1., vFl.x / uFl.x)) * (1. - .6 * vFl.y) * smoothstep(-2., .6, vFl.x);'); };
  m.customProgramCacheKey = () => 'flood-' + key; return m;
}
const paint = async (k, tint, H, F, rough = 0.92, g = 1) => { const id = [k, tint, H, F, rough, g].join(); return (MATS[id] ||= pic(k).then((map) => flood(new THREE.MeshStandardMaterial({ map, color: new THREE.Color(tint).multiplyScalar(g), roughness: rough, envMapIntensity: 0.9 }), H, F, 'pic'))); };
const still = (o) => { o.updateMatrix(); o.matrixAutoUpdate = false; return o; };
// One model as an object with detail levels. q = { k: file, pic: picture of another file, p: [x, y, z], ry, s: size or [x, y, z], tint, g: brightness, H, F (see flood), d: distance of the change, n: 1 = always the cheap level }
export function part(q) {
  const o = new THREE.LOD(), [x, y, z] = q.p || [0, 0, 0]; o.position.set(x, y, z); o.rotation.y = q.ry || 0; Array.isArray(q.s) ? o.scale.set(...q.s) : o.scale.setScalar(q.s || 1); still(o);
  Promise.all([monument(q.k), paint(q.pic || q.k, q.tint ?? 0xffffff, q.H || 20, q.F ?? 1, q.rough, q.g)]).then(([G, m]) => { const mesh = (g, sh) => { const e = still(new THREE.Mesh(g, m)); e.castShadow = sh; e.receiveShadow = true; return e; }; if (!q.n) o.addLevel(mesh(G[0], true), 0); o.addLevel(mesh(G[1] || G[0], !!q.n), q.n ? 0 : q.d || 160, 0.05); }).catch((e) => console.warn('landmark', e));
  return o;
}
// A whole landmark. geo = the stone built in code; geo.userData.mon = { parts: [see part], fine: [objects shown only within `near` metres], near, coarse: [objects shown in their place further away], trees: [[x, z, kind, height, y]], R: radius for the visible distance }
export function assemble(geo, stone) {
  const q = geo.userData.mon, o = new THREE.Group(); o.geometry = geo; if (!geo.boundingSphere) geo.computeBoundingSphere(); if (q.R) geo.boundingSphere.radius = Math.max(geo.boundingSphere.radius, q.R);
  if (geo.attributes.position.count) { const m = still(new THREE.Mesh(geo, stone)); m.castShadow = m.receiveShadow = true; o.add(m); } for (const p of q.parts || []) o.add(part(p));
  if (q.fine?.length) { const l = new THREE.LOD(), g = new THREE.Group(); for (const e of q.fine) { e.receiveShadow = true; g.add(still(e)); } const c = new THREE.Group(); for (const e of q.coarse || []) c.add(still(e)); l.addLevel(g, 0); l.addLevel(c, q.near || 260, 0.05); o.add(still(l)); }
  if (q.trees?.length) o.addEventListener('added', function f() { // plants are drawn in world places, so they wait until the landmark has its own
    o.removeEventListener('added', f); const v = new VegList(), r = rng(Math.round(q.trees.length * 7 + geo.boundingSphere.radius)), w = new THREE.Vector3(); o.updateMatrix(); for (const [x, z, k, h, y = 0] of q.trees) v.add(k, w.set(x, y, z).applyMatrix4(o.matrix).clone(), h, r, 1); const m = v.build(); m.matrixAutoUpdate = false; o.add(m); });
  return o;
}

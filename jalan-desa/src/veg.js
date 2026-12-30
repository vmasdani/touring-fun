// Vegetation cards rendered from photoscanned trees and plants. One draw call per chunk; cards turn toward the camera.
import * as THREE from 'three';
import { CLOUD, HAZE, cloudU } from './awan.js';
import { H } from './gunung/hemat.js';
import { atlas } from './gunung/tekstur.js';
export const VEG = {};
export const vegU = { uTime: { value: 0 }, uLight: { value: new THREE.Color(1, 1, 1) }, uFogC: { value: new THREE.Color() }, uFogD: { value: 0.002 }, tAtlas: { value: null }, uFogM: { value: 0 }, uFogS: { value: new THREE.Vector3() }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color() }, uAmb: { value: new THREE.Color(1, 1, 1) }, uStep: { value: 0 }, uHz: { value: new THREE.Vector4() }, ...cloudU }; // uStep: samples per pixel, and then the edge of a leaf takes only the steps they can show: the chip fills in what lies between with a pattern, and with 2 samples that is a row of dots along every leaf (0 = leave it to the chip). uFogM 1: fog mixed like the standard materials do, for far slopes covered with trees (uFogS: the fog colour as it is on the screen)
// Light on a card: it is shaded as if it were round. uSun direction to the sun, uSunC its share of the light, uAmb the share of the sky.
// vS = the sun seen from the card (to its right, up, towards the camera), vB = how much light comes through the leaves when looking at the sun, 1 for tall plants, cloud shadow. vQ = place on the card and the phase of the lumps in the crown.
export async function loadVeg(base) {
  Object.assign(VEG, await (await fetch(base + 'veg.json')).json());
  const t = await new THREE.TextureLoader().loadAsync(base + 'veg.webp'); t.image = atlas(t.image);
  t.colorSpace = THREE.SRGBColorSpace; t.premultiplyAlpha = true; t.anisotropy = 4; vegU.tAtlas.value = t;
}
const mat = new THREE.ShaderMaterial({
  uniforms: vegU, side: THREE.DoubleSide, alphaToCoverage: true,
  vertexShader: `attribute vec3 iPos; attribute vec2 iSize; attribute vec4 iUV; attribute vec3 iCol; uniform float uTime; uniform vec3 uSun; varying vec2 vUv; varying vec3 vCol; varying float vDist; varying vec4 vQ; varying vec3 vS; varying vec3 vB; ${CLOUD} ${HAZE}
  void main(){ vec2 to = cameraPosition.xz - iPos.xz; to /= max(length(to), .001); vec3 right = vec3(to.y, 0., -to.x);
    float sway = sin(uTime*1.3 + iPos.x*.31 + iPos.z*.17) * .018 * position.y * position.y * iSize.y;
    vec3 p = iPos + right * (position.x * iSize.x + sway) + vec3(0., position.y * iSize.y, 0.);
    vUv = mix(iUV.xy, iUV.zw, vec2(position.x + .5, position.y)); vCol = iCol; vQ = vec4(position.x * 2., position.y, iPos.x * .7 + iPos.z * 1.3 + position.x * iSize.x * 1.5, position.y * iSize.y * 1.7);
    vS = vec3(dot(right, uSun), uSun.y, dot(vec3(to.x, 0., to.y), uSun)); vB = vec3(pow(max(dot(normalize(p - cameraPosition), uSun), 0.), 5.), smoothstep(.7, 3.5, iSize.y), cloudAt(iPos.xz));
    vec4 mv = viewMatrix * vec4(p, 1.); vDist = length(mv.xyz) * haze(p.y - cameraPosition.y); gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform sampler2D tAtlas; uniform vec3 uSunC, uAmb, uFogC, uFogS; uniform float uFogD, uFogM, uStep; uniform vec4 uHz; varying vec2 vUv; varying vec3 vCol; varying float vDist; varying vec4 vQ; varying vec3 vS; varying vec3 vB;
  void main(){ vec4 t = texture2D(tAtlas, vUv); vec2 q = vUv * vec2(${(4096 * H.atlas).toFixed(1)}, ${(2048 * H.atlas).toFixed(1)}); float lod = max(0., .5 * log2(max(dot(dFdx(q), dFdx(q)), dot(dFdy(q), dFdy(q)))));
    float a = t.a * (1. + lod * .42); a *= 1. - smoothstep(.95, .985, vQ.y) * clamp(lod - 1.5, 0., 1.); a = clamp((a - .42) / max(fwidth(a), .0001) + .5, 0., 1.); if (uStep > 0.) a = floor(a * uStep + .5) / uStep; if (a < .08) discard;
    vec3 n = normalize(vec3(vQ.x * 1.15 + .45 * sin(vQ.z), (vQ.y - .35) * 1.3 + .4 * sin(vQ.w + vQ.z * .6), .8)); float d = clamp(dot(n, vS) * .75 + .3, 0., 1.), b = mix(smoothstep(-.4, .5, vQ.y), smoothstep(-.1, .5, vQ.y), vB.y);
    vec3 lit = uAmb * (.68 + .42 * b) * (.9 + .2 * n.y) + uSunC * vB.z * (d * 2.5 * (.35 + .65 * b) + vB.x * 1.7 * vec3(1.1, 1.1, .45) * (.3 + .7 * b));
    vec3 c = t.rgb / max(t.a, .05) * vCol * lit;
    float f = 1. - exp(-uFogD * uFogD * vDist * vDist); gl_FragColor = vec4(mix(c, uFogC, f * (1. - uFogM)), a);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    gl_FragColor.rgb = mix(gl_FragColor.rgb, uFogS, f * uFogM) + f * vB.x * (uHz.rgb * .2 + uFogS * uHz.a * .15); // haze on the side of the sun (awan.js)
  }`,
});
// Fewer plants (hemat.js): which cards go is drawn by lot from the place of each card, so no clump vanishes. A low plant that goes is never built. A card that goes beyond H.dekat metres has a negative width as its mark:
// it shrinks to nothing between H.dekat and 1.4 times that, so nothing pops up. Those cards stand last in the list, and a chunk that lies wholly beyond that distance does not draw them at all.
const TIPIS = H.tanaman < 1 || H.semak < 1 || H.potong > 0, undi = (x, z, k) => { const v = Math.sin(x * 12.9898 + z * 78.233 + k) * 43758.5453; return v - Math.floor(v); };
if (TIPIS) mat.vertexShader = mat.vertexShader.replaceAll('iSize.', 'S.').replace('void main(){', `void main(){ vec2 S = vec2(abs(iSize.x), iSize.y); { float g = smoothstep(${H.dekat.toFixed(1)}, ${(H.dekat * 1.4).toFixed(1)}, length(cameraPosition.xz - iPos.xz)); if (iSize.x < 0.) S *= 1. - g; else S.x *= 1. + ${(0.35 * (1 - H.tanaman)).toFixed(3)} * g * step(1.5, S.y); }`); // the tall ones that stay grow a little wider there, to close the forest
function tipis(v) {
  const n = v.p.length / 3, A = [], B = []; let y0 = 1e9, y1 = -1e9, w = 0, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (let i = 0; i < n; i++) { const x = v.p[i * 3], z = v.p[i * 3 + 2]; if (v.s[i * 2 + 1] < 1.5 && undi(x, z, 5) >= H.semak) continue; (undi(x, z, 1) < H.tanaman ? A : B).push(i); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); y0 = Math.min(y0, v.p[i * 3 + 1]); y1 = Math.max(y1, v.p[i * 3 + 1] + v.s[i * 2 + 1]); w = Math.max(w, v.s[i * 2]); }
  const L = [...A, ...B], ambil = (a, k) => { const o = new Float32Array(L.length * k); L.forEach((i, j) => { for (let q = 0; q < k; q++) o[j * k + q] = a[i * k + q]; }); return o; };
  const o = { p: ambil(v.p, 3), s: ambil(v.s, 2), u: ambil(v.u, 4), c: ambil(v.c, 3), n: L.length, a: A.length, jauh: (q) => Math.hypot(Math.max(x0 - q.x, 0, q.x - x1), Math.max(z0 - q.z, 0, q.z - z1)) > H.dekat * 1.4 }; for (let j = A.length; j < L.length; j++) o.s[j * 2] *= -1;
  if (L.length && H.potong) o.bola = new THREE.Sphere(new THREE.Vector3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 2 + w); return o; // without it a chunk is drawn even when it lies behind the camera
}
const quad = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
export class VegList {
  constructor() { this.p = []; this.s = []; this.u = []; this.c = []; }
  add(kind, v, height, r, tint = 1) {
    const m = VEG[kind], H = height * m.k, W = H * m.a, f = r() < 0.5, u = m.uv, e = 0.0006, b = (0.8 + r() * 0.45) * tint, y = r();
    this.p.push(v.x, v.y - height * 0.015, v.z); this.s.push(W, H);
    this.u.push(f ? u[0] + e : u[2] - e, u[1] + e, f ? u[2] - e : u[0] + e, u[3] - e); this.c.push(b * (0.92 + y * 0.28), b, b * (0.85 + y * 0.15));
  }
  build() {
    const T = TIPIS ? tipis(this) : null; if (T) Object.assign(this, { p: T.p, s: T.s, u: T.u, c: T.c });
    const g = new THREE.InstancedBufferGeometry(); g.index = quad.index; g.setAttribute('position', quad.attributes.position);
    const A = (n, a, k) => g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(a), k));
    A('iPos', this.p, 3); A('iSize', this.s, 2); A('iUV', this.u, 4); A('iCol', this.c, 3); g.instanceCount = this.p.length / 3;
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; if (T?.bola) { g.boundingSphere = T.bola; m.frustumCulled = true; m.matrixWorldAutoUpdate = false; /* the shader ignores the place of the mesh, also under a landmark that has one: so must the sphere */ } if (T) m.onBeforeRender = (r, s, cam) => { g.instanceCount = T.jauh(cam.position) ? T.a : T.n; }; return m;
  }
}

// Vegetation cards rendered from photoscanned trees and plants. One draw call per chunk; cards turn toward the camera.
import * as THREE from 'three';
import { CLOUD, HAZE, cloudU } from './awan.js';
export const VEG = {};
export const vegU = { uTime: { value: 0 }, uLight: { value: new THREE.Color(1, 1, 1) }, uFogC: { value: new THREE.Color() }, uFogD: { value: 0.002 }, tAtlas: { value: null }, uFogM: { value: 0 }, uFogS: { value: new THREE.Vector3() }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color() }, uAmb: { value: new THREE.Color(1, 1, 1) }, uStep: { value: 0 }, uHz: { value: new THREE.Vector4() }, ...cloudU }; // uStep: samples per pixel, and then the edge of a leaf takes only the steps they can show: the chip fills in what lies between with a pattern, and with 2 samples that is a row of dots along every leaf (0 = leave it to the chip). uFogM 1: fog mixed like the standard materials do, for far slopes covered with trees (uFogS: the fog colour as it is on the screen)
// Light on a card: it is shaded as if it were round. uSun direction to the sun, uSunC its share of the light, uAmb the share of the sky.
// vS = the sun seen from the card (to its right, up, towards the camera), vB = how much light comes through the leaves when looking at the sun, 1 for tall plants, cloud shadow. vQ = place on the card and the phase of the lumps in the crown.
export async function loadVeg(base) {
  Object.assign(VEG, await (await fetch(base + 'veg.json')).json());
  const t = await new THREE.TextureLoader().loadAsync(base + 'veg.webp');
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
  void main(){ vec4 t = texture2D(tAtlas, vUv); vec2 q = vUv * vec2(4096., 2048.); float lod = max(0., .5 * log2(max(dot(dFdx(q), dFdx(q)), dot(dFdy(q), dFdy(q)))));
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
const quad = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
export class VegList {
  constructor() { this.p = []; this.s = []; this.u = []; this.c = []; }
  add(kind, v, height, r, tint = 1) {
    const m = VEG[kind], H = height * m.k, W = H * m.a, f = r() < 0.5, u = m.uv, e = 0.0006, b = (0.8 + r() * 0.45) * tint, y = r();
    this.p.push(v.x, v.y - height * 0.015, v.z); this.s.push(W, H);
    this.u.push(f ? u[0] + e : u[2] - e, u[1] + e, f ? u[2] - e : u[0] + e, u[3] - e); this.c.push(b * (0.92 + y * 0.28), b, b * (0.85 + y * 0.15));
  }
  build() {
    const g = new THREE.InstancedBufferGeometry(); g.index = quad.index; g.setAttribute('position', quad.attributes.position);
    const A = (n, a, k) => g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(a), k));
    A('iPos', this.p, 3); A('iSize', this.s, 2); A('iUV', this.u, 4); A('iCol', this.c, 3); g.instanceCount = this.p.length / 3;
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; return m;
  }
}

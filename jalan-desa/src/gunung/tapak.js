// Pools of lamp light on the ground. At night every street lamp in sight lays one soft warm disc on the road below it, all of them in ONE draw call.
// Only the five groups of lamps nearest to the rider light the road for real (main.js); the disc of such a lamp fades out as its real light fades in,
// so the road under a lamp is never dark and nothing switches on or off as the rider moves.
import * as THREE from 'three';
import { terr, groundAt, FAR, CITY0 } from './terrain.js';
import { surface } from './simpang.js';
import { H } from './hemat.js';
const N = 512, UP = 0.24, SEE = 300; // most discs at once; metres above the road (clear of kerbs and pavements); metres up to which a disc is drawn
export const KUAT = { v: 0.09 }; // brightness in the middle of a disc, matched by eye to the real lamp light on asphalt
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _n = new THREE.Vector3(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), clamp = THREE.MathUtils.clamp;
// where the light of one lamp lands: the road under it, tilted with the road on the hills. false: nothing sensible below (lanterns, lamps over water)
function foot(i) {
  const x = i.p.x, z = i.p.z, city = x < FAR && z > CITY0, C = city ? [surface(x, z, i.p.y) ?? terr(x, z), groundAt(x, z)] : [groundAt(x, z)]; let h = 99;
  for (const g of C) { const d = i.p.y - g; if (d >= 2.5 && d < h) h = d; } if (h > 11) return false;
  if (city) _n.set(0, 1, 0); else { const a = clamp((groundAt(x + 2, z) - groundAt(x - 2, z)) / 4, -0.2, 0.2), b = clamp((groundAt(x, z + 2) - groundAt(x, z - 2)) / 4, -0.2, 0.2); _n.set(-a, 1, -b).normalize(); }
  const R = clamp(2 * h + 3, 8, 22); _m.compose(_p.set(x, i.p.y - h + UP, z), _q.setFromUnitVectors(Y, _n), _s.set(R, 1, R)); return { m: _m.toArray(new Float32Array(16)), k: h / R, a: Math.min(1, (i.k || 1.5) ** 2 * 1.3) };
}
export class Tapak {
  constructor(scene) {
    const g = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); g.setAttribute('aK', (this.k = new THREE.InstancedBufferAttribute(new Float32Array(N * 2), 2))); this.k.setUsage(THREE.DynamicDrawUsage);
    const m = new THREE.ShaderMaterial({ uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uA: { value: 0 } }]), fog: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, // adds the colour and leaves the alpha of the picture alone
      vertexShader: `attribute vec2 aK; varying vec2 vP, vK;
        #include <common>
        #include <fog_pars_vertex>
        void main(){ vP = position.xz; vK = aK; vec4 mvPosition = modelViewMatrix * instanceMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `uniform float uA; varying vec2 vP, vK;
        #include <common>
        #include <fog_pars_fragment>
        void main(){ float r2 = dot(vP, vP); if (r2 >= 1.) discard; float h2 = vK.y * vK.y, a = uA * vK.x * pow(h2 / (h2 + r2), 1.35) * smoothstep(1., .5, sqrt(r2));
          #ifdef USE_FOG
            #ifdef FOG_EXP2
              a *= exp(-fogDensity * fogDensity * vFogDepth * vFogDepth);
            #else
              a *= 1. - smoothstep(fogNear, fogFar, vFogDepth);
            #endif
          #endif
          gl_FragColor = vec4(vec3(1., .6, .27) * a, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    const o = (this.o = new THREE.InstancedMesh(g, m, N)); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.count = 0; o.visible = false; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 2; scene.add(o); this.n = 0; this.L = [];
  }
  // one lamp that is on, P: the rider, s: how far it has come on (0..1)
  add(i, P, s = 1) { i.ts = s; if (this.L.length >= N || i.tf === false) return; const d = Math.hypot(i.p.x - P.x, i.p.z - P.z); if (d > SEE) return; if (i.tf === undefined && !(i.tf = foot(i))) return; i.td = d; this.L.push(i); }
  // main.js has set tw on the lamps that have a real light: the part of the disc that this light replaces. exposure: of the picture
  flush(on, exposure) {
    const L = this.L, o = this.o; if (!on || !L.length) { o.visible = false; o.count = 0; L.length = 0; return; }
    const M = o.instanceMatrix.array, K = this.k.array; let n = 0; for (const i of L) { M.set(i.tf.m, n * 16); K[n * 2] = i.ts * i.tf.a * (1 - (i.tw || 0)) * clamp((SEE - i.td) / 50, 0, 1); K[n * 2 + 1] = i.tf.k; i.tw = 0; n++; }
    for (const d of [o.instanceMatrix, this.k]) { d.clearUpdateRanges(); d.addUpdateRange(0, n * d.itemSize); d.needsUpdate = true; } o.count = n; o.visible = true; o.material.uniforms.uA.value = (KUAT.v * H.cakram) / exposure; L.length = 0;
  }
}

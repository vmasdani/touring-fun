// Rain: streaks in a box around the camera, and small splashes on the ground near the rider.
import * as THREE from 'three';
import { vegU } from '../veg.js';
const N = 3400, S = 90, BOX = new THREE.Vector3(26, 15, 26);
const quad = (n) => { const g = new THREE.InstancedBufferGeometry(); g.index = new THREE.BufferAttribute(new Uint16Array([0, 1, 2, 0, 2, 3]), 1); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.instanceCount = n; return g; };
export class Rain {
  constructor(scene) {
    const a = new Float32Array(N * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random(); const g = quad(N); g.setAttribute('a', new THREE.InstancedBufferAttribute(a, 4));
    this.u = { uP: { value: new THREE.Vector3() }, uV: { value: new THREE.Vector3() }, uB: { value: BOX }, uL: vegU.uLight, uA: { value: 0 } };
    this.fall = new THREE.Vector3(); this.off = new THREE.Vector3(); this.u.uO = { value: this.off }; const out = '#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
    this.streaks = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: this.u,
      vertexShader: `attribute vec4 a; uniform vec3 uP,uV,uB,uO; varying vec2 q; varying float f; void main(){ vec3 p=mod(a.xyz*uB+uO*(.85+.3*a.w)-uP,uB)-uB*.5+uP; vec3 d=uV*(.016+.012*a.w); vec3 w=p+d*position.y; vec4 m=viewMatrix*vec4(w,1.); vec3 s=(viewMatrix*vec4(d,0.)).xyz; vec2 n=normalize(vec2(-s.y,s.x)+1e-5); float D=length(m.xyz); m.xy+=n*position.x*(.0035+.0007*D); q=vec2(position.x,position.y); f=smoothstep(.7,1.8,D)*(1.-smoothstep(9.,14.,D)); gl_Position=projectionMatrix*m; }`,
      fragmentShader: `uniform vec3 uL; uniform float uA; varying vec2 q; varying float f; void main(){ float k=(1.-q.x*q.x)*sin(q.y*3.1416)*f*uA; if(k<.01) discard; gl_FragColor=vec4(uL*1.25,k*.6);\n${out}}` }));
    const h = quad(S); this.sp = new THREE.InstancedBufferAttribute(new Float32Array(S * 4).fill(-99), 4); h.setAttribute('b', this.sp);
    this.splash = new THREE.Mesh(h, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uL: vegU.uLight, uA: this.u.uA },
      vertexShader: 'attribute vec4 b; varying vec2 q; varying float t; void main(){ t=b.w; q=vec2(position.x,position.y*2.-1.); float r=.02+.075*t; gl_Position=projectionMatrix*viewMatrix*vec4(b.x+q.x*r,b.y,b.z+q.y*r,1.); }',
      fragmentShader: `uniform vec3 uL; uniform float uA; varying vec2 q; varying float t; void main(){ float r=length(q); float k=smoothstep(.45,.8,r)*smoothstep(1.,.85,r)*(1.-t)*uA; if(k<.01||t<0.) discard; gl_FragColor=vec4(uL*1.3,k*.5);\n${out}}` }));
    this.life = Float32Array.from({ length: S }, () => Math.random()); for (const m of [this.streaks, this.splash]) { m.frustumCulled = false; m.renderOrder = 4; m.visible = false; scene.add(m); }
  }
  // amount 0..1; P is the rider
  update(dt, cam, P, amount, ground) {
    this.u.uA.value += (amount - this.u.uA.value) * Math.min(1, dt * 4); const on = this.u.uA.value > 0.01; this.streaks.visible = this.splash.visible = on; if (!on) return; this.streaks.geometry.instanceCount = Math.ceil(N * Math.min(1, 0.15 + 0.9 * this.u.uA.value)); // a light rain has fewer drops
    this.fall.set(1.2, -10.5, 0.7); this.off.addScaledVector(this.fall, dt); for (const k of ['x', 'y', 'z']) this.off[k] %= BOX[k] * 1000; this.u.uP.value.copy(cam.position); this.u.uV.value.set(this.fall.x - Math.sin(P.yaw) * P.v * 0.75, this.fall.y, this.fall.z - Math.cos(P.yaw) * P.v * 0.75);
    const A = this.sp.array; for (let i = 0; i < S; i++) { this.life[i] += dt * 4.2; if (this.life[i] >= 1) { this.life[i] %= 1; const r = 1.5 + Math.sqrt(Math.random()) * 11, w = P.yaw + (Math.random() - 0.5) * 2.4, x = P.x + Math.sin(w) * r, z = P.z + Math.cos(w) * r; A[i * 4] = x; A[i * 4 + 1] = ground(x, z) + 0.035; A[i * 4 + 2] = z; } A[i * 4 + 3] = this.life[i]; } this.sp.needsUpdate = true;
  }
}

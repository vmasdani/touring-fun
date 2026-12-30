// The sky as a mix of layers. Every layer is one of four pictures (three photos and a painted night) with its own turn, colour and strength, so any sky can fade
// into any other without loading or rebuilding anything. The light that the sky throws on the world is mixed the same way from prepared maps, one per layer.
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { nightSky } from './lampu.js';
import { garap } from './muat.js';
import { H as HEMAT } from './hemat.js';
import { kecilLangit } from './tekstur.js';
const FOTO = ['cerah', 'mendung', 'senja', 'malam'], PI2 = Math.PI * 2;
// picture, mirrored, sunless: cerah to malam are the fixed skies; biru = the clear photo with its painted-in sun held down, barat = sunset in the west, timur = the same mirrored for sunrise in the east
export const LAPIS = { cerah: [0], mendung: [1], senja: [2], malam: [3], biru: [0, 0, 1], barat: [2], timur: [2, 1] }, NL = Object.keys(LAPIS).length, NAMA = Object.keys(LAPIS);
const F = THREE.DataUtils.fromHalfFloat, T = THREE.DataUtils.toHalfFloat;
// warm afterglow of the evening photo, k = how much at a point (the same painting as setWeather in ../world.js)
const HANGAT = [1.1, -0.08, -0.62];
// what the light needs to know about a picture: mean brightness, mean colour, colour at the horizon, where the sun is
function ukur(d, W, H, senja) {
  let mx = 0; if (senja) { let m = 0; const y = Math.floor(H * 0.47); for (let x = 0; x < W; x += 4) { const v = F(d[(y * W + x) * 4]); if (v > m) { m = v; mx = x; } } }
  const px = (x, y) => { const i = (y * W + x) * 4, c = [F(d[i]), F(d[i + 1]), F(d[i + 2])]; if (senja && y >= Math.floor(H * 0.2) && y < H * 0.56) { const el = Math.max(0, 0.5 - y / H) * 180, az = 0.5 + 0.5 * Math.cos(((x - mx) / W) * PI2), k = Math.exp(-el / 17) * (0.35 + 0.65 * az * az); for (let j = 0; j < 3; j++) c[j] *= 1 + HANGAT[j] * k; } return c; };
  const sum = [0, 0, 0], hz = [0, 0, 0]; let ws = 0, best = 0, bx = 0, by = 0, hn = 0;
  for (let y = 0; y < H / 2; y += 4) { const th = ((y + 0.5) / H) * Math.PI, wt = Math.sin(th) * Math.cos(th); for (let x = 0; x < W; x += 4) { const c = px(x, y), l = c[0] + c[1] + c[2]; if (l > best) { best = l; bx = x; by = y; } const k = Math.min(1, 24 / Math.max(l, 0.001)); for (let j = 0; j < 3; j++) sum[j] += c[j] * wt * k; ws += wt; } }
  for (let y = Math.floor(H * 0.462); y < H * 0.492; y += 3) for (let x = 0; x < W; x += 8) { const c = px(x, y); for (let j = 0; j < 3; j++) hz[j] += c[j]; hn++; }
  const avg = sum.map((v) => v / ws), L = (avg[0] + avg[1] + avg[2]) / 3, cap = T(L * 9); for (let i = 0; i < d.length; i++) if (d[i] > cap && (i & 3) !== 3) d[i] = cap; // the directional light supplies the sun
  return { L, avg: avg.map((v) => v / L), hz: hz.map((v) => v / hn / L), bu: bx / W, el: Math.max(0.28, Math.PI / 2 - (by / H) * Math.PI), mu: mx / W };
}
const quad = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const m = new THREE.Mesh(g); m.frustumCulled = false; return m; };
export class Langit {
  constructor(scene, renderer) { this.scene = scene; this.r = renderer; this.info = {}; this.G = Array.from({ length: NL }, () => new THREE.Vector4()); this.seen = new Float32Array(NL * 3).fill(-1); }
  // loads and measures the pictures, builds the dome and one light map per layer; behind the loading screen
  load() { return (this.ready ||= this.muat()); }
  async muat() {
    const [a, b, c] = await Promise.all(['cerah', 'mendung', 'senja'].map((n) => new RGBELoader().loadAsync('assets/sky/' + n + '.hdr'))); await garap('langit'); const I = b.image, n = new THREE.DataTexture(I.data.slice(), I.width, I.height, THREE.RGBAFormat, THREE.HalfFloatType); nightSky(n.image.data, I.width, I.height); n.flipY = b.flipY;
    const S = [a, b, c, n]; S.forEach((t, i) => { this.info[FOTO[i]] = ukur(t.image.data, t.image.width, t.image.height, i === 2); kecilLangit(t, HEMAT.langit); t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; });
    const q = this.info; q.biru = q.cerah; q.barat = q.timur = q.senja; const putar = (u, want) => u - 0.75 + want / PI2; // turns a picture so that the point u of it stands at the compass angle want (0 = north = +z, a quarter turn = west = +x)
    this.sh = { cerah: putar(q.cerah.bu, 2.2), mendung: putar(q.mendung.bu, 2.2), senja: putar(q.senja.bu, 0.35), malam: putar(q.malam.bu, 2.2), biru: putar(q.cerah.bu, Math.PI), barat: 0.165, timur: 0.665 }; this.putar = putar;
    const u = (this.u = { G: { value: this.G }, uM: { value: new THREE.Vector3(q.senja.mu, 0.665, 0.665) }, uL: { value: q.cerah.L }, uB: { value: 1 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uC: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3() }, uK: { value: 0 } }); /* uD: colour of the low sun's disc, uK: how much of the disc shows (both set in waktu.js) */ S.forEach((t, i) => { u['S' + i] = { value: t }; });
    const baris = NAMA.map((k, i) => { const [f, mir, redam] = LAPIS[k]; return `if(G[${i}].x+G[${i}].y+G[${i}].z>0.){ float x=${mir ? `G[${i}].w-u` : `u+G[${i}].w`}; vec3 q=textureLod(S${f},vec2(x,v),0.).rgb; ${f === 2 ? `q*=1.+HANGAT*hangat(x-uM[${i === 2 ? 0 : i - 4}],v);` : ''} ${redam ? 'q=redam(q);' : ''} ${f === 3 ? 'q=mix(min(q,vec3(.075,.08,.095)),q,uB);' : ''} c+=q*G[${i}].xyz; }`; }).join('\n');
    this.dome = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, fog: false,
      vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position.z=gl_Position.w; }',
      fragmentShader: `uniform vec4 G[${NL}]; uniform sampler2D S0,S1,S2,S3; uniform vec3 uM,uSun,uC,uD; uniform float uL,uB,uK; /* uB: stars and moon come out only when the dusk is over */ varying vec3 vD; const vec3 HANGAT=vec3(${HANGAT});
        float hangat(float x,float v){ float a=.5+.5*cos(x*6.28319), y=1.-v; return exp(-max(0.,.5-y)*180./17.)*(.35+.65*a*a)*step(.2,y)*step(y,.56); }
        vec3 redam(vec3 q){ float l=dot(q,vec3(.3333))/uL, m=1.45; return l>m?q*(m+(1.-exp(-(l-m)/1.1))*1.1)/l:q; }
        void main(){ vec3 d=normalize(vD), c=vec3(0.); float u=atan(d.z,d.x)*.1591549+.5, v=asin(clamp(d.y,-1.,1.))*.3183099+.5;
        ${baris}
        if(uC.x+uC.y+uC.z>0.){ float a=max(0.,dot(d,uSun)); float s=1.-smoothstep(.02,.45,uSun.y), r=1.-smoothstep(.02,.24,uSun.y), up=smoothstep(-.02,.01,d.y); /* r: the sun is low. It is then a larger disc with a wider glow, deep orange at the horizon and yellow a little higher, so that a sunrise and a sunset read as such. The disc takes the place of the sky behind it: added to that bright sky it would bleach to white. Higher up (w = 0) it is the small white disc again */
        float w=smoothstep(0.,.3,r), m=smoothstep(mix(.99972,.99915,r),mix(.99986,.99932,r),a)*up, k=m*w*uK; c+=uC*(16.*m*(1.-w)+(1.-k)*(((1.3-1.1*r)*pow(a,1200.)+(.3+.55*r)*pow(a,60.)+.5*r*pow(a,400.))*up+(.06+.26*s)*pow(a,7.)*smoothstep(-.1,.05,d.y))); c=mix(c,mix(uD*vec3(2.9,11.,18.),uD,smoothstep(.4,1.,r)),k); }
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        }` })); this.dome.frustumCulled = false; this.dome.matrixAutoUpdate = false; this.dome.renderOrder = 50; // drawn after everything solid, only where the sky is really seen
    // light maps: each layer alone, then the mix that the materials look at
    const room = new THREE.Scene(), pm = new THREE.PMREMGenerator(this.r); if (HEMAT.kubus !== 256) pm._setSize = () => THREE.PMREMGenerator.prototype._setSize.call(pm, HEMAT.kubus); room.add(this.dome); this.E = NAMA.map((k, i) => { this.G.forEach((g, j) => { const e = j === i ? 1 : 0; g.set(e, e, e, this.sh[NAMA[j]]); }); return pm.fromScene(room, 0, 0.1, 10).texture; }); pm.dispose();
    const { width: w, height: h } = this.E[0].image, rt = (this.rt = new THREE.WebGLRenderTarget(w, h, { magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false })); rt.texture.mapping = THREE.CubeUVReflectionMapping; rt.texture.name = 'langit';
    const ue = { G: { value: this.G } }; this.E.forEach((t, i) => { ue['E' + i] = { value: t }; }); this.q = quad(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.q.material = new THREE.ShaderMaterial({ uniforms: ue, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending, vertexShader: 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `uniform vec4 G[${NL}]; ${NAMA.map((_, i) => `uniform sampler2D E${i};`).join('')} varying vec2 vUv; void main(){ vec3 c=vec3(0.); ${NAMA.map((_, i) => `if(G[${i}].x+G[${i}].y+G[${i}].z>0.) c+=textureLod(E${i},vUv,0.).rgb*G[${i}].xyz;`).join(' ')} gl_FragColor=vec4(c,1.); }` });
    this.scene.background = null; this.scene.backgroundRotation.set(0, 0, 0); this.scene.environmentRotation.set(0, 0, 0); this.scene.add(this.dome); this.scene.environment = rt.texture;
  }
  // after G has been set. The light map is only mixed again once it would differ by half a percent
  segar() {
    let s = 0, d = 0; const O = this.seen; this.G.forEach((g, i) => { s += g.x + g.y + g.z; d += Math.abs(g.x - O[i * 3]) + Math.abs(g.y - O[i * 3 + 1]) + Math.abs(g.z - O[i * 3 + 2]); }); if (d < 0.005 * s) return;
    this.G.forEach((g, i) => { O[i * 3] = g.x; O[i * 3 + 1] = g.y; O[i * 3 + 2] = g.z; }); const r = this.r, t = r.getRenderTarget(); r.setRenderTarget(this.rt); r.render(this.q, this.cam); r.setRenderTarget(t); this.mixes = (this.mixes || 0) + 1;
  }
}

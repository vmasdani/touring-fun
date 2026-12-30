// Picture finishing for the "Grafik" setting. rendah = the scene, sharpened (and blurred at speed), nothing else. sedang = bloom, a colour grade per weather
// and a vignette. tinggi = the same plus ambient occlusion from the depth buffer.
// Motion blur (setBlur, gerak) works at every level: at speed the picture smears away from the point the bike rides toward, more toward the edges.
// It costs nothing below that speed.
// Every level draws the scene into a target with few samples (SAMPEL) and sharpens it in the pass that puts it on the screen. The canvas itself has no samples (main.js): nothing but that last pass is drawn there, and paying for both is waste.
// The player's bike and rider stay sharp: their materials have the define SHARP, which makes the brightness in alpha negative (main.js tajam).
// Every material here tone maps itself, and three.js mixes the fog after that, in screen colours; the look of the far slopes depends on it.
// So the scene is drawn into the target exactly like it is drawn to the screen (isXRRenderTarget makes three.js keep tone mapping and sRGB
// per material) and the finishing works on those screen colours. How bright a pixel really was travels in the alpha channel, as 1 + brightness.
import * as THREE from 'three';
import { detail } from './rinci.js';
import { vegU } from '../veg.js';
import { H } from './hemat.js';
const SAMPEL = H.sampel; vegU.uStep.value = SAMPEL || 1; // samples per pixel of the scene target at every level (4 cost 3 to 4 ms more); the leaves must know it
const C = THREE.ShaderChunk; // the 8 bit target of rendah cuts off alpha above 1, so it is not changed by this. Things that shine by themselves (lit signs, windows) count three times. OPAQUE: not for blended or cut-out materials
C.tonemapping_fragment = C.tonemapping_fragment.replace('gl_FragColor.rgb = toneMapping', '#ifdef OPAQUE\n\tgl_FragColor.a = 1. + min(max(gl_FragColor.r, max(gl_FragColor.g, gl_FragColor.b)) * toneMappingExposure, 24.);\n\t#ifdef STANDARD\n\tgl_FragColor.a += 2. * toneMappingExposure * max(totalEmissiveRadiance.r, max(totalEmissiveRadiance.g, totalEmissiveRadiance.b));\n\t#endif\n\t#endif\n\tgl_FragColor.rgb = toneMapping');
C.fog_fragment = C.fog_fragment.replace('\n#endif', '\n\t#endif').replace(/#endif\s*$/, '#ifdef OPAQUE\n\tgl_FragColor.a = mix(gl_FragColor.a, 1., fogFactor);\n\t#endif\n#endif');
C.fog_fragment += '\n#if defined( SHARP ) && defined( OPAQUE )\n\tgl_FragColor.a = -gl_FragColor.a;\n#endif'; // after the fog: the last thing that writes alpha. Readers of the brightness take abs(); an 8 bit target keeps 0 for sharp and 1 for the rest
export const LEVELS = ['rendah', 'sedang', 'tinggi'];
// glow: brightness (1 = about white) where bloom begins, amount; tint, saturation, contrast (0 = none), vignette
// gelap, terang: what the dark and the light parts of the picture are multiplied with (split tone, cool shadows and warm highlights), batas: the brightness on the screen (0..1) in the middle between the two.
// Only the balance of red, green and blue changes, so black stays black and a pure red or green keeps its hue. Things that shine by themselves are left out
export const GRADE = {
  cerah: { th: 4, k: 0.5, tint: [1.012, 1, 0.978], sat: 1.08, con: 0.1, vig: 0.16, gelap: [0.98, 1, 1.025], terang: [1.012, 1, 0.98], batas: 0.42 }, mendung: { th: 4, k: 0.5, tint: [1, 1, 1.005], sat: 1.05, con: 0.08, vig: 0.15, gelap: [0.975, 1, 1.03], terang: [1.01, 1, 0.985], batas: 0.42 }, kabut: { th: 3, k: 0.5, tint: [1, 1, 1.005], sat: 1.04, con: 0.05, vig: 0.15, gelap: [0.975, 1, 1.03], terang: [1.01, 1, 0.985], batas: 0.42 },
  hujan: { th: 3, k: 0.55, tint: [0.985, 1, 1.015], sat: 1, con: 0.08, vig: 0.2, gelap: [0.96, 1, 1.04], terang: [1, 1, 1], batas: 0.4 }, senja: { th: 2.2, k: 0.6, tint: [1.02, 1, 0.975], sat: 1.08, con: 0.08, vig: 0.2, gelap: [0.93, 1, 1.07], terang: [1.06, 1, 0.9], batas: 0.38 }, malam: { th: 1.4, k: 0.55, tint: [0.99, 1, 1.02], sat: 1.05, con: 0.05, vig: 0.2, gelap: [0.93, 1, 1.07], terang: [1.04, 1, 0.94], batas: 0.36 },
  emas: { th: 2.8, k: 0.6, tint: [1.012, 1, 0.98], sat: 1.12, con: 0.12, vig: 0.18, gelap: [0.93, 1, 1.07], terang: [1.075, 1, 0.87], batas: 0.38 }, /* golden hour */ biru: { th: 1.7, k: 0.6, tint: [0.99, 1, 1.02], sat: 1.08, con: 0.08, vig: 0.2, gelap: [0.92, 1, 1.08], terang: [1.05, 1, 0.93], batas: 0.36 }, // blue hour
};
// the eye in a tunnel by day: how much brighter the picture gets there (0 = off), seconds to get used to the dark, seconds of glare after leaving. Not measured from the picture: so nothing pumps when the camera turns, and an open road is not touched
export const SILAU = [0.45, 0.8, 0.9];
const vs = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', U = (o) => Object.fromEntries(Object.entries(o).map(([k, value]) => [k, { value }]));
const pass = (uniforms, fragmentShader, o = {}) => new THREE.ShaderMaterial({ uniforms: U(uniforms), vertexShader: vs, fragmentShader: 'varying vec2 vUv; ' + fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending, ...o });
const N = 4; // size of the bloom pyramid, from a quarter of the picture downwards
// motion blur. bl: the point the picture streams away from (xy), the smear at the edge as a share of the distance to that point (z; 0 = off), width / height (w).
// What lies above that point is mostly far away (sky, hills, the tops of the trees) and counts as nearer to it than it is. Six taps along the line through that point, shifted per pixel so that the steps do not show; taps that hit the sharp bike do not count, so it leaves no ghost on the road.
// sharpening of the scene picture, in the last pass: strength at full size, strength at render scale 0.6, how far a pixel may go beyond the darkest and the brightest of its neighbours (0..1; more = crisper, but light and dark lines beside edges)
export const TAJAM = [0.35, 0.9, 0.02];
// From the pixel and its four neighbours, on green alone (most of the brightness), added to all three colours, so no edge changes its hue. Nothing for steps below about 3 in 255 (dither, grain), less and less where the contrast is high already (wires, cables, letters), nothing where the motion blur smears.
const SHARPEN = 'uniform vec2 sh; vec3 sharpen(sampler2D t,vec3 c,float k){ if(k<=0.) return c; ivec2 i=ivec2(gl_FragCoord.xy),m=textureSize(t,0)-1; vec4 n=min(vec4(texelFetch(t,ivec2(max(i.x-1,0),i.y),0).g,texelFetch(t,ivec2(min(i.x+1,m.x),i.y),0).g,texelFetch(t,ivec2(i.x,max(i.y-1,0)),0).g,texelFetch(t,ivec2(i.x,min(i.y+1,m.y)),0).g),1.); float e=c.g,lo=min(e,min(min(n.x,n.y),min(n.z,n.w))),hi=max(e,max(max(n.x,n.y),max(n.z,n.w))),r=hi-lo; k*=smoothstep(.012,.05,r)*(1.-smoothstep(.08,.35,r)); return clamp(c+clamp(e+k*(e-dot(n,vec4(.25))),lo-sh.y,hi+sh.y)-e,0.,1.); } ';
const SMEAR = SHARPEN + 'uniform vec4 bl; vec3 smear(sampler2D t,vec4 q,vec3 c){ if(bl.z<=0.||q.a<.5) return sharpen(t,c,sh.x); vec2 d=vUv-bl.xy; float m=bl.z*smoothstep(.12,.85,length(d*vec2(bl.w,d.y>0.?.55:1.))); if(m<.003) c=sharpen(t,c,sh.x*(1.-smoothstep(.0005,.003,m))); if(m<.002) return c; float n=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))),w=1.; vec3 s=c; for(int i=0;i<6;i++){ vec4 p=textureLod(t,vUv-d*m*((float(i)+n)/6.-.5),0.); float k=step(.5,p.a); s+=min(p.rgb,1.)*k; w+=k; } return s/w; } ';
export class Pasca {
  constructor(renderer) {
    this.r = renderer; this.level = 'rendah'; this.size = new THREE.Vector2(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); this.quad = new THREE.Mesh(g); this.quad.frustumCulled = false;
    const px = () => new THREE.Vector2();
    // bright parts: 4 bilinear samples cover the 16 pixels of the quarter size; also the rare values above 1 where glows add up
    this.mPick = pass({ t: null, px: px(), th: 4 }, 'uniform sampler2D t; uniform vec2 px; uniform float th; vec4 f(vec2 o){ vec4 c=texture2D(t,vUv+o*px); float e=max(smoothstep(th,th*2.5,abs(c.a)-1.),.6*smoothstep(1.02,1.8,max(c.r,max(c.g,c.b)))); vec3 b=min(c.rgb,1.); b*=b*e; return vec4(b,1.)/(1.+dot(b,vec3(.33))); } void main(){ vec4 s=f(vec2(-1.))+f(vec2(1.,-1.))+f(vec2(-1.,1.))+f(vec2(1.)); gl_FragColor=vec4(s.rgb/s.a,1.); }');
    this.mDown = pass({ t: null, px: px() }, 'uniform sampler2D t; uniform vec2 px; void main(){ vec3 s=texture2D(t,vUv).rgb*4.; for(int i=0;i<4;i++) s+=texture2D(t,vUv+px*vec2(i<2?-1.:1.,i==0||i==2?-1.:1.)).rgb; gl_FragColor=vec4(s/8.,1.); }');
    this.mUp = pass({ t: null, px: px(), k: 1 }, 'uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 d=vec2(i<2?-1.:1.,i==0||i==2?-1.:1.); s+=texture2D(t,vUv+px*d*.5).rgb*2.+texture2D(t,vUv+px*vec2(i<2?d.x:0.,i<2?0.:d.x)*(i==1||i==3?-1.:1.)).rgb; } gl_FragColor=vec4(s/12.*k,1.); }', { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation });
    // occlusion from depth only, so it also fits the plant cards, instanced vehicles and skinned people: no second drawing of the scene.
    const depth = 'uniform highp sampler2D tD; uniform vec4 pr; float Z(vec2 u){ return pr.z/(textureLod(tD,u,0.).x*pr.w-1.); } vec3 V(vec2 u,float z){ return vec3((u*2.-1.)*pr.xy*z,-z); }'; // pr: half size of the view at 1 m, two numbers for depth -> metres
    this.mAO = pass({ tD: null, pr: new THREE.Vector4(), px: px() }, depth + `uniform vec2 px; void main(){ float z=Z(vUv); if(z>70.){ gl_FragColor=vec4(1.,z,0.,1.); return; } vec3 P=V(vUv,z);
      float l=Z(vUv-vec2(px.x,0.)),r=Z(vUv+vec2(px.x,0.)),b=Z(vUv-vec2(0.,px.y)),t=Z(vUv+vec2(0.,px.y)); vec3 dx=abs(l-z)<abs(r-z)?P-V(vUv-vec2(px.x,0.),l):V(vUv+vec2(px.x,0.),r)-P, dy=abs(b-z)<abs(t-z)?P-V(vUv-vec2(0.,px.y),b):V(vUv+vec2(0.,px.y),t)-P; vec3 n=normalize(cross(dx,dy));
      float R=.55+z*.012, q=min(R/(z*pr.y*2.),.12), a=6.2832*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))), s=0.; vec2 as=vec2(pr.y/pr.x,1.)*q;
      for(int i=0;i<8;i++){ float k=(float(i)+.5)/8.; vec2 u=vUv+vec2(cos(a),sin(a))*as*k; a+=2.4; vec3 v=V(u,Z(u))-P; float d=dot(v,v); s+=max(0.,dot(v,n)-.02-z*.004)/(d+.03)*max(0.,1.-d/(R*R))*R; }
      gl_FragColor=vec4(mix(clamp(1.-s*.62,0.,1.),1.,smoothstep(35.,70.,z)),z,0.,1.); }`);
    this.mBlur = pass({ t: null, px: px() }, 'uniform sampler2D t; uniform vec2 px; void main(){ vec2 c=texture2D(t,vUv).xy; float s=0.,w=0.; for(int y=0;y<4;y++) for(int x=0;x<4;x++){ vec2 q=textureLod(t,vUv+(vec2(x,y)-1.5)*px,0.).xy; float k=max(.001,1.-abs(q.y-c.y)*8./(.4+c.y*.1)); s+=q.x*k; w+=k; } gl_FragColor=vec4(s/w,c.y,0.,1.); }');
    this.mOut = pass({ t: null, tB: null, tA: null, tD: null, pr: new THREE.Vector4(), pa: px(), bk: 0.5, ad: 0, tint: new THREE.Vector3(1, 1, 1), g: new THREE.Vector4(1, 0, 0, 0.4), ge: new THREE.Vector3(1, 1, 1), te: new THREE.Vector3(1, 1, 1), bl: new THREE.Vector4(0.5, 0.5, 0, 1), sh: px() }, depth + SMEAR + `uniform sampler2D t,tB,tA; uniform vec2 pa; uniform float bk,ad; uniform vec3 tint,ge,te; uniform vec4 g; void main(){ vec4 q=texture2D(t,vUv); vec3 c=smear(t,q,min(q.rgb,1.));
      #ifdef AO
      float z=Z(vUv); if(z<70.){ vec2 f=vUv/pa-.5,i=(floor(f)+.5)*pa; f=fract(f); float s=0.,w=0.; for(int k=0;k<4;k++){ vec2 o=vec2(k==1||k==3?1.:0.,k>1?1.:0.),e=mix(1.-f,f,o); vec2 v=textureLod(tA,i+o*pa,0.).xy; float m=(e.x*e.y+.01)*max(.002,1.-abs(v.y-z)*8./(.4+z*.1)); s+=v.x*m; w+=m; } c*=mix(s/w,1.,max(smoothstep(1.,3.,abs(q.a)-1.),smoothstep(.8,1.05,max(q.r,max(q.g,q.b))))); }
      #endif
      vec3 b=sqrt(texture2D(tB,vUv).rgb*bk); c=1.-(1.-c)*(1.-min(b,1.)); if(ad>0.) c=1.-pow(1.-c,vec3(1.+ad));
      c*=tint; float y=dot(c,vec3(.299,.587,.114)); c=clamp(mix(vec3(y),c,g.x),0.,1.); c=mix(c,c*c*(3.-2.*c),g.y); c*=mix(mix(ge,te,smoothstep(g.w-.3,g.w+.3,y)),vec3(1.),smoothstep(2.5,4.5,abs(q.a)-1.)); vec2 v=vUv-.5; c*=1.-g.z*smoothstep(.12,.62,dot(v,v)*1.25);
      gl_FragColor=vec4(c+(fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5)/255.,1.); }`);
    this.mGerak = pass({ t: null, bl: this.mOut.uniforms.bl.value, sh: this.mOut.uniforms.sh.value }, SMEAR + 'uniform sampler2D t; void main(){ vec4 q=texture2D(t,vUv); gl_FragColor=vec4(smear(t,q,q.rgb),1.); }'); // rendah: sharpening and blur alone
    this.bl = this.mOut.uniforms.bl.value; this.blur = false; this.weather('cerah');
  }
  setBlur(on) { on = !!on; if (on !== this.blur) { this.blur = on; this.bl.z = 0; } }
  // called for every picture: k 0..1 how strong, (x, y) the point the bike rides toward in the picture (0..1, may lie outside)
  gerak(k, x = 0.5, y = 0.5) { this.bl.set(x, y, this.blur ? k * 0.1 : 0, this.size.y ? this.size.x / this.size.y : 1.78); }
  weather(k) { const g = GRADE[k] || GRADE.mendung, u = this.mOut.uniforms; this.mPick.uniforms.th.value = g.th; u.bk.value = g.k; u.tint.value.set(...g.tint); u.g.value.set(g.sat, g.con, g.vig, g.batas); u.ge.value.set(...g.gelap); u.te.value.set(...g.terang); }
  atur(v, o) { const u = this.mOut.uniforms; this.mPick.uniforms.th.value = v[o]; u.bk.value = v[o + 1]; u.tint.value.set(v[o + 2], v[o + 3], v[o + 4]); u.g.value.set(v[o + 5], v[o + 6], v[o + 7], v[o + 14]); u.ge.value.fromArray(v, o + 8); u.te.value.fromArray(v, o + 11); } // the same from fifteen numbers, for running time (waktu.js)
  // the eye, for every picture: gelap 0..1 = how dark it is around the rider for the hour (a tunnel at noon 1, at night 0)
  mata(dt, gelap) { const a = (this.silau ??= 0); this.silau = a + (gelap - a) * (1 - Math.exp(-dt / SILAU[gelap > a ? 1 : 2])); if (this.silau < 0.004) this.silau = 0; this.mOut.uniforms.ad.value = SILAU[0] * this.silau; }
  // additive glows must not add their alpha to the brightness channel; the colours stay the same
  mend(scene) { scene.traverse((o) => { for (const m of [o.material].flat()) if (m?.blending === THREE.AdditiveBlending && !m.premultipliedAlpha) Object.assign(m, { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }); }); }
  setLevel(k) { this.level = LEVELS.includes(k) ? k : 'rendah'; detail(this.level); this.free(); }
  free() { for (const t of this.all || []) { t.depthTexture?.dispose(); t.dispose(); } this.all = null; }
  make(w, h) {
    this.free(); const all = (this.all = []), ao = this.level === 'tinggi', T = (x, y, o = {}) => { const t = new THREE.WebGLRenderTarget(Math.max(1, x), Math.max(1, y), { type: THREE.HalfFloatType, depthBuffer: false, ...o }); all.push(t); return t; };
    if (this.level === 'rendah') { (this.main = T(w, h, { type: THREE.UnsignedByteType, internalFormat: 'RGBA8', samples: SAMPEL, depthBuffer: true, colorSpace: THREE.SRGBColorSpace })).isXRRenderTarget = true; return; } // 8 bit: 2 to 3 ms cheaper than half float with 2 samples. RGBA8 by name: for a target like this three.js gives the multisample buffer a linear format and the texture an sRGB one, and the picture stays black
    const m = (this.main = T(w, h, { samples: SAMPEL, depthBuffer: true, resolveDepthBuffer: ao, colorSpace: THREE.SRGBColorSpace })); m.isXRRenderTarget = true; if (ao) { m.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); m.depthTexture.format = THREE.DepthFormat; }
    this.B = []; for (let i = 0; i < N; i++) this.B.push(T(w >> (i + 2), h >> (i + 2))); if (ao) { const o = { format: THREE.RGFormat }; this.A = [T(w >> 1, h >> 1, o), T(w >> 1, h >> 1, o)]; } this.mOut.defines = ao ? { AO: 1 } : {}; this.mOut.needsUpdate = true;
  }
  blit(m, to) { this.quad.material = m; this.r.setRenderTarget(to); this.r.render(this.quad, this.cam); }
  render(scene, camera) {
    if (H.langsung) { this.r.getDrawingBufferSize(this.size); this.r.setRenderTarget(null); this.r.render(scene, camera); return; } // Ultra ringan (hemat.js): the canvas itself, nothing after it
    const r = this.r, penuh = Math.min(1, r.getPixelRatio() / (globalThis.devicePixelRatio || 1)); this.mOut.uniforms.sh.value.set(THREE.MathUtils.mapLinear(Math.max(0.6, penuh), 1, 0.6, TAJAM[0], TAJAM[1]), TAJAM[2]);
    r.getDrawingBufferSize(this.size); const w = this.size.x, h = this.size.y; if (!this.all || this.main.width !== w || this.main.height !== h) this.make(w, h);
    r.setRenderTarget(this.main); r.render(scene, camera); const auto = r.info.autoReset, clear = r.autoClear; r.info.autoReset = r.autoClear = false; const B = this.B; // the counters keep showing the scene
    if (this.level === 'rendah') { this.mGerak.uniforms.t.value = this.main.texture; this.blit(this.mGerak, null); r.info.autoReset = auto; r.autoClear = clear; return; }
    if (this.level === 'tinggi') { const f = camera.far, n = camera.near, y = Math.tan((camera.fov * Math.PI) / 360) / camera.zoom, A = this.A; for (const m of [this.mAO, this.mOut]) { m.uniforms.pr.value.set(y * camera.aspect, y, -n, (f - n) / f); m.uniforms.tD.value = this.main.depthTexture; } this.mAO.uniforms.px.value.set(1 / w, 1 / h); this.blit(this.mAO, A[0]); this.mBlur.uniforms.t.value = A[0].texture; this.mBlur.uniforms.px.value.set(1 / A[0].width, 1 / A[0].height); this.blit(this.mBlur, A[1]); this.mOut.uniforms.tA.value = A[1].texture; this.mOut.uniforms.pa.value.set(1 / A[0].width, 1 / A[0].height); }
    this.mPick.uniforms.t.value = this.main.texture; this.mPick.uniforms.px.value.set(1 / w, 1 / h); this.blit(this.mPick, B[0]);
    for (let i = 1; i < N; i++) { this.mDown.uniforms.t.value = B[i - 1].texture; this.mDown.uniforms.px.value.set(1 / B[i - 1].width, 1 / B[i - 1].height); this.blit(this.mDown, B[i]); }
    for (let i = N - 1; i > 0; i--) { this.mUp.uniforms.t.value = B[i].texture; this.mUp.uniforms.px.value.set(1 / B[i].width, 1 / B[i].height); this.blit(this.mUp, B[i - 1]); }
    this.mOut.uniforms.t.value = this.main.texture; this.mOut.uniforms.tB.value = B[0].texture; this.blit(this.mOut, null); r.info.autoReset = auto; r.autoClear = clear;
  }
  // milliseconds for one picture including the graphics chip: reading one pixel waits until it is done
  measure(scene, camera, n = 8, awal = 2) { const g = this.r.getContext(), b = new Uint8Array(4), one = () => { this.render(scene, camera); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, b); }; for (let i = 0; i < awal; i++) one(); const t = performance.now(); for (let i = 0; i < n; i++) one(); return (performance.now() - t) / n; }
}

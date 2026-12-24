// Picture finishing for the "Grafik" setting. rendah = drawn straight to the screen, as always. sedang = bloom, a colour grade per weather
// and a vignette. tinggi = the same plus ambient occlusion from the depth buffer.
// Every material here tone maps itself, and three.js mixes the fog after that, in screen colours; the look of the far slopes depends on it.
// So the scene is drawn into the target exactly like it is drawn to the screen (isXRRenderTarget makes three.js keep tone mapping and sRGB
// per material) and the finishing works on those screen colours. How bright a pixel really was travels in the alpha channel, as 1 + brightness.
import * as THREE from 'three';
import { detail } from './rinci.js';
const C = THREE.ShaderChunk; // on the screen alpha above 1 is cut off, so rendah is not changed by this. Things that shine by themselves (lit signs, windows) count three times. OPAQUE: not for blended or cut-out materials
C.tonemapping_fragment = C.tonemapping_fragment.replace('gl_FragColor.rgb = toneMapping', '#ifdef OPAQUE\n\tgl_FragColor.a = 1. + min(max(gl_FragColor.r, max(gl_FragColor.g, gl_FragColor.b)) * toneMappingExposure, 24.);\n\t#ifdef STANDARD\n\tgl_FragColor.a += 2. * toneMappingExposure * max(totalEmissiveRadiance.r, max(totalEmissiveRadiance.g, totalEmissiveRadiance.b));\n\t#endif\n\t#endif\n\tgl_FragColor.rgb = toneMapping');
C.fog_fragment = C.fog_fragment.replace('\n#endif', '\n\t#endif').replace(/#endif\s*$/, '#ifdef OPAQUE\n\tgl_FragColor.a = mix(gl_FragColor.a, 1., fogFactor);\n\t#endif\n#endif');
export const LEVELS = ['rendah', 'sedang', 'tinggi'];
// glow: brightness (1 = about white) where bloom begins, amount; tint, saturation, contrast (0 = none), vignette
export const GRADE = {
  cerah: { th: 4, k: 0.5, tint: [1.012, 1, 0.978], sat: 1.08, con: 0.1, vig: 0.16 }, mendung: { th: 4, k: 0.5, tint: [1, 1, 1.005], sat: 1.05, con: 0.08, vig: 0.15 }, kabut: { th: 3, k: 0.5, tint: [1, 1, 1.005], sat: 1.04, con: 0.05, vig: 0.15 },
  hujan: { th: 3, k: 0.55, tint: [0.985, 1, 1.015], sat: 1, con: 0.08, vig: 0.2 }, senja: { th: 2.2, k: 0.6, tint: [1.02, 1, 0.975], sat: 1.08, con: 0.08, vig: 0.2 }, malam: { th: 1.4, k: 0.55, tint: [0.99, 1, 1.02], sat: 1.05, con: 0.05, vig: 0.2 },
};
const vs = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', U = (o) => Object.fromEntries(Object.entries(o).map(([k, value]) => [k, { value }]));
const pass = (uniforms, fragmentShader, o = {}) => new THREE.ShaderMaterial({ uniforms: U(uniforms), vertexShader: vs, fragmentShader: 'varying vec2 vUv; ' + fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending, ...o });
const N = 4; // size of the bloom pyramid, from a quarter of the picture downwards
export class Pasca {
  constructor(renderer) {
    this.r = renderer; this.level = 'rendah'; this.size = new THREE.Vector2(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); this.quad = new THREE.Mesh(g); this.quad.frustumCulled = false;
    const px = () => new THREE.Vector2();
    // bright parts: 4 bilinear samples cover the 16 pixels of the quarter size; also the rare values above 1 where glows add up
    this.mPick = pass({ t: null, px: px(), th: 4 }, 'uniform sampler2D t; uniform vec2 px; uniform float th; vec4 f(vec2 o){ vec4 c=texture2D(t,vUv+o*px); float e=max(smoothstep(th,th*2.5,c.a-1.),.6*smoothstep(1.02,1.8,max(c.r,max(c.g,c.b)))); vec3 b=min(c.rgb,1.); b*=b*e; return vec4(b,1.)/(1.+dot(b,vec3(.33))); } void main(){ vec4 s=f(vec2(-1.))+f(vec2(1.,-1.))+f(vec2(-1.,1.))+f(vec2(1.)); gl_FragColor=vec4(s.rgb/s.a,1.); }');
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
    this.mOut = pass({ t: null, tB: null, tA: null, tD: null, pr: new THREE.Vector4(), pa: px(), bk: 0.5, tint: new THREE.Vector3(1, 1, 1), g: new THREE.Vector4(1, 0, 0, 0) }, depth + `uniform sampler2D t,tB,tA; uniform vec2 pa; uniform float bk; uniform vec3 tint; uniform vec4 g; void main(){ vec4 q=texture2D(t,vUv); vec3 c=min(q.rgb,1.);
      #ifdef AO
      float z=Z(vUv); if(z<70.){ vec2 f=vUv/pa-.5,i=(floor(f)+.5)*pa; f=fract(f); float s=0.,w=0.; for(int k=0;k<4;k++){ vec2 o=vec2(k==1||k==3?1.:0.,k>1?1.:0.),e=mix(1.-f,f,o); vec2 v=textureLod(tA,i+o*pa,0.).xy; float m=(e.x*e.y+.01)*max(.002,1.-abs(v.y-z)*8./(.4+z*.1)); s+=v.x*m; w+=m; } c*=mix(s/w,1.,max(smoothstep(1.,3.,q.a-1.),smoothstep(.8,1.05,max(q.r,max(q.g,q.b))))); }
      #endif
      vec3 b=sqrt(texture2D(tB,vUv).rgb*bk); c=1.-(1.-c)*(1.-min(b,1.));
      c*=tint; float y=dot(c,vec3(.299,.587,.114)); c=clamp(mix(vec3(y),c,g.x),0.,1.); c=mix(c,c*c*(3.-2.*c),g.y); vec2 v=vUv-.5; c*=1.-g.z*smoothstep(.12,.62,dot(v,v)*1.25);
      gl_FragColor=vec4(c+(fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5)/255.,1.); }`);
    this.weather('cerah');
  }
  weather(k) { const g = GRADE[k] || GRADE.mendung, u = this.mOut.uniforms; this.mPick.uniforms.th.value = g.th; u.bk.value = g.k; u.tint.value.set(...g.tint); u.g.value.set(g.sat, g.con, g.vig, 0); }
  atur(v, o) { const u = this.mOut.uniforms; this.mPick.uniforms.th.value = v[o]; u.bk.value = v[o + 1]; u.tint.value.set(v[o + 2], v[o + 3], v[o + 4]); u.g.value.set(v[o + 5], v[o + 6], v[o + 7], 0); } // the same from eight numbers, for running time (waktu.js)
  // additive glows must not add their alpha to the brightness channel; the colours stay the same
  mend(scene) { scene.traverse((o) => { for (const m of [o.material].flat()) if (m?.blending === THREE.AdditiveBlending && !m.premultipliedAlpha) Object.assign(m, { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }); }); }
  setLevel(k) { this.level = LEVELS.includes(k) ? k : 'rendah'; detail(this.level); this.free(); }
  free() { for (const t of this.all || []) { t.depthTexture?.dispose(); t.dispose(); } this.all = null; }
  make(w, h) {
    this.free(); const all = (this.all = []), ao = this.level === 'tinggi', T = (x, y, o = {}) => { const t = new THREE.WebGLRenderTarget(Math.max(1, x), Math.max(1, y), { type: THREE.HalfFloatType, depthBuffer: false, ...o }); all.push(t); return t; };
    const m = (this.main = T(w, h, { samples: 4, depthBuffer: true, resolveDepthBuffer: ao, colorSpace: THREE.SRGBColorSpace })); m.isXRRenderTarget = true; if (ao) { m.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); m.depthTexture.format = THREE.DepthFormat; }
    this.B = []; for (let i = 0; i < N; i++) this.B.push(T(w >> (i + 2), h >> (i + 2))); if (ao) { const o = { format: THREE.RGFormat }; this.A = [T(w >> 1, h >> 1, o), T(w >> 1, h >> 1, o)]; } this.mOut.defines = ao ? { AO: 1 } : {}; this.mOut.needsUpdate = true;
  }
  blit(m, to) { this.quad.material = m; this.r.setRenderTarget(to); this.r.render(this.quad, this.cam); }
  render(scene, camera) {
    const r = this.r; if (this.level === 'rendah') { r.render(scene, camera); return; }
    r.getDrawingBufferSize(this.size); const w = this.size.x, h = this.size.y; if (!this.all || this.main.width !== w || this.main.height !== h) this.make(w, h);
    r.setRenderTarget(this.main); r.render(scene, camera); const auto = r.info.autoReset, clear = r.autoClear; r.info.autoReset = r.autoClear = false; const B = this.B; // the counters keep showing the scene
    if (this.level === 'tinggi') { const f = camera.far, n = camera.near, y = Math.tan((camera.fov * Math.PI) / 360) / camera.zoom, A = this.A; for (const m of [this.mAO, this.mOut]) { m.uniforms.pr.value.set(y * camera.aspect, y, -n, (f - n) / f); m.uniforms.tD.value = this.main.depthTexture; } this.mAO.uniforms.px.value.set(1 / w, 1 / h); this.blit(this.mAO, A[0]); this.mBlur.uniforms.t.value = A[0].texture; this.mBlur.uniforms.px.value.set(1 / A[0].width, 1 / A[0].height); this.blit(this.mBlur, A[1]); this.mOut.uniforms.tA.value = A[1].texture; this.mOut.uniforms.pa.value.set(1 / A[0].width, 1 / A[0].height); }
    this.mPick.uniforms.t.value = this.main.texture; this.mPick.uniforms.px.value.set(1 / w, 1 / h); this.blit(this.mPick, B[0]);
    for (let i = 1; i < N; i++) { this.mDown.uniforms.t.value = B[i - 1].texture; this.mDown.uniforms.px.value.set(1 / B[i - 1].width, 1 / B[i - 1].height); this.blit(this.mDown, B[i]); }
    for (let i = N - 1; i > 0; i--) { this.mUp.uniforms.t.value = B[i].texture; this.mUp.uniforms.px.value.set(1 / B[i].width, 1 / B[i].height); this.blit(this.mUp, B[i - 1]); }
    this.mOut.uniforms.t.value = this.main.texture; this.mOut.uniforms.tB.value = B[0].texture; this.blit(this.mOut, null); r.info.autoReset = auto; r.autoClear = clear;
  }
  // milliseconds for one picture including the graphics chip: reading one pixel waits until it is done
  measure(scene, camera, n = 8) { const g = this.r.getContext(), b = new Uint8Array(4), one = () => { this.render(scene, camera); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, b); }; one(); one(); const t = performance.now(); for (let i = 0; i < n; i++) one(); return (performance.now() - t) / n; }
}

// Close-range detail of the ground: small bumps and light and dark grain from photographs, on top of the colours of the ground material in world.js.
// One picture holds eight surfaces below each other (R,G = normal map, B = brightness, 0.5 = no change); on the graphics card it is one array texture.
// Shading only: the shape of the ground is not touched. "Grafik" rendah leaves it out, sedang and tinggi draw it up to `far` metres.
import * as THREE from 'three';
import { H } from './hemat.js';
const N = 512, L = 8, FAR = { rendah: 0, sedang: 34, tinggi: 60 }; let level = 'rendah', ready = false;
// surface: metres per picture, strength of the bumps, strength of the grain
const KIND = [[1.9, 1.1, 0.8], [2.6, 1.2, 1.0], [2.0, 1.1, 0.9], [1.7, 1.25, 1.2], [2.3, 0.85, 0.75], [3.4, 1.5, 1.2], [2.1, 0.45, 0.4], [2.4, 0.75, 0.5]]; // 0 grass, 1 forest floor, 2 soil, 3 beach, 4 volcanic sand, 5 rock, 6 paving, 7 stony ground
const blank = () => { const t = new THREE.DataArrayTexture(new Uint8Array(L * 4).fill(128), 1, 1, L); t.needsUpdate = true; return t; };
export const uDet = { tRinci: { value: blank() }, uFar: { value: 0 }, uKind: { value: KIND.map(([m, b, g]) => new THREE.Vector3(1 / m, b, g)) } };
export function detail(k) { level = k; uDet.uFar.value = ready ? FAR[k] || 0 : 0; }
let begun = false; export function loadDetail(url = 'assets/textures/tanah_detail.jpg') {
  if (begun || !H.rinci) return; begun = true; (async () => {
    const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = document.createElement('canvas'); c.width = N; c.height = N * L; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0); b.close();
    const t = new THREE.DataArrayTexture(new Uint8Array(g.getImageData(0, 0, N, N * L).data.buffer), N, N, L); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
    uDet.tRinci.value.dispose(); uDet.tRinci.value = t; ready = true; detail(level);
  })().catch((e) => console.warn('ground detail', e)); // without the picture the ground looks as before
}
// S(k, l): surface l covers the ground with weight k. The detail belongs to the surface that covers most and fades at the border to the next one, so one surface is enough for each pixel.
export const DECL = 'uniform highp sampler2DArray tRinci; uniform float uFar; uniform vec3 uKind[8]; float dL=0.,dW=1.; vec3 dN=vec3(0.); void S(float k,float l){ k=clamp(k,0.,1.); if(k>.5){ dL=l; dW=max(.35,2.*k-1.); } else dW*=max(.35,1.-2.*k); }';
export const CODE = `if(uFar>0.){ float dd=length(vViewPosition); vec3 rx=(vec4(dFdx(-vViewPosition),0.)*viewMatrix).xyz,ry=(vec4(dFdy(-vViewPosition),0.)*viewMatrix).xyz; float fade=dW*(1.-smoothstep(uFar*.35,uFar,dd));
  if(fade>.01){ vec3 wp=cameraPosition+(vec4(-vViewPosition,0.)*viewMatrix).xyz,wn=abs((vec4(normalize(vNormal),0.)*viewMatrix).xyz),K=uKind[int(dL+.5)]; vec2 p=wp.xz,gx=rx.xz,gy=ry.xz; vec3 T=viewMatrix[0].xyz,B=viewMatrix[2].xyz;
    if(dL>4.5&&dL<5.5){ float s=smoothstep(.5,.8,wn.y); fade*=abs(2.*s-1.); if(s<.5){ B=-viewMatrix[1].xyz; if(wn.x>wn.z){ p=vec2(wp.z,-wp.y); gx=vec2(rx.z,-rx.y); gy=vec2(ry.z,-ry.y); T=viewMatrix[2].xyz; } else { p=vec2(wp.x,-wp.y); gx=vec2(rx.x,-rx.y); gy=vec2(ry.x,-ry.y); } fade*=smoothstep(0.,.25,abs(wn.x-wn.z)); } } // steep rock: from the side
    vec3 a=textureGrad(tRinci,vec3(p*K.x,dL),gx*K.x,gy*K.x).xyz-.5; mat2 R=mat2(.8,-.6,.6,.8)*.29; vec3 b=textureGrad(tRinci,vec3(R*p*K.x+.37,dL),R*gx*K.x,R*gy*K.x).xyz-.5; // the second one three times larger and turned, so that no pattern repeats
    vec2 q=vec2(a.x,-a.y)+vec2(b.x,-b.y)*mat2(.8,-.6,.6,.8)*.8; dN=(T*q.x+B*q.y)*2.*K.y*fade; diffuseColor.rgb*=max(.25,1.+1.5*K.z*fade*(a.z+.75*b.z)); } }`;
export function bumps(m) { const base = m.onBeforeCompile; m.onBeforeCompile = (q, r) => { base.call(m, q, r); Object.assign(q.uniforms, uDet); q.fragmentShader = q.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+dN);'); }; loadDetail(); return m; }

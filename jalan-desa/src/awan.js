// Things in the air that land, road, props and plants must share: slow cloud shadows, and fog that lies thicker below the rider than above.
import * as THREE from 'three';
import { H } from './gunung/hemat.js';
export const uCl = { value: new THREE.Vector3(0, 0, 0) }; // drift x, z and how much of the sun the clouds take away
export const CLOUDS = { cerah: 0.72, senja: 0.55, malam: 0.3, mendung: 0.18 };
export function drift(dt) { uCl.value.x = (uCl.value.x + dt * 0.024) % 512; uCl.value.y = (uCl.value.y + dt * 0.011) % 512; } // about 6 m/s
// Tiling soft noise, drawn once: 16 x 16 cells on 128 pixels. A texture is far cheaper here than noise worked out for every plant and pixel.
const tN = { value: (() => { const n = 128, c = 16, h = Float32Array.from({ length: c * c }, (_, i) => { const x = Math.sin(i * 12.9898 + 4.1) * 43758.5453; return x - Math.floor(x); }), d = new Uint8Array(n * n), s = (t) => t * t * (3 - 2 * t); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const a = (x * c) / n, b = (y * c) / n, i = Math.floor(a), j = Math.floor(b), u = s(a - i), v = s(b - j), H = (p, q) => h[(q % c) * c + (p % c)]; d[y * n + x] = 255 * ((H(i, j) * (1 - u) + H(i + 1, j) * u) * (1 - v) + (H(i, j + 1) * (1 - u) + H(i + 1, j + 1) * u) * v); }
  const t = new THREE.DataTexture(d, n, n, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; })() };
export const cloudU = { uCl, tN };
// cN: noise with one value per unit. cloudAt: share of the sun that reaches a place
export const CLOUD = `uniform vec3 uCl; uniform sampler2D tN; float cN(vec2 p){ return texture2D(tN,p/16.).r; }
  float cloudAt(vec2 p){ if(uCl.z<.01) return 1.; p=(p*.0044+uCl.xy)/16.; return 1.-uCl.z*smoothstep(.5,.7,textureLod(tN,p,0.).r*.66+textureLod(tN,p*2.+.07,0.).r*.34); }`;
// Exponential fog with the density of today at the height of the camera. k: mean density between the camera and a point dh metres higher.
export const HAZE = 'float haze(float dh){ float x=clamp(dh,-200.,500.)/260.; return abs(x)<.001?1.:(1.-exp(-x))/x; }';
const C = THREE.ShaderChunk; C.fog_pars_vertex = C.fog_pars_vertex.replace('varying float vFogDepth;', 'varying float vFogDepth;\n\t' + HAZE);
C.fog_vertex = C.fog_vertex.replace('- mvPosition.z', '- mvPosition.z * haze( dot( mvPosition.xyz, viewMatrix[ 1 ].xyz ) )'); // that dot product is the height above the camera
// Haze on the side of the sun takes its colour: far land toward a low sun glows warm like the sky behind it. Away from the sun, and under a grey sky, nothing changes.
// f: fog colour on the screen, k: cosine between the view ray and the sun, s: light of the sun (or moon) as the picture sees it (colour * strength * exposure).
// Lit materials read the sun from the one directional light, so no material needs a new uniform; shaders of their own (plants, far mountains) get the same amount in vegU.uHz (hazeSun).
export const SUNHAZE = 'vec3 sunHaze(vec3 f,float k,vec3 s){ float m=max(s.r,max(s.g,s.b)); k=max(k,0.); k*=k; k*=k; return f+min(m*.35,1.)*k*(s/max(m,.0001)*.2+f*.15); }';
C.fog_pars_fragment += '\n' + SUNHAZE;
C.fog_fragment = C.fog_fragment.replace('gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );', '#if NUM_DIR_LIGHTS > 0 && defined( TONE_MAPPING ) && ( defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG ) )\n\t\tgl_FragColor.rgb = mix( gl_FragColor.rgb, sunHaze( fogColor, dot( normalize( - vViewPosition ), directionalLights[ 0 ].direction ), directionalLights[ 0 ].color * toneMappingExposure ), fogFactor );\n\t#else\n\t\tgl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );\n\t#endif');
// the same for a shader of its own: o = (colour of the sun * amount, amount), from the colour c and the strength s of the sun and the exposure e. In the shader: rgb += fog * k^4 * (o.rgb * .2 + fog colour on the screen * o.a * .15)
export function hazeSun(o, c, s, e) { const m = Math.max(c[0], c[1], c[2]) * s * e, a = Math.min(m * 0.35, 1), q = m > 1e-4 ? (a * s * e) / m : 0; return o.set(c[0] * q, c[1] * q, c[2] * q, a); }
// the tone mapping of three.js (ACES filmic) for one colour, still linear
export function aces(c, exposure) { const q = c.map((v) => (v * exposure) / 0.6), m = (M, v) => M.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]); return m([[1.60475, -0.53108, -0.07367], [-0.10208, 1.10813, -0.00605], [-0.00327, -0.07276, 1.07602]], m([[0.59719, 0.35458, 0.04823], [0.076, 0.90834, 0.01566], [0.0284, 0.13383, 0.83777]], q).map((v) => (v * (v + 0.0245786) - 0.000090537) / (v * (0.983729 * v + 0.432951) + 0.238081))).map((v) => Math.min(1, Math.max(0, v))); }
// Lamps that do not reach a pixel cost almost nothing: their light is not worked out. So the street lamps stay part of every shader, by day too, and dusk needs no new shaders.
C.lights_fragment_begin = C.lights_fragment_begin.replaceAll('RE_Direct( directLight', 'if ( directLight.visible ) RE_Direct( directLight');
if (!H.pantul) C.lights_fragment_maps = C.lights_fragment_maps.replace('radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );', 'radiance += iblIrradiance * RECIPROCAL_PI;'); // hemat.js: the light of the sky from one side only, without a mirror image
// lets the sun of a standard material be dimmed by the cloud above the pixel
export const SUNLIT = C.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= cloudK;');
export const CLOUDK = 'float cloudK = cloudAt( cameraPosition.xz - ( transpose( mat3( viewMatrix ) ) * vViewPosition ).xz );\n';
export function clouds(q) { Object.assign(q.uniforms, cloudU); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\n' + CLOUD).replace('#include <lights_fragment_begin>', CLOUDK + SUNLIT); }

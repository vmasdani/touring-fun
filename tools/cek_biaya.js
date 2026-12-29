// Probe: what a picture costs. Milliseconds per picture with the graphics chip included (pasca.measure), for each "Grafik" level at render scale 1, 0.75 and 0.5,
// with the shadow map frozen (bayanganBeku) and without the plant cards (tanpaTanaman), plus draw calls, triangles, textures and the name of the graphics chip.
//   python tools/shot.py --port 8101 --place kelok --w 1920 --h 1080 --path "/?jam=10" --js @tools/cek_biaya.js --load 150 --wait 2 --out .work/shots/biaya.png
// &target=1 measures instead what the scene target of "sedang" costs by format and samples (f16x2 is what the game uses; u8 = 8 bit, x0 = no multisampling).
// Every number is the middle one of several runs; with another browser running they still differ by 2 ms. The picture saved at the end is drawn at &akhir= (tinggi).
const g = window.__g, w = (ms) => new Promise((r) => setTimeout(r, ms)), R = g.renderer, P = g.pasca, out = {}, Q = new URLSearchParams(location.search);
if (Q.get('jam')) { g.waktu.speed = 0.0001; g.waktu.set(+Q.get('jam')); } await w(3500);
const size = (pr) => { R.setPixelRatio(pr); R.setSize(innerWidth, innerHeight, false); };
const med = (f, n = 5) => { const a = []; for (let i = 0; i < n; i++) a.push(f()); a.sort((x, y) => x - y); return +a[n >> 1].toFixed(1); };
const m = () => med(() => P.measure(g.scene, g.camera, 6));
if (Q.get('target')) { const THREE = await import('three');
g.setGrafik('rendah'); await w(1500); out.rendah = m(); P.setBlur(true); P.bl.set(0.5, 0.5, 0.05, 1.78); m(); P.bl.z = 0.05; out.rendahLewatTarget8 = m(); P.bl.z = 0;
g.setGrafik('sedang'); await w(1500); out.sedang = m(); const asli = P.main, W = asli.width, H = asli.height;
const ganti = (o) => { const t = new THREE.WebGLRenderTarget(W, H, { depthBuffer: true, colorSpace: THREE.SRGBColorSpace, ...o }); t.isXRRenderTarget = true; P.all.push(t); P.main = t; const v = m(); return v; };
out.f16x4 = ganti({ type: THREE.HalfFloatType, samples: 4 }); out.f16x2 = ganti({ type: THREE.HalfFloatType, samples: 2 }); out.f16x0 = ganti({ type: THREE.HalfFloatType, samples: 0 });
out.u8x4 = ganti({ type: THREE.UnsignedByteType, internalFormat: 'RGBA8', samples: 4 }); out.u8x0 = ganti({ type: THREE.UnsignedByteType, internalFormat: 'RGBA8', samples: 0 }); P.main = asli; out.sedangLagi = m();
// bloom alone: skip the pyramid by timing the scene into the target without the passes
const t0 = () => { R.setRenderTarget(P.main); R.render(g.scene, g.camera); R.setRenderTarget(null); const b = new Uint8Array(4), gl = R.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); };
out.sedangHanyaAdegan = med(() => { t0(); t0(); const t = performance.now(); for (let i = 0; i < 6; i++) t0(); return (performance.now() - t) / 6; });
} else {
for (const lv of ['rendah', 'sedang', 'tinggi']) { g.setGrafik(lv); await w(1800); const o = (out[lv] = {});
  for (const pr of [1, 0.75, 0.5]) { size(pr); o['pr' + pr] = m(); }
  size(1); m(); const i = R.info; o.calls = i.render.calls; o.tris = i.render.triangles;
  R.shadowMap.autoUpdate = false; o.bayanganBeku = m(); R.shadowMap.autoUpdate = true;
  const V = []; g.scene.traverse((x) => { if (x.material && x.material.uniforms && x.material.uniforms.tAtlas && x.visible) V.push(x); }); V.forEach((x) => (x.visible = false)); o.tanpaTanaman = m(); o.kartu = V.reduce((s, x) => s + (x.geometry.instanceCount || 0), 0); V.forEach((x) => (x.visible = true)); }
const gl = R.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info'); out.gpu = e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; out.mem = R.info.memory; out.programs = R.info.programs.length; out.canvas = [R.domElement.width, R.domElement.height]; out.dpr = devicePixelRatio;
g.setGrafik(Q.get('akhir') || 'tinggi'); await w(1200);
}
return JSON.stringify(out);

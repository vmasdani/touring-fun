"""The pictures of the jackets for the menu: jalan-desa/assets/ui/jaket.webp, 4 x 4 tiles of 192 pixels, in the order of URUT.

    python tools/devserve.py --port 8131 --root .          (in another window)
    python tools/jaket_gambar.py --port 8131 [--cek .work/tmp/jaket.png]

Loads the game in headless Brave (as shot.py), puts each jacket on the rider and draws the worn jacket - the game's own model in the rider's
sitting pose, its material and its picture - a second time with a renderer, a camera and lamps of its own on a clear ground. The jacket alone,
because with helmet, gloves and legs it fills only half the tile. `--cek` also saves the sheet on a dark ground like the menu's.
The address has ?hemat=dasar: headless Brave is now and then taken for a phone, and then the pictures come at a quarter of their size.
Run it again after every change of a jacket picture, of WEAR in main.js or of the model. Needs playwright and Pillow.
"""
import argparse, base64, io, os, sys, tempfile
from PIL import Image
from playwright.sync_api import sync_playwright
from shot import BRAVE, TMP

URUT = ['pelindung', 'pink', 'adv', 'jala', 'terang', 'biasa', 'denim', 'flanel', 'kanvas', 'balap', 'balapm', 'balapb', 'balapp', 'kulit', 'coklat', 'garis']  # the order is fixed: the menu finds a jacket by its place
UBIN, KOLOM, HALUS, MOTOR = 192, 4, 4, 'vino'  # tile, columns, times larger while drawing; the bike with the most upright rider

JS = """async ([keys, px, motor]) => {
  const g = window.__g, T = await import('three'), { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'), w = (ms) => new Promise((r) => setTimeout(r, ms)), out = {};
  g.opt.cars = 0; g.setDiri('pria'); await g.setBike(motor); await w(800); g.G.manual = true;
  const R = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }); R.setSize(px, px, false); R.setClearColor(0, 0); R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 0.92;
  const S = new T.Scene(), pm = new T.PMREMGenerator(R); S.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; S.environmentIntensity = 0.42;
  const lampu = (x, y, z, i) => { const l = new T.DirectionalLight(0xffffff, i); l.position.set(x, y, z); S.add(l); }; lampu(1.2, 2.2, 2.6, 2.1); lampu(-2.5, 0.8, 1.2, 0.9); lampu(-1.6, 1.6, -2.4, 3.2); lampu(2.4, 1.2, -1.8, 2.6); /* from the front, a weak one from the other side, two from behind for a bright rim on the dark ground of the menu */
  const cam = new T.PerspectiveCamera(20, 1, 0.1, 20), arah = new T.Vector3(Math.sin(0.62), 0.2, Math.cos(0.62)).normalize();
  for (const k of keys) {
    g.setJacket(k); let coat = null; for (let i = 0; i < 100; i++) { await w(100); coat = g.riderRoot.children.find((m) => m.material?.map?.image?.src?.endsWith('/jk_' + k + '.jpg')); if (coat && coat.material.map.image.complete) break; coat = null; } if (!coat) return 'no jacket ' + k;
    const m = new T.Mesh(coat.geometry, coat.material.clone()); m.updateMorphTargets(); m.frustumCulled = false; S.add(m); /* the clone is without the game's change of the shader, which only hides the collar in first person; with it the jacket worn at the start came out empty */
    const p = coat.geometry.attributes.position, kanan = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), arah).normalize(), naik = new T.Vector3().crossVectors(arah, kanan), v = new T.Vector3(); let a = 9, b = -9, c = 9, d = -9; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const x = v.dot(kanan), y = v.dot(naik); a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y); }
    const e = Math.max(b - a, d - c) * 1.03, jauh = e / 2 / Math.tan((cam.fov * Math.PI) / 360) + 0.12, t = new T.Vector3().addScaledVector(kanan, (a + b) / 2).addScaledVector(naik, (c + d) / 2); let z = 0; for (let i = 0; i < p.count; i += 9) { v.fromBufferAttribute(p, i); z += v.dot(arah) * 9 / p.count; } t.addScaledVector(arah, z);
    cam.position.copy(t).addScaledVector(arah, jauh); cam.lookAt(t); R.render(S, cam); await w(60); R.render(S, cam); out[k] = R.domElement.toDataURL('image/png'); S.remove(m);
  }
  return out;
}"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, default=8101); ap.add_argument('--out', default='jalan-desa/assets/ui/jaket.webp'); ap.add_argument('--cek'); ap.add_argument('--load', type=float, default=120); a = ap.parse_args(); salah = []
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, viewport={'width': 960, 'height': 540}, args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--disable-brave-update', '--no-first-run']); page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.on('pageerror', lambda e: salah.append(str(e))); page.goto('http://localhost:%d/?hemat=dasar' % a.port, wait_until='domcontentloaded'); page.wait_for_function('window.__g || window.__err', timeout=a.load * 1000)
        if page.evaluate('window.__err || null'): sys.exit('load error: %s' % page.evaluate('window.__err'))
        page.evaluate('async () => { const g = window.__g; g.opt.mute = true; g.start(); await new Promise((r) => setTimeout(r, 1500)); }'); d = page.evaluate(JS, [URUT, UBIN * HALUS, MOTOR]); ctx.close()
    if isinstance(d, str): sys.exit(d + '\n' + '\n'.join(salah))
    s = Image.new('RGBA', (UBIN * KOLOM, UBIN * -(-len(URUT) // KOLOM)))
    for i, k in enumerate(URUT): im = Image.open(io.BytesIO(base64.b64decode(d[k].split(',')[1]))).convert('RGBa').resize((UBIN, UBIN), Image.LANCZOS).convert('RGBA'); s.paste(im, (i % KOLOM * UBIN, i // KOLOM * UBIN))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); s.save(a.out, quality=86, method=6, alpha_quality=90); print(a.out, s.size, os.path.getsize(a.out) // 1000, 'kB')
    if a.cek: t = Image.new('RGBA', s.size, (22, 24, 28, 255)); t.alpha_composite(Image.open(a.out).convert('RGBA')); t.convert('RGB').save(a.cek); print(a.cek)
    for e in salah: print('page error:', e[:300])


if __name__ == '__main__': main()

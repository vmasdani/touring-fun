"""Dev-only: takes the eight pictures of the safety screen (#psa in index.html, jalan-desa/assets/psa/*.jpg) anew, with the bike, rider and light of the game as it is now.

    python tools/psa.py --port 8101                      eight pictures and a sheet into .work/shots/psa (look at the sheet first)
    python tools/psa.py --port 8101 --pasang             the same, and writes them into jalan-desa/assets/psa
    python tools/psa.py --port 8101 --hanya spion,rem    only these
    python tools/psa.py --port 8101 --cari kelok,pasir --jam 6.5:7:16.5:17.3   a sheet to choose place and hour: one row per place and side, one picture per hour

A fresh browser has the game's own first choices (bike, jacket, helmet), which is what a new player rides. Place, hour and clouds are in TEMPAT, JAM and AWAN; every view is a row of
PANDANG: degrees round the bike from straight ahead (left is positive), height and distance of the camera, the point it looks at (left, up, ahead of the bike's middle, metres), field of
view, and the pose: maju (metres along the road from the place), balik (seen from the other side), jalan (feet up, in the lane), sein (the turn signal of the camera's side), mobil (a vehicle that far ahead), mata (first person, looking that much lower, with that field of view). Pictures are drawn at twice the size and scaled down. Run one browser at a time.
"""
import argparse, base64, io, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 512, 300
TEMPAT, JAM, AWAN = 'jatiluwih', 7.0, 0.35  # the morning sun stands front left of the bike there: the views from the left are lit
PANDANG = {  # name: [degrees, camera height, distance from the point looked at, that point: left, up, ahead, field of view, pose]
    'helm': [30, 1.45, 1.2, 0, 1.47, 0.02, 34, {}],
    'jaket': [42, 1.35, 2.4, 0, 1.15, 0.05, 36, {}],
    'sarung': [62, 1.12, 0.62, 0.34, 0.92, 0.3, 34, {}],
    'sepatu': [95, 0.35, 1.25, 0.3, 0.28, -0.12, 40, {}],
    'spion': [158, 1.75, 2.4, 0.15, 0.88, -0.1, 34, {'sein': 1, 'jalan': 1}],  # mirror and turn signal in one picture
    'interkom': [72, 1.44, 0.75, 0.03, 1.44, 0.08, 34, {}],  # the unit is on the left of the helmet
    'rem': [-72, 0.4, 1.25, 0, 0.32, 0.7, 36, {}],  # the disc is on the right
    'jarak': [178, 3.2, 12, 0, 1, 4, 38, {'jalan': 1, 'mobil': 28}],
}
SIAP = """async () => { const g = window.__g, w = (ms) => new Promise((r) => setTimeout(r, ms)), c = g.camera; g.opt.mute = true; g.G.manual = false; g.G.view = 0; g.look.t = 0; g.look.x = 0; g.setGrafik('tinggi'); g.waktu.speed = 0.0001;
  if (!window.__psa) { const o = window.__psa = { k: null }, ob = g.renderer.render.bind(g.renderer), P = g.P, at = (lx, y, lz) => [P.x + lx * Math.cos(P.yaw) + lz * Math.sin(P.yaw), P.y + y, P.z - lx * Math.sin(P.yaw) + lz * Math.cos(P.yaw)], taruh = () => { const k = o.k; c.position.set(...at(k[0], k[1], k[2])); c.up.set(0, 1, 0); c.lookAt(...at(k[3], k[4], k[5])); c.fov = k[6]; c.updateProjectionMatrix(); c.updateMatrixWorld(); }; /* from where the bike is now */
    g.renderer.render = (s, cam) => { if (o.k && cam === c) taruh(); else if (o.mata && o.baru && cam === c) { o.baru = false; c.rotateX(-o.mata[0]); c.fov = o.mata[1]; c.updateProjectionMatrix(); c.updateMatrixWorld(); } ob(s, cam); }; const mulai = g.fleet.begin; g.fleet.begin = function (...a) { if (o.k) taruh(); return mulai.apply(this, a); }; /* the glow of the lamps is decided from the camera before the scene is drawn */ }
  await w(1500); g.G.manual = true; window.__psa.s0 = g.P.s; return { yaw: g.P.yaw, bike: g.opt.bike, s: g.P.s }; }"""
FOTO = """async ([jam, awan, v, balik, lebar, tinggi]) => { const g = window.__g, P = g.P, W = g.waktu, o = window.__psa, w = (ms) => new Promise((r) => setTimeout(r, ms)), { uCl } = await import('/jalan-desa/src/awan.js'), [a, h, d, tx, ty, tz, f, pose] = v, m = balik !== !!pose.balik ? -1 : 1;
  W.speed = 0.0001; if (W.mode !== 'jalan') await W.pilih('jalan', 0); W.set(jam); W.kabut = 0; W.acara = null; W.awan = awan; W.hujan = W.basah = 0;
  g.put(o.s0 + (pose.maju || 0), false, pose.jalan ? -1.5 : undefined); /* in the lane when riding, on the shoulder otherwise */
  if (pose.mobil) { g.G.manual = false; g.opt.cars = 40; g.traffic.fill(40, P.s); await w(600); const V = g.traffic.v.filter((q) => q.dir > 0).sort((p, q) => Math.abs(p.s - P.s) - Math.abs(q.s - P.s)); if (V[0]) { V[0].s = P.s + pose.mobil; V[0].v = 0; } for (const q of V.slice(1)) if (Math.abs(q.s - P.s) < 120) q.s += 400; await w(120); g.G.manual = true; }
  if (pose.sein) { g.G.manual = false; g.press(balik ? 'KeyX' : 'KeyZ'); for (let i = 0; i < 200 && !document.getElementById('sein').className; i++) await w(8); g.G.manual = true; }
  P.v = 0; P.lean = 0; P.tuck = 0; P.foot = pose.jalan ? 0 : 1; const r = (a * m * Math.PI) / 180; /* riding: feet up, but standing still, so that nothing moves between the pictures */
  if (pose.mata) { o.k = null; o.mata = pose.mata; g.G.view = 2; } else { g.G.view = 0; o.mata = null; o.k = [tx * m + Math.sin(r) * d, h, tz + Math.cos(r) * d, tx * m, ty, tz, f]; }
  g.renderer.setPixelRatio(1); g.renderer.setSize(lebar, tinggi, false); for (let i = 0; i < 26; i++) { uCl.value.x = 0.3; uCl.value.y = 0.2; g.G.state = 'play'; o.baru = true; g.draw(i < 20 ? 0.05 : 0.004); if (i % 6 === 5) await w(16); }
  const u = g.renderer.domElement.toDataURL('image/png'); if (pose.sein) { g.G.manual = false; g.press(balik ? 'KeyX' : 'KeyZ'); await w(60); g.G.manual = true; } o.k = o.mata = null; g.G.view = 0; return u; }"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', type=int, default=8080); ap.add_argument('--out', default=os.path.join(AKAR, '.work', 'shots', 'psa')); ap.add_argument('--load', type=float, default=150)
    ap.add_argument('--tempat', default=TEMPAT); ap.add_argument('--jam', default=str(JAM)); ap.add_argument('--awan', type=float, default=AWAN); ap.add_argument('--balik', default='', help='views seen from the other side of the bike, or "semua"')
    ap.add_argument('--hanya', default=''); ap.add_argument('--cari', default='', help='places for a sheet of hours'); ap.add_argument('--lihat', default='jaket', help='the view of the --cari sheet'); ap.add_argument('--pasang', action='store_true')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); errors = []; jam = [float(q) for q in a.jam.split(':')]
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=shot.TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=shot.BRAVE, headless=True, viewport={'width': W * 2, 'height': H * 2},
                                                    args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--disable-brave-update', '--no-first-run'])
        p = ctx.pages[0] if ctx.pages else ctx.new_page()
        p.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        p.goto(f'http://localhost:{a.port}/', wait_until='domcontentloaded')
        try: p.wait_for_function('window.__g || window.__err', timeout=a.load * 1000)
        except Exception as e: print('LOAD TIMEOUT', e); print('\n'.join(errors)); ctx.close(); sys.exit(2)
        if p.evaluate('window.__err || null'): print('LOAD ERROR', p.evaluate('window.__err')); ctx.close(); sys.exit(2)

        def foto(v, h, balik): return Image.open(io.BytesIO(base64.b64decode(p.evaluate(FOTO, [h, a.awan, v, balik, W * 2, H * 2]).split(',', 1)[1]))).convert('RGB').resize((W, H), Image.LANCZOS)

        def tempat(t):
            p.evaluate('window.__g && (window.__g.G.manual = false)'); r = p.evaluate(shot.GO, [t, None]); r != 'ok' and print(t, r); p.wait_for_function('window.__g.G.place && window.__g.G.place.id === %r && !document.getElementById("fade").classList.contains("on")' % t, timeout=120000); p.wait_for_timeout(2500); return p.evaluate(SIAP)  # the jump loads an area and is not awaited by GO

        if a.cari:
            T = a.cari.split(','); S = Image.new('RGB', (W * len(jam), H * 2 * len(T)), '#222'); tulis = ImageDraw.Draw(S)
            for i, t in enumerate(T):
                print(t, tempat(t), flush=True)
                for b in (0, 1):
                    for j, h in enumerate(jam): S.paste(foto(PANDANG[a.lihat], h, b), (j * W, (i * 2 + b) * H)); tulis.text((j * W + 8, (i * 2 + b) * H + 6), f'{t} {h} {"kanan" if b else "kiri"}', fill='#fff', stroke_width=2, stroke_fill='#000')
            f = os.path.join(a.out, 'cari_' + a.lihat + '.png'); S.save(f); print('sheet', f)
        else:
            N = [k for k in PANDANG if not a.hanya or k in a.hanya.split(',')]; S = Image.new('RGB', (W * 4, H * 2), '#222'); print(tempat(a.tempat), flush=True)
            for i, k in enumerate(N):
                im = foto(PANDANG[k], jam[0], a.balik == 'semua' or k in a.balik.split(',')); S.paste(im, ((i % 4) * W, (i // 4) * H)); im.save(os.path.join(a.out, k + '.jpg'), quality=88, optimize=True, progressive=True)
                if a.pasang: im.save(os.path.join(AKAR, 'jalan-desa', 'assets', 'psa', k + '.jpg'), quality=88, optimize=True, progressive=True)
            f = os.path.join(a.out, 'lembar.png'); S.save(f); print('sheet', f, 'installed' if a.pasang else '')
        for e in errors[:20]: print('console error:', e[:300])
        ctx.close()


if __name__ == '__main__': main()

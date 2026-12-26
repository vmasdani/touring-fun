"""Dev-only: many screenshots in one browser, and one contact sheet of them. Much faster than one shot.py run per picture.

    python tools/banyak.py --port 8101 --out .work/shots --sheet lembar a=@bekol b=bali:-620,520 c=bali:-620,520,rev sky=malam d=@paiton e=top:banyuwangi:0,0,2600

    name=@place            jump to a place by id, as the map does (it faces the sight when the place has a look-out)
    name=area:e,n[,rev]    the road sample nearest to e, n (region metres) of an area; rev looks the other way. For puncak give x, z
    name=lihat:area:e,n[,m[,deg]]   look at the point e, n itself from m metres (7) at eye height, from the side of the road or from compass direction deg
    name=top:area:e,n,h    straight down from h metres above e, n, without fog. Put these last: they lift the draw distances
    sky=malam              change the weather from here on (cerah, malam and the others of the menu)

Saves <out>/<name>.png and prints frame time, draw calls and triangles for each. --sheet NAME also saves <out>/NAME.png with all
pictures side by side (needs Pillow). Needs a running server (tools/devserve.py). Run one at a time per agent.
"""
import argparse, os, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot
from playwright.sync_api import sync_playwright

JUMP = """async ([id, e, n, rev]) => { const T = await import('/jalan-desa/src/gunung/terrain.js'), st = T.SITES.find((s) => s.id === id), i = T.nearestAny(st ? st.cx - e : e, st ? st.cz + n : n).i;
  __g.teleport(i * T.DS, 'x'); await new Promise((r) => setTimeout(r, 1500)); if (rev) __g.put(i * T.DS, true); return st ? [st.cx - e, st.cz + n] : [e, n]; }"""
FREE = """([x, h, z]) => { const g = __g, c = g.camera; if (!window.__ob) { window.__ob = g.renderer.render.bind(g.renderer); window.__far = c.far; g.renderer.render = (s, cam) => { const f = window.__fr;
    if (f && cam === c) { c.far = 9000; if (s.fog) s.fog.density = 1e-5; c.updateProjectionMatrix(); c.position.set(f[0], f[1], f[2] - 0.01); c.up.set(0, 0, 1); c.lookAt(f[0], 0, f[2]); c.updateMatrixWorld(); } const k = window.__lk; if (k && !f && cam === c) { c.position.set(k[0], k[1], k[2]); c.up.set(0, 1, 0); c.lookAt(k[3], k[4], k[5]); c.updateMatrixWorld(); } window.__ob(s, cam); }; }
  window.__fr = x === null ? null : [x, h, z]; if (x === null) { c.far = window.__far; c.up.set(0, 1, 0); c.updateProjectionMatrix(); } else for (const o of g.world.site?.far || []) o.userData.far = 9999; }"""
LOOK = """async ([x, z, dist, deg]) => { const T = await import('/jalan-desa/src/gunung/terrain.js'), i = T.nearestAny(x, z).i; let a = T.X[i] - x, b = T.Z[i] - z; if (deg !== null) { a = -Math.sin((deg * Math.PI) / 180); b = Math.cos((deg * Math.PI) / 180); } /* compass degrees, +x is west */
  const l = Math.hypot(a, b) || 1, ex = x + (a / l) * dist, ez = z + (b / l) * dist; window.__lk = [ex, Math.max(T.groundAt(ex, ez), T.terr(ex, ez)) + 1.5, ez, x, T.terr(x, z) + 0.5, z]; }"""
INFO = "() => { const i = __g.renderer.info.render; return [i.calls, i.triangles]; }"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', type=int, default=8080); ap.add_argument('--out', default='.work/shots'); ap.add_argument('--sheet', default=None); ap.add_argument('--sky', default='cerah')
    ap.add_argument('--wait', type=float, default=3.5); ap.add_argument('--hide', action='store_true'); ap.add_argument('--load', type=float, default=120); ap.add_argument('items', nargs='+')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); errors, made = [], []
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=shot.TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=shot.BRAVE, headless=True, viewport={'width': 1280, 'height': 720},
                                                    args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--disable-brave-update', '--no-first-run'])
        p = ctx.pages[0] if ctx.pages else ctx.new_page()
        p.on('console', lambda m: errors.append(m.text) if m.type == 'error' or 'no room for the road' in m.text else None); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        p.goto(f'http://localhost:{a.port}/', wait_until='domcontentloaded')
        try: p.wait_for_function('window.__g || window.__err', timeout=a.load * 1000)
        except Exception as e: print('LOAD TIMEOUT', e); print('\n'.join(errors)); ctx.close(); sys.exit(2)
        if p.evaluate('window.__err || null'): print('LOAD ERROR', p.evaluate('window.__err')); ctx.close(); sys.exit(2)
        print('go:', p.evaluate(shot.GO, [None, a.sky]))
        if a.hide: p.add_style_tag(content='body > *:not(canvas) { visibility: hidden !important }')
        for item in a.items:
            name, v = item.split('=', 1)
            if name == 'sky': print('sky:', p.evaluate(shot.GO, [None, v])); continue
            p.evaluate(FREE, [None, 0, 0]); p.evaluate('window.__lk = null')
            if v.startswith('@'): r = p.evaluate(shot.GO, [v[1:], None]); r != 'ok' and print(name, r)
            elif v.startswith('top:'): area, c = v[4:].split(':'); e, n, h = map(float, c.split(',')); x, z = p.evaluate(JUMP, [area, e, n, False]); p.evaluate(FREE, [x, h, z])
            elif v.startswith('lihat:'): area, c = v[6:].split(':'); w = [float(q) for q in c.split(',')]; x, z = p.evaluate(JUMP, [area, w[0], w[1], False]); p.evaluate(LOOK, [x, z, w[2] if len(w) > 2 else 7, w[3] if len(w) > 3 else None])
            else: area, c = v.split(':'); w = c.split(','); p.evaluate(JUMP, [area, float(w[0]), float(w[1]), len(w) > 2])
            time.sleep(a.wait); ms = p.evaluate(shot.FPS); calls, tris = p.evaluate(INFO); out = os.path.join(a.out, name + '.png'); p.screenshot(path=out); made.append((name, out)); print(f'{name}: frame ms {ms}, calls {calls}, triangles {tris}', flush=True)
        for e in dict.fromkeys(errors): print('console:', e[:400])
        ctx.close()
    if a.sheet and made:
        from PIL import Image, ImageDraw
        cols = 2 if len(made) < 7 else 3; w, h = 1920 // cols, 1080 // cols; im = Image.new('RGB', (w * cols, h * ((len(made) + cols - 1) // cols))); d = ImageDraw.Draw(im)
        for i, (name, f) in enumerate(made): x, y = w * (i % cols), h * (i // cols); im.paste(Image.open(f).convert('RGB').resize((w, h)), (x, y)); d.rectangle([x, y, x + 9 * len(name) + 10, y + 16], fill=(0, 0, 0)); d.text((x + 5, y + 2), name, fill=(255, 255, 255))
        out = os.path.join(a.out, a.sheet + '.png'); im.save(out); print('sheet', os.path.abspath(out))


if __name__ == '__main__': main()

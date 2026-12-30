"""Dev-only: drive the game in headless Brave and take screenshots.

    python tools/shot.py --port 8101 --place pasir --weather cerah --out bromo.png
    python tools/shot.py --port 8101 --js "return __g.PLACES.map(p => p.id)"
    python tools/shot.py --port 8101 --place pik --weather malam --top 400 --out pik-top.png

Waits until the game has loaded (window.__g), starts a ride, optionally changes the weather and jumps to a place
(id or name from PLACES), lets it run for --wait seconds, runs --js (the body of an async function, `__g` is the game's
debug object), then saves a screenshot. Prints the value returned by --js, the frame time and every console error.
--top N looks straight down from N metres above the rider instead of the riding camera. --hide removes the HUD.
Needs `pip install playwright` (no browser download: it uses the installed Brave). Run one at a time per agent.
"""
import argparse, json, os, sys, tempfile, time
from playwright.sync_api import sync_playwright

BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'
TMP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.work', 'tmp'); os.makedirs(TMP, exist_ok=True)  # browser profiles go here, not to the system drive

GO = """async ([place, weather]) => {
  const g = window.__g; if (g.G.state !== 'play') { g.opt.mute = true; g.start(); await new Promise((r) => setTimeout(r, 400)); }
  if (weather) { g.opt.sky = weather; await g.world.setWeather(weather); }
  if (place) { const p = g.PLACES.find((q) => q.id === place || q.name === place); if (!p) return 'no place ' + place + '; ids: ' + g.PLACES.map((q) => q.id).join(' ');
    g.teleport(p.s, p.name, p.free); await new Promise((r) => setTimeout(r, 1500)); }
  return 'ok';
}"""
TOP = """(h) => { const g = window.__g, c = g.camera, P = g.P; window.__top = () => { c.position.set(P.x, P.y + h, P.z + 0.01); c.up.set(0, 0, 1); c.lookAt(P.x, P.y, P.z); c.updateMatrixWorld(); };
  const r = g.renderer.render.bind(g.renderer); g.renderer.render = (s, cam) => { if (cam === c) window.__top(); r(s, cam); }; if (g.scene.fog) g.scene.fog.density *= 0.15; }"""
FPS = """() => new Promise((res) => { let n = 0, t0 = performance.now(); const f = () => { if (++n >= 60) res(((performance.now() - t0) / 60).toFixed(1)); else requestAnimationFrame(f); }; requestAnimationFrame(f); })"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8080); ap.add_argument('--path', default='/'); ap.add_argument('--out', default=None)
    ap.add_argument('--place', default=None); ap.add_argument('--weather', default=None); ap.add_argument('--js', default=None, help='body of an async function, or @file')
    ap.add_argument('--wait', type=float, default=4); ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--top', type=float, default=0); ap.add_argument('--hide', action='store_true'); ap.add_argument('--load', type=float, default=180)
    ap.add_argument('--init', default=None, help='script file that runs before the page does (cek_memori.js)')
    a = ap.parse_args(); errors = []
    js = open(a.js[1:], encoding='utf-8').read() if a.js and a.js.startswith('@') else a.js
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, viewport={'width': a.w, 'height': a.h},
                                                    args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--disable-brave-update', '--no-first-run'])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None); page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        if a.init: page.add_init_script(path=a.init)
        page.goto(f'http://localhost:{a.port}{a.path}', wait_until='domcontentloaded')
        try: page.wait_for_function('window.__g || window.__err', timeout=a.load * 1000)
        except Exception as e: print('LOAD TIMEOUT', e); print('\n'.join(errors)); ctx.close(); sys.exit(2)
        err = page.evaluate('window.__err || null')
        if err: print('LOAD ERROR', err); ctx.close(); sys.exit(2)
        print('go:', page.evaluate(GO, [a.place, a.weather]))
        if a.top: page.evaluate(TOP, a.top)
        if a.hide: page.add_style_tag(content='body > *:not(canvas) { visibility: hidden !important }')
        time.sleep(a.wait)
        if js: print('js:', json.dumps(page.evaluate('async () => { const __g = window.__g; ' + js + ' }'), ensure_ascii=False))
        print('frame ms:', page.evaluate(FPS))
        if a.out: os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); page.screenshot(path=a.out); print('saved', os.path.abspath(a.out))
        for e in errors[:30]: print('console error:', e[:400])
        ctx.close()


if __name__ == '__main__': main()

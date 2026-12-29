"""Dev-only: look at Sketchfab models before downloading them. One sheet of six views per model, and a list of its parts, materials and pictures.

    python tools/lihat_sf.py --port 8101 --out D:/touring-fun/.work/shots revo=234ed85e0f354ef7a497c13fceb750e8 [name=uid ...] [--kawat]

Needs the development server (it opens tools/lihat_sf.html there) and the network. Saves <out>/sf_<name>.png. The model's page must still be read for
its licence and where it comes from: `https://api.sketchfab.com/v3/models/<uid>` gives the description, the licence label, the tags and the uploader,
`https://api.sketchfab.com/v3/search?type=models&downloadable=true&categories=cars-vehicles&q=<word>` searches. Send a plain browser name as the client, never this project's.
"""
import argparse, json, os, sys, tempfile, time
from playwright.sync_api import sync_playwright
from shot import BRAVE, TMP


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('models', nargs='+', help='name=uid'); ap.add_argument('--port', type=int, default=8101); ap.add_argument('--out', required=True); ap.add_argument('--kawat', action='store_true', help='draw the edges of the triangles')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, viewport={'width': 1920, 'height': 800}, args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--disable-brave-update', '--no-first-run'])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for m in a.models:
            name, uid = m.split('=')
            page.goto(f'http://localhost:{a.port}/tools/lihat_sf.html?uid={uid}' + ('&kawat=1' if a.kawat else ''), wait_until='domcontentloaded')
            try: page.wait_for_function('window.__selesai', timeout=150000); r = page.evaluate('window.__selesai')
            except Exception: r = 'timeout'
            time.sleep(0.5); p = os.path.join(a.out, f'sf_{name}.png'); page.screenshot(path=p); print(name, r, os.path.abspath(p)); print(json.dumps(page.evaluate('window.__info || null'), ensure_ascii=False)[:3000], flush=True)
        ctx.close()


if __name__ == '__main__': sys.exit(main())

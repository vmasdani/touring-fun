"""Dev-only: renders the pictures of docs/DEVELOPER_NOTES.md from their HTML sources with headless Brave.

    python tools/catatan.py                       # every docs/gambar/*.html -> docs/img/
    python tools/catatan.py waktu_tabel ujung     # only these

Every page states its own size and file type in the head:
    <meta name="ukuran" content="1400x800">       width x height in pixels (needed)
    <meta name="format" content="jpg">            png (default) or jpg, for pages with photographs
The pages are opened as files, so no server is needed. The data in them is a copy and the game pictures lie in docs/gambar/shots/:
this script does not take new pictures of the game. It warns when a page does not fit its size, and when a picture is over 400 kB.
Needs playwright and Pillow; it uses the installed Brave, with the settings of shot.py.
"""
import argparse, io, os, pathlib, re, sys, tempfile
from PIL import Image
from playwright.sync_api import sync_playwright
from shot import BRAVE, TMP

DOCS = pathlib.Path(__file__).resolve().parent.parent / 'docs'; SRC, OUT = DOCS / 'gambar', DOCS / 'img'
LIMIT = 400_000
ARGS = ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--disable-brave-update', '--no-first-run']


def meta(html, name, default=None):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, html); return m.group(1) if m else default


def save(png, path):
    im = Image.open(io.BytesIO(png)).convert('RGB')
    if path.suffix == '.png': im.quantize(256, dither=Image.Dither.NONE).save(path, optimize=True); return
    for q in (88, 82, 76, 70, 62):  # the best quality that stays under the limit
        im.save(path, quality=q, optimize=True, progressive=True)
        if path.stat().st_size <= LIMIT: break


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('names', nargs='*', help='pages without .html; none = all'); a = ap.parse_args()
    pages = [SRC / (n.removesuffix('.html') + '.html') for n in a.names] or sorted(SRC.glob('*.html')); OUT.mkdir(parents=True, exist_ok=True); bad = 0
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, args=ARGS); page = ctx.pages[0] if ctx.pages else ctx.new_page(); errors = []
        page.on('pageerror', lambda e: errors.append(str(e))); page.on('requestfailed', lambda r: errors.append('not loaded: ' + r.url))
        for p in pages:
            html = p.read_text(encoding='utf-8'); size = meta(html, 'ukuran'); errors.clear()
            if not size: print('FAIL ', p.name, 'has no <meta name="ukuran">'); bad += 1; continue
            w, h = map(int, size.split('x')); page.set_viewport_size({'width': w, 'height': h}); page.goto(p.as_uri(), wait_until='load'); page.evaluate('document.fonts.ready.then(() => new Promise((r) => setTimeout(() => requestAnimationFrame(() => requestAnimationFrame(r)), 150)))')
            sw, sh = page.evaluate('[document.documentElement.scrollWidth, document.documentElement.scrollHeight]')
            if sw > w or sh > h: errors.append(f'the page needs {sw}x{sh}')
            out = OUT / f'{p.stem}.{meta(html, "format", "png")}'; save(page.screenshot(), out); n = out.stat().st_size
            if n > LIMIT: errors.append('over 400 kB')
            print('WARN ' if errors else 'ok   ', os.path.relpath(out), f'{w}x{h}', f'{n // 1000} kB', '; '.join(errors)); bad += bool(errors)
        ctx.close()
    sys.exit(bool(bad))


if __name__ == '__main__': main()

"""Dev-only: does the service worker rule the game's page, and does the page open without a network?

  python tools/cek_pwa.py --url "http://localhost:8103/touring-fun?pwa=1"
  python tools/cek_pwa.py --url https://example.org/touring-fun

Opens the page in headless Brave, waits for the worker, loads the page again and reports who rules it (the scopes of the workers,
the worker of the page, what the manifest names as start and area). Then it cuts the network and loads the page once more.
On a development server the worker is registered only with ?pwa=1 (pasang.js). --sajikan <folder> serves a built site on --port first,
the way the site's host does: /touring-fun is the page, /touring-fun/ is sent on to it, and the lines of the file _headers are obeyed.
--profil <folder> keeps the browser's profile there, so a second run is a visitor who comes back (with the worker of the release before).
"""
import argparse, functools, http.server, json, os, sys, tempfile, threading, time
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'
TMP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.work', 'tmp'); os.makedirs(TMP, exist_ok=True)  # browser profiles go here, not to the system drive
LAPOR = """async () => { const r = await navigator.serviceWorker.getRegistrations(), c = navigator.serviceWorker.controller, m = document.querySelector('link[rel=manifest]'); let man = null;
  try { const u = new URL(m.href), d = await (await fetch(u)).json(); man = { id: d.id, start: new URL(d.start_url, u).pathname, scope: new URL(d.scope, u).pathname }; } catch (e) { man = String(e); }
  return { page: location.pathname, scopes: r.map((x) => new URL(x.scope).pathname), ruledBy: c ? new URL(c.scriptURL).pathname : null, manifest: man, game: !!window.__g }; }"""


def sajikan(folder, port):  # a built site, served like the host serves it
    kepala = {}; f = os.path.join(folder, '_headers')
    if os.path.exists(f):
        jalur = None
        for b in open(f, encoding='utf-8').read().splitlines():
            if b.strip() and not b.startswith((' ', '\t')): jalur = b.strip()
            elif b.strip() and jalur and ':' in b: kepala.setdefault(jalur, []).append([x.strip() for x in b.split(':', 1)])

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def end_headers(self):
            for k, v in kepala.get(urlsplit(self.path).path, []): self.send_header(k, v)
            self.send_header('Cache-Control', 'no-store'); super().end_headers()
        def do_GET(self):
            u = urlsplit(self.path); p = u.path
            if len(p) > 1 and p.endswith('/') and os.path.exists(os.path.join(folder, p.strip('/'), 'index.html')):  # drop-trailing-slash
                self.send_response(307); self.send_header('Location', p.rstrip('/') + ('?' + u.query if u.query else '')); self.end_headers(); return
            if os.path.exists(os.path.join(folder, p.strip('/'), 'index.html')) and p != '/': self.path = p + '/index.html'
            super().do_GET()
    s = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(H, directory=folder)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--url', required=True); ap.add_argument('--load', type=float, default=240)
    ap.add_argument('--sajikan', default=None, help='folder of a built site to serve first'); ap.add_argument('--port', type=int, default=8103); ap.add_argument('--profil', default=None, help='folder that keeps the browser profile between runs')
    a = ap.parse_args(); s = sajikan(os.path.abspath(a.sajikan), a.port) if a.sajikan else None
    if a.profil: os.makedirs(a.profil, exist_ok=True)
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as sementara:
        prof = os.path.abspath(a.profil) if a.profil else sementara
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, viewport={'width': 1280, 'height': 720},
                                                    args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--disable-brave-update', '--no-first-run'])
        page = ctx.pages[0] if ctx.pages else ctx.new_page(); galat = []; page.on('console', lambda m: galat.append(m.text) if m.type == 'error' else None)
        def buka(nama, muat):
            try:
                muat(); page.wait_for_function('window.__g || window.__err', timeout=a.load * 1000); time.sleep(3)
                print(nama + ':', json.dumps(page.evaluate(LAPOR)))
            except Exception as e: print(nama + ': FAILED', str(e).splitlines()[0][:200])
        buka('first visit', lambda: page.goto(a.url, wait_until='domcontentloaded'))
        try: page.evaluate('() => Promise.race([navigator.serviceWorker.ready, new Promise((r) => setTimeout(r, 15000))]).then(() => 1)')
        except Exception as e: print('no worker:', str(e)[:200])
        buka('second visit', lambda: page.reload(wait_until='domcontentloaded'))
        ctx.set_offline(True); buka('without a network', lambda: page.reload(wait_until='domcontentloaded')); ctx.set_offline(False)
        for e in galat[:12]: print('console error:', e[:300])
        ctx.close()
    if s: s.shutdown()


if __name__ == '__main__': main()

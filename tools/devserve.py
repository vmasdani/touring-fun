"""Dev-only static server with a fallback folder.

    python tools/devserve.py --port 8101 --root .work/grafik --fallback .

A file is served from --root when it exists there, otherwise from --fallback. This lets a working copy
hold only the code while the large assets stay in the main folder. Nothing is cached by the browser.
"""
import argparse, mimetypes, os, sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote, urlsplit

MIME = {'.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
        '.json': 'application/json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream', '.hdr': 'application/octet-stream', '.webp': 'image/webp',
        '.jpg': 'image/jpeg', '.png': 'image/png', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.md': 'text/plain; charset=utf-8'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, default=8100); ap.add_argument('--root', default='.'); ap.add_argument('--fallback', default=None)
    a = ap.parse_args(); roots = [os.path.abspath(a.root)] + ([os.path.abspath(a.fallback)] if a.fallback else [])

    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *args): pass

        def find(self):
            rel = unquote(urlsplit(self.path).path).lstrip('/') or 'index.html'
            for r in roots:
                p = os.path.abspath(os.path.join(r, rel))
                if p.startswith(r + os.sep) and os.path.isfile(p): return p
            return None

        def do_GET(self, body=True):
            p = self.find()
            if not p:
                self.send_response(404); self.send_header('Content-Length', '9'); self.end_headers(); self.wfile.write(b'Not found'); return
            ext = os.path.splitext(p)[1].lower(); size = os.path.getsize(p)
            self.send_response(200); self.send_header('Content-Type', MIME.get(ext) or mimetypes.guess_type(p)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(size)); self.send_header('Cache-Control', 'no-store'); self.end_headers()
            if body:
                with open(p, 'rb') as f: self.wfile.write(f.read())

        def do_HEAD(self): self.do_GET(False)

    print(f'serving {roots} at http://localhost:{a.port}/', flush=True)
    try: ThreadingHTTPServer(('127.0.0.1', a.port), H).serve_forever()
    except KeyboardInterrupt: sys.exit(0)


if __name__ == '__main__': main()

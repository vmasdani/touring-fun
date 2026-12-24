"""Dev-only: reads the samples of the main road from a running copy of the game (terrain.js alone, no 3D) and saves them.

    python tools/kota_dump.py --port 8112 --out tools/kota_utama.json      # from the untouched copy: the reference
    python tools/kota_dump.py --port 8102 --out .work/jakarta/utama.json   # from the edited copy, for kota_cek.py --utama

The file holds X, Z, Y, H, W, LIFT of every sample (full float precision) plus the city places. kota_buat.py needs the reference as input.
"""
import argparse, json, tempfile
from playwright.sync_api import sync_playwright
BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'
JS = """async () => { const map = document.createElement('script'); const t = await import('/jalan-desa/src/gunung/terrain.js'), A = (a) => Array.from(a.slice(0, t.M)), S = await import('/jalan-desa/src/gunung/simpang.js');
  return { M: t.M, DS: t.DS, X: A(t.X), Z: A(t.Z), Y: A(t.Y), H: A(t.H), W: A(t.W), LIFT: A(t.LIFT), all: [t.X, t.Z, t.Y, t.H, t.W].map((a) => { let h = 5381; const u = new Uint32Array(a.buffer); for (const v of u) h = (Math.imul(h, 33) ^ v) >>> 0; return h; }),
    places: t.PLACES.filter((p) => !p.site && (p.free || t.ZN[p.i] >= 3)).map((p) => ({ id: p.id, x: p.free ? p.free[0] : t.X[p.i], z: p.free ? p.free[1] : t.Z[p.i], free: !!p.free })),
    ways: S.WAYS.map((w) => ({ id: w.id, kind: w.kind, hw: w.hw, x: w.x, z: w.z })), lots: S.LOTS, mall: S.MALL }; }"""
ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
    c = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True); p = c.pages[0] if c.pages else c.new_page(); p.route('**/main.js', lambda r: r.abort())
    p.goto(f'http://localhost:{a.port}/', wait_until='domcontentloaded'); d = p.evaluate(JS); json.dump(d, open(a.out, 'w')); print('samples', d['M'], 'hash of X Z Y H W over all regions', d['all'], 'places', [(q['id'], round(q['x'], 1), round(q['z'], 1)) for q in d['places']]); c.close()

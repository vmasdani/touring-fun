"""Dev-only: sheets of hours. One place, one camera, one picture for every hour, joined into one sheet; many sheets in one browser.

    python tools/lembar_jam.py --port 8105 --out .work/shots --pre cahaya_ kelok=@kelok monas=@monas,grafik=rendah barat=@citepus,lihat=barat,jam=17:17.5:18

    name=@place[,key=value...]   jam: the hours, with : between them (default: a clear day in 14 steps); cuaca: 0 clear, 1 cloudy, 2 rain (several with :, one row of pictures each);
      grafik: rendah, sedang, tinggi; pandang: 0 near, 1 far, 2 first person; lihat: utara, barat, selatan, timur or degrees (0 north, 90 west) instead of along the road, sisi: turn against the bike;
      langit: fixed skies of the menu instead of hours (cerah:senja:malam); mobil: vehicles; kolom: columns; js: probe code run after the jump (no commas)
Prints for every picture the mean brightness (0..255, whole picture) and the mean colour. Time, clouds, rain and mist are held still, so two sheets of two versions show the same thing.
"""
import argparse, base64, io, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageStat

HARI = '5.5:6:6.5:7.5:10:13:15.5:16.5:17.25:17.75:18.25:19:21:1'
SIAP = """async (o) => { const g = window.__g, w = (ms) => new Promise((r) => setTimeout(r, ms)); g.opt.mute = true; g.G.manual = false; g.look.t = 0; g.look.x = 0; g.G.view = +(o.pandang || 0); g.setGrafik(o.grafik || 'sedang');
  g.opt.cars = +(o.mobil || 0); g.traffic.fill(g.opt.cars, g.P.s); if (o.js) await new Function('return (async () => {' + o.js + '})()')(); g.waktu.speed = 0.0001; await w(1500); g.G.manual = true; g.look.t = 1e9;
  const A = { utara: 0, barat: 90, selatan: 180, timur: 270 }; g.look.x = o.lihat !== undefined ? ((A[o.lihat] ?? +o.lihat) * Math.PI) / 180 - g.P.yaw : ((+o.sisi || 0) * Math.PI) / 180; return [g.P.x, g.P.y, g.P.z, g.P.yaw]; }"""
SATU = """async ([h, c, langit]) => { const g = window.__g, W = g.waktu, { uCl } = await import('/jalan-desa/src/awan.js'); W.speed = 0.0001; if (langit) await W.pilih(langit, 0); else { if (W.mode !== 'jalan') await W.pilih('jalan', 0); W.set(h); } W.kabut = 0; W.acara = null; W.awan = c > 0 ? 1 : 0; W.hujan = W.basah = c > 1 ? 1 : 0;
  g.renderer.setPixelRatio(1); g.renderer.setSize(960, 540, false); for (let i = 0; i < 26; i++) { uCl.value.x = 0.3; uCl.value.y = 0.2; g.G.state = 'play'; g.draw(i < 20 ? 0.05 : 0.004); if (i % 6 === 5) await new Promise((r) => setTimeout(r, 16)); } return g.renderer.domElement.toDataURL('image/jpeg', 0.93); }"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', type=int, default=8080); ap.add_argument('--out', default='.work/shots'); ap.add_argument('--pre', default=''); ap.add_argument('--load', type=float, default=150); ap.add_argument('--lebar', type=int, default=640); ap.add_argument('items', nargs='+')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); errors = []
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=shot.TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=shot.BRAVE, headless=True, viewport={'width': 960, 'height': 540},
                                                    args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--disable-brave-update', '--no-first-run'])
        p = ctx.pages[0] if ctx.pages else ctx.new_page()
        p.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None); p.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        p.goto(f'http://localhost:{a.port}/', wait_until='domcontentloaded')
        try: p.wait_for_function('window.__g || window.__err', timeout=a.load * 1000)
        except Exception as e: print('LOAD TIMEOUT', e); print('\n'.join(errors)); ctx.close(); sys.exit(2)
        if p.evaluate('window.__err || null'): print('LOAD ERROR', p.evaluate('window.__err')); ctx.close(); sys.exit(2)
        for item in a.items:
            name, v = item.split('=', 1); q = v.split(','); o = dict(k.split('=', 1) for k in q[1:]); p.evaluate('window.__g.G.manual = false')
            r = p.evaluate(shot.GO, [q[0].lstrip('@'), None]); r != 'ok' and print(name, r); at = p.evaluate(SIAP, o); gb = []
            for c in o.get('cuaca', '0').split(':'):
                for h in (o['langit'].split(':') if 'langit' in o else o.get('jam', HARI).split(':')):
                    s = p.evaluate(SATU, [0 if 'langit' in o else float(h), int(c), h if 'langit' in o else None]); im = Image.open(io.BytesIO(base64.b64decode(s.split(',', 1)[1]))).convert('RGB'); m = ImageStat.Stat(im).mean
                    n = h if 'langit' in o else '%02d:%02d' % (int(float(h)), round(float(h) % 1 * 60)); n += ['', ' cloudy', ' rain'][int(c)]; gb.append((n, im)); print(f'{name} {n}: {0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]:.0f}  rgb ' + ' '.join('%.0f' % k for k in m), flush=True)
            cols = int(o.get('kolom', 0)) or (1 if len(gb) < 2 else 2 if len(gb) < 5 else 3 if len(gb) < 10 else 4); w, h = a.lebar, a.lebar * 9 // 16; S = Image.new('RGB', (w * cols, h * ((len(gb) + cols - 1) // cols))); d = ImageDraw.Draw(S)
            for i, (n, im) in enumerate(gb): x, y = w * (i % cols), h * (i // cols); S.paste(im.resize((w, h), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + 7 * len(n) + 10, y + 16], fill=(0, 0, 0)); d.text((x + 5, y + 2), n, fill=(255, 255, 255))
            f = os.path.join(a.out, a.pre + name + '.png'); S.save(f); print('sheet', os.path.abspath(f), [round(k, 1) for k in at], flush=True)
        for e in dict.fromkeys(errors): print('console:', e[:400])
        ctx.close()


if __name__ == '__main__': main()

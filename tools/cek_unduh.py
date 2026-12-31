"""Dev-only: megabytes over the wire for a first visit of the game, until the menu is ready and after a ride has started.

    python tools/cek_unduh.py https://<host>/touring-fun

Measure on the published site: a local server sends the files unpacked, which is about 90 MB instead of 56.
The first number is KIRA in jalan-desa/src/gunung/muat.js. Uses the installed Brave, as tools/shot.py does.
"""
import collections, os, sys, tempfile, time
from playwright.sync_api import sync_playwright

BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'
TMP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.work', 'tmp'); os.makedirs(TMP, exist_ok=True)

with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
    ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, viewport={'width': 1280, 'height': 720},
                                                args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--disable-brave-update', '--no-first-run'])
    page = ctx.pages[0] if ctx.pages else ctx.new_page(); cdp = ctx.new_cdp_session(page); cdp.send('Network.enable'); url, size = {}, collections.Counter()
    cdp.on('Network.requestWillBeSent', lambda e: url.__setitem__(e['requestId'], e['request']['url']))
    cdp.on('Network.loadingFinished', lambda e: size.__setitem__(e['requestId'], e['encodedDataLength']))

    def lapor(nama):
        jenis = collections.Counter()
        for k, v in size.items(): jenis[os.path.splitext(url.get(k, '').split('?')[0])[1] or '(page)'] += v
        print('%s: %.1f MB in %d files | %s' % (nama, sum(size.values()) / 1048576, len(size), ', '.join('%s %.1f' % (k, v / 1048576) for k, v in jenis.most_common(6))), flush=True)

    page.goto(sys.argv[1], wait_until='domcontentloaded'); page.wait_for_function('window.__g || window.__err', timeout=300000); time.sleep(6); lapor('menu ready')
    page.evaluate("() => { const g = window.__g; g.opt.mute = true; g.start(); }"); time.sleep(40); lapor('riding, 40 s')
    for v, u in sorted(((v, url.get(k, '')) for k, v in size.items()), reverse=True)[:8]: print('  %.1f MB %s' % (v / 1048576, u.split('/')[-1]))
    ctx.close()

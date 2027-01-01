"""Dev-only: a picture of every screen of the game (menus, bike selection, map, HUD) in one headless Brave, and one sheet of all.

    python tools/layar.py --port 8101 --out .work/ui --pre a_
    python tools/layar.py --port 8101 --out .work/ui --pre hp_ --w 740 --h 360 --touch
    python tools/layar.py --port 8101 --out .work/ui --pre en_ --en --pad --only menu,pilih,peta

--en: English. --pad: the button prompts of a gamepad (body class pad-on). --touch: a phone (touch screen, body class touch).
--banding <prefix>: compare the sizes of all buttons with an earlier run (its <prefix>ukur.json). Every run lists texts that are cut off.
--only: names from the list below (a name also matches everything that starts with it). --cols: pictures per row of the sheet.
Screens: menu (one per tab), pilih, ubah (bike selection with a tab open), kontrol, papan, kopi, buku, psa, sirkuit, hud, isyarat
(hint and toast), peta, muat (loading screen), foto. It reaches them by clicking the game's own buttons, so a screen that is
missing in the sheet means its button is gone. Needs a running server (tools/devserve.py) and `pip install playwright pillow`.
"""
import argparse, json, os, sys, tempfile, time
from playwright.sync_api import sync_playwright
from PIL import Image

# every button that is shown: its size, and whether its text is cut off or leaves its box; and every box that hides part of its content
UKUR = """() => { const R = { b: {}, potong: [] }, lihat = (e) => e.offsetParent && getComputedStyle(e).visibility !== 'hidden', nama = (e) => e.id || (e.closest('[id]')?.id || '') + '>' + (e.value || e.textContent.trim().slice(0, 24));
  const akar = [...document.querySelectorAll('.screen.on, body.playing #hud, #foto, #yt, #musik.on')];
  for (const a of akar) for (const e of a.querySelectorAll('button, a.sec')) { if (!lihat(e) || e.closest('.tabp:not(.on)')) continue; const q = e.getBoundingClientRect(), p = e.parentElement.getBoundingClientRect(); R.b[nama(e)] = [Math.round(q.width), Math.round(q.height)]; if (e.scrollWidth > e.clientWidth + 1 || q.right > innerWidth + 1 || q.left < -1) R.potong.push(nama(e) + ' ' + e.scrollWidth + '>' + e.clientWidth); }
  for (const a of akar) for (const e of a.querySelectorAll('.seg, .opt, .card, .kp, .pIsi, .aksi, .ubin, #mTab, .mAtas, #pTab, .pTb, h1, h2')) { if (!lihat(e) || e.closest('.tabp:not(.on)')) continue; const o = getComputedStyle(e).overflowX; if (e.scrollWidth > e.clientWidth + 1 && o !== 'auto' && o !== 'scroll') R.potong.push((e.id || e.className || e.tagName) + ' ' + e.scrollWidth + '>' + e.clientWidth); }
  return R; }"""

BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'
TMP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.work', 'tmp'); os.makedirs(TMP, exist_ok=True)


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8101); ap.add_argument('--path', default='/'); ap.add_argument('--out', default='.work/ui'); ap.add_argument('--pre', default='')
    ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720); ap.add_argument('--en', action='store_true'); ap.add_argument('--pad', action='store_true'); ap.add_argument('--touch', action='store_true')
    ap.add_argument('--mp', action='store_true', help='write a line of online mode into the HUD, to see where it stands'); ap.add_argument('--banding', default='', help='prefix of an earlier run in the same folder: report buttons that are gone or higher than then'); ap.add_argument('--only', default=''); ap.add_argument('--cols', type=int, default=3); ap.add_argument('--load', type=float, default=180); ap.add_argument('--place', default='kelok')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); only = [s for s in a.only.split(',') if s]; made = []; errors = []; ukur = {}
    with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True, dir=TMP) as prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=BRAVE, headless=True, viewport={'width': a.w, 'height': a.h}, has_touch=a.touch,
                                                    args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--disable-brave-update', '--no-first-run'])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None); page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        if a.en: page.add_init_script("try { const k = 'jalan-gunung'; localStorage.setItem(k, JSON.stringify({ ...JSON.parse(localStorage.getItem(k) || '{}'), bahasa: 'en' })) } catch (e) {}")
        page.goto(f'http://localhost:{a.port}{a.path}', wait_until='domcontentloaded')
        try: page.wait_for_function('window.__g || window.__err', timeout=a.load * 1000)
        except Exception as e: print('LOAD TIMEOUT', e); print('\n'.join(errors)); ctx.close(); sys.exit(2)
        page.evaluate('() => { window.__g.opt.mute = true }')
        if a.pad: page.evaluate("() => document.body.classList.add('pad-on', 'pad-pernah')")
        if a.touch: page.evaluate("() => document.body.classList.add('touch')")
        time.sleep(2.5)
        klik = lambda i: page.evaluate("(i) => { const e = document.getElementById(i) || document.querySelector(i); if (!e || e.hidden) return false; e.click(); return true; }", i)
        state = lambda: page.evaluate('() => window.__g.G.state')
        mau = lambda n: not only or any(n.startswith(o) for o in only)

        def foto(n, tunggu=0.5):
            time.sleep(tunggu); f = os.path.join(a.out, a.pre + n + '.png'); page.screenshot(path=f); made.append(f); u = page.evaluate(UKUR); ukur[n] = u; print('saved', n, state(), ('CUT OFF: ' + '; '.join(u['potong'])) if u['potong'] else '')

        if mau('menu'):
            for t in ['diri', 'kemudi', 'dunia', 'grafik']:
                if klik(f'#mTab button[value={t}]'): foto('menu-' + t)
            klik('#mTab button[value=diri]')
        if mau('pilih') or mau('ubah'):
            if klik('motorGo'):
                if mau('pilih'): foto('pilih', 3)
                if mau('ubah'): page.keyboard.press('KeyC'); foto('ubah', 1.2); page.keyboard.press('ArrowRight'); foto('ubah2', 1.2); page.keyboard.press('Escape')
                time.sleep(0.3); page.keyboard.press('Escape'); time.sleep(0.5)
        for n, b in [('kontrol', 'kontrolGo'), ('papan', 'papanGo'), ('kopi', 'kopiGo'), ('buku', 'bukuGo')]:
            if mau(n) and klik(b): foto(n, 1.2); page.keyboard.press('Escape'); time.sleep(0.4)
        if mau('sirkuit') and klik('sirkuitGo'): foto('sirkuit', 1.2); klik('sback'); time.sleep(0.5)
        if mau('hud') or mau('peta') or mau('isyarat') or mau('foto') or mau('psa'):
            if state() != 'menu': print('not in the menu:', state())
            klik('go')
            if mau('psa'): foto('psa', 1.2)
            time.sleep(0.6); klik('siap'); time.sleep(1.5)
            if a.mp: page.evaluate("() => { document.getElementById('mpA').textContent = 'ONLINE'; document.getElementById('mpB').textContent = '12 bermain, 3 di sini'; window.__g.musik?.toggle?.(); }")
            page.evaluate("(pl) => { const g = window.__g, p = g.PLACES.find((q) => q.id === pl); if (p) g.teleport(p.s, p.name, p.free); }", a.place); time.sleep(4)
            if mau('hud'): foto('hud', 1.5)
            if mau('isyarat'):
                page.evaluate("() => { const h = document.getElementById('hint'); h.innerHTML = '<kbd class=\"kb\">E</kbd><kbd class=\"gp A\">A</kbd> Masuk ke terowongan ke Bandung'; h.className = 'on'; document.getElementById('tA').textContent = 'Kelok Sembilan'; document.getElementById('tB').textContent = 'Tempat baru di buku perjalanan'; document.getElementById('toast').className = 'on place'; }")
                foto('isyarat', 0.2); page.evaluate("() => { document.getElementById('hint').className = '' }")
            if mau('foto'): page.keyboard.press('KeyF'); foto('foto', 1.5); page.keyboard.press('KeyF'); time.sleep(0.5)
            if mau('peta'): page.evaluate('() => window.__g.openMap()'); foto('peta', 2.5); page.keyboard.press('Escape'); time.sleep(0.4)
        if mau('muat'):
            page.evaluate("() => { for (const e of document.querySelectorAll('.screen')) e.classList.toggle('on', e.id === 'load'); document.body.classList.remove('playing'); }"); foto('muat', 0.3)
        print('frame ms (menu closed, riding):' if state() == 'play' else 'frame ms:', page.evaluate("() => new Promise((res) => { let n = 0, t0 = performance.now(); const f = () => { if (++n >= 60) res(((performance.now() - t0) / 60).toFixed(1)); else requestAnimationFrame(f); }; requestAnimationFrame(f); })"))
        for e in errors[:20]: print('console error:', e[:300])
        ctx.close()
    json.dump(ukur, open(os.path.join(a.out, a.pre + 'ukur.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    if a.banding:  # against the sizes of an earlier run: what is gone, and what grew higher (a text that now wraps)
        lama = json.load(open(os.path.join(a.out, a.banding + 'ukur.json'), encoding='utf-8'))
        for n, u in ukur.items():
            for k, (w, h) in u['b'].items():
                o = lama.get(n, {}).get('b', {}).get(k)
                if o and h > o[1] + 2: print('HIGHER', n, k, o, '->', [w, h])
            gone = [k for k in lama.get(n, {}).get('b', {}) if k not in u['b']]
            if gone: print('GONE', n, gone)
    if made:
        k = a.cols; im = [Image.open(f).convert('RGB') for f in made]; w = min(640, im[0].width); h = round(im[0].height * w / im[0].width); rows = (len(im) + k - 1) // k
        S = Image.new('RGB', (w * k + 6 * (k - 1), rows * h + 6 * (rows - 1)), (40, 40, 40))
        for i, m in enumerate(im): S.paste(m.resize((w, h), Image.LANCZOS), ((i % k) * (w + 6), (i // k) * (h + 6)))
        f = os.path.join(a.out, a.pre + 'lembar.png'); S.save(f); print('sheet', os.path.abspath(f))


main()

"""Checks accounts and the cloud save in the game (simpanan.js) against a local accounts server, with two browser contexts as two devices.

    python tools/devserve.py --port 8101 --root .
    python tools/cek_akun.py --port 8101 [--server 8789] [--out .work/shots/akun] [--tmp .work/tmp] [--only uji|hapus|gambar|jam]

uji: plays through the rules, every line is "ok" or "FAIL". gambar: pictures of the button and of every view at 1920 x 1080 and 844 x 390. jam: counts the requests of an hour of riding and an hour of standing still
(the clock of the syncing runs 20 times as fast, the ride does not).
It starts the server itself (server/node_modules must be there: npm ci), on a fresh database in a new folder under --tmp (it is not deleted), stops and starts it in the middle, and ends it. The page is opened with ?mp=ws://localhost:<server>/touring-fun-mp/ws.
Needs about ten minutes, because the game is loaded a dozen times. The helpers in the page are tools/cek_akun.js.
"""
import argparse, json, os, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.path.abspath(sys.argv[sys.argv.index('--tmp') + 1]) if '--tmp' in sys.argv else os.path.join(ROOT, '.work', 'tmp'); os.makedirs(TMP, exist_ok=True)
BRAVE = r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe'; UJI = open(os.path.join(ROOT, 'tools', 'cek_akun.js'), encoding='utf-8').read(); SANDI = 'rahasia-123'; gagal = []


def ok(c, what, info=None):
    print(('ok   ' if c else 'FAIL ') + what + ('' if c or info is None else ' ' + json.dumps(info, ensure_ascii=False)), flush=True)
    if not c: gagal.append(what)


class Peladen:
    """cf dev on a folder of its own; the same folder again after a stop, so the accounts stay"""
    def __init__(self, port, dir):
        self.port, self.dir, self.p = port, dir, None; self.env = {**os.environ, 'AKUN_DB': '00000000-0000-4000-8000-000000000000', 'TEMP': TMP, 'TMP': TMP, 'CI': '1'}; self.cf = os.path.join(ROOT, 'server', 'node_modules', '.bin', 'cf.cmd')
        if self.buka(): sys.exit(f'port {port} is in use')
        subprocess.run([self.cf, 'd1', 'migrations', 'apply', self.env['AKUN_DB'], '--local', '--persist-to', dir], cwd=os.path.join(ROOT, 'server'), env=self.env, capture_output=True, check=True)

    def buka(self):
        with socket.socket() as s: s.settimeout(0.5); return s.connect_ex(('127.0.0.1', self.port)) == 0

    def nyala(self):
        self.p = subprocess.Popen([self.cf, 'dev', '--', '--port', str(self.port), '--var', 'DEV:1', '--persist-to', self.dir], cwd=os.path.join(ROOT, 'server'), env=self.env, stdout=open(os.path.join(self.dir, 'log.txt'), 'a'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=0x08000000)
        for _ in range(120):
            time.sleep(0.5)
            try: urllib.request.urlopen(f'http://localhost:{self.port}/touring-fun-mp/akun/nama?n=Budi', timeout=3).read(); return
            except urllib.error.HTTPError: return
            except Exception: pass
        sys.exit('the accounts server does not start, see ' + self.dir)

    def hitung(self, cara): return open(os.path.join(self.dir, 'log.txt'), encoding='utf-8', errors='replace').read().count(cara + ' /touring-fun-mp/akun/') # requests so far; a page that is being closed does not report its last one to Playwright

    def mati(self):
        if self.p: subprocess.run(['taskkill', '/PID', str(self.p.pid), '/T', '/F'], capture_output=True); self.p = None
        for _ in range(40):
            if not self.buka(): return
            time.sleep(0.25)
        print('the server is still listening on', self.port)


class Alat:
    """one device: a browser context with its own storage"""
    def __init__(self, br, a, w=1280, h=720, touch=False, en=False):
        self.a = a; self.ctx = br.new_context(viewport={'width': w, 'height': h}, has_touch=touch); self.touch = touch; self.page = None; self.err = []; self.minta = []
        self.ctx.add_init_script("try { const k = 'jalan-gunung', o = JSON.parse(localStorage.getItem(k) || '{}'); localStorage.setItem(k, JSON.stringify({ grafik: 'rendah', grafikUkur: 1, mute: true, ...o" + (", bahasa: 'en'" if en else '') + " })) } catch (e) {}")

    def muat(self, mp=True, lagi=True):
        if not self.page:
            self.page = self.ctx.new_page(); self.page.on('console', lambda m: self.err.append(m.text + ' ' + str((m.location or {}).get('url', ''))) if m.type == 'error' else None); self.page.on('pageerror', lambda e: self.err.append('pageerror: ' + str(e)))
            self.page.on('request', lambda r: self.minta.append(r.method + ' ' + r.url.split('/akun/')[1].split('?')[0]) if '/touring-fun-mp/akun/' in r.url and r.method != 'OPTIONS' else None)
        t = time.time(); self.page.goto(f'http://localhost:{self.a.port}/' + (f'?mp=ws://localhost:{self.a.server}/touring-fun-mp/ws' if mp else ''), wait_until='domcontentloaded')
        try: self.page.wait_for_function('window.__g || window.__err', timeout=180000)
        except Exception:
            print('load timeout', self.err[-3:]); self.tutup()
            if lagi: time.sleep(60); return self.muat(mp, False)
            raise
        if self.touch: self.page.evaluate("() => document.body.classList.add('touch')")
        self.page.wait_for_function('window.__g.simpanan'); self.page.evaluate(UJI); time.sleep(1); self.lama = time.time() - t; return self

    def __call__(self, f, *q): return self.page.evaluate('([f, q]) => window.uji[f](...q)', [f, list(q)])
    def js(self, s): return self.page.evaluate('async () => { const __g = window.__g, S = __g.simpanan; ' + s + ' }')
    def tutup(self):
        if self.page: self.page.close(); self.page = None
    def foto(self, n): time.sleep(0.5); os.makedirs(self.a.out, exist_ok=True); f = os.path.join(self.a.out, n + '.png'); self.page.screenshot(path=f); print('saved', os.path.abspath(f), flush=True)
    def milik(self): k = self('keadaan'); return [k[x] for x in ('uang', 'motor', 'tempat', 'km')]


def uji(br, a, P):
    A = Alat(br, a); A.muat(mp=False); k = A('keadaan'); ok(not k['pojok'] and k['warna'] == 0 and not A.minta and not k['simpananDiToko'] and not k['akunDiToko'], 'a page without any server: no button, nothing asked, nothing stored', [k, A.minta]); A.tutup()
    A.muat(); k = A('keadaan'); ok(k['pojok'] and k['lampu'] == '0' and not A.minta and not k['simpananDiToko'], 'no account: grey, nothing asked, nothing stored', [k, A.minta])
    ok(A('karier', 'grand'), 'career started'); A('maju', {'uang': 40000000, 'beli': 'beat', 'tempat': 3, 'km': 12000}); ok(not A.minta and not A('keadaan')['simpananDiToko'], 'playing without an account asks nothing')
    # sign-up
    A('buka'); r = A('daftar', 'Bu', SANDI); ok('3 sampai 16' in r['pesan'], 'a name too short: words', r); r = A('daftar', 'Budi 01', 'pendek'); ok('8 sampai 72' in r['pesan'] and not A.minta, 'a password too short: words, nothing asked', r)
    r = A('daftar', 'Budi 01', SANDI); kode = A.page.evaluate("() => [...document.querySelectorAll('#akKodeB b')].map((b) => b.textContent).join('-')"); ok(r['lihat'] == 'kode' and len(kode) == 19, 'sign-up: the recovery code'); A.page.keyboard.press('Escape'); ok(A('keadaan')['lihat'] == 'kode', 'the code screen is not left with Esc')
    ok(A('tekan', 'Sudah kucatat') == 'isi', 'noted: the account'); k = A('keadaan'); ok(k['warna'] == 1 and k['rev'] == 1 and k['kata'] == 'Tersimpan' and k['namaOnline'] == 'Budi 01', 'green, saved as revision 1, and the online name is the account name', k); ok(not A.page.evaluate("(s) => JSON.stringify(localStorage).includes(s)", SANDI), 'the password is not stored')
    isiA = A.milik(); ok(A('tekan', 'Keluar') == 'masuk', 'log out'); k = A('keadaan'); ok(k['warna'] == 0 and not k['masuk'] and A.milik() == isiA, 'grey, local progress stays', k)
    r = A('masuk', 'Budi 01', 'salah-sekali'); ok(r == {'lihat': 'masuk', 'pesan': 'Nama atau sandi salah'}, 'a wrong password: words', r); r = A('masuk', 'budi_01', SANDI); k = A('keadaan'); ok(r['lihat'] == 'isi' and k['warna'] == 1 and k['rev'] == 1, 'log in again in another spelling: nothing to choose, nothing sent', [r, k]); A.tutup()
    # second device
    B = Alat(br, a); B.muat(); B('buka'); r = B('masuk', 'Budi 01', SANDI); k = B('keadaan'); ok(r['lihat'] == 'isi' and B.milik() == isiA and k['warna'] == 1, 'a fresh second device takes career and book at the log-in', [B.milik(), isiA, r]); ok(k['mode'] == 'santai', 'and stays casual'); B('tutup')
    B.js("document.getElementById('gaya').children[1].click(); await new Promise((r) => setTimeout(r, 2500));"); k = B('keadaan'); ok(k['mode'] == 'karier' and k['pakai'] in ('beat', 'grand'), 'career goes on there', k)
    B('maju', {'uang': 7000000, 'tempat': 2, 'km': 5000}); k = B('keadaan'); ok(k['warna'] == 2 and k['lampu'] == '2', 'a change: amber', k); B('buka'); B('tekan', 'Simpan sekarang'); k = B('keadaan'); ok(k['warna'] == 1 and k['rev'] == 2, 'save now: green, revision 2', k); isiB = B.milik(); B('tutup')
    n = len(A.minta); A.muat(); time.sleep(2); k = A('keadaan'); ok(A.milik() == isiB and k['state'] == 'menu' and k['warna'] == 1 and A.minta[n:] == ['GET simpan'], 'the first device takes it quietly at its next start, with one request', [A.milik(), isiB, k, A.minta[n:]])
    t = A.js("const s = document.getElementById('bukuT').textContent; return [s, document.getElementById('kSaldo').textContent, __g.opt.bike, __g.karier.s.motor]"); ok(t[2] == t[3], 'the bike of the career stands there', t)
    # both changed
    A('maju', {'uang': 1000000, 'tempat': 1}); A('sinkron'); isiA = A.milik(); B('maju', {'uang': 3000000, 'km': 9000}); isiB = B.milik(); B('sinkron'); time.sleep(1.5); k = B('keadaan'); ok(k['lihat'] == 'pilih' and k['state'] == 'akun' and k['warna'] == 3, 'both changed: the choice opens in the menu, red', k)
    ok(B('kartu', True) == 'isi' and B.milik() == isiA, 'the cloud is picked: this device has it', [B.milik(), isiA]); k = B('keadaan'); ok(k['cadangan'] and k['warna'] == 1, 'undo is offered', k)
    B('tekan', 'Urungkan'); k = B('keadaan'); ok(B.milik() == isiB and k['warna'] == 1 and k['rev'] == 4, 'undo: the own save is back and sent', [B.milik(), isiB, k]); B('maju', {'uang': 1}); B('sinkron'); ok(not B('keadaan')['cadangan'], 'after the next sync undo is gone'); isiB = B.milik()
    A('maju', {'uang': 2000000, 'km': 3000}); isiA = A.milik(); A('sinkron'); time.sleep(1.5); ok(A('keadaan')['lihat'] == 'pilih', 'the other device gets the choice'); ok(A('kartu', False) == 'isi' and A.milik() == isiA, 'its own save is picked'); k = A('keadaan'); ok(k['warna'] == 1 and k['rev'] == 6 and k['cadangan'], 'and sent; undo is offered', k)
    B('tutup'); B.muat(); time.sleep(2); ok(B.milik() == isiA and B('keadaan')['warna'] == 1, 'the second device takes that quietly', [B.milik(), isiA])
    # a conflict while riding
    A('tutup'); A('berkendara'); B('maju', {'uang': 5000000}); B('sinkron'); isiB = B.milik(); A('maju', {'uang': 1500000}); A('sinkron'); time.sleep(1.5); k = A('keadaan'); ok(k['state'] == 'play' and k['warna'] == 3 and k['konflik'], '409 during a ride: no screen, red', k); A('menu'); k = A('keadaan'); ok(k['state'] == 'akun' and k['lihat'] == 'pilih', 'the choice opens in the next menu', k)
    A('tutup'); time.sleep(1.5); k = A('keadaan'); ok(k['state'] == 'menu' and k['lampu'] == '3', 'put off: it does not open again by itself, still red', k); A('buka'); A('kartu', True); ok(A.milik() == isiB, 'picked later from the button', [A.milik(), isiB]); A('tutup')
    # an ended session
    B('buka'); B('tekan', 'Ganti sandi'); r = B('form', {'akLama': 'bukan-ini', 'akSandi': 'sandi-baru-1'}); ok(r['pesan'] == 'Sandi salah', 'change of password: wrong old one', r); r = B('form', {'akLama': SANDI, 'akSandi': 'sandi-baru-1'}); ok(r['lihat'] == 'isi' and r['pesan'] == 'Sandi diganti', 'password changed', r)
    A('maju', {'uang': 250000}); isiA = A.milik(); A('sinkron'); k = A('keadaan'); ok(k['warna'] == 3 and not k['masuk'] and A.milik() == isiA, 'the session of the other device ended: red, nothing lost', k); ok(A('buka') == 'masuk' and A('keadaan')['kata'] == 'Masuk lagi', 'it asks for the password'); r = A('masuk', 'Budi 01', 'sandi-baru-1'); k = A('keadaan'); ok(k['warna'] == 1 and A.milik() == isiA and r['lihat'] == 'isi', 'logged in again: sent, no choice', [k, r]); A('tutup'); B.tutup()
    # names
    C = Alat(br, a); C.muat(); r = C('namaOnline', 'Budi 01'); ok(r['state'] == 'nama' and r['teks'] == 'Nama sudah dipakai' and r['ikon'] and r['masuk'] and r['nama'] == '', 'a registered name on the online name screen: taken, with a log-in button', r); n = len(C.minta); r = C('namaOnline', 'Sari'); ok(r['state'] == 'papan' and r['nama'] == 'Sari' and C.minta[n:] == ['GET nama'], 'a free name goes through, asked once', [r, C.minta]); r = C('namaOnline', 'Al'); ok(r['nama'] == 'Al', 'a name too short for an account goes through', r)
    # recovery
    C('buka'); C('tekan', 'Lupa sandi'); r = C('form', {'akNama': 'Budi 01', 'akKode': 'AAAA-AAAA-AAAA-AAAA', 'akSandi': 'sandi-baru-2'}); ok(r['pesan'] == 'Nama atau kode salah', 'a wrong recovery code', r); r = C('form', {'akNama': 'Budi 01', 'akKode': kode.lower(), 'akSandi': 'sandi-baru-2'}); ok(r['lihat'] == 'kode' and len(r['kode']) == 16 and r['kode'] != kode.replace('-', ''), 'the recovery code: a new code', r['lihat']); C('tekan', 'Sudah kucatat'); k = C('keadaan'); ok(k['warna'] == 1 and C.milik() == A.milik(), 'and logged in, with the save', k); C.tutup()
    A('maju', {'uang': 1}); A('sinkron'); A('buka'); A('masuk', 'Budi 01', 'sandi-baru-2'); ok(A('keadaan')['warna'] == 1, 'the first device logs in with the new password'); A('tutup')
    # the server goes away
    e0 = len(A.err); P.mati(); A('maju', {'uang': 600000}); isiA = A.milik(); A('sinkron'); k = A('keadaan'); ok(k['warna'] == 2 and k['lampu'] == '2' and k['pesan'] == '' and A.milik() == isiA, 'the server is gone: amber, no error text', k); A('buka'); k = A('keadaan'); ok(k['kata'] == 'Belum terkirim' and k['pesan'] == '', 'also in the account screen', k); A('tutup')
    A.js('S.akun.lagi()'); A.muat(); k = A('keadaan'); ok(k['state'] == 'menu' and k['warna'] == 2 and A.milik() == isiA, f"a start without the server: amber, all there, loaded in {A.lama:.0f} s", k); ok(not [x for x in A.err[e0:] if '/akun/' not in x and ':%d' % a.server not in x and '404' not in x], 'no console error beyond the browser\'s own line for the refused connection', A.err[e0:][:6])
    P.nyala(); A.js('S.akun.lagi(); S.tS = Date.now() - 299000; clearTimeout(S.jam); S.jam = 0; S.jadwal();'); time.sleep(5); k = A('keadaan'); ok(k['warna'] == 1 and A.milik() == isiA, 'it is back: sent at the next save moment by itself', k)
    # leaving the page sends
    A('maju', {'uang': 350000}); isiA = A.milik(); n = len(A.minta); m = P.hitung('PUT'); A.page.goto('about:blank'); time.sleep(2); m = P.hitung('PUT') - m; A.muat(); time.sleep(1); k = A('keadaan'); ok(m == 1 and k['warna'] == 1 and A.milik() == isiA and A.minta[n:] == ['GET simpan'], 'leaving the page sends once (counted by the server); the next start finds it there', [m, k, A.minta[n:]])
    # the gamepad
    r = A('pad', 12); A.js("const b = document.getElementById('akunGo'); for (const e of document.querySelectorAll('.sel')) e.classList.remove('sel');"); A('buka'); r = A('pad', 15); ok(r['lihat'] == 'isi' and r['sel'] == 'Ganti sandi', 'gamepad: right', r); r = A('pad', 0); ok(r['lihat'] == 'sandi', 'gamepad: A opens it', r); r = A('pad', 12); ok(r['fokus'] in ('akSandi', 'akLama'), 'gamepad: up goes to the field', r); r = A('pad', 1); ok(r['lihat'] == 'isi', 'gamepad: B back', r); r = A('pad', 1); ok(r['state'] == 'menu', 'gamepad: B leaves', r); A('lepasPad')
    k = A.js("const L = []; __g.toMenu(); for (const i of [13, 15, 15, 15, 15, 15, 15, 15, 15]) { L.push((await window.uji.pad(i)).sel || 'akunGo'); if (document.querySelector('#akunGo.sel')) break; } const ada = document.querySelector('#akunGo.sel') !== null; window.uji.lepasPad(); return [ada, L];"); ok(k[0], 'gamepad: the button in the corner is reached', k)
    # delete
    A('buka'); A('tekan', 'Hapus akun'); r = A('form', {'akSandi': 'bukan-ini'}); ok(r['pesan'] == 'Sandi salah', 'delete: a wrong password', r); isiA = A.milik(); r = A('form', {'akSandi': 'sandi-baru-2'}); k = A('keadaan'); ok(r['lihat'] == 'masuk' and k['warna'] == 0 and not k['masuk'] and A.milik() == isiA, 'deleted: grey, local progress stays', k); n = len(A.minta); A('maju', {'uang': 5}); A('sinkron'); ok(len(A.minta) == n, 'and nothing is sent any more')
    hapus(br, a)
    print('full save:', A('penuh')); print('console errors of the first device:', sorted({x[:150] for x in A.err})); A.tutup(); [x.ctx.close() for x in (A, B, C)]


def hapus(br, a):
    # "Karier baru": the wipe is a change like any other, and the old career never comes back from the cloud
    A = Alat(br, a); A.muat(); A('karier', 'grand'); A('maju', {'uang': 40000000, 'beli': 'beat', 'tempat': 3, 'km': 12000}); ok(A('buka') == 'masuk' and A.js("return !!document.querySelector('#akIsi .hN')"), 'not logged in: "Karier baru" is on the log-in screen'); A('daftar', 'Hapus 1', SANDI); A('tekan', 'Sudah kucatat'); A('tutup'); ok(A.js("return document.getElementById('akunN').textContent") == 'Hapus 1', 'the name stands beside the button')
    B = Alat(br, a); B.muat(); ok(B.js("return [document.getElementById('akunN').textContent, document.getElementById('akunGo').offsetWidth]")[0] == 'Masuk', 'without any name: Masuk'); B('buka'); ok(not B.js("return !!document.querySelector('#akIsi .hN')"), 'no career, no button'); B('masuk', 'Hapus 1', SANDI); ok(B('keadaan')['motor'] == 'beat,grand', 'a second device holds the career'); B('tutup')
    k0 = A('keadaan'); A('buka'); r = A('hapusKarier'); k = A('keadaan'); ok(r['merah'] and r['lihat'] == 'awal' and r['karier'] is None and r['toko'] is None, 'two presses: wiped, the first bike is asked', r); ok(k['tempat'] == k0['tempat'] and k['km'] == k0['km'] and k['km'] >= 12000, 'the travel book is kept', k); w = A('awan'); ok(w['motor'] is None and w['tempat'] == k0['tempat'] and k['warna'] == 1, 'the cloud has the emptied career and the book', [w, k])
    A.muat(); time.sleep(2); k = A('keadaan'); ok(k['uang'] is None and k['mode'] == 'santai' and k['warna'] == 1, 'after a reload it is still gone', k); B.muat(); time.sleep(2); k = B('keadaan'); ok(k['uang'] is None and k['tempat'] == k0['tempat'], 'the other device drops it quietly', k)
    A.js("document.getElementById('gaya').children[1].click(); await new Promise((r) => setTimeout(r, 1500));"); A('mulaiKarier', 'mio'); A('sinkron'); k = A('keadaan'); w = A('awan'); ok(k['motor'] == 'mio' and w['motor'] == 'mio' and w['uang'] == 500000, 'the new career goes out', [k, w]); A.muat(); time.sleep(2); ok(A('keadaan')['motor'] == 'mio', 'and is there after a reload')
    C = Alat(br, a); C.muat(); C('buka'); C('masuk', 'Hapus 1', SANDI); k = C('keadaan'); ok(k['motor'] == 'mio' and k['uang'] == 500000 and k['tempat'] == k0['tempat'], 'a fresh store that logs in gets the new career', k); C.tutup(); C.ctx.close()
    # an empty book, and the server gone on meanwhile: the wiped device does not count as a fresh one
    D = Alat(br, a); D.muat(); D('karier', 'grand'); D('buka'); D('daftar', 'Hapus 2', SANDI); D('tekan', 'Sudah kucatat'); D('tutup'); D.js("const r = await S.akun.ambil(), d = JSON.parse(r.data); d.karier.uang = 9e6; await S.akun.kirim({ rev: r.rev, data: JSON.stringify(d), harta: 1, km: 1 }); S.buku.found.clear(); for (const k in S.buku.km) delete S.buku.km[k];"); D('buka'); r = D('hapusKarier'); time.sleep(1); k = D('keadaan'); ok(r['karier'] is None and k['uang'] is None and k['konflik'], 'another device played on: the old career does not slip back, the player is asked', [r, k]); D.js("__g.karier.mundur()"); time.sleep(1.5); k = D('keadaan'); ok(k['lihat'] == 'pilih', 'the choice opens in the menu', k); ok(D('kartu', False) == 'isi' and D('keadaan')['uang'] is None and D('awan')['motor'] is None, 'this device picked: gone for good', [D('keadaan'), D('awan')])
    for x in (A, B, D): x.tutup(); x.ctx.close()


def gambar(br, a, P):
    for ukur, w, h, touch in (('pc', 1920, 1080, False), ('hp', 844, 390, True)):
        A = Alat(br, a, w, h, touch); A.muat(); n = 'Foto ' + ukur; A.foto(ukur + '_menu_abu'); A('karier', 'grand'); A('maju', {'uang': 40000000, 'beli': 'beat', 'tempat': 14, 'km': 84000}); A('buka'); A.foto(ukur + '_masuk'); A('masuk', 'Budi', 'salah-sekali'); A.foto(ukur + '_salah'); A('tekan', 'Lupa sandi'); A.foto(ukur + '_pulih'); A('tutup'); A('daftar', n, SANDI); A.foto(ukur + '_kode'); A('tekan', 'Sudah kucatat'); A.foto(ukur + '_isi'); A('tekan', 'Ganti sandi'); A.foto(ukur + '_sandi'); A('tutup'); A('tekan', 'Hapus akun'); A.foto(ukur + '_hapus'); A('tutup'); A('tutup'); A.foto(ukur + '_menu_hijau')
        A('maju', {'uang': 2500000, 'km': 6000}); A.foto(ukur + '_menu_kuning'); A('buka'); A.foto(ukur + '_isi_kuning'); A('tutup')
        A.js("const r = await S.akun.ambil(), d = JSON.parse(r.data); d.karier.uang = 12750000; d.found = d.found.slice(0, 9); d.km[''] = 131000; d.karier.punya.vario = { isi: 1 }; await S.akun.kirim({ rev: r.rev, data: JSON.stringify(d), harta: 1, km: 1 }); await S.sinkron();"); time.sleep(1.5); A.foto(ukur + '_pilih'); A('tutup'); time.sleep(0.5); A.foto(ukur + '_menu_merah'); A('buka'); A('kartu', True); A.foto(ukur + '_urung'); A('tutup')
        P.mati(); A('maju', {'uang': 1000}); A('sinkron'); A('buka'); A.foto(ukur + '_luring_kuning'); P.nyala(); A('tekan', 'Simpan sekarang'); A.js("S.putus = true; S.lampu()"); A.foto(ukur + '_luring_abu'); A.js("S.atur({ habis: true }); S.akun.lupa(); S.putus = false; S.lihat = 'masuk'; S.lukis()"); A.foto(ukur + '_habis'); A('tutup')
        A('namaOnline', n); A.foto(ukur + '_nama'); A.tutup(); A.ctx.close()
        E = Alat(br, a, w, h, touch, en=True); E.muat(); E('buka'); E('daftar', 'English ' + ukur, SANDI); E.foto(ukur + '_en_kode'); E.js("document.getElementById('akNoted').click()"); time.sleep(0.8); E.js("S.konflik = { rev: 1, t: Date.now() - 864e5, data: S.kini() }; S.lihat = 'pilih'; S.lukis()"); E.foto(ukur + '_en_pilih'); E.js("S.konflik = null; S.lihat = 'isi'; S.lukis(); document.body.classList.add('pad-on')"); E.foto(ukur + '_en_isi'); E.js("S.lihat = 'sandi'; S.lukis()"); E.foto(ukur + '_en_sandi_pad'); E.tutup(); E.ctx.close()


def jam(br, a, P):
    A = Alat(br, a); A.muat(); A('karier', 'grand'); A('buka'); A('daftar', 'Jam Satu', SANDI); A('tekan', 'Sudah kucatat'); A('tutup')
    A.js("const d0 = Date.now(), now = Date.now.bind(Date), st = window.setTimeout; Date.now = () => d0 + (now() - d0) * 20; window.setTimeout = (f, ms, ...q) => st(f, ms > 20000 ? ms / 20 : ms, ...q);") # the five minutes of simpanan.js pass in 15 s
    A('berkendara'); A.js('S.siram(); S.tS = Date.now()'); n = len(A.minta); km = A('keadaan')['km']; t = time.time()
    while time.time() - t < 180: A.js("__g.karier.s.tenaga = 1; for (const k in __g.karier.s.punya) __g.karier.s.punya[k].isi = 1; if (__g.G.state !== 'play') __g.close?.();"); time.sleep(5)
    L = A.minta[n:]; print('riding,', A('keadaan')['km'] - km, 'm in 3 min of the ride, one hour of the syncing clock:', {x: L.count(x) for x in set(L)}); A.js("__g.G.auto = () => ({ x: 0, g: 0, b: 1, y: 0 }); await new Promise((r) => setTimeout(r, 4000)); __g.G.auto = () => ({ x: 0, g: 0, b: 0, y: 0 });"); time.sleep(25); n = len(A.minta); time.sleep(180); print('standing still, the same time:', A.minta[n:], 'speed', A.js('return __g.P.v'), 'lamp', A('keadaan')['warna']); A.tutup(); A.ctx.close()


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace'); ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, default=8101); ap.add_argument('--server', type=int, default=8789); ap.add_argument('--out', default='.work/shots/akun'); ap.add_argument('--only', default=''); ap.add_argument('--tmp', default=''); a = ap.parse_args(); tempfile.tempdir = TMP
    d = tempfile.mkdtemp(prefix='akun_', dir=TMP); P = Peladen(a.server, d); P.nyala()
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=BRAVE, headless=True, args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--mute-audio', '--disable-brave-update', '--no-first-run'])
            for n, f in (('uji', uji), ('hapus', lambda br, a, P: hapus(br, a)), ('gambar', gambar), ('jam', jam)):
                if (not a.only and n != 'hapus') or n in a.only.split(','): f(br, a, P) # hapus is a part of uji
            br.close()
    finally: P.mati(); print('the database and the log of this run stay in', d)
    print('failed: ' + '; '.join(gagal) if gagal else 'all passed')


if __name__ == '__main__': main()

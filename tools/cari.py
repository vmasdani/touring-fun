r"""Searches the source with a window round each hit, because one line is often a whole function of some thousand characters.

    python tools/cari.py "sambung\("                        # in jalan-desa/src/gunung/*.js, ../*.js and index.html
    python tools/cari.py "tank falls" tools/cek_karier.js   # in the files or folders named
    python tools/cari.py "#tgK" index.html -b 40 -a 400     # 40 characters before the hit, 400 after
    python tools/cari.py "^  upah\(" -a 600                 # a method from its start (methods begin a line with two spaces)
    python tools/cari.py "NYATA" -l                         # only which files, and how often

The pattern is a Python regular expression. Each hit prints as file:line:column and the text round it; at most -m hits (30), the number left out is said.
"""
import argparse, glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BIASA = ['jalan-desa/src/gunung', 'jalan-desa/src', 'index.html']; LEWAT = ('kota_data.js', 'pulau.js')  # generated data

def berkas(P):
    for p in P:
        q = p if os.path.isabs(p) or os.path.exists(p) else os.path.join(ROOT, p)
        if os.path.isdir(q): yield from sorted(f for f in glob.glob(os.path.join(q, '*')) if os.path.isfile(f) and f.endswith(('.js', '.mjs', '.py', '.html', '.md', '.css', '.ts', '.sql')) and not f.endswith(LEWAT))
        elif os.path.isfile(q): yield q
        else: print('no such file:', p, file=sys.stderr)

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('pola'); ap.add_argument('di', nargs='*'); ap.add_argument('-b', type=int, default=100); ap.add_argument('-a', type=int, default=220); ap.add_argument('-m', type=int, default=30); ap.add_argument('-i', action='store_true', help='ignore case'); ap.add_argument('-l', action='store_true', help='files and counts only')
    a = ap.parse_args(); R = re.compile(a.pola, re.I if a.i else 0); n = 0; lebih = 0
    try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass
    for f in berkas(a.di or BIASA):
        try:
            with open(f, encoding='utf-8', errors='replace') as h: T = h.read().split('\n')
        except OSError: continue
        nama = os.path.relpath(f, os.getcwd()).replace('\\', '/'); k = 0; akhir = (-1, -1)
        for i, l in enumerate(T):
            for m in R.finditer(l):
                k += 1
                if a.l: continue
                if i == akhir[0] and m.start() < akhir[1]: continue  # inside the window printed last
                if n >= a.m: lebih += 1; continue
                x, y = max(0, m.start() - a.b), min(len(l.rstrip('\r')), m.end() + a.a); akhir = (i, y); n += 1
                print(f"{nama}:{i + 1}:{m.start() + 1}: {'…' if x else ''}{l[x:y]}{'…' if y < len(l.rstrip(chr(13))) else ''}")
        if a.l and k: print(f'{nama}: {k}')
    if lebih: print(f'{lebih} more hits left out (-m)')

if __name__ == '__main__': main()

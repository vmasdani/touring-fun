"""Runs page probes (tools/cek_<name>.js) one after another through shot.py and prints a verdict for each: how many lines say ok, how many FAIL, the FAIL lines, frame ms and console errors.

    python tools/cek.py --port 8101 karier tugas hp             # three probes
    python tools/cek.py --port 8101 --set karier                # every probe of a set (SET below)
    python tools/cek.py --port 8101 tugas --path "/?lihat=kota&hp=1" --w 740 --h 360    # one view of a probe; the picture is kept

The whole output of each probe stays in .work/tmp/cek/<name>.txt, its picture beside it. The last line counts the probes that failed; the exit code is that number.
A probe takes one to five minutes: start this in the background and wait for it to end, do not poll it. It needs a running server (devserve.py) and uses one browser at a time.
"""
import argparse, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SET = {'karier': ['karier', 'tugas', 'kejadian', 'efek', 'hp', 'pindah', 'bengkel'], 'musik': ['musik'], 'motor': ['modif', 'pilih'], 'grafik': ['fps']}  # what to run before a release of that part of the game

def baca(s):  # the lines of a probe's result: the list L of the object it returns, else the printed lines
    m = re.search(r'^js: (.*)$', s, re.M); L = None
    try:
        d = json.loads(m.group(1)); d = json.loads(d) if isinstance(d, str) else d
        if isinstance(d, dict) and isinstance(d.get('L'), list): L = [str(l) for l in d['L']]
        elif isinstance(d, list): L = [str(l) for l in d]
    except Exception: pass
    return L if L is not None else s.replace('\\n', '\n').split('\n')

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('nama', nargs='*', help='probe names: karier for tools/cek_karier.js'); ap.add_argument('--set', default=None, help=', '.join(SET)); ap.add_argument('--port', type=int, required=True)
    ap.add_argument('--path', default=None); ap.add_argument('--w', type=int, default=None); ap.add_argument('--h', type=int, default=None); ap.add_argument('--load', type=float, default=120); ap.add_argument('--wait', type=float, default=1); ap.add_argument('--out', default=os.path.join(ROOT, '.work', 'tmp', 'cek')); ap.add_argument('--tag', default='', help='put before the names of the files, to keep two runs apart')
    a = ap.parse_args(); N = list(a.nama) + (SET[a.set] if a.set else [])
    if not N: ap.error('no probe named')
    os.makedirs(a.out, exist_ok=True); env = dict(os.environ, TEMP=a.out, TMP=a.out, PYTHONIOENCODING='utf-8'); gagal = 0
    for n in N:
        f = os.path.join(HERE, 'cek_' + n + '.js')
        if not os.path.exists(f): print(n, '| no file', f, flush=True); gagal += 1; continue
        png = os.path.join(a.out, a.tag + n + '.png'); c = [sys.executable, '-u', os.path.join(HERE, 'shot.py'), '--port', str(a.port), '--js', '@' + f, '--load', str(a.load), '--wait', str(a.wait), '--out', png]
        for k in ('path', 'w', 'h'):
            if getattr(a, k) is not None: c += ['--' + k, str(getattr(a, k))]
        t = time.time(); r = subprocess.run(c, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, cwd=ROOT); s = r.stdout + r.stderr
        open(os.path.join(a.out, a.tag + n + '.txt'), 'w', encoding='utf-8').write(s); L = baca(s); ok = sum(l.startswith('ok ') for l in L); F = [l for l in L if 'FAIL' in l]; lain = [l[:300] for l in s.split('\n') if re.match(r'LOAD |console error|pageerror|Traceback', l)]; ms = re.search(r'^frame ms: (.*)$', s, re.M)
        buruk = bool(F) or r.returncode != 0 or not re.search(r'^js: ', s, re.M); gagal += buruk
        print(f"{n} | ok {ok} | FAIL {len(F)} | frame ms {ms.group(1) if ms else '?'} | {time.time() - t:.0f} s" + ('' if not buruk or F else ' | NO RESULT, see ' + os.path.join(a.out, a.tag + n + '.txt')), flush=True)
        for l in F[:20]: print('   ' + l[:400], flush=True)
        for l in lain[:6]: print('   ' + l, flush=True)
    print('probes that failed:', gagal, 'of', len(N), flush=True); sys.exit(min(gagal, 100))

if __name__ == '__main__': main()

"""Puts the ball of the rider's foot on the foot peg, for the bikes that have pegs (the user, 2027-01-02: not the heel; bikes with a deck stay as they are).

    python -P tools/injak.py --lihat [keys]      measures and draws every bike: .work/tmp/injak_<n>.png, one row per bike (left foot, right foot, seen from its side)
    python -P tools/injak.py --pasang [keys]     moves the feet (lengan.py --foot, in place) by what --lihat measures; a second run finds nothing left to move

The peg is found by shape: what the bike has on both sides alike, below the foot and as far out as the middle of the shoe, in one small piece (a gear lever, a brake
pedal, a stand and a silencer are on one side only). Where that fails the peg is typed into PASAK. The ball is 0.68 of the shoe's length from the heel.
Without keys: every bike that is not in DEK. Needs numpy, scipy and Pillow. Look at the sheets before and after.
"""
import argparse, json, os, struct, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lengan import Glb, feet, D

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BOLA = 0.68
DEK = 'vino mio beat vario skywave125 ss180 sprint nmax aerok pcx forza xmax skywave srgt xadv alva cervo fox350 fox500 foxr gesits glide kurir ola omo raya siam tx3000 volta'.split()  # a deck under the feet: nothing to do
PASAK = {'cub': (-0.040, 0.237), 'bros': (-0.072, 0.314), 'wing': (-0.125, 0.336)}  # key: (z of the middle of the peg, y of its top), where the shape does not find it

def bike(k):
    """Points spread over the skin of the bike (not its wheels), about one per 4 mm."""
    f = os.path.join(D, f'p_{k}.glb'); G = Glb(f); V = G.get(G.base); p = G.j['meshes'][0]['primitives'][0]; F = G.F
    if '_WHEEL' in p['attributes']:
        a = G.j['accessors'][p['attributes']['_WHEEL']]; v = G.j['bufferViews'][a['bufferView']]; w = np.frombuffer(G.B, {5126: np.float32, 5121: np.uint8, 5123: np.uint16}[a['componentType']], a['count'], v.get('byteOffset', 0) + a.get('byteOffset', 0)); F = F[(w[F] > 0).sum(1) == 0]
    return V[F]

def titik(T, lo, hi, rng):
    """Random points on the triangles T that reach into the box lo..hi."""
    m = ((T.max(1) >= lo) & (T.min(1) <= hi)).all(1); T = T[m]
    if not len(T): return np.zeros((0, 3))
    A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; n = np.minimum(np.ceil(A / 0.004 ** 2).astype(int) + 3, 4000); i = np.repeat(np.arange(len(T)), n); u = rng.random(len(i)); v = rng.random(len(i)); s = u + v > 1; u[s] = 1 - u[s]; v[s] = 1 - v[s]
    P = T[i, 0] + u[:, None] * (T[i, 1] - T[i, 0]) + v[:, None] * (T[i, 2] - T[i, 0]); P = np.vstack([P, T.reshape(-1, 3)]); return P[((P >= lo) & (P <= hi)).all(1)]

def ukur(k, pasak=None):
    """Feet and peg of bike k. Returns a dict with, per side (+x first): the foot's corners, heel, toe, ball, sole at the ball, and the peg (z, top y) with the move it asks for."""
    from scipy import ndimage
    R = Glb(os.path.join(D, f'rl_{k}.glb')); V = R.get(R.base); T = bike(k); rng = np.random.default_rng(1); K = feet(V); S = []; kulit = titik(V[R.F], np.array([-9, V[:, 1].min() - 1, -9]), np.array([9, V[:, 1].min() + 0.2, 9]), rng)
    for s, i in zip((1, -1), K):
        f = V[i]; heel, toe = f[:, 2].min(), f[:, 2].max(); ball = heel + BOLA * (toe - heel); b = f[np.abs(f[:, 2] - ball) < 0.03]; kl = kulit[kulit[:, 0] * s > 0.03]; zz = np.arange(heel + 0.15 * (toe - heel), heel + 0.85 * (toe - heel), 0.015); lw = [(z + 0.0075, kl[(kl[:, 2] >= z) & (kl[:, 2] < z + 0.015)][:, 1].min()) for z in zz if ((kl[:, 2] >= z) & (kl[:, 2] < z + 0.015)).any()]; sudut = float(np.degrees(np.arctan(np.polyfit(*zip(*lw), 1)[0]))); S.append(dict(s=s, f=f, sudut=sudut, heel=heel, toe=toe, ball=ball, sole=b[:, 1].min(), y0=f[:, 1].min(), xin=(f[:, 0] * s).min(), xout=(f[:, 0] * s).max(), kulit=kl))
    heel = min(a['heel'] for a in S); toe = max(a['toe'] for a in S); y0 = min(a['y0'] for a in S); z0, z1, ya, yb = heel - 0.30, toe + 0.10, y0 - 0.20, y0 + 0.15; c = 0.01; nz, ny = int(round((z1 - z0) / c)), int(round((yb - ya) / c)); M = []; N = []
    for a in S:
        s = a['s']; lo = np.array([-9, ya, z0]); hi = np.array([9, yb, z1]); P = titik(T, lo, hi, rng); P = P[P[:, 0] * s > 0.02]; a['P'] = P; xm = a['xin'] + 0.3 * (a['xout'] - a['xin']); q = P[P[:, 0] * s >= xm]; isi = lambda q: (lambda g: (g.__setitem__((np.clip(((q[:, 2] - z0) / c).astype(int), 0, nz - 1), np.clip(((q[:, 1] - ya) / c).astype(int), 0, ny - 1)), True), g)[1])(np.zeros((nz, ny), bool)); g = isi(q); M.append(g); N.append(isi(P[P[:, 0] * s >= xm - 0.07]))
    def potong(sym):
        lab, n = ndimage.label(sym, np.ones((3, 3))); C = []
        for j in range(1, n + 1):
            iz, iy = np.nonzero(lab == j); za, zb, yl, yt = z0 + iz.min() * c, z0 + (iz.max() + 1) * c, ya + iy.min() * c, ya + (iy.max() + 1) * c
            if zb - za > 0.16 or yt - yl > 0.12 or len(iz) < 2: continue
            C.append(dict(z=(za + zb) / 2, top=yt, za=za, zb=zb, yl=yl, n=len(iz)))
        return C
    # far out on both sides; and if that finds nothing: far out on one side, with something not much further in on the other
    CC = [potong(ndimage.binary_dilation(M[0]) & ndimage.binary_dilation(M[1]) & (M[0] | M[1])), potong((M[0] & ndimage.binary_dilation(N[1])) | (M[1] & ndimage.binary_dilation(N[0]))), potong(ndimage.binary_dilation(N[0]) & ndimage.binary_dilation(N[1]) & (N[0] | N[1]))]  # and last: not much further in on both (a rider who sits with the feet beside the pegs)
    out = dict(k=k, S=S, box=(z0, z1, ya, yb)); pk = pasak or PASAK.get(k); a = S[0]
    L = next((L for L in ([q for q in C if a['y0'] - 0.13 < q['top'] < a['y0'] + 0.06 and a['heel'] - 0.22 < q['z'] < a['toe']] for C in CC) if L), None); out['C'] = CC  # one peg for both feet
    q = min(L, key=lambda q: (abs(q['top'] - a['y0']) + 0.5 * max(0, a['heel'] - q['z'], q['z'] - a['toe']), -q['n'])) if L else None
    for a in S:
        if pk: a['peg'] = pk; continue
        if not q: a['peg'] = None; continue
        P = a['P']; xm = a['xin'] + 0.3 * (a['xout'] - a['xin'])
        p = P[(P[:, 0] * a['s'] >= (xm if any(q in C for C in CC[:2]) else xm - 0.07)) & (np.abs(P[:, 2] - q['z']) < (q['zb'] - q['za']) / 2 + 0.005) & (P[:, 1] > q['yl'] - 0.01) & (P[:, 1] < q['top'] + 0.01)]; a['peg'] = (q['z'], p[:, 1].max() if len(p) > 4 else None)  # the top of the peg on this side, from its own points
    tops = [a['peg'][1] for a in S if a.get('peg') and a['peg'][1] is not None]; out['tops'] = tops
    for a in S:
        if a.get('peg') and tops: a['peg'] = (a['peg'][0], min(tops)); a['geser'] = (0.0, min(tops) + 0.004 - a['sole'], a['peg'][0] - a['ball'])
        else: a['peg'] = None
    return out

def gambar(L, f):
    from PIL import Image, ImageDraw
    px = 1100; W, H = 700, 330; im = Image.new('RGB', (W * 2, H * len(L)), 'white'); d = ImageDraw.Draw(im)
    for r, o in enumerate(L):
        for cidx, a in enumerate(o['S']):
            ox, oy = cidx * W, r * H; s = a['s']; z0, z1, ya, yb = a['heel'] - 0.24, a['toe'] + 0.07, a['y0'] - 0.16, a['y0'] + 0.12; X = lambda z: ox + 10 + ((z1 - z) if s > 0 else (z - z0)) * px; Y = lambda y: oy + H - 10 - (y - ya) * px  # seen from its own side: the nose is to the left for the +x foot
            P = a['P']; xm = a['xin'] + 0.3 * (a['xout'] - a['xin']); inn = P[P[:, 0] * s < a['xin'] - 0.01]; mid = P[(P[:, 0] * s >= a['xin'] - 0.01) & (P[:, 0] * s < xm)]; outp = P[P[:, 0] * s >= xm]
            for Q, col in ((inn, (225, 225, 225)), (mid, (150, 170, 200)), (outp, (20, 60, 160))):
                Q = Q[(Q[:, 2] > z0) & (Q[:, 2] < z1) & (Q[:, 1] > ya) & (Q[:, 1] < yb)]
                for z, y in Q[:, [2, 1]]: d.point((min(X(z), ox + W - 1), max(Y(y), oy)), col)
            for x, y, z in a['kulit']:
                if z0 < z < z1 and y < yb: d.point((X(z), Y(y)), (235, 120, 100))
            d.line((X(a['ball']), Y(a['sole']) + 2, X(a['ball']), Y(a['sole']) + 26), (220, 60, 40), 3)
            if a.get('peg'): z, t = a['peg']; d.line((X(z) - 12, Y(t), X(z) + 12, Y(t)), (0, 170, 60), 3); d.line((X(z), Y(t), X(z), Y(t) + 26), (0, 170, 60), 3)
            g = a.get('geser'); d.text((ox + 8, oy + 6), f"{o['k']} {'+x' if s > 0 else '-x'}  " + (f'up {g[1] * 1000:+.0f} mm, forward {g[2] * 1000:+.0f} mm' if g else 'NO PEG FOUND') + f", toes up {a['sudut']:.0f} deg", (0, 0, 0)); d.rectangle((ox, oy, ox + W - 1, oy + H - 1), outline=(120, 120, 120))
    im.save(f); print('saved', f)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('keys', nargs='*'); ap.add_argument('--lihat', action='store_true'); ap.add_argument('--pasang', action='store_true'); ap.add_argument('--out', default=os.path.join(AKAR, '.work', 'tmp', 'injak')); ap.add_argument('--baris', type=int, default=7); ap.add_argument('--rinci', action='store_true'); a = ap.parse_args()
    keys = a.keys or sorted(f[3:-4] for f in os.listdir(D) if f.startswith('rl_') and f.endswith('.glb') and f[3:-4] not in DEK and os.path.exists(os.path.join(D, f'p_{f[3:-4]}.glb'))); L = []
    for k in keys:
        o = ukur(k); L.append(o); g = [s.get('geser') for s in o['S']]
        print(f"{k:>10}: " + '   '.join(f"{'+x' if s['s'] > 0 else '-x'} heel {s['heel']:+.3f} toe {s['toe']:+.3f} sole {s['sole']:.3f} toes up {s['sudut']:+3.0f} " + (f"peg z {s['peg'][0]:+.3f} top {s['peg'][1]:.3f} -> up {s['geser'][1] * 1000:+4.0f} fwd {s['geser'][2] * 1000:+4.0f} mm" if s.get('peg') else 'no peg') for s in o['S']))
        if a.rinci: print('            tops per side', [round(t, 3) for t in o['tops']], '| pieces: ' + ' / '.join('; '.join(f"z {q['z']:+.3f} top {q['top']:.3f} n {q['n']}" for q in C) for C in o['C']))
        if a.pasang and all(g):
            jalan = lambda *x: subprocess.run([sys.executable, '-P', os.path.join(AKAR, 'tools', 'lengan.py'), k, k, *x], check=True, stdout=subprocess.DEVNULL); t = np.mean([s['sudut'] for s in o['S']])
            if abs(t) > 2: jalan('--toe', f'{t:.1f}'); o = ukur(k, o['S'][0]['peg']); g = [s['geser'] for s in o['S']]; print(f'            sole levelled by {t:.1f} deg')  # first the sole level (the foot turns about its heel), then the ball to the peg
            dy, dz = min(q[1] for q in g), np.mean([q[2] for q in g])
            if abs(dy) < 0.004 and abs(dz) < 0.008: print('            in place'); L[-1] = o; continue
            jalan('--foot', '0', f'{dy:.4f}', f'{dz:.4f}'); print(f'            feet moved up {dy * 1000:+.0f}, forward {dz * 1000:+.0f} mm'); L[-1] = ukur(k, o['S'][0]['peg'])
    if a.lihat:
        for n in range(0, len(L), a.baris): gambar(L[n:n + a.baris], f'{a.out}_{n // a.baris}.png')

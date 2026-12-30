# Builds the Yamaha XSR 155 (jalan-desa/assets/models/p_xsr.glb and .jpg) after three photographs, starting from the game's own "Neo Retro 900":
# p_naked.glb, "Three Cylinder Naked Street Bike" by Jamie Hamel-Smith (CC BY 4.0). Needs nothing outside the repository.
#
#   python -P tools/xsr.py  and then  python -P tools/cat_motor.py xsr
#
# Kept from the donor, moved to their new places: levers, switches, grips, rear caliper, rear sprocket and tank cap.
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side). The outlines in z and y were read off the side photograph with a grid
# over it (365 pixels a metre, axles at z = +-0.665); the widths come from the two slanted photographs. No maker's name is on the bike.
# A finish is (r, g, b in linear light, roughness, metalness). A closed part may be given in any direction: _isi() turns its faces out by the sign of its volume.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd
from cat_motor import Motor

AD, AB = np.array([.293, .665]), np.array([.312, -.665])  # axles: y, z
CAT = (.165, .167, .186, .4, .45)  # the paint: matt grey. Nothing else has this pair of roughness and metalness, tools/cat/xsr.json asks for it
PLASTIK, RANGKA, MESIN, MESIN2, KARET, JOK, BAN, PELEK = (.016, .016, .017, .6, 0), (.019, .019, .021, .44, .25), (.026, .026, .028, .46, .4), (.045, .045, .048, .42, .5), (.012, .012, .012, .9, 0), (.017, .016, .016, .64, 0), (.034, .034, .034, .9, 0), (.014, .014, .015, .42, .3)
ALU, BAJA, KROM, HITAM, KILAP, AMBER, MERAH = (.4, .4, .41, .36, .8), (.27, .27, .28, .42, .75), (.56, .57, .59, .2, .85), (.004, .004, .004, .9, 0), (.012, .012, .013, .16, 0), (.80, .49, .22, .14, 0), (.42, .008, .008, .16, 0)
PUTIH, TAPAK, KISI = (.97, .97), (0, 0, 1, .5), (0, .52, .3, .82)  # places in the picture: plain white, the tread (repeats along u), the core of the radiator
out = []

# ---------- building blocks ----------
def _isi(nama, V, F, mat, uv=None):
    V, F = np.array(V, float), np.array(F, int); T = V[F]; F = F if (T[:, 0] * np.cross(T[:, 1], T[:, 2])).sum() > 0 else F[:, ::-1]; out.append(dict(name=nama, V=V, F=F, mat=mat, UV=np.tile(PUTIH, (len(V), 1)) if uv is None else np.array(uv, float), roda=None)); return out[-1]
def dari(f, *a, **k):  # a part made by a function of kendaraan.py
    L = []; f(L, *a, **k)
    for p in L: out.append(dict(name=p['name'], V=p['V'], F=p['F'], mat=p['mat'], UV=np.tile(PUTIH, (len(p['V']), 1)), roda=None))
    return out[-1]
def pipa(L, mat, seg=8, nama='pipa'): return dari(kd._pipa, nama, L, mat, seg)
def putar(c, ax, P, mat, seg=20, nama='bubut'): return dari(kd._piring, nama, c, ax, P, mat, seg)
def kurva(P, n=5):  # a smooth line through points (Catmull-Rom), n steps from one to the next
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); R = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.arange(n) / n]; return np.array(R + [P[-1]])
def selang(P, r, mat, seg=4, n=3): return pipa(np.column_stack([kurva(P, n), np.full((len(P) - 1) * n + 1, r)]), mat, seg, 'selang')
def telinga(P):  # triangles of a simple outline (ear clipping)
    P = np.array(P, float); I = list(range(len(P))); w = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); s = np.sign(sum(P[i][0] * P[i - 1][1] - P[i - 1][0] * P[i][1] for i in I)) * -1; T = []
    while len(I) > 3:
        best = None
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]; q = w(P[a], P[b], P[c]) * s
            if q <= 1e-14 or any(min(w(P[a], P[b], P[j]) * s, w(P[b], P[c], P[j]) * s, w(P[c], P[a], P[j]) * s) > -1e-14 for j in I if j not in (a, b, c)): continue
            e = np.linalg.norm(P[c] - P[a]); best = min(best, (e, k)) if best else (e, k)
        k = best[1] if best else 0; T.append([I[k - 1], I[k], I[(k + 1) % len(I)]]); I.pop(k)
    return T + [I]
def ciut(P, d):  # the outline moved in by d
    P = np.array(P, float); A = P - np.roll(P, 1, 0); B = np.roll(P, -1, 0) - P; s = np.sign((P[:, 0] * np.roll(P, -1, 0)[:, 1] - np.roll(P, -1, 0)[:, 0] * P[:, 1]).sum()); n = lambda q: np.column_stack([-q[:, 1], q[:, 0]]) / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None] * s; a, b = n(A), n(B); m = a + b; return P + m * (d / np.maximum((m * a).sum(1), .35))[:, None]
def bulat(P, r=.01, n=0):  # the outline with its corners rounded; a point may carry a radius of its own as a third number
    R = []; k = len(P)
    for i in range(k):
        a, b, c = (np.array(P[j % k][:2], float) for j in (i - 1, i, i + 1)); q = P[i][2] if len(P[i]) > 2 else r; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(q, .45 * lu, .45 * lv)
        if q < 1e-4: R.append(b); continue
        p0, p1 = b + u / lu * q, b + v / lv * q; R += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1 for t in np.linspace(0, 1, n or (3 if q > .0125 else 2))]
    return np.array(R)
def lempeng(P, x0, x1, mat, b=.003, nama='lempeng', dalam=True):  # a plate: the outline (z, y) from x0 to x1, edges broken by b; dalam=False leaves the hidden face at x0 open
    P = np.array(P, float)[:, :2]; n = len(P); s = np.sign(x1 - x0); I = ciut(P, b); R = ([(I, x0), (P, x0 + b * s)] if dalam else [(P, x0)]) + [(P, x1 - b * s), (I, x1)]; V = [[x, y, z] for Q, x in R for z, y in Q]; F = []
    for j in range(len(R) - 1):
        for i in range(n): a, c = j * n + i, j * n + (i + 1) % n; F += [[a, c, a + n], [c, c + n, a + n]]
    T = np.array(telinga(I)); F = np.array(F); e = (len(R) - 1) * n; A = np.array(I); q = (A[T[:, 1]] - A[T[:, 0]]); r = (A[T[:, 2]] - A[T[:, 0]]); T[(q[:, 0] * r[:, 1] - q[:, 1] * r[:, 0]) < 0] = T[(q[:, 0] * r[:, 1] - q[:, 1] * r[:, 0]) < 0][:, ::-1]  # all counted the same way round
    luas = (P[:, 0] * np.roll(P, -1, 0)[:, 1] - np.roll(P, -1, 0)[:, 0] * P[:, 1]).sum(); F = F if luas > 0 else F[:, ::-1]; F = np.vstack([F, T + e] + ([T[:, ::-1]] if dalam else [])); return _isi(nama, V, F, mat)
def kulit(R, mat, nama='kulit', uv=None):  # a skin over rings of equal length, closed at both ends
    n = len(R[0]); V = [p for r in R for p in r]; F = [t for j in range(len(R) - 1) for i in range(n) for a, c in [(j * n + i, j * n + (i + 1) % n)] for t in ([a, c, a + n], [c, c + n, a + n])]
    for j, s in ((0, 1), (len(R) - 1, 0)): k = len(V); V.append(np.mean(R[j], 0)); F += [([k, j * n + (i + 1) % n, j * n + i] if s else [k, j * n + i, j * n + (i + 1) % n]) for i in range(n)]
    return _isi(nama, V, F, mat, uv)
def pita(S, tebal, mat, b=.005, alur=None, nama='pita'):  # a flat beam along stations (upper z, upper y, lower z, lower y, x of the outer side); alur: share of the height at which a groove runs
    t = [(0, -tebal), (0, -b), (None, 0)] + ([(alur, 0), (alur, -.004), (alur + .05, -.004), (alur + .05, 0)] if alur else []) + [(-1, 0), (1, -b), (1, -tebal)]; R = []
    for z0, y0, z1, y1, x in S: h = np.hypot(z1 - z0, y1 - y0); s = np.sign(x); R.append([[x + s * d, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u] for q, d in t for u in [b / h if q is None else 1 - b / h if q == -1 else q]])
    return kulit(R, mat, nama)
def kotak(c, s, sudut, mat, b=.004, nama='kotak'):  # a box: middle, size (x, y, z), turned about the x axis so that its top leans forward by `sudut` degrees
    a = np.radians(sudut); P = [(c[2] + z * s[2] / 2 * np.cos(a) + y * s[1] / 2 * np.sin(a), c[1] + y * s[1] / 2 * np.cos(a) - z * s[2] / 2 * np.sin(a)) for z, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return lempeng(P, c[0] - s[0] / 2, c[0] + s[0] / 2, mat, b, nama)
def baut(L, r, mat=BAJA, h=.004):  # bolt heads on the sides: (x, y, z), facing away from the middle
    for x, y, z in L: putar((x, y, z), (np.sign(x), 0, 0), [(-.002, r), (h, r * .85), (h, 1e-9)], mat, 6, 'baut')
def cincin(w, h, n, k=2.6, bawah=None, y=0):  # half an oval ring and its mirror image: half width, height, exponent
    a = np.arange(n) * 2 * np.pi / n; c, s = np.cos(a), np.sin(a); return np.column_stack([w * np.sign(c) * np.abs(c) ** (2 / k), y + h * np.sign(s) * np.abs(s) ** (2 / k)])
garis = lambda P: (lambda A: lambda t: np.interp(t, A[:, 0], A[:, 1]))(np.array(sorted(P)))
halus_ = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))

# ---------- picture: white, with the tread of the tyres and the core of the radiator ----------
def gambar(n=1024):
    k = 2; im = Image.new('RGB', (n * k, n * k), (255, 255, 255)); d = ImageDraw.Draw(im); W, H = n * k, n * k // 2; d.rectangle((0, 0, W, H * 1.02), fill=(236, 236, 236)); g = (46, 46, 46)
    for i in range(-1, 4):  # blocks: slanted grooves from both shoulders to a zigzag in the middle; the tile shows two repeats of the pattern across its width
        x = i * W / 2
        for s, o in ((1, 0), (-1, W / 4)):
            Y = lambda v: H / 2 + s * v * H / 2; X = x + o; d.line([(X, Y(.03)), (X + W * .13, Y(.40)), (X + W * .16, Y(.80)), (X + W * .15, Y(1.0))], fill=g, width=int(W * .024), joint='curve'); d.line([(X + W * .13, Y(.40)), (X + W * .385, Y(.33))], fill=g, width=int(W * .02)); d.line([(X + W * .30, Y(.36)), (X + W * .37, Y(.72)), (X + W * .36, Y(.93))], fill=g, width=int(W * .017), joint='curve')
        d.line([(x, H * .485), (x + W / 4, H * .515), (x + W / 2, H * .485)], fill=g, width=int(W * .018))
    x0, y0, x1, y1 = 0, int(.53 * n * k), int(.31 * n * k), int(.84 * n * k); d.rectangle((x0, y0, x1, y1), fill=(120, 120, 122))
    for i in range(0, 60): y = y0 + (y1 - y0) * i / 60; d.rectangle((x0, y, x1, y + (y1 - y0) / 150), fill=(38, 38, 40) if i % 4 else (235, 235, 238))
    for y0, y1, atas in ((.535, .605, 0), (.615, .685, 1)):  # chain, eight links of 12.7 mm twice: from the side, from above
        X = lambda i: (.32 + .66 * i / 16) * n * k; a, b = y0 * n * k, y1 * n * k; d.rectangle((X(0) - 20, a, X(16) + 20, b), fill=(20, 20, 20)); m_, h = (a + b) / 2, (b - a) / 2
        for i in range(-1, 17):
            if atas: [d.rectangle((X(i) + 6, m_ + h * (e - .1), X(i + 1) - 6, m_ + h * (e + .1)), fill=(215, 215, 215)) for e in ((-.75, .75) if i % 2 else (-.45, .45))]; d.rectangle((X(i) - 14, m_ - h * .4, X(i) + 14, m_ + h * .4), fill=(150, 150, 150)); continue
            f = (235, 235, 235) if i % 2 else (140, 140, 140); d.rectangle((X(i), m_ - h * .55, X(i + 1), m_ + h * .55), fill=f)
        for i in range(0, 17): e = 0 if atas else h * .8; atas or (d.ellipse((X(i) - e, m_ - e, X(i) + e, m_ + e), fill=(225, 225, 225)), d.ellipse((X(i) - e * .4, m_ - e * .4, X(i) + e * .4, m_ + e * .4), fill=(90, 90, 90)))
    P = lambda u, v: ((.68 + .3 * u) * n * k, (.705 + .21 * v) * n * k); d.rectangle((*P(-.03, -.03), *P(1.03, 1.03)), fill=(235, 235, 235))
    for u, v in ((.125, .22), (.125, .72), (.375, .47), (.625, .22), (.625, .72), (.875, .47), (.25, .85), (.75, .85)): x, y = P(u, v); d.ellipse((x - 26, y - 38, x + 26, y + 38), fill=(22, 22, 22))
    return im.resize((n, n), Image.LANCZOS)

# ---------- wheels ----------
def roda(ax, R, w, rw, nama, sudut=0):
    y, z = ax; i0 = len(out); k = 48; H = R - .216; n = 16  # n: how often the tile goes round
    prof = [(-rw, .2165), (-rw - .004, .222)] + [(-w * a, .216 + H * b) for a, b in ((1, .5), (.93, .765))]; tap = [(a * w, .216 + H * b) for a, b in ((-.93, .765), (-.74, .885), (-.4, .972), (0, 1), (.4, .972), (.74, .885), (.93, .765))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = k // n; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]  # the tread: a strip of its own for every repeat, for the picture's sake
    for i in range(k // per):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / k; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    p = _isi(nama, V, F, BAN, U); arahkan(p, y, z, 1)
    pel = [(-rw, .2175), (-rw - .001, .207), (-rw + .012, .1995), (0, .194), (rw - .012, .1995), (rw + .001, .207), (rw, .2175)]; p = ling(pel, PELEK); arahkan(p, y, z, -1)
    putar((-.036, y, z), (1, 0, 0), [(0, .012), (0, .034), (.006, .037), (.014, .031), (.058, .031), (.066, .037), (.072, .034), (.072, .012)], PELEK, 12, nama)  # hub
    for i in range(5):  # five pairs of spokes that start side by side at the hub
        for s in (1, -1):
            a0, a1 = np.radians(sudut + i * 72 + s * 9), np.radians(sudut + i * 72 + s * 17); e0, e1 = (np.array([0, r * np.sin(a), r * np.cos(a)]) + [0, y, z] for a, r in ((a0, .028), (a1, .2)) ); d = (e1 - e0) / np.linalg.norm(e1 - e0); q = np.cross(d, [1., 0, 0]); R_ = []
            for t, b, c in ((0, .0115, .018), (1, .0070, .011)): m_ = e0 + (e1 - e0) * t; R_.append([m_ + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .3), (.4, 1), (-.4, 1), (-1, .3), (-1, -.3), (-.4, -1), (.4, -1), (1, -.3))])
            kulit(R_, PELEK, nama)
    for p in out[i0:]: p['roda'] = ax
def arahkan(p, y, z, s):  # an open ring round the axle: faces away from it (s > 0), toward it (s < 0) or to the side it lies on (s = 0)
    T = p['V'][p['F']]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = T.mean(1) - [0, y, z]; c[:, 0] = 0
    if ((n * c).sum() * s if s else (n[:, 0] * T[:, 0, 0]).sum()) < 0: p['F'] = p['F'][:, ::-1]

def cakram(ax, x, R, r, tebal=.0045, n=48):  # a brake disc; its holes are in the picture, four segments to a tile
    V, F, U = [], [], []; p = lambda q, t, xx: [xx, ax[0] + q * np.sin(t), ax[1] + q * np.cos(t)]
    for i in range(n):
        t0, t1 = i * 2 * np.pi / n, (i + 1) * 2 * np.pi / n; u0, u1 = .68 + .3 * (i % 4) / 4, .68 + .3 * (i % 4 + 1) / 4
        for Q, W in (([p(r, t0, x), p(R, t0, x), p(R, t1, x), p(r, t1, x)], [(u0, .915), (u0, .705), (u1, .705), (u1, .915)]), ([p(r, t1, x - tebal), p(R, t1, x - tebal), p(R, t0, x - tebal), p(r, t0, x - tebal)], [(u1, .915), (u1, .705), (u0, .705), (u0, .915)]), ([p(R, t0, x), p(R, t0, x - tebal), p(R, t1, x - tebal), p(R, t1, x)], [PUTIH] * 4), ([p(r, t1, x), p(r, t1, x - tebal), p(r, t0, x - tebal), p(r, t0, x)], [PUTIH] * 4)): o = len(V); V += Q; U += W; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    _isi('cakram', V, F, (.42, .42, .43, .32, .85), U)['roda'] = ax

# ---------- donor parts ----------
def donor(m, sel, geser, mat=None, roda=None, nama='donor', tukar=None):  # tukar: function of (colour, roughness, metalness) per corner
    F = m.F[sel]; u, f = np.unique(F, return_inverse=True); C, RM = m.C[u, :3].astype(float), m.A[m.p['attributes']['TEXCOORD_1']][u].astype(float); G = np.column_stack([C, RM])
    if mat is not None: G[:] = mat
    if tukar: G = tukar(G)
    V = m.V[u].copy(); V += geser(V) if callable(geser) else np.array(geser); out.append(dict(name=nama, V=V, F=f.reshape(-1, 3), mat=G, UV=np.tile(PUTIH, (len(u), 1)), roda=roda)); return out[-1]

def bangun():
    m = Motor('naked'); K = lambda *a: np.isin(m.komp, a) & m.ada; x, y, z = m.cen.T
    roda(AD, .293, .055, .038, 'roda_depan', 90); roda(AB, .312, .070, .052, 'roda_belakang', 54)
    # discs, chain, sprocket, rear caliper and foot rests of the donor
    s = -1; cakram(AD, -.0615, .141, .100); cakram(AB, -.084, .110, .074)
    for ax, xx, r in ((AD, -.0605, .098), (AB, -.083, .075)):  # the dark carrier of a disc
        putar((xx, *ax), (s, 0, 0), [(-.02, .034), (-.004, .046), (.002, .046), (.002, .03)], PELEK, 20, 'dudukan')['roda'] = ax
        for i in range(6): a = i * np.pi / 3 + .3; q = [np.array([xx, ax[0] + p * np.sin(a + b), ax[1] + p * np.cos(a + b)]) for p, b in ((.04, -.22), (r, -.09), (r, .09), (.04, .22))]; _isi('dudukan', [v + [d, 0, 0] for d in (-.003, .0035) for v in q], [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]] + [t for i_ in range(4) for j_ in [(i_ + 1) % 4] for t in ([i_, i_ + 4, j_], [j_, i_ + 4, j_ + 4])], PELEK)['roda'] = ax
    gb = AB[0] - .3; t = np.linspace(-np.pi / 2, np.pi / 2, 17); g0, g1 = .118, .037; P = [(AB[0] + g0 * np.sin(q), AB[1] - g0 * np.cos(q)) for q in t] + [(.345 + g1 * np.sin(q), -.085 + g1 * np.cos(q)) for q in t[::-2]]; P = np.array(P); i = [np.linspace(P[k], P[(k + 1) % len(P)], 2 + int(np.hypot(*(P[(k + 1) % len(P)] - P[k])) / .06))[:-1] for k in range(len(P))]; P = np.vstack(i + [P[:1]]); d = np.gradient(P, axis=0); d[0] = d[-1] = d[0] + d[-1]; d /= np.linalg.norm(d, axis=1)[:, None]  # chain: a band along the two sprockets, its links are in the picture
    V, F, U = [], [], []; q = np.column_stack([-d[:, 1], d[:, 0]]) * .0078; j = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / .0254; pot = lambda w: (.32 + .66 * w)
    for i in range(len(P) - 1):
        l = (j[i + 1] - j[i]) / 8; u0 = (j[i] / 8) % 1; u0 = u0 if u0 + l <= 1 else 1 - l
        for (xa, sa), (xb, sb), v0, v1 in (((.107, 1), (.107, -1), .54, .60), ((.091, 1), (.091, -1), .54, .60), ((.107, 1), (.091, 1), .62, .68), ((.107, -1), (.091, -1), .62, .68)): o = len(V); V += [[xx, *(P[k] + q[k] * ss)] for k, xx, ss in ((i, xa, sa), (i, xb, sb), (i + 1, xb, sb), (i + 1, xa, sa))]; U += [[pot(u0), v0], [pot(u0), v1], [pot(u0 + l), v1], [pot(u0 + l), v0]]; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V = np.array(V); F = np.array(F); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.repeat(np.arange(len(P) - 1), 8); c = T.mean(1) - np.column_stack([np.full(len(k), .099), (P[k] + P[k + 1]) / 2]); F[(n * c).sum(1) < 0] = F[(n * c).sum(1) < 0][:, ::-1]; out.append(dict(name='rantai', V=V, F=F, mat=(.34, .32, .28, .42, .65), UV=np.array(U), roda=None))
    donor(m, K(32), (-.012, gb, .035), (.12, .12, .125, .45, .7), AB, 'gir')
    for s in (1, -1):  # hangers of the foot rests in bare metal, with the peg and the pedal
        P = bulat([(-.338, .438), (-.325, .449), (-.29, .449), (-.263, .425), (-.252, .355), (-.212, .366), (-.203, .345), (-.243, .308), (-.19, .302), (-.188, .280), (-.245, .264), (-.283, .25), (-.303, .27), (-.286, .32), (-.326, .378)], .008); lempeng(P, s * .138, s * .147, ALU, .003, 'pijakan'); [lempeng([(zz - .013, yy + .008), (zz + .013, yy - .006), (zz + .013, yy - .011), (zz - .013, yy + .003)], s * .1465, s * .1476, HITAM, .0003, 'celah', False) for zz, yy in ((-.31, .428), (-.31, .413), (-.31, .398))]; [putar((s * .147, yy, zz), (s, 0, 0), [(.0004, .009), (.0004, 1e-9)], HITAM, 9, 'lubang') for zz, yy in ((-.282, .413), (-.282, .362))]
        pipa([(s * .14, .288, -.232, .010), (s * .165, .288, -.232, .012), (s * .168, .288, -.232, .0135), (s * .250, .290, -.236, .0125), (s * .256, .290, -.236, .009)], KARET, 8, 'pijakan'); kotak((s * .16, .288, -.232), (.022, .03, .03), 0, ALU)
        pipa([(s * .155, .262, -.275, .009), (s * .158, .250, -.20, .007), (s * .160, .262 if s < 0 else .275, -.105, .007)], ALU, 6, 'pijakan'); pipa([(s * .155, .262 if s < 0 else .275, -.105, .0075), (s * .195, .262 if s < 0 else .275, -.103, .0075)], ALU if s < 0 else KARET, 6, 'pijakan')
    donor(m, K(45, 50, 177, 179), (-.012, gb, .035), MESIN, nama='kaliper')
    # ---- handlebar: levers, switches and grips of the donor, further out and lower, on a wide flat bar
    T = m.V[m.F]; n = m.komp.max() + 1; y0, x0 = np.full(n, 9.), np.full(n, 9.); np.minimum.at(y0, m.komp, T[:, :, 1].min(1)); np.minimum.at(x0, m.komp, np.abs(T[:, :, 0]).min(1)); kend = m.ada & (y0 > .995)[m.komp] & (x0 > .135)[m.komp];  # whole parts only: a part cut in two leaves splinters
    donor(m, kend, lambda V: np.column_stack([np.sign(V[:, 0]) * .036, np.full(len(V), -.034), np.full(len(V), -.02)]), tukar=lambda G: np.where(G[:, :1] > .3, np.where(G[:, 1:2] < .1, G, np.array([.03, .03, .032, .4, .5])), G), nama='stang')
    pipa([(*p, .0111) for p in kurva([(-.405, 1.025, .232), (-.3, 1.03, .278), (-.215, 1.03, .315), (-.155, 1.0, .338), (-.09, .984, .345), (0, .983, .346), (.09, .984, .345), (.155, 1.0, .338), (.215, 1.03, .315), (.3, 1.03, .278), (.405, 1.025, .232)], 3)], RANGKA, 10, 'stang')
    for s in (1, -1): putar((s * .392, 1.0255, .238), (s, 0, -.42), [(0, .0165), (.018, .0165), (.022, .013), (.022, 1e-9)], ALU, 12, 'ujung_stang'); kotak((s * .04, .972, .345), (.03, .05, .036), -22, MESIN, .004)
    # ---- mirrors: flat ovals on long stems
    for s in (1, -1):
        selang([(s * .222, 1.038, .30), (s * .228, 1.075, .30), (s * .262, 1.135, .292), (s * .312, 1.178, .285)], .0048, RANGKA, 6, 3); putar((s * .222, 1.036, .30), (0, 1, 0), [(0, .012), (.012, .012), (.018, .007), (.02, .005)], RANGKA, 10)
        c = np.array([s * .348, 1.207, .272]); n = np.array([-s * .2, .05, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); oval = lambda w, h, d: [c + u * (a[0] + s * .10 * a[1] * np.sign(u[0])) + v * a[1] + n * d for a in cincin(w, h, 18, 2.5)]
        kulit([oval(.02, .012, -.026), oval(.042, .028, -.021), oval(.058, .041, -.010), oval(.0625, .0455, 0), oval(.0615, .0445, .003)], PLASTIK, 'spion'); kulit([oval(.057, .040, .0), oval(.0565, .0395, .0036)], (.5, .55, .6, .05, 1), 'cermin')
    # ---- fork: black outer tubes on top, bright sliding tubes, black feet; clamps and steering head
    G = lambda yy: AD[1] - .012 - .455 * (yy - AD[0]); L = lambda yy, r, s: (s * .1, yy, G(yy), r)
    for s in (1, -1):
        pipa([L(.985, .021, s), L(.98, .025, s), L(.79, .025, s), L(.785, .0265, s), L(.52, .0265, s), L(.512, .029, s), L(.497, .029, s), L(.494, .025, s)], RANGKA, 12, 'garpu'); pipa([L(.5, .0195, s), L(.37, .0195, s)], KROM, 10, 'garpu'); putar((s * .1, .985, G(.985)), (0, 1, -.455), [(0, .017), (.006, .017), (.008, .012), (.008, 1e-9)], ALU, 12)
        lempeng(bulat([(G(.40) - .027, .405), (G(.40) + .024, .425), (.655, .335), (.69, .31), (.692, .275), (.665, .262), (.635, .275), (.60, .335)], .012), s * .078, s * .122, MESIN, .006, 'kaki_garpu'); putar((s * .118, *AD), (s, 0, 0), [(0, .02), (.008, .02), (.008, .013), (.002, .011), (.002, 1e-9)], BAJA, 14)
    for yy, h, d in ((.945, .026, .07), (.765, .034, .075)): a = G(yy); kulit([[(q[0], yy + e, a - .455 * e + q[1]) for q in bulat([(-.132, .02, .025), (-.132, -.035, .025), (-.05, -d, .02), (.05, -d, .02), (.132, -.035, .025), (.132, .02, .025), (.09, .036, .02), (-.09, .036, .02)])] for e in (-h / 2, h / 2)], MESIN, 'segitiga')
    pipa([(0, .95, G(.95) - .045, .027), (0, .74, G(.74) - .045, .031)], RANGKA, 14, 'kepala'); pipa([(-.075, AD[0], AD[1], .009), (.075, AD[0], AD[1], .009)], BAJA, 8, 'as')
    # ---- front brake, right side only
    lempeng(bulat([(.525, .40), (.565, .385), (.585, .33), (.578, .275), (.545, .262), (.52, .29), (.512, .35)], .012), -.103, -.066, MESIN2, .006, 'kaliper'); lempeng(bulat([(.532, .375), (.553, .372), (.565, .325), (.56, .285), (.54, .28), (.528, .32)], .01), -.112, -.1, MESIN, .004, 'kaliper'); baut([(-.111, .36, .545), (-.111, .3, .55)], .007); kotak((-.09, .36, .585), (.02, .05, .05), 0, MESIN)
    selang([(-.10, .385, .54), (-.125, .43, .515), (-.13, .54, .465), (-.09, .64, .40), (-.075, .80, .38), (-.12, .96, .36), (-.2, 1.0, .335)], .0042, KARET); selang([(.21, 1.0, .33), (.14, .93, .40), (.06, .85, .385), (.05, .74, .33)], .0045, KARET); selang([(-.21, .998, .325), (-.13, .92, .405), (-.055, .84, .38), (-.05, .74, .33)], .0045, KARET)
    # ---- front fender
    R = []
    for a in np.radians(np.linspace(52, 173, 17)):
        q = np.degrees(a); r = np.interp(q, [52, 62, 120, 173], [.316, .3105, .314, .322]); w = .0665 * np.interp(q, [52, 57, 75, 160, 173], [.8, .95, 1, 1, .72]); t = np.linspace(-1, 1, 7); luar = [(w * b, r - .036 * abs(b) ** 2.8) for b in t]; dalam = [(c * .95, d - .004) for c, d in reversed(luar)]; R.append([(c, AD[0] + d * np.sin(a), AD[1] + d * np.cos(a)) for c, d in luar + dalam])
    kulit(R, (.018, .018, .019, .36, 0), 'spatbor')
    for s in (1, -1): lempeng(bulat([(.535, .545), (.60, .585), (.68, .575), (.655, .535), (.645, .44), (.615, .40), (.60, .43), (.60, .49), (.565, .50)], .012), s * .064, s * .072, PLASTIK, .002, 'penguat'); baut([(s * .071, .555, .6), (s * .071, .42, .62)], .006)
    # ---- headlamp: a bowl, a deep black rim, a clear lens over a bright reflector with a dark bar
    o = np.array([0, .84, 0]); ax = np.array([0, -.04, 1.]); lamp = lambda P, mt, sg=24: putar(o, ax, P, mt, sg, 'lampu')
    lamp([(.425, .0005), (.428, .03), (.44, .058), (.462, .079), (.49, .0885)], PLASTIK); lamp([(.485, .088), (.49, .0925), (.545, .0925), (.557, .0895), (.56, .085), (.553, .0815)], RANGKA); lamp([(.553, .082), (.556, .0745)], KROM); lamp([(.5555, .075), (.549, .068), (.546, .058), (.548, .046)], (.62, .64, .66, .2, .55)); lamp([(.548, .046), (.551, .044), (.551, .039)], (.75, .78, .8, .2, .1)); lamp([(.551, .039), (.546, .030), (.5445, 1e-9)], (.5, .52, .54, .14, .55))
    kotak((0, .818, .5505), (.142, .010, .008), 0, (.75, .78, .8, .2, .1), .002, 'lampu'); kotak((0, .798, .55), (.012, .034, .007), 0, KILAP, .002, 'lampu'); [kotak((s * .058, .818, .553), (.024, .018, .007), 0, KILAP, .003, 'lampu') for s in (1, -1)]
    for s in (1, -1):  # side brackets, indicators
        lempeng(bulat([(.418, .862), (.532, .868), (.545, .845), (.49, .772), (.465, .768), (.415, .83)], .014), s * .0925, s * .099, RANGKA, .002, 'braket'); baut([(s * .098, .85, .437), (s * .098, .85, .522), (s * .098, .787, .477)], .0085, ALU); kotak((s * .09, .845, .425), (.02, .05, .05), 20, RANGKA); pipa([(s * .095, .838, .468, .009), (s * .135, .836, .468, .0075), (s * .15, .835, .468, .009)], KARET, 8)
        kulit([[(s * .172 + a, .835 + b, .468 + d) for a, b in cincin(w, h, 10, 2.2)] for d, w, h in ((-.028, .008, .007), (-.02, .02, .015), (0, .027, .019), (.006, .027, .019))], PLASTIK, 'sein'); kulit([[(s * .172 + a, .835 + b, .468 + d) for a, b in cincin(w, h, 10, 2.2)] for d, w, h in ((.005, .0255, .0175), (.016, .022, .015), (.024, .012, .008))], AMBER, 'sein')
    kotak((0, .735, .455), (.05, .05, .03), 10, PLASTIK); putar((0, .725, .47), (0, 0, 1), [(-.02, .02), (-.01, .035), (.012, .036), (.016, .03), (.016, 1e-9)], RANGKA, 18, 'klakson')
    # ---- instrument: one small round dial
    o = np.array([0, .972, .425]); n = np.array([0, .74, -.67]); n /= np.linalg.norm(n); jam = lambda P, mt, sg=22: putar(o, n, P, mt, sg, 'jam'); jam([(-.036, .0005), (-.034, .03), (-.02, .046), (.012, .0505), (.02, .05), (.022, .046), (.0165, .0445)], PLASTIK); jam([(.0165, .0448), (.0166, 1e-9)], (.008, .009, .011, .6, 0)); u, v = np.array([-1., 0, 0]), np.array([0, n[2] * -1, n[1]]); v = v / np.linalg.norm(v); T = lambda a, b, h=.0176: o + u * a + v * b + n * h
    def goresan(P, F, mt): p = _isi('jarum', P, F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    Q = [T(r * np.sin(g + d), r * np.cos(g + d)) for g in np.radians(np.linspace(-120, 120, 25)) for r, d in ((.034, -.035), (.041, -.035), (.041, .035), (.034, .035))]; goresan(Q[:68], [[4 * i + a for a in q] for i in range(17) for q in ((0, 1, 2), (0, 2, 3))], (.62, .7, .75, .5, 0)); goresan(Q[68:], [[4 * i + a for a in q] for i in range(8) for q in ((0, 1, 2), (0, 2, 3))], (.12, .14, .15, .5, 0))
    segm = lambda a, b, w, h: [T(a - w, b - h), T(a + w, b - h), T(a + w, b + h), T(a - w, b + h)]; S = [q for cx, D in ((-.0085, 'abcdefg'), (.0085, 'abcdefg')) for D_ in D for q in dict(a=segm(cx, .015, .004, .001), g=segm(cx, .003, .004, .001), d=segm(cx, -.009, .004, .001), b=segm(cx + .0055, .009, .001, .0045), c=segm(cx + .0055, -.003, .001, .0045), e=segm(cx - .0055, -.003, .001, .0045), f=segm(cx - .0055, .009, .001, .0045))[D_]]; S = [q for i, q in enumerate(S) if i // 4 not in (6, 13)]; goresan(S, [[4 * i + a for a in q] for i in range(len(S) // 4) for q in ((0, 1, 2), (0, 2, 3))], (.62, .7, .75, .5, 0))
    pipa([(0, .955, .43, .016), (0, .93, .40, .016)], RANGKA, 8)
    tangki(m, K); belakang(); rangka(); mesin(); knalpot()

# ---------- tank and seat ----------
ATAS = garis([(-.215, .775), (-.205, .795), (-.17, .826), (-.13, .853), (-.08, .884), (-.03, .908), (.03, .927), (.09, .935), (.15, .932), (.2, .915), (.235, .892), (.262, .862), (.28, .828)]); BAWAH = garis([(-.215, .714), (.13, .714), (.17, .73), (.22, .752), (.262, .775), (.28, .79)]); LEBAR = garis([(-.215, .076), (-.17, .088), (-.1, .111), (-.03, .131), (.03, .144), (.09, .151), (.15, .152), (.2, .146), (.235, .133), (.262, .11), (.28, .075)])
def lumat(f, z): return np.mean([f(z + d) for d in np.linspace(-.022, .022, 9)], 0)  # the outline without its corners
def tangki(m, K):
    n = 32; zz = np.concatenate([[-.212], np.linspace(-.2, .24, 20), [.254, .266, .275, .281]]); R = []; E = lambda z: (lumat(ATAS, z) if -.19 < z < .25 else ATAS(z), BAWAH(z), lumat(LEBAR, z) if -.19 < z < .25 else LEBAR(z))
    for z in zz:
        t, b, w = E(z); c = b + .40 * (t - b); a = np.arange(n) * 2 * np.pi / n + np.pi / n; cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.35), c - (c - b) * np.abs(sn) ** (2 / 3.4)); x = w * np.sign(cs) * np.where(sn > 0, np.abs(cs) ** (2 / 2.35), np.abs(cs) ** (2 / 3.4))
        lekuk = halus_(.085, .035, z - .30 * (y - .80)) * halus_(-.21, -.12, z) * halus_(.905, .845, y); x = x * (1 - .16 * lekuk); R.append(np.column_stack([x, y, np.full(n, z)]))  # the hollow for the knees, with a clear front edge
    kulit(R, CAT, 'tangki')
    R = []; zs = np.concatenate([np.linspace(-.198, .235, 16), [.25, .262, .272]])
    for z in zs:  # the black strip along the top
        t, b, w = E(z); c = b + .40 * (t - b); h = np.interp(z, [-.2, 0, .15, .272], [.034, .043, .05, .045]); xs = np.linspace(-1, 1, 9) * h; y = c + (t - c) * np.maximum(1 - np.abs(xs / w) ** 2.35, 0) ** (1 / 2.35); R.append([(q, k + e, z) for q, k, e in zip(xs, y, [.0004, .003, .0034, .0034, .0034, .0034, .0034, .003, .0004])] + [(0, y.min() - .01, z)])
    kulit(R, PLASTIK, 'tangki_atas'); donor(m, K(93), lambda V: np.column_stack([np.zeros(len(V)), np.full(len(V), ATAS(.1) + .006 - .985), np.full(len(V), .1 - .145)]), (.05, .05, .052, .35, .6), nama='tutup_tangki')
    kulit([[(a * k, .84 + b * k2, z) for a, b in cincin(.088, .05, 20, 3)] for z, k, k2 in ((.235, 1, 1), (.285, .96, .95), (.302, .8, .8))], PLASTIK, 'tangki_depan')
    # seat: cross ribs, the rear part a little higher, rounded end
    top = garis([(-.79, .822), (-.783, .846), (-.768, .858), (-.74, .861), (-.66, .853), (-.58, .842), (-.53, .828), (-.48, .811), (-.42, .803), (-.34, .799), (-.27, .800), (-.2, .806)]); bot = garis([(-.79, .806), (-.7, .784), (-.6, .758), (-.52, .735), (-.48, .722), (-.2, .716)]); wid = garis([(-.79, .066), (-.78, .08), (-.76, .09), (-.7, .099), (-.55, .108), (-.42, .112), (-.33, .106), (-.26, .094), (-.2, .083)]); p = .0365
    zz = sorted(set([-.79, -.784, -.775] + [round(-.21 - p * i - p * f, 5) for i in range(16) for f in (0, .13, .5, .87) if -.21 - p * i - p * f > -.773])); R = []; sudut = np.radians([-160, -90, -20, 4, 20, 36, 54, 76, 104, 126, 144, 160, 176]); n = len(sudut)
    for z in zz:
        f = ((-.21 - z) / p) % 1; al = .0055 * (1 - min(1, min(f, 1 - f) / .28) ** .5) if z > -.76 else 0; cs, sn = np.cos(sudut), np.sin(sudut); t, b, w = lumat(top, z) if z > -.75 else top(z), bot(z), wid(z); c = b + .46 * (t - b); naik = np.clip((sn + .25) * 1.6, 0, 1)
        y = np.where(sn > 0, c + (t - c - al) * np.abs(sn) ** (2 / 2.9), c - (c - b) * np.abs(sn) ** .5); x = (w - al * naik) * np.sign(cs) * np.abs(cs) ** (2 / 2.9); R.append(np.column_stack([x, y, np.full(n, z)]))
    kulit(R, JOK, 'jok')

# ---------- tail, hanger, lamps ----------
def belakang():
    P = [(-.42, .722, .695, .090), (-.52, .735, .702, .092), (-.6, .757, .727, .092), (-.72, .785, .753, .088), (-.80, .790, .757, .080), (-.86, .775, .752, .068), (-.9, .758, .75, .05)]; kulit([[(x, y, z) for x, y in bulat([(-w, a), (-w * 1.02, (a + b) / 2), (-w * .9, b), (w * .9, b), (w * 1.02, (a + b) / 2), (w, a)], .006, 2)] for z, a, b, w in P], PLASTIK, 'buntut')
    o, ax = (0, .826, -.80), (0, .05, -1); putar(o, ax, [(-.025, .0005), (-.022, .028), (-.005, .040), (.03, .0425), (.07, .0425), (.078, .040), (.079, .035)], PLASTIK, 22, 'lampu_belakang'); putar(o, ax, [(.076, .0385), (.082, .036), (.084, .030), (.082, .0225)], MERAH, 22, 'lampu_belakang'); putar(o, ax, [(.0825, .023), (.0785, .0195), (.0785, 1e-9)], (.5, .16, .15, .12, .3), 16, 'lampu_belakang'); kotak((0, .787, -.825), (.05, .04, .06), 0, PLASTIK)
    P = kurva([(-.80, .752), (-.87, .735), (-.93, .70), (-.957, .645), (-.98, .585), (-1.012, .515)], 3); w = np.interp(np.arange(len(P)), [0, 4, 7, 11, 15], [.062, .082, .088, .084, .07]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.column_stack([d[:, 1], -d[:, 0]]) * .005
    kulit([[(k * a, p[1] + e * c[1], p[0] + e * c[0]) for k, e in ((-1, .6), (-.94, 1), (.94, 1), (1, .6), (1, -2.2), (.93, -2.2), (.93, -1), (-.93, -1), (-.93, -2.2), (-1, -2.2))] for p, a, c in zip(P, w, q)], PLASTIK, 'gantungan')
    kotak((0, .668, -.957), (.085, .026, .016), 12, PLASTIK); kotak((0, .668, -.964), (.076, .019, .01), 12, MERAH); kotak((0, .53, -.99), (.19, .018, .02), 24, PLASTIK)
    for s in (1, -1):  # indicators on short stems under the end of the seat
        pipa([(s * .06, .735, -.855, .01), (s * .115, .728, -.862, .008), (s * .13, .727, -.863, .009)], KARET, 8)
        for D, mt in ((((.03, .008, .007), (.02, .02, .015), (0, .028, .0195), (-.005, .028, .0195)), PLASTIK), (((-.004, .0265, .018), (-.015, .023, .0155), (-.023, .012, .008)), AMBER)): kulit([[(s * .152 + a, .727 + b, -.865 + d) for a, b in cincin(w, h, 10, 2.2)] for d, w, h in D], mt, 'sein')

# ---------- frame, side covers, swing arm ----------
def rangka():
    S = [(.335, .80, .345, .665, .05), (.27, .775, .28, .655, .092), (.2, .738, .2, .618, .118), (.1, .683, .1, .560, .134), (0, .62, 0, .497, .139), (-.09, .563, -.048, .456, .139), (-.135, .533, -.075, .432, .138), (-.168, .503, -.094, .408, .137), (-.19, .468, -.104, .38, .136), (-.203, .42, -.108, .345, .134), (-.204, .37, -.108, .31, .132), (-.194, .30, -.102, .27, .128), (-.176, .213, -.094, .213, .122)]
    for s in (1, -1):
        pita([(*q[:4], q[4] * s) for q in S], .034, RANGKA, .006, .15, 'rangka'); baut([(s * .134, .345, -.127), (s * .137, .655, .13), (s * .127, .245, -.13)], .0125, BAJA); lempeng(bulat([(.29, .80), (.35, .86), (.40, .84), (.425, .74), (.435, .672), (.36, .66), (.29, .66)], .015), s * .02, s * .062, PLASTIK, .006, 'kepala')
        # the cowl on the beam, with slots
        lempeng(bulat([(.175, .70), (.215, .738), (.30, .778), (.325, .74), (.318, .69), (.22, .648), (.185, .652)], .014), s * .095, s * .15, PLASTIK, .008, 'kisi', False); [lempeng([(.222 + i * .026, .672 + i * .010), (.234 + i * .026, .677 + i * .010), (.246 + i * .026, .733 + i * .010), (.234 + i * .026, .728 + i * .010)], s * .149, s * .1512, HITAM, .0005, 'celah', False) for i in range(3)]; baut([(s * .149, .672, .2)], .009, ALU)
        # cover under the seat and the tank: a flat triangle with a raised panel
        lempeng(bulat([(-.375, .712), (.15, .712), (.06, .652), (-.13, .54), (-.165, .52), (-.375, .652)], .01), s * .04, s * .104, PLASTIK, .004, 'tutup_samping', False); lempeng(bulat([(-.345, .665), (-.318, .697), (-.055, .697), (-.022, .655), (-.135, .572), (-.165, .562), (-.2, .572)], .016), s * .102, s * .1135, (.024, .024, .026, .5, .1), .005, 'tutup_samping', False); baut([(s * .113, .664, -.315), (s * .113, .66, -.052)], .007, BAJA)
        putar((s * .1125, .667, -.27), (s, 0, 0), [(0, .0125), (.003, .012), (.003, 1e-9)], MESIN2, 14); kotak((s * .108, .707, .03), (.012, .012, .23), 0, RANGKA)
        # silver plate with three holes; rails and stays of the tail
        lempeng(bulat([(-.372, .708), (-.40, .650), (-.425, .646), (-.515, .674), (-.537, .690), (-.53, .708)], .008), s * .094, s * .103, ALU, .002, 'pelat_perak', False); [putar((s * .1025, yy, zz), (s, 0, 0), [(0, r), (.0009, r * .98), (.0009, 1e-9)], HITAM, 16, 'lubang') for zz, yy, r in ((-.424, .678, .0175), (-.465, .686, .0105), (-.495, .691, .0065))]
        pipa([(s * .098, .70, -.36, .011), (s * .1, .655, -.355, .0125), (s * .115, .585, -.255, .0125), (s * .122, .52, -.165, .0125)], RANGKA, 10); pipa([(s * .085, .70, -.36, .012), (s * .085, .712, -.5, .012), (s * .08, .735, -.62, .010)], RANGKA, 8); x = .128
        pipa([(s * .105, .60, -.345, .0085), (s * x, .47, -.468, .0085)], RANGKA, 8); pipa([(s * .118, .548, -.272, .0085), (s * x, .452, -.455, .0085)], RANGKA, 8); lempeng(bulat([(-.485, .485), (-.455, .485), (-.43, .455), (-.44, .425), (-.475, .43)], .008), s * (x - .006), s * (x + .008), RANGKA, .002, 'dudukan')
        lempeng([(-.527, .512), (-.515, .517), (-.455, .445), (-.467, .435)], s * (x + .006), s * (x + .028), ALU, .004, 'pijakan_belakang')
        # swing arm: a box beam, axle plate
        pita([(-.12, .385, -.12, .30, s * .088), (-.25, .39, -.25, .305, s * .092), (-.42, .378, -.42, .300, s * .1), (-.6, .345, -.6, .288, s * .106), (-.70, .337, -.70, .288, s * .106)], .022, RANGKA, .006, nama='lengan'); kotak((s * .108, AB[0], AB[1] - .005), (.008, .036, .07), 0, BAJA); putar((s * .111, *AB), (s, 0, 0), [(0, .017), (.008, .017), (.008, .009), (.012, .009), (.012, 1e-9)], ALU, 12)
    pipa([(-.13, .345, -.127, .02), (.13, .345, -.127, .02)], RANGKA, 10); kotak((0, .345, -.29), (.19, .06, .05), 0, RANGKA); kotak((0, .69, -.2), (.15, .035, .33), 0, HITAM); kotak((0, .62, .05), (.17, .16, .3), 28, HITAM); pipa([(-.09, AB[0], AB[1], .011), (.09, AB[0], AB[1], .011)], BAJA, 8)
    # chain guard on the left, inner mudguard over the rear tyre, shock absorber, brake fluid bottle on the right
    lempeng(bulat([(-.70, .435), (-.66, .447), (-.5, .452), (-.33, .438), (-.26, .425), (-.26, .405), (-.5, .427), (-.66, .425), (-.70, .412)], .006), .092, .113, PLASTIK, .003, 'tutup_rantai'); lempeng(bulat([(-.50, .29), (-.30, .285), (-.30, .262), (-.42, .258)], .008), .096, .108, PLASTIK, .003, 'tutup_rantai')
    R = []
    for a in np.radians(np.linspace(82, 14, 15)): r = np.interp(np.degrees(a), [14, 40, 82], [.330, .326, .321]); w = .078 * np.interp(np.degrees(a), [14, 24, 70, 82], [.9, 1, 1, .7]); t = np.linspace(-1, 1, 7); L = [(w * b, r - .05 * abs(b) ** 3) for b in t]; R.append([(c, AB[0] + d * np.sin(a), AB[1] + d * np.cos(a)) for c, d in L + [(c * .95, d - .004) for c, d in reversed(L)]])
    kulit(R, PLASTIK, 'spatbor_belakang')
    A, B = np.array([0, .60, -.17]), np.array([0, .36, -.25]); pipa([(*A, .016), (*(A * .55 + B * .45), .016), (*(A * .54 + B * .46), .009), (*B, .009)], MESIN, 8); t = np.linspace(0, 1, 43); g = t * 6.5 * 2 * np.pi; d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*(A + (B - A) * (.1 + .8 * a) + .034 * (u * np.cos(b) + v * np.sin(b))), .0062) for a, b in zip(t, g)], (.03, .03, .032, .35, .3), 4, 'per')
    putar((-.112, .475, -.255), (0, 1, 0), [(0, .0005), (0, .017), (.036, .019), (.037, .021), (.05, .021), (.054, .018), (.054, 1e-9)], (.42, .40, .34, .35, 0), 12, 'minyak_rem'); selang([(-.112, .475, -.255), (-.11, .43, -.27), (-.105, .40, -.25)], .004, KARET)
    # side stand, folded back
    pipa([(.115, .235, -.14, .013), (.128, .215, -.21, .0105), (.134, .205, -.37, .0095)], RANGKA, 8); kotak((.136, .203, -.385), (.03, .012, .045), 0, RANGKA); kotak((.115, .225, -.135), (.03, .045, .05), 0, RANGKA)

# ---------- engine: one cylinder, water cooled ----------
def mesin():
    lempeng(bulat([(-.115, .40), (-.09, .445), (.06, .445), (.13, .40), (.165, .345), (.155, .27), (.10, .225), (-.10, .215)], .02), -.105, .105, MESIN, .01, 'karter')
    lempeng(bulat([(-.06, .44), (.03, .485), (.12, .455), (.178, .385), (.172, .30), (.12, .30), (.0, .40)], .012), -.088, .088, (.3, .3, .3, .45, .55), .008, 'karter')
    # right side: cover plate, the large clutch cover, the smaller pump cover, bolts round the edge
    P = bulat([(-.105, .40), (-.075, .445), (.03, .452), (.085, .42), (.135, .375), (.158, .335), (.150, .265), (.10, .238), (-.07, .238), (-.10, .275)], .022, 4); lempeng(P, -.1, -.132, MESIN, .008, 'tutup_mesin', False); lempeng(ciut(P, .012), -.13, -.139, MESIN, .006, 'tutup_mesin', False)
    putar((-.13, .37, -.012), (-1, 0, 0), [(0, .083), (.018, .081), (.026, .076), (.029, .068), (.0285, .062), (.032, .058), (.034, .03), (.0345, 1e-9)], MESIN2, 26, 'kopling'); putar((-.13, .298, .092), (-1, 0, 0), [(0, .046), (.016, .043), (.022, .037), (.022, .024), (.028, .021), (.03, 1e-9)], MESIN2, 26, 'pompa'); Q = ciut(P, .007); baut([(-.1315, yy, zz) for zz, yy in Q[::5]], .0062, BAJA, .006); baut([(-.146, .298 + .036 * np.sin(a), .092 + .036 * np.cos(a)) for a in np.radians([20, 140, 260])], .006, BAJA, .012)
    # left side: generator cover, sprocket cover
    P = bulat([(-.02, .43), (.07, .43), (.13, .385), (.15, .33), (.135, .265), (.06, .235), (-.02, .24)], .025, 4); lempeng(P, .1, .125, MESIN, .008, 'tutup_mesin', False); putar((.123, .335, .062), (1, 0, 0), [(0, .078), (.016, .076), (.025, .069), (.027, .05), (.024, .046), (.026, .03), (.027, 1e-9)], MESIN2, 24, 'magnet'); baut([(.124, yy, zz) for zz, yy in ciut(P, .007)[::8]], .0062, BAJA, .006)
    lempeng(bulat([(-.13, .42), (-.04, .43), (-.025, .39), (-.025, .28), (-.06, .25), (-.12, .275), (-.145, .35)], .025, 4), .098, .121, MESIN2, .008, 'tutup_gir', False); baut([(.12, .405, -.115), (.12, .40, -.045), (.12, .275, -.07)], .0062, BAJA)
    # cylinder and head, leaning forward
    a = 33; d = lambda h, f=0, xx=0: (xx, .425 + h * np.cos(np.radians(a)) - f * np.sin(np.radians(a)), .098 + h * np.sin(np.radians(a)) + f * np.cos(np.radians(a))); PERAK, ABU = (.42, .42, .42, .42, .55), (.24, .24, .245, .45, .55)
    kotak(d(.045), (.128, .12, .118), a, PERAK, .006, 'silinder'); [kotak(d(.02 + i * .0145), (.142, .005, .132), a, PERAK, .001, 'sirip') for i in range(6)]; kotak(d(.135), (.15, .075, .135), a, ABU, .008, 'kepala_silinder'); kotak(d(.183), (.158, .022, .14), a, PERAK, .004); kotak(d(.207), (.146, .035, .128), a, MESIN, .012, 'tutup_klep')
    baut([(s * .079, *d(.183, f)[1:]) for s in (1, -1) for f in (-.05, 0, .05)], .006, BAJA); putar(d(.145, .0, -.074), (-1, 0, 0), [(0, .036), (.01, .035), (.014, .029), (.014, 1e-9)], MESIN2, 20); putar(d(.145, .0, .074), (1, 0, 0), [(0, .042), (.012, .04), (.016, .033), (.016, 1e-9)], MESIN2, 20); putar(d(.10, -.02, -.064), (-1, 0, 0), [(0, .014), (.02, .014), (.024, .01), (.024, 1e-9)], ALU, 10); pipa([(*d(.14, .03, -.07), .009), (*d(.15, .05, -.095), .009), (*d(.20, .075, -.10), .007)], KARET, 8)  # spark plug cap
    selang([d(.13, -.06, -.02), d(.13, -.10, -.02), (-.02, .56, .0)], .024, KARET, 10, 3); kotak((-.03, .545, .035), (.09, .055, .06), -15, MESIN2, .006); putar((-.072, .548, .035), (-1, 0, 0), [(0, .022), (.012, .022), (.016, .017), (.016, 1e-9)], ALU, 14)  # intake
    # radiator, its hoses and the bottle
    a = 14; c = np.array([0, .556, .331]); ex, ey, ez = np.array([1., 0, 0]), np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([0, -np.sin(np.radians(a)), np.cos(np.radians(a))]); titik = lambda x, y, z: c + ex * x + ey * y + ez * z
    kotak(c, (.235, .172, .026), a, (.4, .4, .41, .4, .7), .003, 'radiator'); p = _isi('kisi_radiator', [titik(*q) for q in ((-.112, -.076, .0142), (.112, -.076, .0142), (.112, .076, .0142), (-.112, .076, .0142))], [[0, 1, 2], [0, 2, 3]], (.8, .8, .82, .5, .35), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); p['F'] = np.array([[0, 1, 2], [0, 2, 3]])
    for s in (1, -1): kotak(titik(s * .126, 0, 0), (.024, .178, .036), a, (.4, .4, .41, .4, .7), .005, 'radiator'); lempeng([(titik(0, y_, z_)[2], titik(0, y_, z_)[1]) for y_, z_ in bulat([(-.085, -.03), (.09, -.045), (.095, .012), (-.085, .026)], .01)], s * .139, s * .143, PLASTIK, .001, 'radiator')
    kotak(titik(0, .083, .001), (.24, .012, .034), a, MESIN, .003); kotak(titik(0, -.083, .001), (.24, .012, .034), a, MESIN, .003); putar(titik(0, 0, -.012), -ez, [(0, .07), (.018, .068), (.022, .03), (.03, 1e-9)], PLASTIK, 20); putar(titik(-.1, .088, 0), ey, [(0, .015), (.014, .015), (.018, .01), (.018, 1e-9)], BAJA, 12)
    selang([titik(-.125, -.06, -.01), (-.13, .47, .27), (-.12, .43, .20), (-.115, .36, .15)], .0105, KARET, 8); selang([titik(-.125, .06, -.01), (-.125, .615, .27), (-.09, .60, .235)], .0105, KARET, 8); selang([titik(.12, .05, -.01), (.12, .55, .26), (.09, .50, .2)], .009, KARET, 8); selang([(-.10, .60, .16), (-.115, .55, .13), (-.115, .48, .06), (-.105, .43, 0)], .005, KARET)
    # pan under the engine: two sides and a rounded front with ribs
    B = [(-.17, .205), (-.165, .168), (.15, .162), (.2, .185), (.238, .25), (.252, .315), (.235, .342), (.195, .372), (.178, .358), (.19, .31), (.155, .255), (.11, .236), (-.08, .236), (-.10, .205)]
    for s in (1, -1): lempeng(bulat(B, .012), s * .075, s * .128, PLASTIK, .012, 'bak'); baut([(s * .1275, .2, .02), (s * .1275, .325, .195), (s * .1275, .22, .165)], .007, BAJA)
    lempeng(bulat([(-.16, .185), (-.155, .162), (.15, .158), (.198, .18), (.232, .25), (.243, .305), (.228, .306), (.185, .235), (.14, .195)], .012), -.085, .085, PLASTIK, .004, 'bak'); [lempeng(bulat([(.19, .18), (.234, .25), (.246, .30), (.239, .303), (.18, .19)], .006), x_ - .004, x_ + .004, PLASTIK, .001, 'bak') for x_ in (-.06, -.03, 0, .03, .06)]

# ---------- exhaust, right side only ----------
def knalpot():
    P = kurva([(-.035, .50, .205), (-.045, .468, .238), (-.055, .41, .248), (-.06, .34, .240), (-.065, .26, .205), (-.07, .20, .15), (-.075, .188, 0), (-.085, .19, -.14), (-.112, .205, -.225), (-.138, .232, -.29)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 20, 27], [.0185, .019, .024])]), (.022, .022, .024, .45, .5), 10, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(0, .03), (.01, .03), (.01, .018)], BAJA, 14)
    A, B = np.array([-.138, .232, -.29]), np.array([-.176, .418, -.700]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); H = (.02, .02, .022, .48, .35)
    putar(A, d, [(-.01, .024), (.02, .03), (.075, .049), (.125, .0615), (.15, .0645)], H, 22, 'knalpot'); putar(A, d, [(.15, .0665), (.153, .0675), (l - .012, .0675), (l - .003, .0655), (l + .002, .060)], H, 22, 'knalpot'); putar(A, d, [(l - .001, .0605), (l + .003, .058), (l + .004, .034), (l + .02, .031), (l + .021, .024), (l - .03, .022)], (.3, .3, .31, .4, .7), 22, 'ujung_knalpot'); putar(A, d, [(l - .03, .0225), (l - .029, 1e-9)], HITAM, 14)
    u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); v = np.cross(u, d); u = u * -np.sign(u[0]); v = v * np.sign(v[1]); E = np.linspace(-38, 152, 20); R = []  # heat shield: from below the outer side over the top; u points outward, v up
    for t, r in ((.158, .0688), (.164, .0722), (l - .03, .0722), (l - .022, .0688)): R.append([A + d * t + (u * np.cos(np.radians(e)) + v * np.sin(np.radians(e))) * q for q, D in ((r, E), (.0675, E[::-1])) for e in D])
    kulit(R, (.03, .03, .032, .42, .35), 'tameng')
    for j, e in enumerate(np.linspace(-18, 132, 7)):
        for i in range(8):
            t = .185 + .0355 * i + (.0178 if j % 2 else 0)
            if t < l - .045: e_ = np.radians(e); n = u * np.cos(e_) + v * np.sin(e_); putar(A + d * t + n * .0722, n, [(.0004, .0057), (.0004, 1e-9)], HITAM, 7, 'lubang')
    kotak((-.128, .40, -.47), (.012, .08, .03), -20, RANGKA)

# ---------- together ----------
def simpan():
    V, N, UV, C, RM, WH, F = [], [], [], [], [], [], []; n = 0
    for p in out:
        k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); lo, hi = L['V'].min(0), L['V'].max(0)
    size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_xsr', [L], gambar(), size); print('p_xsr:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
def halus(L):  # halus() of kendaraan.py per finish: parts that touch each other keep their own shading
    h = []; f = L['F'][:, 0]; key = np.round(np.column_stack([L['C'][f, :3], L['RM'][f]]) * 200).astype(int); _, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); r = None
    for i in range(g.max() + 1): q = kd.halus(kd.sub({**L, 'N': np.zeros_like(L['V'])}, g == i), 42); r = kd.join(r, q) if r else q
    return r

if __name__ == '__main__': bangun(); simpan()

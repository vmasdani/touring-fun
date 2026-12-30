# Builds the Suzuki Satria F150 with carburettor, facelift of 2013 to 2015 (jalan-desa/assets/models/p_satria.glb and .jpg) after photographs, on the
# layout of the game's own "MX King 150" (p_mxking.glb, CC BY 4.0, see CREDITS.md). Needs nothing outside the repository.
#
#   python -P tools/satria.py  and then  python -P tools/cat_motor.py satria
#
# Kept from the donor, moved to their new places: grips with switches and both brake calipers. All else is built here in metres (nose at +z, y = 0 at the road,
# +x the left side) with the building blocks of tools/xsr.py. The outlines in z and y were read off a square-on photograph of the right side with a grid over it
# (axles at z = +-0.64); the widths come from four slanted photographs whose cameras were fitted together. No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X
from cat_motor import Motor
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, arahkan, cakram, donor
_isi = X._isi

AD, AB = np.array([.279, .64]), np.array([.288, -.64])  # axles: y, z
CAT, HITAMCAT = (.56, .010, .016, .3, .25), (.010, .010, .012, .3, .25)  # the paint: red and black. Nothing else has this pair of roughness and metalness, tools/cat/satria.json asks for it
ABU = (.105, .105, .112, .34, .4)  # the cover of the frame between the knees
PLASTIK, RANGKA, MESIN, KARET, JOK, PELEK = (.016, .016, .017, .6, 0), (.014, .014, .015, .42, .2), (.022, .022, .024, .46, .4), (.012, .012, .012, .9, 0), (.021, .020, .020, .66, 0), (.013, .013, .014, .4, .3)
EMAS, EMAS2, ALU, BAJA, KROM, HITAM, KILAP = (.40, .265, .135, .36, .6), (.33, .21, .105, .42, .6), (.38, .38, .39, .36, .8), (.27, .27, .28, .42, .75), (.60, .60, .62, .16, .9), (.004, .004, .004, .9, 0), (.012, .012, .013, .16, 0)
MERAH, AMBER, BENING = (.40, .008, .008, .14, 0), (.62, .27, .06, .14, 0), (.60, .62, .64, .10, .25)

# ---------- building blocks of this bike ----------
def muka(C):  # the smooth surface x(z, y) through control points (thin plate)
    C = np.array(C, float); P, w = C[:, :2], C[:, 2]; U = lambda r: r * r * np.log(np.maximum(r, 1e-9)); n = len(C); K = U(np.linalg.norm(P[:, None] - P[None], axis=2)) + np.eye(n) * 2e-4; B = np.column_stack([np.ones(n), P]); a = np.linalg.solve(np.block([[K, B], [B.T, np.zeros((3, 3))]]), np.concatenate([w, np.zeros(3)]))
    return lambda Q: U(np.linalg.norm(np.asarray(Q, float)[:, None] - P[None], axis=2)) @ a[:n] + a[n] + np.asarray(Q, float) @ a[n + 1:]
def rapat(P, h):  # an outline with a corner at least every h
    P = np.array(P, float); return np.vstack([P[i] + (P[(i + 1) % len(P)] - P[i]) * np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm(P[(i + 1) % len(P)] - P[i]) / h))) + 1)[:-1, None] for i in range(len(P))])
def dalam(Q, P):  # which points lie inside the outline
    a, b = P, np.roll(P, -1, 0); x, y = Q[:, :1], Q[:, 1:]; c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1]) + a[:, 0]); return c.sum(1) % 2 == 1
def panel(P, f, mat, tebal=.006, lubang=(), b=.004, h=.032, r=.012, nama='panel', sisi=(1, -1), belakang=PLASTIK):  # a curved panel: outline (z, y), depth from f(z, y), holes; both sides of the bike, the inside in black plastic
    T0 = [rapat(bulat(p, r), h) for p in (P, *lubang)]; arah = lambda p: np.sign((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()); T0 = [p if (arah(p) > 0) == (i == 0) else p[::-1] for i, p in enumerate(T0)]
    I0 = [ciut(T0[0], b)] + [ciut(p, -b) for p in T0[1:]]; Q = np.vstack(I0); lo, hi = Q.min(0), Q.max(0); g = np.array([(z + (j % 2) * h / 2, y) for j, y in enumerate(np.arange(lo[1], hi[1], h * .87)) for z in np.arange(lo[0], hi[0], h)])
    g = g[dalam(g, I0[0]) & ~np.any([dalam(g, p) for p in I0[1:]], axis=0) if len(I0) > 1 else dalam(g, I0[0])]; g = g[np.linalg.norm(g[:, None] - Q[None], axis=2).min(1) > .55 * h]; A = np.vstack([Q, g]); D = Delaunay(A).simplices; c = A[D].mean(1); ok = dalam(c, I0[0])
    for p in I0[1:]: ok &= ~dalam(c, p)
    e1, e2 = A[D[:, 1]] - A[D[:, 0]], A[D[:, 2]] - A[D[:, 0]]; s = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; ok &= np.abs(s) > 1e-9; D = np.where((s < 0)[:, None], D[:, ::-1], D)[ok]
    n, m = len(A), len(Q); E = np.vstack(T0); fa, fe = f(A), f(E); V = np.vstack([np.column_stack([fa, A[:, 1], A[:, 0]]), np.column_stack([fe - b, E[:, 1], E[:, 0]]), np.column_stack([fe - b, E[:, 1], E[:, 0]]), np.column_stack([fa - tebal, A[:, 1], A[:, 0]])]); F = [D, D[:, ::-1] + n + 2 * m]; o = 0
    for p in T0:
        k = len(p); i = np.arange(k) + o; j = (np.arange(k) + 1) % k + o; o += k
        for a, c_ in ((n, 0), (n + 2 * m, n + m)): F += [np.column_stack([a + i, a + j, c_ + i]), np.column_stack([a + j, c_ + j, c_ + i])]
    G = np.vstack([np.tile(mat, (n + m, 1)), np.tile(belakang, (n + m, 1))]).astype(float)
    for s in sisi: _isi(nama, V * [s, 1, 1], np.vstack(F), G)
def lembar(R, mat, t=.004, nama='lembar', belakang=PLASTIK, luar=None):  # a skin over rows of equal length (open grid), with a black inside t behind it; it faces away from the point `luar`
    R = np.array(R, float); a, b = R.shape[:2]; V = R.reshape(-1, 3); F = np.array([t_ for i in range(a - 1) for j in range(b - 1) for k in [i * b + j] for t_ in ([k, k + 1, k + b], [k + 1, k + b + 1, k + b])]); T = V[F]; q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (q * (T.mean(1) - luar)).sum() < 0: F = F[:, ::-1]; q = -q
    N = np.zeros_like(V); [np.add.at(N, F[:, i], q) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; n = len(V); e = [*range(b), *[i * b + b - 1 for i in range(1, a)], *range(a * b - 2, (a - 1) * b - 1, -1), *[i * b for i in range(a - 2, 0, -1)]]; W = []
    for i in range(len(e)): p, r = e[i], e[(i + 1) % len(e)]; W += [[p, r, p + n], [r, r + n, p + n]]
    W = np.array(W); d = {(x, y) for x, y, z in F.tolist() for x, y in ((x, y), (y, z), (z, x))}; W = W if (e[1], e[0]) in d else W[:, ::-1]
    out.append(dict(name=nama, V=np.vstack([V, V - N * t]), F=np.vstack([F, F[:, ::-1] + n, W]), mat=np.vstack([np.tile(mat, (n, 1)), np.tile(belakang, (n, 1))]).astype(float), UV=np.tile(X.PUTIH, (2 * n, 1)), roda=None)); return out[-1]
def cermin(L): return [[-x, *q] for x, *q in L]
def rantai(R, tebal=.008):  # a chain round both sprockets as a band; its links are in the picture (see xsr.py)
    (y1, z1, r1), (y0, z0, r0), xx = R; t = np.linspace(-np.pi / 2, np.pi / 2, 15); P = np.array([(y1 + r1 * np.sin(q), z1 - r1 * np.cos(q)) for q in t] + [(y0 + r0 * np.sin(q), z0 + r0 * np.cos(q)) for q in t[::-2]]); P = np.vstack([np.linspace(P[k], P[(k + 1) % len(P)], 2 + int(np.hypot(*(P[(k + 1) % len(P)] - P[k])) / .06))[:-1] for k in range(len(P))] + [P[:1]]); d = np.gradient(P, axis=0); d[0] = d[-1] = d[0] + d[-1]; d /= np.linalg.norm(d, axis=1)[:, None]
    V, F, U = [], [], []; q = np.column_stack([-d[:, 1], d[:, 0]]) * tebal; j = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / .0254; pot = lambda w: .32 + .66 * w; a, b = xx + tebal, xx - tebal
    for i in range(len(P) - 1):
        l = (j[i + 1] - j[i]) / 8; u0 = (j[i] / 8) % 1; u0 = u0 if u0 + l <= 1 else 1 - l
        for (xa, sa), (xb, sb), v0, v1 in (((a, 1), (a, -1), .54, .60), ((b, 1), (b, -1), .54, .60), ((a, 1), (b, 1), .62, .68), ((a, -1), (b, -1), .62, .68)): o = len(V); V += [[x_, *(P[k] + q[k] * ss)] for k, x_, ss in ((i, xa, sa), (i, xb, sb), (i + 1, xb, sb), (i + 1, xa, sa))]; U += [[pot(u0), v0], [pot(u0), v1], [pot(u0 + l), v1], [pot(u0 + l), v0]]; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V, F = np.array(V), np.array(F); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.repeat(np.arange(len(P) - 1), 8); c = T.mean(1) - np.column_stack([np.full(len(k), xx), (P[k] + P[k + 1]) / 2]); F[(n * c).sum(1) < 0] = F[(n * c).sum(1) < 0][:, ::-1]; out.append(dict(name='rantai', V=V, F=F, mat=(.30, .28, .25, .42, .65), UV=np.array(U), roda=None))

# ---------- wheels: five roots that fork into two thin spokes each ----------
def roda(ax, R, w, rw, nama, sudut):
    i0 = len(out); X.roda(ax, R, w, rw, nama); y, z = ax; bagian = out[i0:]; del out[i0:]; out.extend(p for i, p in enumerate(bagian) if i < 5)  # tyre walls, tread, rim, hub; its spokes are not used
    for p in out[i0:]: p['mat'] = PELEK if p['mat'] is X.PELEK else p['mat']
    j0 = len(out); titik = lambda a, r: np.array([0, y + r * np.sin(a), z + r * np.cos(a)]); bilah = lambda e0, e1, b0, c0, b1, c1: (lambda q: kulit([[m + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .35), (.45, 1), (-.45, 1), (-1, .35), (-1, -.35), (-.45, -1), (.45, -1), (1, -.35))] for m, b, c in ((e0, b0, c0), (e1, b1, c1))], PELEK, nama))((lambda d: np.cross(d / np.linalg.norm(d), [1., 0, 0]))(e1 - e0))
    for i in range(5):
        a = np.radians(sudut + 72 * i); bilah(titik(a, .026), titik(a, .098), .017, .020, .0135, .0145)
        for s in (1, -1): bilah(titik(a + s * np.radians(4), .088), titik(a + s * np.radians(15.5), .2005), .0068, .0125, .0050, .0100)
    for p in out[j0:]: p['roda'] = ax

def bangun():
    m = Motor('mxking'); K = lambda *a: np.isin(m.komp, a) & m.ada
    roda(AD, .279, .036, .025, 'roda_depan', 11); roda(AB, .288, .041, .030, 'roda_belakang', 36)
    # ---- brake discs; the front one on five arms of the hub, right side
    cakram(AD, -.052, .145, .113); cakram(AB, -.070, .092, .050)
    for i in range(5):
        a = np.radians(-10 + 72 * i); q = lambda r, b: (AD[1] + r * np.cos(a + b), AD[0] + r * np.sin(a + b)); lempeng(np.array([q(.03, -.35), q(.106, -.085), q(.12, -.10), q(.122, .10), q(.106, .085), q(.03, .35)]), -.036, -.0505, PELEK, .002, 'dudukan')['roda'] = AD
        c = q(.114, 0); putar((-.0505, c[1], c[0]), (-1, 0, 0), [(0, .0085), (.004, .0075), (.004, 1e-9)], BAJA, 7, 'baut')['roda'] = AD
    putar((-.060, *AB), (-1, 0, 0), [(0, .052), (.008, .052), (.0105, .046), (.0105, 1e-9)], ALU, 20, 'dudukan')['roda'] = AB
    # ---- calipers of the donor; its axles are at z = 0.70 and -0.62
    ax = lambda k: (lambda P: (P.min(0) + P.max(0)) / 2)(m.V[m.F[K(k)]].reshape(-1, 3)); kal = lambda G: np.where(G[:, :1] > .4, np.array(EMAS2), G)
    donor(m, K(25, 66, 69), (.004, .017, -.062), nama='kaliper', mat=EMAS2); p = out[-1]; p['mat'] = np.where(p['V'][:, 1:2] > .405, np.array(KARET), p['mat']); c = ax(26); donor(m, K(26, 67, 68), (-.012, .372 - c[1], -.668 - c[2]), nama='kaliper', tukar=lambda G: np.tile(BAJA, (len(G), 1)))
    lempeng(bulat([(.535, .40), (.575, .40), (.592, .335), (.565, .318), (.535, .33)], .008), -.058, -.074, MESIN, .003, 'kaliper'); baut([(-.074, .388, .556), (-.074, .332, .574)], .0075); lempeng(bulat([(-.72, .33), (-.70, .352), (-.62, .352), (-.60, .33), (-.62, .30), (-.70, .30)], .008), -.076, -.086, BAJA, .003, 'kaliper')
    stang(m, K); garpu(); kepala(); badan(); ekor(); jok(); rangka(); mesin(); knalpot()

# ---------- handlebar, instrument, mirrors ----------
def stang(m, K):
    for s, k in ((-1, 27), (1, 28)):  # the grip of the donor, its end brought to |x| 0.326, y 0.938, z 0.213, a little more swept back
        P = m.V[m.F[K(k)]].reshape(-1, 3); e = P[np.abs(P[:, 0]) > np.abs(P[:, 0]).max() - .01].mean(0); a = np.radians(7) * s
        def geser(V, e=e, s=s, a=a): d = V - e; x, z = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a); return np.column_stack([s * .322 + x, .938 + d[:, 1], .215 + z]) - V
        donor(m, K(k), geser, nama='gagang', mat=KARET)
        putar((s * .318, .938, .2155), (s, -.02, -.42), [(0, .0165), (.012, .0165), (.022, .0125), (.022, 1e-9)], ALU, 12, 'ujung_stang')
        pipa([(s * .165, .953, .276, .011), (s * .11, .945, .30, .011), (s * .06, .905, .325, .011), (s * .03, .885, .33, .011), (0, .882, .33, .011)], RANGKA, 9, 'stang')
        # lever: from its clamp outward, with a ball at the end
        kotak((s * .150, .958, .305), (.034, .030, .040), 8, MESIN); L = kurva([(s * .150, .956, .322), (s * .185, .950, .331), (s * .23, .941, .315), (s * .275, .932, .290), (s * .302, .927, .272)], 3); r = np.interp(np.arange(len(L)), [0, 3, 11, 12], [.0075, .0068, .0055, .0085]); pipa(np.column_stack([L, r]), ALU if s > 0 else MESIN, 6, 'tuas')
        # mirror: stem and a drop-shaped head that is wide on the outside
        selang([(s * .145, .965, .315), (s * .148, 1.005, .322), (s * .165, 1.035, .318), (s * .240, 1.082, .284)], .0047, RANGKA, 6, 3); putar((s * .145, .962, .315), (0, 1, 0), [(0, .010), (.014, .010), (.018, .007), (.018, 1e-9)], RANGKA, 9)
        c = np.array([s * .290, 1.094, .262]); n = np.array([-s * .22, .03, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); u = u * np.sign(u[0] * s); v = np.cross(n, u); v = v * np.sign(v[1]); O = lambda w, h, d: [c + u * a[0] + v * (a[1] * (1 + .32 * a[0] / w) + .10 * a[0]) + n * d for a in cincin(w, h, 18, 2.2)]
        kulit([O(.028, .013, -.036), O(.052, .027, -.028), O(.064, .035, -.013), O(.067, .0375, 0), O(.065, .036, .003)], PLASTIK, 'spion'); kulit([O(.061, .0325, .0), O(.0605, .032, .0038)], (.5, .55, .6, .05, 1), 'cermin')
    kotak((-.128, .968, .345), (.062, .036, .042), 6, KILAP, .004, 'minyak_rem'); kotak((-.128, .989, .347), (.066, .007, .046), 6, MESIN, .002, 'minyak_rem')
    selang([(-.15, .955, .335), (-.10, .925, .355), (-.055, .83, .365), (-.05, .70, .41), (-.085, .62, .455), (-.092, .50, .485), (-.075, .41, .51)], .0045, KARET, 5); selang([(.15, .95, .335), (.10, .90, .38), (.06, .78, .345), (.05, .66, .25)], .0042, KARET); selang([(-.16, .94, .29), (-.09, .88, .35), (-.045, .74, .33), (-.04, .64, .24)], .0042, KARET)
    selang([(.05, .66, .36), (.045, .628, .40), (0, .622, .43), (-.045, .635, .455), (-.06, .68, .44)], .008, KARET, 6)  # the loom that hangs below the headstock
    # instrument behind the screen: a dark pod with one dial and a small display
    n = np.array([0, .80, -.60]); o = np.array([0, .925, .405]); u, v = np.array([-1., 0, 0]), np.array([0, .60, .80]); T = lambda a, b, h: o + u * a + v * b + n * h; ov = lambda w, h, d, k=3.2: [T(a, b, d) for a, b in cincin(w, h, 20, k)]
    kulit([ov(.05, .025, -.045), ov(.082, .038, -.02), ov(.086, .041, .006), ov(.082, .038, .012), ov(.076, .033, .0065)], PLASTIK, 'jam'); kulit([ov(.0765, .0335, 0), ov(.0765, .0335, .0062)], (.008, .009, .011, .6, 0), 'jam')
    def goresan(P, F, mt): p = _isi('jarum', P, F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; Q = [T(-.032 + r * np.sin(g + d), -.002 + r * np.cos(g + d), .0068) for g in np.radians(np.linspace(-125, 125, 13)) for r, d in ((.022, -.06), (.028, -.06), (.028, .06), (.022, .06))]; goresan(Q, kisi(13), (.62, .66, .7, .5, 0)); g = np.radians(-70); q, w = np.array([np.sin(g), np.cos(g)]), np.array([np.cos(g), -np.sin(g)]) * .0012
    goresan([T(-.032 + a[0], -.002 + a[1], .0072) for a in (-q * .005 - w, -q * .005 + w, q * .024 + w * .4, q * .024 - w * .4)], kisi(1), (.75, .06, .03, .5, 0)); goresan([T(.034 + a, b, .0068) for a, b in ((-.026, -.014), (.026, -.014), (.026, .012), (-.026, .012))], kisi(1), (.20, .25, .20, .5, 0)); goresan([T(.022 + i * .012 + a, b, .0072) for i in range(3) for a, b in ((-.0035, -.007), (.0035, -.007), (.0035, .006), (-.0035, .006))], kisi(3), (.02, .025, .02, .5, 0))

# ---------- fork and front mudguard ----------
def garpu():
    G = lambda yy: AD[1] + .008 - .478 * (yy - AD[0]); L = lambda yy, r, s: (s * .083, yy, G(yy), r)
    for s in (1, -1):
        pipa([L(.868, .0135, s), L(.56, .0135, s)], KROM, 10, 'garpu'); pipa([L(.572, .0155, s), L(.568, .021, s), L(.545, .0215, s), L(.36, .0195, s), L(.30, .0185, s), L(.27, .017, s), L(.255, .012, s)], MESIN, 12, 'kaki_garpu'); lempeng(bulat([(G(.30) - .012, .305), (G(.30) + .016, .312), (.663, .285), (.658, .262), (.632, .262)], .008), s * .070, s * .094, MESIN, .004, 'kaki_garpu'); putar((s * .092, *AD), (s, 0, 0), [(0, .016), (.007, .016), (.007, .0105), (.014, .0095), (.014, 1e-9)], BAJA, 10)
        lempeng(bulat([(.508, .552), (.538, .545), (.543, .56), (.527, .612), (.520, .612), (.519, .585), (.510, .578)], .004), s * .080, s * .087, PLASTIK, .002, 'garpu'); lempeng(bulat([(.522, .52), (.592, .515), (.598, .492), (.575, .478), (.54, .47)], .008), s * .050, s * .070, MESIN, .003, 'garpu'); baut([(s * .070, .494, .583), (-.093, .455, .52) if s < 0 else (.093, .455, .52)], .0085)
    for yy, h, d in ((.855, .022, .030), (.655, .026, .012)):  # clamps
        a = G(yy); kulit([[(q[0], yy + e, a - .478 * e + q[1]) for q in bulat([(-.108, .018, .02), (-.108, -.022, .02), (-.05, -d - .02, .015), (.05, -d - .02, .015), (.108, -.022, .02), (.108, .018, .02), (.06, .026, .015), (-.06, .026, .015)])] for e in (-h / 2, h / 2)], ALU if yy > .8 else MESIN, 'segitiga')
    baut([(s * .106, yy, zz) for s in (1, -1) for yy, zz in ((.664, .447), (.645, .455))], .009); pipa([(0, .872, G(.86) - .036, .014), (0, .84, G(.84) - .036, .026), (0, .66, G(.66) - .038, .028)], RANGKA, 12, 'kepala'); putar((0, .868, G(.868) - .034), (0, 1, -.47), [(0, .02), (.008, .02), (.010, .015), (.010, 1e-9)], BAJA, 12); pipa([(-.078, *AD, .008), (.078, *AD, .008)], BAJA, 8, 'as')
    # mudguard: a long blade whose sides reach furthest down at the fork
    R = []; ry = garis([(60, .288), (66, .2955), (80, .3005), (95, .3035), (120, .3115), (145, .314), (165, .305), (179, .297)]); wy = garis([(60, .010), (64, .030), (72, .043), (90, .049), (120, .050), (150, .046), (172, .038), (179, .024)]); dy = garis([(60, .004), (66, .012), (80, .030), (100, .060), (118, .066), (135, .040), (165, .026), (179, .012)])
    for q in [60, 62, 65, 70, 76, 83, 90, 97, 104, 111, 118, 126, 134, 142, 150, 158, 166, 173, 179]:
        a, r, w, d = np.radians(q), ry(q), wy(q), dy(q); t = np.array([-1, -1, -.93, -.62, -.12, 0, .12, .62, .93, 1, 1]); e = np.array([1, .45, .16, .045, 0, .0, 0, .045, .16, .45, 1]); luar_ = [(w * b, r - d * c - (.004 if abs(b) > .1 else 0)) for b, c in zip(t, e)]; R.append([(c, AD[0] + g * np.sin(a), AD[1] + g * np.cos(a)) for c, g in luar_ + [(c * .93, g - .003) for c, g in reversed(luar_)]])
    kulit(R, HITAMCAT, 'spatbor')

# ---------- headlamp cowl and screen ----------
def kepala():
    B = [((.056, .693, .455), (.050, .694, .50), (.028, .691, .54), (0, .690, .555)),  # rows from below: rear edge, middle, edge of the lamp, middle line
         ((.070, .725, .441), (.062, .717, .505), (.030, .716, .567), (0, .714, .579)),
         ((.090, .762, .423), (.080, .745, .490), (.056, .745, .552), (0, .750, .590)),
         ((.113, .803, .399), (.104, .787, .465), (.080, .779, .520), (0, .792, .592)),
         ((.125, .845, .367), (.119, .830, .425), (.097, .819, .484), (0, .828, .583)),
         ((.122, .884, .354), (.119, .871, .400), (.107, .861, .455), (0, .866, .552))]
    C = [B[-1], ((.117, .902, .350), (.111, .895, .400), (.095, .880, .450), (0, .884, .535)), ((.110, .915, .354), (.098, .908, .405), (.080, .897, .442), (0, .902, .495)), ((.092, .915, .380), (.080, .910, .42), (.05, .905, .445), (0, .904, .455))]
    P = [[np.array(q) for q in r] for r in B + C[1:]]; sis = lambda r, n=5: kurva([r[0], r[1], r[2]], n)  # the side of a row
    halus_baris = lambda rows, k: np.array([kurva([r[i] for r in rows], k) for i in range(len(rows[0]))]).transpose(1, 0, 2)
    S = halus_baris([sis(r, 4) for r in P], 2); n = 2  # rows between the given ones
    warna = [(0, 2 * n, 0, 9, CAT), (2 * n, 5 * n, 0, 9, HITAMCAT), (5 * n, 8 * n, 0, 9, HITAMCAT)]
    def di(u, v): i, j = min(int(u), len(S) - 2), min(int(v), 7); a, b = u - i, v - j; return (S[i, j] * (1 - b) + S[i, j + 1] * b) * (1 - a) + (S[i + 1, j] * (1 - b) + S[i + 1, j + 1] * b) * a
    kilat = np.array([[di(a + (b - a) * q, v) + [.0016, .0012, .0008] for q in (0, .5, 1)] for v, a, b in zip(np.linspace(0, 6.4, 10), np.linspace(11.0, 7.3, 10), np.linspace(15.2, 7.7, 10))])  # one plain red flash that runs back from beside the lamp
    for s in (1, -1):
        for a, b, c, d, w in warna: lembar(S[a:b + 1, c:d] * [s, 1, 1], w, .004, 'topeng', luar=(0, .80, .42))
        lembar(kilat * [s, 1, 1], CAT, .001, 'topeng', luar=(0, .80, .42))
        for x, y, z in ((.120, .838, .414),): baut([(s * x, y, z)], .0085)
    D = halus_baris([[r[2] + (r[3] - r[2]) * t + np.array([0, 0, .001 * [2, 4, 9, 15, 16, 11, 9, 7, 5][i] * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 5)] for i, r in enumerate(P)], 2); utuh = lambda G: np.concatenate([G, (G * [-1, 1, 1])[:, -2::-1]], 1)
    for i, t in ((-1, .6), (0, 1), (1, .7), (2, .3)): D[5 * n + i] += np.array([0, -.014, .004])[None] * (t * np.interp(np.arange(5), [0, 2, 4], [0, 1, 0]))[:, None]  # the upper edge of the lamp dips on both sides of the middle
    lembar(utuh(D[:n + 1]), CAT, .004, 'topeng', luar=(0, .80, .42)); lembar(utuh(D[5 * n:]), HITAMCAT, .004, 'topeng', luar=(0, .80, .42))
    # the lamp: a clear lens in a black rim over a bright reflector
    L = utuh(D[n:5 * n + 1]).copy(); 
    lembar(L, KILAP, .004, 'rim_lampu', luar=(0, .80, .42)); M = L.copy()
    for i, j, t in ((0, 1, .16), (-1, -2, .16)): M[:, i] += (M[:, j] - M[:, i]) * t
    for i, j, t in ((0, 1, .45), (-1, -2, .30)): M[i] += (M[j] - M[i]) * t
    M[:, :, 2] += .003; M[:, 0, 0] += .001; M[:, -1, 0] -= .001
    f = .5 + .5 * np.cos(np.arange(M.shape[1]) * 2.1)[None] * np.cos(np.arange(M.shape[0]) * 1.7)[:, None]; p = lembar(M, BENING, .003, 'lampu', luar=(0, .80, .42)); k = M.shape[0] * M.shape[1]; p['mat'][:k, :3] *= (.62 + .38 * f).reshape(-1, 1)  # light and dark facets of the reflector
    # the screen: a dark plate with two folds; its lower edge reaches down beside the middle
    T = [[(.094, .980, .400), (.088, .950, .425), (.080, .918, .445), (.070, .906, .464)], [(.070, .984, .425), (.066, .952, .458), (.060, .908, .494), (.052, .866, .518)], [(.040, .985, .445), (.038, .946, .487), (.034, .898, .525), (.028, .858, .5475)], [(0, .983, .456), (0, .944, .499), (0, .897, .538), (0, .871, .557)]]
    T = np.array([kurva(q, 2) for q in T]); T = np.concatenate([T, (T * [-1, 1, 1])[-2::-1]]) + [0, -.004, .002]; lembar(T, (.018, .019, .023, .09, 0), .003, 'kaca', KILAP, luar=(0, .85, .30))
    for s in (1, -1): [putar((s * x, y, z), (s * .45, .55, .8), [(0, .0055), (.003, .0045), (.003, 1e-9)], BAJA, 7, 'baut') for x, y, z in ((.074, .929, .4605), (.047, .882, .517))]
    kotak((0, .78, .44), (.10, .12, .09), 0, HITAM, .01); kotak((0, .705, .47), (.12, .03, .08), 0, PLASTIK, .008); putar((0, .665, .445), (0, 0, 1), [(-.02, .02), (-.01, .033), (.012, .034), (.016, .028), (.016, 1e-9)], RANGKA, 14, 'klakson')
    lempeng(bulat([(.545, .690), (.60, .668), (.602, .662), (.545, .683)], .002), -.03, .03, PLASTIK, .001, 'pelat')

# ---------- side panels ----------
SAYAP = muka([(.389, .561, .114), (.13, .587, .112), (.335, .655, .098), (.25, .69, .092), (.16, .645, .098), (.30, .60, .128), (.23, .67, .110), (.35, .53, .118), (.28, .46, .126), (.22, .52, .130), (.10, .50, .125), (-.05, .485, .114), (.02, .45, .125), (.18, .40, .126), (.10, .40, .134), (.14, .30, .136), (.09, .21, .128), (.20, .30, .098), (.24, .29, .070), (.20, .20, .092), (.30, .192, .006), (.26, .23, .044), (.27, .19, .040)])
SISI_B = muka([(-.05, .60, .072), (-.05, .55, .104), (-.05, .485, .114), (.05, .60, .088), (.13, .60, .108), (.05, .54, .122), (.16, .575, .118), (-.2, .69, .098), (-.05, .68, .080), (-.09, .64, .066), (-.2, .63, .104), (-.2, .57, .122), (-.2, .535, .120), (-.4, .70, .106), (-.4, .64, .126), (-.4, .585, .120), (-.55, .765, .098), (-.55, .70, .114), (-.55, .645, .104), (-.66, .81, .086), (-.68, .775, .098), (-.66, .725, .092), (-.76, .885, .056), (-.75, .83, .076), (-.73, .77, .080), (-.855, .89, .012), (-.80, .84, .052)])
def badan():
    # red wing, strut and belly in one piece, with the window over the cylinder
    W = [(-.060, .485, .004), (.055, .530), (.170, .575, .006), (.125, .612, .008), (.155, .645, .02), (.205, .680, .02), (.255, .690, .02), (.300, .686, .01), (.337, .669, .003), (.334, .642, .015), (.387, .566, .005), (.380, .542, .006), (.352, .513), (.318, .487), (.285, .457, .01), (.225, .425), (.176, .402, .015), (.164, .378, .015), (.195, .335, .02), (.248, .272), (.303, .197, .004), (.288, .186, .006), (.200, .184), (.100, .187, .01), (.083, .205, .01), (.087, .226, .008), (.118, .243, .015), (.135, .275, .02), (.133, .325, .02), (.110, .372), (.080, .402), (.030, .433)]
    J = [(.055, .482, .008), (.100, .516, .01), (.155, .547, .015), (.198, .560, .01), (.213, .585, .01), (.201, .640, .004), (.240, .618, .01), (.268, .582, .012), (.262, .558, .015), (.200, .506), (.150, .466, .01), (.108, .449, .012)]
    panel(W, SAYAP, CAT, .007, [J], nama='sayap')
    # body from the floor to the tail: black, its front end and one plain stripe red
    B0 = [(-.235, .566), (-.12, .528), (.0, .553), (.105, .566), (.166, .580, .004), (.125, .607, .004)]
    A = [(-.857, .892, .003), (-.785, .884), (-.72, .862), (-.66, .806, .01), (-.60, .784), (-.50, .742), (-.42, .703), (-.25, .688), (-.072, .684, .012), (-.094, .645, .02), (-.075, .610, .02), (-.030, .590, .02), (.03, .594), (.125, .608, .004), (.040, .586), (-.070, .557), (-.180, .580), (-.300, .632, .003), (-.215, .556), (-.130, .512), (-.190, .531, .008), (-.300, .553), (-.400, .574), (-.462, .583, .01), (-.500, .600), (-.560, .648), (-.640, .705), (-.700, .744), (-.735, .768), (-.765, .803), (-.805, .846)]
    M = [(.125, .609, .004), (.168, .577, .004), (.055, .533), (-.062, .488, .004), (-.130, .511), (-.215, .5555), (-.300, .632, .003), (-.180, .5795), (-.070, .5565), (.040, .5855)]
    G = [(-.665, .757, .004), (-.600, .731), (-.500, .677), (-.400, .610), (-.330, .572, .004), (-.420, .604), (-.520, .665), (-.610, .722)]
    panel(A, SISI_B, HITAMCAT, .006, [G], b=.003, nama='badan'); panel(M, SISI_B, CAT, .006, b=.003, nama='badan'); panel(G, SISI_B, CAT, .006, b=.0015, r=.006, nama='badan')
    # seams and folds: a light edge along the tail, the shadow line of the panel over the lamp
    for s in (1, -1):
        baut([(s * .114, .586, .130), (s * .0615, .733, .318), (s * .126, .213, .135)], .0095); baut([(s * .124, .515, -.052)], .006)
        # matt cover over the frame triangle
        panel([(-.355, .552, .008), (-.20, .527), (-.10, .492), (-.062, .470, .008), (-.115, .424, .015), (-.165, .404, .015), (-.215, .410, .012), (-.26, .455)], muka([(-.35, .55, .098), (-.2, .53, .104), (-.1, .47, .108), (-.2, .46, .116), (-.16, .405, .102), (-.28, .50, .106)]), PLASTIK, .006, nama='tutup_samping', sisi=(s,))
        # frame rail under the tail
        X.pita([(-.462, .588, -.505, .588, s * .092), (-.36, .512, -.400, .487, s * .098), (-.24, .425, -.275, .382, s * .104), (-.185, .405, -.205, .355, s * .108)], .026, RANGKA, .005, nama='rangka'); baut([(s * .1, .485, -.375), (s * .104, .452, -.336)], .009)
    # cover of the frame between the knees: narrow on top, wide below
    S = [(-.040, .597, .588, .024, .060), (-.02, .608, .588, .032, .078), (.03, .629, .594, .036, .092), (.08, .660, .600, .038, .102), (.13, .686, .612, .039, .105), (.17, .704, .640, .040, .100), (.215, .727, .672, .041, .094), (.255, .758, .682, .040, .090), (.280, .787, .683, .036, .083), (.300, .800, .680, .033, .076), (.325, .801, .672, .030, .068), (.348, .784, .690, .027, .060), (.368, .745, .715, .022, .046)]
    kulit([[(x, y, z) for x, y in bulat([(-wb, b), (-wb * .98, b + .3 * (t - b)), (-wt, t - .008), (-wt * .7, t), (wt * .7, t), (wt, t - .008), (wb * .98, b + .3 * (t - b)), (wb, b)], .008, 2)] for z, t, b, wt, wb in S], ABU, 'punggung')
    [lempeng([(z, y - .012), (z - .006, y + .006), (z + .012, y + .004), (z + .020, y - .004)], -.030, .030, PLASTIK, .001, 'punggung') for z, y in ((.150, .698), (.166, .706), (.182, .714), (.198, .722))]
    # what lies between the panels: air box, tank, belly
    kotak((0, .590, .10), (.13, .07, .24), -28, HITAM, .01); kotak((0, .63, -.29), (.15, .10, .36), 0, HITAM, .01); pipa([(0, .755, .32, .028), (0, .64, .19, .028), (0, .53, .02, .03), (0, .47, -.12, .03)], RANGKA, 10, 'rangka')
    R = [[(x, y, z) for x, y, z in ((-.112, .19, .10), (-.106, .186, .16), (-.07, .183, .235), (0, .182, .296), (.07, .183, .235), (.106, .186, .16), (.112, .19, .10))], [(-.100, .245, .125), (-.094, .25, .165), (-.060, .255, .215), (0, .245, .262), (.060, .255, .215), (.094, .25, .165), (.100, .245, .125)]]; lembar(R, PLASTIK, .004, 'perut', luar=(0, .24, .05))
    # oil cooler ahead of the head, its fins across
    kotak((0, .612, .372), (.20, .078, .034), 14, (.03, .03, .032, .45, .5), .003, 'pendingin'); [kotak((0, .585 + i * .0135, .365 + i * .0034), (.176, .005, .052), 14, (.16, .16, .165, .4, .6), .001, 'pendingin') for i in range(5)]; [kotak((s * .099, .612, .372), (.014, .084, .050), 14, MESIN, .004, 'pendingin') for s in (1, -1)]
    [selang([(s * .085, .588, .372), (s * .082, .54, .335), (s * .066, .46, .275), (s * .050, .39, .215)], .0065, KARET, 6) for s in (1, -1)]

# ---------- tail, lamp, rear mudguard, grab rail ----------
def ekor():
    # deck between the two sides behind the seat, and the floor below it
    K = [(-.60, .775, .070), (-.68, .820, .074), (-.72, .860, .068), (-.785, .882, .048), (-.852, .890, .012)]; lembar([[(x, y + e, z) for x, e in ((-w, 0), (-w * .5, .004), (0, .006), (w * .5, .004), (w, 0))] for z, y, w in K], HITAMCAT, .003, 'dek', luar=(0, .3, -.7))
    K = [(-.40, .600, .110), (-.50, .625, .100), (-.60, .690, .092), (-.68, .738, .082), (-.74, .775, .068)]; kulit([[(x, y, z) for x, y in ((-w, b), (w, b), (w, b + .03), (-w, b + .03))] for z, b, w in K], PLASTIK, 'kolong')
    # lamp: a keel in the middle that leans back, red; clear with amber on both sides
    A = [(0, .876, -.849), (.018, .866, -.836), (.036, .851, -.815), (.062, .818, -.775), (.077, .772, -.733)]; B = [(0, .776, -.812), (.018, .773, -.799), (.036, .771, -.781), (.060, .768, -.754), (.076, .765, -.731)]; A, B = np.array(A), np.array(B)
    G = np.array([A + (B - A) * t + np.array([0, 0, -.010 * np.sin(np.pi * t)]) * np.array([[1], [1], [1], [.6], [0]]) for t in np.linspace(0, 1, 6)]); G = np.concatenate([(G * [-1, 1, 1])[:, :0:-1], G], 1); merah = np.concatenate([np.tile(MERAH, (1, 1))])
    lembar(G, BENING, .004, 'lampu_belakang', luar=(0, .82, -.70)); d = np.array([0, 0, -.0022]); lembar(G[:, 2:7] + d, MERAH, .002, 'lampu_belakang', luar=(0, .82, -.70))
    for s in (1, -1): q = (G[1:4, 7:9] if s > 0 else G[1:4, 0:2]) + np.array([s * .0012, 0, -.0014]); lembar(q, AMBER, .001, 'sein', luar=(0, .82, -.70))
    # long blade of the mudguard, with the bracket of the plate
    M = [(-.660, .752, .704, .066), (-.715, .762, .704, .072), (-.762, .757, .695, .074), (-.792, .722, .670, .073), (-.822, .692, .642, .072), (-.870, .653, .605, .070), (-.920, .608, .570, .066), (-.965, .565, .541, .058), (-1.000, .536, .525, .046), (-1.018, .5245, .5195, .032)]
    kulit([[(-w, b, z + .012), (-w, b + .62 * (t - b), z + .003), (-w * .82, t - .004, z), (-w * .3, t, z), (w * .3, t, z), (w * .82, t - .004, z), (w, b + .62 * (t - b), z + .003), (w, b, z + .012), (w * .9, b + .004, z + .012), (w * .85, b + .5 * (t - b), z + .006), (-w * .85, b + .5 * (t - b), z + .006), (-w * .9, b + .004, z + .012)] for z, t, b, w in M], PLASTIK, 'spatbor_belakang')
    kotak((0, .683, -.858), (.10, .018, .055), -30, PLASTIK, .004); kotak((0, .640, -.893), (.05, .022, .02), -40, PLASTIK, .004); kotak((0, .6415, -.902), (.042, .016, .008), -40, MERAH, .002)
    # grab rail: a flat plate on each side that stands up behind the seat, joined at the back
    f = muka([(-.655, .806, .088), (-.70, .84, .086), (-.70, .898, .078), (-.755, .872, .074), (-.745, .915, .070), (-.808, .936, .046)]); P = [(-.812, .937, .004), (-.760, .926), (-.712, .908), (-.700, .893), (-.672, .845), (-.648, .806, .004), (-.700, .833, .02), (-.752, .868, .02)]
    panel(P, f, KILAP, .012, b=.003, h=.04, nama='behel', belakang=KILAP); panel([(-.800, .926, .003), (-.758, .914), (-.728, .892), (-.690, .846), (-.664, .819, .003), (-.704, .843), (-.750, .876)], lambda Q: f(Q) + .0012, ABU, .003, b=.001, r=.006, h=.04, nama='behel')
    T = np.linspace(-1, 1, 9); kulit([[(x, y + e, z + g) for e, g in ((.004, -.004), (.006, .012), (-.003, .040), (-.011, .036), (-.014, .006), (-.010, -.004))] for t in T for x, y, z in [(.050 * t, .936 - .003 * t * t, -.812 + .008 * t * t)]], KILAP, 'behel')

# ---------- seat ----------
def jok():
    top = garis([(-.700, .868), (-.694, .888), (-.680, .899), (-.660, .904), (-.635, .901), (-.60, .888), (-.55, .872), (-.50, .860), (-.455, .849), (-.42, .834), (-.38, .817), (-.34, .805), (-.29, .795), (-.24, .788), (-.18, .784), (-.12, .782), (-.085, .777), (-.062, .764), (-.042, .742), (-.028, .718), (-.022, .708)]); bot = garis([(-.700, .858), (-.66, .826), (-.60, .792), (-.50, .748), (-.42, .714), (-.34, .701), (-.20, .696), (-.08, .694), (-.04, .699), (-.022, .703)]); wid = garis([(-.700, .050), (-.692, .066), (-.675, .082), (-.65, .093), (-.60, .106), (-.52, .117), (-.44, .120), (-.36, .124), (-.26, .128), (-.18, .122), (-.11, .108), (-.07, .094), (-.045, .080), (-.022, .062)])
    zz = [-.700, -.694, -.683, -.667, -.645, -.615, -.58, -.54, -.50, -.465, -.44, -.41, -.375, -.335, -.29, -.24, -.19, -.14, -.10, -.075, -.055, -.040, -.029, -.022]; n = 22; a = np.arange(n) * 2 * np.pi / n + np.pi / n; cs, sn = np.cos(a), np.sin(a); R = []
    for z in zz: t, b, w = top(z), bot(z), wid(z); c = b + .42 * (t - b); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.7), c - (c - b) * np.abs(sn) ** .7); x = w * np.sign(cs) * np.where(sn > 0, np.abs(cs) ** (2 / 2.7), np.abs(cs) ** (2 / 3)); x = x * (1 - .10 * np.clip((c - y) / max(c - b, 1e-6), 0, 1)); R.append(np.column_stack([x, y, np.full(n, z)]))
    kulit(R, JOK, 'jok'); kulit([[(x, y, z) for x, y in ((-w, .680), (w, .680), (w, .706), (-w, .706))] for z, w in ((-.42, .088), (-.2, .092), (-.07, .070), (-.045, .055))], PLASTIK, 'jok')

# ---------- swing arm, foot rests, chain, stands ----------
def rangka():
    for s in (1, -1):
        X.pita([(-.16, .318, -.16, .262, s * .070), (-.30, .325, -.30, .268, s * .088), (-.45, .315, -.45, .264, s * .098), (-.708, .313, -.704, .263, s * .098)], .020, RANGKA, .004, nama='lengan'); putar((s * .099, *AB), (s, 0, 0), [(0, .015), (.007, .015), (.007, .009), (.014, .0085), (.014, 1e-9)], ALU, 9); kotak((s * .096, AB[0], AB[1] - .068), (.012, .030, .014), 0, BAJA, .002)
        # bright plate behind the engine with the pivot, the passenger's bracket, its folded peg and two stays
        lempeng(bulat([(-.232, .354), (-.150, .415), (-.112, .419), (-.108, .398), (-.130, .350), (-.176, .332), (-.180, .300), (-.170, .262), (-.185, .238), (-.214, .240), (-.216, .30)], .010), s * .104, s * .122, ALU, .004, 'pijakan'); baut([(s * .122, .392, -.150), (s * .122, .291, -.198), (s * .122, .252, -.194)], .0095)
        lempeng(bulat([(-.360, .402), (-.340, .398), (-.262, .352), (-.238, .312), (-.250, .302), (-.300, .318), (-.330, .345)], .006), s * .112, s * .124, ALU, .003, 'pijakan_belakang'); lempeng(bulat([(-.300, .366), (-.284, .366), (-.254, .316), (-.268, .308)], .004), s * .123, s * .127, RANGKA, .001, 'pijakan_belakang'); baut([(s * .125, .356, -.280), (s * .125, .309, -.252)], .008)
        pipa([(s * .098, .480, -.375, .009), (s * .108, .405, -.420, .0075)], RANGKA, 7); pipa([(s * .100, .450, -.337, .008), (s * .110, .400, -.415, .007)], RANGKA, 7); kotak((s * .112, .402, -.424), (.024, .036, .030), -30, RANGKA, .004); pipa([(s * .118, .398, -.428, .010), (s * .120, .425, -.442, .0095), (s * .120, .478, -.470, .008)], ALU, 7, 'pijakan_belakang')
        # rider's peg
        pipa([(s * .12, .318, -.163, .011), (s * .150, .318, -.163, .013), (s * .153, .318, -.163, .0165), (s * .228, .320, -.165, .0155), (s * .233, .320, -.165, .010)], KARET, 9, 'pijakan'); kotak((s * .138, .316, -.163), (.026, .032, .034), 0, ALU, .004)
    pipa([(-.105, .300, -.172, .018), (.105, .300, -.172, .018)], RANGKA, 10); pipa([(-.09, *AB, .010), (.09, *AB, .010)], BAJA, 8); kotak((0, .295, -.315), (.17, .05, .05), 0, RANGKA); kotak((0, .40, -.17), (.17, .10, .06), 20, RANGKA, .008)
    # brake pedal, a broad bent strip in bare metal; shift lever on the left
    P = [(-.205, .262), (-.190, .222), (-.150, .196), (-.095, .190), (-.066, .206), (-.045, .238), (-.010, .258), (.022, .264)]; q = kurva(P, 2); w = np.interp(np.arange(len(q)), [0, 6, 10, 14], [.011, .015, .011, .006]); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; e = np.column_stack([-d[:, 1], d[:, 0]]) * w[:, None]; xx = np.interp(np.arange(len(q)), [0, 5, 14], [.128, .140, .176]); kulit([[(-x + h, *(p + s * n)[::-1]) for h, s in ((-.004, -1), (-.004, 1), (.004, 1), (.004, -1))] for x, p, n in zip(xx, q, e)], ALU, 'pedal'); pipa([(-.166, .270, .014, .006), (-.194, .270, .016, .006)], KARET, 6, 'pedal')
    pipa([(.112, .262, -.135, .008), (.134, .258, -.100, .0065), (.140, .246, -.040, .006), (.140, .240, .004, .006)], ALU, 7, 'pedal'); pipa([(.138, .240, .004, .0075), (.176, .240, .006, .0075)], KARET, 7, 'pedal'); pipa([(.136, .262, -.185, .008), (.138, .268, -.225, .0065), (.140, .300, -.262, .007)], ALU, 7, 'pedal')
    # chain and sprockets, open as on the bike in the photographs; shock absorber
    rantai(((AB[0], AB[1], .080), (.300, -.125, .030), .078)); putar((.074, *AB), (1, 0, 0), [(0, .030), (0, .078), (.006, .078), (.006, .030)], BAJA, 26, 'gir')['roda'] = AB; putar((.060, *AB), (1, 0, 0), [(0, .046), (.014, .046), (.018, .040), (.022, .040), (.022, 1e-9)], MESIN, 16, 'gir')['roda'] = AB
    for i in range(5): a = i * 2 * np.pi / 5; putar((.080, AB[0] + .054 * np.sin(a), AB[1] + .054 * np.cos(a)), (1, 0, 0), [(0, .012), (.0008, .012), (.0008, 1e-9)], HITAM, 8, 'gir')['roda'] = AB
    A, B = np.array([0, .515, -.245]), np.array([0, .325, -.300]); pipa([(*A, .015), (*(A * .5 + B * .5), .015), (*(A * .49 + B * .51), .008), (*B, .008)], MESIN, 8); d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*(A + (B - A) * (.12 + .74 * a) + .030 * (u * np.cos(b) + v * np.sin(b))), .0055) for a, b in ((t, t * 6 * 2 * np.pi) for t in np.linspace(0, 1, 37))], (.30, .012, .012, .4, .2), 4, 'per')
    # inner mudguard ahead of the rear tyre, small parts at the right
    R = []
    for a in np.radians(np.linspace(46, 8, 9)): r = np.interp(np.degrees(a), [8, 40, 86], [.306, .303, .300]); w = .058 * np.interp(np.degrees(a), [8, 20, 38, 46], [.85, 1, 1, .8]); t = np.linspace(-1, 1, 7); L = [(w * b, r - .030 * abs(b) ** 3) for b in t]; R.append([(c, AB[0] + d_ * np.sin(a), AB[1] + d_ * np.cos(a)) for c, d_ in L + [(c * .95, d_ - .004) for c, d_ in reversed(L)]])
    kulit(R, PLASTIK, 'spatbor_dalam'); putar((-.100, .385, -.312), (0, 1, 0), [(0, .0005), (0, .016), (.036, .018), (.037, .020), (.046, .020), (.05, .016), (.05, 1e-9)], (.32, .30, .26, .35, 0), 10, 'minyak_rem'); selang([(-.100, .385, -.312), (-.10, .35, -.30), (-.104, .32, -.255)], .0038, KARET); selang([(-.09, .345, -.70), (-.098, .36, -.58), (-.098, .345, -.40), (-.098, .355, -.27)], .0036, KARET)
    pipa([(-.112, .285, -.225, .0055), (-.116, .235, -.198, .0055)], BAJA, 6)
    # side stand, folded back; the feet of the centre stand
    pipa([(.095, .225, -.160, .012), (.118, .205, -.215, .010), (.124, .200, -.395, .009)], RANGKA, 8); kotak((.126, .198, -.405), (.028, .011, .040), 0, RANGKA); pipa([(.06, .20, -.15, .010), (.085, .185, -.26, .009), (.088, .19, -.38, .009)], RANGKA, 7); pipa([(-.06, .20, -.15, .010), (-.070, .185, -.26, .009), (-.070, .19, -.36, .009)], RANGKA, 7); kotak((0, .215, -.145), (.18, .035, .04), 0, RANGKA)

# ---------- engine: one air and oil cooled cylinder that leans far forward, gold covers ----------
def mesin():
    lempeng(bulat([(-.150, .350), (-.110, .395), (.030, .425), (.120, .365), (.150, .300), (.130, .225), (.070, .195), (-.120, .205), (-.150, .260)], .02), -.095, .095, MESIN, .01, 'karter')
    P = bulat([(-.100, .350), (-.080, .395), (-.030, .418), (.022, .418), (.058, .385), (.098, .362), (.122, .330), (.130, .280), (.112, .238), (.070, .205), (.000, .203), (-.060, .212), (-.098, .228), (-.106, .285)], .022, 4); lempeng(P, -.092, -.128, EMAS, .008, 'tutup_mesin', False); baut([(-.1285, yy, zz) for zz, yy in ciut(P, .008)[::5]], .0062, BAJA, .005)
    putar((-.124, .322, -.024), (-1, 0, 0), [(0, .086), (.016, .084), (.026, .079), (.030, .070), (.0285, .064), (.0285, .060), (.036, .056), (.038, .030), (.0385, 1e-9)], EMAS, 30, 'kopling'); putar((-.124, .296, .072), (-1, 0, 0), [(0, .056), (.010, .055), (.017, .049), (.018, .036), (.022, .033), (.023, 1e-9)], EMAS2, 26, 'pompa'); putar((-.124, .222, .038), (-1, 0, 0), [(0, .034), (.020, .034), (.026, .030), (.027, .020), (.030, .017), (.030, 1e-9)], EMAS, 20, 'saringan'); baut([(-.146, .222 + .030 * np.sin(a), .038 + .030 * np.cos(a)) for a in np.radians([75, 195, 315])], .0055, BAJA, .007)
    putar((-.158, .325, -.026), (-1, 0, 0), [(0, .021), (.010, .020), (.014, .014), (.014, 1e-9)], EMAS, 16, 'kopling'); pipa([(-.166, .328, -.030, .011), (-.166, .385, -.034, .0115), (-.160, .405, -.035, .0115)], EMAS, 9, 'kopling'); pipa([(-.160, .405, -.035, .006), (-.150, .425, -.036, .006)], BAJA, 6)  # clutch arm in its housing
    putar((-.126, .243, -.056), (-1, 0, 0), [(0, .012), (.0015, .012), (.0015, 1e-9)], HITAM, 12, 'kaca_oli')
    # kick starter
    putar((-.110, .285, -.128), (-1, 0, 0), [(0, .020), (.010, .020), (.014, .026), (.028, .026), (.032, .020), (.032, 1e-9)], KARET, 14, 'engkol'); K = kurva([(-.134, .290, -.126), (-.134, .345, -.122), (-.134, .410, -.116), (-.136, .470, -.090), (-.139, .505, -.064)], 3); pipa(np.column_stack([K, np.interp(np.arange(len(K)), [0, 12], [.0095, .0065])]), RANGKA, 7, 'engkol'); pipa([(-.139, .503, -.066, .008), (-.141, .512, -.050, .0095), (-.148, .540, -.006, .0095), (-.148, .542, -.002, .006)], KARET, 8, 'engkol')
    # left side: gold generator cover, black sprocket cover
    P = bulat([(-.055, .395), (.030, .410), (.075, .370), (.095, .315), (.085, .250), (.040, .215), (-.040, .218), (-.070, .27), (-.072, .34)], .025, 4); lempeng(P, .092, .118, EMAS, .008, 'tutup_mesin', False); putar((.115, .310, .010), (1, 0, 0), [(0, .083), (.018, .081), (.028, .074), (.030, .050), (.027, .046), (.027, .030), (.031, .026), (.032, 1e-9)], EMAS, 28, 'magnet'); lempeng([(-.003, .3105), (.023, .3105), (.023, .3085), (-.003, .3085)], .1465, .1476, EMAS2, .0003, 'magnet', False); baut([(.118, yy, zz) for zz, yy in ciut(P, .008)[::6]], .0062, BAJA, .005)
    lempeng(bulat([(-.185, .325), (-.150, .378), (-.085, .390), (-.068, .34), (-.068, .27), (-.090, .235), (-.150, .240), (-.180, .27)], .022, 4), .092, .116, MESIN, .008, 'tutup_gir', False); baut([(.116, .365, -.105), (.116, .258, -.110), (.116, .30, -.168)], .006)
    # cylinder and head: h along the cylinder, f across it
    a = 50; c, s_ = np.cos(np.radians(a)), np.sin(np.radians(a)); d = lambda h, f=0, xx=0: (xx, .372 + h * c - f * s_, .048 + h * s_ + f * c); SIRIP = (.020, .020, .021, .5, .35)
    kotak(d(.05), (.125, .125, .112), a, SIRIP, .006, 'silinder'); [kotak(d(.030 + i * .0125), (.156, .0042, .142), a, SIRIP, .001, 'sirip') for i in range(7)]; [kotak(d(.128 + i * .0125), (.160, .0042, .146), a, SIRIP, .001, 'sirip') for i in range(4)]; kotak(d(.145), (.140, .075, .125), a, SIRIP, .006, 'kepala_silinder'); kotak(d(.196), (.150, .030, .136), a, EMAS2, .006, 'kepala_silinder'); lempeng(bulat([(d(.208, -.064)[2], d(.208, -.064)[1]), (d(.208, .064)[2], d(.208, .064)[1]), (d(.236, .052)[2], d(.236, .052)[1]), (d(.226, 0)[2], d(.226, 0)[1]), (d(.236, -.052)[2], d(.236, -.052)[1])], .010), -.070, .070, EMAS, .008, 'tutup_klep')
    baut([(s * .076, *d(.196, f)[1:]) for s in (1, -1) for f in (-.05, 0, .05)], .0065); putar(d(.17, -.02, -.072), (-1, 0, 0), [(0, .018), (.012, .017), (.016, .012), (.016, 1e-9)], EMAS, 12); putar(d(.12, 0, .070), (1, 0, 0), [(0, .024), (.010, .023), (.013, .016), (.013, 1e-9)], MESIN, 14); kotak(d(.175, .072), (.075, .045, .030), a, EMAS2, .005)
    # carburettor behind the head, its hose to the air box
    putar((0, .545, .085), (0, .25, -1), [(-.04, .021), (0, .021), (.004, .030), (.050, .030), (.054, .024), (.11, .026)], KARET, 12, 'karburator'); kotak((0, .505, .050), (.050, .055, .045), 0, BAJA, .008, 'karburator'); putar((0, .545, .055), (0, 1, .1), [(0, .022), (.035, .022), (.040, .017), (.040, 1e-9)], MESIN, 14, 'karburator'); selang([(-.03, .50, .05), (-.07, .47, .02), (-.07, .44, -.02)], .0045, KARET); selang([d(.18, -.03, -.05), (-.06, .60, .16), (-.03, .62, .10)], .0042, KARET)

# ---------- exhaust: header under the engine, oval silencer on the right with a pointed end cap ----------
def knalpot():
    P = kurva([(-.020, .445, .262), (-.028, .422, .276), (-.034, .375, .262), (-.036, .310, .232), (-.044, .240, .190), (-.058, .192, .130), (-.074, .178, .07), (-.080, .176, -.08), (-.090, .177, -.22), (-.112, .190, -.285), (-.134, .225, -.355), (-.143, .240, -.385)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 23, 27, 33], [.0165, .0165, .020, .0235])]), (.020, .019, .020, .5, .4), 10, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(0, .028), (.008, .028), (.008, .016)], BAJA, 10)
    A, B = np.array([-.149, .243, -.382]), np.array([-.173, .437, -.732]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u = u * -np.sign(u[0]); v = np.cross(u, d); v = v * np.sign(v[1])
    O = lambda t, w, h, miring=0, n=24: [A + d * (t + miring * q) + u * p + v * q for p, q in cincin(w, h, n, 2.25)]  # miring: the end slants, its upper side further along
    k = .16; kulit([O(-.022, .026, .028), O(-.012, .037, .045), O(0, .0405, .0495)], RANGKA, 'knalpot'); kulit([O(-.001, .042, .0515), O(.012, .042, .0515)], ALU, 'knalpot'); kulit([O(.010, .0410, .0502), O(l - .004, .0410, .0502, k)], KROM, 'knalpot'); kulit([O(l - .010, .0425, .0518, k), O(l + .006, .0425, .0518, k)], ALU, 'knalpot')
    kulit([O(l + .005, .0405, .0495, k), O(l + .020, .040, .049, k * 1.6), O(l + .050, .034, .043, k * 3.4), O(l + .074, .024, .033, k * 5.2), O(l + .080, .018, .026, k * 5.6)], KILAP, 'ujung_knalpot'); kulit([O(l + .072, .017, .024, k * 5.6), O(l + .0815, .0165, .0235, k * 5.6)], HITAM, 'ujung_knalpot')
    baut([tuple(A + d * t + u * .0415 + v * q) for t, q in ((.006, .026), (.006, -.026), (l - .002, .026), (l - .002, -.026))], .005, BAJA)
    lempeng(bulat([(-.545, .388), (-.470, .402), (-.455, .385), (-.448, .345), (-.515, .345)], .008), -.118, -.126, ALU, .002, 'gantungan'); putar((-.126, .382, -.476), (-1, 0, 0), [(0, .014), (.006, .014), (.006, .007), (.010, .007), (.010, 1e-9)], KARET, 12, 'gantungan')

# ---------- wear: a bike that is ridden every day ----------
# Broad wear (rust, soot, dust, fading) lies in the corner colours and in roughness and metalness, fine wear (scratches, specks, dust runs) in the picture. The picture is
# laid out anew: tread and chain smaller, below them a chart of the painted panels (seen from the side, both sides share it), lamp, silencer and one tile for all other parts.
# In those charts DASAR is "no change" and the corner colours are divided by it, so that a scratch can also be lighter than the colour under it.
NP, DASAR, SKALA, ZP, YP = 1024, .25, 455, -.87, .945  # picture size, neutral brightness (linear), pixels per metre and upper left corner (z, y) of the chart of the paint
PETAK = dict(cat=(0, 372, 800, 784), lampu=(808, 376, 1024, 536), kenalpot=(808, 544, 1024, 640), putih=(808, 652, 1024, 780), umum=(0, 792, 1024, 1024))
_T = np.random.default_rng(150).random((32, 32, 32))
def derau(P, h):  # smooth noise 0..1 with patches of h metres
    q = np.asarray(P, float) / h + 7.3; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _T[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32] * np.where(a, f[:, 0], 1 - f[:, 0]) * np.where(b, f[:, 1], 1 - f[:, 1]) * np.where(c, f[:, 2], 1 - f[:, 2])
    return r
def landai(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def petak_cat(V): return np.column_stack([(V[:, 2] - .6 * np.abs(V[:, 0]) * landai(.28, .42, V[:, 2]) - ZP) * SKALA + 4, (YP - V[:, 1]) * SKALA + PETAK['cat'][1] + 4])

def aus(L):
    b = np.column_stack([L['C'][:, :3], L['RM']]); sama = lambda *ms: np.any([np.abs(b - np.array(m)).max(1) < 2e-3 for m in ms], axis=0); q = sama(CAT, HITAMCAT) * 1 + ((np.abs(b[:, 3] - BENING[3]) < 1e-3) & (np.abs(b[:, 4] - BENING[4]) < 1e-3) & (L['V'][:, 2] > 0)) * 2
    t = np.repeat(q[L['F']].max(1), 3); _, i, j = np.unique(np.column_stack([L['F'].ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3); peta = t[i]  # a rim between paint and black plastic lies whole in the chart of the paint
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; UV0 = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy()
    polos = np.abs(UV0 - X.PUTIH).max(1) < 1e-6; ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m)
    n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1)
    # pieces: corners of one finish that hang together; hollow: how far the neighbours stand above a corner (dirt stays there), negative on edges (they are rubbed bare)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]; dada = np.random.default_rng(7).random(kep.max() + 1)[kep]
    cat, plastik, gelap = ini(CAT, HITAMCAT), ini(PLASTIK), ini(MESIN, RANGKA, (.020, .020, .021, .5, .35), (.03, .03, .032, .45, .5)); emas = ini(EMAS, EMAS2); logam = ini(ALU, BAJA, (.32, .30, .26, .35, 0)); tapak = ~polos & (UV0[:, 1] < .505); ban = ini(X.BAN); pelek = ini(PELEK); pipa_ = ini((.020, .019, .020, .5, .4)); krom = ini(KROM); redam = krom & (z < 0); tutup = ini(KILAP) & (z < -.70) & (x < -.12) & (y < .53)
    # black plastic turns grey where the sun reaches it; frame and castings lose their shine
    campur(plastik, landai(.45, .62, y) * landai(.1, .8, atas) * (.55 + .6 * n1), (.062, .061, .059), .8); campur(gelap, .35 + .3 * n1, (.030, .029, .028), .62); campur(ini(KILAP) & ~tutup & (z < 0), .3 + .4 * atas, (.032, .032, .032), .38)
    campur(emas, .20 + .20 * n1, (.23, .150, .070), .50, .5); campur(emas, landai(.02, .22, lek) * .75, (.045, .034, .022), .75, .2); campur(emas, landai(.05, .3, -lek) * .22, (.52, .40, .25)); campur(logam, .22 + .35 * n1, (.17, .165, .155), .58, .6); campur(ini(BAJA) & (dada < .4), .45 + .3 * n2, (.15, .062, .026), .85, .15)
    # header: rust from the cylinder down to the bend, then brown and road dirt; silencer dull; its end cap full of soot
    r = np.maximum(landai(-.05, .16, z), landai(.20, .30, y)); campur(pipa_, .45 + .55 * r, (.105, .048, .024), .82, .12); campur(pipa_, r * landai(.45, .75, n2), (.24, .092, .030), .92, .05); campur(pipa_, landai(.5, .8, n3) * .6, (.035, .022, .016), .9, .1); K[redam] = .34; campur(krom & ~redam, .15, (.35, .34, .33), .24)
    campur(tutup, landai(-.725, -.79, z) * .85 + .12, (.0065, .006, .0055), .95, 0)
    # seat: shiny and a little paler where the rider sits; grips and pegs rubbed grey at their ends
    jok_ = ini(JOK); q = np.exp(-((z + .20) / .105) ** 2 - (x / .085) ** 2) * landai(.2, .8, atas); q2 = np.exp(-((z + .47) / .08) ** 2 - (x / .08) ** 2) * landai(.2, .8, atas); campur(jok_, np.clip(.9 * q + .45 * q2, 0, 1), (.052, .049, .047), .36); campur(jok_, landai(.25, .02, atas) * .35 * n1, (.045, .040, .034), .8)
    karet = ini(KARET); campur(karet & (np.abs(x) > .15) & (y > .85), .55 * landai(.22, .30, np.abs(x)) + .2, (.042, .041, .040), .55); campur(karet & (np.abs(x) > .15) & (y < .40), .75, (.060, .055, .048), .7)
    # tyres: tread grey with dust, walls darker; brake dust on the wheels, most at the front, and on the feet of the fork
    campur(ban & tapak, .75, (.060, .056, .050), .97); campur(ban & ~tapak, .30 * kotor, (.042, .038, .033)); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(pelek, np.where(z > 0, .62, .42) * kotor * (.55 + .45 * landai(.09, .19, rr)), (.095, .070, .048), .8, .1)
    campur(ini(MESIN) & (z > .5) & (y < .46), landai(.46, .27, y) * .55 * kotor, (.095, .072, .050), .8, .1)
    # road dust, thicker the lower and on what faces up; chain oil round the chain
    bawah = landai(.52, .16, y); td = bawah * kotor * (.30 + .35 * atas); td = np.where(cat, landai(.50, .185, y) * kotor * .42 + (z > .4) * landai(.62, .40, y) * kotor * .5 + (z > .5) * (y < .72) * landai(.10, .02, np.abs(x)) * .06, td); td = np.where((z < -.7) & (y > .5) & (N[:, 1] < -.2), .55 * kotor, td); campur((cat | plastik | gelap | logam) & (rr > .23) | (plastik & (rr < .32)), td, DEBU, .85, 0); campur(emas, td * .5, DEBU, .75, .3); campur(redam | tutup, bawah * .12, DEBU)
    minyak = (x > .035) & (z < -.08) & (z > -.75) & (y > .19) & (y < .42) & (gelap | logam | plastik | pelek); campur(minyak, landai(.35, .7, n2) * .75, (.012, .009, .006), .34, .1)
    # edges of the paint rubbed to the primer in places
    campur(cat, landai(.24, .42, -lek) * landai(.56, .74, n2) * .55, (.12, .115, .11), .6)
    # the picture: old places move, plain parts get a place in a chart
    u, v = UV0.T; U = np.column_stack([u, v]); U[tapak, 1] = v[tapak] * .4; r_ = ~polos & ~tapak & (v < .69); U[r_] = np.column_stack([u[r_] - .31, v[r_] - .325]); c_ = ~polos & (v > .70); U[c_, 1] = .212 + (v[c_] - .705) / .21 * .146
    U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, (PETAK['putih'][1] + PETAK['putih'][3]) / 2 / NP]; kena = np.zeros(len(V), bool); U[peta == 1] = petak_cat(V[peta == 1]) / NP; assert (U[peta == 1] > [0, PETAK['cat'][1] / NP]).all() and (U[peta == 1] < [PETAK['cat'][2] / NP, PETAK['cat'][3] / NP]).all(); kena |= peta == 1
    lensa = peta == 2; x0, y0, x1, y1 = PETAK['lampu']; U[lensa] = np.column_stack([x0 + 108 + x[lensa] * 830, y0 + 6 + (.890 - y[lensa]) * 800]) / NP; terang = lensa & (B[:, 3] < .2); W[terang] = 1; K[terang], M[terang] = .07, 0
    a, b = np.array([-.149, .243, -.382]), np.array([-.173, .437, -.732]); d = (b - a) / np.linalg.norm(b - a); e = np.cross([1., 0, 0], d); e = e / np.linalg.norm(e) * np.sign(e[1] or 1); x0, y0, x1, y1 = PETAK['kenalpot']; q = V[redam] - a; U[redam] = np.column_stack([x0 + 6 + q @ d * 485, y0 + 48 - q @ e * 760]) / NP; kena |= redam
    umum = polos & (peta == 0) & ~redam & (plastik | gelap | emas | logam | pipa_ | jok_ | karet | pelek | tutup | (ban & ~tapak) | ini(ABU) | ini(KILAP) & (z < 0)); x0, y0, x1, y1 = PETAK['umum']; P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(11)
    urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        q = urut[batas[i]:batas[i + 1]]; q = q[umum[q]]
        if not len(q): continue
        Q = V[q]; k = besar[kep[q[0]]]; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena |= umum; W[kena] /= DASAR; C = C.copy(); C[:, :3] = W; print('wear: corners in the charts', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}, np.column_stack([np.abs(x[lensa]), y[lensa]])
def _campur(W, K, M, s, t, c, k, m):  # mixes colour (and roughness, metalness) in by t where s
    t = np.clip(np.broadcast_to(t, len(W)), 0, 1) * s; W += (np.array(c) - W) * t[:, None]
    if k is not None: K += (k - K) * t
    if m is not None: M += (m - M) * t

def gambar(lensa):  # the picture; every random number comes from one seed
    lama = X.gambar(); n = NP; G = np.ones((n, n, 3)); g = np.random.default_rng(2013); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def taruh(box, x, y, w, h): G[y:y + h, x:x + w] = lin(lama.crop(tuple(int(q * n) for q in box)).resize((w, h), Image.LANCZOS))
    taruh((0, 0, 1, .515), 0, 0, 1024, 211); G[211:372] = .9; taruh((.315, .53, .985, .69), 5, 210, 686, 164); taruh((.673, .698, .99, .922), 689, 212, 325, 159)
    def bising(h, w, s, k=1): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std() * k
    def gores(h, w, L, lebar=1.):  # scratches: (x, y, length, angle, strength) in pixels, drawn four times as large
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    # tile of all other parts: blotches, dark specks, light specks, short scratches
    x0, y0, x1, y1 = PETAK['umum']; h, w = y1 - y0, x1 - x0; r = np.exp(.12 * bising(h, w, 26) + .10 * bising(h, w, 9) + .08 * bising(h, w, 3)); r *= 1 - .40 * np.clip(bising(h, w, 5) - 1.5, 0, 1); r += .9 * np.clip(bising(h, w, 3) - 2.0, 0, 1)
    r += gores(h, w, [(g.random() * w, g.random() * h, 5 + 26 * g.random() ** 2, g.normal(0, .5), .4 + 1.1 * g.random()) for _ in range(330)], .6); G[y0:y1, x0:x1] = DASAR * np.clip(r, .3, 3)[..., None] * np.array([1.03, 1, .95])
    # the painted panels: clean above; below a film of dust with splashes; scuffs where knees, boots and other bikes touch
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; zz = ((np.arange(w) - 4) / SKALA + ZP)[None]; f = landai(.50, .19, yy) * (.55 + .16 * bising(h, w, 40) + .12 * bising(h, w, 12)) + landai(.36, .50, zz) * landai(.66, .42, yy) * .45; f = np.clip(f + .30 * np.clip(bising(h, w, 3) - 1.1 + .6 * f, 0, 1) * landai(.62, .25, yy), 0, .85)
    r = np.exp(.035 * bising(h, w, 30) + .025 * bising(h, w, 4)); titik = lambda z, y, sz, sy, k, l, a, sa, s: [((z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(.02, .50, .07, .03, 34, 22, .15, .35, 2.2) + titik(.18, .30, .05, .06, 18, 14, .7, .6, 1.2) + titik(.24, .205, .05, .010, 14, 12, .1, .3, 1.7) + titik(-.45, .66, .12, .05, 30, 24, .5, .25, 1.8) + titik(-.74, .84, .04, .025, 16, 12, .6, .4, 2.2) + titik(.39, .80, .04, .045, 30, 15, .4, .7, 2.4) + titik(.55, .57, .07, .03, 22, 16, .2, .5, 2.0) + titik(-.1, .60, .4, .15, 60, 9, 0, 1.5, 1.3)
    s = gores(h, w, S, .5) * .8; G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.42, .50, .62])) + s[..., None], .2, 3.6)
    # silencer: brown from the heat at its front, a dull band where the boot rubs, scuffs along it and one long scrape
    x0, y0, x1, y1 = PETAK['kenalpot']; h, w = y1 - y0, x1 - x0; t = (np.arange(w)[None] - 6) / 170; q = (np.arange(h)[:, None] - 48) / 38; r = np.exp(.07 * bising(h, w, 14) + .06 * bising(h, w, 4)) * (.80 - .22 * np.exp(-((t - .30) / .10) ** 2) - .25 * landai(.2, -.9, -q)); p = landai(.24, 0, t)[..., None]
    s = gores(h, w, [(6 + 170 * g.random(), 48 + g.normal(0, 18), 6 + 22 * g.random(), g.normal(0, .18), g.choice([-.35, .4]) * g.random()) for _ in range(70)] + [(70 + 5 * i, 56 + 1.5 * i, 46, .05, -.4) for i in range(4)], .6); G[y0:y1, x0:x1] = DASAR * np.clip((r + s)[..., None] * (1 - p * np.array([.38, .52, .68])), .1, 2)
    # headlamp: dark bowl with upright facets, bulb and its shine in the middle, bright edge of the lens
    x0, y0, x1, y1 = PETAK['lampu']; h, w = y1 - y0, x1 - x0; xx = np.abs((np.arange(w)[None] - 108) / 830) * np.ones((h, 1)); yy = (.890 - (np.arange(h)[:, None] - 6) / 800) * np.ones((1, w)); a = np.linspace(lensa[:, 1].min(), lensa[:, 1].max(), 14); b = np.array([lensa[np.abs(lensa[:, 1] - q) < .012, 0].max(initial=.02) for q in a]); lebar = np.polyval(np.polyfit(a, b, 3), yy); tepi = np.minimum(lebar - xx, np.minimum(yy - a[0], a[-1] - yy))
    j = np.hypot(xx, (yy - .800) * 1.1); r = .018 + .05 * (.5 + .5 * np.cos(xx * 2 * np.pi / .019)) * landai(.02, .06, j) + .17 * landai(.052, .085, j) * (.4 + .6 * np.cos(xx * 2 * np.pi / .038 + yy * 40) ** 2); r += .75 * np.exp(-(j / .017) ** 2) + .10 * np.exp(-((j - .026) / .005) ** 2); r *= 1 - .5 * landai(.012, .004, tepi) ; r += .55 * np.exp(-((tepi - .004) / .0022) ** 2); G[y0:y1, x0:x1] = np.clip(r, 0, 1)[..., None] * np.array([.97, 1, 1.03])
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); L, lensa = aus(L); lo, hi = L['V'].min(0), L['V'].max(0)
    size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_satria', [L], gambar(lensa), size); print('p_satria:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()

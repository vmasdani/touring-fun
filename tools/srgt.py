# Builds the Aprilia SR GT 200 of 2022 and later (jalan-desa/assets/models/p_srgt.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/srgt.py  and then  python -P tools/cat_motor.py srgt
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers
# (tools/srgt_donor.npz, cut out of the download). All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of
# tools/xsr.py. The folded panels are lists of corner points: each point was solved from two photographs whose cameras were fitted together (axles at z = +-0.675).
# No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, arahkan, cakram
_isi = X._isi
RATA = {}  # corners of the flat faces by place: their normal, see simpan()

AD, AB = np.array([.262, .675]), np.array([.252, -.675])  # axles: y, z
CAT, HITAMCAT = (.74, .47, .006, .3, .22), (.012, .012, .013, .3, .22)  # the paint: yellow, and its black flash. Nothing else has this pair of roughness and metalness, tools/cat/srgt.json asks for it
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = (.021, .021, .022, .48, 0), (.016, .016, .0165, .70, 0), (.012, .012, .013, .18, 0), (.013, .013, .014, .42, .2), (.024, .024, .026, .5, .4), (.012, .012, .012, .9, 0), (.021, .020, .020, .68, 0)
PELEK, MERAHC, ALU, BAJA, KROM, HITAM, COR = (.52, .014, .010, .34, .1), (.50, .012, .010, .4, 0), (.38, .38, .39, .36, .8), (.27, .27, .28, .42, .75), (.60, .60, .62, .16, .9), (.004, .004, .004, .9, 0), (.30, .30, .305, .48, .6)
MERAH, AMBER, BENING, KACA, PERAK = (.42, .008, .006, .14, 0), (.62, .27, .06, .14, 0), (.60, .62, .64, .10, .25), (.026, .027, .032, .08, 0), (.27, .27, .275, .40, .55)

# ---------- folded panels ----------
def lipat(P, L, mat, dalam=(0, .6, 0), b=.0035, tebal=.005, utuh=False, nama='lipat', belakang=KASAR, sisi=(1, -1), lapis=True):
    """A panel of flat faces with broken edges. P: corners by name (x, y, z), x to the left; L: faces, each a string of names (or (string, finish)); `dalam`: a point behind the panel.
    utuh: the faces and their mirror images are one skin (points with x = 0 lie on the middle line), otherwise the panel stands on every side of `sisi` by itself."""
    P = {k: np.array(v, float) for k, v in P.items()}; L = [(f, mat) if isinstance(f, str) else f for f in L]; L = [(f.split(), m) for f, m in L]
    if utuh: kem = {k: k if abs(v[0]) < 1e-6 else k + "'" for k, v in P.items()}; P.update({kem[k]: v * [-1, 1, 1] for k, v in list(P.items()) if kem[k] != k}); L = L + [([kem[k] for k in f][::-1], m) for f, m in L if any(kem[k] != k for k in f)]
    if utuh: L = [q for i, q in enumerate(L) if not any(set(q[0]) == set(r[0]) for r in L[:i])]
    dalam = np.array(dalam, float); N = {k: np.zeros(3) for k in P}; muka = []; tepi = {}; V, F, G = [], [], []
    newell = lambda Q: np.sum(np.cross(Q, np.roll(Q, -1, 0)), 0)
    arah = lambda f: (lambda Q: newell(Q) @ (Q.mean(0) - dalam) / np.linalg.norm(newell(Q)))(np.array([P[k] for k in f])); sisa = list(range(len(L))); sisi_ = lambda f: list(zip(f, f[1:] + f[:1]))
    while sisa:  # faces that share an edge run round it in opposite ways; the face that looks away from `dalam` most clearly decides for its neighbours
        i = max(sisa, key=lambda i: abs(arah(L[i][0]))); sisa.remove(i); L[i] = (L[i][0] if arah(L[i][0]) > 0 else L[i][0][::-1], L[i][1]); antre = [i]
        while antre:
            e = set(sisi_(L[antre.pop()][0]))
            for j in [j for j in sisa if any(q in e or q[::-1] in e for q in sisi_(L[j][0]))]: L[j] = (L[j][0] if not any(q in e for q in sisi_(L[j][0])) else L[j][0][::-1], L[j][1]); sisa.remove(j); antre.append(j)
    for f, m in L:
        Q = np.array([P[k] for k in f]); n = newell(Q); n /= np.linalg.norm(n)
        d = np.roll(Q, -1, 0) - Q; l = np.linalg.norm(d, axis=1); d /= l[:, None]; q = np.cross(n, d); q /= np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; a = np.roll(q, 1, 0); t = a + q; bb = min(b, .3 * l.min()); I = Q + t * (bb / np.maximum((t * q).sum(1), .35))[:, None]
        o = len(V); V += list(I); G += [m] * len(f); muka.append((f, o, n, m)); i = len(muka) - 1; RATA.update({tuple(np.round(p * [s, 1, 1] * 1e5).astype(int)): n * [s, 1, 1] for p in I for s in ((1,) if utuh else sisi)}); u = np.cross([0, 1., 0] if abs(n[1]) < .9 else [1., 0, 0], n); u /= np.linalg.norm(u); w = np.cross(n, u); A = np.column_stack([I @ u, I @ w]); T = [[o + x for x in t_] if (A[t_[1]] - A[t_[0]])[0] * (A[t_[2]] - A[t_[0]])[1] - (A[t_[1]] - A[t_[0]])[1] * (A[t_[2]] - A[t_[0]])[0] > 0 else [o + x for x in t_[::-1]] for t_ in X.telinga(A)]; F += T
        for j, k in enumerate(f): N[k] += n; assert (k, f[(j + 1) % len(f)]) not in tepi, (nama, k, f[(j + 1) % len(f)], 'two faces run the same way along an edge'); tepi[k, f[(j + 1) % len(f)]] = (i, j)
        muka[-1] = (f, o, n, m, T)
    pakai = {k for f, *_ in muka for k in f}; N = {k: N[k] / max(np.linalg.norm(N[k]), 1e-9) for k in pakai}; rim, dlm = {}, {}
    for k in sorted({k for e in tepi if e[::-1] not in tepi for k in e}): m = next(m for f, o, n, m, T in muka if k in f); rim[k] = len(V); V.append(P[k] - N[k] * b); G.append(m)
    if lapis:
        for k in sorted(pakai): dlm[k] = len(V); V.append(P[k] - N[k] * tebal); G.append(belakang)
        for k in sorted(rim): dlm[k, 1] = len(V); V.append(P[k] - N[k] * b); G.append(belakang)
        for f, o, n, m, T in muka: F += [[dlm[f[a - o]] for a in t[::-1]] for t in T]
    sudut = lambda e: (lambda i, j: (muka[i][1] + j, muka[i][1] + (j + 1) % len(muka[i][0])))(*tepi[e])  # the two corners of a face at an edge
    for e in tepi:
        a, c = sudut(e)
        if e[::-1] in tepi:
            if e[0] < e[1]: g1, g0 = sudut(e[::-1]); F += [[c, a, g0], [c, g0, g1]]
        else:
            r0, r1 = rim[e[0]], rim[e[1]]; F += [[c, a, r0], [c, r0, r1]]
            if lapis: p0, p1, q0, q1 = dlm[e[0], 1], dlm[e[1], 1], dlm[e[0]], dlm[e[1]]; F += [[p1, p0, q0], [p1, q0, q1]]
    for k in sorted(pakai):  # the small face at every corner
        S = [(i, f.index(k)) for i, (f, *_) in enumerate(muka) if k in f]; nxt = {}; mul = None
        for i, j in S:
            f = muka[i][0]; e = (k, f[j - 1]); nxt[i] = tepi[e][0] if e in tepi else None
            if (f[(j + 1) % len(f)], k) not in tepi: mul = i
        i = mul if mul is not None else S[0][0]; R = []; lihat = set()
        while i is not None and i not in lihat: lihat.add(i); R.append(muka[i][1] + muka[i][0].index(k)); i = nxt[i]
        if mul is not None: R.append(rim[k])
        F += [[R[0], R[a], R[a + 1]] for a in range(1, len(R) - 1)]
    V, F, G = np.array(V), np.array(F), np.array(G, float)
    for s in ((1,) if utuh else sisi): out.append(dict(name=nama, V=V * [s, 1, 1], F=F if s > 0 else F[:, ::-1], mat=G, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))
def balok(S, mat, nama='balok', sisi=(1, -1)):  # a beam through stations (x, y, z, half width in x, half height, [half depth given by the next column]); eight corners with broken edges
    S = np.array(S, float); d = np.gradient(S[:, :3], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    for s in sisi:
        R = []
        for q, t in zip(S, d): u = np.array([1., 0, 0]); u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); v *= np.sign(v[1]) or 1; a, h = q[3], q[4]; R.append([(q[:3] + u * i * a + v * j * h) * [s, 1, 1] for i, j in ((1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.55), (-.55, -1), (.55, -1), (1, -.55))])
        kulit(R, mat, nama)

# ---------- wheels: five roots that fork into two spokes each ----------
def roda(ax, R, RP, w, rw, nama, sudut):  # RP: radius at which the tyre sits on the rim
    y, z = ax; i0 = len(out); k = 48; H = R - RP; n = 14; BAN = X.BAN
    prof = [(-rw, RP + .001), (-rw - .005, RP + .007)] + [(-w * a, RP + H * b) for a, b in ((1.02, .42), (1, .66), (.93, .80))]; tap = [(a * w, RP + H * b) for a, b in ((-.93, .80), (-.74, .90), (-.4, .975), (0, 1), (.4, .975), (.74, .90), (.93, .80))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    pel = [(-rw, RP + .002), (-rw - .001, RP - .010), (-rw + .010, RP - .019), (-rw + .016, RP - .023), (0, RP - .030), (rw - .016, RP - .023), (rw - .010, RP - .019), (rw + .001, RP - .010), (rw, RP + .002)]; arahkan(ling(pel, PELEK), y, z, -1)
    putar((-.040, y, z), (1, 0, 0), [(0, 1e-9), (0, .030), (.006, .034), (.022, .036), (.058, .036), (.074, .034), (.080, .030), (.080, 1e-9)], PELEK, 14, nama)
    ti = lambda a, r: np.array([0, y + r * np.sin(a), z + r * np.cos(a)])
    def bilah(e0, e1, b0, c0, b1, c1): d = e1 - e0; q = np.cross(d / np.linalg.norm(d), [1., 0, 0]); kulit([[m_ + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .3), (.5, 1), (-.5, 1), (-1, .3), (-1, -.3), (-.5, -1), (.5, -1), (1, -.3))] for m_, b, c in ((e0, b0, c0), (e1, b1, c1))], PELEK, nama)
    for i in range(5):
        a = np.radians(sudut + 72 * i); bilah(ti(a, .028), ti(a, RP * .50), .016, .022, .0135, .016)
        for s in (1, -1): bilah(ti(a + s * np.radians(4), RP * .45), ti(a + s * np.radians(21), RP - .016), .0078, .0135, .0058, .0115)
    for p in out[i0:]: p['roda'] = ax

def bangun():
    roda(AD, .262, .178, .052, .038, 'roda_depan', 90); roda(AB, .252, .165, .064, .050, 'roda_belakang', 90)
    # front disc and caliper on the left, rear disc on the right
    cakram(AD, .060, .130, .092, .0045, 40); cakram(AB, -.080, .110, .072, .0045, 40)
    for ax, xx, r, s in ((AD, .0565, .100, 1), (AB, -.0765, .080, -1)):
        for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (ax[1] + r_ * np.cos(a + b), ax[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(r, -.13), q(r, .13), q(.026, .5)]), s * .030, xx, PELEK if s > 0 else RANGKA, .002, 'dudukan')['roda'] = ax; c = q(r - .008, 0); putar((xx, c[1], c[0]), (s, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax
    putar((.0605, *AD), (1, 0, 0), [(0, .056), (.003, .056), (.003, .036), (0, .036)], BAJA, 30, 'cincin_abs')['roda'] = AD
    P = bulat([(.548, .345), (.600, .352), (.612, .318), (.604, .262), (.588, .225), (.548, .222), (.535, .262), (.533, .310)], .010); lempeng(P, .040, .090, MESIN, .005, 'kaliper'); lempeng(bulat([(.550, .330), (.585, .332), (.592, .290), (.582, .245), (.556, .245), (.548, .290)], .008), .088, .099, RANGKA, .004, 'kaliper'); baut([(.099, .312, .570), (.099, .262, .568)], .009); lempeng(bulat([(.590, .330), (.640, .318), (.652, .285), (.625, .262), (.590, .258)], .008), .070, .084, RANGKA, .003, 'kaliper')
    lempeng(bulat([(-.565, .205), (-.545, .255), (-.500, .262), (-.488, .225), (-.500, .180), (-.545, .172)], .010), -.062, -.104, MESIN, .005, 'kaliper'); baut([(-.104, .235, -.520), (-.104, .200, -.525)], .008)
    depan(); garpu(); kaca(); jam(); stang(); perisai(); badan(); ekor(); jok(); mesin(); knalpot(); belakang()

# ---------- front: two wings, the black beak between them, lamps ----------
W = dict(A1=(.222, .975, .293), Am=(.212, .984, .360), I0=(.196, .984, .392), I1=(.150, .972, .468), I2=(.112, .938, .545), I3=(.086, .886, .612), At=(.077, .824, .661), A7=(.237, .937, .321), C=(.230, .903, .430), A3=(.205, .864, .535), A4=(.190, .879, .568), A2=(.235, .830, .406), C2=(.212, .800, .505), A6=(.163, .768, .617))
B = dict(A2=W['A2'], A6=W['A6'], L1=(.257, .811, .378), L2=(.259, .727, .383), L3=(.244, .661, .399), L4=(.216, .591, .431), L5=(.212, .555, .497), L6=(.236, .620, .490), L7=(.240, .732, .560), Q1=(.228, .782, .500), Q2=(.250, .700, .512))
def depan():
    o = (0, .80, .30)
    F0 = dict(W, e1=(.182, .9745, .462), e2=(.146, .938, .5445), e3=(.108, .882, .612))
    lipat(F0, [('A1 A7 C e1 I0 Am', CAT), ('C A3 A4 e2 e1', CAT), ('A4 At e3 e2', CAT), ('I0 e1 e2 e3 At I3 I2 I1', HITAMCAT), ('A7 A2 C2 C', CAT), ('C C2 A6 A3', CAT)], CAT, o, nama='sayap')
    lipat(B, ['A2 L1 Q1 A6', 'L1 L2 L3 L4 L5 L6 Q2 Q1', 'Q1 Q2 L6 L7 A6'], CAT, o, nama='sayap_bawah')
    # black frame behind the lower wing's front edge, down to the leg shield
    R = dict(L7=(.234, .729, .556), L6=(.230, .621, .486), L5=(.207, .554, .490), A6=(.159, .765, .612), r1=(.186, .716, .598), r2=(.214, .682, .572), r3=(.204, .602, .512), r4=(.198, .505, .500), r5=(.205, .505, .470), d1=(.150, .70, .52), d2=(.165, .60, .46), d3=(.150, .50, .44))
    lipat(R, ['A6 L7 r2 r1', 'L7 L6 r3 r2', 'L6 L5 r5 r4 r3', ('r1 r2 d1', KASAR), ('r2 r3 d2 d1', KASAR), ('r3 r4 d3 d2', KASAR)], PLASTIK, (.10, .62, .30), nama='rangka_muka')
    # the beak: carbon-black upper piece, grey middle, rails beside it, grille and chin
    H = dict(h0=(0, .957, .622), h1=(.068, .957, .588), h2=(.092, .911, .600), h3=(0, .873, .658), g1=(.043, .812, .686), g0=(0, .803, .699), da=(.037, .800, .690), db=(0, .795, .7005), dc=(.026, .766, .7045), dd=(0, .764, .7055), i2=(.110, .936, .546), i3=(.084, .884, .613), at=(.075, .824, .662), lo=(.088, .781, .653), n2=(.056, .790, .690), n1=(.050, .741, .706), n0=(0, .745, .710), dr=(.030, .758, .7055), d0=(0, .756, .707), u=(.150, .964, .470), v=(.115, .985, .520), cc=(.140, .727, .600), cd=(.196, .742, .570), a6=(.158, .764, .618), b0=(0, .735, .600), b1=(.052, .731, .600), b2=(.140, .712, .540))
    lipat(H, [('h0 h1 h2 h3', KASAR), ('h2 g1 g0 h3', ABUP), ('u v h1 h2 i2', KASAR), 'i2 h2 g1 n2 lo at i3', ('da dc dd db', BENING), ('g1 da db g0', KILAP), ('g1 dr dc da', KILAP), ('dr d0 dd dc', KILAP), 'g1 dr n1 n2', 'dr n1 n0 d0', ('lo n2 n1 cc a6', KASAR), 'cc cd a6', ('n0 n1 b1 b0', KASAR), ('n1 cc b2 b1', KASAR)], PLASTIK, (0, .82, .35), utuh=True, nama='paruh')
    for s in (1, -1):  # slots in the upper piece, ribs of the grille
        for y, z, x0, x1 in ((.936, .6165, .018, .056), (.916, .6285, .020, .060)): kotak((s * (x0 + x1) / 2, y, z), (x1 - x0, .008, .006), 60, HITAM, .001, 'celah')
        for i in range(4): x = .080 + .018 * i; kotak((s * x, .764 - .003 * i, .668 - .018 * i), (.003, .026, .006), 0, PLASTIK, .001, 'kisi')
    for s in (1, -1): kotak((s * .040, .722, .702), (.012, .050, .012), 0, PLASTIK, .001, 'dudukan_pelat')  # holder of the front plate
    # headlamps: a black tray, a bright lens in facets, the light strip along its lower edge
    Q = dict(a=(.203, .861, .537), b=(.188, .876, .570), c=(.078, .822, .663), d=(.091, .778, .655), e=(.112, .764, .646), f=(.163, .786, .592))
    dl = lambda k, t, x=0: np.array(Q[k]) * (1 - t) + np.mean([Q[q] for q in Q], 0) * t + np.array([-.004, -.002, -.006]) + np.array([x, 0, 0])
    lipat(Q, ['a b c d e f'], KILAP, o, tebal=.016, b=.002, nama='rim_lampu')
    S = {k: np.array(Q[k]) + [0, 0, .001] for k in Q}; m = lambda a, b, t: S[a] * (1 - t) + S[b] * t; ps = np.mean(list(S.values()), 0)
    T = {k: S[k] * .90 + ps * .10 + np.array([.001, .001, .004]) for k in S}; t = lambda a, b, q: T[a] * (1 - q) + T[b] * q
    E = {**T, 'p': t('b', 'c', .33), 'q': t('b', 'c', .66), 'r': t('f', 'e', .30), 's': t('f', 'e', .66), 'x': t('a', 'f', .72), 'y': t('c', 'd', .66)}; E['r2'] = E['r'] * .72 + E['p'] * .28; E['s2'] = E['s'] * .72 + E['q'] * .28
    ABUG = (.05, .05, .055, .16, .2); lipat(E, [('b p r2 x', BENING), ('a b x', ABUG), 'q c y s2', ('x r2 r f', PUTIHL), ('r2 s2 s r', PUTIHL), ('s2 y d e s', PUTIHL)], BENING, o, b=.0012, tebal=.003, nama='lampu', lapis=False)
    for i in range(7):  # upright fins, light and dark in turn
        g = lambda a, b, q: E[a] * (1 - q) + E[b] * q; q0, q1 = i / 7, (i + 1) / 7; dz = np.array([0, 0, -.004 if i % 2 else .001]); lipat(dict(a=g('p', 'q', q0) + dz, b=g('p', 'q', q1) + dz, c=g('r2', 's2', q1) + dz, d=g('r2', 's2', q0) + dz), ['a b c d'], (.72, .74, .77, .10, .2) if i % 2 == 0 else (.10, .105, .115, .12, .5), o, b=.0006, tebal=.003, nama='lampu', lapis=False)
    # trim under the screen, deck round the headstock, cheeks and the panel with the lock
    D = dict(t0=(.198, .982, .392), t1=(.150, .968, .470), t2=(.112, .984, .520), t3=(.128, 1.012, .470), t4=(.160, 1.004, .400), t5=(.170, .988, .330), t6=(.206, .981, .345))
    lipat(D, ['t0 t1 t2 t3 t4', 't4 t5 t6 t0'], KASAR, o, nama='tutup_atas')
    G = dict(a1=(.219, .972, .295), a7=(.233, .935, .323), a2=(.231, .828, .407), e1=(.158, .962, .262), e7=(.166, .915, .276), e2=(.182, .815, .368), l1=(.250, .806, .382), m0=(0, .952, .222), m1=(.075, .950, .226), k1=(.082, .842, .268), k0=(0, .846, .262), s0=(0, .792, .322), s1=(.085, .792, .324), t6=(.206, .980, .345), t5=(.165, .990, .330), u0=(0, .994, .330), u1=(.070, .990, .325), w1=(.20, .80, .395))
    lipat(G, ['a1 a7 e7 e1', 'a7 a2 e2 e7', ('a2 l1 w1 e2', KASAR), 'e1 e7 k1 m1', 'e7 e2 s1 k1', 'm1 k1 k0 m0', 'k1 s1 s0 k0', 'a1 e1 t5 t6', 'e1 m1 u1 t5', 'm1 m0 u0 u1'], PLASTIK, (0, .86, .42), utuh=True, nama='panel_kunci')
    o1 = np.array([-.075, .885, .250]); n = np.array([-.25, .33, -1.]); n /= np.linalg.norm(n); putar(o1, n, [(-.014, .046), (.005, .043), (.009, .036), (.005, .031), (.003, 1e-9)], KASAR, 8, 'kunci'); putar(o1 + n * .003, n, [(0, .016), (.007, .015), (.008, .012), (.008, 1e-9)], BAJA, 14, 'kunci'); kotak(o1 + n * .012, (.0025, .010, .003), 0, HITAM, .0004, 'kunci')
    lipat(dict(a=(.036, .940, .2235), b=(.075, .941, .2275), c=(.140, .951, .2510), d=(.146, .915, .2610), e=(.100, .856, .2650), f=(.052, .850, .2595), g=(.030, .880, .2475)), ['a b f g', 'b c d e f'], PLASTIK, (.08, .88, .40), b=.0025, tebal=.006, sisi=(1,), nama='laci', lapis=False)  # lid of the glove box, left
    # indicators on short stems
    for s in (1, -1):
        pipa([(s * .100, 1.012, .497, .0095), (s * .118, 1.013, .496, .0105), (s * .132, 1.014, .495, .008), (s * .150, 1.015, .493, .009)], KARET, 7, 'sein'); kulit([[(s * x, 1.016 + h * np.sin(a), .490 + d * np.cos(a)) for a in np.arange(8) * np.pi / 4] for x, h, d in ((.142, .008, .010), (.160, .0125, .016), (.185, .0135, .017), (.208, .009, .012), (.224, .002, .003))], KARET, 'sein'); kulit([[(s * x, 1.016 + h * np.sin(a), .500 + d * np.cos(a)) for a in np.arange(8) * np.pi / 4] for x, h, d in ((.152, .003, .004), (.166, .0095, .009), (.188, .0095, .009), (.210, .004, .004))], AMBER, 'sein')
    # the hollow behind the beak: headstock tube, clamp with bolts, wiring, dark inside
    kotak((0, .84, .46), (.17, .17, .16), 0, HITAM, .02, 'rongga'); kotak((0, .66, .40), (.30, .24, .05), -12, HITAM, .02, 'rongga'); pipa([(0, .98, .30, .026), (0, .70, .435, .028)], RANGKA, 12, 'kepala'); selang([(.02, .73, .59), (.03, .69, .575), (.01, .63, .545), (-.02, .58, .53)], .005, KARET, 5)
PUTIHL, ABUP = (.80, .82, .84, .12, .05), (.055, .056, .060, .42, .25)

# ---------- fork and front mudguard ----------
def garpu():
    G = lambda y: .545 + (.53 - y) * .478; L = lambda y, r, s: (s * .100, y, G(y), r)
    for s in (1, -1):
        pipa([L(.70, .0165, s), L(.50, .0165, s)], KROM, 12, 'garpu'); pipa([L(.545, .019, s), L(.541, .0245, s), L(.505, .0250, s), L(.495, .0225, s), L(.32, .0215, s), L(.255, .0205, s), L(.238, .015, s)], RANGKA, 12, 'kaki_garpu'); putar((s * .100, *AD), (s, 0, 0), [(0, .021), (.021, .021), (.024, .017), (.024, .0115), (.031, .0105), (.031, 1e-9)], RANGKA, 12, 'kaki_garpu'); putar((s * .124, *AD), (s, 0, 0), [(0, .0125), (.008, .0115), (.008, 1e-9)], BAJA, 6, 'as')
    kulit([[(q[0], .665 + e, G(.665) - .45 * e + q[1]) for q in bulat([(-.130, .024, .02), (-.130, -.026, .02), (-.05, -.052, .015), (.05, -.052, .015), (.130, -.026, .02), (.130, .024, .02), (.06, .012, .015), (-.06, .012, .015)])] for e in (-.016, .016)], RANGKA, 'segitiga'); baut([(s * .112, y, .498) for s in (1, -1) for y in (.674, .655)], .009); pipa([(-.09, *AD, .009), (.09, *AD, .009)], BAJA, 8, 'as')
    M = dict(p0=(0, .592, .600), p1=(.040, .588, .602), p2=(.074, .566, .588), t0=(0, .543, .752), t1=(.040, .543, .746), t2=(.060, .532, .706), c0=(0, .580, .660), c1=(.042, .577, .658), c2=(.072, .548, .646), b0=(0, .545, .520), b1=(.052, .540, .526), b2=(.074, .515, .545), s1=(.082, .485, .655), s2=(.088, .400, .678), s3=(.090, .345, .690), s4=(.088, .390, .656), s5=(.084, .470, .612))
    lipat(M, ['p0 c0 c1 p1', 'p1 c1 c2 p2', 'c0 t0 t1 c1', 'c1 t1 t2 c2', 'b0 p0 p1 b1', 'b1 p1 p2 b2', 'p2 c2 s1 s5 b2', 'c2 t2 s1', 's1 s2 s3 s4 s5'], KASAR, (0, .30, .66), b=.003, tebal=.004, utuh=True, nama='spatbor'); baut([(s * .0855, .448, .642) for s in (1, -1)] + [(s * .090, .378, .670) for s in (1, -1)], .0075)
    selang([(.092, .345, .575), (.106, .42, .56), (.085, .52, .52), (.05, .62, .50), (.03, .74, .43)], .0045, KARET, 5); selang([(.075, .28, .60), (.098, .36, .600), (.112, .47, .562), (.10, .55, .53), (.06, .63, .50)], .0035, KARET, 4)

# ---------- screen ----------
def kaca():
    K = dict(a0=(0, 1.279, .402), a1=(.066, 1.274, .400), a2=(.133, 1.200, .420), a3=(.118, 1.150, .455), b0=(0, 1.125, .533), b1=(.092, 1.120, .505), c0=(0, 1.035, .605), c1=(.066, 1.035, .583), t0=(0, .950, .647), t1=(.040, .963, .632), e1=(.128, 1.172, .438), e2=(.200, 1.082, .449), e3=(.184, 1.050, .462), e4=(.128, 1.032, .518), e5=(.104, 1.000, .560))
    lipat(K, ['a0 a1 b1 b0', 'a1 a2 a3 b1', 'b0 b1 c1 c0', 'c0 c1 t1 t0', 'a3 e1 e2 e3 e4 b1', 'b1 e4 e5 t1 c1'], KACA, (0, 1.05, .30), b=.003, tebal=.004, utuh=True, nama='kaca', belakang=KACA)
    for s in (1, -1):
        for x, y, z in ((.062, 1.129, .526), (.048, 1.054, .589)): putar((s * x, y, z), (s * .18, .55, .80), [(-.006, .010), (.004, .0125), (.008, .011), (.009, .006), (.007, 1e-9)], KARET, 10, 'baut_kaca')
        balok([(.062, 1.125, .515, .012, .010), (.066, 1.06, .470, .014, .014), (.070, 1.00, .455, .016, .016)], PLASTIK, 'tiang_kaca', (s,))

# ---------- instrument ----------
def jam():
    n = np.array([0, .55, -.835]); n /= np.linalg.norm(n); o = np.array([0, 1.058, .408]); u, v = np.array([-1., 0, 0]), np.array([0, .835, .55]); v /= np.linalg.norm(v); T = lambda a, b, h=0: o + u * a + v * b + n * h
    Q = lambda k, h, dy=0: {f'{c}{i}': None for c in '' for i in ()} or [T(a * k, b * k + dy, h) for a, b in ((-.100, .008), (-.074, .062), (-.030, .070), (.030, .070), (.074, .062), (.100, .008), (.082, -.050), (.040, -.058), (-.040, -.058), (-.082, -.050))]
    kulit([Q(.62, -.075), Q(.94, -.040), Q(1.0, .012), Q(.985, .017), Q(.86, .017), Q(.80, -.004)], PLASTIK, 'jam')
    lipat(dict(a=T(.070, .066, .014), b=T(0, .074, .014), c=T(0, .098, -.020), d=T(.055, .092, -.018), e=T(.092, .030, .010), f=T(.080, .056, -.030)), ['b a d c', 'a e f d'], KASAR, (0, 1.0, .46), utuh=True, b=.0025, nama='topi_jam')
    H = .0; kulit([Q(.81, -.012), Q(.81, H)], (.010, .013, .020, .6, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, h: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); TERANG, REDUP = (.66, .72, .78, .5, 0), (.030, .042, .065, .6, 0)
    gores([(-.070, -.034), (.070, -.034), (.078, .004), (.060, .040), (-.060, .040), (-.078, .004)], [[0, 1, 2], [0, 2, 5], [2, 3, 5], [3, 4, 5]], REDUP, H + .0006)
    a = np.radians(np.linspace(-108, 108, 23)); R = [(r * np.sin(g + d), -.012 + r * np.cos(g + d)) for g in a for r, d in ((.031, -.05), (.0365, -.05), (.0365, .05), (.031, .05))]; gores(R[:32], kisi(8), TERANG, H + .0012); gores(R[32:], kisi(15), (.20, .23, .27, .5, 0), H + .0012)
    seg([(.0 + a_, -.021 + b_, .0 + c_, -.021 + d_) for a_, b_, c_, d_ in ((.006, .016, .016, .0185), (.006, -.0015, .016, .001), (.0045, .0005, .007, .017), (.015, .0005, .0175, .017))], TERANG, H + .0012); seg([(-.069 + .0015 * i, -.029 + .0052 * i, -.053, -.0255 + .0052 * i) for i in range(6)], TERANG, H + .0012); seg([(.056, .023, .074 - .008, .027), (.050, .014, .070, .0165), (-.066, .023, -.050, .027), (-.071, .014, -.048, .0165), (.052, -.028, .066, -.026), (.050, -.006, .073, -.0045), (-.073, .0065, -.046, .0078), (.046, .0065, .073, .0078)], (.42, .47, .52, .5, 0), H + .0012)
    seg([(-.030, .0455, -.025, .0495)], (.75, .22, .02, .5, 0), H + .001); seg([(-.004, .0455, .001, .0495)], (.6, .02, .02, .5, 0), H + .001); seg([(.022, .0455, .027, .0495)], (.03, .5, .10, .5, 0), H + .001)

# ---------- handlebar: grips, switches, cups and levers of the donor ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K, obj = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int), d['obj']; k0 = d['k0']
    warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        pipa([(*p, .0112) for p in kurva([(s * .345, 1.049, .147), (s * .235, 1.046, .199), (s * .160, 1.040, .232), (s * .110, 1.018, .248), (s * .070, .998, .250), (s * .035, .994, .250)], 3)], RANGKA, 9, 'stang'); putar((s * .334, 1.049, .1525), (s, 0, -.47), [(0, .0172), (.038, .0172), (.045, .013), (.045, 1e-9)], KARET, 10, 'ujung_stang')
        pipa([(s * .247, 1.0465, .193, .0165), (s * .340, 1.049, .150, .0165)], KARET, 10, 'gagang')
        # mirror: rubber foot, bent stem, a drop-shaped head that is wide on the outside
        pipa([(s * .158, 1.048, .222, .0095), (s * .159, 1.092, .208, .0095), (s * .159, 1.094, .207, .0125), (s * .159, 1.130, .192, .0110)], KARET, 9, 'spion'); selang([(s * .159, 1.125, .194), (s * .162, 1.160, .186), (s * .185, 1.182, .180), (s * .256, 1.214, .164)], .0055, RANGKA, 6, 3)
        c = np.array([s * .335, 1.262, .125]); n = np.array([-s * .22, .04, -1.]); n /= np.linalg.norm(n); e = np.array([s * .92, .40, 0]); e -= n * (e @ n); e /= np.linalg.norm(e); v = np.cross(n, e); v *= np.sign(v[1]); a = np.arange(20) * 2 * np.pi / 20
        O = lambda w, h, dn, geser=0: [c + e * (w * np.cos(t) + geser) + v * h * np.sin(t) * (1 + .30 * np.cos(t)) + n * dn for t in a]
        kulit([O(.030, .014, -.036, -.010), O(.062, .030, -.028, -.004), O(.080, .041, -.010), O(.084, .0435, .0), O(.082, .042, .004)], PLASTIK, 'spion'); kulit([O(.076, .037, .0), O(.0755, .0365, .0048)], (.5, .55, .6, .05, 1), 'cermin'); pipa([(s * .243, 1.208, .167, .0085), (s * .275, 1.225, .155, .013), (s * .300, 1.240, .142, .015)], PLASTIK, 8, 'spion')
    # cast clamp over the headstock: a skirt and the cap with four bolts
    n = np.array([0, .86, -.51]); S = lambda w, d0, d1, y, z: [(x, y + dy, z + dz) for x, dy, dz in ((-w, 0, d1 * .55), (-w * .55, 0, d1), (w * .55, 0, d1), (w, 0, d1 * .55), (w * 1.0, 0, -d0 * .35), (w * .62, 0, -d0), (-w * .62, 0, -d0), (-w * 1.0, 0, -d0 * .35))]
    kulit([S(.068, .050, .06, .945, .255), S(.066, .048, .06, .962, .255), S(.050, .034, .05, .985, .258)], PERAK, 'jepit'); kulit([S(.044, .042, .030, .972, .246), S(.048, .046, .034, .985, .248), S(.046, .034, .034, 1.012, .250), S(.040, .028, .030, 1.018, .250)], PERAK, 'jepit')
    for x in (-.031, .031):
        for z in (.232, .268): putar((x, 1.0175, z), (0, 1, 0), [(0, .0075), (.003, .0072), (.003, .0042), (.0008, .004), (.0008, 1e-9)], BAJA, 8, 'baut')
    for s in (1, -1): selang([(s * .105, 1.040, .290), (s * .070, 1.030, .325), (s * .030, 1.000, .335), (s * .015, .96, .33)], .0045, KARET, 5); selang([(s * .165, 1.02, .225), (s * .120, .996, .262), (s * .060, .990, .300), (s * .02, .97, .33)], .0060, KARET, 5)

# ---------- leg shield, tunnel, foot boards ----------
def perisai():
    o = (0, .60, .30)
    # wall behind the front wheel, open to the rider: from the lower wing to the tunnel
    S = dict(L1=(.248, .803, .381), L2=(.250, .727, .388), L3=(.236, .661, .403), L4=(.207, .588, .436), w0=(.196, .515, .476), w1=(.110, .520, .405), t1=(.112, .585, .322), t0=(.122, .770, .352), e2=(.182, .812, .371), c1=(.092, .792, .330), cm=(.118, .660, .340))
    lipat(S, ['L1 L2 cm t0 e2', 'L2 L3 L4 w0 w1 t1 cm', 'e2 t0 c1'], KASAR, (.12, .66, .60), nama='perisai')
    # tunnel: crown, slopes, bulging side fairing
    T = dict(z0=(0, .794, .322), c1=(.090, .790, .328), z1=(0, .762, .280), c2=(.082, .762, .286), z2=(0, .658, .196), c3=(.070, .656, .200), z3=(0, .606, .085), c4=(.064, .604, .088), z4=(0, .622, .020), c5=(.075, .622, .018), t0=(.120, .772, .350), t2=(.114, .655, .222), t3=(.108, .598, .185), k3=(.118, .556, .035), k4=(.160, .553, -.093), k5=(.181, .542, -.137), v1=(.114, .580, .318), v2=(.137, .507, .110), v3=(.155, .474, .002), v4=(.170, .497, -.085))
    lipat(T, [('z0 c1 c2 z1', KASAR), ('z1 c2 c3 z2', KASAR), ('z2 c3 c4 z3', KASAR), ('z3 c4 c5 z4', KASAR), 'c1 t0 t2 c3 c2', 'c3 t2 t3 k3 c4', ('c4 k3 k4 c5', KASAR), 't0 v1 t3 t2', 't3 v1 v2 k3', 'k3 v2 v3 v4 k4', 'k4 v4 k5'], PLASTIK, (0, .40, .10), utuh=True, nama='terowongan')
    lipat(dict(a=(.062, .752, .283), b=(.054, .665, .210), c=(.034, .655, .203), d=(-.034, .655, .203), e=(-.054, .665, .210), f=(-.062, .752, .283)), ['a b c d e f'], PLASTIK, (0, .55, .35), b=.002, tebal=.004, sisi=(1,), nama='tutup_bensin'); [kotak((s * .034, .708, .2335), (.010, .075, .006), 41, KASAR, .002, 'tutup_bensin') for s in (1, -1)]
    # carbon strip with the coloured flash, side wall below it
    P = dict(v1=(.113, .579, .318), v2=(.136, .505, .110), v3=(.154, .472, .002), v4=(.169, .495, -.085), k5=(.180, .539, -.140), w1=(.110, .522, .403), a1=(.110, .512, .295), a2=(.137, .462, .094), a3=(.162, .447, .034), a4=(.170, .458, -.020), a5=(.184, .505, -.145), f0=(.180, .345, .245), f1=(.178, .338, .06), f2=(.190, .395, -.080), f3=(.205, .455, -.150), g0=(.174, .408, .236), g1=(.134, .480, .304))
    lipat(P, [('v1 w1 a1 a2 a3 v3 v2', KASAR), ('v3 a3 a4 a5 k5 v4', KASAR), 'w1 g1 a2 a1', 'g1 g0 f0 f1 a3 a2', 'a3 f1 f2 a4', 'a4 f2 f3 a5'], PLASTIK, o, nama='dinding')
    lipat(dict(a=(.1125, .508, .288), b=(.1145, .515, .255), c=(.1385, .474, .104), d=(.1390, .464, .094)), ['a b c d'], MERAHC, o, b=.001, tebal=.002, lapis=False, nama='kilat')
    # foot board and the plate that rises ahead of it
    Q = dict(g0=(.174, .408, .236), g1=(.134, .480, .304), w1=(.110, .520, .406), w0=(.197, .513, .484), l1=(.243, .378, .306), l2=(.236, .312, .272), l3=(.238, .312, .15), l4=(.238, .345, -.090), f0=(.180, .345, .245), f1=(.178, .338, .06), f2=(.190, .395, -.080), l5=(.232, .432, -.160), f3=(.205, .455, -.150), m1=(.180, .315, .235), m2=(.180, .312, .06), m3=(.198, .348, -.085))
    lipat(Q, ['w1 w0 l1 g0 g1', 'g0 l1 l2 m1 f0', ('m1 l2 l3 l4 m3 m2', KASAR), 'f0 m1 m2 m3 f2 f1', 'm3 l4 l5 f3 f2'], PLASTIK, (.21, .20, .16), nama='pijakan_kaki')
    for i in range(5): z = .20 - .062 * i; kotak(((.209), .3150 + (.0 if z > .05 else (.05 - z) * .16), z), (.040, .003, .010), 0 if z > .05 else -9, KARET, .001, 'karet_kaki'); kotak((-.209, .3150 + (.0 if z > .05 else (.05 - z) * .16), z), (.040, .003, .010), 0 if z > .05 else -9, KARET, .001, 'karet_kaki')
    # outside: sill from the wing to the frame, belly, front face behind the wheel
    U = dict(w0=(.199, .513, .484), l1=(.246, .378, .306), l2=(.240, .310, .272), l3=(.242, .310, .15), l4=(.242, .345, -.090), l5=(.236, .432, -.160), j0=(.196, .505, .500), j1=(.190, .420, .455), j2=(.172, .300, .372), j3=(.150, .222, .305), b2=(.200, .232, .262), b3=(.216, .228, .10), b4=(.214, .226, -.10), b5=(.212, .240, -.180), u1=(.120, .202, .265), u2=(.130, .204, .08), u3=(.118, .204, -.155), q0=(0, .206, .285), q2=(0, .204, .08), q3=(0, .205, -.155), n1=(.10, .455, .440), n2=(.095, .32, .360), n0=(0, .44, .432), n3=(0, .31, .352), nt=(.12, .505, .455), nz=(0, .505, .45))
    lipat(U, ['w0 j0 j1 l1', 'j1 j2 l2 l1', 'j2 j3 b2 l2', ('l2 b2 b3 l3', KILAP), ('l3 b3 b4 l4', KILAP), 'l4 b4 b5 l5', 'b2 j3 u1', 'b2 u1 u2 b3', 'b3 u2 u3 b4', 'b4 u3 b5', ('u1 q0 q2 u2', KASAR), ('u2 q2 q3 u3', KASAR), 'j0 nt n1 j1', 'j1 n1 n2 j2', 'j2 n2 u1 j3', ('nt nz n0 n1', KASAR), ('n1 n0 n3 n2', KASAR), ('n2 n3 q0 u1', KASAR)], PLASTIK, (0, .34, .15), utuh=True, nama='bawah')
    for s in (1, -1):
        for y, z, x in ((.445, .435, .2085), (.385, .400, .2100)): lipat(dict(a=(x + .003, y + .020, z + .012), b=(x + .012, y - .004, z - .030), c=(x - .004, y - .018, z - .004)), ['a b c'], PLASTIK, (.1, y, z - .05), b=.0015, tebal=.004, sisi=(s,), nama='sirip')

# ---------- body under the seat, tail ----------
E = dict(k=(.149, .815, -.670), a=(.158, .792, -.555), b=(.170, .766, -.470), c=(.178, .702, -.330), d=(.170, .668, -.200), e=(.147, .650, -.093), f=(.110, .627, -.066), g=(.150, .616, -.100), h=(.190, .612, -.246), l=(.190, .549, -.207), m=(.196, .557, -.320), n=(.190, .590, -.425), p=(.189, .742, -.577), r=(.223, .662, -.352), r1=(.205, .738, -.500), r2=(.192, .640, -.185), s1=(.172, .764, -.606), s2=(.1935, .7375, -.515), s3=(.203, .684, -.352))
def badan():
    o = (0, .68, -.35)
    lipat(E, ['k a s1 s2 s3 r r1 p', ('a b c s3 s2 s1', HITAMCAT), 'c d e r2 r s3', 'p r1 r m n', 'r r2 h l m', 'r2 e f g h'], CAT, o, nama='ekor_cat')
    lipat(dict(a=(.1905, .7480, -.555), b=(.2040, .7270, -.490), c=(.2165, .6910, -.395), d=(.2185, .6830, -.390), e=(.2060, .7180, -.488)), ['a b c d e'], MERAHC, (0, .60, -.45), b=.0006, tebal=.001, lapis=False, nama='kilat')
    # carbon side under the seat nose, down to the tunnel
    S = dict(c5=(.072, .622, .020), f=(.104, .624, -.066), g=(.146, .613, -.100), h=(.184, .609, -.246), l=(.186, .548, -.208), k5=(.181, .541, -.139), k4=(.160, .551, -.093), s1=(.098, .650, -.05), s0=(.070, .648, .018), a5=(.187, .503, -.148))
    lipat(S, ['c5 f g k4', 'g h l k5 k4', 'c5 s0 s1 f', 'l a5 k5'], KASAR, (0, .56, -.12), nama='samping_jok')
    # strut from the tail to the belly with the glossy inlay, and the slot beside it
    U = dict(n=(.187, .588, -.425), m=(.193, .555, -.320), l=(.187, .547, -.207), a5=(.186, .503, -.146), f3=(.207, .455, -.150), l5=(.2325, .434, -.150), b5=(.2095, .242, -.170), b6=(.186, .207, -.155), x1=(.180, .580, -.447), x2=(.215, .505, -.390), x3=(.228, .420, -.325), x4=(.232, .330, -.262), x5=(.205, .245, -.222), y1=(.236, .500, -.300), y2=(.240, .385, -.215), s=(.205, .230, -.195))
    lipat(U, ['x1 n m y1 x2', 'm l a5 f3 l5 y1', 'x2 y1 y2 x4 x3', 'y1 l5 b5 y2', 'y2 b5 s x5 x4', 'b5 b6 s'], PLASTIK, (0, .45, -.18), nama='tiang')
    lipat(dict(a=(.2335, .486, -.336), b=(.2415, .472, -.274), c=(.2445, .372, -.196), d=(.2360, .350, -.262)), ['a b c d'], KILAP, (0, .42, -.25), b=.004, tebal=.008, nama='sisipan', lapis=False)
    # black flank below the paint and round the lamp, tail end, floor
    K = dict(k=(.146, .813, -.671), p=(.186, .740, -.578), n=(.186, .590, -.427), q1=(.172, .580, -.450), q2=(.162, .605, -.530), q3=(.150, .668, -.630), q4=(.132, .722, -.735), q5=(.080, .757, -.803), v0=(0, .755, -.812), lf=(.181, .752, -.648), lt=(.170, .788, -.712), lb=(.172, .742, -.690), l2=(.115, .803, -.798), l3=(.060, .809, -.842), l0=(0, .809, -.846), lb2=(.108, .766, -.785), lb3=(.058, .784, -.830), lb0=(0, .786, -.835), u1=(.128, .832, -.700), u2=(.095, .836, -.800), u3=(.050, .832, -.832), u0=(0, .834, -.836), y0=(0, .845, -.700), yk=(.110, .842, -.640), yk0=(0, .846, -.640), z1=(.10, .575, -.450), z2=(.09, .60, -.53), z3=(.085, .66, -.63), z4=(.07, .715, -.735), o1=(0, .575, -.45), o2=(0, .60, -.53), o3=(0, .66, -.63), o4=(0, .715, -.735))
    lipat(K, ['k p lf lt', 'p n q1 q2 q3 lb lf', 'q3 q4 lb2 lb', 'q4 q5 lb3 lb2', 'q5 v0 lb0 lb3', 'k lt l2 u2 u1', 'l2 l3 u3 u2', 'l3 l0 u0 u3', 'k u1 yk', 'u1 u2 u3 u0 y0 yk0 yk', ('q1 z1 z2 q2', KASAR), ('q2 z2 z3 q3', KASAR), ('q3 z3 z4 q4', KASAR), ('q4 z4 o4 v0 q5', KASAR), ('z1 o1 o2 z2', KASAR), ('z2 o2 o3 z3', KASAR), ('z3 o3 o4 z4', KASAR)], PLASTIK, (0, .72, -.62), utuh=True, nama='buntut')
    lipat(dict(a=(.176, .650, -.590), b=(.189, .665, -.565), c=(.196, .600, -.470), d=(.186, .586, -.466), e=(.170, .610, -.535)), ['a b c d e'], KASAR, (0, .66, -.50), b=.003, tebal=.008, nama='sisipan', lapis=False)
    # lamp: a red band right across, clear wedges in it
    M = dict(lf=(.183, .753, -.650), lt=(.171, .787, -.714), lb=(.174, .743, -.692), l2=(.116, .802, -.801), l3=(.060, .8085, -.845), l0=(0, .8085, -.849), lb2=(.109, .767, -.788), lb3=(.058, .785, -.833), lb0=(0, .787, -.838), mk=(.090, .790, -.816))
    lipat(M, ['lf lt lb', 'lt l2 lb2 lb', 'l2 l3 lb3 lb2', 'l3 l0 lb0 lb3'], MERAH, (0, .78, -.55), utuh=True, b=.0015, tebal=.003, nama='lampu_belakang', lapis=False)
    lipat(dict(a=(.1770, .7510, -.6830), b=(.1700, .7815, -.7220), c=(.112, .7950, -.8070), d=(.078, .7920, -.8290), e=(.1090, .7710, -.7930)), ['a b c d e'], (.50, .33, .32, .14, .1), (0, .78, -.60), b=.001, tebal=.001, lapis=False, nama='lampu_belakang')
    # bridge that holds the shock absorbers, with the small wing behind it
    H = dict(a=(.142, .735, -.640), b=(.120, .728, -.735), c=(.128, .648, -.632), d=(.112, .640, -.728), e=(.080, .725, -.742), f=(.082, .645, -.738), g=(.080, .650, -.630), a0=(.150, .700, -.625))
    lipat(H, ['a b d c', 'b e f d', 'c d f g'], PLASTIK, (.09, .70, -.69), nama='braket'); lipat(dict(a=(.142, .695, -.700), b=(.130, .690, -.745), c=(.075, .694, -.835), d=(0, .686, -.838), a1=(.138, .672, -.700), b1=(.128, .664, -.745), c1=(.074, .682, -.835), d1=(0, .676, -.838), e=(0, .690, -.74), e1=(0, .668, -.74)), ['a b c d e', 'a1 b1 c1 d1 e1', 'a b b1 a1', 'b c c1 b1', 'c d d1 c1'], PLASTIK, (0, .681, -.77), utuh=True, b=.002, nama='braket', lapis=False)
    # inside: seat box and what shows between the panels
    kotak((0, .60, -.30), (.24, .20, .36), 0, HITAM, .02, 'rongga'); kotak((0, .70, -.55), (.20, .14, .26), 12, HITAM, .02, 'rongga'); kotak((0, .40, .02), (.22, .30, .34), 0, HITAM, .02, 'rongga'); [balok([(.140, .575, -.40, .012, .016), (.140, .47, -.33, .012, .016), (.140, .33, -.24, .012, .016), (.130, .24, -.19, .012, .014)], RANGKA, 'rangka', (s,)) for s in (1, -1)]

def ekor():  # grab rail: a plate on each side, joined behind the seat
    S = [(.157, .800, -.530, .008, .012), (.166, .828, -.575, .010, .017), (.172, .852, -.640, .012, .016), (.168, .867, -.715, .013, .012), (.142, .876, -.785, .017, .009), (.090, .880, -.830, .020, .008), (.040, .876, -.838, .016, .008), (.018, .868, -.838, .010, .008)]
    for s in (1, -1): balok(S, PLASTIK, 'behel', (s,)); balok([(.050, .872, -.828, .014, .010), (.048, .846, -.775, .016, .010), (.050, .838, -.735, .018, .008)], PLASTIK, 'behel', (s,)); balok([(.160, .862, -.720, .010, .010), (.120, .846, -.700, .012, .010)], PLASTIK, 'behel', (s,))
    pipa([(-.024, .866, -.835, .009), (0, .856, -.833, .009), (.024, .866, -.835, .009)], PLASTIK, 6, 'behel')

# ---------- seat ----------
def jok():
    at = garis([(-.742, .868), (-.735, .884), (-.715, .892), (-.68, .892), (-.60, .884), (-.52, .879), (-.465, .877), (-.44, .868), (-.41, .848), (-.385, .835), (-.34, .827), (-.27, .822), (-.20, .822), (-.14, .827), (-.105, .822), (-.06, .803), (-.02, .782), (.02, .750), (.045, .718), (.056, .692), (.056, .675)]); bw = garis([(-.742, .858), (-.66, .845), (-.60, .820), (-.55, .795), (-.47, .764), (-.40, .728), (-.33, .698), (-.20, .664), (-.09, .649), (0, .645), (.04, .655), (.056, .668)]); lb = garis([(-.742, .085), (-.73, .102), (-.70, .118), (-.62, .136), (-.54, .150), (-.45, .163), (-.36, .172), (-.27, .172), (-.18, .160), (-.09, .132), (-.03, .110), (.02, .092), (.045, .076), (.056, .060)])
    zz = [-.742, -.734, -.72, -.695, -.65, -.60, -.55, -.50, -.47, -.45, -.43, -.41, -.385, -.355, -.32, -.27, -.22, -.17, -.13, -.10, -.07, -.04, -.01, .02, .038, .050, .056]; R = []
    for z in zz:
        t, b, w = at(z), bw(z), lb(z); h = t - b; d = float(np.interp(z, [-.45, -.38, -.15, 0], [.010, .004, .006, .012]))
        kanan = [(0, t - d * .15), (w * .30, t), (w * .58, t - .004), (w * .76, t - .016 - .05 * h), (w * .90, t - .40 * h), (w * .97, t - .72 * h), (w * .955, b + .004), (w * .5, b)]; R.append([(x, y, z) for x, y in kanan] + [(-x, y, z) for x, y in kanan[:0:-1]])
    kulit(R, JOK, 'jok')
    # red seams: a thin line that follows the surface
    def jahit(Z, X_, h=.0016):
        for s in (1, -1):
            P = [np.array([s * a * lb(z), np.interp(a, [0, .3, .58, .76, .90, .97], [at(z), at(z), at(z) - .004, at(z) - .016 - .05 * (at(z) - bw(z)), at(z) - .40 * (at(z) - bw(z)), at(z) - .72 * (at(z) - bw(z))]), z]) for z, a in zip(Z, X_)]; pipa([(*p + np.array([s * .001, .0008, 0]), h) for p in P], MERAHC, 3, 'jahitan')
    jahit([-.56, -.52, -.48, -.445, -.41, -.375, -.35, -.335, -.33], [.30, .45, .58, .67, .74, .80, .86, .92, .97]); jahit([-.105, -.09, -.06, -.03, 0, .02, .035, .045], [.30, .52, .66, .73, .78, .83, .88, .93])
    kulit([[(x, y, z) for x, y in ((-w, b - .018), (w, b - .018), (w * 1.02, b + .002), (-w * 1.02, b + .002))] for z in (-.70, -.55, -.40, -.25, -.10, 0, .035) for w, b in [(lb(z) * .93, bw(z))]], KASAR, 'alas_jok')

# ---------- engine: cooler at the right, belt drive and air box at the left ----------
def mesin():
    kotak((0, .33, -.33), (.20, .20, .30), 0, MESIN, .02, 'karter'); kotak((0, .27, -.50), (.13, .13, .20), 0, COR, .015, 'karter'); pipa([(-.13, .355, -.40, .020), (.13, .355, -.40, .020)], RANGKA, 10, 'poros')
    # radiator: a frame with rounded corners, the core behind wire mesh
    P = bulat([(-.452, .345), (-.440, .390), (-.345, .418), (-.300, .405), (-.232, .222), (-.262, .200), (-.392, .196), (-.418, .213)], .014); I = bulat([(-.424, .338), (-.414, .360), (-.340, .385), (-.312, .374), (-.260, .230), (-.280, .218), (-.386, .218), (-.396, .230)], .010); r = X.ciut(P, .010)
    lempeng(P, -.095, -.195, PLASTIK, .006, 'radiator', False); n = len(I); V = [[x, y, z] for Q, x in ((I, -.1955), (I, -.215), (r[np.linspace(0, len(r) - 1, n).round().astype(int)], -.215), (r[np.linspace(0, len(r) - 1, n).round().astype(int)], -.1955)) for z, y in Q]; _isi('radiator', V, [t for j in range(3) for i in range(n) for a, c in [(j * n + i, j * n + (i + 1) % n)] for t in ([a, c, a + n], [c, c + n, a + n])], PLASTIK)
    q = np.array(I); lo, hi = q.min(0), q.max(0); T = X.telinga(I); p = _isi('kisi_radiator', [(-.202, y, z) for z, y in I], T, (.62, .62, .64, .5, .35), [(.005 + .295 * (z - lo[0]) / (hi[0] - lo[0]), .54 + .29 * (hi[1] - y) / (hi[1] - lo[1])) for z, y in I]); t_ = p['V'][p['F']]; c = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); p['F'] = np.where((c[:, 0] > 0)[:, None], p['F'][:, ::-1], p['F'])
    baut([(-.216, .375, -.432), (-.216, .405, -.318), (-.216, .210, -.400), (-.216, .210, -.250)], .0065); selang([(-.15, .405, -.40), (-.13, .455, -.42), (-.09, .47, -.36), (-.06, .45, -.28)], .011, KARET, 7); selang([(-.14, .46, -.46), (-.165, .43, -.44), (-.17, .40, -.42)], .007, KARET, 5)
    # air box: upper case with a flange of bolts, its lower edge scalloped
    A = [(-.300, .425), (-.330, .468), (-.440, .497), (-.545, .528), (-.680, .518), (-.722, .468), (-.748, .392), (-.718, .355), (-.655, .348), (-.560, .362), (-.450, .385), (-.365, .400)]
    P = bulat(A, .016); lempeng(P, .110, .150, KASAR, .003, 'rumah_filter'); D = lambda d, x, dy=0: [(x, y + dy, z) for z, y in X.ciut(np.array(A), d)]
    kulit([D(.010, .150), D(.013, .170), D(.024, .196), D(.040, .208, .002)], KASAR, 'rumah_filter'); baut([(.151, y, z) for z, y in X.ciut(np.array(A), .003)], .0075, RANGKA, .006)
    for i in range(3): kotak((.196, .432 + .004 * i, -.352 - .022 * i), (.010, .030, .008), 25, HITAM, .001, 'celah')
    # belt case below it, with the glossy cover
    C = [(-.268, .335), (-.282, .385), (-.330, .392), (-.440, .378), (-.580, .358), (-.690, .340), (-.728, .296), (-.718, .238), (-.640, .205), (-.540, .212), (-.400, .240), (-.300, .262)]
    P = bulat(C, .022, 3); lempeng(P, .070, .150, MESIN, .008, 'kotak_sabuk'); J = lambda d, x: [(x, y, z) for z, y in X.ciut(np.array(C), d)]; kulit([J(.008, .150), J(.012, .172), J(.022, .190), J(.040, .196)], PLASTIK, 'kotak_sabuk')
    lempeng(bulat([(-.405, .325), (-.470, .350), (-.600, .336), (-.690, .312), (-.706, .262), (-.640, .222), (-.540, .230), (-.430, .275)], .016), .192, .209, KILAP, .006, 'kotak_sabuk', False); lempeng(bulat([(-.500, .285), (-.525, .305), (-.625, .295), (-.640, .270), (-.615, .250), (-.520, .258)], .008), .2085, .213, PLASTIK, .002, 'kotak_sabuk', False)
    baut([(.196, y, z) for z, y in ((-.300, .360), (-.345, .372), (-.320, .280), (-.420, .262))], .007); lempeng(bulat([(-.275, .255), (-.300, .215), (-.360, .190), (-.480, .180), (-.500, .210), (-.400, .245)], .012), .050, .125, COR, .006, 'karter'); [kotak((.127, .200 + .012 * i, -.40), (.005, .004, .13), 6, BAJA, .001, 'karter') for i in range(3)]; putar((.150, .262, -.235), (1, 0, 0), [(0, .026), (.018, .026), (.022, .020), (.022, .010), (.026, .010), (.026, 1e-9)], RANGKA, 16, 'poros')
    # what shows between the case and the body: hoses, throttle body, cables
    kotak((.02, .47, -.33), (.09, .07, .08), 0, MESIN, .012, 'karburator'); selang([(.10, .46, -.30), (.13, .50, -.36), (.12, .52, -.45), (.09, .50, -.55)], .008, KARET, 6); selang([(.135, .43, -.27), (.150, .46, -.31), (.135, .49, -.38)], .0045, KARET, 5); selang([(-.05, .50, -.30), (-.10, .50, -.40), (-.09, .47, -.50)], .008, KARET, 6)
    # centre stand and side stand
    for s in (1, -1): pipa([(s * .055, .200, -.265, .012), (s * .085, .165, -.400, .011), (s * .098, .150, -.520, .010), (s * .125, .146, -.545, .010)], RANGKA, 7, 'standar'); kotak((s * .112, .146, -.548), (.050, .010, .034), 0, RANGKA, .002, 'standar')
    pipa([(-.09, .205, -.262, .011), (.09, .205, -.262, .011)], RANGKA, 7, 'standar'); pipa([(.090, .160, -.45, .008), (.130, .164, -.50, .008), (.158, .182, -.60, .008), (.178, .190, -.615, .009)], RANGKA, 6, 'standar'); pipa([(.105, .215, -.100, .011), (.145, .196, -.140, .010), (.152, .190, -.300, .009)], RANGKA, 7, 'standar'); kotak((.154, .188, -.312), (.026, .010, .040), 0, RANGKA, .002, 'standar'); pipa([(.02, .195, -.255, .006), (.05, .16, -.38, .006)], BAJA, 5, 'per')
    lempeng(bulat([(-.130, .212), (-.125, .180), (-.105, .166), (-.085, .180), (-.080, .212)], .010), -.07, -.09, RANGKA, .003, 'braket')

# ---------- exhaust, right side ----------
def knalpot():
    P = kurva([(-.030, .235, -.20), (-.060, .190, -.215), (-.095, .178, -.260), (-.112, .158, -.340), (-.128, .150, -.405), (-.150, .180, -.440), (-.170, .215, -.470), (-.182, .235, -.495)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 15, 21], [.0165, .0175, .022])]), (.27, .25, .22, .36, .7), 10, 'pipa_knalpot'); putar(P[10], P[11] - P[9], [(0, .0215), (.012, .0215), (.012, .017)], BAJA, 10, 'klem')
    A, B_ = np.array([-.190, .262, -.500]), np.array([-.212, .512, -.835]); d = (B_ - A) / np.linalg.norm(B_ - A); l = np.linalg.norm(B_ - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1])
    O = lambda t, w, h, n=20, g=0: [A + d * t + u * (p + g) + v * q for p, q in cincin(w, h, n, 2.4)]
    kulit([O(-.012, .026, .028), O(.02, .045, .050), O(.075, .062, .072), O(.12, .066, .078), O(l - .075, .066, .078), O(l - .060, .064, .076), O(l - .056, .0665, .0785), O(l - .030, .064, .075), O(l + .002, .052, .060), O(l + .010, .036, .042), O(l + .008, .030, .034)], (.019, .019, .020, .58, .1), 'knalpot')
    lub = lambda t, w, h: [A + d * t + u * p + v * (q + .004) for p, q in bulat([(-w, -h), (w, -h), (w * 1.1, h * .5), (w * .5, h), (-w * .5, h), (-w * 1.1, h * .5)], .006, 2)]
    kulit([lub(l + .004, .019, .028), lub(l + .020, .018, .027), lub(l + .021, .013, .021), lub(l + .010, .012, .020)], RANGKA, 'ujung_knalpot'); kulit([lub(l + .009, .0125, .0205), lub(l + .0135, .012, .020)], HITAM, 'ujung_knalpot')
    # shield: folded plate with a ribbed inlay, wide in front
    S = dict(a=(.232, .562, -.800), b=(.228, .562, -.850), c=(.262, .470, -.880), d=(.274, .395, -.815), e=(.268, .268, -.660), f=(.232, .224, -.508), g=(.226, .220, -.470), h=(.268, .330, -.528), i=(.262, .405, -.548), j=(.250, .415, -.600), k=(.244, .445, -.640), m1=(.284, .505, -.780), m2=(.287, .420, -.785), m3=(.286, .312, -.665), m4=(.283, .388, -.612))
    lipat({q: np.array(p) * [-1, 1, 1] for q, p in S.items()}, ['a b c m1', 'c d m2 m1', 'd e m3 m2', 'e f h m3', 'f g h', 'h i j m4 m3', 'j k a m1 m4', ('m1 m2 m3 m4', PLASTIK)], (.022, .022, .023, .55, 0), (-.14, .42, -.70), b=.003, tebal=.004, sisi=(1,), nama='tameng')
    a, b = np.array([-.2865, .455, -.7825]), np.array([-.2860, .350, -.640]); w = np.array([0, .60, .44]) * .058
    for i in range(9): p = a + (b - a) * (.06 + .11 * i); c = np.array([p - w * (.62 if i < 7 else .45), p + w * (.60 if i < 8 else .45)]); lipat(dict(a=c[0] + [-.0012, .003, .003], b=c[1] + [-.0012, .003, .003], c=c[1] + [-.0012, -.004, -.004], d=c[0] + [-.0012, -.004, -.004]), ['a b c d'], KASAR, (-.1, .4, -.7), b=.0012, tebal=.002, sisi=(1,), lapis=False, nama='tameng')
    kotak((-.2875, .352, -.640), (.004, .034, .007), 0, HITAM, .001, 'celah'); baut([(-.262, .505, -.755), (-.272, .368, -.560), (-.272, .270, -.630)], .0085, RANGKA)

# ---------- rear: arm, shock absorbers, inner mudguard, plate carrier ----------
def belakang():
    # cast arm on the right with its holes, axle nut
    lempeng(bulat([(-.815, .352), (-.822, .322), (-.795, .285), (-.745, .235), (-.700, .205), (-.500, .195), (-.450, .215), (-.470, .300), (-.520, .330), (-.590, .275), (-.660, .262), (-.735, .300), (-.785, .350)], .012), -.098, -.118, COR, .004, 'lengan'); putar((-.118, *AB), (-1, 0, 0), [(0, .030), (.012, .028), (.014, .018), (.026, .017), (.026, 1e-9)], RANGKA, 12, 'as'); baut([(-.118, .352, -.808), (-.118, .305, -.755), (-.118, .270, -.700), (-.118, .200, -.505)], .0095); pipa([(-.118, *AB, .010), (.110, *AB, .010)], BAJA, 8, 'as'); putar((.100, *AB), (1, 0, 0), [(0, .024), (.016, .022), (.016, 1e-9)], MESIN, 12, 'as')
    for s in (1, -1):  # shock absorbers: damper, spring that is wound tighter on top
        A, C = np.array([s * .108, .660, -.672]), np.array([s * .108, .368, -.738]); d = (C - A) / np.linalg.norm(C - A); L = np.linalg.norm(C - A); f = lambda t, r: (*(A + d * t), r); pipa([f(0, .014), f(.035, .014), f(.036, .022), f(.15, .022), f(.152, .016), f(L - .055, .016), f(L - .054, .023), f(L - .035, .023), f(L - .034, .013), f(L, .013)], RANGKA, 9, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 100); g = 2 * np.pi * (15 * t - 5 * t * t); pipa([(*(A + d * (.012 + (L - .068) * (.16 * a + .84 * a ** 1.35)) + .0305 * (u * np.cos(b) + v * np.sin(b))), .0043) for a, b in zip(t, g)], KILAP, 3, 'per'); kotak(C, (.026, .034, .034), 0, COR, .005, 'peredam')
    # inner mudguard over the tyre, and the outer one that carries the plate
    def sabuk(q0, q1, n, rr, ww, dd, mat, nama):
        R = []
        for a in np.radians(np.linspace(q0, q1, n)): q = np.degrees(a); r, w, e = rr(q), ww(q), dd(q); t = np.array([-1, -.94, -.55, 0, .55, .94, 1]); h = np.array([1, .25, .04, 0, .04, .25, 1]); L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, AB[0] + g * np.sin(a), AB[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
        kulit(R, mat, nama)
    sabuk(10, 96, 14, garis([(10, .300), (50, .296), (80, .306), (96, .312)]), garis([(10, .070), (30, .082), (80, .080), (96, .060)]), garis([(10, .02), (30, .06), (60, .075), (96, .03)]), KASAR, 'spatbor_dalam')
    sabuk(98, 158, 10, garis([(98, .300), (115, .300), (140, .302), (158, .300)]), garis([(98, .040), (106, .066), (140, .074), (158, .076)]), garis([(98, .01), (112, .035), (158, .045)]), PLASTIK, 'spatbor_belakang')
    lipat(dict(a=(.050, .560, -.770), b=(.040, .545, -.850), c=(.046, .528, -.930), d=(.030, .522, -.945), e=(0, .530, -.950), f=(0, .553, -.850), g=(0, .568, -.765), h=(.056, .520, -.850)), ['g a b f', 'f b c d e', 'a h c b'], PLASTIK, (0, .46, -.83), utuh=True, b=.002, nama='spatbor_belakang')
    lipat(dict(a=(.072, .345, -.945), b=(.078, .280, -.968), c=(.074, .205, -.972), d=(.050, .180, -.968), a0=(0, .350, -.952), b0=(0, .285, -.980), c0=(0, .206, -.984), d0=(0, .178, -.974)), ['a b b0 a0', 'b c c0 b0', 'c d d0 c0'], PLASTIK, (0, .27, -.80), utuh=True, b=.003, tebal=.006, nama='lidah')
    kotak((0, .487, -.918), (.092, .024, .014), 0, PLASTIK, .003, 'mata_kucing'); kotak((0, .487, -.926), (.084, .018, .008), 0, MERAH, .003, 'mata_kucing'); kotak((0, .398, -.931), (.180, .150, .006), 18, KASAR, .002, 'dudukan_pelat')
    for s in (1, -1):  # carrier arms from the axle to the plate
        balok([(.106, .205, -.640, .007, .020), (.112, .270, -.735, .008, .026), (.112, .345, -.835, .008, .022), (.098, .410, -.905, .008, .018)], PLASTIK, 'lengan_pelat', (s,)); balok([(.112, .330, -.720, .007, .012), (.113, .372, -.800, .007, .012), (.105, .412, -.890, .007, .014)], PLASTIK, 'lengan_pelat', (s,)); kotak((s * .120, .352, -.925), (.030, .030, .012), 18, PLASTIK, .002, 'lengan_pelat'); lempeng(bulat([(-.918, .400), (-.900, .396), (-.930, .318), (-.946, .312), (-.950, .328)], .007), s * .134, s * .143, AMBER, .002, 'mata_kucing'); baut([(s * .121, .250, -.705), (s * .121, .345, -.828)], .008, RANGKA)
    selang([(-.115, .24, -.50), (-.125, .30, -.44), (-.11, .38, -.36)], .0042, KARET, 5); selang([(-.12, .355, -.80), (-.10, .33, -.60), (-.10, .24, -.52)], .0038, KARET, 5)

# ---------- wear: a scooter that is ridden every day ----------
# The method of tools/satria.py: broad wear (dust, fading, heat, brake dust) lies in the corner colours, fine wear in the picture. DASAR is "no change" there.
from satria import derau, landai, _campur, NP, DASAR, PETAK
SKALA, ZP, YP = 560, -.69, .995  # pixels per metre and upper left corner (z, y) of the chart of the paint
def aus(L):
    b = np.column_stack([L['C'][:, :3], L['RM']]); q = np.any([np.abs(b - np.array(m)).max(1) < 2e-3 for m in (CAT, HITAMCAT)], axis=0) * 1
    t = np.repeat(q[L['F']].max(1), 3); _, i, j = np.unique(np.column_stack([L['F'].ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3); peta = t[i]
    P = L['V'][L['F']]; sb = np.repeat(np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1), 3); lebar = np.array([tuple(q) in RATA for q in np.round(L['V'] * 1e5).astype(int)])[L['F']].any(1); sb[~np.repeat(lebar, 3)] = 3; _, i, j = np.unique(np.column_stack([L['F'].ravel(), sb]), axis=0, return_index=True, return_inverse=True); peta = peta[L['F'].ravel()[i]]; sb = sb[i]; L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3)  # folded panels get the picture from the side that each face looks to
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; UV0 = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy()
    polos = np.abs(UV0 - X.PUTIH).max(1) < 1e-6; ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m)
    n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.50, .18, y); d3 = np.clip(1 - np.abs(x) / .3, 0, 1)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]; dada = np.random.default_rng(7).random(kep.max() + 1)[kep]
    cat, plastik, gelap, logam, pelek = ini(CAT, HITAMCAT), ini(PLASTIK, KASAR, ABUP, (.022, .022, .023, .55, 0)), ini(MESIN, RANGKA, (.019, .019, .020, .58, .1)), ini(ALU, BAJA, COR), ini(PELEK); tapak = ~polos & (UV0[:, 1] < .505); ban = ini(X.BAN); pipa_ = ini((.27, .25, .22, .36, .7)); kilap = ini(KILAP)
    # black plastic greys where the sun reaches it, its edges are rubbed paler, knees and heels polish the tunnel
    campur(plastik, landai(.40, .60, y) * landai(.3, .95, atas) * (.25 + .4 * n1), (.040, .040, .039), .66); campur(plastik, landai(.03, .25, -lek) * (.15 + .5 * n2), (.070, .069, .066), .5); campur(gelap, .20 + .3 * n1, (.028, .027, .026), .58)
    lutut = plastik & (np.abs(x) > .09) & (z > -.12) & (z < .32) & (y > .44) & (y < .74); campur(lutut, landai(.40, .75, derau(V, .05)) * .55, (.047, .046, .044), .34)
    papan = (y > .29) & (y < .36) & (z > -.15) & (z < .30) & (np.abs(x) > .165) & (N[:, 1] > .5); campur(papan & plastik, .45 + .5 * n1, (.080, .072, .060), .85); campur(papan & plastik, landai(.45, .75, n2) * .55, (.028, .027, .026), .45); campur(papan & ini(KARET), .6, (.055, .052, .047), .6)
    # seat: shiny and paler where the rider sits, creases with dust; grips rubbed
    jok_ = ini(JOK); q = np.exp(-((z + .24) / .105) ** 2 - (x / .10) ** 2) * landai(.2, .8, atas); q2 = np.exp(-((z + .56) / .09) ** 2 - (x / .09) ** 2) * landai(.2, .8, atas); campur(jok_, np.clip(.85 * q + .4 * q2, 0, 1), (.050, .048, .046), .40); campur(jok_, landai(.25, .02, atas) * .35 * n1, (.045, .040, .034), .8)
    campur(ini(KARET) & (np.abs(x) > .22) & (y > 1.0) & (z < .22), .45, (.040, .039, .038), .6)
    # header in bare steel: straw, brown and blue from the heat of the bend; castings dull with a little rust on some bolts
    h = np.clip((-z - .20) / .30, 0, 1); campur(pipa_, landai(.95, .35, h) * (.55 + .4 * n2), (.24, .13, .055), .42, .6); campur(pipa_, np.exp(-((h - .55) / .16) ** 2) * (.35 + .5 * n1), (.085, .070, .11), .40, .6); campur(pipa_, landai(.24, .16, y) * .45 * kotor, DEBU, .8, .1); campur(logam, .25 + .35 * n1, (.16, .155, .145), .6, .5); campur(ini(BAJA) & (dada < .3) & (y < .6), .4 + .3 * n2, (.15, .062, .026), .85, .15)
    # tyres and wheels: dust on the tread, brake dust on the red, thickest at the disc of the front wheel
    campur(ban & tapak, .75, (.060, .056, .050), .97); campur(ban & ~tapak, .30 * kotor, (.042, .038, .033)); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(pelek, np.where(z > 0, .42 + .15 * (x > .01), .38) * kotor * (.35 + .65 * landai(.08, .15, rr)), (.070, .040, .028), .75, .05); campur(gelap & (z > .5) & (y < .40), landai(.40, .24, y) * .5 * kotor, (.095, .072, .050), .8, .1)
    # road dust: thicker the lower, on what faces up and behind the wheels
    td = bawah * kotor * (.10 + .24 * atas); td = np.where(cat, landai(.66, .52, y) * kotor * .22, td); td = np.where((z < -.72) & (y > .16) & (N[:, 1] < .3) & plastik, .26 * kotor * landai(.75, .3, y), td); td = np.where((z > .25) & (z < .50) & (y < .50) & (N[:, 2] > .3), .30 * kotor, td); campur((cat | plastik | gelap | logam | kilap) & (rr > .23) | (plastik & (rr < .32)), td, DEBU, .85, 0)
    campur(cat, landai(.10, .30, -lek) * landai(.56, .78, n2) * .40, (.30, .27, .20), .5)
    u, v = UV0.T; U = np.column_stack([u, v]); U[tapak, 1] = v[tapak] * .4; r_ = ~polos & ~tapak & (v < .87) & (u < .31); U[r_] = np.column_stack([u[r_] * .6 + .80, .642 + (v[r_] - .54) / .29 * .112]); c_ = ~polos & (v > .70) & (u > .6); U[c_, 1] = .212 + (v[c_] - .705) / .21 * .146
    U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, .645 * 0 + (PETAK['putih'][3] - 6) / NP]; kena = peta == 1; U[kena] = np.column_stack([(z[kena] - ZP) * SKALA + 4, (YP - y[kena]) * SKALA + PETAK['cat'][1] + 4]) / NP; assert (U[kena] > [0, PETAK['cat'][1] / NP]).all() and (U[kena] < [PETAK['cat'][2] / NP, PETAK['cat'][3] / NP]).all()
    umum = polos & (peta == 0) & (plastik | gelap | logam | pipa_ | jok_ | pelek | kilap | ini(KARET, PERAK) | (ban & ~tapak)); x0, y0, x1, y1 = PETAK['umum']; P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(11); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        q = urut[batas[i]:batas[i + 1]]; q = q[umum[q]]
        if not len(q): continue
        for t in range(4):
            q = urut[batas[i]:batas[i + 1]]; q = q[umum[q] & (sb[q] == t)]
            if len(q): Q = V[q]; k = t if t < 3 else besar[kep[q[0]]]; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena = kena | umum; W[kena] /= DASAR; C = C.copy(); C[:, :3] = W; print('wear: corners in the charts', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}, gambar()

def gambar():  # tread, disc and the tile of all plain parts as in tools/satria.py; the core of the radiator and the chart of the paint are drawn here
    lama = S0.gambar(np.array([[.01, .80], [.05, .85], [.02, .88]])); n = NP; g = np.random.default_rng(2022); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); G = lin(lama)
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(h, w, L, lebar):
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    x0, y0, x1, y1 = PETAK['umum']; G[y0:y1, x0:x1] = DASAR * (G[y0:y1, x0:x1] / DASAR) ** .6  # the plastic of this bike is younger than the metal of the Satria
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; zz = ((np.arange(w) - 4) / SKALA + ZP)[None]; f = landai(.70, .53, yy) * (.20 + .10 * bising(h, w, 40) + .07 * bising(h, w, 12)); f = np.clip(f + .22 * np.clip(bising(h, w, 3) - 1.4 + 1.2 * f, 0, 1) * landai(.80, .55, yy), 0, .7)
    r = np.exp(.030 * bising(h, w, 30) + .020 * bising(h, w, 4)); titik = lambda z, y, sz, sy, k, l, a, sa, s: [((z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(.46, .68, .04, .05, 34, 26, .4, .4, .9) + titik(.36, .92, .05, .03, 30, 24, .5, .4, .9) + titik(.50, .88, .05, .04, 18, 14, .8, .6, .8) + titik(-.30, .64, .07, .03, 40, 30, .3, .25, .9) + titik(-.52, .73, .07, .04, 26, 20, .6, .4, .8) + titik(-.10, .63, .03, .012, 20, 12, .1, .4, .9)
    T = titik(.45, .72, .08, .08, 26, 7, 0, 1.5, -.55) + titik(.42, .60, .04, .04, 24, 5, 0, 1.5, -.6) + titik(-.35, .64, .12, .06, 24, 7, 0, 1.5, -.5)
    s = gores(h, w, S, .5) * .7 + gores(h, w, T, .9); G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.42, .50, .60])) + s[..., None], .3, 2.6)
    x0, y0, x1, y1 = 808, 652, 1024, 780; k = 4; im = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k), 9); dr = ImageDraw.Draw(im)  # wire mesh: rows of short dashes and wavy uprights over the dark fins
    for i in range(24): X_ = (6 + i * 9) * k; dr.line([(X_ + (3 * k if j % 2 else 0), j * 4 * k) for j in range(33)], fill=(95 if i % 3 else 140), width=int(1.6 * k), joint='curve')
    for j in range(13): dr.line([(0, (5 + j * 9.5) * k), ((x1 - x0) * k, (5 + j * 9.5) * k)], fill=70, width=k)
    dr.rectangle((0, 118 * k, 216 * k, 128 * k), fill=255); G[y0:y1, x0:x1] = lin(im.resize((x1 - x0, y1 - y0), Image.LANCZOS))[..., None]
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    L, im = aus(L)
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_srgt', [L], im, size); print('p_srgt:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()

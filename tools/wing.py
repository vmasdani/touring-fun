# Builds a large six-cylinder tourer (jalan-desa/assets/models/p_wing.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/wing.py  and then  python -P tools/cat_motor.py wing        (--daftar, --potong, --miring as in tools/gs.py)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved: grips, switches, brake fluid cups and levers (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the blocks of tools/xsr.py, srgt.py, xmax.py and gs.py. The corners of the panels are
# measured: the cameras of six photographs (both sides, front three-quarter, two of the front, rear) were fitted together with the wheels on the road at 1.695 m, and every corner seen in
# two or more of them was triangulated (a few millimetres). The colour is ours; no badge, name or lettering is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G0, xmax as G1, gs as G
from scipy.interpolate import PchipInterpolator as PI
from srgt import balok, RATA
from xmax import lipat  # folds of less than `lembut` degrees are shaded as one curve
from gs import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, cincin, garis, cakram, baut, bilah, dua, cap, pipa2, batang, bidang, piringan
_isi = X._isi

AD, AB = np.array([.320, .8475]), np.array([.314, -.8475])  # axles: y, z
CAT = (.010, .070, .082, .3, .22)  # the paint: deep petrol green. Nothing else has this pair of roughness and metalness
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = G.PLASTIK, G.KASAR, G.KILAP, G.RANGKA, G.MESIN, G.KARET, G.JOK
ALU, BAJA, KROM, HITAM, COR, BENING, MERAH, AMBER = G.ALU, G.BAJA, G.KROM, G.HITAM, G.COR, G.BENING, G.MERAH, G.AMBER
TUTUP, SATIN, PELEK, LAMPU = (.36, .365, .37, .30, .70), (.20, .20, .205, .36, .70), (.27, .27, .28, .34, .70), (.86, .88, .90, .12, .05)
G.CAT, G.SKALA, G.ZP, G.YP, G.AD, G.AB = CAT, 310, -1.42, 1.375, AD, AB; G0.PELEK = PELEK  # read by aus(), gambar() and roda() of the other scripts

def sabuk(ax, q0, q1, n, rr, ww, dd, mat, nama, sg=7):  # a trough round a wheel
    R = []
    for q in np.linspace(q0, q1, n): a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); f = np.linspace(np.pi, 0, sg); t = np.sign(np.cos(f)) * np.abs(np.cos(f)) ** .6; h = 1 - np.abs(np.sin(f)) ** .75; L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, ax[0] + g * np.sin(a), ax[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .005) for c, g in reversed(L)]])
    kulit(R, mat, nama)

KB = [(0, 1.112, .715), (.070, 1.114, .703), (.130, 1.119, .672), (.175, 1.128, .620), (.203, 1.145, .565), (.219, 1.175, .525), (.225, 1.215, .492)]  # lower and upper edge of the clear screen
KA = [(0, 1.460, .356), (.070, 1.458, .350), (.130, 1.450, .336), (.168, 1.437, .318), (.188, 1.412, .318), (.200, 1.360, .358), (.214, 1.285, .428)]

NORMAL = {}  # corners of the curved panels by place: their normal, see simpan()
def licin(P, L, mat, dalam, utuh=False, nama='licin', b=.0028, tebal=.007, lapis=True, tekuk='', alur='', lembut=42, h=.045, R=.9, tarik=120, pegas=15000, dasar=.007, belakang=KASAR, sisi=(1, -1)):
    """A panel of pressed sheet through the same corners as lipat() of srgt.py: cut into triangles of about `h`, pulled into one smooth skin that passes through every corner, and crowned to a radius of about `R`.
    Sharp stay the edges in `tekuk` ('a-b-c d-e'), those that bend more than `lembut` degrees and the rim; an edge in `alur` is a real groove, `dasar` deep. The other folds are only curves. The rim stays straight from corner to corner."""
    P = {k: np.array(v, float) for k, v in P.items()}; L = [f.split() for f in L]; rantai = lambda s: [e for q in s.split() for w in [q.split('-')] for e in zip(w, w[1:])]; tekuk, alur = rantai(tekuk), rantai(alur)
    if utuh:
        kem = {k: k if abs(v[0]) < 1e-6 else k + "'" for k, v in P.items()}; P.update({kem[k]: v * [-1, 1, 1] for k, v in list(P.items()) if kem[k] != k}); L = L + [[kem[k] for k in f][::-1] for f in L if any(kem[k] != k for k in f)]; L = [f for i, f in enumerate(L) if not any(set(f) == set(g) for g in L[:i])]; tekuk, alur = (E + [(kem[p], kem[q]) for p, q in E] for E in (tekuk, alur))
    nm = [k for k in P if any(k in f for f in L)]; no = {k: i for i, k in enumerate(nm)}; V = [P[k] for k in nm]; dalam = np.array(dalam, float); newell = lambda Q: np.sum(np.cross(Q, np.roll(Q, -1, 0)), 0); unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); Lk = [[no[k] for k in f] for f in L]
    arah = lambda f: (lambda Q: unit(newell(Q)) @ (Q.mean(0) - dalam))(np.array([V[i] for i in f])); sisi_ = lambda f: list(zip(f, f[1:] + f[:1])); sisa = list(range(len(Lk)))
    while sisa:  # neighbours run round a shared edge in opposite ways, as in lipat()
        i = max(sisa, key=lambda i: abs(arah(Lk[i]))); sisa.remove(i); Lk[i] = Lk[i] if arah(Lk[i]) > 0 else Lk[i][::-1]; antre = [i]
        while antre:
            e = set(sisi_(Lk[antre.pop()]))
            for j in [j for j in sisa if any(q in e or q[::-1] in e for q in sisi_(Lk[j]))]: Lk[j] = Lk[j][::-1] if any(q in e for q in sisi_(Lk[j])) else Lk[j]; sisa.remove(j); antre.append(j)
    F, nf, tepi = [], [], {}; kk = lambda a, c: (a, c) if a < c else (c, a)
    for i, f in enumerate(Lk):
        Q = np.array([V[j] for j in f]); n = unit(newell(Q)); nf.append(n); u = unit(np.cross([0, 1., 0] if abs(n[1]) < .9 else [1., 0, 0], n)); w = np.cross(n, u); A = np.column_stack([Q @ u, Q @ w]); ar = lambda t: np.linalg.det(np.array([A[t[1]] - A[t[0]], A[t[2]] - A[t[0]]])); F += [[f[x] for x in (t if ar(t) > 0 else t[::-1])] for t in X.telinga(A)]
        for e in sisi_(f): tepi.setdefault(kk(*e), []).append(i)
    J = {}  # kind of an edge: 1 sharp, 2 groove, 3 rim
    for e, t in tepi.items(): J[e] = 3 if len(t) == 1 else 0
    for (e, t) in tepi.items():
        if len(t) == 2 and nf[t[0]] @ nf[t[1]] < np.cos(np.radians(lembut)): J[e] = 1
    for E, j in ((tekuk, 1), (alur, 2)):
        for p, q in E: e = kk(no[p], no[q]); assert J.get(e, 3) != 3, (nama, p, q, 'is no inner edge'); J[e] = j
    J = {e: j for e, j in J.items() if j}; F0, V0, inti = [list(t) for t in F], len(V), len(V)
    pj = lambda a, c: np.linalg.norm(V[a] - V[c])
    for _ in range(9):  # cut the long edges, then turn the inner ones towards better triangles
        E = {kk(t[i], t[i - 1]) for t in F for i in range(3)}; tg = {}
        for e in sorted(E):
            if pj(*e) > h * 1.25: tg[e] = len(V); V.append((V[e[0]] + V[e[1]]) / 2)
        if not tg: break
        G_ = []
        for t in F:
            m = [tg.get(kk(t[i], t[(i + 1) % 3])) for i in range(3)]; k = sum(x is not None for x in m)
            if k == 0: G_.append(t)
            elif k == 3: G_ += [[t[0], m[0], m[2]], [m[0], t[1], m[1]], [m[2], m[1], t[2]], m]
            elif k == 1: i = [x is not None for x in m].index(True); G_ += [[t[i], m[i], t[i - 1]], [m[i], t[(i + 1) % 3], t[i - 1]]]
            else: i = [x is None for x in m].index(True); a, c, d = t[i], t[(i + 1) % 3], t[i - 1]; mc, md = m[(i + 1) % 3], m[i - 1]; G_ += [[md, mc, d]] + ([[a, c, mc], [a, mc, md]] if pj(a, mc) < pj(c, md) else [[a, c, md], [c, mc, md]])
        F = G_; J = {**{e: j for e, j in J.items() if e not in tg}, **{kk(x, tg[e]): j for e, j in J.items() if e in tg for x in e}}
        for _ in range(4):
            ed = {}; [ed.setdefault(kk(t[i], t[(i + 1) % 3]), []).append(j) for j, t in enumerate(F) for i in range(3)]; diam = set(); put = 0
            for e, q in ed.items():
                if e in J or len(q) != 2 or q[0] in diam or q[1] in diam: continue
                t0, t1 = F[q[0]], F[q[1]]; i = next(i for i in range(3) if kk(t0[i], t0[(i + 1) % 3]) == e); a, c, d = t0[i], t0[(i + 1) % 3], t0[i - 1]; o = next(x for x in t1 if x not in e)
                if kk(o, d) in ed: continue
                sd = lambda p, x, y: unit(V[x] - V[p]) @ unit(V[y] - V[p]); ng = lambda x, y, z: np.cross(V[y] - V[x], V[z] - V[x]); n0, n1, m0, m1 = ng(a, c, d), ng(c, a, o), ng(a, o, d), ng(o, c, d); nn = unit(n0 + n1)
                if np.arccos(np.clip(sd(d, a, c), -1, 1)) + np.arccos(np.clip(sd(o, a, c), -1, 1)) > np.pi + 1e-3 and unit(n0) @ unit(n1) > .8 and min(unit(m0) @ nn, unit(m1) @ nn) > .7: F[q[0]], F[q[1]] = [a, o, d], [o, c, d]; diam |= set(q); put += 1
            if not put: break
    from scipy.sparse import coo_matrix as coo, diags; from scipy.sparse.linalg import spsolve
    V, F = np.array(V), np.array(F); nV = len(V); T = V[F]; I_, J_, W = [], [], []; luas = np.zeros(nV)
    for i in range(3): a, c, d = F[:, i], F[:, (i + 1) % 3], F[:, (i + 2) % 3]; u, v = V[a] - V[d], V[c] - V[d]; ct = np.clip((u * v).sum(1) / np.maximum(np.linalg.norm(np.cross(u, v), axis=1), 1e-9), .05, 6) / 2; I_ += [a, c]; J_ += [c, a]; W += [ct, ct]; np.add.at(luas, a, np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 6)
    M = coo((np.concatenate(W), (np.concatenate(I_), np.concatenate(J_))), (nV, nV)).tocsr(); K = diags(np.asarray(M.sum(1)).ravel()) - M; pin = np.zeros(nV, bool); pin[[x for e in J for x in e]] = True; bebas = np.flatnonzero(~pin); D = (diags(1 / np.sqrt(luas)) @ K).tocsr()[np.setdiff1d(np.arange(nV), [x for e in J for x in e])]; H = (D.T @ D + K * tarik).tocsr()  # bending, and a little tension against waves
    lunak = np.zeros(nV); lunak[:V0] = pegas; lunak[pin] = 0; H = (H + diags(lunak)).tocsr(); asal = V.copy()  # the measured corners on soft folds hold the skin by a spring: a few millimetres, so that it does not peak there
    if len(bebas): V[bebas] = np.column_stack([spsolve(H[bebas][:, bebas].tocsc(), (lunak[:, None] * asal)[bebas][:, i] - H[bebas][:, np.flatnonzero(pin)] @ V[pin][:, i]) for i in range(3)])
    if '--licin' in sys.argv: print(nama, 'moved by the spring, mm:', {k: round(float(np.linalg.norm(V[i] - asal[i])) * 1000, 1) for i, k in enumerate(nm) if not pin[i] and "'" not in k})
    fn = lambda: np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); tj = np.zeros(nV, bool); tj[[x for e in J for x in e]] = True; bb = np.flatnonzero(~tj); g = fn(); N = np.zeros((nV, 3)); [np.add.at(N, F[:, i], g) for i in range(3)]; N = unit(N)
    if len(bb) and R: q = np.zeros(nV); q[bb] = spsolve(K.tocsr()[bb][:, bb].tocsc(), luas[bb] / R); V += N * q[:, None]  # the crown: nothing at the sharp edges, most in the middle of a panel
    # every corner on a sharp edge once for each side of the edge, a little way in; strips, grooves and small faces between them
    g = fn(); wed = {}; ed = {}; [ed.setdefault((int(t[i]), int(t[(i + 1) % 3])), (j, i)) for j, t in enumerate(F) for i in range(3)]; Vb, Nb, Fb, id_ = [], [], np.zeros_like(F), {}; pusat = {}; per = {}
    [per.setdefault(int(t[i]), []).append((j, i)) for j, t in enumerate(F) for i in range(3)]; urut = {}
    for v in range(nV):
        S = {j: i for j, i in per[v]}; kel = []
        while S:
            j = next((j for j, i in S.items() if kk(v, int(F[j][(i + 1) % 3])) in J), next(iter(S))); a0 = int(F[j][(S[j] + 1) % 3]); G_ = []  # begin where a sharp edge leaves the corner, go round against the clock
            while j in S:
                i = S.pop(j); G_.append(j); x = int(F[j][i - 1])
                if kk(v, x) in J or (v, x) not in ed: break
                j = ed[v, x][0]
            kel.append((a0, x, G_))
        urut[v] = kel
        for a0, x, G_ in kel:
            n = np.zeros(3)
            for j in G_: i = list(F[j]).index(v); p, q = (unit(V[F[j][(i + k) % 3]] - V[v]) for k in (1, 2)); n = n + unit(g[j]) * np.arccos(np.clip(p @ q, -1, 1))
            n = unit(n); pos = V[v]
            if kk(v, a0) in J and kk(v, x) in J and a0 != x: d1, d2 = V[a0] - V[v], V[x] - V[v]; q1, q2 = unit(np.cross(n, d1)), unit(np.cross(d2, n)); t = q1 + q2; bl = min(b, .3 * min(np.linalg.norm(d1), np.linalg.norm(d2))); pos = V[v] + t * bl / max(t @ q1, .35)
            for j in G_: Fb[j][list(F[j]).index(v)] = len(Vb)
            id_[v, a0] = len(Vb); wed[v, x] = len(Vb); Vb.append(pos); Nb.append(n)
    mt = [mat] * len(Vb); Fx = [list(t) for t in Fb]; tambah = lambda p, m: (Vb.append(p), mt.append(m), len(Vb) - 1)[2]; halus_ = len(Nb); Nt = {}
    for v in {x for e in J for x in e}: Nt[v] = unit(sum(Nb[id_[v, a]] for a, x, _ in urut[v]))
    rim = {v: tambah(V[v] - Nt[v] * b, mat) for v in sorted({x for e, j in J.items() if j == 3 for x in e})}; dlmn = {v: tambah(V[v] - Nt[v] * (dasar if len(urut[v]) > 1 or v in rim else 0), (*HITAM[:3], mat[3], mat[4])) for v in sorted({x for e, j in J.items() if j == 2 for x in e})}
    for (a, c), j in sorted(J.items()):
        if j == 3:
            if (a, c) not in ed: a, c = c, a
            p, q = id_[a, c], wed[c, a]; Fx += [[q, p, rim[a]], [q, rim[a], rim[c]]]; continue
        p, q, p1, q1 = id_[a, c], wed[c, a], wed[a, c], id_[c, a]  # p, q: the side left of a to c; p1, q1: the other side
        if j == 1: Fx += [[q, p, p1], [q, p1, q1]]
        else: o0, o1 = dlmn[a], dlmn[c]; Fx += [[q, p, o0], [q, o0, o1], [o1, o0, p1], [o1, p1, q1]]
    for v in Nt:
        kel = urut[v]; mul = {a: (x, id_[v, a]) for a, x, _ in kel}; a = next((a for a in mul if J.get(kk(v, a)) == 3 and (v, a) in ed and (a, v) not in ed), next(iter(mul))); O, lihat = [], set()
        while a in mul and a not in lihat: lihat.add(a); O.append((a, mul[a][1])); a = mul[a][0]
        if v in rim: O.append((None, rim[v]))
        if v in dlmn: Fx += [[dlmn[v], O[i][1], O[(i + 1) % len(O)][1]] for i in range(len(O)) if J.get(kk(v, O[(i + 1) % len(O)][0])) != 2] if v not in rim else [[dlmn[v], O[i][1], O[(i + 1) % len(O)][1]] for i in range(len(O)) if O[(i + 1) % len(O)][0] is None or O[i][0] is None or J.get(kk(v, O[(i + 1) % len(O)][0])) != 2]
        elif len(O) > 2: Fx += [[O[0][1], O[i][1], O[i + 1][1]] for i in range(1, len(O) - 1)]
    if lapis:  # the back of the sheet, flat
        Nk = np.zeros((V0, 3)); [np.add.at(Nk, f, n) for f, n in zip(Lk, nf)]; Nk = unit(Nk); d = [tambah(P[k] - Nk[i] * tebal, belakang) for i, k in enumerate(nm)]; Fx += [[d[x] for x in t[::-1]] for t in F0]
        for f in Lk:
            for a, c in sisi_(f):
                if len(tepi[kk(a, c)]) == 1: r0, r1 = (tambah(P[nm[x]] - Nk[x] * b, belakang) for x in (a, c)); Fx += [[r1, r0, d[a]], [r1, d[a], d[c]]]
    Vb, Fx, mt = np.array(Vb), np.array(Fx), np.array(mt, float); T = Vb[Fx]; Fx = Fx[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]
    for s in ((1,) if utuh else sisi): out.append(dict(name=nama, V=Vb * [s, 1, 1], F=Fx if s > 0 else Fx[:, ::-1], mat=mt, UV=np.tile(X.PUTIH, (len(Vb), 1)), roda=None)); NORMAL.update({tuple(np.round(p * [s, 1, 1] * 1e5).astype(int)): n * [s, 1, 1] for p, n in zip(Vb[:halus_], Nb)})

# measured corners. S: side of the fairing (h: edge along the lamp, n: upper edge, r and c: the two folds, below them the lower edge); N: nose between lamps and screen; the lamp lies between them
S = dict(h0=(.270, 1.017, .621), h1=(.237, .952, .662), h2=(.196, .900, .751), h3=(.147, .832, .800), d=(.229, .709, .616), e=(.206, .655, .598), g=(.214, .607, .536), g1=(.176, .550, .497), g2=(.249, .565, .438), g3=(.266, .609, .375), j=(.284, .621, .141), k=(.300, .665, .173), l=(.306, .697, .328), l2=(.316, .773, .400), m=(.322, .868, .474),
    t=(.327, .902, .119), t1=(.335, .845, .252), n1=(.330, .936, .146), n2=(.338, .981, .307), n3=(.328, 1.017, .448), n4=(.309, 1.030, .527), r2=(.341, .948, .310), r3=(.328, .952, .480), r4=(.249, .913, .700), c1=(.343, .902, .250), c2=(.335, .888, .455), c3=(.262, .868, .665))
N = dict(p0=(0, 1.078, .702), p1=(.135, 1.084, .665), p2=(.114, 1.033, .740), p3=(0, 1.020, .792), q=(.262, 1.105, .540), n4=(.309, 1.030, .527), h0=(.270, 1.017, .621), u=(.158, .990, .730), i=(.065, .957, .818), i2=(.036, .904, .846), v0=(0, .975, .824), v1=(0, .902, .861))
def lubang(P, L, d, s=1): Q = np.array([P[k] for k in L], float); n = np.sum(np.cross(Q, np.roll(Q, -1, 0)), 0); n /= np.linalg.norm(n); return n * np.sign(n[2 if abs(n[2]) > abs(n[0]) else 0]) * d  # the normal of a face, d long, outwards
def bangun():
    G0.PELEK = PELEK; G0.roda(AD, .320, .236, .066, .050, 'roda_depan', 90); G0.roda(AB, .314, .206, .096, .078, 'roda_belakang', 126)
    for s in (1, -1): piringan(AD, s * .072, .158, .112, s, .062, 5, RANGKA)
    piringan(AB, -.104, .150, .104, -1, .062, 5, RANGKA); putar((0, *AB), (1, 0, 0), [(-.090, .030), (-.090, .055), (.070, .055), (.090, .078), (.116, .078), (.126, .062), (.126, 1e-9)], RANGKA, 20, 'poros')['roda'] = AB; putar((0, *AD), (1, 0, 0), [(-.062, .024), (-.062, .044), (.062, .044), (.062, .024)], RANGKA, 16, 'naf')['roda'] = AD
    fairing(); lampu(); spion(); dalam_(); jam(); garpu(AD); kemudi(); tangki(); jok(); mesin(); bagasi(); belakang(AB); knalpot()

def fairing():
    licin(S, ['n1 n2 r2 t', 'n2 n3 r3 r2', 'n3 n4 h0', 'n3 h0 r3', 'h0 h1 r4 r3', 'h1 h2 r4', 'h2 h3 r4', 't r2 c1', 'r2 r3 c2 c1', 'r3 r4 c3 c2', 'r4 h3 c3', 't c1 t1', 'c1 c2 m t1', 'c2 c3 m', 'c3 h3 d', 'c3 d l2 m', 'l2 d e l', 'l e g g3', 'g g1 g2 g3', 'l g3 j k'], CAT, (.05, .80, .30), tekuk='t-c1-c2-c3', nama='sayap')
    licin(N, ['p3 p2 u i v0', 'v0 i i2 v1', 'p1 q h0 u p2', 'q n4 h0'], CAT, (0, .90, .50), utuh=True, tekuk='v0-i', nama='moncong'); lipat({k: np.array(N[k]) + [0, .002, .002] for k in ('p0', 'p1', 'p2', 'p3')}, ['p0 p1 p2 p3'], KILAP, (0, .90, .50), b=.0028, utuh=True, nama='papan_moncong')
    # the grille: a black frame that runs down as a pillar before the engine, a dark mesh in it
    G_ = dict(a=(.337, .843, .262), b=(.329, .864, .468), c=(.322, .772, .394), d=(.312, .700, .326), e=(.306, .668, .176), f=(.297, .602, .117), g=(.285, .531, .104), h=(.288, .545, .060), i=(.302, .620, .035), k=(.322, .752, .128), a1=(.329, .826, .302), b1=(.323, .848, .442), c1=(.312, .738, .372), d1=(.306, .705, .322), e1=(.306, .682, .206)); lipat(G_, ['a b b1 a1', 'k a a1 e1 e', 'k e f i', 'i f g h'], KASAR, (.05, .75, .25), b=.003, nama='pilar')
    n = np.array([-.012, 0, 0]); lipat({k: np.array(G_[k]) + n for k in ('a1', 'b1', 'c1', 'd1', 'e1')}, ['a1 b1 c1 d1 e1'], HITAM, (.05, .75, .25), b=.001, lapis=False, nama='jala')
    A, B, C, D = (np.array(G_[k]) + n * .6 for k in ('a1', 'b1', 'd1', 'e1'))
    for a, b, c, d, m in ((A, B, D, C, 7), (A, D, B, C, 11)):
        for i in range(1, m): t = i / m; batang(a * (1 - t) + b * t, c * (1 - t) + d * t, .0016, PLASTIK, sg=3, nama='jala')
    # chin, the black lips of the opening, the dark inside with the radiators
    lipat(dict(a0=(0, .846, .852), a=(.040, .845, .848), b=(.147, .829, .797), c0=(0, .806, .815), c=(.120, .806, .770), d0=(0, .800, .520), d=(.150, .800, .500)), ['a0 a b c c0', 'c0 c d d0', 'c b d'], KASAR, (0, .95, .65), utuh=True, b=.003, nama='dagu')
    lipat(dict(a=(.147, .829, .797), b=(.226, .707, .614), c=(.204, .654, .596), d=(.212, .606, .534), a1=(.128, .800, .765), b1=(.198, .694, .600), c1=(.180, .650, .580), d1=(.186, .600, .520), a2=(.140, .790, .560), b2=(.206, .690, .470), c2=(.200, .600, .460)), ['a b b1 a1', 'b c c1 b1', 'c d d1 c1', 'a1 b1 b2 a2', 'b1 c1 d1 c2 b2'], KASAR, (.30, .72, .55), b=.003, nama='bibir')
    for s in (1, -1): kotak((s * .140, .640, .470), (.110, .240, .030), -6, HITAM, .006, 'radiator'); [bilah((s * .140, .545 + .022 * i, .489 - .002 * i), (.100, .004, .005), PLASTIK, 'radiator') for i in range(10)]
    kotak((0, .800, .420), (.300, .300, .100), 0, HITAM, .02, 'rongga'); [kotak((x, .775, .828), (.016, .070, .008), 0, KASAR, .002, 'braket') for x in (-.05, .05)]

def lampu():  # one dark glass on each side of the nose: five lenses in a rising row, a bright blade under them, a line of light round the lower lamp
    P = dict(h0=S['h0'], u=N['u'], i=N['i'], i2=N['i2'], v=N['v1'], h1=S['h1'], h2=S['h2'], h3=(.147, .834, .801), w=(.040, .848, .856), w0=(0, .850, .862)); P = {k: np.array(v) - ([0, .0, .004] if k not in ('w', 'w0', 'h3') else [0, 0, .002]) for k, v in P.items()}
    lipat(P, ['h0 u h1', 'u i h2 h1', 'i i2 h3 h2', 'i2 v w0 w h3'], (.035, .037, .042, .08, .2), (0, .90, .50), b=.0015, utuh=True, lapis=False, nama='kaca_lampu')
    muka = lambda x, y: float(np.interp(x, [0, .037, .067, .115, .157, .196, .237, .270], [.861, .846, .820, .776, .740, .703, .664, .622]) + .12 * max(0, .955 - .03 - y) * (x < .2))  # the glass over the row of lenses
    n = np.array([.52, .22, .82]); n /= np.linalg.norm(n); ex = np.array([.82, .10, -.56]); ex -= n * (ex @ n); ex /= np.linalg.norm(ex); ey = np.cross(n, ex); ey *= np.sign(ey[1])
    for x, y, h in ((.240, .990, .0205), (.199, .977, .0220), (.158, .963, .0225), (.115, .949, .0225), (.073, .935, .0215)):
        c = np.array([x, y - .004, muka(x, y) + .003]) + n * .005; H = lambda k, d: [c + ex * a * h * k + ey * b * h * k + n * d for a, b in bulat([(-.95, -.85), (.75, -1), (1, .75), (-.75, .95)], .25, 2)]
        for q in (1, -1): kulit([[p * [q, 1, 1] for p in H(k, d)] for k, d in ((1.10, -.008), (1.08, .001), (.98, .003), (.90, -.001))], SATIN, 'lampu'); kulit([[p * [q, 1, 1] for p in H(k, d)] for k, d in ((.90, -.004), (.88, .001), (.55, .0050), (.2, .0060))], LAMPU, 'lampu')
    B = [(.248, .960, .672, .004), (.180, .931, .748, .006), (.105, .906, .815, .007), (.045, .893, .860, .008), (0, .884, .874, .012)]; O = lambda m: [(m * x, y, z) for x, y, z, _ in B]
    kulit([[(x, y + h, z - .010), (x, y + h * .5, z + .009), (x, y - h * .8, z + .009), (x, y - h, z - .010)] for x, y, z, h in B[:-1] + [B[-1]] + [(-x, y, z, h) for x, y, z, h in B[-2::-1]]], KROM, 'bilah_lampu')
    L = [(.231, .948, .676, .0060), (.192, .894, .756, .0070), (.150, .846, .802, .0085), (.110, .846, .826, .0085), (.036, .852, .856, .0080)]
    for s in (1, -1): kulit([[(s * (x + a), y + b, z + c) for a, b, c in ((h * .7, -h * .7, -.008), (h * .7, -h * .7, .004), (-h * .7, h * .7, .004), (-h * .7, h * .7, -.008))] for x, y, z, h in L], LAMPU, 'garis_lampu')
    balok([(.026, .868, .868, .010, .012), (0, .866, .872, .010, .014)], KASAR, 'garis_lampu')

def spion():  # the mirrors grow out of the nose on flat arms: a long six-cornered housing with the indicator in its front, the glass behind
    K = [(.522, 1.155), (.505, 1.176), (.360, 1.186), (.318, 1.150), (.345, 1.094), (.428, 1.087), (.505, 1.095)]; zf = lambda x: .457 - .729 * (x - .488); c = np.array([.425, 1.137])
    O = lambda k, d, dy=0: [((c + (np.array(q) - c) * k)[0], (c + (np.array(q) - c) * k)[1] + dy, d) for q in bulat(K, .008, 2)]
    A = [[(x, y, zf(x) + .010) for x, y, _ in O(.80, 0)], [(x, y, zf(x) + .008) for x, y, _ in O(.86, 0)], [(x, y, zf(x) - .012) for x, y, _ in O(1, 0)], [(x, y, .425 - .35 * (x - .425)) for x, y, _ in O(1.0, 0, .002)], [(x, y, .412 - .25 * (x - .425)) for x, y, _ in O(.97, 0, .002)]]
    for s in (1, -1):
        m = lambda R: [[(s * x, y, z) for x, y, z in q] for q in R]; kulit(m(A), CAT, 'spion'); kulit(m([[(x, y, .420 - .25 * (x - .425)) for x, y, _ in O(1.02, 0, .002)], [(x, y, .400 - .25 * (x - .425)) for x, y, _ in O(1.02, 0, .002)], [(x, y, .397 - .25 * (x - .425)) for x, y, _ in O(.96, 0, .002)]]), KASAR, 'spion'); kulit(m([[(x, y, .399 - .25 * (x - .425)) for x, y, _ in O(.90, 0, .002)], [(x, y, .3955 - .25 * (x - .425)) for x, y, _ in O(.89, 0, .002)]]), (.5, .55, .6, .05, 1), 'cermin')
    lipat({k: (x, y, zf(x) + .0135) for k, x, y in (('a', .487, 1.148), ('b', .437, 1.147), ('c', .345, 1.137), ('d', .360, 1.104), ('e', .455, 1.111))}, ['a b c d e'], AMBER, (.40, 1.12, .30), b=.002, tebal=.010, lapis=False, nama='sein')
    balok([(.395, 1.092, .490, .034, .012), (.340, 1.082, .520, .034, .015), (.285, 1.068, .550, .032, .022), (.245, 1.066, .575, .030, .024)], CAT, 'tangkai_spion')

def dalam_():  # behind the screen: the shelf, the hood over the dials, speakers, the foot and the frame of the screen
    o = (0, .95, .62); H = dict(a0=(0, 1.092, .700), a=(.130, 1.096, .655), b=(.215, 1.104, .575), c=(.262, 1.103, .530), d=(.302, 1.036, .440), e=(.232, 1.200, .425), f=(.110, 1.268, .455), f0=(0, 1.274, .460), g=(.236, 1.100, .372), h=(.322, 1.006, .330), h2=(.324, .955, .290), j=(.318, .870, .290), j2=(.292, .712, .330), i=(.205, .955, .312), i2=(.215, .735, .322), k=(.150, 1.080, .355), k0=(0, 1.076, .350), l=(.120, .960, .315), l0=(0, .955, .315))
    lipat(H, ['a0 a f f0', 'a b e f', 'b c e', 'c d e', 'd h g e', 'h h2 i g', 'h2 j j2 i2 i', 'g i l k', 'k l l0 k0'], KASAR, (0, 1.0, .62), b=.004, utuh=True, nama='rak_dalam', belakang=HITAM)
    lipat(dict(f0=(0, 1.262, .466), f=(.106, 1.258, .461), e=(.224, 1.196, .432), g=(.230, 1.100, .384), k=(.150, 1.076, .366), k0=(0, 1.072, .362)), ['f0 f e g k k0'], HITAM, (0, 1.12, .70), b=.002, utuh=True, lapis=False, nama='rak_dalam')
    for s in (1, -1):  # speakers
        n = np.array([-s * .16, .36, -.92]); n /= np.linalg.norm(n); c = np.array([s * .272, 1.004, .3215]); putar(c, n, [(-.004, .043), (.006, .042), (.008, .038), (.004, .035)], SATIN, 18, 'pengeras'); putar(c, n, [(.0035, .036), (.0060, .018), (.0065, 1e-9)], HITAM, 18, 'pengeras')
    m = lambda L: [(-x, y, z) for x, y, z in L[:0:-1]] + L
    pipa([(*p, .0026) for p in kurva(m(KB + KA[::-1][:-1] + [KA[0]]), 2)][:], (.055, .060, .066, .12, .1), 5, 'kaca') if False else [pipa([(*p, .0026) for p in kurva(m(L), 2)], (.055, .060, .066, .12, .1), 5, 'kaca') for L in (KB, KA)]
    for s in (1, -1): pipa([(s * a[0], a[1], a[2], .0026) for a in (KB[-1], KA[-1])], (.055, .060, .066, .12, .1), 5, 'kaca')
    Q = m(KB[:6]); kulit([[(x, y - .012, z + .010) for x, y, z in Q] + [(x * .985, y + .020, z - .020) for x, y, z in Q[::-1]], [(x, y - .014, z + .006) for x, y, z in Q] + [(x * .985, y + .018, z - .026) for x, y, z in Q[::-1]]], KASAR, 'kaki_kaca')
    for s in (1, -1): balok([(s * .122, 1.128, .688, .011, .010), (s * .122, 1.200, .616, .013, .011), (s * .122, 1.290, .524, .006, .006)], PLASTIK, 'tiang_kaca', (1,))

def jam():  # the instrument: two large round dials and a wide display between them, without words
    n = np.array([0, .50, -.866]); o = np.array([0, 1.165, .402]); u, v = np.array([-1., 0, 0]), np.array([0, .866, .50]); T = lambda a, b, h=0: o + u * a + v * b + n * h
    Q = lambda k, h: [T(a * k, b * (k + .02), h) for a, b in bulat([(-.205, -.052), (.205, -.052), (.212, .020), (.165, .066), (-.165, .066), (-.212, .020)], .016, 2)]; kulit([Q(.94, -.060), Q(1.0, -.020), Q(1.0, .010), Q(.97, .012), Q(.940, -.004)], TUTUP, 'jam'); kulit([Q(.95, -.003), Q(.95, .0018)], (.010, .011, .013, .5, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, h: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); PUT, REDUP = (.70, .74, .78, .5, 0), (.020, .045, .055, .55, 0)
    for s, j in ((-1, -1.3), (1, -1.75)):
        c = np.array([s * .137, .004]); r = .047; putar(T(*c), n, [(.000, r * 1.09), (.0075, r * 1.08), (.0090, r * 1.03), (.0035, r * .99)], TUTUP, 26, 'jam'); a = np.linspace(-2.2, 2.2, 17); L = lambda b, r0, d: [(c[0] + q * np.sin(b + e), c[1] + q * np.cos(b + e)) for q, e in ((r0, -d), (r * .95, -d), (r * .95, d), (r0, d))]
        gores([p for i, b in enumerate(a) for p in L(b, r * (.72 if i % 2 == 0 else .83), .022)], kisi(17), PUT, .0028); gores([p for b in a[-4:] for p in L(b - .13, r * .88, .11)], kisi(4), (.60, .03, .015, .5, 0), .0024) if s < 0 else None
        d = np.array([np.sin(j), np.cos(j)]); e = np.array([d[1], -d[0]]); gores([c - d * .009 - e * .0020, c + d * r * .82 - e * .0007, c + d * r * .82 + e * .0007, c - d * .009 + e * .0020], kisi(1), (.85, .20, .03, .5, 0), .0052); gores([c + .0075 * np.array([np.sin(q), np.cos(q)]) for q in np.arange(10) * np.pi / 5], [[0, i, i + 1] for i in range(1, 9)], (.05, .05, .055, .4, 0), .0060)
    seg([(-.074, -.036, .074, .052)], REDUP, .0024); seg([(-.066, .040, .066, .0435), (-.066, -.030, -.024, -.025), (.024, -.030, .066, -.025)], (.10, .34, .40, .5, 0), .0032)
    gores([(-.050, -.018), (-.036, -.018), (-.012, .034), (-.018, .034)], kisi(1), (.42, .46, .48, .5, 0), .0032); gores([(-.018, .004), (-.012, .006), (.000, .020), (-.004, .024)], kisi(1), (.42, .46, .48, .5, 0), .0032); gores([(-.031, .000), (-.024, -.012), (-.017, .000), (-.024, -.004)], [[0, 1, 3], [1, 2, 3]], (.85, .25, .03, .5, 0), .0040)  # a map: a road, a branch, the rider
    seg([(.020, .012, .026, .034), (.040, .012, .046, .034), (.020, .031, .046, .034), (.020, .012, .046, .015)] + [(.018 + .009 * i, -.014, .024 + .009 * i, -.010 + .0035 * i) for i in range(5)], PUT, .0036)
    for i, c in enumerate(((.02, .34, .08), (.62, .30, .02), (.05, .15, .6), (.55, .02, .02))): seg([(-.030 + .018 * i, .056, -.024 + .018 * i, .0605)], (*c, .5, 0), .0024)

def garpu(AD):  # two wishbones carry an upright cast in one piece round the wheel; bars and wheel sit on it
    T = [(.102, .320, .838, .016, .030), (.108, .390, .782, .016, .032), (.112, .470, .712, .016, .038), (.108, .560, .652, .018, .042), (.092, .640, .612, .024, .040), (.055, .690, .592, .030, .034), (0, .706, .586, .030, .030)]; balok(T, TUTUP, 'tegak')
    lipat(dict(a=(.1345, .534, .636), b=(.1345, .536, .669), c=(.1325, .402, .782), d=(.1325, .390, .759)), ['a b c d'], AMBER, (.05, .46, .70), b=.0015, tebal=.010, nama='reflektor')
    cap((.100, *AD), (1, 0, 0), [(-.010, .034), (.020, .034), (.026, .028), (.026, .018), (.018, .016), (.018, 1e-9)], SATIN, 16, 'as'); pipa([(-.10, *AD, .013), (.10, *AD, .013)], BAJA, 8, 'as')
    for y, z0, z1 in ((.735, .590, .360), (.655, .580, .340)): balok([(.030, y, z0, .022, .013), (.075, y - .010, (z0 + z1) / 2, .018, .013), (.135, y - .020, z1, .022, .016)], RANGKA, 'lengan_ayun'); putar((0, y, z0), (0, 1, 0), [(-.024, .022), (-.016, .027), (.016, .027), (.024, .020), (.024, 1e-9)], ALU, 12, 'lengan_ayun')
    f = lambda t: (0, .650 + .24 * t, .520 - .10 * t); t = np.linspace(0, 1, 37); pipa([(*f(0), .018), (*f(1), .018)], RANGKA, 9, 'peredam'); pipa([(.036 * np.cos(q), f(a)[1] + .036 * np.sin(q) * .38, f(a)[2] + .036 * np.sin(q) * .92, .0058) for a, q in zip(t, t * 6 * 2 * np.pi)], SATIN, 3, 'per'); kotak((0, .80, .42), (.20, .26, .10), -12, HITAM, .02, 'kepala')
    # calipers behind the upright, hoses
    P = bulat([(.735, .432), (.690, .440), (.660, .400), (.668, .335), (.700, .300), (.742, .318)], .012)
    for s in (1, -1):
        lempeng(P, s * .080, s * .116, RANGKA, .008, 'kaliper'); lempeng(P, s * .048, s * .066, RANGKA, .004, 'kaliper'); [putar((s * .116, y, z), (s, 0, 0), [(0, .017), (.004, .016), (.004, 1e-9)], SATIN, 12, 'kaliper') for y, z in ((.402, .698), (.346, .700))]; baut([(s * .117, .425, .722), (s * .117, .322, .728)], .007); selang([(s * .100, .420, .690), (s * .118, .500, .672), (s * .105, .600, .640), (s * .070, .690, .600)], .0045, KARET, 4, 3)
    # painted mudguard with a plate on each side that reaches down to the upright; an opening in the plate
    rr, ww, dd = garis([(46, .336), (60, .352), (85, .358), (110, .372), (128, .392)]), garis([(46, .044), (54, .074), (75, .090), (105, .098), (128, .092)]), garis([(46, .016), (62, .048), (95, .066), (128, .060)]); sabuk(AD, 46, 128, 22, rr, ww, dd, CAT, 'spatbor', 13); sabuk(AD, 126, 180, 7, lambda q: .345, garis([(126, .078), (180, .060)]), lambda q: .034, KASAR, 'spatbor')
    licin(dict(a=(.092, .640, .670), b=(.112, .622, .668), c=(.124, .600, .692), d=(.112, .600, .850), e=(.086, .614, .945), f=(.076, .568, 1.034), g=(.112, .520, .905), h=(.122, .452, .792), i=(.122, .474, .762), k=(.090, .655, .790)), ['a b c d k', 'k d e', 'c i h g d', 'd g f e'], CAT, (0, .50, .80), h=.035, nama='sisi_spatbor'); lipat(dict(a=(.1215, .560, .868), b=(.1200, .562, .896), c=(.1210, .512, .848), d=(.1235, .510, .828)), ['a b c d'], HITAM, (0, .50, .80), b=.001, tebal=.004, lapis=False, nama='sisi_spatbor'); baut([(s * .1245, y, z) for s in (1, -1) for y, z in ((.470, .782), (.612, .684))], .006, ALU)

def kemudi():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DY, DZ = -.140, -.090
    for i, k in enumerate(d['k0']):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; f = f.reshape(-1, 3)
        if np.ptp(P, axis=0).max() < .009: continue
        _, a, w = np.unique(np.round(P / .003).astype(int), axis=0, return_index=True, return_inverse=True); f = w.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; P, u = P[a], a; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] + s * .021, P[:, 1] - .0035 + DY, P[:, 2] - (.060 if s > 0 else .068) + .022 + DZ]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); X.out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        L = kurva([(.462, 1.2015 + DY, .162 + DZ), (.335, 1.199 + DY, .221 + DZ), (.250, 1.190 + DY, .262 + DZ), (.165, 1.020, .215), (.085, .992, .262), (0, .986, .272)], 3); pipa([(s * p[0], p[1], p[2], r) for p, r in zip(L, np.linspace(.0112, .0165, len(L)))], RANGKA, 9, 'stang'); pipa([(s * .340, 1.199 + DY, .2185 + DZ, .0172), (s * .444, 1.201 + DY, .1705 + DZ, .0172)], KARET, 10, 'gagang'); putar((s * .446, 1.2012 + DY, .1695 + DZ), (s, 0, -.46), [(0, .0165), (.022, .0165), (.026, .012), (.026, 1e-9)], ALU, 12, 'ujung_stang')
        selang([(s * .240, 1.030, .195), (s * .200, .990, .260), (s * .160, .950, .315)], .0058, KARET, 4, 3)
    lipat(dict(a=(.085, 1.012, .312), b=(.100, 1.000, .247), c=(.060, .990, .212), a0=(0, 1.022, .317), b0=(0, 1.018, .242), c0=(0, .998, .207), d=(.090, .960, .322), e=(.105, .955, .247), f=(.060, .950, .212), f0=(0, .950, .207)), ['a b b0 a0', 'b c c0 b0', 'a d e b', 'b e f c', 'c f f0 c0'], PLASTIK, (0, .97, .22), utuh=True, nama='tutup_stang')

def tangki():  # the painted cover before the rider with the console on it, a black arrow between it and the fairing, black panels below, the painted rail under the seat
    o = (0, .75, .05); T = dict(a0=(0, .856, -.146), a1=(0, .913, -.073), a2=(0, .960, -.010), a3=(0, .996, .125), a4=(0, 1.006, .200), b0=(.098, .848, -.132), b1=(.146, .900, -.060), b2=(.186, .938, .040), b3=(.222, .968, .150), b4=(.236, .974, .230), c0=(.156, .852, -.078), c1=(.206, .890, -.006), c2=(.268, .950, .150), c3=(.300, .952, .232), d0=(.156, .697, -.200), d1=(.296, .822, .155), d2=(.338, .832, .240), d3=(.262, .748, .075), d4=(.292, .752, .130), d5=(.120, .760, -.190))
    licin(T, ['a0 a1 b1 b0', 'a1 a2 b2 b1', 'a2 a3 b3 b2', 'a3 a4 b4 b3', 'b0 b1 c1 c0', 'b1 b2 c1', 'b2 b3 c2 c1', 'b3 b4 c3 c2', 'c0 c1 d0', 'c1 d1 d3 d0', 'd1 d2 d4 d3', 'b0 c0 d0 d5'], CAT, o, utuh=True, nama='tangki')
    lipat(dict(a=(.206, .890, -.006), b=(.268, .948, .150), c=(.304, .952, .234), t=(.322, .902, .121), t1=(.331, .846, .256), d=(.296, .824, .157)), ['a b c t', 'a t t1 d'], KASAR, (.05, .85, .10), b=.003, lapis=False, nama='panah')
    lipat(dict(a0=(0, 1.012, .260), a=(.090, 1.008, .255), b=(.074, .996, .100), b0=(0, 1.000, .094), c=(.108, .972, .255), d=(.090, .960, .085), d0=(0, .972, .070), e=(.066, .922, -.050), e0=(0, .932, -.056)), ['a0 a b b0', 'a c d b', 'b d d0 b0', 'd e e0 d0'], KASAR, o, b=.004, utuh=True, lapis=False, nama='konsol')
    for s in (1, -1):
        for i in range(3): kotak((s * .058, 1.0070 - .0024 * i, .225 - .034 * i), (.026, .008, .022), -4, SATIN if i == 0 else PLASTIK, .002, 'tombol')
        batang((.086, 1.0075, .254), (.071, .9960, .100), .0024, SATIN, sg=4, nama='konsol') if s > 0 else None
    putar((0, 1.0020, .138), (0, 1, -.06), [(-.004, .036), (.007, .035), (.010, .030), (.0085, .020), (.013, .018), (.014, 1e-9)], SATIN, 20, 'putaran')
    lipat(dict(a=(.158, .694, -.215), b=(.262, .744, .072), c=(.292, .748, .128), d=(.318, .752, .130), e=(.302, .624, .036), f=(.232, .612, -.080), g=(.210, .590, -.290), h=(.190, .650, -.250)), ['a b e f', 'b c d e', 'a f g h'], KASAR, (.05, .66, 0), b=.004, nama='samping')
    kotak((0, .73, .10), (.26, .16, .34), 0, HITAM, .02, 'rongga'); kotak((0, .60, -.34), (.26, .14, .40), 0, HITAM, .02, 'rongga')
    licin(dict(a=(.164, .668, -.250), b=(.244, .631, -.485), c=(.212, .586, -.300), d=(.270, .490, -.476), e=(.296, .400, -.640), f=(.322, .568, -.578), g=(.232, .662, -.566), h=(.362, .716, -.616), i=(.210, .775, -.600)), ['a b c', 'b d c', 'b f d', 'd f e', 'b g h f', 'g i h'], CAT, (.05, .60, -.45), nama='tutup_samping')
    lipat(dict(a=(.3225, .555, -.553), b=(.300, .558, -.520), c=(.292, .498, -.540), d=(.310, .492, -.570)), ['a b c d'], HITAM, (.05, .55, -.45), b=.002, tebal=.004, lapis=False, nama='tutup_samping'); balok([(.226, .802, -.835, .010, .016), (.238, .802, -.660, .010, .016), (.246, .785, -.620, .010, .018), (.252, .730, -.582, .009, .014)], SATIN, 'rel_jok')

def jok():
    def badan(T, z_, nama, J=JOK):
        T = np.array(T, float); f = [PI(T[::-1, 0], T[::-1, i]) for i in range(1, T.shape[1])]; R = []
        for z in z_: t, b, a, c, d = (float(g(z)) for g in f); h = t - b; k = [(0, t - d), (a * .42, t - d * .5), (a * .74, t), (a * .92, t - .016), (a, t - .30 * h - .010), ((a + c) / 2, b + .28 * h), (c, b + .003), (c * .5, b)]; R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
        kulit(R, J, nama)
    # z, top, underside, half width above, half width below, hollow in the middle
    badan([(-.082, .850, .800, .080, .105, 0), (-.120, .842, .750, .100, .130, .003), (-.190, .818, .698, .135, .158, .008), (-.280, .786, .668, .180, .190, .014), (-.380, .770, .648, .208, .226, .016), (-.460, .778, .634, .212, .244, .013), (-.520, .812, .632, .205, .246, .007), (-.560, .866, .660, .196, .238, .002), (-.590, .888, .720, .184, .216, 0)], [-.082, -.10, -.13, -.17, -.22, -.28, -.34, -.40, -.45, -.49, -.52, -.545, -.565, -.580, -.590], 'jok_depan')
    badan([(-.570, .868, .770, .170, .190, 0), (-.592, .890, .768, .186, .205, .003), (-.640, .884, .772, .200, .214, .008), (-.740, .872, .780, .204, .212, .011), (-.820, .868, .790, .198, .206, .006), (-.860, .868, .800, .180, .190, 0)], [-.570, -.580, -.592, -.62, -.66, -.72, -.78, -.83, -.86], 'jok_belakang')
    # backrest on the front of the top box, two arm rests
    R = []
    for y, w, a, b in ((1.004, .296, -.822, -1.060), (1.050, .300, -.838, -1.100), (1.075, .284, -.866, -1.118), (1.098, .262, -.900, -1.122), (1.135, .188, -.936, -1.112), (1.180, .150, -.956, -1.100), (1.225, .112, -.980, -1.088), (1.250, .082, -.996, -1.072), (1.259, .050, -1.014, -1.056)): d = a - b; R.append([(x * w, y, a - e * d) for x, e in ((1, .55), (.96, .16), (.74, .02), (.35, .06), (-.35, .06), (-.74, .02), (-.96, .16), (-1, .55), (-.90, .92), (-.5, 1), (.5, 1), (.90, .92))])
    kulit(R, JOK, 'sandaran'); balok([(.262, 1.062, -.980, .036, .030), (.306, 1.064, -.900, .040, .030), (.328, 1.070, -.820, .034, .028), (.330, 1.066, -.770, .036, .036), (.326, 1.062, -.742, .028, .026)], JOK, 'sandaran')
    for z in (-.300, -.400, -.660, -.760): y = garis([(-.300, .7830), (-.40, .7718), (-.66, .8840), (-.76, .8730)])(z); q = .014 if z > -.5 else .009; pipa([(-.13, y - .001, z, .0016), (-.07, y - q * .5, z, .0016), (0, y - q, z, .0016), (.07, y - q * .5, z, .0016), (.13, y - .001, z, .0016)], KASAR, 3, 'jahitan')

def mesin():  # flat six: a low block, three cylinders and one long head on each side
    kotak((0, .430, .270), (.300, .250, .480), 0, MESIN, .020, 'blok'); kotak((0, .480, -.080), (.280, .280, .260), 0, MESIN, .020, 'blok'); kotak((0, .300, .240), (.260, .060, .420), 0, COR, .015, 'karter')
    for s in (1, -1):
        for i in range(3):
            z = .130 + .142 * i; [putar((s * x, .430, z), (s, 0, 0), [(0, .060), (.0045, .060), (.0045, .050), (.011, .050)], MESIN, 14, 'silinder') for x in (.150, .161, .172, .183, .194)]
        # the head: a black block of flat faces, a silver cover on its shoulder, a silver guard that folds under it, a lamp in its front
        K = dict(a=(.318, .528, .108), b=(.300, .528, .470), c=(.343, .478, .092), d=(.343, .478, .470), e=(.346, .408, .128), f=(.346, .412, .446), g=(.300, .470, .545), h=(.200, .520, .545), i=(.310, .412, .535), k=(.200, .528, .108), k1=(.200, .528, .470), m=(.180, .400, .545), n=(.330, .400, .100), o=(.200, .400, .090), p=(.200, .500, .090)); lipat(K, ['k a b k1', 'a c d b', 'c e f d', 'b d g h k1', 'd f i g', 'h g i m', 'a k p', 'a p o n c', 'c n e'], KASAR, (.15, .45, .30), b=.005, sisi=(s,), nama='kepala_silinder')
        W = dict(a=(.300, .537, .130), b=(.286, .537, .436), c=(.336, .518, .116), d=(.326, .518, .448), e=(.354, .482, .136), f=(.354, .484, .440)); lipat(W, ['a b d c', 'c d f e'], TUTUP, (.15, .45, .30), b=.004, tebal=.008, sisi=(s,), nama='tutup_kepala'); baut([(s * .346, .500, z) for z in (.168, .284, .394)], .012, BAJA, .006)
        U = dict(a=(.348, .404, .128), b=(.348, .408, .448), c=(.312, .404, .540), d=(.345, .340, .190), e=(.345, .322, .440), f=(.290, .330, .550), g=(.300, .286, .300), h=(.262, .236, .410), i=(.190, .226, .520), k=(.150, .300, .545), m=(.182, .398, .548), l=(.330, .362, .134)); lipat(U, ['a b e d l', 'b c f e', 'd e h g', 'e f i h', 'c m k f', 'f k i'], TUTUP, (.15, .42, .30), b=.004, sisi=(s,), nama='pelindung_mesin')
        lipat(dict(a=(.366, .390, .296), b=(.368, .392, .416), c=(.364, .372, .436), d=(.360, .330, .420), e=(.360, .328, .300), f=(.362, .372, .278)), ['a b c d e f'], KARET, (.15, .36, .35), b=.005, tebal=.022, sisi=(s,), nama='pelindung')
        c = (s * .254, .452, .549); putar(c, (0, 0, 1), [(-.004, .036), (.006, .035), (.007, .030), (.001, .028)], PLASTIK, 18, 'lampu_kabut'); putar(c, (0, 0, 1), [(.000, .029), (.003, .026), (.006, .012), (.0065, 1e-9)], (.45, .48, .52, .08, .5), 18, 'lampu_kabut')
        lipat(dict(a=(.270, .610, .176), b=(.258, .612, .372), c=(.300, .592, .176), d=(.288, .594, .372), e=(.304, .548, .190), f=(.292, .548, .366)), ['a b d c', 'c d f e'], TUTUP, (.15, .56, .27), b=.004, tebal=.010, sisi=(s,), nama='rel_isap'); [lipat(dict(a=(.3035, .590, z - .016), b=(.3000, .590, z + .016), c=(.3055, .552, z + .009), d=(.3075, .552, z - .009)), ['a b c d'], HITAM, (.15, .56, .27), b=.001, tebal=.003, lapis=False, sisi=(s,), nama='rel_isap') for z in (.206, .270, .334)]
        for i in range(3): z = .130 + .142 * i; pipa([(*p, .0185) for p in kurva([(s * .235, .350, z), (s * .245, .285, z - .012), (s * .222, .246, z - .056), (s * .200, .236, z - .130)], 3)], KROM, 9, 'pipa_buang')
        # intake pipes above the head, gear housing, frame
        for i in range(3): z = .130 + .142 * i; pipa([(*p, .021) for p in kurva([(s * .235, .515, z), (s * .220, .560, z), (s * .160, .600, z)], 3)], RANGKA, 9, 'isap')
        balok([(.150, .660, .400, .022, .040), (.178, .640, .200, .022, .040), (.182, .580, -.040, .022, .045), (.170, .470, -.180, .024, .050), (.150, .380, -.230, .022, .040)], RANGKA, 'rangka', (s,)); balok([(.226, .590, .040, .014, .018), (.236, .602, -.070, .016, .026), (.238, .588, -.165, .016, .030), (.238, .520, -.232, .016, .036), (.236, .440, -.262, .016, .050), (.234, .350, -.240, .016, .050), (.230, .285, -.170, .014, .034)], TUTUP, 'pelat_poros', (s,)); lempeng(bulat([(-.300, .460), (-.200, .470), (-.180, .400), (-.215, .350), (-.255, .335), (-.300, .372)], .010), s * .246, s * .256, SATIN, .003, 'pelat_poros'); putar((s * .256, .400, -.249), (s, 0, 0), [(0, .022), (.004, .021), (.005, .014), (.002, .012), (.002, 1e-9)], ALU, 16, 'pelat_poros'); putar((s * .140, .455, -.090), (s, 0, 0), [(0, .090), (.030, .086), (.038, .074), (.036, .060), (.042, .056), (.042, 1e-9)], RANGKA, 20, 'rumah_gigi'); baut([(s * (.140 + .036), .455 + .078 * np.sin(a), -.090 + .078 * np.cos(a)) for a in np.arange(6) * np.pi / 3], .006, BAJA)
        # foot peg on its plate, pedal
        lempeng(bulat([(-.060, .420), (-.020, .345), (-.070, .300), (-.180, .310), (-.230, .400), (-.190, .450)], .015), s * .172, s * .186, SATIN, .004, 'dudukan_injak'); balok([(.186, .318, -.110, .018, .010), (.300, .322, -.120, .022, .010)], KARET, 'injakan', (s,)); pipa([(s * .290, .3225, -.120, .012), (s * .302, .3225, -.120, .010)], BAJA, 8, 'injakan')
        selang([(s * .200, .330, -.100), (s * .225, .325, -.030), (s * .245, .335, .000)], .007, BAJA, 6, 2); pipa([(s * .238, .336, .000, .009), (s * .285, .336, .000, .009)], KARET, 8, 'tuas')
        # passenger's foot board
        lipat(dict(a=(.225, .438, -.340), b=(.318, .446, -.345), c=(.318, .440, -.560), d=(.235, .440, -.590), e=(.262, .506, -.350), f=(.270, .500, -.470), g=(.262, .456, -.560), h=(.318, .428, -.345), i=(.318, .422, -.560)), ['e f b', 'f g c b', 'b c i h'], TUTUP, (.20, .43, -.46), b=.004, sisi=(s,), nama='papan_kaki'); lipat(dict(a=(.292, .4530, -.355), b=(.322, .4480, -.358), c=(.322, .4430, -.545), d=(.294, .4490, -.545)), ['a b c d'], KARET, (.30, .30, -.45), b=.003, tebal=.012, sisi=(s,), nama='papan_kaki'); balok([(.160, .430, -.480, .020, .014), (.200, .422, -.490, .020, .010)], RANGKA, 'papan_kaki', (s,))
    lipat(dict(a0=(0, .250, .520), a=(.120, .236, .515), b=(.150, .235, .300), b0=(0, .222, .300), c=(.140, .250, -.140), c0=(0, .236, -.140), d=(.190, .330, .300), e=(.180, .330, -.140), f=(.150, .345, .550)), ['a0 a b b0', 'b0 b c c0', 'a f d b', 'b d e c'], KASAR, (0, .40, .2), utuh=True, nama='pelat_bawah')

def bagasi():  # side cases with a lid that hangs over a black sill, lamps between them, top box
    K = dict(a=(.420, .738, -1.036), b=(.440, .724, -.697), c=(.398, .592, -1.212), d=(.446, .593, -.602), e=(.408, .450, -.985), f=(.363, .492, -1.264), g=(.332, .756, -1.050), h=(.362, .716, -.616), i=(.322, .568, -.576), k=(.210, .770, -1.050), m=(.210, .775, -.600), n=(.352, .684, -1.120), o=(.166, .632, -1.182), p=(.156, .470, -1.262), q=(.372, .728, -1.094), k1=(.150, .722, -1.110))
    licin(K, ['a b d c', 'c d e', 'c e f', 'a g h b', 'b h i d', 'g k m h', 'a c n q', 'c f p o n', 'a q g', 'g q k1 k'], CAT, (.25, .58, -.90), b=.003, tekuk='d-c-f a-c g-h', alur='a-b-d', nama='koper')
    lipat(dict(d=(.444, .591, -.606), e=(.406, .448, -.985), f=(.361, .490, -1.262), i=(.320, .567, -.578), a=(.352, .402, -1.236), b=(.366, .398, -.940), c=(.318, .402, -.648), p=(.156, .465, -1.260), p1=(.156, .400, -1.226), c1=(.180, .400, -.640), b1=(.180, .396, -.940), i1=(.180, .560, -.590)), ['d i c', 'd c e', 'c b e', 'e b a f', 'f a p1 p', 'a b b1 p1', 'b c c1 b1', 'i i1 c1 c'], KASAR, (.25, .50, -.90), b=.004, nama='koper_bawah')
    kotak((.0, .60, -.86), (.36, .30, .44), 0, HITAM, .02, 'rongga')
    q0, q1, q2 = (np.array(v) for v in ((.444, .588, -.606), (.318, .402, -.648), (.406, .445, -.985))); n = np.cross(q1 - q0, q2 - q0); di_ = lambda y, z: (q0[0] - (n[1] * (y - q0[1]) + n[2] * (z - q0[2])) / n[0] + .004, y, z)  # on the face of the sill
    lipat(dict(a=di_(.482, -.671), b=di_(.458, -.690), c=di_(.433, -.866), d=di_(.4395, -.880)), ['a b c d'], AMBER, (.20, .47, -.78), b=.002, tebal=.008, nama='reflektor')
    # tail lamps on the inner corners of the cases: red, with a clear strip
    L = dict(a=(.374, .727, -1.100), b=(.080, .706, -1.150), c=(.160, .636, -1.188), d=(.336, .672, -1.146)); lipat(L, ['a b c d'], MERAH, (.20, .69, -1.00), b=.003, tebal=.020, nama='lampu_belakang'); lipat(dict(a=(.334, .7000, -1.1255), b=(.150, .6985, -1.1485), c=(.180, .6760, -1.1600), d=(.312, .6890, -1.1360)), ['a b c d'], (.42, .43, .45, .10, .3), (.20, .69, -1.00), b=.0015, tebal=.004, lapis=False, nama='lampu_belakang')
    # black spoiler between them, mudguard with the reflector and the plate
    lipat(dict(a0=(0, .748, -1.160), a=(.208, .750, -1.090), b=(.135, .708, -1.215), b0=(0, .690, -1.276), c=(.120, .690, -1.262), d0=(0, .672, -1.262), d=(.112, .672, -1.248), e=(.120, .690, -1.120), e0=(0, .680, -1.120)), ['a0 a b c b0', 'b0 c d d0', 'd0 d e e0', 'a e d c b'], KASAR, (0, .71, -1.10), utuh=True, b=.003, nama='spoiler')
    lipat(dict(a0=(0, .690, -1.150), a=(.080, .690, -1.150), b=(.156, .640, -1.176), c=(.112, .400, -1.222), d=(.050, .352, -1.222), d0=(0, .336, -1.225), e0=(0, .600, -1.226), e=(.072, .600, -1.222), f=(.130, .600, -1.050), g=(.110, .400, -1.090)), ['a0 a e e0', 'a b c e', 'e c d d0 e0', 'b f g c'], KASAR, (0, .55, -1.0), utuh=True, b=.004, lembut=24, nama='dudukan_pelat')
    lipat(dict(a0=(0, .622, -1.236), a=(.044, .622, -1.236), b=(.044, .594, -1.238), b0=(0, .594, -1.238)), ['a0 a b b0'], MERAH, (0, .60, -1.0), b=.002, tebal=.012, utuh=True, nama='reflektor')
    # top box: five faces to a side, the lid with a lip across the rear, a pointed lower edge
    B = dict(t1=(.354, .869, -.896), t2=(.353, 1.018, -.807), t3=(.345, 1.054, -.842), s1=(.374, .873, -.942), s2=(.374, 1.008, -.872), t7=(.314, .770, -.837), t8=(.241, .746, -1.109), r1=(.340, .985, -1.180), e1=(.182, .850, -1.394), e2=(.183, .884, -1.388), l2=(.306, 1.050, -1.120), l1=(.262, 1.092, -1.110), l0=(0, 1.104, -1.112), m1=(.262, 1.060, -.850), p=(.262, 1.040, -1.290), p0=(0, 1.050, -1.310), q=(.246, .996, -1.284), q0=(0, .990, -1.300), e20=(0, .884, -1.396), e10=(0, .848, -1.404), t80=(0, .738, -1.115), t70=(0, .765, -.837), m0=(0, 1.068, -.850))
    licin(B, ['t1 s1 s2 t2', 's2 r1 s1', 'r1 e2 e1 s1', 's1 e1 t8', 's1 t8 t7 t1', 't2 s2 r1 l2 t3', 't3 l2 l1 m1', 'm1 l1 l0 m0', 'l2 r1 q p', 'l2 p l1', 'l1 p p0 l0', 'p q q0 p0', 'q r1 e2', 'q e2 e20 q0', 'e2 e1 e10 e20', 'e1 t8 t80 e10', 't8 t7 t70 t80'], CAT, (0, .92, -1.08), b=.0034, utuh=True, tekuk='t2-s2-s1-t1 s1-e1 s2-r1 p-p0 q-q0 e1-e10', alur='t3-l2-r1-e2-e20', tarik=300, pegas=20000, nama='peti')
    lipat(dict(a=(.349, .867, -.894), b=(.348, 1.016, -.806), c=(.309, .770, -.836), d=(.316, 1.020, -.768), e=(.300, .872, -.812), f=(.290, .772, -.800), d0=(0, 1.030, -.862), e0=(0, .880, -.868), f0=(0, .775, -.830)), ['a b d e', 'c a e f', 'e d d0 e0', 'f e e0 f0'], KASAR, (0, .92, -1.0), utuh=True, b=.004, nama='bantalan_peti')
    q0, q1, q2 = (np.array(B[k]) for k in ('s1', 'e1', 't8')); n = np.cross(q1 - q0, q2 - q0); di2 = lambda y, z: (q0[0] - (n[1] * (y - q0[1]) + n[2] * (z - q0[2])) / n[0] + .004, y, z); lipat(dict(a=di2(.832, -1.262), b=di2(.822, -1.330), c=di2(.790, -1.240), d=di2(.806, -1.205)), ['a b c d'], MERAH, (0, .95, -1.10), b=.002, tebal=.010, nama='lampu_belakang')
    kotak((0, .932, -1.360), (.110, .012, .010), -28, PLASTIK, .002, 'kait'); lipat(dict(a0=(0, .770, -.90), a=(.150, .770, -.90), b=(.150, .766, -1.08), b0=(0, .766, -1.08), c=(.150, .700, -.90), d=(.150, .700, -1.08)), ['a c d b'], KASAR, (0, .73, -1.0), utuh=True, nama='dudukan_peti')

def belakang(AB):  # one arm on the left holds the wheel, the shaft runs in it; inner mudguard
    kulit([[(x + a * p, y + h * q, z) for p, q in cincin(1, 1, 14, 3.)] for x, y, z, a, h in ((.120, .430, -.190, .040, .056), (.140, .410, -.340, .042, .058), (.150, .365, -.540, .040, .056), (.152, .330, -.720, .040, .054), (.150, .316, -.800, .044, .060))], RANGKA, 'lengan'); putar((.118, *AB), (1, 0, 0), [(0, .084), (.060, .086), (.074, .076), (.080, .050), (.074, .044), (.074, 1e-9)], SATIN, 22, 'gardan'); baut([(.194, AB[0] + .066 * np.sin(a), AB[1] + .066 * np.cos(a)) for a in np.arange(5) * 1.2566], .007, BAJA)
    lempeng(bulat([(-.690, .420), (-.720, .450), (-.790, .455), (-.800, .400), (-.740, .345), (-.700, .360)], .012), -.090, -.140, RANGKA, .006, 'kaliper'); balok([(-.120, .400, -.300, .012, .020), (-.128, .380, -.520, .010, .016), (-.130, .390, -.720, .010, .016)], RANGKA, 'lengan', (1,))
    sabuk(AB, 20, 150, 16, lambda q: .338, garis([(20, .10), (40, .118), (130, .118), (150, .10)]), lambda q: .045, KASAR, 'spatbor_dalam'); None

def knalpot():  # flat chromed pipes under the engine, one long silencer with slanted sides under each case
    for s in (1, -1):
        kulit([[(s * (x + a * p), y + h * q, z) for p, q in cincin(1, 1, 12, 3.4)] for x, y, z, a, h in ((.190, .236, .340, .018, .018), (.192, .232, .250, .032, .028), (.194, .233, .100, .038, .033), (.197, .235, -.010, .040, .034))], KROM, 'pipa_knalpot')
        S_ = [(-.030, .148, .262, .247, .255, .222, .198, .156), (-.180, .148, .266, .251, .262, .223, .1975, .156), (-.250, .150, .292, .270, .276, .228, .211, .158), (-.310, .154, .320, .288, .292, .236, .225, .162), (-.370, .158, .343, .308, .308, .244, .238, .166), (-.430, .162, .358, .326, .322, .252, .252, .170), (-.505, .166, .367, .341, .334, .260, .264, .175)]  # wide flat cover from the box under the engine back to the silencer: z, inner x, upper y, y and x of the outer edge, x and y of the lower edge, inner x there
        ut = [[(a, t), (e, t + .008), (e + .002, y), (f, g), (d, g - .001)] for z, a, t, y, e, f, g, d in S_]; Z_ = [q[0] for q in S_]; g_ = PI(Z_[::-1], np.array(ut)[::-1]); Z = np.r_[.062, .056, -.030, -.110, np.linspace(-.170, -.505, 13)]; C_ = lambda z, k=1.: (lambda Q: [(s * x, y, z + (.35 * (y - .23) if z > 0 else 0)) for x, y in Q.mean(0) + (np.array(bulat([tuple(q) for q in Q], .013, 3)) - Q.mean(0)) * k])(g_(min(z, -.030)))
        kulit([C_(.050, .80), C_(Z[0], .93)] + [C_(z) for z in Z[1:]] + [C_(-.512, .9), C_(-.514, .5)], KROM, 'pipa_knalpot')
        q = np.linspace(-.500, -.255, 8); at_, ba = ([(lambda G_: np.array([s * 1., 1, 1]) * [*(G_[2] * (1 - k) + G_[3] * k + np.array([.0022, -.0012])), z])(g_(z)) for z, k in zip(q, K_)] for K_ in (np.full(8, .10), np.linspace(.16, .42, 8))); _isi('pelindung', [*at_, *ba], [t for i in range(7) for t in (([i, i + 1, i + 8], [i + 1, i + 9, i + 8]) if s > 0 else ([i, i + 8, i + 1], [i + 1, i + 8, i + 9]))], KILAP)  # the dark blade along its side
        for k in (.42, .72): A_, B_ = (np.array([s * (g_(z)[2] * (1 - k) + g_(z)[3] * k)[0], (g_(z)[2] * (1 - k) + g_(z)[3] * k)[1], z]) for z in (-.150, -.035)); batang(A_, B_ + [0, 0, .080], .0035, KROM, sg=5, nama='pipa_knalpot')
        P = [(.168, .362), (.336, .372), (.338, .340), (.262, .268), (.176, .266)]; c = np.array([.250, .322]); O = lambda k, z, dy=0, m=.22: [(s * x, y + dy, z - m * (y - .322)) for x, y in (c + (q - c) * k for q in bulat(P, .016, 3))]
        kulit([O(.90, -.500, .002), O(1, -.503, .001), O(1, -.680), O(1, -1.165, .004), O(1.03, -1.168, .004), O(1.03, -1.196, .004), O(.95, -1.200, .004), O(.90, -1.196, .004), O(.84, -1.150, .004)], KROM, 'knalpot')['lepas'] = 1; kulit([O(.86, -1.140, .004), O(.85, -1.158, .004)], HITAM, 'knalpot')['lepas'] = 1
        [putar((s * x, .335, -1.180), (0, 0, -1), [(-.03, .013), (.004, .013), (.004, .010), (-.02, .009)], SATIN, 12, 'knalpot').__setitem__('lepas', 1) for x in (.215, .262)]
        lempeng(bulat([(-.520, .322), (-.545, .372), (-.690, .372), (-.705, .352), (-.690, .310), (-.540, .306)], .010), s * .334, s * .352, KARET, .005, 'pelindung')

def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); assert np.isfinite(V).all(); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    k = [NORMAL.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = [j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .75]; L['N'][i] = np.array([k[j] for j in i])
    L, im = G.aus(L); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_wing', [L], im, size); print('p_wing:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f} rad {np.arctan(a):.3f}', k, q)

if __name__ == '__main__': bangun(); simpan()

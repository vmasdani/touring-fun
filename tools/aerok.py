# Builds the Aero-K 155 (jalan-desa/assets/models/p_aerok.glb and .jpg), a sport scooter of 2016 to 2020, after photographs. Needs nothing outside the repository.
#
#   python -P tools/aerok.py  and then  python -P tools/cat_motor.py aerok        (--daftar: triangles per part, --miring: what touches the road first, --potong: points of the silencer)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and tools/srgt.py. The corner points of the folded
# panels were solved from eight photographs of one walk round the bike whose cameras were fitted together (axles at z = +-0.675, 1.15 px a millimetre, errors of 2 to 4 px).
# No maker's name, model name or badge is on the bike; the shards on the panels are drawn for the game.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G, satria
from srgt import lipat, balok, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, KROM, HITAM, COR, PERAK, MERAH, AMBER, BENING, KACA, PUTIHL, RATA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, cincin, garis, cakram
_isi = X._isi

AD, AB = np.array([.266, .675]), np.array([.274, -.675])  # axles: y, z
CAT, AKSEN = (.019, .048, .135, .44, .30), (.20, .42, .50, .44, .10)  # the paint: matt dark blue; the shards: pale ice blue
PELEK = (.014, .014, .015, .36, .3); OREN = (.55, .24, .05, .14, 0); ABUG = (.05, .05, .055, .16, .2); ABU = (.046, .047, .051, .50, .05); COR = (.20, .20, .205, .46, .5); GELAS = (.20, .21, .23, .08, .35)  # ABU: the lighter grey of the large panels, GELAS: clear glass over a dark reflector
G.AD, G.AB, G.CAT, G.HITAMCAT, G.PELEK, G.SKALA, G.ZP, G.YP = AD, AB, CAT, AKSEN, PELEK, 440, -.86, 1.095  # the functions of srgt.py read these: wheels, wear and the chart of the paint (pixels per metre, its upper left corner)
_lipat = lipat
def lipat(P, L, *a, lembut=38, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curved skin (see tools/xmax.py)
    lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T = np.array([np.array(v, float) * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
cer = lambda P: {k: np.array(v) * [-1, 1, 1] for k, v in P.items()}  # the points on the right side
def tempel(P, nama, mat=AKSEN, h=.0015):  # a flat drawing (z, y) laid on the outer skin of the parts `nama`, both sides of the bike
    P = np.array(P, float); T = [P[t] for t in np.array(X.telinga(P))]; K = []
    while T:
        t = T.pop(); l = np.linalg.norm(t - np.roll(t, -1, 0), axis=1); i = int(l.argmax())
        if l[i] < .016: K.append(t); continue
        a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; m = (a + b) / 2; T += [np.array([a, m, c]), np.array([m, b, c])]
    A = np.concatenate([p['V'][p['F']] for p in out if p['name'] in nama and p['V'][:, 0].max() > .05]); A = A[A[:, :, 0].min(1) > .02]; Q, F = np.unique(np.round(np.concatenate(K), 6), axis=0, return_inverse=True); V = []
    for z, y in Q:
        a, b, c = A[:, 0, [2, 1]], A[:, 1, [2, 1]], A[:, 2, [2, 1]]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d[np.abs(d) < 1e-12] = 1e-12; u = ((z - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (y - a[:, 1])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (z - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; e = 1e-4; k = (u > -e) & (v > -e) & (u + v < 1 + e)
        if not k.any(): raise ValueError((nama, 'no skin under the drawing at', round(z, 3), round(y, 3)))
        V.append((A[:, 0, 0] + u * (A[:, 1, 0] - A[:, 0, 0]) + v * (A[:, 2, 0] - A[:, 0, 0]))[k].max() + h)
    V = np.column_stack([V, Q[:, 1], Q[:, 0]]); F = F.reshape(-1, 3); t = V[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 0] < 0; F[n] = F[n][:, ::-1]
    for s in (1, -1): out.append(dict(name='gambar', V=V * [s, 1, 1], F=F if s > 0 else F[:, ::-1], mat=mat, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))

def roda(ax, R, RP, w, rw, nama, sudut):  # the tyre and rim of srgt.roda with three pairs of thin spokes in place of its five forks
    n0 = len(out); G.roda(ax, R, RP, w, rw, nama, sudut); del out[n0 + 5:]  # two side walls, the tread, the rim and the hub stay
    y, z = ax; ti = lambda a, r, x=0: np.array([x, y + r * np.sin(a), z + r * np.cos(a)])
    def bilah(S):
        S = [(ti(np.radians(a), r), b, c) for a, r, b, c in S]; E = np.array([q[0] for q in S]); d = np.gradient(E, axis=0); R_ = []
        for (m, b, c), t in zip(S, d): q = np.cross(t / np.linalg.norm(t), [1., 0, 0]); R_.append([m + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .35), (.5, 1), (-.5, 1), (-1, .35), (-1, -.35), (-.5, -1), (.5, -1), (1, -.35))])
        kulit(R_, PELEK, nama)
    for i in range(3):
        a = sudut + 120 * i
        for s in (1, -1): bilah([(a + s * 13, .024, .0125, .024), (a + s * 17, RP * .42, .0095, .019), (a + s * 20.5, RP * .78, .0068, .013), (a + s * 21, RP - .014, .0085, .013)])
        bilah([(a - 15, RP * .30, .006, .014), (a, RP * .32, .006, .014), (a + 15, RP * .30, .006, .014)])  # web between the two roots
    for p in out[n0:]: p['roda'] = ax

def bangun():
    roda(AD, .2657, .194, .055, .040, 'roda_depan', 90); roda(AB, .2748, .188, .070, .054, 'roda_belakang', 78)
    cakram(AD, -.066, .115, .083, .0045, 40)
    for i in range(6): a = i * np.pi / 3 + .3; q = lambda r_, b: (AD[1] + r_ * np.cos(a + b), AD[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.45), q(.090, -.12), q(.090, .12), q(.026, .45)]), -.036, -.0628, PELEK, .002, 'dudukan')['roda'] = AD; c = q(.083, 0); putar((-.066, c[1], c[0]), (-1, 0, 0), [(0, .006), (.003, .0052), (.003, 1e-9)], BAJA, 6, 'baut')['roda'] = AD
    putar((-.069, *AD), (-1, 0, 0), [(0, .050), (.003, .050), (.003, .036), (0, .036)], BAJA, 26, 'cincin_abs')['roda'] = AD
    putar((-.034, *AB), (-1, 0, 0), [(0, .040), (.030, .036), (.040, .030), (.040, 1e-9)], RANGKA, 16, 'naf')['roda'] = AB; putar((.034, *AB), (1, 0, 0), [(0, .072), (.022, .072), (.026, .068), (.026, 1e-9)], COR, 24, 'tromol')['roda'] = AB
    depan(); lampu(); garpu(); kaca(); jam(); stang(); perisai(); samping(); badan(); jok(); mesin(); kiri(); knalpot(); belakang(); coretan()

# ---------- front: painted wings, black cowl, chin, lower wings with the indicators ----------
W = dict(wa=(.185, .887, .234), wb=(.210, .917, .305), ct1=(.170, .931, .418), ct2=(.185, .849, .552), wc=(.128, .932, .425), k1=(.088, .869, .528), k2=(.056, .796, .641), k3=(.017, .733, .713), L0=(.179, .830, .562), L1=(.103, .780, .660), L2=(.016, .724, .712), cs1=(.216, .885, .382), cs2=(.213, .856, .469), cs3=(.198, .815, .556), le0=(.186, .871, .245), le1=(.198, .839, .362), le2=(.201, .784, .512), le3=(.193, .765, .565), le4=(.175, .742, .623), le5=(.148, .687, .687), M1=(.148, .757, .637), M2=(.127, .714, .671))
def depan():
    o = (0, .80, .20)
    lipat(W, ['wc ct1 ct2 k1', 'k1 ct2 L0 L1 k2', 'k2 L1 L2 k3', 'wb ct1 cs1', 'ct1 ct2 cs2 cs1', 'ct2 L0 cs3 cs2', 'wa wb cs1 le1 le0', 'cs1 cs2 le2 le1', 'cs2 cs3 le3 le2', 'cs3 L0 M1 le4 le3', 'M1 M2 le5 le4'], CAT, o, b=.0025, nama='sayap', lembut=30)
    # cowl between them, with the V that sinks in towards the headstock
    N = dict(wc=(.1278, .9325, .4248), k1=(.0878, .8695, .528), k2=(.0558, .7965, .6412), k3=(.0165, .7335, .7135), nt=(0, .710, .726), c0=(0, .784, .679), c1=(0, .861, .605), c2=(0, .863, .556), v2=(.037, .886, .526), v1=(.062, .932, .450), d3=(.072, .960, .405), c3=(0, .924, .492), c4=(0, .967, .414), v2i=(.030, .880, .522), v1i=(.055, .927, .446))
    lipat(N, ['wc k1 c1 c2 v2 v1', 'k1 k2 c0 c1', 'k2 k3 nt c0', 'v1 v2 v2i v1i', 'v2 c2 v2i', 'v1i v2i c2 c3', 'v1i c3 c4 d3', 'v1 v1i d3'], ABU, o, utuh=True, b=.0018, lembut=17, nama='moncong')
    for s in (1, -1): pipa([(s * x, y, z, .0042) for x, y, z in ((.127, .9275, .4225), (.086, .864, .5245), (.054, .791, .6365), (.018, .7315, .7075))], HITAM, 5, 'celah')
    putar((0, .905, .5115), (0, .62, .78), [(-.002, .0165), (.002, .016), (.003, .013), (.0015, .012), (.0015, 1e-9)], KILAP, 18, 'moncong')
    # shelf behind it: low beside the wings, a hump round the headstock
    T = dict(A=(.183, .888, .2335), B=(.2075, .918, .305), C=(.169, .931, .416), D=(.128, .932, .423), v1=(.063, .932, .449), d3=(.073, .960, .404), d1=(.080, .952, .349), d2=(.083, .930, .366), p1=(.106, .914, .372), p2=(.096, .899, .286), p0=(0, .884, .268), n1=(.062, .944, .318), n0=(0, .948, .312), c4=(0, .967, .413), r0=(0, .865, .197), r1=(.060, .867, .201), r2=(.157, .870, .229))
    lipat(T, ['A B C p1 p2 r2', 'C D v1 d2 p1', 'v1 d3 d1 d2', 'd1 d3 c4 n0 n1', 'd2 d1 n1', 'd2 n1 p2 p1', 'n1 n0 p0 p2', 'p2 p0 r0 r1 r2'], ABU, (0, .70, .35), utuh=True, b=.003, nama='rak_depan')
    for s in (1, -1): putar((s * .100, .9085, .312), (0, 1, .05), [(-.002, .0075), (.002, .007), (.002, .0045), (0, .004), (0, 1e-9)], KASAR, 10, 'rak_depan')
    # chin below the lamps, the round horn behind it
    C = dict(M1=(.147, .755, .637), M2=(.126, .7135, .671), M3=(.054, .685, .693), M4=(.011, .683, .714), L2=(.0155, .723, .7125), k3=(.0145, .732, .7145), nt=(0, .708, .726), c=(0, .682, .717), le4=(.173, .740, .624), le5=(.147, .686, .687), q2=(.112, .668, .690), q3=(.052, .663, .702), q4=(0, .661, .713), q5=(.143, .668, .672), e2=(.105, .656, .620), e3=(.048, .638, .630), e4=(0, .636, .634), e5=(.150, .660, .600))
    lipat(C, ['M1 M2 le5 le4', 'M2 q2 le5', 'M2 M3 q3 q2', 'M3 M4 c q4 q3', 'L2 k3 nt c M4', 'le5 q2 q5', ('q2 q3 e3 e2', KASAR), ('q3 q4 e4 e3', KASAR), ('q2 e2 e5 q5', KASAR)], PLASTIK, (0, .74, .45), utuh=True, b=.002, nama='dagu')
    putar((0, .637, .650), (0, -.12, 1), [(-.02, .036), (.004, .036), (.007, .033), (.004, .029), (.002, .012), (.006, .010), (.006, 1e-9)], RANGKA, 22, 'klakson'); putar((0, .637, .650), (0, -.12, 1), [(.0045, .0355), (.0078, .0335), (.0045, .0300)], (.30, .10, .06, .35, .6), 26, 'klakson')
    # lower wing: large side face, return to the nose, clear side lamp between it and the grey strip
    U = dict(u0=(.245, .625, .280), u1=(.243, .724, .540), u2=(.198, .712, .607), u3=(.147, .687, .683), u4=(.115, .654, .710), u6=(.157, .637, .625), u7=(.163, .607, .569), ri1=(.243, .669, .559), ri2=(.197, .674, .607), ia=(.219, .600, .515), id=(.208, .536, .461), W3=(.182, .472, .446), W4=(.170, .480, .466), ic=(.166, .521, .484), r1=(.217, .519, .302), m=(.240, .610, .440))
    lipat(U, ['u0 u1 ri1 m', 'm ri1 ia id', 'u0 m id W3 r1', 'u1 u2 ri2 ri1', 'u2 u3 u6 ri2', 'u3 u4 u6', 'ri1 ri2 u6 u7 ia', 'id ic W4 W3'], CAT, (0, .62, .25), nama='sayap_bawah', lembut=30)
    # indicator: amber bulb under fluted clear glass
    I = {k: np.array(v) for k, v in dict(a=(.2175, .597, .517), b=(.161, .603, .562), c=(.166, .523, .487), d=(.2065, .538, .464)).items()}; oi = (.12, .55, .40)
    lipat({k: v - [.0, 0, .010] for k, v in I.items()}, ['a b c d'], KASAR, oi, b=.001, tebal=.012, nama='rumah_sein')
    q = lambda a, b, t: I[a] * (1 - t) + I[b] * t
    for i in range(6): t0, t1 = i / 6 + .012, (i + 1) / 6 - .004; lipat(dict(a=q('a', 'b', t0), b=q('a', 'b', t1), c=q('d', 'c', t1), d=q('d', 'c', t0)), ['a b c d'], (.26, .24, .21, .10, .35) if i % 2 else (.17, .155, .135, .10, .4), oi, b=.0022, tebal=.003, lapis=False, nama='sein')
    c = lambda s, t: q('a', 'b', s) * (1 - t) + q('d', 'c', s) * t + np.array([.0006, 0, .0014]); lipat(dict(a=c(.12, .14), b=c(.86, .18), c=c(.88, .90), d=c(.22, .90)), ['a b c d'], OREN, oi, b=.004, tebal=.001, lapis=False, nama='sein')
    # grey strip between the wings, side lamp
    S = dict(u0=(.243, .628, .278), u1=(.241, .727, .539), p1=(.215, .724, .578), s5=(.200, .742, .583), s4=(.217, .749, .539), s6=(.172, .748, .612), s2=(.206, .779, .530), s1=(.226, .760, .470), s0=(.241, .640, .262), l3=(.190, .769, .562), t2=(.216, .690, .310), t3=(.196, .772, .488), r1=(.215, .521, .300), r0=(.229, .632, .253))
    lipat(S, ['u0 u1 s4 s1 s0', 'u1 p1 s5 s4', 's4 s5 s6 l3 s2', 's4 s2 s1', 's1 s2 t3', 's0 s1 t3 t2', 's0 r0 r1 u0', 't2 r0 s0'], ABU, (0, .66, .30), b=.003, nama='bilah_depan')
    P = {k: np.array(v) for k, v in dict(p1=(.2135, .721, .580), s5=(.198, .742, .585), s6=(.174, .744, .620), u3=(.147, .690, .684), u2=(.196, .712, .609)).items()}; lipat(P, ['p1 s5 s6 u2', 's6 u3 u2'], GELAS, (0, .70, .45), b=.0018, tebal=.004, nama='lampu_samping', belakang=HITAM)
    for i in range(5): t = .12 + .17 * i; a = P['s5'] * (1 - t) + P['s6'] * t if i < 3 else P['s6'] * (1 - (t - .46) * 1.6) + P['u3'] * (t - .46) * 1.6; b = P['p1'] * (1 - t) + P['u2'] * t if i < 3 else P['u2'] * (1 - (t - .46) * 1.5) + P['u3'] * (t - .46) * 1.5; pipa([(*(a + [.0008, 0, .0008]), .0009), (*(b + [.0008, 0, .0008]), .0009)], (.45, .46, .48, .12, .3), 4, 'lampu_samping')

def lampu():  # sunken tray, light guide along the upper edge, dark projector window outside, two clear bowls with a ribbed reflector inside
    A = np.array([(.176, .829, .565), (.143, .806, .614), (.102, .779, .661), (.060, .752, .688), (.0165, .7225, .711)]); B = np.array([(.147, .757, .638), (.126, .7145, .671), (.092, .698, .682), (.054, .686, .692), (.012, .684, .713)]); o = (0, .77, .40)
    s_ = lambda P, s: np.array([np.interp(s, [0, .25, .5, .75, 1], P[:, j]) for j in range(3)]); T = lambda s, t, d=0: s_(A, s) * (1 - t) + s_(B, s) * t + np.array([.10, .10, .98]) * (d - .007)
    lipat({**{f'a{i}': p for i, p in enumerate(A)}, **{f'b{i}': p for i, p in enumerate(B)}, **{f'A{i}': T(s, .0, -.012) for i, s in enumerate((0, .25, .5, .75, 1))}, **{f'B{i}': T(s, 1, -.012) for i, s in enumerate((0, .25, .5, .75, 1))}}, [f'a{i} a{i+1} A{i+1} A{i}' for i in range(4)] + [f'b{i} b{i+1} B{i+1} B{i}' for i in range(4)] + ['a0 b0 B0 A0', 'a4 b4 B4 A4'] + [f'A{i} A{i+1} B{i+1} B{i}' for i in range(4)], KILAP, (0, .60, .30), b=.0012, tebal=.004, lapis=False, nama='rim_lampu', lembut=0)
    S = np.linspace(.03, .97, 9)
    for a, b in zip(S, S[1:]): lipat(dict(a=T(a, .015, .004), b=T(b, .015, .004), c=T(b, .15 + .03 * (b < .3), .001), d=T(a, .15 + .03 * (a < .3), .001)), ['a b c d'], (.42, .44, .47, .10, .2), o, b=.0003, tebal=.003, lapis=False, nama='lampu')
    lipat(dict(a=T(.10, .24, -.003), b=T(.46, .25, -.003), c=T(.42, .93, -.003), d=T(.20, .93, -.003)), ['a b c d'], ABUG, o, b=.003, tebal=.004, lapis=False, nama='lampu')  # smoked window
    for t in (.40, .56, .72): pipa([(*T(.17, t, .0002), .0008), (*T(.42, t, .0002), .0008)], (.10, .10, .11, .2, .4), 4, 'lampu')
    for s0, s1 in ((.455, .715), (.735, .975)):  # bowls: clear rim, ribs
        E = lambda s, t, d: T(s0 + (s1 - s0) * s, .23 + .73 * t, d); lipat(dict(a=E(.05, 0, .003), b=E(.95, .06, .003), c=E(1, .94, .003), d=E(.12, 1, .003), e=E(.18, .16, -.006), f=E(.84, .20, -.006), g=E(.86, .82, -.006), h=E(.22, .86, -.006)), ['a b f e', 'b c g f', 'c d h g', 'd a e h', ('e f g h', (.20, .21, .23, .15, .6))], (.36, .37, .39, .08, .4), o, b=.0008, tebal=.003, lapis=False, nama='lampu', lembut=0)
        for i in range(5): u = .24 + .15 * i; lipat(dict(a=E(u, .22, -.0035), b=E(u + .085, .22, -.0035), c=E(u + .085, .80, -.0035), d=E(u, .80, -.0035)), ['a b c d'], (.55, .56, .58, .10, .3), o, b=.0014, tebal=.002, lapis=False, nama='lampu')

# ---------- fork, front mudguard, caliper ----------
def garpu():
    Z = lambda y: .655 + (.300 - y) * .47; L = lambda y, r, s: (s * .100, y, Z(y), r)
    for s in (1, -1):
        pipa([L(.68, .0135, s), L(.47, .0135, s)], (.22, .22, .23, .22, .85), 12, 'garpu'); pipa([L(.578, .0145, s), L(.572, .0185, s), L(.520, .0215, s), L(.470, .0205, s), L(.440, .0175, s)], KARET, 12, 'garpu')
        pipa([L(.455, .0185, s), L(.430, .0195, s), L(.300, .0185, s), L(.250, .0175, s), L(.236, .013, s)], RANGKA, 12, 'kaki_garpu'); putar((s * .078, *AD), (s, 0, 0), [(0, .019), (.036, .018), (.039, .014), (.039, 1e-9)], RANGKA, 12, 'kaki_garpu'); putar((s * .117, *AD), (s, 0, 0), [(0, .0125), (.008, .0115), (.008, .006), (.004, .005), (.004, 1e-9)], BAJA, 8, 'as')
    y = .648; kulit([[(q[0], y + e, Z(y) - .47 * e + q[1]) for q in bulat([(-.128, .022, .02), (-.128, -.024, .02), (-.05, -.045, .015), (.05, -.045, .015), (.128, -.024, .02), (.128, .022, .02), (.06, .010, .015), (-.06, .010, .015)])] for e in (-.014, .014)], RANGKA, 'segitiga'); baut([(s * .1285, y, Z(y)) for s in (1, -1)], .008); pipa([(0, .62, Z(.62) - .02, .024), (0, .93, .345, .024)], RANGKA, 12, 'kepala'); pipa([(-.09, *AD, .008), (.09, *AD, .008)], BAJA, 8, 'as')
    for s in (1, -1): putar((s * .062, .650, .528), (0, .1, 1), [(0, .010), (.008, .0095), (.008, 1e-9)], BAJA, 6, 'baut'); kotak((s * .152, .600, .430), (.060, .006, .030), 0, MESIN, .002, 'braket')
    # caliper behind the right leg, hose, sensor cable
    lempeng(bulat([(.548, .352), (.590, .382), (.618, .352), (.622, .292), (.592, .270), (.556, .292)], .012), -.056, -.100, RANGKA, .006, 'kaliper'); [putar((-.100, y, z), (-1, 0, 0), [(0, .015), (.005, .014), (.007, .010), (.007, 1e-9)], MESIN, 12, 'kaliper') for y, z in ((.345, .580), (.306, .586))]; lempeng(bulat([(.585, .400), (.640, .360), (.676, .300), (.640, .262), (.600, .290)], .010), -.080, -.092, MESIN, .003, 'kaliper'); baut([(-.093, .382, .602), (-.093, .290, .634)], .008)
    selang([(-.095, .375, .575), (-.122, .420, .560), (-.128, .480, .530), (-.112, .560, .505), (-.08, .63, .50)], .0045, KARET, 5); selang([(-.095, .30, .640), (-.104, .38, .590), (-.128, .46, .552), (-.118, .56, .520)], .0030, KARET, 4)
    # mudguard: painted blade with its ears, dark covers down the legs, a flap behind the wheel
    M = dict(f0=(0, .575, .580), F1=(.066, .572, .574), F2=(.040, .567, .665), F3=(0, .576, .706), F4=(0, .517, .833), F5=(0, .463, .889), F6=(.055, .477, .830), F7=(.081, .501, .731), F8=(.096, .489, .657), F9=(.092, .539, .600), Fa=(.079, .547, .692), Fb=(.062, .518, .786))
    lipat(M, ['f0 F3 F2 F1', 'F3 F4 Fb Fa F2', 'F4 F5 F6 Fb', 'Fa Fb F6 F7', 'F2 Fa F9 F1', 'Fa F7 F8 F9'], CAT, (0, .30, .68), b=.003, tebal=.004, utuh=True, nama='spatbor_cat', lembut=30)
    H = dict(G0=(.112, .560, .575), G1=(.095, .538, .598), G2=(.125, .474, .586), G3=(.127, .403, .628), G4=(.121, .335, .667), G5=(.114, .331, .680), G6=(.105, .377, .698), G7=(.090, .488, .676), G8=(.126, .430, .655)); lipat(H, ['G0 G2 G7 G1', 'G2 G8 G7', 'G2 G3 G8', 'G3 G4 G8', 'G4 G5 G6 G8', 'G8 G6 G7'], ABU, (.03, .43, .64), b=.003, tebal=.006, nama='penutup_garpu'); [putar((s * x, y, z), (s, 0, .2), [(-.002, .0105), (.0015, .010), (.0015, .0075), (-.001, .007), (-.001, 1e-9)], HITAM, 12, 'penutup_garpu') for s in (1, -1) for x, y, z in ((.1268, .452, .640), (.1232, .370, .672))]
    sabuk(AD, 112, 178, 10, garis([(112, .292), (150, .290), (178, .296)]), garis([(112, .085), (150, .076), (178, .050)]), garis([(112, .02), (140, .03), (178, .02)]), KASAR, 'spatbor_belakang_roda')
def sabuk(ax, q0, q1, n, rr, ww, dd, mat, nama):  # a trough round a wheel from angle q0 to q1: radius, half width, depth of its sides
    R = []; t = np.array([-1, -.94, -.55, 0, .55, .94, 1]); h = np.array([1, .25, .04, 0, .04, .25, 1])
    for q in np.linspace(q0, q1, n): a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, ax[0] + g * np.sin(a), ax[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
    kulit(R, mat, nama)

# ---------- short dark screen, instrument, handlebar ----------
def kaca():
    K = dict(s0=(0, 1.127, .3125), s1=(.095, 1.103, .300), s2=(.107, 1.072, .306), s4=(.058, .990, .454), s3=(0, .974, .489), m0=(0, 1.050, .4105), m1=(.052, 1.040, .398))
    lipat(K, ['s0 s1 m1 m0', 's1 s2 m1', 's2 s4 m1', 'm0 m1 s4 s3'], KACA, (0, 1.0, .25), utuh=True, b=.0025, tebal=.004, belakang=(.012, .013, .015, .3, 0), nama='kaca', lembut=30)
    F = dict(a=(.100, 1.063, .330), b=(.062, .994, .447), c=(.050, 1.000, .447), d=(.072, 1.050, .366), e=(.086, 1.060, .348)); n = np.array([.22, .55, .82]) * .0035; lipat({k: np.array(v) + n for k, v in F.items()}, ['a b c d e'], PLASTIK, (0, 1.0, .25), b=.002, tebal=.004, lapis=False, nama='kaki_kaca'); [putar(np.array([s * x, y, z]) + n * [s, 1, 1] * 1.5, n * [s, 1, 1], [(-.002, .0050), (.0025, .0046), (.0025, .0028), (.001, .0025), (.001, 1e-9)], BAJA, 8, 'baut_kaca') for s in (1, -1) for x, y, z in ((.084, 1.049, .359), (.063, 1.011, .421))]
O_, NJ = np.array([0, 1.0455, .2525]), np.array([0, .80, -.60])  # middle of the instrument, its normal
def jam():
    n = NJ; o = O_; u, v = np.array([-1., 0, 0]), np.array([0, .60, .80]); T = lambda a, b, h=0: o + u * a + v * b + n * h; Q = lambda k, h: [T(a * k, b * k, h) for a, b in ((-.093, .020), (-.060, .044), (.060, .044), (.093, .020), (.060, -.034), (.022, -.050), (-.022, -.050), (-.060, -.034))]
    kulit([Q(.9, -.05), Q(1.02, -.02), Q(1.02, .0035), Q(.95, .0035), Q(.93, -.001)], KILAP, 'jam'); kulit([Q(.94, -.008), Q(.94, 0)], (.014, .015, .018, .55, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, h: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); PUT, LCD, RED = (.74, .82, .90, .5, 0), (.040, .085, .150, .5, 0), (.12, .22, .34, .5, 0)
    gores([(-.070, .032), (.070, .032), (.050, -.018), (-.050, -.018)], [[0, 1, 2], [0, 2, 3]], LCD, .0010)
    def angka(x, y, w, h, s, t):  # a digit of seven bars
        B = dict(a=(0, h - t, w, h), d=(0, 0, w, t), g=(0, h / 2 - t / 2, w, h / 2 + t / 2), f=(0, h / 2, t, h), b=(w - t, h / 2, w, h), e=(0, 0, t, h / 2), c=(w - t, 0, w, h / 2)); return [(x + p, y + q, x + r, y + z) for k in s for p, q, r, z in [B[k]]]
    seg(angka(-.013, -.004, .012, .024, 'abged', .0026) + angka(.003, -.004, .012, .024, 'afgcd', .0026), PUT, .0018); seg(angka(.034, .012, .0045, .009, 'bc', .0011) + angka(.041, .012, .0045, .009, 'afgcd', .0011) + angka(.048, .012, .0045, .009, 'abc', .0011) + angka(-.052, .012, .0045, .009, 'abged', .0011) + angka(-.045, .012, .0045, .009, 'bfgc', .0011), RED, .0018)
    seg([(-.060 + .0068 * i, .0265, -.0552 + .0068 * i, .0300) for i in range(18)], RED, .0016); seg([(-.060 + .0068 * i, .0265, -.0552 + .0068 * i, .0300) for i in range(6)], PUT, .0020); seg([(-.043 + .005 * i, -.013, -.040 + .005 * i, -.0085 + .0009 * i) for i in range(5)], PUT, .0018); seg([(.022, -.013, .042, -.0115), (.022, -.0085, .038, -.007), (-.020, -.0125, .014, -.011)], RED, .0018)
    seg([(-.022, -.030, -.017, -.026)], (.55, .24, .02, .5, 0), .0012); seg([(-.0025, -.030, .0025, -.026)], (.03, .42, .10, .5, 0), .0012); seg([(.017, -.030, .022, -.026)], (.05, .12, .5, .5, 0), .0012); seg([(-.0025, -.042, .0025, -.0385)], (.5, .02, .02, .5, 0), .0012)
    lipat(dict(a=(.050, 1.0775, .299), b=(0, 1.0835, .304), c=(0, 1.098, .330), d=(.060, 1.088, .325), e=(.080, 1.066, .300)), ['a b c d', 'a d e'], KASAR, (0, 1.0, .33), utuh=True, b=.002, nama='topi_jam')

def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    G2 = lambda P: np.column_stack([np.sign(P[:, 0]) * np.where(np.abs(P[:, 0]) > .235, .235 + (np.abs(P[:, 0]) - .235) * .86, np.abs(P[:, 0])), P[:, 1] - .010 - (np.abs(P[:, 0]) - .235) * .23, P[:, 2] + .083 - (np.abs(P[:, 0]) - .235) * .06])  # the grips droop outwards and lie farther forward than on the donor
    for i, k in enumerate(k0):
        if int(k) in (285, 295, 346, 500, 527, 1160, 1292): continue
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u].copy(); P[:, 1] = 1.170 + (P[:, 1] - 1.170) * .40 if int(k) in (55, 56, 452, 564, 737, 1268, 1269, 850, 1292, 1160, 346, 527, 500) else P[:, 1]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=G2(P), F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        g = lambda *p: tuple(G2(np.array([p]))[0]); pipa([(*g(s * .345, 1.049, .147), .0112), (*g(s * .235, 1.046, .199), .0112), (s * .150, 1.035, .290, .0112)], RANGKA, 9, 'stang'); pipa([(*g(s * .247, 1.0465, .193), .0165), (*g(s * .358, 1.049, .142), .0165), (*g(s * .3585, 1.049, .1418), .0180), (*g(s * .368, 1.049, .1375), .0180), (*g(s * .372, 1.049, .1355), .0140)], KARET, 10, 'gagang')
        kotak((s * .196, 1.054, .262), (.028, .012, .018), -20, (.42, .02, .015, .4, 0) if s < 0 else (.05, .05, .052, .5, 0), .003, 'sakelar')
        # mirrors: rubber foot, long bent stem, pointed six-cornered head with a fold across its back
        pipa([(s * .178, 1.068, .275, .0105), (s * .182, 1.112, .275, .0095), (s * .183, 1.118, .275, .0070)], KARET, 10, 'spion'); selang([(s * .182, 1.110, .275), (s * .187, 1.140, .274), (s * .205, 1.153, .270), (s * .295, 1.185, .266)], .0054, RANGKA, 7, 3)
        c = np.array([s * .346, 1.196, .240]); m = np.array([-s * .20, .03, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); B = bulat([(.079, .024, .008), (.064, .036, .008), (-.022, .038, .012), (-.076, -.012, .010), (-.056, -.032, .010), (-.012, -.046, .010), (.044, -.024, .014)], .010, 3); O = lambda k, dn, gx=0, gy=0: [c + e * (a * k + gx) + v * (b * k + gy) + m * dn for a, b in B]
        kulit([O(.30, -.036, -.022, .002), O(.66, -.030, -.012), O(.93, -.013), O(1, -.002), O(.985, .003)], ABU, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin'); pipa([(*(c + e * a + v * b + m * h), .0016) for a, b, h in ((-.060, -.010, -.022), (.004, .004, -.0355), (.066, .026, -.016))], HITAM, 4, 'spion'); pipa([(s * .284, 1.181, .2645, .0070), (s * .306, 1.188, .264, .0100)], KARET, 8, 'spion')
        selang([(s * .200, 1.000, .300), (s * .160, .968, .320), (s * .110, .950, .335), (s * .05, .935, .36)], .0055, KARET, 5); selang([(s * .215, .995, .290), (s * .175, .955, .305), (s * .120, .938, .320), (s * .05, .92, .34)], .0042, KARET, 5)
    # cover: painted towards the rider, black in front
    o = (0, .99, .29); J = lambda a, b, h=.004: tuple(O_ + np.array([a, .60 * b, .80 * b]) + NJ * h)
    C = dict(a=(.176, 1.079, .270), a1=(.150, 1.080, .285), b=(.172, 1.030, .254), j1=J(.095, .021), j2=J(.061, -.035), j3=J(.022, -.051), j4=(0, *J(0, -.051)[1:]), r3=(.058, 1.008, .195), r30=(0, 1.012, .191), r1=(.050, .962, .181), r10=(0, .962, .177), r0=(.022, .902, .221), r00=(0, .900, .218), e2=(.160, .992, .285), e3=(.083, .957, .284), e4=(.055, .923, .268), j5=J(.075, .036), a2=(.090, 1.083, .305))
    lipat(C, ['a a1 j1 b', 'b j1 j2 r3', 'j2 j3 r3', 'j3 j4 r30 r3', 'r3 r30 r10 r1', 'r1 r10 r00 r0', 'b r3 e3 e2', 'r3 r1 e3', 'r1 r0 e4 e3', 'a1 a2 j5 j1'], CAT, o, utuh=True, b=.0035, nama='tutup_stang')
    D = dict(a=(.178, 1.080, .272), a1=(.151, 1.081, .287), n1=(.229, 1.066, .299), n2=(.109, 1.058, .345), n6=(.171, 1.026, .371), n7=(.173, .987, .349), n3=(.062, .996, .432), n30=(0, .980, .462), n5=(.083, .968, .371), n50=(0, .955, .392), n8=(.100, .938, .310), n80=(0, .926, .325), e2=(.162, .990, .289), e3=(.085, .955, .288), e4=(.056, .921, .271), e40=(0, .899, .221), e41=(.023, .900, .224), a2=(.091, 1.084, .307), w=(.225, 1.008, .305))
    lipat(D, ['a n1 n6 n2 a1', 'a1 n2 a2', 'n2 n6 n3', 'n3 n6 n7 n5', 'n3 n5 n50 n30', 'n5 n7 n8', 'n5 n8 n80 n50', 'n1 w n7 n6', 'w e2 n7', 'e2 e3 n8 n7', 'e3 e4 n8', 'e4 e41 e40 n80 n8', 'a2 n2 n3', 'a w n1'], PLASTIK, o, utuh=True, b=.004, nama='topeng_stang')
    putar((0, .921, .203), (0, -.35, -1), [(-.004, .0070), (.002, .0065), (.002, .0042), (.0005, .0038), (.0005, 1e-9)], KASAR, 8, 'baut'); [putar((s * .108, 1.022, .222), (s * .3, .1, -1), [(-.002, .0060), (.0012, .0056), (.0012, 1e-9)], HITAM, 10, 'baut') for s in (1, -1)]

# ---------- inside of the leg shield: dash, glove box, key, tunnel, foot boards ----------
def perisai():
    o = (0, .75, .60)
    P = dict(r0=(0, .864, .199), r1=(.060, .866, .203), r2=(.156, .869, .231), A=(.184, .886, .2365), le1=(.196, .838, .362), le2=(.199, .783, .512), t3=(.194, .772, .488), gP=(.198, .698, .334), b0=(0, .698, .280), b1=(.100, .700, .291), m=(.146, .800, .296), q0=(0, .770, .232), q1=(.070, .772, .236))
    lipat(P, ['r0 r1 q1 q0', 'q0 q1 b1 b0', 'r1 r2 m q1', 'q1 m b1', 'r2 A le1 m', ('m le1 le2 t3 gP', KASAR), 'm gP b1'], PLASTIK, o, utuh=True, b=.003, nama='perisai')
    for s in (1,): lipat(dict(a=(.150, .866, .228), b=(.004, .861, .1965), c=(.006, .776, .229), d=(.022, .738, .250), e=(.082, .738, .254), f=(.139, .800, .291)), ['a b c d e f'], ABU, (.06, .80, .50), b=.004, tebal=.010, sisi=(s,), lembut=0, nama='laci')  # lid of the glove box, left
    c = np.array([-.106, .824, .2425]); n = np.array([-.10, .12, -1.]); n /= np.linalg.norm(n)
    K = lambda k, h: [c + np.array([x * k, y * k, 0]) + n * h for x, y in bulat([(-.030, .028), (.030, .028), (.034, -.010), (.014, -.040), (-.014, -.040), (-.034, -.010)], .010, 2)]; kulit([K(1.05, -.03), K(1.0, .004), K(.90, .008), K(.86, .004)], KASAR, 'kunci'); putar(c + n * .004 + [0, .006, 0], n, [(0, .0225), (.009, .0215), (.012, .018), (.012, .016), (.0095, .0155), (.0095, 1e-9)], BAJA, 20, 'kunci'); putar(c + n * .013 + [0, .006, 0], n, [(0, .0105), (.012, .0095), (.014, .007), (.014, 1e-9)], ALU, 14, 'kunci'); kotak(c + n * .030 + [0, .006, 0], (.006, .022, .014), 6, PLASTIK, .002, 'kunci'); [kotak(c + n * .010 + [q, -.024, 0], (.014, .009, .004), 6, (.05, .05, .052, .4, 0), .001, 'kunci') for q in (-.009, .009)]
    # tunnel: dip behind the dash, lid of the filler, ridges down from the grey blades, side walls
    T = dict(b0=(0, .699, .279), b1=(.100, .701, .290), t2=(.203, .691, .322), t1=(.060, .570, .158), t10=(0, .568, .154), a1=(.066, .600, .076), a0=(0, .601, .074), z1=(.074, .622, -.030), z0=(0, .622, -.030), e1=(.094, .588, .160), S2=(.103, .582, -.002), ph=(.080, .531, .124), pl=(.082, .339, .306), r0=(.228, .632, .255), r1=(.214, .519, .300), c1=(.110, .520, .345), c2=(.110, .330, .372), r2=(.209, .432, .320), r4=(.176, .291, .404), z2=(.095, .640, -.080))
    lipat(T, ['b0 b1 t1 t10', 't10 t1 a1 a0', 'a0 a1 z1 z0', 'b1 t2 e1 t1', 't1 e1 S2 a1', 'a1 S2 z2 z1', 't2 r0 r1 c1 e1', 'e1 c1 c2 pl ph', 'e1 ph S2', 'r1 r2 c2 c1', 'r2 r4 c2'], PLASTIK, (0, .40, .10), utuh=True, b=.004, nama='terowongan')
    for a, b, h, m_, k in (((.052, .655, .2385), (.046, .592, .176), .0022, KASAR, 0), ((.044, .649, .2325), (.039, .597, .181), .0045, KASAR, 1)): t = np.array([0, .69, -.72]) * (.0050 + .0030 * k); lipat({n: np.array(q) + t for n, q in dict(a=a, a0=(0, *a[1:]), b=b, b0=(0, *b[1:])).items()}, ['a a0 b0 b'], m_, (0, .50, .40), utuh=True, b=.003, tebal=h, nama='tutup_tangki')  # lid of the filler in its shallow frame
    H = dict(a=(.0878, .475, .150), b=(.1012, .510, .300), c=(.0948, .385, .315)); lipat({k: np.array(v) + [.0025, 0, 0] for k, v in H.items()}, ['a b c'], KASAR, (0, .45, .22), b=.004, tebal=.006, lapis=False, nama='terowongan')  # pressed triangle in the side wall
    # leg shield: rim towards the rider, cheek outside, wall behind the wheel with air slots
    R = dict(r0=(.229, .632, .256), r1=(.216, .519, .302), r2=(.211, .432, .322), r3=(.217, .435, .349), r4=(.180, .290, .409), W3=(.183, .474, .445), f6=(.226, .281, .366), b6=(.237, .260, .359), gx=(.151, .243, .403), ft=(.170, .360, .428), g7=(.108, .192, .392), a=(.106, .500, .430), b=(.098, .340, .405), c=(.088, .200, .386), a0=(0, .500, .430), b0=(0, .340, .405), c0=(0, .200, .386), r4b=(.178, .288, .402), W4=(.168, .482, .462))
    lipat(R, ['r1 r2 r3 W3', 'W3 r3 r4 ft', 'r3 b6 r4', 'r2 f6 b6 r3', 'r4 b6 gx ft', ('W3 ft b a', KASAR), ('ft gx g7 c b', KASAR), ('a b b0 a0', KASAR), ('b c c0 b0', KASAR)], ABU, (0, .42, .18), utuh=True, nama='pipi')
    for s in (1, -1):
        for i in range(7): y = .235 + .030 * i; lipat(dict(a=(.062, y, .4005), b=(.094, y + .016, .4035), c=(.094, y + .024, .3985), d=(.062, y + .008, .3955)), ['a b c d'], HITAM, (.08, y - .02, .30), b=.001, tebal=.006, sisi=(s,), lapis=False, nama='kisi')
    kotak((0, .545, .395), (.22, .16, .06), 0, HITAM, .02, 'rongga'); kotak((0, .755, .44), (.35, .09, .17), 0, HITAM, .03, 'rongga'); kotak((0, .75, .42), (.26, .20, .24), 0, HITAM, .03, 'rongga'); kotak((0, .62, .40), (.30, .10, .10), 0, HITAM, .02, 'rongga'); kotak((0, .44, .15), (.13, .26, .36), 0, HITAM, .02, 'rongga')

# ---------- side: long blade with the hollow of the passenger's peg, foot boards, belly ----------
def samping():
    B = dict(S1=(.200, .706, -.484), pa=(.196, .699, -.471), pb=(.201, .664, -.438), pd=(.203, .545, -.233), pe=(.190, .462, -.059), pf=(.217, .383, -.160), pg=(.205, .391, -.202), th=(.154, .623, -.095), S2=(.103, .580, -.002), pi=(.150, .557, -.030), pj=(.126, .517, .040), ph=(.080, .531, .124), pk=(.106, .480, .069), pl=(.083, .339, .306), pm=(.080, .288, .321), pn=(.134, .349, .105), po=(.136, .363, .020), pp=(.182, .351, -.073), fa=(.180, .656, -.250), mm=(.205, .590, -.262), fl1=(.190, .353, -.101))
    lipat(B, ['S1 pa pb mm fa', 'fa mm pi th', 'pb pd pe pi mm', 'th pi S2', 'pe pp po pn pj pi', 'pe pf fl1 pp', ('S2 pi pj ph', KASAR), 'ph pj pk', 'ph pk pl', 'pj pn pm pl pk'], ABU, (0, .45, .05), nama='sapuan')
    K = dict(pb=(.200, .663, -.437), pd=(.201, .544, -.233), pe=(.188, .461, -.061), pf=(.215, .383, -.161), pg=(.203, .391, -.203), h=(.180, .500, -.335), a=(.172, .620, -.415), b=(.170, .540, -.260), c=(.160, .463, -.092), d=(.180, .400, -.172), e=(.165, .500, -.290)); lipat(K, ['pb pd b a', 'pd pe c b', 'pe pf d c', ('a b c d e', KASAR), 'pf pg d', 'pg h e d', 'h pb a e'], PLASTIK, (0, .50, -.20), b=.003, nama='lubang_pijakan')
    baut([(s * .2150, .662, -.379) for s in (1, -1)], .009, KASAR); [putar((s * x, y, z), (s, .1, 0), [(-.004, r), (.001, r * .92), (.001, r * .62), (-.002, r * .58), (-.002, 1e-9)], HITAM, 12, 'baut') for s in (1, -1) for x, y, z, r in ((.1865, .402, -.062, .014), (.0925, .323, .280, .009))]
    for s in (1, -1): balok([(.206, .584, -.268, .006, .007), (.218, .566, -.250, .008, .012), (.226, .520, -.206, .008, .0125), (.231, .478, -.168, .009, .010), (.229, .466, -.156, .007, .006)], PERAK, 'pijakan_belakang', (s,)); putar((s * .186, .478, -.170), (s, 0, 0), [(0, .020), (.030, .018), (.034, .012), (.034, 1e-9)], RANGKA, 12, 'pijakan_belakang')
    # foot board: dished floor with a rubbed rim, flank with a ridge
    F = dict(pp=(.181, .352, -.073), po=(.135, .364, .020), pn=(.133, .350, .105), pm=(.079, .289, .321), i1=(.098, .276, .318), i2=(.150, .284, .120), i3=(.168, .312, .012), i4=(.187, .345, -.070), pl=(.083, .340, .306), fl0=(.203, .391, -.201), fl1=(.189, .354, -.101), f2=(.203, .306, .021), f3=(.205, .278, .130), f4=(.207, .263, .232), f5=(.212, .259, .292), f6=(.226, .282, .366), c2=(.109, .331, .370), r4=(.176, .292, .403), i5=(.112, .270, .375))
    lipat(F, ['pm pn i2 i1', 'pn po i3 i2', 'po pp i4 i3', 'pp fl1 i4', ('i1 i2 f3 f4 f5', KASAR), ('i2 i3 f2 f3', KASAR), ('i3 i4 fl1 f2', KASAR), ('i1 f5 f6 r4 i5', KASAR), 'i5 r4 c2', 'pl pm i1 i5 c2'], PLASTIK, (.14, .60, .15), nama='papan')
    for s in (1, -1): [lipat(dict(a=(.150 + .013 * i, .2815 - .0042 * i, .285), b=(.154 + .013 * i, .2805 - .0042 * i, .285), c=(.168 + .0085 * i, .2905 - .0028 * i, .098), d=(.164 + .0085 * i, .2915 - .0028 * i, .098)), ['a b c d'], KARET, (.17, .1, .2), b=.001, tebal=.003, sisi=(s,), lapis=False, nama='karet_kaki') for i in range(4)]
    L = dict(fl0=(.204, .391, -.201), fl1=(.191, .355, -.101), f2=(.206, .307, .021), f3=(.209, .280, .130), f4=(.211, .264, .232), f5=(.214, .260, .292), f6=(.227, .283, .366), b0=(.196, .366, -.194), b1=(.203, .328, -.097), b2=(.214, .286, .024), b3=(.217, .262, .130), b4=(.220, .248, .228), b5=(.223, .241, .291), b6=(.237, .260, .359)); lipat(L, ['fl0 fl1 b1 b0', 'fl1 f2 b2 b1', 'f2 f3 b3 b2', 'f3 f4 b4 b3', 'f4 f5 b5 b4', 'f5 f6 b6 b5'], PLASTIK, (.10, .28, .05), b=.002, nama='tepi_papan')
    Q = dict(b0=(.194, .365, -.193), b1=(.201, .327, -.097), b2=(.212, .285, .024), b3=(.215, .261, .130), b4=(.218, .247, .228), b5=(.221, .240, .291), b6=(.235, .259, .358), g0=(.200, .243, -.167), g1=(.230, .256, .032), g2=(.144, .196, -.094), g3=(.170, .181, -.069), g4=(.162, .181, .059), g5=(.112, .168, .233), g6=(.118, .171, .284), g7=(.109, .193, .392), gx=(.151, .243, .403), h0=(.192, .360, -.195), h1=(.150, .240, -.175), z2=(0, .192, -.094), z4=(0, .178, .059), z5=(0, .166, .233), z6=(0, .168, .284), z7=(0, .193, .392))
    lipat(Q, ['b0 b1 g1 g0', 'b1 b2 b3 g1', 'g0 g1 g4 g3 g2', 'g1 b3 b4 g5 g4', 'b4 b5 g6 g5', 'b5 b6 gx g7 g6', ('g2 g3 g4 z4 z2', KASAR), ('g4 g5 z5 z4', KASAR), ('g5 g6 z6 z5', KASAR), ('g6 g7 z7 z6', KASAR)], ABU, (0, .27, .08), utuh=True, b=.004, nama='panggul')

# ---------- tail ----------
def badan():
    o = (0, .74, -.45)
    E = dict(ta=(0, .918, -.826), tb=(.109, .881, -.740), tc=(.170, .836, -.617), td=(.177, .818, -.583), te=(.187, .741, -.517), tf=(.200, .829, -.553), tg=(.211, .745, -.324), S1=(.201, .708, -.483), th=(.155, .625, -.095), ti=(.122, .648, -.070), tj=(.166, .764, -.343), tk=(.152, .870, -.498), tl=(.073, .915, -.762), z=(0, .922, -.770), t2=(.071, .905, -.800))
    lipat(E, ['ta t2 tl z', 't2 tb tl', 'tl tb tc tf tk', 'tc td tf', 'td te S1 tg tf', 'tf tg tj tk', 'tg th ti tj', 'tg S1 th'], CAT, o, utuh=True, nama='ekor', lembut=30); [pipa([(s * .0715, .9065, -.8005, .0011), (s * .0735, .9168, -.763, .0011)], HITAM, 4, 'celah') for s in (1, -1)]
    # lamp: red glass that is lower in the middle, five upright bars of light, clear corners
    L = dict(la=(.071, .872, -.760), lb=(.078, .874, -.722), lc=(.071, .833, -.696), ld=(.052, .831, -.727), l0=(0, .864, -.778), d0=(0, .834, -.742), m=(.045, .869, -.768), n=(.032, .832, -.734)); lipat(L, [('la m n ld', (.55, .30, .29, .10, .1)), 'm l0 d0 n', ('la ld lc lb', (.55, .30, .29, .10, .1))], MERAH, (0, .85, -.60), utuh=True, b=.0018, tebal=.004, nama='lampu_belakang', belakang=HITAM)
    v = {k: np.array(q) for k, q in L.items()}
    for s in (1, -1):
        for i in range(5): t = .06 + .19 * i; a, b = v['l0'] * (1 - t) + v['la'] * t, v['d0'] * (1 - t) + v['ld'] * t; w = np.array([.0042, 0, 0]); f = lambda q: a * (1 - q) + b * q + [0, .0002, -.0014]; lipat(dict(a=f(.20) - w, b=f(.20) + w, c=f(.80) + w, d=f(.80) - w), ['a b c d'], (.80, .06, .045, .12, 0), (0, .85, -.60), sisi=(s,), b=.001, tebal=.001, lapis=False, nama='lampu_belakang')
    # black below: flank between paint and wheel, hollow over the lamp of the plate, carrier of the rear indicators
    D = dict(t2=(.0705, .901, -.796), ta=(0, .914, -.821), tb=(.108, .878, -.737), tc=(.169, .833, -.614), td=(.176, .815, -.580), te=(.186, .738, -.514), S1=(.200, .705, -.481), pa=(.195, .698, -.470), pb=(.200, .663, -.437), di0=(.151, .797, -.699), dk1=(.180, .710, -.531), dk3=(.117, .664, -.559), dk4=(.146, .567, -.439), dk5=(.150, .473, -.366), h=(.179, .499, -.334), lb=(.079, .876, -.722), la=(.072, .875, -.760), lc=(.072, .832, -.695), l0=(0, .867, -.778), d0=(0, .831, -.741), ld=(.052, .829, -.726), e1=(.092, .795, -.735), e0=(0, .797, -.748), k2=(.098, .715, -.706), k0=(0, .715, -.706), c3=(0, .664, -.560), c4=(0, .567, -.440), c5=(0, .473, -.368), l9=(.075, .832, -.700))
    lipat(D, [('t2 ta l0 la', KASAR), ('t2 la lb tb', KASAR), 'tb lb lc di0 tc', 'tc di0 dk1 te td', 'te dk1 pa S1', 'pa dk1 dk3 dk4 pb', 'pb dk4 dk5 h', 'lc ld d0 e0 e1', 'lc e1 di0', 'di0 e1 k2 dk3 dk1', ('e1 e0 k0 k2', KASAR), ('k2 k0 c3 dk3', KASAR), ('dk3 c3 c4 dk4', KASAR), ('dk4 c4 c5 dk5', KASAR)], PLASTIK, (0, .72, -.50), utuh=True, nama='buntut')
    N = dict(a=(.150, .803, -.690), b=(.105, .806, -.745), c=(.060, .798, -.795), c0=(0, .802, -.812), d=(.168, .784, -.735), e=(.110, .772, -.790), f=(.055, .770, -.822), f0=(0, .774, -.832), g=(.160, .764, -.700), h=(.105, .748, -.770), i=(.052, .742, -.810), i0=(0, .742, -.818), j=(.125, .730, -.680), k=(.060, .722, -.760), k0=(0, .722, -.765), b0=(0, .806, -.745)); lipat(N, ['a b e d', 'b c f e', 'c c0 f0 f', 'd e h g', 'e f i h', 'f f0 i0 i', 'g h k j', 'h i i0 k0 k', 'b b0 c0 c'], PLASTIK, (0, .76, -.68), utuh=True, b=.003, nama='dudukan_sein')
    kulit([[(w * np.cos(a), .770 + .014 * np.sin(a), z) for a in np.arange(12) * np.pi / 6] for w, z in ((.034, -.815), (.033, -.842), (.024, -.850), (.010, -.853))], KASAR, 'lampu_pelat'); kotak((0, .757, -.838), (.044, .003, .020), 0, (.70, .66, .55, .3, 0), .001, 'lampu_pelat')
    for s in (1, -1):
        pipa([(s * .058, .771, -.822, .0135), (s * .100, .773, -.814, .0125)], KARET, 10, 'sein_belakang'); [putar((s * (.066 + .008 * i), .7713, -.8205 + .0015 * i), (s, 0, .15), [(0, .0148), (.003, .0148)], KARET, 10, 'sein_belakang') for i in range(4)]
        q = dict(t=(.186, .781, -.788), a=(.104, .799, -.804), b=(.140, .797, -.802), c=(.096, .772, -.812), d=(.110, .748, -.806), e=(.150, .760, -.800), m=(.118, .774, -.830), n=(.150, .779, -.820), a1=(.106, .794, -.780), t1=(.176, .781, -.774), d1=(.112, .752, -.782)); lipat(q, ['c a m', 'a b n m', 'b t n', 't e n', 'e d m n', 'd c m', ('a c d d1 a1', PLASTIK), ('b a a1 t1 t', PLASTIK), ('d e t t1 d1', PLASTIK), ('a1 d1 t1', PLASTIK)], (.21, .20, .185, .09, .35), (.128, .774, -.800), sisi=(s,), b=.002, tebal=.003, lapis=False, nama='sein_belakang'); lipat(dict(a=(.112, .792, -.8195), b=(.146, .790, -.8135), c=(.158, .776, -.8130), d=(.116, .758, -.8185)), ['a b c d'], OREN, (.128, .774, -.79), sisi=(s,), b=.002, tebal=.001, lapis=False, nama='sein_belakang')
    # flap that carries the plate, red reflector
    P = dict(q7=(.089, .711, -.798), q1=(.121, .694, -.760), q3=(.092, .582, -.862), p3=(.086, .622, -.880), p30=(0, .622, -.892), q70=(0, .713, -.806), q4=(.044, .449, -1.014), q5=(0, .442, -1.036), m=(.062, .555, -.945), m0=(0, .555, -.952), i1=(.110, .690, -.735), i3=(.080, .580, -.838)); lipat(P, ['q7 p3 p30 q70', 'p3 m m0 p30', 'm q4 q5 m0', 'q7 q1 q3 p3', 'p3 q3 q4 m', 'q1 i1 i3 q3'], ABU, (0, .58, -.70), utuh=True, b=.003, tebal=.005, nama='spatbor_belakang')
    kotak((0, .566, -.9545), (.094, .036, .014), 38, KASAR, .003, 'mata_kucing'); kotak((0, .567, -.9605), (.084, .026, .010), 38, MERAH, .002, 'mata_kucing'); kotak((0, .674, -.8495), (.150, .060, .012), 34, KASAR, .003, 'dudukan_pelat')
    for s in (1, -1): putar((s * .151, .684, -.644), (s, 0, 0), [(-.010, .012), (-.006, .0275), (0, .0275), (.001, .0250), (.001, 1e-9)], (.62, .20, .035, .16, 0), 18, 'mata_kucing'); pipa([(s * .120, .684, -.640, .008), (s * .145, .684, -.644, .008)], RANGKA, 6, 'mata_kucing')
    kotak((0, .70, -.25), (.24, .10, .40), 0, HITAM, .02, 'rongga'); kotak((0, .63, -.32), (.22, .12, .22), 0, HITAM, .02, 'rongga'); kotak((0, .80, -.60), (.18, .10, .22), 0, HITAM, .02, 'rongga')

# ---------- seat ----------
def jok():
    at = garis([(-.758, .905), (-.750, .920), (-.735, .9255), (-.70, .926), (-.60, .915), (-.50, .901), (-.445, .888), (-.41, .868), (-.375, .838), (-.345, .818), (-.30, .803), (-.21, .793), (-.077, .790), (-.035, .784), (-.005, .770), (.022, .744), (.045, .710), (.065, .673), (.080, .646)]); bw = garis([(-.758, .905), (-.70, .900), (-.60, .884), (-.498, .860), (-.42, .816), (-.343, .757), (-.21, .698), (-.094, .652), (-.02, .643), (.080, .634)]); lb = garis([(-.758, .060), (-.750, .072), (-.70, .096), (-.60, .128), (-.498, .150), (-.42, .161), (-.343, .167), (-.21, .160), (-.094, .140), (-.035, .118), (.005, .100), (.045, .078), (.070, .062), (.080, .050)])
    zz = [-.758, -.750, -.735, -.70, -.65, -.60, -.55, -.50, -.470, -.445, -.425, -.41, -.393, -.375, -.36, -.345, -.32, -.28, -.21, -.15, -.10, -.06, -.035, -.012, .010, .030, .048, .062, .073, .080]; R = []
    prof = lambda z: (lambda t, b, w, h, d: [(0, t - d), (w * .32, t - d * .6), (w * .60, t - .001), (w * .78, t - .006 - .06 * h), (w * .90, t - .30 * h), (w * .97, t - .62 * h), (w, b + .012), (w * .985, b), (w * .5, b - .004)])(at(z), bw(z), lb(z), at(z) - bw(z), float(np.interp(z, [-.70, -.44, -.36, -.10, 0], [.001, .003, .007, .004, .001])))
    for z in zz: k = prof(z); R.append([(x, max(y, bw(z) - .004), z) for x, y in k] + [(-x, max(y, bw(z) - .004), z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok')
    Z = [-.44, -.40, -.36, -.30, -.22, -.14, -.07, -.02, .02, .05]; ts = lambda z, q: (float(np.interp(q, range(9), [p[0] for p in prof(z)])), float(np.interp(q, range(9), [p[1] for p in prof(z)])))
    for s in (1, -1): pipa([(s * (ts(z, 3.7)[0] + .0008), ts(z, 3.7)[1] + .0010, z, .0011) for z in Z], (.10, .10, .10, .7, 0), 3, 'jahitan')
    for z in (-.432, -.045): Q = [(x + .0006, y + .0006, z + .012 * (i / 5) ** 2 * (1 if z < -.2 else -2.5), .0014) for i, (x, y) in enumerate(prof(z)[:6])]; pipa([(-x, y, z_, r) for x, y, z_, r in Q[:0:-1]] + Q, KASAR, 3, 'jahitan')
    kotak((0, .640, -.02), (.10, .030, .12), 0, KASAR, .008, 'engsel_jok')

# ---------- engine, stands ----------
def mesin():
    kotak((0, .30, -.33), (.18, .20, .26), 0, COR, .02, 'karter'); kotak((0, .27, -.56), (.13, .13, .22), 0, COR, .015, 'karter'); pipa([(-.15, .405, -.29, .016), (.15, .405, -.29, .016)], RANGKA, 10, 'poros'); kotak((0, .40, -.24), (.14, .10, .16), 25, MESIN, .012, 'silinder')
    kotak((.105, .30, -.235), (.055, .10, .060), 0, COR, .008, 'karter'); [kotak((.128, .268 + .016 * i, -.232), (.014, .005, .058), 0, BAJA, .001, 'karter') for i in range(5)]
    # throttle body, hoses, cables above the case
    pipa([(-.055, .47, -.50, .026), (-.075, .485, -.45, .027), (-.075, .485, -.41, .023), (-.04, .47, -.33, .023)], KARET, 10, 'karburator'); lempeng(bulat([(-.40, .47), (-.30, .465), (-.26, .43), (-.30, .41), (-.40, .42)], .01), -.090, -.105, MESIN, .003, 'braket'); [putar((-.106, y, z), (-1, 0, 0), [(0, .010), (.006, .0095), (.006, .006), (.003, .0055), (.003, 1e-9)], BAJA, 8, 'baut') for y, z in ((.443, -.342), (.444, -.302))]
    selang([(-.13, .455, -.40), (-.145, .485, -.36), (-.14, .47, -.27), (-.13, .42, -.22), (-.14, .33, -.19), (-.13, .24, -.19)], .0095, KARET, 6); selang([(.10, .50, -.40), (.14, .50, -.34), (.15, .46, -.28), (.13, .40, -.23)], .008, KARET, 6); selang([(.06, .52, -.42), (.09, .53, -.35), (.12, .50, -.26)], .005, KARET, 5); lempeng(bulat([(-.50, .49), (-.36, .52), (-.30, .50), (-.33, .47), (-.48, .46)], .01), -.05, .05, KASAR, .004, 'braket')
    selang([(-.13, .235, -.185), (-.12, .205, -.175), (-.08, .20, -.17)], .012, KARET, 7); putar((-.128, .232, -.186), (0, -.6, .3), [(0, .0145), (.007, .0145)], BAJA, 10, 'klem')
    # centre stand folded up, side stand along the left side
    for s in (1, -1): pipa([(s * .075, .185, -.330, .012), (s * .100, .150, -.410, .011), (s * .112, .140, -.505, .010)], RANGKA, 7, 'standar'); kotak((s * .116, .137, -.515), (.044, .010, .034), 0, RANGKA, .002, 'standar')
    pipa([(-.100, .152, -.425, .009), (.100, .152, -.425, .009)], RANGKA, 7, 'standar'); pipa([(-.09, .188, -.325, .011), (.09, .188, -.325, .011)], RANGKA, 7, 'standar'); pipa([(.110, .150, -.440, .0075), (.160, .165, -.470, .0075), (.182, .185, -.540, .0075)], RANGKA, 7, 'standar'); pipa([(.120, .200, -.150, .011), (.142, .188, -.185, .010), (.152, .176, -.330, .009), (.160, .174, -.360, .008)], RANGKA, 7, 'standar_samping'); kotak((.158, .170, -.350), (.028, .009, .036), 0, RANGKA, .002, 'standar_samping'); lempeng(bulat([(-.185, .225), (-.120, .225), (-.115, .185), (-.150, .175), (-.190, .190)], .008), .100, .116, RANGKA, .003, 'braket')
    for x, a, b in ((.060, (.200, -.300), (.150, -.430)), (.132, (.198, -.165), (.182, -.290))): A, B = np.array([x, *a]), np.array([x, *b]); d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 40); pipa([(*(A + (B - A) * q + .007 * (u * np.cos(g) + v * np.sin(g))), .0017) for q, g in zip(t, t * 8 * 2 * np.pi)], BAJA, 3, 'per')
    # right: finned radiator behind a cover with slats
    k = X.KISI; o = (-.05, .32, -.33); V = [(-.150, .250, -.385), (-.150, .250, -.205), (-.150, .395, -.225), (-.150, .395, -.385)]; F = np.array([[0, 1, 2], [0, 2, 3]]); t = np.array(V)[F]; F = F if np.cross(t[0, 1] - t[0, 0], t[0, 2] - t[0, 0])[0] < 0 else F[:, ::-1]; p = _isi('radiator', V, F, (.40, .40, .41, .45, .7), [(k[0] + .01, k[3] - .01), (k[2] - .01, k[3] - .01), (k[2] - .01, k[1] + .01), (k[0] + .01, k[1] + .01)]); p['F'] = F
    R = dict(R1=(.172, .421, -.473), R2=(.186, .440, -.441), R3=(.150, .459, -.400), R4=(.171, .463, -.331), R5=(.176, .425, -.314), R6=(.180, .394, -.252), Rx=(.174, .335, -.200), R7=(.167, .277, -.190), R8=(.166, .220, -.214), Rh=(.168, .182, -.377), Rg=(.203, .192, -.405), Rf=(.226, .208, -.434), Re=(.222, .273, -.443), Rc=(.190, .358, -.420), o1=(.189, .386, -.352), o2=(.187, .390, -.300), o3=(.183, .374, -.247), o4=(.176, .272, -.206), o5=(.177, .238, -.222), o6=(.186, .250, -.320), o7=(.190, .268, -.376), o8=(.192, .345, -.385), y1=(.150, .455, -.41), y2=(.120, .46, -.33), y3=(.13, .40, -.23), y4=(.12, .28, -.18), y5=(.12, .19, -.24), y6=(.12, .165, -.37), i1=(.150, .386, -.352), i2=(.150, .390, -.300), i3=(.150, .374, -.247), i4=(.150, .272, -.206), i5=(.150, .238, -.222), i6=(.150, .250, -.320), i7=(.150, .268, -.376), i8=(.150, .345, -.385))
    lipat(cer(R), ['R1 R2 o1 o8 Rc', 'R2 R3 R4 R5 o2 o1', 'R5 R6 o3 o2', 'R6 Rx R7 o4 o3', 'R7 R8 o5 o4', 'R8 Rh Rg o6 o5', 'Rg Rf Re o7 o6', 'Re Rc o8 o7', 'R4 y2 y3 R6 R5', 'R6 y3 y4 R7 Rx', 'R7 y4 y5 R8', 'R8 y5 y6 Rh'] + [f'o{i} o{i % 8 + 1} i{i % 8 + 1} i{i}' for i in range(1, 9)], PLASTIK, o, sisi=(1,), b=.003, tebal=.003, lapis=False, nama='tutup_radiator')
    for i in range(5): y = .283 + .025 * i; balok([(-.187, y, -.390, .009, .0055), (-.190, y - .014, -.300, .009, .0055), (-.180, y - .036 + .004 * i, -.210 - .006 * i, .008, .0055)], PLASTIK, 'tutup_radiator', (1,))
    balok([(-.186, .385, -.362, .007, .008), (-.189, .262, -.352, .007, .008)], PLASTIK, 'tutup_radiator', (1,)); baut([(-.183, .428, -.415), (-.215, .232, -.425), (-.172, .245, -.202)], .008)

# ---------- left: air box over the belt case ----------
def kiri():
    o = (.10, .45, -.50); A = dict(A1=(.198, .411, -.278), A2=(.198, .464, -.334), A3=(.198, .514, -.435), A4=(.198, .541, -.577), A5=(.198, .531, -.625), A6=(.196, .490, -.676), A7=(.196, .452, -.704), A8=(.196, .392, -.664), A9=(.198, .380, -.560), Aa=(.198, .372, -.461), Ab=(.198, .378, -.333), c1=(.240, .423, -.318), c2=(.255, .500, -.437), c3=(.263, .513, -.551), c4=(.254, .500, -.612), c5=(.240, .452, -.672), c6=(.244, .406, -.645), c7=(.268, .408, -.560), c8=(.270, .414, -.480), c9=(.256, .392, -.390))
    lipat(A, ['A1 A2 c2 c1', 'A2 A3 c2', 'A3 A4 c3 c2', 'A4 A5 c4 c3', 'A5 A6 c5 c4', 'A6 A7 c5', 'A7 A8 c6 c5', 'A8 A9 c7 c6', 'A9 Aa c8 c7', 'Aa Ab c9 c8', 'Ab A1 c1 c9', 'c1 c2 c8 c9', 'c2 c3 c7 c8', 'c3 c4 c5 c6 c7'], ABU, o, sisi=(1,), b=.006, tebal=.004, lapis=False, nama='rumah_filter', lembut=60)
    F = [(-.270, .405), (-.330, .470), (-.432, .522), (-.577, .549), (-.630, .538), (-.684, .492), (-.713, .452), (-.670, .383), (-.461, .364), (-.325, .370)]; lempeng(bulat(F, .010), .085, .194, KASAR, .004, 'rumah_filter'); lempeng(bulat(F, .010), .192, .199, PLASTIK, .002, 'rumah_filter'); baut([(.1995, y, z) for z, y in ((-.335, .466), (-.437, .517), (-.576, .543), (-.680, .489), (-.706, .450))], .0075, RANGKA, .006); pipa([(*p, .0012) for p in ((.2565, .5015, -.4375), (.2708, .4145, -.4810), (.2578, .3915, -.462))], HITAM, 4, 'celah'); pipa([(-.02, .47, -.34, .024), (.05, .475, -.36, .024), (.12, .465, -.40, .024)], KARET, 10, 'karburator')
    # belt case with two round covers and the raised field between them
    B = [(-.251, .384), (-.300, .388), (-.420, .366), (-.541, .363), (-.594, .371), (-.654, .338), (-.712, .312), (-.722, .262), (-.690, .226), (-.640, .216), (-.560, .200), (-.470, .200), (-.440, .212), (-.330, .204), (-.281, .206), (-.235, .249), (-.208, .324)]; lempeng(bulat(B, .014), .080, .212, MESIN, .006, 'kotak_sabuk'); lempeng(bulat(X.ciut(np.array(B), .012), .010), .205, .222, MESIN, .005, 'kotak_sabuk', False)
    for c, r, x in (((.301, -.307), .066, .2515), ((.286, -.578), .063, .2445)): putar((.205, *c), (1, 0, 0), [(0, r), (x - .217, r * .985), (x - .211, r * .94), (x - .2095, r * .80), (x - .213, r * .78), (x - .213, r * .74), (x - .2085, r * .72), (x - .2085, 1e-9)], MESIN, 30, 'kotak_sabuk')
    Q = dict(a=(.232, .318, -.372), b=(.236, .326, -.448), c=(.238, .344, -.530), d=(.238, .262, -.515), e=(.233, .266, -.420), f=(.232, .285, -.372), a1=(.221, .326, -.368), b1=(.221, .336, -.444), c1=(.221, .353, -.530), d1=(.221, .252, -.515), e1=(.221, .256, -.418), f1=(.221, .278, -.366)); lipat(Q, ['a b c d e f', 'a1 b1 b a', 'b1 c1 c b', 'd1 e1 e d', 'e1 f1 f e', 'f1 a1 a f'], MESIN, (.15, .30, -.45), sisi=(1,), b=.004, tebal=.004, lapis=False, nama='kotak_sabuk'); lempeng(bulat([(-.620, .330), (-.690, .312), (-.710, .285), (-.690, .245), (-.630, .240)], .012), .200, .229, MESIN, .006, 'kotak_sabuk', False)
    baut([(.2285, .282, -.678), (.236, .285, -.508), (.223, .336, -.390), (.223, .262, -.390), (.222, .368, -.275), (.222, .232, -.262), (.222, .224, -.300)], .0085, RANGKA, .005)
    # silver gear case behind it, brake arm with rod and spring
    lempeng(bulat([(-.560, .345), (-.640, .372), (-.720, .345), (-.755, .290), (-.742, .225), (-.690, .195), (-.600, .195)], .024), .062, .130, COR, .008, 'girboks'); lempeng(bulat([(-.600, .392), (-.660, .392), (-.668, .340), (-.610, .335)], .012), .088, .122, COR, .005, 'girboks'); baut([(.131, y, z) for y, z in ((.352, -.690), (.300, -.744), (.232, -.735), (.205, -.680))], .0075, BAJA, .007); lempeng(bulat([(-.700, .262), (-.722, .258), (-.735, .195), (-.728, .178), (-.712, .180), (-.705, .200)], .006), .132, .142, COR, .002, 'tuas_rem'); pipa([(.137, .186, -.722, .0035), (.137, .190, -.590, .0035), (.120, .195, -.44, .0035)], BAJA, 5, 'tuas_rem'); A_, B_ = np.array([.137, .187, -.712]), np.array([.137, .190, -.630]); t = np.linspace(0, 1, 60); pipa([(*(A_ + (B_ - A_) * q + .0085 * np.array([np.cos(g), np.sin(g), 0])), .0016) for q, g in zip(t, t * 11 * 2 * np.pi)], BAJA, 3, 'per')

# ---------- exhaust on the right: closed silencer, folded shield with a slot ----------
def knalpot():
    H = (.024, .024, .025, .52, .1); P = kurva([(-.030, .235, -.215), (-.060, .188, -.215), (-.095, .176, -.265), (-.130, .180, -.340), (-.170, .203, -.405), (-.205, .243, -.455)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 9, 15], [.0165, .0175, .022])]), (.16, .15, .135, .42, .6), 10, 'pipa_knalpot'); pipa([(*P[-4], .0235), (*P[-3], .0255), (*P[-1], .0265)], RANGKA, 10, 'pipa_knalpot')
    A, B = np.array([-.214, .262, -.462]), np.array([-.222, .518, -.848]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1]); O = lambda t, w, h, tp=0, m=20: [A + d * (t + tp * b / h) + u * a + v * b for a, b in cincin(w, h, m, 2.7)]
    kulit([O(-.015, .024, .026), O(.02, .034, .040), O(.07, .046, .056), O(.15, .052, .066), O(l - .11, .055, .073), O(l - .070, .055, .074), O(l - .066, .0535, .072), O(l - .060, .055, .074), O(l - .015, .050, .066, -.020), O(l + .004, .044, .060, -.022), O(l + .010, .036, .052, -.022), O(l + .010, .004, .006, -.004)], H, 'knalpot')
    c = A + d * (l + .001) + v * .024; q = lambda r, t: [c + d * t + r * (u * np.cos(a) + v * np.sin(a)) for a in np.arange(14) * np.pi / 7]; kulit([q(.0165, -.012), q(.0165, .016), q(.0135, .0165), q(.0125, .006)], RANGKA, 'ujung_knalpot'); kulit([q(.0125, .003), q(.0125, .0065)], HITAM, 'ujung_knalpot')
    S = dict(E1=(.247, .592, -.882), E2=(.262, .586, -.830), E3=(.284, .574, -.800), E4=(.279, .535, -.728), E5=(.262, .449, -.588), E6=(.252, .392, -.500), E7=(.262, .334, -.440), E8=(.236, .283, -.415), E9=(.232, .238, -.478), Eh=(.286, .286, -.582), Eb=(.300, .322, -.688), Ec=(.304, .390, -.784), Ed=(.286, .505, -.880), r1=(.312, .512, -.812), r2=(.320, .455, -.708), r3=(.310, .368, -.566), r4=(.284, .318, -.462))
    lipat(cer(S), ['E1 E2 r1 Ed', 'E2 E3 r1', 'E3 E4 r2 r1', 'E4 E5 r3 r2', 'E5 E6 E7 r4 r3', 'E7 E8 r4', 'r1 r2 Ec Ed', 'r2 r3 Eb Ec', 'r3 r4 Eh Eb', 'r4 E8 E9 Eh'], H, (-.18, .38, -.62), sisi=(1,), b=.004, tebal=.004, nama='tameng')
    f = lambda D, k, m, h, b=.002: lipat(cer({a: np.array(q) + [h, 0, 0] for a, q in D.items()}), [k], m, (-.18, .40, -.64), sisi=(1,), b=b, tebal=.003, lapis=False, nama='tameng')
    f(dict(a=(.2765, .574, -.826), b=(.2935, .560, -.798), c=(.2985, .520, -.752), d=(.3085, .521, -.784), e=(.3005, .543, -.815)), 'a b c d e', HITAM, .0030); f(dict(a=(.3000, .492, -.690), b=(.2900, .420, -.566), c=(.2830, .378, -.500), d=(.2895, .345, -.482), e=(.3075, .380, -.562), f=(.3170, .455, -.690)), 'a b c d e f', KASAR, .0022, .003)
    for x, y, z in ((-.3205, .478, -.755), (-.3035, .345, -.522)): putar((x, y, z), (-1, 0, 0), [(-.002, .0085), (.003, .0072), (.003, 1e-9)], BAJA, 6, 'tameng')
    for y, z, r in ((.351, -.725, .012), (.272, -.605, .012), (.425, -.538, .012)): putar((-.196 if r and z < -.55 else -.222, y, z), (-1, 0, 0), [(0, r), (.007, r * .95), (.007, r * .55), (.003, r * .5), (.003, 1e-9)], BAJA, 8, 'tameng')
    for y, z in ((.351, -.725), (.272, -.605)): lempeng(bulat([(z - .020, y - .010), (z + .016, y - .016), (z + .045, y + .060), (z - .045, y + .075)], .010), -.182, -.196, RANGKA, .003, 'tameng')
    lempeng(bulat([(-.500, .400), (-.520, .435), (-.560, .440), (-.565, .410), (-.530, .380)], .010), -.195, -.216, MESIN, .003, 'tameng')

# ---------- rear: arm, shock absorbers, mudguard inside ----------
def belakang():
    lempeng(bulat([(-.760, .300), (-.740, .372), (-.700, .378), (-.640, .320), (-.560, .300), (-.470, .262), (-.440, .215), (-.470, .190), (-.560, .215), (-.620, .232), (-.700, .232), (-.750, .255)], .014), -.092, -.118, RANGKA, .006, 'lengan'); putar((-.118, *AB), (-1, 0, 0), [(0, .036), (.008, .034), (.009, .022), (.014, .021), (.014, .013), (.022, .012), (.022, .007), (.016, .006), (.016, 1e-9)], RANGKA, 14, 'as'); putar((-.132, *AB), (-1, 0, 0), [(0, .0125), (.010, .012), (.010, 1e-9)], BAJA, 6, 'as'); pipa([(-.12, *AB, .010), (.110, *AB, .010)], BAJA, 8, 'as')
    for y, z in ((.351, -.725), (.272, -.605)): pipa([(-.110, y, z, .013), (-.196, y, z, .013)], RANGKA, 10, 'tameng')
    for s in (1, -1):
        A, C = np.array([s * .131, .676, -.612]), np.array([s * .128, .360, -.668]); L = np.linalg.norm(C - A); d = (C - A) / L; f = lambda t, r: (*(A + d * t), r); pipa([f(0, .013), f(.020, .016), f(.022, .020), f(.080, .022), f(.082, .0275), f(.092, .0275), f(.093, .016), f(.200, .016), f(.201, .012), f(.268, .012), f(.269, .025), f(.279, .025), f(.281, .016), f(L, .012)], RANGKA, 12, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); v /= np.linalg.norm(v); t = np.linspace(0, 1, 90); g = 2 * np.pi * (11 * t - 2.5 * t * t); pipa([(*(A + d * (.094 + .172 * (.55 * a + .45 * a ** 1.4)) + .0255 * (u * np.cos(b) + v * np.sin(b))), .0042) for a, b in zip(t, g)], KILAP, 4, 'per'); kotak(C, (.026, .034, .034), 0, COR, .005, 'peredam'); kotak(A, (.034, .030, .030), 0, RANGKA, .005, 'peredam'); baut([(C[0] + s * .013, C[1], C[2]), (A[0] + s * .017, A[1], A[2])], .0085)
    sabuk(AB, 38, 112, 11, garis([(38, .300), (112, .296)]), garis([(38, .078), (90, .076), (112, .050)]), garis([(38, .04), (90, .05), (112, .02)]), KASAR, 'spatbor_dalam')
    for s in (1, -1): balok([(.082, .500, -.440, .006, .016), (.080, .535, -.52, .006, .012), (.078, .555, -.60, .006, .008)], KASAR, 'spatbor_dalam', (s,))

# ---------- the drawing on the panels: shards that grow longer towards the front; made for the game, no letters ----------
def coretan():
    def bilah(z0, y0, z1, y1, t, *a, m=.32): d = np.array([z1 - z0, y1 - y0]); n = np.array([-d[1], d[0]]) / np.hypot(*d); p = np.array([z0, y0]); tempel([p, p + d * m * .55 + n * t * .5, p + d * (1 - m * .5) + n * t * .5, p + d, p + d * (1 - m) - n * t * .5, p + d * m * .3 - n * t * .5], *a)
    for q in ((-.545, .806, -.330, .728, .017), (-.500, .757, -.268, .694, .013), (-.445, .718, -.215, .662, .009)): bilah(*q, ('ekor',))
    for q in ((.300, .607, .512, .682, .020), (.315, .573, .505, .637, .015), (.333, .541, .470, .589, .010)): bilah(*q, ('sayap_bawah',))
    bilah(-.410, .667, -.075, .519, .036, ('sapuan',), CAT); bilah(.104, .425, .268, .335, .021, ('sapuan',)); bilah(-.060, .500, .058, .438, .014, ('sapuan',)); bilah(-.310, .650, -.115, .586, .006, ('sapuan',))
    bilah(.300, .890, .505, .824, .011, ('sayap',))

# ---------- together: smoothing and wear as in tools/srgt.py ----------
KNALPOT = ('knalpot', 'ujung_knalpot', 'tameng', 'pipa_knalpot')
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    dekat = lambda m: np.abs(np.column_stack([L['C'][:, :3], L['RM']]) - np.array(m)).max(1) < 2e-3; L['cat'], L['aks'], L['pel'] = dekat(CAT), dekat(AKSEN), dekat(PELEK); L, im = G.aus(L)
    for k, m, t, b in (('cat', CAT, .55, satria.DASAR), ('aks', AKSEN, .55, satria.DASAR), ('pel', PELEK, .6, satria.DASAR)): q = L.pop(k); L['C'][q, :3] = (1 - t) * L['C'][q, :3] + t * np.array(m[:3]) / b; L['RM'][q] = (1 - t) * L['RM'][q] + t * np.array(m[3:])  # wheels and paint keep more of their colour than on the scooter of srgt.py
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_aerok', [L], im, size); print('p_aerok:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--miring' in sys.argv:  # smallest y / |x| per part
        for s in (1, -1): print('left' if s > 0 else 'right', sorted((round(float((p['V'][q][:, 1] / np.abs(p['V'][q][:, 0])).min()), 3), p['name']) for p in out if p['roda'] is None for q in [p['V'][:, 0] * s > .03] if q.any())[:6])
    if '--potong' in sys.argv:  # one point on each loose part of the silencer: the corner farthest from all other parts
        O = np.vstack([p['V'] for p in out if p['name'] not in KNALPOT]); print('potong:', [[*(round(float(v), 3) for v in q[np.argmax([((O - a) ** 2).sum(1).min() for a in q])]), -.36 if p['name'] == 'pipa_knalpot' else 0] for p in out if p['name'] in KNALPOT for q in [p['V'][p['V'][:, 2] < -.38]] if len(q)])

if __name__ == '__main__': bangun(); simpan()

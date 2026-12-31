# Builds the big boxer adventure bike R 1250 GS of 2019 (jalan-desa/assets/models/p_gs.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/gs.py  and then  python -P tools/cat_motor.py gs
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers
# (tools/srgt_donor.npz). All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and the
# folded panels (lipat) of tools/srgt.py. The corner points were solved from five photographs whose cameras were fitted together (axles at z = +-0.7625, a few pixels
# of error). The shaft is on the left, the silencer on the right. No maker's name, badge or lettering is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0, srgt as G0
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, cincin, garis, arahkan, cakram
from srgt import lipat, balok, RATA
_isi = X._isi

AD, AB = np.array([.325, .7625]), np.array([.318, -.7625])  # axles: y, z
CAT = (.80, .80, .78, .3, .22)  # the paint: white. Nothing else has this pair of roughness and metalness (aus() looks for it)
ARANG, AKSEN = (.040, .043, .048, .34, .3), (.60, .085, .012, .36, .05)  # our own two accents: graphite and a thin line of rust red
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = (.021, .021, .022, .48, 0), (.017, .017, .0175, .70, 0), (.012, .012, .013, .18, 0), (.016, .016, .017, .42, .2), (.026, .026, .028, .5, .4), (.012, .012, .012, .9, 0), (.030, .029, .029, .70, 0)
ALU, BAJA, KROM, HITAM, COR = (.38, .38, .39, .36, .8), (.27, .27, .28, .42, .75), (.60, .60, .62, .16, .9), (.004, .004, .004, .9, 0), (.30, .30, .305, .48, .6)
SAYAP, PIPA, TUTUP, INLAY = (.50, .485, .455, .40, .30), (.60, .60, .60, .40, .15), (.100, .110, .125, .32, .4), (.018, .018, .019, .55, .1)  # grey wing plates, light frame tubes, head covers and their dark inlay
EMAS, REM, STEN, KOLEKTOR = (.56, .30, .045, .28, .7), (.42, .30, .13, .38, .5), (.50, .49, .465, .32, .8), (.27, .25, .22, .34, .75)  # rims, calipers, silencer, exhaust pipes
MERAH, AMBER, BENING, KACA, PER = (.42, .008, .006, .14, 0), (.62, .20, .03, .2, 0), (.60, .62, .64, .10, .25), (.026, .027, .032, .08, 0), (.50, .49, .46, .5, .1)
RIM_AD, RIM_AB = .260, .2475  # outer edge of the rims: the wire spokes sit outside the tyre's bead
KUNING = (.50, .26, .02, .35, .4)
def baut(L, r, mat=(.27, .27, .28, .42, .75), h=.004): [putar((x, y, z), (np.sign(x), 0, 0), [(-.001, r), (h, r * .85), (h, 1e-9)], mat, 5, 'baut') for x, y, z in L]  # as in xsr.py with one corner less
def bilah(c, s, mat, nama):  # a small box with sharp edges, 12 triangles
    V = [[c[i] + s[i] / 2 * k for i, k in enumerate(q)] for q in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]; _isi(nama, V, [t for a, b, c_, d in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)) for t in ([a, b, c_], [a, c_, d])], mat)
def dua(P, x0, x1, mat, b=.003, nama='lempeng', dalam=True, sisi=(1, -1)): [lempeng(P, s * x0, s * x1, mat, b, nama, dalam) for s in sisi]
def cap(c, ax, P, mat, sg=16, nama='bubut', sisi=(1, -1)): [putar((s * c[0], c[1], c[2]), (s * ax[0], ax[1], ax[2]), P, mat, sg, nama) for s in sisi]
def pipa2(L, mat, sg=8, nama='pipa', sisi=(1, -1)): [pipa([(s * p[0], *p[1:]) for p in L], mat, sg, nama) for s in sisi]
def batang(a, b, r, mat, r1=None, sg=8, nama='pipa', sisi=(1, -1)): pipa2([(*a, r), (*b, r1 or r)], mat, sg, nama, sisi)

def bidang(baris, nu, nv, mat, dalam, nama, sisi=(1, -1)):  # a smooth skin through rows of points (all rows of one length), nu steps along a row and nv across
    from scipy.interpolate import PchipInterpolator as PI
    A = np.array(baris, float); v, u = np.arange(len(A)), np.arange(A.shape[1]); A = PI(u, A, axis=1)(np.linspace(0, u[-1], nu + 1)); A = PI(v, A, axis=0)(np.linspace(0, v[-1], nv + 1)); F = np.array([t for j in range(nv) for i in range(nu) for a in [j * (nu + 1) + i] for t in ([a, a + 1, a + nu + 1], [a + 1, a + nu + 2, a + nu + 1])]); V = A.reshape(-1, 3); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); F = F if (n * (T.mean(1) - np.array(dalam))).sum() > 0 else F[:, ::-1]
    for s in sisi: _isi(nama, V * [s, 1, 1], F if s > 0 else F[:, ::-1], mat)

# ---------- wheels: wire spokes that cross and end in the outer edge of the rim ----------
def roda(ax, R, RP, w, rw, nama, hub, sudut):
    y, z = ax; i0 = len(out); k = 40; H = R - RP; n = 10; BAN = X.BAN
    prof = [(-rw - .001, RP + .001), (-rw - .006, RP + .007)] + [(-w * a, RP + H * b) for a, b in ((1.0, .42), (.99, .62), (.93, .78))]; tap = [(a * w, RP + H * b) for a, b in ((-.93, .78), (-.74, .895), (-.4, .975), (0, 1), (.4, .975), (.74, .895), (.93, .78))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1); D = .042
    for s in (1, -1): arahkan(ling([(s * x, r) for x, r in ((rw + .000, RP + .002), (rw + .003, RP - .004), (rw - .001, RP - .012))], EMAS), y, z, 0); arahkan(ling([(s * x, r) for x, r in ((rw - .001, RP - .012), (rw - .008, RP - .024), (rw - .010, RP - D + .006), (rw - .016, RP - D - .004))], EMAS), y, z, -1)
    arahkan(ling([(-rw + .016, RP - D - .004), (-rw + .030, RP - D - .014), (rw - .030, RP - D - .014), (rw - .016, RP - D - .004)], EMAS), y, z, -1)
    N = 18; q = lambda x, a, r: np.array([x, y + r * np.sin(a), z + r * np.cos(a)])
    for s in (1, -1):
        for i in range(N):
            a = np.radians(sudut + 360 / N * (i + (.5 if s < 0 else 0))); e = 1 if i % 2 else -1; pipa([(*q(s * hub[0], a, hub[1]), .0021), (*q(s * (rw - .012), a + e * np.radians(24), RP - .030), .0021)], KROM, 3, 'jari')
    for p in out[i0:]: p['roda'] = ax
def piringan(ax, x, R, r, s, rc, nb, warna):  # a brake disc on a dark carrier
    cakram(ax, x, R, r, .0045, 32)
    for i in range(nb):
        a = i * 2 * np.pi / nb + .3; q = lambda r_, b: (ax[1] + r_ * np.cos(a + b), ax[0] + r_ * np.sin(a + b)); lempeng(np.array([q(rc * .8, -.30), q(r + .008, -.10), q(r + .008, .10), q(rc * .8, .30)]), x - s * .012, x + s * .001, warna, .002, 'dudukan')['roda'] = ax; c = q(r + .002, 0); putar((x, c[1], c[0]), (s, 0, 0), [(0, .0075), (.004, .0068), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax

def bangun():
    i0 = len(out); roda(AD, .325, RIM_AD, .058, .046, 'roda_depan', (.034, .088), 90); roda(AB, .318, RIM_AB, .082, .066, 'roda_belakang', (.050, .080), 84)
    putar((0, *AD), (1, 0, 0), [(-.052, 1e-9), (-.052, .034), (-.046, .040), (-.038, .092), (-.030, .092), (-.026, .046), (.026, .046), (.030, .092), (.038, .092), (.046, .040), (.052, .034), (.052, 1e-9)], RANGKA, 16, 'tromol')['roda'] = AD
    putar((0, *AB), (1, 0, 0), [(-.078, .026), (-.078, .036), (-.066, .056), (-.066, .076), (-.058, .078), (-.058, .097), (-.046, .097), (-.044, .070), (.030, .070), (.046, .084), (.056, .084), (.058, 1e-9)], RANGKA, 20, 'tromol')['roda'] = AB; putar((0, *AB), (-1, 0, 0), [(.078, .026), (.070, .025), (.070, 1e-9)], STEN, 16, 'tromol')['roda'] = AB
    for i in range(12): a = i * np.pi / 6; putar((-.058, AB[0] + .088 * np.sin(a), AB[1] + .088 * np.cos(a)), (-1, 0, 0), [(.007, .0052), (.007, 1e-9)], BAJA, 5, 'baut')['roda'] = AB
    for i in range(5): a = i * 2 * np.pi / 5 + .3; c = lambda r, b: (AB[1] + r * np.cos(a + b), AB[0] + r * np.sin(a + b)); lempeng(np.array([c(.030, -.35), c(.070, -.16), c(.070, .16), c(.030, .35)]), -.060, -.074, MESIN, .002, 'tromol')['roda'] = AB
    for s in (1, -1): piringan(AD, s * .066, .1525, .114, s, .06, 6, RANGKA)
    piringan(AB, .082, .138, .098, 1, .06, 5, RANGKA)
    for s in (1, -1): putar((s * .067, *AD), (s, 0, 0), [(0, .098), (.002, .098), (.002, .070), (-.004, .066)], RANGKA, 18, 'dudukan')['roda'] = AD
    depan(); kepala(); garpu(); kemudi(); tangki(); jok(); ekor(); rangka(); mesin(); i1 = len(out); knalpot()
    for p in out[i1:]: p['lepas'] = p['V'][:, 2].max() < -.25  # the silencer with all that hangs on it: left out for the racing exhaust of modif.js
    belakang()

# ---------- wing with the beak, grille piece, shroud, grey wing plates ----------
W = dict(W1=(.189, 1.063, .300), W2=(.226, 1.003, .415), W3=(.178, 1.068, .480), m1=(.143, 1.024, .665), W4=(.106, .972, .783), G1=(.235, 1.003, .529), C1=(.243, .976, .610), C2=(.213, .934, .745), W5=(.226, .922, .684), T1=(.042, .911, .826), Tc=(0, .906, .838), N3=(.177, .893, .815), N4=(.134, .912, .845), N5=(.042, .851, .930), Nc=(0, .866, .930), N1=(.058, .821, .966), N0=(0, .817, .982), N2=(.168, .866, .800), V5=(.214, .902, .665))
def depan():
    o = (0, .90, .50)
    t = lambda a, b, k: tuple(np.array(W[a]) + (np.array(W[b]) - np.array(W[a])) * k); W.update(p=t('W3', 'G1', .52), p2=t('W3', 'G1', .62), q=t('W1', 'W2', .52), q2=t('W1', 'W2', .60), r=t('m1', 'C1', .06))  # the graphite patch and the thin line are faces of their own
    lipat(W, [('W1 W3 p q', ARANG), ('q p p2 q2', AKSEN), 'q2 p2 G1 W2', ('W3 m1 p', ARANG), ('p m1 r p2', AKSEN), 'p2 r C1 G1', 'm1 W4 C2 C1 r', 'G1 C1 W5', 'C1 C2 W5', 'C2 N3 W5', 'W4 T1 N4 C2', 'C2 N4 N3', 'Tc T1 N5 Nc', 'T1 N4 N5'], CAT, o, utuh=True, nama='sayap')
    K = {k: W[k] for k in ('Nc', 'N5', 'N4', 'N3', 'N1', 'N0', 'N2', 'V5', 'W5')}; K.update(n4=(.120, .868, .880), u0=(0, .846, .850), u1=(.050, .850, .850), u2=(.120, .880, .775), v=(.110, .905, .60))
    lipat(K, ['Nc N5 N1 N0', 'N5 N4 n4 N1', 'N4 N3 N2 n4', 'n4 N2 u2', 'N3 W5 V5 N2', ('N0 N1 u1 u0', KASAR), ('N1 n4 u2 u1', KASAR), ('N2 V5 v u2', KASAR)], PLASTIK, o, utuh=True, nama='moncong')
    lipat(dict(Tc=(0, .902, .834), T1=(.042, .907, .822), W4=(.103, .968, .778), t1=(.085, .975, .748), t0=(0, .965, .745)), ['Tc T1 t1 t0', 'T1 W4 t1'], KASAR, (0, .80, .70), utuh=True, nama='palung')
    # black piece with the grille
    G = dict(W2=(.224, .999, .415), G1=(.232, .999, .529), W5=(.224, .918, .684), g3=(.262, .908, .620), g2=(.286, .930, .500), g1=(.284, .957, .315), w=(.246, .986, .345), k1=(.272, .962, .420), h1=(.246, .984, .515), h2=(.271, .938, .520), h3=(.254, .916, .618), h4=(.240, .932, .632), j1=(.226, .978, .520), j2=(.245, .938, .526), j3=(.232, .920, .610), j4=(.222, .932, .622))
    lipat(G, ['w k1 g1', 'w W2 G1 h1 k1', 'k1 h2 g2 g1', 'k1 h1 h2', 'G1 W5 h4 h1', 'W5 g3 h3 h4', 'g3 g2 h2 h3', ('h1 h4 j4 j1', KASAR), ('h4 h3 j3 j4', KASAR), ('h3 h2 j2 j3', KASAR), ('h2 h1 j1 j2', KASAR), ('j1 j4 j3 j2', HITAM)], KASAR, (.10, .93, .45), lapis=False, nama='kisi')
    for i in range(5): t = .1 + .19 * i; a, b, c, d = (np.array(G[q]) for q in ('j1', 'j4', 'j2', 'j3')); p, q = a + (b - a) * t + [.003, 0, 0], c + (d - c) * t + [.004, 0, 0]; pipa2([(*p, .0016), (*q, .0016)], PLASTIK, 3, 'kisi')
    for i in range(3): t = .22 + .28 * i; p, q = a + (c - a) * t + [.004, 0, 0], b + (d - b) * t + [.004, 0, 0]; pipa2([(*p, .0016), (*q, .0016)], PLASTIK, 3, 'kisi')
    cap((.272, .962, .447), (.9, .3, 0), [(0, .0085), (.004, .0075), (.0045, .004), (.002, 1e-9)], ALU, 8, 'baut')
    # shroud: a rim that runs round a raised plate, the housing of the cooler below
    S = dict(g3=(.262, .908, .620), g2=(.287, .931, .500), g1=(.286, .957, .315), p1=(.276, .951, .245), p2=(.262, .888, .172), p3=(.250, .823, .172), p4=(.246, .800, .205), r0=(.292, .906, .585), r1=(.304, .921, .500), r2=(.304, .935, .320), r3=(.297, .885, .232), r4=(.300, .800, .330), r5=(.312, .800, .440), q1=(.262, .770, .300), q2=(.266, .700, .400), q3=(.256, .640, .478), b1=(.205, .760, .285), b2=(.205, .640, .440), s8=(.208, .612, .505))
    lipat(S, ['g3 g2 r1 r0', 'g2 g1 r2 r1', 'g1 p1 r3 r2', 'p1 p2 r3', 'p2 p3 r4 r3', ('r0 r1 r2 r3 r4 r5', PLASTIK), 'p3 p4 q1 r4', 'r4 q1 q2 r5', 'r5 q2 q3', ('p4 b1 q1', KASAR), ('q1 b1 b2 q2', KASAR), ('q2 b2 s8 q3', KASAR)], KASAR, (.10, .85, .40), nama='selubung')
    baut([(s * .300, .882, .285) for s in (1, -1)], .0085, ALU); cap((.306, .884, .372), (1, .12, 0), [(0, .036), (.004, .035), (.0045, .031), (.002, .029), (.002, 1e-9)], PLASTIK, 16, 'tutup_bulat')
    T = dict(s1=(.262, .884, .645), s2=(.313, .888, .474), s3=(.319, .855, .468), s4=(.312, .828, .455), s5=(.334, .816, .402), s6=(.330, .806, .396), s7=(.318, .726, .440), s8b=(.267, .640, .480), s8=(.218, .608, .514), s9=(.260, .772, .545), k=(.301, .800, .505), k2=(.283, .715, .500), i1=(.225, .870, .620), i9=(.215, .765, .520), i8=(.185, .615, .498))
    lipat(T, ['s1 s2 s3 k', 's1 k s9', 's3 s4 k', 's4 s5 s6 s7 k', 'k s7 k2', 'k k2 s9', 's9 k2 s8', 'k2 s7 s8b s8', ('s1 s9 i9 i1', PLASTIK), ('s9 s8 i8 i9', PLASTIK)], SAYAP, (.12, .78, .42), nama='pelat_sayap')
    for y, z, x in ((.874, .517, .3105), (.790, .452, .3235)): cap((x, y, z), (1, .05, .12), [(-.002, .013), (.002, .0125), (.003, .0085), (.0005, .008), (.0005, 1e-9)], ALU, 12, 'baut')
    # coolers behind the wing plates, and what closes the front
    for s in (1, -1): kotak((s * .165, .745, .395), (.150, .200, .035), 24, (.10, .10, .105, .5, .5), .004, 'radiator')
    for s in (1, -1):
        c, a = np.array([s * .165, .745, .395]), np.radians(24); ey, ez = np.array([0, np.cos(a), np.sin(a)]), np.array([0, -np.sin(a), np.cos(a)]); q = [c + [s * x, 0, 0] + ey * y - ez * .0185 for x, y in ((-.068, -.092), (.068, -.092), (.068, .092), (-.068, .092))]; p = _isi('kisi_radiator', q, [[0, 1, 2], [0, 2, 3]], (.55, .55, .57, .5, .35), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); t = p['V'][p['F']]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); p['F'] = np.where((n[:, 2] > 0)[:, None], p['F'][:, ::-1], p['F'])
    kotak((0, .93, .52), (.34, .10, .34), -12, HITAM, .02, 'rongga'); kotak((0, .78, .40), (.20, .26, .14), 16, HITAM, .02, 'rongga')

# ---------- headlamp, its frame, brow and side covers, screen ----------
def kepala():
    L = [(-.085, 1.123), (-.045, 1.120), (-.015, 1.090), (.030, 1.089), (.085, 1.090), (.116, 1.080), (.122, 1.052), (.113, 1.026), (.080, 1.010), (.030, 1.016), (0, 1.011), (-.035, 1.000), (-.080, 1.002), (-.110, 1.024), (-.119, 1.060), (-.108, 1.102)]
    P = bulat(L, .010, 2); zl = lambda y, d=0: .700 + (y - 1.06) * -.02 + d; R = lambda k, d: [(p[0] * k, 1.058 + (p[1] - 1.058) * k, zl(p[1], d)) for p in P]
    kulit([R(1.02, -.10), R(1.12, -.055), R(1.13, -.004), R(1.10, .008), R(1.02, .009), R(1.00, .004)], KASAR, 'rumah_lampu'); kulit([R(1.005, .002), R(1.0, .0045)], (.10, .105, .115, .10, .3), 'lampu')
    def cincin_lampu(x, y, r, terang=BENING): putar((x, y, .700), (0, 0, 1), [(.002, r), (.0085, r * .97), (.0095, r * .86), (.007, r * .80)], terang, 16, 'lampu'); putar((x, y, .700), (0, 0, 1), [(.0075, r * .82), (.0062, r * .5), (.0060, 1e-9)], (.17, .175, .19, .10, .6), 16, 'lampu')
    cincin_lampu(-.062, 1.062, .043); cincin_lampu(.030, 1.051, .025); cincin_lampu(.083, 1.051, .023)
    muka = lambda Q, mt: lipat({f'p{i}': (*q, .7085) for i, q in enumerate(Q)}, [' '.join(f'p{i}' for i in range(len(Q)))], mt, (0, 1.05, .5), b=.001, tebal=.001, sisi=(1,), lapis=False, nama='lampu')
    muka([(-.115, 1.064), (-.012, 1.064), (-.012, 1.058), (-.115, 1.058)], KILAP); muka([(-.066, 1.100), (-.058, 1.100), (-.058, 1.024), (-.066, 1.024)], KILAP); muka([(-.098, 1.108), (-.050, 1.115), (-.048, 1.109), (-.096, 1.101)], (.80, .82, .84, .12, .05)); muka([(.020, 1.083), (.104, 1.080), (.108, 1.074), (.020, 1.077)], (.80, .82, .84, .12, .05)); muka([(-.030, 1.012), (.030, 1.023), (.100, 1.020), (.080, 1.0145), (.028, 1.0175), (-.030, 1.005)], BENING)
    # the frame round it: a black arm on each side from the head bearing over the top down to the wing
    balok([(.170, 1.060, .450, .012, .018), (.180, 1.130, .560, .012, .018), (.172, 1.140, .600, .013, .018), (.146, 1.080, .690, .013, .017), (.110, .985, .778, .012, .013), (.104, .968, .790, .010, .008)], PLASTIK, 'rangka_lampu'); baut([(s * .1925, 1.142, .577) for s in (1, -1)], .008, ALU); batang((.140, 1.075, .690), (.100, 1.050, .680), .010, PLASTIK)
    B = dict(b0=(0, 1.166, .700), b1=(.088, 1.162, .655), b2=(.118, 1.142, .640), c0=(0, 1.128, .718), c1=(.060, 1.128, .708), c2=(.116, 1.112, .680), d0=(0, 1.115, .690), d1=(.10, 1.10, .66), h=(.176, 1.146, .575), s5=(.204, 1.190, .567), v2=(.190, 1.212, .500), v1=(.220, 1.080, .480), v3=(.196, 1.066, .440), a1=(.120, 1.215, .520), w2=(.150, 1.160, .590))
    lipat(B, ['b0 b1 c1 c0', 'b1 b2 c2 c1', ('c0 c1 d1 d0', KASAR), ('c1 c2 d1', KASAR), 'b1 s5 w2 b2', 'w2 s5 h', 's5 v2 v1 h', 'v2 v3 v1', ('b1 a1 v2 s5', KASAR)], KASAR, (0, 1.10, .50), utuh=True, nama='alis'); baut([(s * .1105, 1.146, .652) for s in (1, -1)], .0065, ALU)
    lipat(dict(a=(.166, 1.128, .580), b=(.150, 1.085, .672), c=(.128, 1.010, .700), d=(.168, 1.050, .470)), ['a b c d'], KASAR, (0, 1.05, .55), b=.003, nama='alis')  # closes the hole between the lamp and the arm
    # screen: a dark foot and a thin rim in the model, the clear pane itself comes from KACA_ASLI in modif.js; two black strips lie on it
    bw = [(0, 1.150, .704), (.050, 1.150, .692), (.090, 1.156, .663), (.150, 1.174, .617), (.203, 1.196, .570), (.194, 1.250, .541), (.179, 1.303, .511)]; at = [(0, 1.452, .428), (.050, 1.449, .422), (.100, 1.440, .407), (.135, 1.428, .395), (.168, 1.392, .420), (.177, 1.350, .470), (.180, 1.304, .5095)]
    for L_ in (bw, at): pipa2([(*p, .0021) for p in L_], (.20, .21, .22, .15, 0), 3, 'bibir_kaca')
    kulit([[(x, y + dy, z + dz) for x, y, z in [*[(-a, b, c) for a, b, c in bw[4:0:-1]], *bw[:5]] for dy, dz in ((0, .003),)] + [(x, y + .020, z - .022) for x, y, z in [*[(-a, b, c) for a, b, c in bw[4:0:-1]], *bw[:5]]][::-1], [(x, y + .001, z - .001) for x, y, z in [*[(-a, b, c) for a, b, c in bw[4:0:-1]], *bw[:5]]] + [(x, y + .0205, z - .026) for x, y, z in [*[(-a, b, c) for a, b, c in bw[4:0:-1]], *bw[:5]]][::-1]], KACA, 'kaki_kaca')
    kc = lambda i, t: np.array(bw[i]) * (1 - t) + np.array(at[i]) * t + np.array([0, .7, .7]) * (.012 * 4 * t * (1 - t) * (1 - i / 6) + .004); w = lambda f, t: tuple(kc(int(f), t) * (1 - f % 1) + kc(int(f) + 1, t) * (f % 1))
    balok([(*w(1.75, .10), .009, .005), (*w(2.0, .32), .011, .007), (*w(2.45, .60), .008, .005)], PLASTIK, 'bilah_kaca')
    for s in (1, -1): balok([(.105, 1.150, .560, .010, .010), (.100, 1.225, .555, .008, .010), (.096, 1.285, .525, .008, .012)], RANGKA, 'tiang_kaca', (s,))
    pipa([(-.10, 1.232, .550, .006), (.10, 1.232, .550, .006)], RANGKA, 6, 'tiang_kaca')
    # indicators on short stems
    for s in (1, -1):
        pipa([(s * .150, 1.062, .600, .011), (s * .185, 1.064, .612, .009), (s * .205, 1.065, .618, .010)], KARET, 7, 'sein'); Q = lambda x, h, d, dz=0: [(s * x, 1.067 + h * np.sin(a), .624 + dz + d * np.cos(a)) for a in np.arange(6) * np.pi / 3]
        kulit([Q(.200, .010, .010), Q(.216, .015, .017), Q(.255, .014, .019), Q(.282, .008, .012), Q(.290, .003, .004)], KARET, 'sein'); kulit([Q(.212, .004, .005, .009), Q(.222, .0115, .010, .010), Q(.254, .0105, .011, .011), Q(.280, .005, .005, .008)], AMBER, 'sein')
    # colour screen of the dash, with a hood; behind it the arms
    n = np.array([0, .62, -.785]); n /= np.linalg.norm(n); o = np.array([0, 1.190, .425]); u, v = np.array([-1., 0, 0]), np.array([0, n[2] * -1, n[1]]); T = lambda a, b, h=0: o + u * a + v * b + n * h; Q = lambda k, h, r=.010: [T(a * k, b * k, h) for a, b in bulat([(-.092, -.058), (.092, -.058), (.092, .058), (-.092, .058)], r, 2)]
    kulit([Q(.80, -.034), Q(.98, -.022), Q(1.0, .002), Q(.985, .006), Q(.93, .006), Q(.925, .003)], PLASTIK, 'jam'); kulit([Q(.93, -.001), Q(.93, .0035)], (.008, .011, .017, .5, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, h=.0042: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); TERANG, REDUP = (.66, .72, .78, .5, 0), (.025, .036, .058, .6, 0)
    a = np.radians(np.linspace(-80, 60, 21)); A = [(r * 1.55 * np.sin(g) - .002, -.035 + r * np.cos(g)) for g in a for r in (.056, .066)]; f = lambda i: [[2 * i + q for q in t] for t in ((0, 1, 2), (1, 3, 2))]; gores(A, [t for i in range(9) for t in f(i)], TERANG, .0044); gores(A, [t for i in range(9, 17) for t in f(i)], (.16, .19, .23, .5, 0), .0044); gores(A, [t for i in range(17, 20) for t in f(i)], (.55, .03, .02, .5, 0), .0044)
    seg([(-.076, -.050, .076, -.040), (-.076, .042, .076, .049)], REDUP); D_ = lambda x: [(x - .006, .008, x + .006, .0105), (x + .004, -.012, x + .0065, .0105), (x - .0065, -.012, x - .004, .0105), (x - .006, -.0145, x + .006, -.012)]; seg(D_(-.010) + D_(.010) + [(.048, -.018, .062, -.0155), (.0595, -.018, .062, .004), (.048, -.008, .062, -.0055), (.048, .0015, .062, .004), (-.070, -.047, -.050, -.043), (.050, -.047, .070, -.043)], TERANG, .0044); seg([(-.010, -.047, .010, -.043)], (.75, .30, .03, .5, 0), .0044)
    kotak((0, 1.150, .470), (.10, .10, .05), 40, RANGKA, .008, 'jam'); pipa2([(.060, 1.17, .47, .007), (.13, 1.13, .55, .007)], RANGKA, 6)

# ---------- front end: slim fork tubes, one strut in the middle, brakes, mudguard ----------
def garpu():
    G = lambda y: .762 - .466 * (y - .325) - .012; L = lambda y, r, s=1, x=.112: (s * x, y, G(y), r)
    for s in (1, -1):
        pipa([L(1.085, .0205, s), L(.560, .0205, s)], (.022, .021, .021, .22, .6), 12, 'garpu'); pipa([L(.640, .024, s), L(.420, .025, s)], RANGKA, 12, 'garpu'); pipa([L(.432, .026, s), L(.428, .0285, s), L(.375, .0285, s), L(.345, .022, s)], PIPA, 12, 'kaki_garpu')
        kotak((s * .112, 1.066, G(1.066)), (.056, .040, .060), -25, ALU, .008, 'segitiga'); putar((s * .112, 1.085, G(1.085)), (0, .906, -.422), [(0, .021), (.010, .021), (.013, .016), (.013, 1e-9)], ALU, 14, 'garpu')
        # foot with the arm that holds the caliper: a triangle open in the middle
        kulit([[(s * (.112 + a * 1.0), AD[0] + r * np.sin(t), AD[1] + r * np.cos(t)) for t in np.arange(14) * 2 * np.pi / 14] for a, r in ((-.018, .024), (-.014, .028), (.016, .028), (.021, .024))], PIPA, 'kaki_garpu'); putar((s * .132, *AD), (s, 0, 0), [(0, .016), (.003, .015), (.003, .010), (-.004, .010), (-.004, 1e-9)], BAJA, 12, 'as'); lempeng(bulat([(.752, .352), (.785, .335), (.770, .300), (.725, .300), (.688, .375), (.712, .400)], .01), s * .096, s * .126, PIPA, .004, 'kaki_garpu')
        balok([(.106, .392, .706, .009, .011), (.104, .385, .660, .008, .008), (.103, .383, .625, .008, .010)], PIPA, 'kaki_garpu', (s,)); balok([(.106, .312, .752, .010, .012), (.104, .300, .690, .008, .008), (.103, .300, .632, .008, .010)], PIPA, 'kaki_garpu', (s,))
        P = bulat([(.655, .398), (.600, .410), (.568, .385), (.562, .325), (.580, .292), (.632, .290), (.648, .320)], .012); lempeng(P, s * .040, s * .062, REM, .004, 'kaliper'); lempeng(P, s * .070, s * .108, REM, .007, 'kaliper'); lempeng(bulat([(.638, .380), (.606, .388), (.588, .355), (.590, .318), (.628, .310)], .008), s * .107, s * .113, REM, .003, 'kaliper'); baut([(s * .108, .392, .588), (s * .108, .306, .592)], .008, BAJA, .005); kotak((s * .066, .350, .565), (.050, .070, .012), 0, REM, .003, 'kaliper')
        kotak((s * .134, .500, G(.500) + .002), (.010, .072, .030), -25, PLASTIK, .002, 'reflektor'); kotak((s * .140, .500, G(.500) + .002), (.004, .064, .024), -25, AMBER, .001, 'reflektor')
        # clamp of the lower bridge with two bolts, black blade in front of the tube
        kulit([[(s * (.112 + a * .034), y, G(.655) + b * .034 - (y - .655) * .466) for a, b in bulat([(-1, -1.1), (1, -1.1), (1.05, .4), (.4, 1), (-.4, 1), (-1.05, .4)], .25, 2)] for y in (.632, .636, .674, .678)], PIPA, 'jepit'); baut([(s * .148, y, G(.655) - .020 - (y - .655) * .4) for y in (.644, .666)], .0075, BAJA, .004)
        lipat(dict(a=(.122, .655, .655), b=(.118, .632, .708), c=(.112, .470, .776), d=(.110, .385, .786), e=(.120, .395, .752), f=(.134, .470, .712), g=(.138, .560, .672)), ['a b g', 'b c f g', 'c d e f'], PLASTIK, (.09, .52, .69), sisi=(s,), nama='bilah')
        selang([(s * .100, .640, .575), (s * .112, .560, .585), (s * .108, .470, .600), (s * .095, .410, .600)], .0042, KARET, 4, 2); selang([(s * .060, .720, .520), (s * .100, .690, .560), (s * .100, .640, .575)], .0042, KARET, 4, 2)
    # bridge between the tubes, ball joint, wishbone from the engine, spring strut
    kulit([[(x, y, .600 + dz * k) for y, dz in bulat([(.640, -.030), (.640, .026), (.672, .020), (.676, -.030)], .006, 2)] for x, k in ((-.10, .8), (-.05, 1.2), (.05, 1.2), (.10, .8))], PIPA, 'jembatan'); putar((0, .655, .575), (0, 1, 0), [(-.03, .020), (-.02, .026), (.03, .026), (.04, .018), (.04, 1e-9)], RANGKA, 14, 'jembatan')
    for s in (1, -1): balok([(.012, .650, .565, .020, .016), (.062, .632, .470, .018, .018), (.120, .605, .350, .020, .022)], (.13, .13, .135, .5, .5), 'lengan_ayun', (s,))
    kotak((0, .632, .470), (.13, .026, .05), 14, (.13, .13, .135, .5, .5), .006, 'lengan_ayun')
    A, B = np.array([0, .640, .500]), np.array([0, .950, .405]); d = (B - A) / np.linalg.norm(B - A); f = lambda t, r: (*(A + (B - A) * t), r); pipa([f(0, .012), f(.10, .012), f(.11, .026), f(.16, .026), f(.17, .015), f(1, .015)], RANGKA, 9, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 43); pipa([(*(A + (B - A) * (.16 + .74 * a) + .034 * (u * np.cos(b) + v * np.sin(b))), .0058) for a, b in zip(t, t * 7 * 2 * np.pi)], PER, 3, 'per')
    kotak((0, 1.040, .420), (.10, .10, .09), -25, RANGKA, .012, 'kepala'); pipa([(-.055, *AD, .012), (.055, *AD, .012)], BAJA, 8, 'as')
    # mudguard: a pointed blade over the wheel, a long flap behind it
    R = []; rr = garis([(66, .334), (75, .345), (92, .362), (113, .388), (125, .392), (140, .386), (172, .374)]); ww = garis([(66, .010), (69, .034), (76, .060), (90, .076), (110, .082), (140, .084), (165, .080), (172, .066)]); dd = garis([(66, .004), (76, .018), (92, .036), (115, .046), (140, .040), (172, .030)])
    for q in [66, 68, 71, 76, 83, 91, 100, 108, 116, 124, 134, 146, 158, 166, 172]:
        a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); t = np.array([-1, -.86, -.45, 0, .45, .86, 1]); h = np.array([1, .42, .10, 0, .10, .42, 1]); L_ = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, AD[0] + g * np.sin(a), AD[1] + g * np.cos(a)) for c, g in L_ + [(c * .96, g - .004) for c, g in reversed(L_)]])
    kulit(R, PLASTIK, 'spatbor'); baut([(s * .0845, .560, .460) for s in (1, -1)], .0065, BAJA)

# ---------- handlebar: donor parts, bar, clamps, hand protectors, mirrors ----------
def kemudi():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    for i, k in enumerate(d['k0']):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; f = f.reshape(-1, 3)
        if np.ptp(P, axis=0).max() < .009: continue
        _, a, w = np.unique(np.round(P / .0025).astype(int), axis=0, return_index=True, return_inverse=True); f = w.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; P, u = P[a], a; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079 + s * .100, P[:, 1] - .156 + .1525, P[:, 2] - (.060 if s > 0 else .068) + .022]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        pipa([(*p, r) for p, r in zip(kurva([(s * .462, 1.2015, .162), (s * .335, 1.199, .221), (s * .250, 1.195, .262), (s * .170, 1.172, .318), (s * .110, 1.150, .348), (s * .055, 1.146, .354), (0, 1.146, .354)], 3), np.linspace(.0112, .0150, 19))], RANGKA, 10, 'stang'); pipa([(s * .340, 1.199, .2185, .0168), (s * .444, 1.201, .1705, .0168)], KARET, 10, 'gagang'); putar((s * .446, 1.2012, .1695), (s, 0, -.46), [(0, .0165), (.022, .0165), (.026, .012), (.026, 1e-9)], ALU, 12, 'ujung_stang')
        # risers and clamp over the yoke
        lipat_ = lambda y0, y1, w: [[(s * .044 + a * w, y, .372 - (y - 1.08) * .30 + b * w * 1.15) for a, b in bulat([(-1, -1), (1, -1), (1, 1), (-1, 1)], .3, 2)] for y in (y0, y1)]; kulit(lipat_(1.070, 1.140, .018), ALU, 'jepit'); kotak((s * .044, 1.149, .353), (.036, .044, .050), -14, ALU, .006, 'jepit'); [putar((s * .044, 1.170, z), (0, 1, 0), [(0, .0065), (.004, .006), (.004, .0035), (.001, .0035), (.001, 1e-9)], BAJA, 8, 'baut') for z in (.334, .370)]
        # hand protector: shell in front of the levers, a bow back to the end of the bar
        lipat(dict(a=(.266, 1.214, .374), b=(.345, 1.250, .336), c=(.450, 1.196, .345), g=(.446, 1.140, .334), h=(.330, 1.135, .362), i=(.260, 1.158, .380), c2=(.482, 1.198, .262), f=(.476, 1.152, .262), d=(.4845, 1.219, .172), e=(.4845, 1.178, .172), d1=(.4845, 1.212, .148), e1=(.4845, 1.186, .148), m=(.352, 1.176, .386)), ['a b m i', 'b c m', 'c g h m', 'i m h', 'c c2 f g', 'c2 d e f', 'd d1 e1 e'], CAT, (.36, 1.18, .20), b=.004, tebal=.006, sisi=(s,), nama='pelindung', belakang=PLASTIK)
        putar((s * .4835, 1.199, .162), (s, 0, 0), [(-.012, .014), (.002, .014), (.004, .012), (.004, .007), (.001, .0065), (.001, 1e-9)], ALU, 14, 'baut'); batang((.268, 1.187, .374), (.236, 1.194, .268), .008, RANGKA, sisi=(s,)); baut([(s * .276, 1.186, .384)], .006, BAJA)
        # mirror: stem, a drop-shaped head that is wide on the outside
        pipa([(s * .262, 1.205, .256, .010), (s * .262, 1.236, .252, .010), (s * .262, 1.238, .252, .0075)], KARET, 9, 'spion'); selang([(s * .262, 1.234, .252), (s * .266, 1.275, .245), (s * .290, 1.305, .232), (s * .338, 1.332, .210)], .0055, RANGKA, 6, 3)
        c = np.array([s * .408, 1.366, .180]); n = np.array([-s * .20, .04, -1.]); n /= np.linalg.norm(n); e = np.array([s * .90, .43, 0]); e -= n * (e @ n); e /= np.linalg.norm(e); v = np.cross(n, e); v *= np.sign(v[1]); a = np.arange(20) * 2 * np.pi / 20
        O = lambda w, h, dn, geser=0: [c + e * (w * np.cos(t) + geser) + v * h * np.sin(t) * (1 + .32 * np.cos(t)) + n * dn for t in a]
        kulit([O(.030, .014, -.038, -.010), O(.064, .032, -.030, -.004), O(.080, .044, -.011), O(.084, .0465, .0), O(.082, .045, .004)], PLASTIK, 'spion'); kulit([O(.076, .040, .0), O(.0755, .0395, .0048)], (.5, .55, .6, .05, 1), 'cermin'); pipa([(s * .325, 1.325, .216, .0085), (s * .348, 1.338, .211, .0115), (s * .366, 1.347, .206, .0125)], PLASTIK, 8, 'spion')
        selang([(s * .215, 1.180, .300), (s * .140, 1.150, .400), (s * .070, 1.090, .440), (s * .040, .990, .400)], .0060, KARET, 4, 2); selang([(s * .235, 1.200, .310), (s * .150, 1.185, .390), (s * .090, 1.10, .450), (s * .05, .98, .430)], .0042, KARET, 4, 2)
    kulit([[(x, y, G_) for x, G_ in bulat([(-.135, .385), (-.05, .335), (.05, .335), (.135, .385), (.10, .425), (-.10, .425)], .015, 2)] for y in (1.050, 1.054, 1.072, 1.076)], ALU, 'segitiga'); putar((0, 1.075, .378), (0, 1, 0), [(0, .024), (.008, .024), (.011, .018), (.011, 1e-9)], RANGKA, 16, 'segitiga')

# ---------- tank with the side covers under it ----------
def tangki():
    o = (0, .93, .10)
    zt = [.302, .240, .175, .110, .045, -.026, -.100, -.172]; tengah = garis([(.312, 1.066), (.245, 1.108), (.140, 1.137), (.055, 1.146), (.020, 1.132), (-.022, 1.092), (-.092, 1.014), (-.186, .872)]); bx, by = garis([(.302, .092), (.175, .122), (.045, .134), (-.026, .108), (-.100, .092), (-.172, .080)]), garis([(.302, 1.069), (.24, 1.086), (.175, 1.095), (.11, 1.092), (.045, 1.070), (-.026, 1.030), (-.100, .945), (-.172, .864)])
    bidang([[(bx(z) * k, by(z) + (tengah(z) - by(z)) * (1 - k ** 2.2), z) for z in zt] for k in (0, .35, .7, 1)], 14, 5, ARANG, o, 'tangki')  # top strip
    bidang([[(bx(z) + d * .9, by(z) - d * .30, z) for z in zt] for d in (-.001, .0042)], 14, 1, AKSEN, o, 'aksen')  # the thin line between graphite and white
    B1 = [(bx(z) + .0042, by(z) - .0016, z) for z in zt]
    bidang([B1, [(.189, 1.060, .300), (.194, 1.058, .235), (.196, 1.052, .172), (.191, 1.040, .108), (.178, 1.022, .040), (.148, .990, -.030), (.120, .918, -.100), (.101, .852, -.165)], [(.223, 1.001, .410), (.227, 1.006, .250), (.223, .998, .176), (.215, .986, .110), (.202, .970, .045), (.174, .940, -.030), (.143, .884, -.098), (.119, .838, -.156)], [(.258, .957, .400), (.257, .945, .250), (.249, .930, .185), (.236, .918, .120), (.220, .905, .055), (.189, .880, -.030), (.153, .850, -.092), (.129, .824, -.147)], [(.246, .850, .260), (.246, .834, .215), (.241, .822, .176), (.233, .846, .125), (.214, .853, .060), (.181, .838, -.030), (.153, .824, -.088), (.133, .813, -.139)]], 14, 8, CAT, o, 'tangki')
    lipat(dict(p0=(0, 1.050, -.066), p1=(.050, 1.046, -.062), p2=(.066, .950, -.122), p3=(.060, .872, -.182), p4=(0, .876, -.196), p5=(0, .952, -.158)), ['p0 p1 p2 p5', 'p5 p2 p3 p4'], KASAR, (0, .95, 0), b=.005, tebal=.012, utuh=True, nama='bantalan')
    n = np.array([0, .97, .26]); n /= np.linalg.norm(n); putar((0, 1.128, .165), n, [(-.012, .044), (.006, .042), (.010, .037), (.010, .012), (.012, .010), (.012, 1e-9)], PLASTIK, 18, 'tutup_tangki'); putar((0, 1.128, .165), n, [(.0095, .036), (.0115, .034), (.0115, .016), (.0095, .014)], ALU, 18, 'tutup_tangki')
    lipat(dict(l1=(.240, .826, .176), l2=(.222, .864, .090), l3=(.176, .840, -.032), l4=(.130, .816, -.140), u1=(.243, .818, .184), u2=(.236, .762, .184), u3=(.196, .714, .056), u4=(.156, .737, -.006), u5=(.130, .767, -.166), m1=(.216, .794, .080), m2=(.160, .790, -.080), h1=(.226, .830, .140), h2=(.210, .838, .070)), ['l1 l2 h2 h1', 'h1 h2 m1', 'l1 h1 m1 u2', 'l2 l3 m1 h2', 'l3 l4 m2 m1', 'u2 m1 u3', 'm1 m2 u4 u3', 'm2 l4 u5 u4'], KASAR, (.05, .79, .05), lapis=False, nama='tutup_bawah')
    lipat(dict(a=(.2295, .7600, .150), b=(.2140, .7330, .088), c=(.2010, .7270, .058), d=(.2120, .7650, .098)), ['a b c d'], PLASTIK, (.05, .75, .05), b=.001, tebal=.002, lapis=False, nama='tutup_bawah'); kotak((0, .82, .02), (.24, .14, .40), 0, HITAM, .02, 'rongga')

# ---------- seats ----------
def jok():
    def badan(T, w, nama, tepi=.018):  # rings of half outlines over z
        T = np.array(T, float); R = []; f = [garis([tuple(q) for q in T[:, [0, i]]]) for i in range(1, T.shape[1])]
        for z in w:
            t, b, a, c = (g(z) for g in f); h = t - b; k = [(0, t), (a * .42, t - .002), (a * .74, t - .008), (a * .92, t - .026), (a, t - .30 * h - .018), (a * .5 + c * .5, b + .30 * h), (c, b + .003), (c * .5, b)]; R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
        kulit(R, JOK, nama); return f
    # z, top, underside, half width at the top edge, half width below
    badan([(-.140, .840, .815, .096, .100), (-.165, .858, .775, .104, .112), (-.200, .880, .757, .106, .118), (-.230, .889, .750, .108, .122), (-.270, .886, .746, .114, .128), (-.340, .881, .752, .132, .138), (-.420, .892, .776, .156, .150), (-.500, .910, .825, .168, .156), (-.545, .920, .868, .166, .152), (-.562, .915, .880, .150, .140)], [-.140, -.150, -.165, -.182, -.200, -.22, -.245, -.275, -.32, -.37, -.42, -.47, -.51, -.54, -.554, -.562], 'jok_depan')
    badan([(-.512, .932, .880, .090, .110), (-.535, .975, .874, .110, .136), (-.560, 1.012, .876, .118, .142), (-.590, 1.026, .884, .124, .144), (-.680, 1.028, .912, .130, .140), (-.780, 1.036, .942, .126, .132), (-.850, 1.044, .964, .112, .116), (-.885, 1.036, .980, .096, .096), (-.895, 1.020, .990, .080, .08)], [-.512, -.522, -.535, -.548, -.562, -.578, -.60, -.65, -.71, -.77, -.82, -.855, -.878, -.890, -.895], 'jok_belakang')

# ---------- tail: light rails with the case mounts, rack, lamp, plate carrier ----------
def ekor():
    A = dict(E1=(.150, .786, -.478), e2=(.154, .781, -.540), e3=(.162, .803, -.634), e4=(.163, .842, -.652), e5=(.150, .896, -.642), e6=(.142, .884, -.590), e7=(.136, .862, -.532), k=(.176, .826, -.560), k2=(.176, .842, -.630))
    lipat(A, ['E1 e2 k', 'e2 e3 k2 k', 'e3 e4 k2', 'e4 e5 k2', 'e5 e6 k k2', 'e6 e7 k', 'e7 E1 k'], SAYAP, (.05, .84, -.58), b=.003, tebal=.004, lapis=False, nama='rel'); cap((.170, .834, -.534), (1, 0, .3), [(-.010, .013), (.003, .0125), (.004, .009), (.002, .008), (.002, 1e-9)], ALU, 12, 'kunci', (1,)); lipat(dict(a=(.1725, .868, -.632), b=(.1705, .874, -.592), c=(.176, .854, -.588), d=(.1785, .850, -.626)), ['a b c d'], KILAP, (.05, .84, -.58), b=.001, tebal=.003, lapis=False, nama='rel')
    B = dict(a=(.163, .842, -.650), b=(.150, .879, -.778), c=(.104, .926, -.985), d=(.100, .974, -1.000), e=(.112, .988, -.962), f=(.130, .962, -.905), g=(.145, .938, -.817), h=(.154, .896, -.672), m1=(.162, .885, -.720), m2=(.156, .912, -.800), m3=(.118, .952, -.960))
    lipat(B, ['a b m1', 'a m1 h', 'b m2 m1', 'h m1 m2 g', 'b c m3 m2', 'c d e m3', 'm2 m3 e f g'], SAYAP, (.03, .92, -.82), b=.0025, tebal=.004, lapis=False, nama='rel')
    lipat(dict(a=(.150, .930, -.830), b=(.140, .962, -.905), c=(.128, .968, -.930), d=(.136, .930, -.925), e=(.152, .905, -.870), k=(.166, .925, -.875)), ['a b k', 'b c k', 'c d k', 'd e k', 'e a k'], SAYAP, (.08, .94, -.88), b=.002, nama='rel'); lipat(dict(a=(.1595, .940, -.852), b=(.1545, .950, -.892), c=(.1620, .934, -.890), d=(.1655, .928, -.862)), ['a b c d'], KILAP, (.05, .93, -.87), b=.001, tebal=.003, lapis=False, nama='rel')
    # underside of the tail, side covers below the seat
    lipat(dict(a=(.158, .842, -.655), b=(.144, .879, -.778), c=(.098, .926, -.985), d=(0, .905, -1.000), e=(0, .845, -.700), f=(.090, .850, -.690), g=(.080, .895, -.95)), ['a b f', 'b c g f', 'f g d e', 'g c d'], KASAR, (0, .97, -.80), utuh=True, nama='bawah_ekor')
    dua(bulat([(-.150, .800), (-.300, .758), (-.470, .690), (-.500, .705), (-.640, .800), (-.640, .850), (-.500, .850), (-.300, .800)], .01), .085, .112, KASAR, .004, 'samping_jok', False); kotak((0, .80, -.42), (.20, .10, .42), 8, HITAM, .02, 'rongga')
    # lamp: a wedge that narrows to the rear, clear at the sides, red behind
    ASAP = (.13, .085, .085, .12, .1); M = dict(a=(.096, .988, -.998), b=(.099, .922, -.992), c=(.062, .915, -1.040), d=(.050, .996, -1.088), d0=(0, .998, -1.096), c0=(0, .912, -1.048), a0=(0, .994, -1.00), m1=(.088, .972, -1.012), m2=(.090, .938, -1.008), m3=(.064, .934, -1.036), m4=(.058, .974, -1.062))
    lipat(M, [('a a0 d0 d', ASAP), ('a d m4 m1', ASAP), ('m1 m4 m3 m2', MERAH), ('a m1 m2 b', ASAP), ('b m2 m3 c', ASAP), ('d c m3 m4', MERAH), ('d d0 c0 c', MERAH), ('b c c0', PLASTIK)], BENING, (0, .95, -.95), b=.0015, utuh=True, nama='lampu_belakang')
    # rack: two arms that sweep back and up from the rails, a plate with openings behind the seat
    S = [(.166, .892, -.682, .010, .013), (.186, .930, -.697, .011, .013), (.198, .985, -.724, .011, .012), (.192, 1.016, -.760, .012, .010), (.160, 1.036, -.840, .013, .009), (.118, 1.046, -.935, .014, .009), (.096, 1.052, -1.000, .015, .009), (.070, 1.060, -1.056, .018, .009), (.030, 1.062, -1.072, .018, .008)]; balok(S, PLASTIK, 'behel'); pipa([(-.03, 1.062, -1.072, .009), (.03, 1.062, -1.072, .009)], PLASTIK, 6, 'behel')
    lipat(dict(a=(0, 1.056, -.900), b=(.066, 1.054, -.900), c=(.092, 1.056, -.960), d=(.078, 1.066, -1.030), e=(0, 1.068, -1.050), f=(0, 1.062, -.960), g=(.040, 1.061, -.950), h=(.040, 1.065, -1.005), i=(0, 1.066, -1.012)), ['a b g f', 'b c d h g', 'd e i h'], KASAR, (0, .95, -.96), utuh=True, b=.003, tebal=.008, nama='rak'); balok([(.066, 1.050, -.930, .014, .016), (.080, .985, -.905, .014, .022)], PLASTIK, 'rak'); balok([(.060, 1.052, -1.030, .012, .012), (.082, .990, -.975, .010, .016)], PLASTIK, 'rak'); kotak((0, .975, -.93), (.17, .05, .12), 14, KASAR, .01, 'rak')
    # plate carrier with the rear indicators
    lipat(dict(a=(.075, .905, -.975), b=(.060, .902, -1.035), c=(.070, .800, -1.085), d=(.060, .672, -1.139), a0=(0, .908, -.96), b0=(0, .905, -1.045), c0=(0, .805, -1.095), d0=(0, .670, -1.149), e=(.052, .840, -1.02), f=(0, .845, -1.01)), ['b0 b c c0', 'c0 c d d0', ('a b c e', KASAR), ('a0 a e f', KASAR), ('f e c d d0', KASAR)], PLASTIK, (0, .82, -1.045), utuh=True, b=.003, nama='gantungan')
    for s in (1, -1):
        pipa([(s * .055, .908, -.995, .010), (s * .095, .908, -1.006, .008), (s * .110, .908, -1.010, .010)], KARET, 7, 'sein'); Q = lambda x, h, d, dz=0: [(s * x, .908 + h * np.sin(a), -1.016 + dz + d * np.cos(a)) for a in np.arange(6) * np.pi / 3]; kulit([Q(.104, .009, .010), Q(.120, .0145, .016), Q(.158, .0135, .018), Q(.184, .008, .011), Q(.192, .003, .004)], KARET, 'sein'); kulit([Q(.116, .004, .004, -.008), Q(.126, .011, .010, -.009), Q(.156, .010, .011, -.010), Q(.182, .005, .005, -.007)], AMBER, 'sein')
    kotak((0, .872, -1.055), (.09, .018, .02), 0, PLASTIK, .003, 'lampu_plat'); kotak((0, .690, -1.146), (.080, .026, .012), 18, MERAH, .002, 'mata_kucing')

# ---------- frame ----------
F1, F2, F3, F4 = (.128, .730, -.234), (.150, .675, .059), (.176, .565, -.189), (.168, .463, -.161)
def rangka():
    for c, r in ((F1, .024), (F2, .022)): cap((c[0] - .02, *c[1:]), (1, 0, 0), [(0, r), (.034, r), (.036, r - .003), (.036, r - .006), (.020, r - .007), (.020, 1e-9)], PIPA, 12, 'simpul')
    batang(F2, F1, .0135, PIPA); batang(F2, (.158, .505, -.108), .0135, PIPA); batang((.128, .716, -.230), (.136, .640, -.212), .013, PIPA); batang((.136, .690, -.222), (.152, .500, -.180), .0165, RANGKA)
    batang((.156, .640, .025), (.172, .567, -.180), .010, PIPA, sisi=(1,)); cap((F3[0] - .014, *F3[1:]), (1, 0, 0), [(0, .018), (.028, .018), (.030, .012), (.012, .011), (.012, 1e-9)], PIPA, 10, 'simpul', (1,))
    P = bulat([(-.235, .640), (-.200, .640), (-.150, .560), (-.095, .500), (-.105, .425), (-.165, .405), (-.230, .390), (-.255, .440), (-.240, .500), (-.335, .575), (-.350, .560), (-.280, .490)], .012); dua(P, .105, .150, RANGKA, .008, 'pelat_ayun'); cap((.146, *F4[1:]), (1, 0, 0), [(-.01, .046), (.012, .046), (.018, .042), (.018, .030), (.015, .028), (.015, .016), (.018, .014), (.018, 1e-9)], KASAR, 16, 'tutup_poros')
    # rear frame: straight tubes from the pivot to the tail
    pipa2([(.150, .480, -.200, .0165), (.150, .575, -.318, .0165), (.150, .580, -.324, .0115), (.146, .690, -.492, .0115), (.134, .793, -.613, .0115), (.116, .868, -.710, .0115), (.090, .900, -.850, .0100), (.075, .915, -.960, .0095)], RANGKA, 9, 'rangka_belakang'); batang((.112, .728, -.285), (.146, .688, -.475), .0080, RANGKA)
    # lower tubes to the engine with their brackets
    pipa2([(.160, .445, -.120, .0180), (.166, .425, -.055, .0180)], RANGKA, 9, 'pipa_bawah'); pipa2([(.166, .427, -.060, .0145), (.168, .395, .045, .0145)], PIPA, 9, 'pipa_bawah'); dua(bulat([(.030, .418), (.075, .408), (.108, .392), (.100, .360), (.070, .352), (.030, .375)], .008), .140, .182, PIPA, .004, 'braket'); baut([(s * .182, y, z) for s in (1, -1) for y, z in ((.393, .052), (.380, .085))], .010, BAJA, .005)
    # covers in the frame triangle, brake fluid cup on the right
    dua(bulat([(-.200, .722), (.010, .690), (.022, .668), (-.080, .520), (-.130, .515), (-.185, .610)], .012), .080, .128, KASAR, .006, 'tutup_samping', False); dua(bulat([(-.165, .690), (-.060, .672), (-.110, .565), (-.150, .600)], .010), .126, .134, PLASTIK, .004, 'tutup_samping', False); baut([(s * .134, .688, -.176) for s in (1, -1)], .0065, ALU)
    putar((-.130, .560, -.235), (0, 1, 0), [(0, .0005), (0, .019), (.034, .020), (.035, .023), (.052, .023), (.054, 1e-9)], (.30, .28, .24, .35, 0), 12, 'minyak_rem'); kotak((-.115, .640, -.330), (.070, .125, .085), 0, KASAR, .012, 'kotak_peredam')
    # spring strut behind the engine
    A, B = np.array([-.045, .690, -.262]), np.array([-.045, .420, -.365]); d = (B - A) / np.linalg.norm(B - A); f = lambda t, r: (*(A + (B - A) * t), r); pipa([f(0, .016), f(.10, .016), f(.11, .030), f(.52, .030), f(.53, .014), f(1, .014)], KUNING, 10, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 36); pipa([(*(A + (B - A) * (.48 + .48 * a) + .043 * (u * np.cos(b) + v * np.sin(b))), .0068) for a, b in zip(t, t * 5 * 2 * np.pi)], PER, 3, 'per')
    # rider's foot rests: light hanger, toothed peg, pedals
    H = bulat([(-.190, .418), (-.120, .415), (-.060, .298), (-.120, .296), (-.230, .336), (-.245, .352)], .008); dua(H, .158, .170, PIPA, .003, 'pijakan'); dua(bulat([(-.150, .392), (-.128, .392), (-.100, .330), (-.130, .325)], .006), .169, .1712, HITAM, .0004, 'pijakan', False); cap((.170, .350, -.195), (1, 0, 0), [(0, .014), (.006, .013), (.006, 1e-9)], BAJA, 10, 'pijakan')
    for s in (1, -1):
        kotak((s * .188, .336, -.215), (.040, .026, .040), 0, PIPA, .004, 'pijakan'); balok([(.200, .338, -.218, .012, .009), (.300, .340, -.226, .012, .008)], ALU, 'pijakan', (s,)); kotak((s * .255, .345, -.224), (.095, .012, .052), 0, (.16, .16, .165, .5, .6), .003, 'pijakan')
        for i in range(5): x = .214 + .0205 * i; [kulit([[(s * (x + a * w), y, z + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.349, .0042), (.359, .0022))], ALU, 'pijakan') for z in (-.246, -.202)]
        dua(bulat([(-.255, .455), (-.215, .455), (-.205, .400), (-.225, .345), (-.262, .352)], .01), .150, .164, KASAR, .003, 'pelindung_tumit', sisi=(s,)); dua(bulat([(-.246, .432), (-.224, .430), (-.222, .400), (-.246, .395)], .006), .1635, .1650, HITAM, .0004, 'pelindung_tumit', False, (s,))
    pipa([(.176, .345, -.160, .008), (.186, .318, -.090, .006), (.192, .300, -.050, .006)], ALU, 6, 'tuas'); pipa([(.190, .302, -.052, .0085), (.235, .302, -.050, .0085)], KARET, 7, 'tuas'); batang((.182, .322, -.10), (.170, .372, .070), .0042, BAJA, sisi=(1,)); pipa([(-.176, .340, -.160, .008), (-.196, .300, -.085, .007), (-.200, .292, -.050, .007)], ALU, 6, 'tuas'); kotak((-.215, .296, -.045), (.050, .010, .034), 0, KARET, .002, 'tuas')
    # passenger's foot rests: an open cast triangle, the peg folded up
    p1, p2, p3, p4 = (.158, .665, -.502), (.160, .607, -.407), (.232, .641, -.563), (.232, .490, -.478)
    for s in (1, -1):
        for a, b, w0, w1 in ((p1, p4, .010, .012), (p2, p4, .010, .012), (p1, p3, .010, .009), (p3, p4, .009, .010)): balok([(*a, .007, w0), (*(np.array(a) * .5 + np.array(b) * .5), .006, w0 * .85), (*b, .007, w1)], PIPA, 'pijakan_belakang', (s,))
        kotak((s * .240, .482, -.478), (.034, .036, .032), 0, PIPA, .005, 'pijakan_belakang'); balok([(.258, .492, -.484, .012, .008), (.262, .530, -.520, .013, .009), (.262, .572, -.560, .012, .007)], KARET, 'pijakan_belakang', (s,))
    # centre stand folded up, side stand
    pipa2([(.075, .270, -.165, .014), (.092, .255, -.300, .013), (.110, .238, -.470, .012)], RANGKA, 8, 'standar'); dua(bulat([(-.460, .262), (-.500, .268), (-.525, .222), (-.500, .205), (-.480, .225)], .006), .092, .128, RANGKA, .003, 'standar'); pipa([(-.09, .258, -.28, .011), (.09, .258, -.28, .011)], RANGKA, 7, 'standar')
    pipa([(.120, .285, -.055, .013), (.140, .262, -.090, .012), (.150, .252, -.310, .010), (.152, .250, -.345, .010)], RANGKA, 8, 'standar'); kotak((.158, .247, -.352), (.030, .010, .050), 0, RANGKA, .002, 'standar')

# ---------- engine: a flat twin, one cylinder out on each side (the right one further back) ----------
TK = [(.350, .582), (.340, .625), (.318, .650), (.263, .664), (.212, .690), (.166, .686), (.120, .650), (.096, .600), (.092, .545), (.119, .508), (.165, .494), (.256, .496), (.318, .532)]  # outline of the left head cover (z, y)
def mesin():
    P = bulat([(.372, .600), (.385, .520), (.375, .360), (.330, .290), (.150, .262), (-.110, .272), (-.170, .340), (-.180, .560), (-.080, .640), (.250, .660), (.330, .650)], .02); lempeng(P, -.118, .118, MESIN, .012, 'karter')
    lempeng(bulat([(.385, .590), (.398, .520), (.392, .390), (.360, .320), (.330, .340), (.330, .600)], .02), -.112, .112, KASAR, .014, 'tutup_depan'); [bilah((0, .36 + .036 * i, .397 - abs(.52 - (.36 + .036 * i)) * .06), (.13, .008, .006), PLASTIK, 'tutup_depan') for i in range(6)]; [putar((s * .095, y, .392), (0, 0, 1), [(0, .007), (.007, .006), (.007, 1e-9)], BAJA, 6, 'baut') for s in (1, -1) for y in (.40, .48, .56)]
    kotak((0, .44, -.20), (.19, .20, .10), 0, MESIN, .015, 'girboks'); [bilah((s * .121, .50, .02 + .035 * i), (.010, .20, .007), MESIN, 'rusuk') for s in (1, -1) for i in range(6)]
    kotak((0, .70, .10), (.20, .10, .30), 0, HITAM, .02, 'rongga')
    zc, yc = .214, .592
    for s, dz in ((1, 0), (-1, -.050)):
        O = lambda k, x, dy=0, k2=None, r=.018: [(s * x, yc + (y - yc) * k + dy, zc + dz + (z - zc) * (k2 or k)) for z, y in bulat(TK, r, 2)]
        kulit([[(s * x, yc - .004 + r * np.sin(a) * .95, zc + dz + r * np.cos(a)) for a in np.arange(16) * np.pi / 8] for x, r in ((.10, .078), (.215, .078))], MESIN, 'silinder'); [kulit([O(k, x, r=0), O(k, x + .0060, r=0)], (.034, .034, .036, .45, .5), 'sirip') for x, k in [(.140 + .0160 * i, .80 + .010 * i) for i in range(6)]]  # barrel and fins
        kulit([O(.90, .230), O(.93, .234), O(.93, .254), O(.98, .257), O(1.0, .262), O(1.0, .290), O(.965, .318), O(.86, .343), O(.80, .349)], TUTUP, 'tutup_klep')
        # dark strap over the top and down the outside, with its own flat face; a dark plate at the foot
        def muka(L, h, m, nama='inlay'): Q = {f'p{i}': (x + h, y, z + dz) for i, (x, y, z) in enumerate(L)}; lipat(Q, [' '.join(Q)], m, (.20, yc, zc + dz), b=.002, tebal=.004, sisi=(s,), lapis=False, nama=nama)
        lipat({k: (x, y, z + dz) for k, (x, y, z) in dict(a=(.262, .698, .246), b=(.262, .700, .183), a2=(.328, .693, .240), b2=(.328, .695, .178), c=(.357, .664, .166), d=(.357, .661, .226), e=(.357, .619, .137), k=(.358, .628, .204), f=(.354, .597, .135), g=(.354, .566, .160), h=(.354, .545, .240), i=(.354, .555, .273), j=(.354, .574, .291), l=(.354, .584, .289)).items()}, ['a b b2 a2', 'a2 b2 c d', 'd c e k', 'k e f g h i j l'], INLAY, (.20, yc, zc + dz), b=.003, tebal=.006, sisi=(s,), nama='inlay')
        kulit([[(s * x, y + dy * 0, z + dz) for z, y in bulat([(.120, .512), (.165, .490), (.262, .490), (.310, .520), (.285, .535), (.170, .532)], .010, 2)] for x, dy in ((.264, 0), (.322, 0))], INLAY, 'tutup_klep'); putar((s * .268, .692, .190 + dz), (s * .3, 1, 0), [(0, .012), (.006, .011), (.006, 1e-9)], ALU, 8, 'baut'); putar((s * .318, .545, .112 + dz), (s, 0, -.5), [(-.02, .013), (.006, .013), (.010, .009), (.010, 1e-9)], ALU, 10, 'baut'); putar((s * .320, .632, .128 + dz), (s, .1, -.5), [(-.02, .016), (.008, .016), (.010, .012), (.006, .011), (.006, 1e-9)], KASAR, 12, 'baut')
        # intake: rubber pipe, clamp, throttle body, the cover plate above the head
        z0 = .205 + dz; pipa([(s * .185, .845, z0 + .01, .034), (s * .195, .790, z0 + .004, .034), (s * .205, .752, z0, .032)], KARET, 14, 'masuk'); putar((s * .206, .756, z0), (0, -1, 0), [(0, .0345), (.012, .0345)], ALU, 16, 'klem'); pipa([(s * .206, .745, z0, .029), (s * .212, .690, z0, .029)], MESIN, 14, 'masuk'); kotak((s * .226, .722, z0 + .040), (.034, .046, .030), 0, PLASTIK, .004, 'masuk'); kotak((s * .243, .722, z0 + .042), (.004, .024, .018), 0, BAJA, .001, 'masuk'); kotak((s * .215, .720, z0 - .040), (.040, .034, .030), 0, KASAR, .005, 'masuk')
        lipat(dict(a=(.190, .705, .285 + dz), b=(.262, .698, .262 + dz), c=(.268, .708, .150 + dz), d=(.180, .712, .110 + dz), e=(.200, .722, .200 + dz)), ['a b e', 'b c e', 'c d e', 'd a e'], KASAR, (.2, .60, .20), sisi=(s,), nama='masuk'); selang([(s * .232, .740, z0 + .03), (s * .200, .780, z0 - .05), (s * .160, .760, z0 - .12), (s * .120, .70, z0 - .15)], .0055, KARET, 4, 2); putar((s * .110, .690, .100), (s, 0, 0), [(0, .036), (.036, .036), (.040, .030), (.040, 1e-9)], KASAR, 16, 'masuk')
        # wire from the coil, oil line
        selang([(s * .300, .690, .150 + dz), (s * .250, .720, .115 + dz), (s * .190, .690, .085 + dz), (s * .140, .62, .07 + dz)], .0055, KARET, 4, 2); selang([(s * .118, .42, .33), (s * .15, .50, .345), (s * .165, .60, .36), (s * .16, .68, .37)], .010, KARET, 7)
    # guard plate below: light metal with a kinked front and slots
    A = dict(a=(0, .222, .250), b=(.105, .226, .250), c=(.118, .272, .365), c0=(0, .268, .392), d=(.112, .236, .040), d0=(0, .232, .040), e=(.128, .262, .240), f=(.130, .300, .350), g=(.128, .262, .050), h=(.100, .345, .398), h0=(0, .345, .412))
    lipat(A, ['d0 d b a', 'a b c c0', 'd g e b', 'b e f c', 'c0 c h h0', 'c f h'], STEN, (0, .34, .18), utuh=True, b=.003, nama='pelat_bawah'); [bilah((s * .108, .2300, .07 + .055 * i), (.020, .004, .032), HITAM, 'pelat_bawah') for s in (1, -1) for i in range(3)]
    dua(bulat([(.345, .400), (.385, .385), (.380, .300), (.340, .270), (.300, .290)], .01), .100, .116, PLASTIK, .004, 'pelat_bawah')

# ---------- exhaust: two pipes under the engine, one silencer high on the right ----------
def knalpot():
    for s, dz in ((1, 0), (-1, -.050)): L = kurva([(s * .205, .515, .250 + dz), (s * .210, .450, .285 + dz * .8), (s * .190, .375, .295 + dz * .6), (s * .150, .315, .260 + dz * .6), (s * .118, .288, .180), (s * .098, .280, .060), (s * .070, .278, -.060), (s * .02, .282, -.140)], 3); pipa([(*p, .0215) for p in L], KOLEKTOR, 9, 'pipa_knalpot'); putar(L[1], L[2] - L[0], [(0, .031), (.010, .031), (.012, .022)], BAJA, 12, 'klem')
    kulit([[(x, y, z) for x, y in cincin(w, h, 16, 2.8, y=yy)] for z, w, h, yy in ((-.100, .060, .030, .282), (-.125, .085, .040, .284), (-.220, .088, .042, .290), (-.250, .070, .036, .296))], (.17, .16, .15, .45, .6), 'kolektor')
    P = kurva([(-.050, .296, -.215), (-.110, .302, -.245), (-.160, .325, -.290), (-.183, .365, -.345)], 3); pipa(np.column_stack([P, np.linspace(.030, .032, len(P))]), KOLEKTOR, 9, 'pipa_knalpot')
    A, B = np.array([-.190, .440, -.560]), np.array([-.196, .745, -.900]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.array([-1., 0, 0]); u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); v *= np.sign(v[1])
    O = lambda t, k, gu=0, gv=0, K=((-.55, -1), (.45, -1), (1, -.52), (1, .40), (.52, 1), (-.52, 1), (-1, .5), (-1, -.5)), r=.010: [A + d * t + u * (p[0] * .070 * k + gu) + v * (p[1] * .087 * k + gv) for p in bulat([(a * .070, b * .087, r) for a, b in K], .01, 2) / [.070, .087]]
    kulit([O(-.045, .66), O(-.035, .74), O(.050, 1.0), O(.056, 1.0)], RANGKA, 'knalpot'); kulit([O(.050, .985), O(.052, 1.005), O(.300, 1.005), O(.302, .985)], STEN, 'knalpot'); kulit([O(.296, 1.0), O(.298, 1.03), O(.345, 1.03), O(.400, .93, 0, .006), O(.448, .72, 0, .012), O(.452, .60, 0, .012)], RANGKA, 'knalpot')  # dark foot, steel body, dark end cap
    q = A + d * .452 + v * .018 + u * .010; putar(q, d, [(-.006, .030), (.002, .030), (.003, .026), (-.030, .025), (-.030, 1e-9)], KASAR, 16, 'ujung_knalpot')
    for g, h in ((.55, .86), (-.02, .36)): kulit([[A + d * t + u * (.0705 * k + e) + v * (.087 * f) for f, e in ((g, 0), (g + .015, .003), (h - .015, .003), (h, 0))] for t, k in ((.066, 1.0), (.070, 1.0), (.284, 1.0), (.288, 1.0))], STEN, 'knalpot') if g < .5 else None  # a pressed band along the side
    # cone of polished steel from the pipe to the silencer
    K = np.array([-.186, .372, -.350]); m = A - K; m /= np.linalg.norm(m); L = np.linalg.norm(A - K); w = np.cross(m, u); C = lambda t, a, b, dy=0: [K + (A - K) * t + u * a * np.cos(g) + w * b * np.sin(g) for g in np.arange(18) * np.pi / 9]; kulit([C(-.10, .034, .034), C(.0, .040, .042), C(.30, .049, .056), C(.80, .051, .062), C(1.0, .049, .060)], STEN, 'pipa_knalpot'); kulit([C(.80, .053, .064), C(.84, .0535, .0645), C(.90, .0535, .0645), C(.94, .053, .064)], BAJA, 'klem')
    baut([tuple(K + (A - K) * .55 + u * .049 + w * f * .03) for f in (-1, 1)], .0065, BAJA)
    # flat cross plate over the body, the hanger with its round rubber
    f = lambda t, b, e=.0055: A + d * t + u * (.0705 + e) + v * b * .087
    for a, b, c in (((.085, .60), (.175, .10), .013), ((.255, -.45), (.170, .05), .012), ((.110, -.45), (.170, .05), .012)): p0, p1 = f(*a), f(*b); g = np.cross(p1 - p0, u); g /= np.linalg.norm(g); kulit([[p + g * c * i + u * j for i, j in ((-1, -.004), (-.8, .0025), (.8, .0025), (1, -.004))] for p in (p0, p1)], SAYAP, 'braket')
    balok([(.255, .600, -.590, .006, .016), (.232, .660, -.570, .007, .015), (.195, .700, -.540, .007, .013)], SAYAP, 'braket', (-1,)); putar((-.170, .690, -.540), (-1, 0, 0), [(0, .026), (.030, .028), (.034, .024), (.034, .016), (.030, .014), (.034, .010), (.034, 1e-9)], ALU, 14, 'gantungan_knalpot'); kotak((-.255, .610, -.640), (.012, .040, .050), 40, KASAR, .003, 'braket')

# ---------- rear: single arm with the shaft on the left, brake, inner and outer mudguard ----------
def belakang():
    R = []
    for x, y, z, a, h in ((.085, .455, -.170, .036, .052), (.100, .450, -.300, .043, .058), (.108, .405, -.420, .043, .060), (.114, .352, -.530, .041, .062), (.116, .312, -.620, .040, .064), (.116, .305, -.690, .040, .060)): R.append([(x + a * p, y + h * q, z) for p, q in cincin(1, 1, 14, 2.8)])
    kulit(R, RANGKA, 'lengan'); kulit([[(x + a * p, y + h * q, z + (.10 * h * q / .06)) for p, q in cincin(1, 1, 14, 2.4)] for x, y, z, a, h in ((.113, .368, -.500, .046, .060), (.114, .356, -.525, .048, .063), (.115, .340, -.565, .046, .062))], KARET, 'lengan')
    putar((.060, *AB), (1, 0, 0), [(0, .070), (.030, .082), (.085, .082), (.105, .072), (.112, .062), (.126, .060), (.132, .055), (.132, .040), (.126, .038), (.126, 1e-9)], RANGKA, 20, 'gardan'); putar((.185, *AB), (1, 0, 0), [(0, .044), (.006, .043), (.008, .038), (.003, .036), (.003, 1e-9)], KILAP, 16, 'gardan')
    lempeng(bulat([(-.560, .335), (-.545, .295), (-.570, .262), (-.620, .258), (-.720, .252), (-.720, .390), (-.640, .372)], .015), .080, .150, RANGKA, .010, 'gardan'); putar((.120, .296, -.586), (1, 0, 0), [(0, .034), (.060, .034), (.064, .030), (.064, .026), (.060, .024), (.060, 1e-9)], RANGKA, 14, 'poros'); putar((.180, .296, -.586), (1, 0, 0), [(0, .0335), (.0055, .032), (.0055, .027), (.003, .026)], ALU, 14, 'poros')
    # the open brace over the housing, and the rod above the arm
    dua(bulat([(-.612, .440), (-.665, .450), (-.752, .372), (-.700, .350), (-.690, .372), (-.650, .418), (-.628, .412), (-.640, .372), (-.618, .368), (-.600, .410)], .006), .112, .150, RANGKA, .005, 'gardan', sisi=(1,)); pipa([(.120, .500, -.250, .0095), (.128, .452, -.625, .0095)], BAJA, 8, 'batang_atas'); putar((.118, .452, -.632), (1, 0, 0), [(0, .017), (.026, .017), (.028, .010), (.028, 1e-9)], ALU, 12, 'batang_atas')
    P = bulat([(-.800, .400), (-.820, .462), (-.880, .470), (-.925, .430), (-.915, .385), (-.860, .372)], .014); lempeng(P, .050, .074, REM, .005, 'kaliper'); lempeng(P, .092, .120, REM, .008, 'kaliper'); putar((.119, .425, -.860), (1, 0, 0), [(0, .022), (.006, .020), (.006, 1e-9)], REM, 14, 'kaliper'); selang([(.105, .455, -.830), (.125, .480, -.740), (.125, .490, -.560), (.115, .480, -.360)], .0042, KARET, 4, 2)
    # arm of the outer mudguard, the mudguard in three scales
    balok([(.150, .345, -.800, .010, .024), (.158, .395, -.915, .010, .020), (.156, .440, -1.030, .010, .022), (.120, .455, -1.095, .016, .022)], RANGKA, 'lengan_spatbor', (1,)); balok([(.150, .270, -.815, .008, .014), (.156, .335, -.930, .008, .012), (.154, .405, -1.030, .008, .012)], RANGKA, 'lengan_spatbor', (1,)); baut([(.160, .350, -.800), (.158, .272, -.812)], .008, BAJA)
    def sabuk(q0, q1, n, rr, ww, dd, mat, nama):
        R = []
        for q in np.linspace(q0, q1, n): a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); t = np.array([-1, -.92, -.5, 0, .5, .92, 1]); h = np.array([1, .22, .03, 0, .03, .22, 1]); L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, AB[0] + g * np.sin(a), AB[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
        kulit(R, mat, nama)
    for q0, q1, r0 in ((127, 146, .366), (143, 162, .372), (158, 179, .378)): sabuk(q0, q1, 5, garis([(q0, r0 - .010), (q0 + 4, r0), (q1, r0 + .008)]), garis([(q0, .066), (q0 + 5, .094), (q1, .100)]), garis([(q0, .012), (q1, .030)]), PLASTIK, 'spatbor_belakang')
    sabuk(18, 84, 12, garis([(18, .338), (50, .334), (84, .340)]), garis([(18, .080), (30, .094), (74, .092), (84, .070)]), garis([(18, .02), (35, .055), (84, .03)]), KASAR, 'spatbor_dalam')

# ---------- wear: a touring bike that is ridden every day. Method of tools/srgt.py ----------
from satria import derau, landai, _campur, NP, DASAR, PETAK
SKALA, ZP, YP = 580, -.225, 1.262  # pixels per metre and upper left corner (z, y) of the chart of the paint
def aus(L):
    b = np.column_stack([L['C'][:, :3], L['RM']]); q = (np.abs(b - np.array(CAT)).max(1) < 2e-3) * 1
    t = np.repeat(q[L['F']].max(1), 3); _, i, j = np.unique(np.column_stack([L['F'].ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3); peta = t[i]
    P = L['V'][L['F']]; sb = np.repeat(np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1), 3); lebar = np.array([tuple(q) in RATA for q in np.round(L['V'] * 1e5).astype(int)])[L['F']].any(1); sb[~np.repeat(lebar, 3)] = 3; _, i, j = np.unique(np.column_stack([L['F'].ravel(), sb]), axis=0, return_index=True, return_inverse=True); peta = peta[L['F'].ravel()[i]]; sb = sb[i]; L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3)
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; UV0 = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W_ = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy()
    polos = np.abs(UV0 - X.PUTIH).max(1) < 1e-6; ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W_, K, M, s, t, c, k, m)
    n1, n2 = derau(V, .070), derau(V, .022); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.55, .20, y)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]; dada = np.random.default_rng(7).random(kep.max() + 1)[kep]
    cat, plastik, gelap, logam, pelek = ini(CAT), ini(PLASTIK, KASAR, INLAY), ini(MESIN, RANGKA, (.034, .034, .036, .45, .5), (.13, .13, .135, .5, .5)), ini(ALU, BAJA, COR, REM), ini(EMAS); tapak = ~polos & (UV0[:, 1] < .505); ban = ini(X.BAN); pipa_, sten, cahaya, tutup = ini(KOLEKTOR, (.17, .16, .15, .45, .6)), ini(STEN), ini(PIPA, SAYAP), ini(TUTUP)
    # black plastic greys where the sun reaches it, edges are rubbed paler; boots polish the heel plates and the head covers
    campur(plastik, landai(.40, .60, y) * landai(.3, .95, atas) * (.25 + .4 * n1), (.042, .042, .041), .66); campur(plastik, landai(.03, .25, -lek) * (.15 + .5 * n2), (.070, .069, .066), .5); campur(gelap, .20 + .3 * n1, (.028, .027, .026), .58); campur(tutup, landai(.03, .22, -lek) * (.3 + .5 * n2), (.20, .205, .21), .34); campur(tutup, landai(.62, .50, y) * kotor * .45, DEBU * .7, .8, .1)
    campur(cahaya, landai(.05, .30, -lek) * landai(.40, .7, n2) * .5, (.16, .155, .15), .5, .5); campur(cahaya & (y < .62), .16 * kotor, DEBU, .75, .1)
    jok_ = ini(JOK); q = np.exp(-((z + .33) / .10) ** 2 - (x / .11) ** 2) * landai(.2, .8, atas); q2 = np.exp(-((z + .70) / .09) ** 2 - (x / .10) ** 2) * landai(.2, .8, atas); campur(jok_, np.clip(.75 * q + .35 * q2, 0, 1), (.058, .056, .054), .42); campur(jok_, landai(.25, .02, atas) * .35 * n1, (.050, .045, .038), .8); campur(ini(KARET) & (np.abs(x) > .30) & (y > 1.15) & (z < .24), .45, (.040, .039, .038), .6)
    # pipes: straw, brown and blue where they leave the heads, the silencer keeps a warm tint at its front end
    h = np.clip((.50 - y) / .24, 0, 1); campur(pipa_, landai(1.0, .2, h) * (.55 + .4 * n2), (.24, .13, .055), .42, .6); campur(pipa_, np.exp(-((h - .55) / .16) ** 2) * (.35 + .5 * n1), (.085, .070, .11), .40, .6); campur(pipa_, landai(.33, .24, y) * .45 * kotor, DEBU, .8, .1); campur(sten & (z < -.3) & (z > -.60), landai(-.60, -.38, z) * .45 * n1 + .1, (.24, .17, .09), .42, .7); campur(sten, .10 + .12 * n1, (.24, .235, .225), .46, .6); campur(sten & (y < .35), .40 * kotor, DEBU, .8, .15)
    campur(logam, .25 + .35 * n1, (.16, .155, .145), .6, .5); campur(ini(BAJA) & (dada < .3) & (y < .6), .4 + .3 * n2, (.15, .062, .026), .85, .15)
    campur(ban & tapak, .75, (.060, .056, .050), .97); campur(ban & ~tapak, .30 * kotor, (.042, .038, .033)); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(pelek, np.where(z > 0, .15, .13) * kotor, (.10, .060, .028), .70, .15); campur(gelap & (z > .5) & (y < .40), landai(.40, .24, y) * .4 * kotor, (.095, .072, .050), .8, .1)
    td = bawah * kotor * (.10 + .24 * atas); td = np.where(cat, 0, td); td = np.where((z < -.95) & (y > .30) & (y < .70) & plastik, .26 * kotor * landai(.75, .3, y), td); td = np.where((z > .25) & (z < .50) & (y < .62) & (N[:, 2] > .3), .18 * kotor, td); campur((plastik | gelap | logam) & (rr > .23) | (plastik & (rr < .40)), td, DEBU, .85, 0)
    campur(ini(ARANG), landai(.10, .30, -lek) * landai(.50, .75, n2) * .5, (.11, .11, .115), .5)
    u, v = UV0.T; U = np.column_stack([u, v]); U[tapak, 1] = v[tapak] * .4; r_ = ~polos & ~tapak & (v < .87) & (u < .31); U[r_] = np.column_stack([u[r_] * .6 + .80, .642 + (v[r_] - .54) / .29 * .112]); c_ = ~polos & (v > .70) & (u > .6); U[c_, 1] = .212 + (v[c_] - .705) / .21 * .146
    U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, (PETAK['putih'][3] - 6) / NP]; kena = peta == 1; U[kena] = np.column_stack([(z[kena] - ZP) * SKALA + 4, (YP - y[kena]) * SKALA + PETAK['cat'][1] + 4]) / NP; assert (U[kena] > [0, PETAK['cat'][1] / NP]).all() and (U[kena] < [PETAK['cat'][2] / NP, PETAK['cat'][3] / NP]).all()
    umum = polos & (peta == 0) & (plastik | gelap | logam | pipa_ | jok_ | pelek | ini(KILAP, KARET, ARANG) | (ban & ~tapak)); x0, y0, x1, y1 = PETAK['umum']; P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(11); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        for t in range(4):
            q = urut[batas[i]:batas[i + 1]]; q = q[umum[q] & (sb[q] == t)]
            if len(q): Q = V[q]; k = t if t < 3 else besar[kep[q[0]]]; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena = kena | umum; W_[kena] /= DASAR; C = C.copy(); C[:, :3] = W_; print('wear: corners in the charts', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}, gambar()

def gambar():  # tread, disc, cooler and the tile of all plain parts as in tools/srgt.py; the chart of the paint is drawn anew
    lama = G0.gambar(); g = np.random.default_rng(1250); G = np.where((q := np.asarray(lama, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(h, w, L, lebar):
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; zz = ((np.arange(w) - 4) / SKALA + ZP)[None]; f = landai(.95, .82, yy) * (.10 + .05 * bising(h, w, 40) + .04 * bising(h, w, 12)); f = np.clip(f + .16 * np.clip(bising(h, w, 3) - 1.4 + 1.2 * f, 0, 1) * landai(1.0, .85, yy) + .20 * landai(.80, .97, zz) * np.clip(bising(h, w, 5) - .8, 0, 1), 0, .6)
    r = np.exp(.022 * bising(h, w, 30) + .014 * bising(h, w, 4)); titik = lambda z, y, sz, sy, k, l, a, sa, s: [((z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(.02, .92, .08, .05, 60, 26, .3, .5, -.42) + titik(.20, 1.0, .08, .04, 26, 22, .4, .4, -.36) + titik(.65, .96, .09, .03, 34, 18, .5, .3, -.40); T = titik(.88, .88, .05, .03, 60, 4, 0, 1.5, -.75) + titik(.72, .93, .08, .03, 26, 5, 0, 1.5, -.6) + titik(.40, 1.19, .05, .03, 14, 9, 0, 1.0, -.45)
    s = gores(h, w, S, .5) * .7 + gores(h, w, T, .9); G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.42, .50, .60])) + s[..., None], .25, 1.6); G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    L, im = aus(L); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_gs', [L], im, size); print('p_gs:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])  # the points of DUDUK.gs.potong in modif.js: one on each part of the silencer, the corner farthest from all other parts
    if '--miring' in sys.argv:  # what touches the road first when the bike leans
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f}', k, q)

if __name__ == '__main__': bangun(); simpan()

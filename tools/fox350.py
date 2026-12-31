# Builds the Polytron Fox 350, an electric scooter of 2025 and later (jalan-desa/assets/models/p_fox350.glb and .jpg) after the maker's own pictures. Needs nothing outside the repository.
#
#   python -P tools/fox350.py  and then  python -P tools/cat_motor.py fox350        (--daftar: the triangles per part, --miring: what touches the road first)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and tools/srgt.py. The corner points of the
# folded panels were solved from six studio photographs of the maker (right side, three of the front, two of the rear; the cameras fitted together with the outlines of
# both tyres, axles at z = +-0.6825, errors of 1 to 3 px, 0.6 px a millimetre). No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G
from srgt import balok, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, HITAM, MERAH, KACA, PUTIHL, RATA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram, arahkan
_isi = X._isi

AD, AB = np.array([.242, .6825]), np.array([.256, -.6825])  # axles: y, z
CAT, OREN = (.170, .167, .163, .36, .33), (.98, .115, .012, .36, .33)  # the paint: warm grey with orange. Nothing else has this pair of roughness and metalness
PELEK, POLES, OKABEL, ABUG, DRL, TABUNG, CERMIN = (.014, .014, .015, .34, .3), (.52, .52, .53, .28, .60), (.62, .17, .015, .55, 0), (.05, .05, .055, .16, .2), (.86, .90, .96, .12, 0), (.55, .55, .56, .18, .9), (.42, .43, .45, .14, .85)
G.AD, G.AB, G.CAT, G.HITAMCAT, G.PELEK, G.SKALA, G.ZP, G.YP = AD, AB, CAT, OREN, PELEK, 392, -1.02, 1.045  # the functions of srgt.py read these: wear and the chart of the paint (pixels per metre, its upper left corner)
_lipat = G.lipat
def lipat(P, L, *a, lembut=38, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curved skin (see tools/xmax.py)
    lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T = np.array([np.array(v, float) * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
V3 = lambda *p: np.array(p, float)

def bangun():
    roda(AD, .242, .182, .055, .038, 'roda_depan', 90); roda(AB, .256, .186, .066, .050, 'roda_belakang', 0)
    for ax, xx, R, r in ((AD, -.066, .108, .078), (AB, -.093, .104, .070)): cakram(ax, xx, R, r, .0045, 40)
    for i in range(5):
        a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (AD[1] + r_ * np.cos(a + b), AD[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(.084, -.16), q(.084, .16), q(.026, .5)]), -.032, -.0625, RANGKA, .002, 'dudukan')['roda'] = AD; c = q(.076, 0); putar((-.066, c[1], c[0]), (-1, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = AD
    depan(); lampu(); garpu(); kaca(); jam(); stang(); perisai(); lantai(); badan(); ekor(); jok(); lengan()

# ---------- wheels: at the front five forked spokes, at the rear the drum of the hub motor with its ribs and twelve bolts ----------
def roda(ax, R, RP, w, rw, nama, sudut):
    y, z = ax; i0 = len(out); k = 44; H = R - RP; n = 14; BAN = X.BAN; blk = nama == 'roda_belakang'
    prof = [(-rw, RP + .001), (-rw - .005, RP + .007)] + [(-w * a, RP + H * b) for a, b in ((1.02, .42), (1, .66), (.93, .80))]; tap = [(a * w, RP + H * b) for a, b in ((-.93, .80), (-.74, .90), (-.4, .975), (0, 1), (.4, .975), (.74, .90), (.93, .80))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    pel = [(-rw - .0005, RP - .012), (-rw + .010, RP - .019), (-rw + .016, RP - .023), (0, RP - .032), (rw - .016, RP - .023), (rw - .010, RP - .019), (rw + .0005, RP - .012)]; arahkan(ling(pel, PELEK), y, z, -1)
    for s in (1, -1): arahkan(ling([(s * rw, RP + .002), (s * (rw + .001), RP - .004), (s * (rw - .001), RP - .012)], PELEK), y, z, 0)
    ti = lambda a, r, x=0.: np.array([x, y + r * np.sin(a), z + r * np.cos(a)]); r1 = RP - .017; g = np.radians
    def bilah(e0, e1, b0, c0, b1, c1):  # a spoke with an upright section
        d = e1 - e0; q = np.cross(d / np.linalg.norm(d), [1., 0, 0]); q /= np.linalg.norm(q); kulit([[m_ + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .8), (.35, 1), (-.35, 1), (-1, .8), (-1, -.4), (-.5, -1), (.5, -1), (1, -.4))] for m_, b, c in ((e0, b0, c0), (e1, b1, c1))], PELEK, nama)
    if blk:
        for s in (1, -1):
            putar((0, y, z), (s, 0, 0), [(.020, RP - .024), (.030, .150), (.044, .143), (.062, .139), (.070, .134), (.072, .126), (.066, .118), (.066, .070), (.078, .062), (.080, .040), (.080, 1e-9)], RANGKA, 40, nama)
            for i in range(12):
                a = g(30 * i + (3 if s < 0 else 11)); putar(ti(a, .128, s * .0705), (s, 0, 0), [(0, .0048), (.004, .0042), (.004, 1e-9)], ALU, 6, nama); b = a + g(15); e = lambda r_, w_, x_: ti(b + w_ / r_, r_, s * x_)
                kulit([[e(r_, -h_, .058), e(r_, h_, .058), e(r_, h_ * .7, x_), e(r_, -h_ * .7, x_)] for r_, h_, x_ in ((.078, .0065, .075), (.114, .0070, .0755), (.150, .0060, .058))], PELEK, nama)
    else:
        putar((-.040, y, z), (1, 0, 0), [(0, 1e-9), (0, .026), (.006, .031), (.018, .033), (.056, .033), (.068, .028), (.074, .021), (.074, 1e-9)], PELEK, 14, nama)
        for i in range(5):
            a = g(sudut + 72 * i); m_ = ti(a, .080, .010); bilah(ti(a, .026, .006), m_, .011, .018, .013, .016)
            for s in (1, -1): bilah(ti(a + s * g(5), .072, .010), ti(a + s * g(17), r1, .014), .0062, .0155, .0046, .0130)
    for p in out[i0:]: p['roda'] = ax

# ---------- front: painted wings with a crease down the middle, black nose, chin, turn signals ----------
W = dict(E=(.230, .987, .277), W7=(.154, 1.003, .504), W8=(.107, .837, .675), L9=(.178, .878, .579), Lm=(.150, .790, .636), Lz=(.109, .721, .667), K1=(.219, .928, .469), K2=(.199, .651, .674), K3=(.148, .663, .697), S1=(.169, .617, .656), S2=(.212, .620, .631), S3=(.212, .570, .582), S4=(.173, .544, .593), P5=(.194, .446, .506), P4b=(.228, .493, .517), P4=(.245, .502, .408), P3=(.250, .613, .482), P2=(.252, .800, .369), P2b=(.249, .768, .358),
    M1=(.236, .765, .511), m1=(.232, .916, .362), m2=(.234, .858, .431), m3=(.235, .813, .479), ml=(.244, .787, .431), m0=(.236, .772, .499))
N = dict(n1=(.100, 1.000, .535), n2=(.052, .806, .722), N0=(0, .782, .740), nc=(0, .955, .640), na=(0, .872, .698), nb=(.050, .880, .690), nd=(.075, .955, .610))
def depan():
    o = (0, .80, .30)
    lipat(W, ['E W7 K1', 'E K1 m2 m1', 'W7 W8 L9', 'W7 L9 K1', 'K1 L9 Lm K2', 'Lm Lz K3 K2', 'K1 K2 M1 m3 m2', 'M1 K2 P3', 'M1 P3 P2b ml m0', 'ml P2b P2', 'K3 K2 S2 S1', 'K2 P3 S3 S2', 'P3 P4 P4b S3', 'S4 S3 P4b P5'], CAT, o, nama='sayap', lembut=30)
    # rim of the hole towards the rider and the lip along the rear edge, turned inwards
    d = lambda k, x=-.022, z=.0: tuple(V3(*W[k]) + [x, 0, z]); I = dict(E=W['E'], m1=W['m1'], m2=W['m2'], m3=W['m3'], M1=W['M1'], m0=W['m0'], ml=W['ml'], P2=W['P2'], P2b=W['P2b'], P3=W['P3'], P4=W['P4'], a=d('E'), b=d('m1'), c=d('m2'), e=d('m3'), f=d('M1', -.03), g=d('m0', -.03), h=d('ml', -.03), i=d('P2', -.03), j=d('P2b', -.014), k=d('P3', -.014, -.004), l=d('P4', -.012))
    lipat(I, ['E m1 b a', 'm1 m2 c b', 'm2 m3 e c', 'm3 M1 f e', 'M1 m0 g f', 'm0 ml h g', 'ml P2 i h'], HITAM, (.30, .84, .40), b=.001, tebal=.002, lapis=False, nama='mulut'); lipat(I, ['P2 P2b j i', 'P2b P3 k j', 'P3 P4 l k'], CAT, (.1, .7, .6), b=.001, tebal=.003, nama='sayap')
    # black nose: side strips up to the wing, a gloss bonnet with two deep slots beside the raised middle
    lipat({**{k: W[k] for k in ('W7', 'W8')}, **N}, ['W7 W8 n2 nb nd n1', ('nd nb na nc', KILAP), ('nb n2 N0 na', KILAP)], PLASTIK, (0, .80, .35), utuh=True, b=.0025, lembut=30, nama='moncong')
    T = lambda u, v, h=0: (V3(*N['nc']) * (1 - v * 2) + V3(*N['na']) * v * 2 if v < .5 else V3(*N['na']) * (2 - v * 2) + V3(*N['N0']) * (v * 2 - 1)) + V3(u, 0, 0) + V3(0, .35, .93) * h - V3(0, 0, .16 + .16 * v) * abs(u)
    lipat(dict(a=T(.021, .30, .003), b=T(.042, .30, .003), e=T(.040, .5, .004), c=T(.036, .86, .004), d=T(.022, .92, .004), g=T(.021, .5, .004)), ['a b e g', 'g e c d'], HITAM, o, b=.001, tebal=.002, lapis=False, nama='celah'); lipat(dict(a=T(0, .30, .010), b=T(.014, .30, .008), g=T(0, .5, .010), h=T(.015, .5, .009), c=T(.018, .93, .007), d=T(0, .97, .007), e=T(.020, .30, .001), i=T(.021, .5, .001), f=T(.022, .93, .001)), ['a b h g', 'g h c d', ('b e i h', PLASTIK), ('h i f c', PLASTIK)], KILAP, o, utuh=True, b=.0015, tebal=.002, lapis=False, nama='moncong')
    for s in (1, -1): pipa([(*(T(s * .031, .32, .006)), .0024), (*(T(s * .031, .5, .007)), .0024), (*(T(s * .029, .86, .006)), .0022)], PLASTIK, 5, 'celah')
    # chin: gloss lip under the lamps, a sloping visor below, dark hollow behind
    C = dict(L0=(0, .714, .706), Lz=W['Lz'], K3=W['K3'], C0=(0, .690, .760), Ca=(.045, .690, .752), C1=(.123, .667, .702), b0=(0, .672, .757), ba=(.045, .672, .748), b1=(.120, .650, .698), d0=(0, .628, .690), da=(.055, .622, .682), d1=(.128, .600, .640), S1=(.166, .617, .654), v0=(0, .600, .560), v1=(.140, .575, .560), S4=(.170, .544, .591))
    lipat(C, ['L0 Lz C1 Ca C0', 'Lz K3 C1', 'C0 Ca ba b0', 'Ca C1 b1 ba', ('b0 ba da d0', PLASTIK), ('ba b1 d1 da', PLASTIK), ('K3 S1 d1 b1 C1', PLASTIK), ('d0 da d1 v1 v0', HITAM), ('S1 S4 v1 d1', HITAM)], KILAP, (0, .74, .40), utuh=True, b=.002, lembut=16, nama='dagu')
    # turn signals: a dark frame, two clear bars
    q = lambda u, v, h=0: (V3(*W['S1']) * (1 - u) + V3(*W['S2']) * u) * (1 - v) + (V3(*W['S4']) * (1 - u) + V3(*W['S3']) * u) * v + V3(.45, .1, .88) * h
    lipat(dict(a=q(-.06, -.03), b=q(1, 0), c=q(1, 1), d=q(-.04, 1.02)), ['a b c d'], KILAP, o, b=.004, tebal=.012, nama='sein')
    for u0, u1 in ((.10, .46), (.56, .90)): lipat(dict(a=q(u0, .10, .002), b=q(u1, .10, .002), c=q(u1, .88, .002), d=q(u0, .88, .002)), ['a b c d'], (.74, .75, .76, .14, .05), o, b=.0015, tebal=.004, lapis=False, nama='sein')
    [putar(V3(s * .206, .470, .512), (s * .7, -.2, .7), [(-.002, .0075), (.002, .007), (.002, .004), (.0005, .0035), (.0005, 1e-9)], HITAM, 8, 'baut') for s in (1, -1)]
    # inside of the front: dark walls, stem, horn
    D = dict(v0=(0, .610, .555), v1=(.140, .580, .560), S4=(.168, .546, .588), P5=(.188, .448, .503), w1=(.150, .440, .445), w0=(0, .450, .418), x1=(.140, .180, .400), x0=(0, .176, .375), y1=(.182, .372, .456), y2=(.146, .176, .427)); lipat(D, ['v0 v1 w1 w0', 'v1 S4 P5 w1', 'w0 w1 x1 x0', 'P5 y1 w1', 'y1 y2 x1 w1'], KASAR, (0, .40, .20), utuh=True, lembut=30, nama='dinding_depan')
    kotak((0, .80, .52), (.20, .26, .14), 0, HITAM, .03, 'rongga'); kotak((0, .66, .47), (.30, .16, .10), 0, HITAM, .02, 'rongga')
    putar((-.105, .405, .470), (-.3, 0, 1), [(-.02, .030), (.010, .030), (.016, .026), (.016, .018), (.010, .016), (.010, .008), (.018, .007), (.018, 1e-9)], KILAP, 16, 'klakson')

def lampu():  # one smoked bowl over the whole width; a white C on each side, chromed reflectors behind it
    o = (0, .80, .30); L = {k: V3(*W[k]) for k in ('L9', 'W8', 'Lz', 'Lm')}; L.update(n2=V3(*N['n2']), N0=V3(*N['N0']), L0=V3(0, .714, .706), L1=V3(.048, .713, .702)); n = V3(.42, .10, .90); n /= np.linalg.norm(n)
    D1, D2, D3, D4 = V3(.147, .857, .586), V3(.027, .768, .715), V3(.045, .721, .700), V3(.111, .732, .656); i = lambda P, k, h: P + (V3(.105, .777, .658) - P) * k + n * h
    B = {**L, 'a': i(D1, .10, .001), 'b': i(D2, .10, .001), 'c': i(D3, .10, .001), 'd': i(D4, .10, .001)}; lipat(B, ['W8 n2 b a L9', ('n2 N0 L0 L1 c b', ABUG), 'L1 Lz d c', 'L9 a d Lz Lm'], ABUG, o, utuh=True, b=.0015, tebal=.006, lembut=20, nama='lampu')
    I = dict(a=i(D1, .20, .0015), b=i(D2, .20, .0015), c=i(D3, .20, .0015), d=i(D4, .20, .0015)); Q = dict(a=i(D1, .36, -.026), b=i(D2, .40, -.030), c=i(D3, .40, -.030), d=i(D4, .40, -.026)); P = {**{k + '1': v for k, v in I.items()}, **{k + '2': v for k, v in Q.items()}}
    lipat(P, ['a1 b1 b2 a2', 'b1 c1 c2 b2', 'c1 d1 d2 c2', 'd1 a1 a2 d2'], (.09, .092, .098, .16, .6), (.1, 1.5, .6), b=.0008, tebal=.002, lapis=False, nama='lampu', lembut=0); lipat(Q, ['a b c d'], (.36, .365, .38, .2, .35), o, b=.0005, tebal=.002, lapis=False, nama='lampu')
    A = {k: i(p, .08, .0035) for k, p in dict(a=D1, b=D2, c=D3, d=D4).items()}; E = {k: i(p, .21, .0035) for k, p in dict(a=D1, b=D2, c=D3, d=D4).items()}; J = {**{k + '1': v for k, v in A.items()}, **{k + '2': v for k, v in E.items()}}; lipat(J, ['a1 b1 b2 a2', 'b1 c1 c2 b2', 'c1 d1 d2 c2'], DRL, o, b=.0008, tebal=.005, lapis=False, nama='lampu')
    q = lambda u, v, h=0: (Q['a'] * (1 - u) + Q['b'] * u) * (1 - v) + (Q['d'] * (1 - u) + Q['c'] * u) * v + n * h
    for u0, u1, v0, v1, h in ((.28, .50, .16, .84, .013), (.53, .80, .10, .90, .018)):  # two folded reflectors: four chromed faces round a lens
        m = q((u0 + u1) / 2, (v0 + v1) / 2, .002); R = dict(a=q(u0, v0, h), b=q(u1, v0, h), c=q(u1, v1, h), d=q(u0, v1, h), m=m); lipat(R, ['a b m', 'b c m', 'c d m', 'd a m'], CERMIN, m - n * .05, b=.0004, tebal=.001, lapis=False, nama='lampu', lembut=0)
        for s in (1, -1): c = m * [s, 1, 1]; k = n * [s, 1, 1]; putar(c + k * .001, k, [(0, .0070), (.004, .0062), (.006, .0035), (.006, 1e-9)], DRL, 8, 'lampu')
    lipat(dict(a=q(.05, .15, .010), b=q(.26, .20, .010), c=q(.24, .75, .010), d=q(.10, .55, .010)), ['a b c d'], (.40, .20, .05, .2, .5), o, b=.001, tebal=.003, lapis=False, nama='lampu')

# ---------- telescopic fork, its black shields, mudguard, caliper ----------
def garpu():
    Z = lambda y: .660 + (.250 - y) * .47; L = lambda y, r, s: (s * .092, y, Z(y), r)
    for s in (1, -1):
        pipa([L(.60, .0155, s), L(.42, .0155, s)], (.16, .16, .165, .16, .8), 12, 'garpu'); pipa([L(.440, .0235, s), L(.432, .0250, s), L(.418, .0250, s), L(.410, .0225, s), L(.300, .0205, s), L(.225, .0190, s)], RANGKA, 12, 'kaki_garpu'); lempeng(bulat([(.650, .270), (.700, .262), (.704, .228), (.672, .216), (.645, .235)], .010), s * .076, s * .108, RANGKA, .004, 'kaki_garpu'); putar((s * .106, *AD), (s, 0, 0), [(0, .0145), (.004, .014), (.004, .0095), (.013, .0085), (.013, 1e-9)], BAJA, 6, 'as')
        K = dict(a=(.118, .445, .629), b=(.110, .440, .704), c=(.112, .335, .710), d=(.110, .287, .690), e=(.114, .285, .671), f=(.120, .369, .645), g=(.119, .417, .612), h=(.080, .442, .712), i=(.080, .335, .718), j=(.085, .290, .694)); lipat(K, ['a b c f g', 'f c d e', 'b h i c', 'c i j d'], RANGKA, (.04, .38, .66), b=.003, tebal=.005, sisi=(s,), nama='tutup_garpu')
        for y_, z in ((.422, .646), (.382, .674)): putar((s * .1175, y_, z), (s, 0, 0), [(-.001, .0125), (.0025, .0120), (.0025, .0085)], HITAM, 12, 'baut'); putar((s * .1175, y_, z), (s, 0, 0), [(-.001, .0080), (.004, .0072), (.004, .004), (.001, .0035), (.001, 1e-9)], KILAP, 8, 'baut')
    y = .560; kulit([[(x, y + e, Z(y) - .5 * e + z) for x, z in bulat([(-.122, .024), (-.122, -.026), (-.05, -.050), (.05, -.050), (.122, -.026), (.122, .024), (.06, .010), (-.06, .010)], .014)] for e in (-.016, .016)], RANGKA, 'segitiga'); pipa([(0, .53, .505, .026), (0, 1.00, .275, .026)], RANGKA, 12, 'kepala'); pipa([(-.09, *AD, .009), (.09, *AD, .009)], BAJA, 8, 'as'); putar((.034, *AD), (1, 0, 0), [(0, .018), (.030, .018), (.032, .014), (.042, .013)], RANGKA, 14, 'as')
    for s in (1, -1): [putar((s * x, y_, z), (0, .1, 1), [(0, .0085), (.007, .008), (.007, .004), (.004, .0035), (.004, 1e-9)], ALU, 6, 'baut') for x, y_, z in ((.062, .575, .560), (.062, .605, .552))]
    P = bulat([(.560, .315), (.602, .330), (.628, .290), (.622, .222), (.588, .190), (.560, .228)], .012); lempeng(P, -.050, -.092, RANGKA, .006, 'kaliper'); lempeng(bulat([(.600, .335), (.640, .330), (.672, .270), (.655, .222), (.615, .240)], .010), -.076, -.088, MESIN, .003, 'kaliper'); [putar((-.092, y_, z), (-1, 0, 0), [(0, .016), (.006, .015), (.008, .011), (.008, 1e-9)], MESIN, 12, 'kaliper') for y_, z in ((.282, .596), (.240, .592))]; baut([(-.088, .318, .624), (-.088, .275, .647)], .0085, ALU)
    selang([(-.092, .305, .578), (-.100, .345, .562), (-.098, .400, .532), (-.090, .47, .505), (-.07, .56, .47)], .0052, KARET, 5); lempeng(bulat([(.505, .408), (.540, .412), (.575, .372), (.565, .358), (.535, .385), (.505, .388)], .006), -.090, -.098, ALU, .002, 'kaliper')
    # mudguard: a pointed blade with a ridge, two shoulders and sides that run down to the shields
    M = dict(t0=(0, .424, .886), t1=(.024, .424, .872), a0=(0, .476, .812), a1=(.034, .468, .806), a2=(.062, .434, .800), b0=(0, .512, .735), b1=(.044, .502, .738), b2=(.078, .470, .735), b3=(.082, .436, .728), c0=(0, .527, .655), c1=(.046, .518, .655), c2=(.082, .486, .650), c3=(.086, .448, .645), d0=(0, .535, .590), d1=(.044, .527, .588), d2=(.078, .500, .572), d3=(.082, .466, .586))
    lipat(M, ['t0 t1 a1 a0', 't1 a2 a1', 'a0 a1 b1 b0', 'a1 a2 b2 b1', 'a2 b3 b2', 'b0 b1 c1 c0', 'b1 b2 c2 c1', 'b2 b3 c3 c2', 'c0 c1 d1 d0', 'c1 c2 d2 d1', 'c2 c3 d3 d2'], PLASTIK, (0, .34, .68), utuh=True, b=.0025, tebal=.005, lembut=26, nama='spatbor')
    for s in (1, -1): kotak((s * .090, .440, .668), (.024, .022, .060), 0, PLASTIK, .003, 'spatbor')

# ---------- screen (the pane itself is KACA_ASLI in modif.js), hood, display ----------
ATAS = [(0, 1.250, .470), (.050, 1.247, .468), (.095, 1.236, .465), (.124, 1.223, .463), (.140, 1.197, .469), (.155, 1.171, .477), (.169, 1.146, .486)]
BAWAH = [(0, .870, .714), (.030, .876, .712), (.058, .886, .704), (.080, .897, .696), (.101, .906, .690), (.132, 1.010, .600), (.169, 1.141, .490)]
def kaca():
    m = lambda L: [(-x, y, z) for x, y, z in L[:0:-1]] + L
    pipa([(*p, .0022) for p in kurva(m(ATAS), 2)], (.055, .060, .066, .12, .1), 5, 'kaca')
    H = dict(t0=(0, 1.139, .462), t1=(.062, 1.133, .452), s1=(.098, 1.088, .420), s2=(.140, 1.032, .365), s3=(.178, 1.000, .312), E=(.226, .990, .280), W7=(.154, 1.005, .503), n1=(.100, 1.002, .536), nc=(0, .957, .641), f0=(0, 1.085, .535), f1=(.068, 1.080, .520), g1=(.120, 1.040, .470), n3=(.075, .957, .612))
    lipat(H, ['t0 t1 f1 f0', 'f0 f1 n1 n3 nc', 't1 s1 g1 f1', 'g1 W7 n1 f1', 's1 s2 W7 g1', 's2 s3 E W7'], PLASTIK, (0, .98, .40), utuh=True, b=.0025, lembut=36, nama='topi_jam', belakang=PLASTIK)
    B = dict(t0=(0, 1.139, .460), t1=(.062, 1.133, .450), s1=(.098, 1.088, .418), s2=(.140, 1.032, .363), s3=(.178, 1.000, .310), i0=(0, 1.112, .468), i1=(.058, 1.106, .460), j1=(.090, 1.070, .430), k1=(.102, 1.022, .384), l1=(.078, 1.000, .362), l0=(0, .996, .358), E=(.226, .990, .280), r1=(.085, .990, .275), r0=(0, .990, .275))
    lipat(B, ['t0 i0 i1 t1', 't1 i1 j1 s1', 's1 j1 k1 s2', 'k1 l1 r1 s3 s2', 's3 r1 E', 'l1 l0 r0 r1'], KASAR, (0, 1.10, .70), utuh=True, b=.002, lembut=24, nama='dasbor')
    # bracket of the screen, two mounts at its lower corners
    kotak((0, 1.120, .515), (.036, .012, .060), -28, PLASTIK, .003, 'dudukan_kaca'); [kotak((x, 1.132, .510), (.009, .012, .050), -28, KASAR, .002, 'dudukan_kaca') for x in (-.011, 0, .011)]
    for s in (1, -1): kotak((s * .086, .925, .650), (.022, .026, .046), -30, PLASTIK, .004, 'dudukan_kaca'); putar((s * .088, .915, .672), (s * .3, .5, .82), [(-.008, .006), (.012, .006), (.013, .004), (.013, 1e-9)], KILAP, 8, 'dudukan_kaca')

def jam():  # a wide display with a dark face: speed in the middle, bars for the charge at the left and the power at the right
    a, b = V3(0, 1.108, .4665), V3(0, 1.000, .3630); v = (a - b); h = np.linalg.norm(v); v /= h; u = V3(-1, 0, 0); n = np.cross(v, u); n = n if n[2] < 0 else -n; o = (a + b) / 2; T = lambda p, q, k=0: o + u * p + v * q + n * k
    def gores(P, F, mt, k): p = _isi('layar', [T(x, y, k) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a_ for a_ in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; kot = lambda L, mt, k=.0016: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, k)
    Q = [(-.076, -h * .47), (.076, -h * .47), (.099, -h * .18), (.088, h * .20), (.056, h * .47), (-.056, h * .47), (-.088, h * .20), (-.099, -h * .18)]; gores(Q, [[0, i, i + 1] for i in range(1, 7)], (.010, .013, .020, .16, 0), 0); m_ = [T(x * .985, y * .985, .001) for x, y in Q]; pipa([(*p, .0017) for p in m_ + m_[:1]], KILAP, 4, 'layar')
    PUT, BIRU, HIJ, ORN, RED = (.70, .74, .80, .5, 0), (.10, .34, .72, .5, 0), (.10, .55, .20, .5, 0), (.72, .22, .03, .5, 0), (.55, .03, .03, .5, 0)
    def angka(x, y, w, t, seg): e = w * .17; kot([dict(a=(x, y + t - e, x + w, y + t), d=(x, y, x + w, y + e), g=(x, y + t / 2 - e / 2, x + w, y + t / 2 + e / 2), f=(x, y + t / 2, x + e, y + t), b=(x + w - e, y + t / 2, x + w, y + t), e=(x, y, x + e, y + t / 2), c=(x + w - e, y, x + w, y + t / 2))[c] for c in seg], PUT)
    angka(-.021, -.016, .018, .036, 'acdfg'); angka(.003, -.016, .018, .036, 'abcdef'); kot([(-.010, -.026, -.001, -.0235), (.001, -.026, .010, -.0235)], BIRU)
    r = np.linspace(-1.05, 1.05, 15); L = lambda s, r0, r1: [(s * q * np.cos(t), q * np.sin(t) * .86 - .001) for t in r for q in (r0, r1)]; tri = lambda a0, a1: [t for i in range(a0, a1) for t in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])]
    gores(L(-1, .046, .051), tri(0, 10), BIRU, .0016); gores(L(-1, .046, .051), tri(10, 14), (.03, .06, .11, .5, 0), .0016); gores(L(1, .046, .051), tri(0, 11), HIJ, .0016); gores(L(1, .046, .051), tri(11, 14), RED, .0016)
    kot([(-.080, -.010 + .007 * i, -.066 - .001 * i, -.006 + .007 * i) for i in range(5)], HIJ); kot([(.064, .010, .080, .012), (.064, .002, .076, .004), (.064, -.006, .082, -.004), (-.030, h * .36, -.012, h * .385), (.012, h * .36, .034, h * .385), (-.040, -h * .40, -.018, -h * .375), (.016, -h * .40, .042, -h * .375)], (.36, .40, .46, .5, 0)); kot([(-.005, h * .345, .005, h * .40)], ORN)

# ---------- bare handlebar on a polished clamp: grips, switches, cups and levers of the donor ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: RANGKA, 111: RANGKA, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DY, DZ, DX = -.130, -.114, .055; g = np.radians(8)
    def pindah(P, s):  # to the new place, swept back a little more about the inner end of the grip
        P = np.column_stack([P[:, 0] - s * DX, P[:, 1] + DY, P[:, 2] + DZ - (0 if s > 0 else .008)]); a, b = s * P[:, 0] - .20, P[:, 2] - .180; return np.column_stack([s * (.20 + a * np.cos(g) + b * np.sin(g)), P[:, 1], .180 + b * np.cos(g) - a * np.sin(g)])
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = pindah(P, s); q = P.max(0) - P.min(0)
        if np.abs(P[:, 0]).max() > .355 and q[0] < .05: continue  # its bar ends: this bike has its own
        m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    A = pindah(np.array([[.386, 1.2010, .221], [.296, 1.2005, .264], [.225, 1.199, .298]]), 1)
    for s in (1, -1):
        M = V3(s, 1, 1); e, i, j = A[0] * M, A[1] * M, A[2] * M; t = (e - i) / np.linalg.norm(e - i); pipa([(*(e + t * .002), .0165), (*(i - t * .012), .0165)], KARET, 12, 'gagang'); putar(e, t, [(0, .0165), (.003, .0178), (.010, .0178), (.012, .0145), (.018, .0145), (.020, .0170), (.036, .0165), (.040, .013), (.040, .006), (.037, .005), (.037, 1e-9)], KILAP, 14, 'ujung_stang')
        for a in range(5): q = a * 2 * np.pi / 5; w = V3(0, 1, 0); h = np.cross(t, w); c = w * np.cos(q) + h * np.sin(q); pipa([(*(i + c * .0166), .0016), (*((e + i) / 2 + c * .0172 + h * .001), .0016), (*(e - t * .006 + c * .0166), .0016)], KASAR, 4, 'gagang')
        pipa([(*p, .0110) for p in kurva([tuple(j), (s * .165, 1.070, .186), (s * .115, 1.048, .206), (s * .070, 1.034, .220), (s * .02, 1.032, .222)], 3)], POLES, 10, 'stang')
        # mirrors: bent black stems, six-cornered heads
        a, b, c = V3(s * .213, 1.105, .200), V3(s * .213, 1.158, .200), V3(s * .272, 1.203, .152); pipa([(*(a - [0, .02, 0]), .0095), (*(a + [0, .028, 0]), .0085), (*(a + [0, .030, 0]), .0055), *[(*p, .0052) for p in kurva([a + [0, .04, 0], b, V3(s * .232, 1.176, .186), c], 3)]], RANGKA, 8, 'tangkai'); d = (c - V3(s * .232, 1.176, .186)); d /= np.linalg.norm(d); pipa([(*(c - d * .016), .0085), (*(c + d * .010), .0110), (*(c + d * .024), .0125)], KARET, 10, 'tangkai')
        o = V3(s * .345, 1.258, .104); n = V3(-s * .22, -.06, -1.); n /= np.linalg.norm(n); u = V3(s, 0, 0) - n * n[0] * s; u /= np.linalg.norm(u); v = np.cross(n, u); v = v if v[1] > 0 else -v
        O = lambda k, h, dx=0: [o + u * (x * k + dx) + v * y * k + n * h for x, y in bulat([(-.066, -.030), (-.020, -.041), (.040, -.036), (.062, .022), (.012, .046), (-.052, .010)], .007, 2)]; kulit([O(.25, -.036, .004), O(.62, -.030, .002), O(.93, -.012), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin'); pipa([(*(c + d * .018), .010), (*(o + u * -.050 - v * .018 - n * .010), .012)], KARET, 8, 'tangkai')
        selang([(s * .190, 1.055, .225), (s * .150, 1.028, .258), (s * .095, 1.010, .280), (s * .05, .985, .285)], .0050, KARET, 5); selang([(s * .195, 1.048, .205), (s * .165, 1.010, .215), (s * .110, .995, .245), (s * .05, .975, .262)], .0042, KARET, 5); [kotak((s * .118, 1.048, .206), (.012, .028, .028), 0, KARET, .003, 'stang')]
    # polished upper clamp with its nut, risers with clear caps
    n = V3(0, .895, -.44); n /= np.linalg.norm(n); u, w = V3(1, 0, 0), V3(0, .44, .895); w /= np.linalg.norm(w); o = V3(0, 1.004, .250); T = lambda a, b, h: o + u * a + w * b + n * h; P = bulat([(-.034, -.048), (.034, -.048), (.078, -.012), (.084, .016), (.060, .040), (.030, .046), (-.030, .046), (-.060, .040), (-.084, .016), (-.078, -.012)], .010, 2)
    kulit([[T(a, b, h) for a, b in X.ciut(np.array(P), c)] for h, c in ((-.007, .002), (-.005, 0), (.005, 0), (.007, .002))], POLES, 'segitiga_atas'); putar(T(0, -.018, .006), n, [(0, .019), (.006, .018), (.008, .012), (.003, .011), (.003, 1e-9)], BAJA, 12, 'segitiga_atas'); [putar(T(s * .068, .012, .006), n, [(0, .013), (.005, .012), (.005, .007), (.002, .006), (.002, 1e-9)], ALU, 12, 'segitiga_atas') for s in (1, -1)]
    for s in (1, -1): kotak((s * .034, 1.026, .222), (.024, .030, .034), 26, RANGKA, .004, 'penjepit'); kotak((s * .034, 1.048, .213), (.028, .020, .036), 26, (.30, .31, .32, .10, .2), .004, 'penjepit'); [putar((s * .034, 1.057, .213 + e), (0, .9, -.44), [(0, .0042), (.003, .0038), (.003, 1e-9)], BAJA, 6, 'penjepit') for e in (.011, -.013)]

# ---------- inside of the leg shield: steering shroud, dark coves up to the hole of the wing, compartments, spine ----------
def perisai():
    ci = (.120, .800, .440)
    P = dict(g0=(0, .955, .182), g1=(.052, .955, .186), h1=(.050, .940, .184), h0=(0, .940, .180), g2=(.090, .990, .262), g3=(.052, .828, .252), g30=(0, .828, .250), k2=(.104, .822, .300), e=(.206, .985, .285), E=(.226, .985, .277), m1=(.212, .916, .366), m2=(.214, .858, .434), m3=(.214, .813, .478), M1=(.206, .765, .505), ml=(.214, .787, .431), ci=ci, cu=(.120, .905, .380), t0=(0, .990, .262), Q1=(.104, .824, .246), Q2=(.232, .817, .315), P2=(.250, .802, .366))
    lipat(P, ['g0 g1 h1 h0', 'h0 h1 g3 g30', 'h1 g1 g2 k2 g3', ('g0 t0 g2 g1', KASAR), 'g2 e E m1 cu', 'g2 cu ci k2', 'cu m1 m2 ci', 'm2 m3 M1 ci', ('ci M1 ml P2 Q2', KASAR), ('k2 ci Q2 Q1', KASAR), ('g3 k2 Q1', KASAR)], PLASTIK, (0, .85, .62), utuh=True, b=.0025, lembut=28, nama='perisai')
    Q = dict(q0=(0, .826, .240), Q1=(.104, .824, .244), Q2=(.232, .817, .315), r0=(0, .765, .240), r1=(.100, .765, .247), q2b=(.235, .785, .322), P2=(.248, .800, .366), P2b=(.238, .768, .358), P3=(.238, .613, .478), Q5=(.188, .597, .466), Q4=(.079, .651, .320), s0=(0, .655, .305), sa=(.050, .655, .306), Q7=(.045, .511, .296), s7=(0, .505, .292), Q6=(.160, .470, .375), P4=(.236, .502, .405), T2=(.098, .425, .337), T1=(.050, .425, .280), T0=(0, .425, .275), F2=(.268, .478, .408), F1=(.179, .383, .262))
    lipat(Q, [('q0 Q1 r1 r0', PLASTIK), 'Q1 Q2 q2b r1', 'r1 q2b Q5 Q4', ('Q2 P2 P2b q2b', KASAR), ('q2b P2b P3 Q5', KASAR), 'r0 r1 Q4 sa s0', 's0 sa Q7 s7', 'sa Q4 Q6 Q7', 'Q4 Q5 Q6', 'Q5 P3 P4 Q6', 's7 Q7 T1 T0', 'Q7 Q6 T2 T1', 'Q6 P4 F2', ('Q6 F2 F1 T2', KASAR), ('T1 T2 F1', KASAR)], PLASTIK, (0, .62, .80), utuh=True, b=.0028, lembut=24, nama='terowongan')
    # lids of the two compartments: a dark joint line, a round recess for the finger; bag hook, label without words, lock with a bright ring
    for s in (1, -1):
        w = lambda a, b, t: V3(*Q[a]) * (1 - t) + V3(*Q[b]) * t; e = V3(0, .12, -1) * .0012; L = [w('r1', 'q2b', .10), w('r1', 'q2b', .86), w('q2b', 'Q5', .50) * .97 + w('r1', 'Q4', .5) * .03, w('Q5', 'Q4', .14), w('Q4', 'Q5', .12), w('r1', 'Q4', .5) * .94 + w('q2b', 'Q5', .5) * .06]; pipa([(*((p + e) * [s, 1, 1]), .0015) for p in L + L[:1]], HITAM, 3, 'celah')
        putar(w('Q1', 'Q2', .72) * [s, 1, 1] + V3(0, -.016, .004), (s * -.35, .25, -1), [(-.004, .0125), (.0015, .012), (.0015, .010), (-.001, .0095), (-.001, 1e-9)], KASAR, 14, 'laci'); putar(w('Q5', 'P3', .40) * [s, 1, 1] + V3(0, .02, -.004), (-s * .4, .1, -1), [(-.002, .006), (.002, .0055), (.002, .003), (.0005, 1e-9)], HITAM, 8, 'baut')
    b = V3(0, .888, .2135); n = V3(0, .52, -.86); n /= np.linalg.norm(n); lipat(dict(a=(-.030, .934, .1845), b=(.030, .934, .1845), c=(.030, .890, .2108), d=(-.030, .890, .2108)), ['a b c d'], (.11, .112, .116, .4, .1), (0, .9, .5), sisi=(1,), b=.002, tebal=.0015, lapis=False, nama='label'); [kotak((x, y, .1838 + (.934 - y) * .598), (w_, .006, .001), 31, m, .0002, 'label') for x, y, w_, m in ((-.018, .924, .010, (.10, .20, .42, .4, 0)), (-.004, .924, .010, (.10, .20, .42, .4, 0)), (.014, .924, .016, (.42, .42, .43, .4, 0)), (-.014, .904, .020, (.42, .42, .43, .4, 0)), (.014, .904, .018, (.42, .42, .43, .4, 0)))]
    pipa([(0, .872, .216, .0050), (0, .866, .196, .0050), (0, .838, .206, .0050), (0, .822, .218, .0058), (0, .826, .238, .0050)], PLASTIK, 8, 'gantungan'); lipat(dict(a=(-.016, .884, .2140), b=(.016, .884, .2140), c=(.014, .834, .2440), d=(-.014, .834, .2440)), ['a b c d'], HITAM, (0, .9, .5), sisi=(1,), b=.002, tebal=.001, lapis=False, nama='celah')
    c = V3(-.101, .874, .322); n = V3(-.86, .22, -.46); n /= np.linalg.norm(n); putar(c, n, [(-.03, .031), (.004, .030), (.006, .027), (.003, .0255), (.003, 1e-9)], KASAR, 20, 'kunci'); putar(c + n * .003, n, [(0, .0245), (.0035, .0240), (.0035, .0215), (.0015, .021), (.0015, 1e-9)], ALU, 22, 'kunci'); putar(c + n * .004, n, [(0, .0200), (.0025, .0190), (.0025, .0105), (.0045, .0100), (.0050, .009), (.0050, 1e-9)], KILAP, 18, 'kunci'); putar(c + n * .0088, n, [(0, .0028), (.0006, .0024), (.0006, 1e-9)], (.08, .24, .75, .4, 0), 8, 'kunci')
    kotak((0, .76, .42), (.16, .30, .14), 0, HITAM, .02, 'rongga'); kotak((0, .52, .40), (.18, .16, .06), 0, HITAM, .02, 'rongga')

# ---------- floor: raised deck over the battery, foot boards beside it, orange sweep, belly ----------
def lantai():
    D = dict(d0=(0, .392, .262), F1=(.179, .386, .262), F2=(.268, .478, .408), T0=(0, .425, .275), m1=(.186, .418, -.040), m0=(0, .420, -.030), r1=(.194, .433, -.151), r0=(0, .425, -.150), si1=(.206, .304, .240), si0=(.204, .352, -.145), O2=(.282, .296, .278), w1=(.244, .352, -.150), Of=(.256, .412, .436), O3=(.245, .411, .450), Fo=(.262, .400, .412), R9=(.222, .463, -.359), Rx=(.234, .451, -.269), O1=(.230, .380, -.332), P4=(.244, .500, .406), P4b=(.226, .491, .514), P5=(.193, .446, .503), O4=(.182, .412, .483), U4=(.217, .461, -.361))
    lipat(D, ['m0 m1 F1 d0', 'r0 r1 m1 m0', 'R9 Rx w1 O1', 'Rx r1 si0 w1', 'r1 m1 F1 si1 si0', ('si0 si1 O2 w1', KASAR), 'F1 F2 Fo si1', ('si1 Fo O2', KASAR), ('Fo Of O3 O2', KASAR), 'F2 P4 P4b O3 Of Fo', 'P4b P5 O4 O3'], PLASTIK, (0, .30, .05), utuh=True, b=.0025, lembut=26, nama='lantai')
    # ribbed mats: perforated field on the deck, strips on the foot boards and on the ramps
    dk = lambda x, z, h=.0025: V3(x, np.interp(z, [-.150, -.040, .262], [.430, .4185, .389]) + h, z)
    for i in range(11): z = -.115 + .030 * i; w = .085 + .006 * (i % 2); pipa([(-w, *dk(0, z)[1:], .0022), (w, *dk(0, z)[1:], .0022)], KARET, 4, 'karet_kaki')
    for s in (1, -1):
        for x in (.115, .128, .141): pipa([(*(dk(x, -.110) * [s, 1, 1]), .0022), (*(dk(x + .004, .225) * [s, 1, 1]), .0022)], KARET, 4, 'karet_kaki')
        for v in (.22, .42, .62): a, b = V3(*D['si0']) * (1 - v) + V3(*D['w1']) * v, V3(*D['si1']) * (1 - v) + V3(*D['O2']) * v; pipa([(*((a * .82 + b * .18 + [0, .003, 0]) * [s, 1, 1]), .0026), (*((a * .06 + b * .94 + [0, .003, 0]) * [s, 1, 1]), .0026)], KARET, 4, 'karet_kaki')
        for v in (.25, .50, .75): a, b = V3(*D['si1']) * (1 - v) + V3(*D['O2']) * v, V3(*D['Fo']) * (1 - v) + V3(*D['O3']) * v; pipa([(*((a * .85 + b * .15 + [0, .003, -.002]) * [s, 1, 1]), .0026), (*((a * .15 + b * .85 + [0, .003, -.002]) * [s, 1, 1]), .0026)], KARET, 4, 'karet_kaki')
    S = dict(O1=(.230, .378, -.333), w1=(.246, .350, -.150), O2=(.284, .290, .277), O3=(.246, .409, .451), O4=(.182, .410, .484), O5=(.187, .372, .461), O6=(.149, .176, .431), O7=(.133, .166, .300), O8=(.281, .272, .283), O8b=(.243, .391, .456), x1=(.229, .367, -.333), J1=(.219, .288, -.118), J2=(.206, .247, -.012), w2=(.243, .333, -.150))
    lipat(S, ['O1 w1 w2 x1', 'w1 O2 O8 w2', 'O2 O3 O8b O8', 'x1 w2 J1', 'w2 O8 J2 J1', 'O8 O7 J2', 'O8 O8b O5 O6 O7', 'O8b O3 O4 O5'], OREN, (0, .32, .05), b=.0028, lembut=34, nama='sapuan')
    B = dict(O1=(.226, .372, -.334), J1=(.215, .286, -.119), J2=(.202, .245, -.012), O7=(.130, .166, .298), O6=(.146, .174, .430), U4=(.216, .461, -.361), U2=(.222, .257, -.221), U1=(.188, .183, -.251), b1=(.150, .166, -.02), z1=(0, .176, -.251), z0=(0, .160, -.02), z7=(0, .160, .298), z6=(0, .172, .428), ub=(.150, .34, -.31), ud=(.150, .20, -.27)); lipat(B, ['O1 J1 U2', 'J1 J2 b1 U1 U2', 'J2 O7 b1', ('U1 b1 z0 z1', KASAR), ('b1 O7 z7 z0', KASAR), ('O7 O6 z6 z7', KASAR), ('O1 U2 ub', KASAR), ('U2 U1 ud ub', KASAR)], PLASTIK, (0, .28, .05), utuh=True, b=.0025, lembut=20, nama='perut')
    for s in (1, -1):  # jack plate with its bolt, bolts of the sweep
        J = dict(a=(.2215, .291, -.128), b=(.216, .276, -.030), c=(.203, .236, -.030), d=(.197, .212, -.050), e=(.202, .222, -.092)); lipat(J, ['a b c d e'], HITAM, (0, .3, -.05), sisi=(s,), b=.003, tebal=.003, lapis=False, nama='braket'); putar((s * .204, .248, -.066), (s, -.25, 0), [(0, .0140), (.004, .0135), (.005, .0095), (.012, .0085), (.013, .004), (.008, .0035), (.008, 1e-9)], ALU, 6, 'baut')
        [putar(V3(s * x, y, z), k, [(-.002, .0062), (.0025, .0056), (.0025, .003), (.0005, .0025), (.0005, 1e-9)], HITAM, 8, 'baut') for x, y, z, k in ((.2365, .357, -.283, (s, .1, 0)), (.184, .368, .456, (s * .5, 0, .8)), (.170, .291, .431, (s * .5, 0, .8)), (.148, .206, .430, (s * .5, 0, .8)))]
    kotak((0, .29, .02), (.24, .20, .50), 0, HITAM, .02, 'rongga')

# ---------- body under the seat: pedestal with a hatch, black side covers with a slatted slot, orange blades, painted flanks ----------
def badan():
    o = (0, .62, -.40)
    T = dict(R2=(.152, .772, -.797), R3=(.150, .708, -.763), R3b=(.167, .699, -.751), R7=(.202, .550, -.538), R8=(.228, .537, -.448), R9=(.222, .463, -.359), Rx=(.234, .451, -.269), R11=(.260, .579, -.349), R12=(.250, .661, -.376), Rs=(.226, .706, -.500), R6=(.136, .779, -.705), t1=(.170, .748, -.514), t2=(.180, .700, -.385), t3=(.165, .642, -.210), t4=(.118, .612, -.060), c2=(.220, .442, -.219), c3=(.223, .641, -.311), c4=(.186, .632, -.238), f1=(.100, .612, -.040), f2=(.098, .596, -.046), f3=(.150, .604, -.120), Rm=(.236, .618, -.470))
    lipat(T, ['R2 R6 R3', 'R6 Rs R3b R3', 'Rs Rm R7 R3b', 'Rm R11 R8 R7', 'Rs R12 R11 Rm', 'R6 t1 Rs', 't1 t2 R12 Rs', 't2 t3 c4 c3 R12', 't3 t4 f3 c4', 't4 f1 f2 f3', 'R11 Rx R9 R8', 'R12 c3 c2 Rx R11'], CAT, o, nama='ekor_cat', lembut=40)
    S = dict(c1=(.194, .437, -.146), c2=(.220, .444, -.219), c3=(.223, .640, -.311), c4=(.186, .631, -.238), k3=(.219, .628, -.281), k2=(.222, .452, -.190)); lipat(S, ['c3 k3 k2 c2', 'k3 c4 c1 k2'], OREN, o, b=.0025, lembut=0, nama='bilah')
    K = dict(c4=(.184, .630, -.236), c1=(.192, .434, -.145), a=(.150, .616, -.200), a1=(.176, .430, -.115), b=(.172, .612, -.175), b1=(.186, .432, -.122), f3=(.148, .604, -.120), f2=(.096, .598, -.046), pm=(.112, .530, -.080), pn=(.150, .520, -.095), pl=(.100, .421, -.060), pk=(.170, .421, -.080), p0=(0, .600, -.040), q0=(0, .530, -.082), l0=(0, .418, -.040), h0=(.060, .600, -.040), h1=(.060, .530, -.080), h2=(.060, .420, -.045))
    lipat(K, ['b f3 pn pk b1', 'f3 f2 pm pn', 'pn pm pl pk', 'f2 h0 h1 pm', 'pm h1 h2 pl', 'h0 p0 q0 h1', 'h1 q0 l0 h2', ('c4 b b1 c1', HITAM)], PLASTIK, (0, .52, -.35), utuh=True, b=.0025, lembut=40, nama='tutup_samping')
    for i in range(9):  # slats in the slot
        v = .10 + .095 * i; a, b = V3(.184, .630, -.236) * (1 - v) + V3(.192, .434, -.145) * v, V3(.172, .612, -.175) * (1 - v) + V3(.186, .432, -.122) * v; [kotak((a * .45 + b * .55) * [s, 1, 1], (.012, .0045, .050 - .022 * v), 12, PLASTIK, .001, 'kisi') for s in (1, -1)]
    M = lambda k, z: [(x * k, .505 + y * k, z + .10 * ((y * k) if y < 0 else .0) ) for x, y in bulat([(-.050, -.045), (-.050, .030), (-.030, .058), (.030, .058), (.050, .030), (.050, -.045), (.028, -.056), (-.028, -.056)], .012, 2)]; kulit([M(1.02, -.090), M(1.0, -.066), M(.94, -.062), M(.86, -.068), M(.84, -.070)], PLASTIK, 'tutup_colokan'); kotak((0, .512, -.060), (.040, .030, .014), 0, KILAP, .004, 'tutup_colokan')
    lipat(dict(a=(0, .452, -.0605), b=(.013, .430, -.0545), c=(-.013, .430, -.0545)), ['a b c'], (.62, .42, .03, .5, 0), (0, .45, -.3), sisi=(1,), b=.001, tebal=.001, lapis=False, nama='label')
    kotak((0, .632, -.030), (.075, .050, .050), 0, KASAR, .006, 'kait_jok'); kotak((0, .640, -.004), (.050, .014, .014), 0, RANGKA, .003, 'kait_jok')
    # dark inner cover behind the flank, folded foot rests of the passenger, their brackets
    R = dict(R3b=(.165, .697, -.750), R7=(.200, .548, -.538), R8=(.226, .535, -.448), R9=(.220, .461, -.359), O1=(.224, .374, -.334), a=(.120, .690, -.740), b=(.140, .545, -.560), c=(.150, .500, -.440), d=(.150, .360, -.330), a0=(0, .660, -.700), b0=(0, .540, -.560), c0=(0, .470, -.430), d0=(0, .350, -.320)); lipat(R, ['R3b R7 b a', 'R7 R8 c b', 'R8 R9 O1 d c', ('a b b0 a0', HITAM), ('b c c0 b0', KASAR), ('c d d0 c0', KASAR)], PLASTIK, (0, .75, -.40), utuh=True, lembut=20, nama='tutup_belakang')
    for s in (1, -1):
        balok([(.222, .517, -.463, .0080, .010), (.226, .492, -.436, .0095, .013), (.228, .440, -.396, .0100, .014)], (.46, .455, .445, .41, .14), 'pijakan_belakang', (s,)); [kotak((s * .2370, .505 - .015 * i, -.446 + .0105 * i), (.003, .004, .014), -36, KARET, .001, 'pijakan_belakang') for i in range(5)]; kotak((s * .212, .424, -.384), (.044, .030, .030), 35, ALU, .004, 'pijakan_belakang'); baut([(s * .232, .426, -.388)], .008)
    kotak((0, .58, -.36), (.26, .16, .34), 0, HITAM, .02, 'rongga'); kotak((0, .70, -.60), (.20, .09, .26), 0, HITAM, .02, 'rongga')

# ---------- tail: light bar over the full width, clear ribbed field, beak, mudguard with the plate holder, grab rail ----------
def ekor():
    o = (0, .74, -.50)
    K = dict(R4=(0, .788, -.907), r4=(.050, .786, -.893), B2=(.080, .782, -.866), R2=(.152, .772, -.797), R6=(.136, .779, -.705), R5=(0, .800, -.850), r5=(.060, .799, -.830), s6=(0, .800, -.700)); lipat(K, ['R4 r4 r5 R5', 'r4 B2 R2 R6 r5', ('R5 r5 R6 s6', KASAR)], PLASTIK, o, utuh=True, b=.002, nama='topi_ekor')
    L = dict(R4=(0, .785, -.905), r4=(.050, .783, -.891), B2=(.080, .779, -.864), R2=(.151, .770, -.796), b5=(0, .768, -.900), b2=(.076, .775, -.864), b3=(.145, .766, -.799), b4=(.149, .751, -.791), c2=(.078, .759, -.860), b1=(0, .751, -.897), l1=(0, .726, -.888), l2=(.080, .716, -.835), R3=(.150, .709, -.764))
    lipat(L, [('R4 r4 B2 b2 b5', KILAP), ('B2 R2 b3 b2', KILAP), 'b5 b2 c2 b1', 'b2 b3 b4 c2', ('b1 c2 l2 l1', (.30, .30, .31, .12, .3)), ('c2 b4 R3 l2', (.46, .47, .48, .12, .3))], MERAH, o, utuh=True, b=.0015, tebal=.004, lembut=10, nama='lampu_belakang', belakang=HITAM)
    n = V3(.55, .05, -.83); n /= np.linalg.norm(n); m = {k: V3(*v) for k, v in L.items()}; q = lambda u, v, d=.0016: (m['c2'] * (1 - u) + m['b4'] * u) * (1 - v) + (m['l2'] * (1 - u) + m['R3'] * u) * v + n * d
    for i in range(9): u = .06 + .102 * i; lipat(dict(a=q(u, .08), b=q(u + .045, .08), c=q(u + .045, .90), d=q(u, .90)), ['a b c d'], (.66, .67, .68, .10, .2), o, b=.0004, tebal=.001, lapis=False, nama='lampu_belakang')
    for a, b, c, d, n_ in (('b5', 'b2', 'c2', 'b1', V3(.2, .05, -1)), ('b2', 'b3', 'b4', 'c2', n)): e = lambda k, l, t: m[k] * (1 - t) + m[l] * t + n_ * .0022; lipat(dict(a=e(a, d, .30), b=e(b, c, .30), c=e(b, c, .72), d=e(a, d, .72)), ['a b c d'], (.80, .07, .05, .12, 0), o, b=.0004, tebal=.001, lapis=False, nama='lampu_belakang')
    B = dict(l1=(0, .728, -.890), l2=(.080, .718, -.838), R3=(.148, .710, -.766), Y1=(0, .724, -.906), y1=(.060, .721, -.880), R3b=(.165, .698, -.752), Y2=(0, .676, -.876), y2=(.064, .668, -.852), w1=(.146, .636, -.720), R7=(.198, .550, -.540), g0=(0, .640, -.780), v1=(.150, .575, -.620)); lipat(B, ['l1 l2 y1 Y1', 'l2 R3 R3b y1', 'Y1 y1 y2 Y2', 'y1 R3b w1 y2', 'R3b R7 v1 w1', ('Y2 y2 w1 g0', KASAR)], PLASTIK, (0, .74, -.60), utuh=True, b=.003, nama='buntut', lembut=26)
    kotak((0, .652, -.880), (.082, .042, .016), 0, PLASTIK, .003, 'mata_kucing'); kotak((0, .652, -.8885), (.070, .032, .008), 0, MERAH, .002, 'mata_kucing')
    H = dict(p0=(0, .597, -.962), p1=(.030, .598, -.948), e1=(.092, .600, -.870), e2=(.140, .612, -.780), tb=(.146, .600, -.690), v=(.150, .592, -.622), h0=(0, .640, -.860), h1=(.080, .640, -.820), h2=(.110, .640, -.740), u0=(0, .578, -.948), u1=(.040, .574, -.930), u2=(.100, .566, -.830), u3=(.140, .570, -.740), u4=(.146, .564, -.655), n0=(0, .556, -.925), n1=(.056, .552, -.900), n2=(.070, .520, -.880), n3=(.066, .470, -.915), k0=(0, .548, -.944), t1=(.034, .338, -1.036), t0=(0, .336, -1.049), t2=(.032, .345, -1.012), t20=(0, .345, -1.020), s2=(.060, .470, -.890), s1=(.062, .540, -.850), s0=(0, .545, -.830), s20=(0, .470, -.880))
    lipat(H, ['p0 p1 e1 h1 h0', 'e1 e2 h2 h1', 'e2 tb v h2', 'p0 u0 u1 p1', 'p1 u1 u2 e1', 'e1 u2 u3 e2', 'e2 u3 u4 v tb', ('u0 n0 n1 u1', KASAR), ('u1 n1 s1 u2', KASAR), 'n0 n1 n2 n3 t1 t0', 'n1 s1 n2', 'n2 s1 s2 n3', 'n3 s2 t2 t1', 't0 t1 t2 t20', ('s1 s0 s20 s2', KASAR), ('s2 s20 t20 t2', KASAR), ('u2 s1 u3', KASAR), ('u3 s1 s0 u4', KASAR)], PLASTIK, (0, .56, -.80), utuh=True, b=.003, nama='spatbor_belakang', lembut=30)
    for s in (1, -1): putar((s * .148, .594, -.700), (s, 0, 0), [(-.006, .015), (.002, .0145), (.002, .010), (-.001, .0095), (-.001, .007), (.004, .0065), (.004, .003), (.001, 1e-9)], KASAR, 12, 'baut'); kotak((s * .030, .515, -.950), (.032, .036, .006), -26, PLASTIK, .003, 'dudukan_pelat'); pipa([(s * .018, .490, -.955, .0022), (s * .016, .365, -1.028, .0022)], KASAR, 4, 'spatbor_belakang')
    # grab rail: two broad arms from the seat's sides that meet in a point behind it
    R = [((.214, .706, -.412), .026, .012), ((.212, .737, -.440), .036, .015), ((.202, .777, -.482), .036, .016), ((.180, .803, -.545), .034, .017), ((.158, .827, -.640), .035, .018), ((.128, .853, -.730), .038, .018), ((.085, .872, -.800), .044, .016), ((.040, .882, -.845), .048, .013), ((0, .886, -.862), .050, .012)]
    for s in (1, -1):
        Q = []
        for (c, w, h), (c1, *_), (c0, *_) in zip(R, [*R[1:], ((-.04, .884, -.850),)], [((.214, .690, -.392),), *R[:-1]]): c, d = V3(*c), V3(*c1) - V3(*c0); d /= np.linalg.norm(d); up = V3(0, 1, 0) - d * d[1]; up /= np.linalg.norm(up); si = np.cross(up, d); si *= np.sign(si[0]) if abs(si[0]) > 1e-3 else 1; k = float(np.interp(c[2], [-.80, -.48], [0, 1])); a, b = (w * .5, h) if k < .5 else (w * .34, w * .5); Q.append([c + si * x * a + up * y * b for x, y in ((1, .35), (.65, 1), (-.65, 1), (-1, .35), (-1, -.5), (-.6, -1), (.6, -1), (1, -.5))])
        kulit([[p * [s, 1, 1] for p in q_] for q_ in Q], PLASTIK, 'behel')
    kotak((0, .835, -.800), (.090, .085, .030), 24, KASAR, .006, 'behel')
    for s in (1, -1): lipat(dict(a=(.130, .782, -.760), b=(.168, .752, -.520), c=(.176, .704, -.390), d=(.160, .760, -.400), e=(.140, .815, -.540), f=(.105, .840, -.740)), ['a b e f', 'b c d e'], KASAR, (0, .75, -.5), sisi=(s,), nama='sela')

# ---------- seat: long rider's part, bolster, passenger's part ----------
def jok():
    at = garis([(-.757, .858), (-.750, .882), (-.733, .893), (-.700, .884), (-.640, .867), (-.587, .858), (-.520, .855), (-.485, .851), (-.440, .834), (-.376, .814), (-.291, .799), (-.211, .794), (-.120, .793), (-.090, .791), (-.069, .781), (-.046, .750), (-.028, .712), (-.010, .680), (-.004, .655)]); bw = garis([(-.757, .846), (-.696, .838), (-.62, .815), (-.515, .780), (-.446, .745), (-.381, .712), (-.267, .690), (-.16, .668), (-.054, .652), (-.004, .640)]); lb = garis([(-.757, .070), (-.745, .092), (-.71, .112), (-.62, .142), (-.52, .164), (-.45, .172), (-.38, .172), (-.28, .164), (-.20, .152), (-.12, .134), (-.06, .110), (-.03, .092), (-.004, .072)])
    zz = [-.757, -.750, -.733, -.700, -.655, -.60, -.55, -.51, -.485, -.462, -.440, -.408, -.376, -.33, -.28, -.23, -.18, -.135, -.105, -.085, -.069, -.057, -.046, -.036, -.027, -.018, -.010, -.004]; R = []
    prof = lambda z: (lambda t, b, w, h, d: [(0, t - d), (w * .30, t - d * .6), (w * .56, t - .002), (w * .76, t - .012 - .05 * h), (w * .90, t - .34 * h), (w * .98, t - .72 * h), (w, b + .010), (w * .97, b), (w * .5, b - .004)])(at(z), bw(z), lb(z), at(z) - bw(z), float(np.interp(z, [-.60, -.46, -.38, -.15, 0], [.003, .002, .006, .003, .004])))
    for z in zz: k = prof(z); R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok'); ti = lambda u, z, d=.0014: (np.interp(u, range(9), [p[0] for p in prof(z)]) + d, np.interp(u, range(9), [p[1] for p in prof(z)]) + d, z)
    U = garis([(-.735, 2.6), (-.62, 3.3), (-.52, 3.2), (-.46, 3.4), (-.42, 4.2), (-.388, 5.8)]); BNG = (.055, .055, .056, .7, 0)
    for d in (0, .14):
        for s in (1, -1): pipa([(s * p[0], p[1], p[2], .0011) for p in (ti(U(z) + d, z) for z in np.linspace(-.735, -.388, 18))], BNG, 3, 'jahitan')
    for d in (0, .007):  # the seam that runs over the front edge and down both corners
        Q = [(*ti(u, z + d), .0011) for u, z in ((0, -.088), (1, -.088), (2, -.087), (2.8, -.083), (3.4, -.074), (4, -.064), (5, -.052), (5.8, -.044))]; pipa([(-x, y, z_, r) for x, y, z_, r in Q[:0:-1]] + Q, BNG, 3, 'jahitan')
    kulit([[(x * w, y, z) for x, y in ((-1, u), (1, u), (.94, l), (-.94, l))] for z, w, u, l in ((-.040, .085, .660, .628), (-.10, .108, .672, .612), (-.21, .146, .690, .636), (-.33, .160, .715, .672), (-.45, .158, .760, .705))], KASAR, 'alas_jok')

# ---------- drive: hub motor between two swinging arms under wide covers, two shocks, rear brake, stands, hugger ----------
def lengan():
    XL = lambda z, k=0: float(np.interp(z, [-.770, -.700, -.600, -.540, -.330, -.290], [.140, .168, .200, .212, .218, .205])) + k
    A = [(-.764, .255), (-.722, .293), (-.646, .327), (-.551, .327), (-.460, .345), (-.389, .366), (-.352, .366), (-.300, .250), (-.312, .220), (-.394, .195), (-.478, .200), (-.612, .216), (-.724, .220)]; D = [(-.627, .279), (-.595, .300), (-.469, .325), (-.385, .331), (-.362, .317), (-.303, .252), (-.320, .232), (-.412, .219), (-.566, .234), (-.598, .246)]
    for s in (1, -1):
        P = bulat(A, .008); I = X.ciut(P, .006); J = X.ciut(P, .012); kulit([[(s * .118, y, z) for z, y in J], [(s * (XL(z) - .022), y, z) for z, y in P], [(s * (XL(z) - .006), y, z) for z, y in P], [(s * XL(z), y, z) for z, y in J]], KASAR, 'rumah_lengan')
        P = bulat(D, .010); J = X.ciut(P, .010); kulit([[(s * (XL(z) - .004), y, z) for z, y in P], [(s * (XL(z) + .007), y, z) for z, y in P], [(s * (XL(z) + .014), y, z) for z, y in J]], PLASTIK, 'tutup_lengan')
        for z, y in ((-.532, .272), (-.336, .266)): putar((s * (XL(z) + .0135), y, z), (s, 0, 0), [(-.002, .0125), (.0010, .0120), (.0010, .0095), (-.004, .009), (-.004, 1e-9)], HITAM, 12, 'baut'); putar((s * (XL(z) + .0095), y, z), (s, 0, 0), [(0, .0070), (.004, .0065), (.004, .0035), (.001, .003), (.001, 1e-9)], ALU, 6, 'baut')
        q = lambda z, y, h: (XL(z) + h, y, z); lipat(dict(a=q(-.612, .283, .0125), b=q(-.590, .284, .0135), c=q(-.560, .250, .0145), d=q(-.575, .247, .0140)), ['a b c d'], HITAM, (0, .27, -.6), sisi=(s,), b=.0015, tebal=.001, lapis=False, nama='celah'); lipat(dict(a=q(-.722, .252, .0015), b=q(-.700, .274, .0015), c=q(-.655, .287, .0015), d=q(-.640, .262, .0015), e=q(-.690, .247, .0015)), ['a b c d e'], HITAM, (0, .27, -.7), sisi=(s,), b=.002, tebal=.001, lapis=False, nama='celah'); pipa([(*(V3(*q(z, y, .001)) * [s, 1, 1]), .0022) for z, y in ((-.700, .303), (-.640, .315), (-.560, .312), (-.480, .326))], HITAM, 3, 'celah')
        lempeng(bulat([(-.745, .310), (-.700, .300), (-.640, .290), (-.640, .225), (-.700, .222), (-.745, .245)], .010), s * .098, s * .122, RANGKA, .004, 'lengan'); putar((s * .122, *AB), (s, 0, 0), [(0, .0165), (.005, .016), (.005, .0115), (.014, .0105), (.014, 1e-9)], ALU, 8, 'as')
        # shocks: bright sleeve on top, dark coils, silver eye at the bottom
        T, C = V3(s * .127, .612, -.655), V3(s * .127, .286, -.768); L = np.linalg.norm(C - T); d = (C - T) / L; f = lambda t, r_: (*(T + d * t), r_); pipa([f(0, .015), f(.010, .0185), f(.062, .0185), f(.064, .0245), f(.072, .0245), f(.076, .0120)], TABUNG, 12, 'peredam'); pipa([f(.074, .0120), f(L - .052, .0120), f(L - .050, .0225), f(L - .042, .0225), f(L - .040, .0150), f(L - .012, .0150)], RANGKA, 10, 'peredam'); u = V3(1, 0, 0); v = np.cross(d, u); v /= np.linalg.norm(v); t = np.linspace(0, 1, 88); g = 2 * np.pi * 11 * t; pipa([(*(T + d * (.076 + (L - .130) * a) + .0205 * (u * np.cos(b) + v * np.sin(b))), .0042) for a, b in zip(t, g)], (.022, .022, .024, .34, .1), 4, 'per'); putar(C - [s * .014, 0, 0], (s, 0, 0), [(0, .0165), (.028, .0165), (.029, .010), (.034, .0095), (.034, .005), (.031, 1e-9)], ALU, 12, 'peredam'); pipa([(s * .100, *C[1:], .008), (s * .142, *C[1:], .008)], BAJA, 6, 'peredam')
    pipa([(-.13, *AB, .010), (.13, *AB, .010)], BAJA, 8, 'as'); pipa([(-.19, .325, -.310, .021), (.19, .325, -.310, .021)], RANGKA, 10, 'poros'); kotak((0, .300, -.350), (.24, .080, .060), 0, MESIN, .012, 'poros')
    # right: caliper with two round pots over the disc, bracket, hose with bright ends; orange motor cables at the left
    lempeng(bulat([(-.712, .345), (-.705, .378), (-.655, .384), (-.622, .366), (-.628, .336), (-.670, .330)], .010), -.082, -.118, MESIN, .005, 'kaliper'); [putar((-.118, .358, z), (-1, 0, 0), [(0, .0170), (.008, .0165), (.010, .013), (.010, 1e-9)], RANGKA, 14, 'kaliper') for z in (-.688, -.650)]; lempeng(bulat([(-.640, .384), (-.590, .372), (-.560, .330), (-.600, .300), (-.640, .335)], .010), -.098, -.110, RANGKA, .003, 'kaliper'); baut([(-.112, .352, -.592)], .009); [pipa([(*a, .0045), (*b, .0045)], ALU, 6, 'kaliper') for a, b in (((-.112, .385, -.668), (-.112, .402, -.672)), ((-.112, .398, -.672), (-.116, .408, -.636)))]
    selang([(-.116, .407, -.640), (-.120, .418, -.590), (-.132, .418, -.530), (-.142, .392, -.470), (-.150, .360, -.420)], .0055, KARET, 6)
    for i in range(3): selang([(.150 + .008 * i, .302 - .010 * i, -.360), (.160 + .008 * i, .306 - .010 * i, -.300), (.150 + .008 * i, .304 - .010 * i, -.235)], .0062, OKABEL, 6)
    # hugger over the front of the rear wheel: two wings down to the arms
    H = dict(a0=(0, .528, -.590), a1=(.062, .524, -.580), a2=(.090, .500, -.555), b0=(0, .478, -.470), b1=(.072, .476, -.462), b2=(.104, .448, -.430), c0=(0, .400, -.395), c1=(.080, .398, -.390), c2=(.120, .376, -.378), d1=(.118, .350, -.480), d2=(.112, .400, -.530)); lipat(H, ['a0 a1 b1 b0', 'b0 b1 c1 c0', 'a1 a2 b2 b1', 'b1 b2 c2 c1', 'a2 d2 b2', 'b2 d2 d1 c2'], KASAR, (0, .30, -.68), utuh=True, b=.003, tebal=.005, nama='spatbor_dalam', lembut=20)
    # centre stand folded up under the arms with its foot lever at the left, side stand
    pipa([(-.125, .182, -.300, .012), (.125, .182, -.300, .012)], RANGKA, 8, 'standar')
    for s in (1, -1): pipa([(s * .105, .184, -.300, .012), (s * .120, .180, -.420, .011), (s * .142, .176, -.560, .011), (s * .152, .172, -.590, .010)], RANGKA, 8, 'standar'); kotak((s * .150, .167, -.590), (.032, .008, .050), 0, RANGKA, .002, 'standar')
    pipa([(.120, .178, -.430, .009), (.180, .188, -.455, .009), (.208, .220, -.470, .010), (.219, .252, -.462, .010)], RANGKA, 7, 'standar'); kotak((.224, .246, -.464), (.022, .046, .018), 10, KASAR, .004, 'standar'); kotak((.184, .190, -.520), (.028, .010, .040), 8, KASAR, .003, 'standar')
    pipa([(.175, .205, -.030, .012), (.206, .222, -.060, .012), (.222, .246, -.130, .011), (.232, .262, -.225, .010), (.244, .268, -.245, .010)], RANGKA, 8, 'standar'); kotak((.246, .264, -.248), (.036, .010, .026), 0, RANGKA, .003, 'standar'); lempeng(bulat([(-.075, .235), (.005, .235), (.010, .185), (-.055, .182)], .008), .150, .190, RANGKA, .003, 'braket')

# ---------- together: smoothing and wear as in tools/srgt.py ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    for p in out: assert np.isfinite(np.array(p['V'], float)).all(), p['name']
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N_ = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N_ / np.linalg.norm(N_, axis=1)[:, None]
    L, im = G.aus(L)
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_fox350', [L], im, size); print('p_fox350:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--miring' in sys.argv:
        q = [(round(float(np.arctan(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min()), 3), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(q)[:14])
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()

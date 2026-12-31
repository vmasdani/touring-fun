# Builds the Polytron Fox 500, an electric maxi scooter of 2024 and later (jalan-desa/assets/models/p_fox500.glb and .jpg) after the maker's own pictures. Needs nothing outside the repository.
#
#   python -P tools/fox500.py  and then  python -P tools/cat_motor.py fox500        (--daftar: the triangles per part, --miring: what touches the road first)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and tools/srgt.py. The corner points of the
# folded panels were solved from the maker's turntable set (23 photographs; the cameras of eight of them fitted together, axles at z = +-0.80, errors of 1 to 4 px,
# 0.5 px a millimetre). No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G
from srgt import balok, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, HITAM, MERAH, AMBER, KACA, PUTIHL, RATA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram, arahkan
_isi = X._isi

AD, AB = np.array([.2555, .80]), np.array([.262, -.80])  # axles: y, z
CAT = (.007, .270, .150, .36, .33)  # the paint: emerald green. Nothing else has this pair of roughness and metalness
PELEK, POLES, SILVER, OREN, ABUG, DRL, TABUNG = (.014, .014, .015, .34, .3), (.52, .52, .53, .28, .60), (.46, .455, .445, .41, .14), (.62, .17, .015, .55, 0), (.05, .05, .055, .16, .2), (.86, .90, .96, .12, 0), (.55, .55, .56, .18, .9)
G.AD, G.AB, G.CAT, G.PELEK, G.SKALA, G.ZP, G.YP = AD, AB, CAT, PELEK, 392, -1.02, 1.045  # the functions of srgt.py read these: wear and the chart of the paint (pixels per metre, its upper left corner)
_lipat = G.lipat
def lipat(P, L, *a, lembut=38, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curved skin (see tools/xmax.py)
    lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T = np.array([np.array(v, float) * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
V3 = lambda *p: np.array(p, float)

def bangun():
    roda(AD, .2555, .186, .055, .040, 'roda_depan', 90); roda(AB, .262, .186, .070, .056, 'roda_belakang', 54)
    # one disc at the front and one at the rear, both on the right, on five arms
    for ax, xx, R, r, k in ((AD, -.066, .130, .096, .103), (AB, -.082, .115, .068, .076)):
        cakram(ax, xx, R, r, .0045, 40)
        for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (ax[1] + r_ * np.cos(a + b), ax[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(k, -.13), q(k, .13), q(.026, .5)]), -.032, xx + .0035, RANGKA, .002, 'dudukan')['roda'] = ax; c = q(k - .008, 0); putar((xx, c[1], c[0]), (-1, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax
    putar((-.034, *AD), (-1, 0, 0), [(0, .040), (.034, .036), (.038, .024), (.038, 1e-9)], RANGKA, 16, 'naf')['roda'] = AD
    depan(); lampu(); garpu(); kaca(); jam(); stang(); perisai(); samping(); badan(); jok(); lengan(); belakang()

# ---------- wheels: five groups of three spokes, the faces on the left side turned bright; a bright line round the rim on the right ----------
def roda(ax, R, RP, w, rw, nama, sudut):
    y, z = ax; i0 = len(out); k = 48; H = R - RP; n = 14; BAN = X.BAN
    prof = [(-rw, RP + .001), (-rw - .005, RP + .007)] + [(-w * a, RP + H * b) for a, b in ((1.02, .42), (1, .66), (.93, .80))]; tap = [(a * w, RP + H * b) for a, b in ((-.93, .80), (-.74, .90), (-.4, .975), (0, 1), (.4, .975), (.74, .90), (.93, .80))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    pel = [(-rw - .0005, RP - .012), (-rw + .010, RP - .019), (-rw + .016, RP - .023), (0, RP - .032), (rw - .016, RP - .023), (rw - .010, RP - .019), (rw + .0005, RP - .008)]; arahkan(ling(pel, PELEK), y, z, -1)
    arahkan(ling([(-rw, RP + .002), (-rw - .001, RP - .004)], POLES), y, z, 0); arahkan(ling([(-rw - .001, RP - .004), (-rw - .0005, RP - .007)], PELEK), y, z, 0); arahkan(ling([(-rw - .0005, RP - .007), (-rw, RP - .012)], POLES), y, z, 0); arahkan(ling([(rw, RP + .002), (rw + .001, RP - .008)], POLES), y, z, 0)
    putar((-.040, y, z), (1, 0, 0), [(0, 1e-9), (0, .030), (.006, .034), (.022, .036), (.062, .036), (.078, .032), (.084, .024), (.084, 1e-9)], PELEK, 14, nama)
    ti = lambda a, r, x=0.: np.array([x, y + r * np.sin(a), z + r * np.cos(a)]); r1 = RP - .017
    def bilah(e0, e1, b0, c0, b1, c1, terang=True):  # a spoke with an upright section and its turned face
        d = e1 - e0; q = np.cross(d / np.linalg.norm(d), [1., 0, 0]); q /= np.linalg.norm(q); kulit([[m_ + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .9), (-1, .9), (-1, -.4), (-.5, -1), (.5, -1), (1, -.4))] for m_, b, c in ((e0, b0, c0), (e1, b1, c1))], PELEK, nama)
        if terang: _isi(nama, [m_ + q * u * b * .92 + [c * .9 + .0006, 0, 0] for m_, b, c in ((e0, b0, c0), (e1, b1, c1)) for u in (1, -1)], [[0, 2, 1], [1, 2, 3]] if np.cross(e1 + q * b1 - e0 - q * b0, -2 * q)[0] > 0 else [[0, 1, 2], [1, 3, 2]], POLES)
    for i in range(5):
        a = np.radians(sudut + 72 * i); g = np.radians; m_ = ti(a, .094, .014); bilah(ti(a, .030, .010), m_, .013, .018, .017, .016)
        bilah(ti(a - g(4), .092, .014), ti(a - g(20), r1, .022), .0085, .0155, .0062, .013); bilah(ti(a + g(6), .080, .013), ti(a + g(18), r1, .022), .0085, .0155, .0062, .013)
        for s in (1, -1): bilah(ti(a + s * g(1.8), .092, .014), ti(a + s * g(1.6), r1, .022), .0030, .0155, .0036, .013)
    for p in out[i0:]: p['roda'] = ax

# ---------- front: painted wings, black nose with the light band ----------
W = dict(a=(.241, 1.007, .328), b=(.212, 1.024, .540), c=(.250, .998, .495), c2=(.251, 1.002, .343), d=(.201, .969, .596), f=(.164, .820, .710), e=(.121, .655, .789), T=(.094, .646, .796), h1=(.186, .789, .702), h0=(.262, .906, .384), g0=(.271, .885, .414), s3=(.250, .735, .670), D=(.257, .708, .632), k=(.265, .641, .521), n1=(.253, .832, .385), n2=(.266, .825, .412), C=(.258, .606, .499), B=(.195, .514, .565), Bi=(.217, .538, .555), ar=(.160, .644, .734), ari=(.170, .651, .727), am=(.180, .603, .681), ami=(.192, .616, .667), s1=(.147, .682, .769), s2=(.205, .738, .704), s4=(.247, .722, .676), sx=(.188, .717, .702))
def depan():
    o = (0, .80, .30)
    lipat(W, ['a b c c2', 'b d f h1 c', 'f T e h1', 'c2 c h1 h0', 'h0 h1 s2 s3 g0', 'h1 e s1 s2', 's3 s2 sx', 's2 s1 sx', 's1 s4 sx', 's4 s3 sx', 'g0 s3 s4 D', 'D s4 s1 e T ar ari ami', 'D ami Bi k', 'Bi B am ami', 'ami am ar ari', 'g0 D k', 'a c2 h0 n1', 'h0 g0 n2 n1', 'g0 k C n2', 'k Bi B C'], CAT, o, nama='sayap')
    # black nose: a raised frame that runs down from both sides of the screen, the band of light in it, the bezel of the lamps
    N = dict(b=(.209, 1.021, .539), d=(.198, .966, .594), lu0=(.185, .969, .610), lu1=(.086, .860, .738), lu2=(.066, .805, .769), l5=(.031, .786, .790), lc=(0, .787, .793), hr1=(.161, 1.037, .610), hr2=(.076, .891, .723), hr0=(0, .867, .767), hi1=(.150, 1.040, .612), hi2=(.074, .904, .722), hi0=(0, .882, .762), w1=(.080, .972, .688), w2=(.058, .979, .693), w0=(0, .946, .727), v0=(0, .925, .739), v02=(0, .904, .753), v1=(.069, .945, .712), v2=(.054, .914, .728), sw=(.166, 1.146, .528), q=(.190, 1.09, .535))
    lipat(N, ['b d lu0 hr1 q', 'lu0 lu1 hr2 hr1', ('lu1 lu2 l5 lc hr0 hr2', KILAP), 'hr1 hr2 hi2 hi1', 'hr2 hr0 hi0 hi2', ('sw hi1 w1', KILAP), ('hi1 hi2 v2 v1 w1', KILAP), ('w1 v1 v0 w0 w2', KILAP), ('hi2 hi0 v02 v2', KILAP), 'q hr1 hi1 sw'], PLASTIK, (0, .80, .35), utuh=True, b=.0022, lembut=20, nama='moncong')
    lipat(dict(a=(.1670, 1.157, .522), b=(.140, 1.116, .570), c=(.098, 1.034, .646), d=(.090, .990, .672), e=(.1665, 1.142, .526)), ['a b c d e'], HITAM, o, b=.001, tebal=.003, lapis=False, nama='moncong')
    s_ = lambda a, b, t: np.array(N[a]) * (1 - t) + np.array(N[b]) * t
    lipat(dict(a=N['v1'], b=N['v0'], c=N['v02'], d=N['v2']), ['a b c d'], (.10, .11, .13, .10, .2), o, utuh=True, b=.001, tebal=.004, nama='lampu'); m = lambda u, v: (s_('v1', 'v0', u) * (1 - v) + s_('v2', 'v02', u) * v) + [0, .0008, .0016]
    lipat(dict(a=m(.10, .22), b=m(1, .22) * [0, 1, 1], c=m(1, .80) * [0, 1, 1], d=m(.10, .80)), ['a b c d'], DRL, o, utuh=True, b=.001, tebal=.001, lapis=False, nama='lampu')
    lipat(dict(a=(.188, .950, .590), b=(.162, .820, .698), c=(.121, .657, .776), d=(.094, .648, .783), e=(.010, .658, .812), f=(.050, .800, .750)), ['a b c d e f'], HITAM, o, b=.001, tebal=.004, lapis=False, nama='dagu')
    # chin and the dark belly of the nose that runs back to the fork
    Q = dict(T=(.092, .648, .793), c0=(0, .656, .826), c1=(.034, .660, .815), c2=(.075, .672, .796), u0=(0, .632, .806), u1=(.050, .634, .800), t0=(.088, .640, .780), m0=(0, .566, .705), m1=(.070, .575, .690), p=(.150, .640, .725), p1=(.130, .600, .650), z0=(0, .52, .60), z1=(.10, .53, .60))
    lipat(Q, ['c0 c1 u1 u0', 'c1 c2 T t0 u1', ('u0 u1 m1 m0', KASAR), ('u1 t0 p p1 m1', KASAR), ('m0 m1 z1 z0', KASAR), ('m1 p1 z1', KASAR)], PLASTIK, (0, .70, .45), utuh=True, nama='dagu')
    baut([(s * .098, .632, .765) for s in (1, -1)], .006)
    kotak((0, .84, .50), (.26, .20, .22), 0, HITAM, .03, 'rongga'); kotak((0, .66, .46), (.26, .22, .08), -12, HITAM, .02, 'rongga'); kotak((0, .625, .505), (.41, .13, .05), 0, HITAM, .01, 'rongga')
    # black pods beside the screen with a dark mouth towards the rider
    H = dict(q1=(.196, 1.127, .540), q2=(.249, 1.123, .508), q3=(.271, 1.086, .502), q4=(.219, 1.030, .485), b=(.210, 1.026, .538), i=(.190, 1.09, .538), r1=(.196, 1.122, .470), r2=(.244, 1.118, .452), r3=(.264, 1.083, .448), r4=(.222, 1.022, .420), r5=(.185, 1.03, .425)); lipat(H, ['q1 q2 q3 q4 b i', 'q1 r1 r2 q2', 'q2 r2 r3 q3', 'q3 r3 r4 q4'], PLASTIK, (.205, 1.07, .47), b=.003, tebal=.006, nama='sayap_hitam')

def lampu():  # smoked tray, white light guide along the upper edge, projectors in the dark middle, clear ribbed wedge below, black centre piece with chevrons
    Q = {k: V3(*v) for k, v in dict(a=(.183, .966, .609), b=(.087, .859, .735), c=(.067, .805, .765), d=(.031, .783, .788), e=(.016, .668, .820), f=(.034, .665, .815), g=(.102, .701, .775), h=(.157, .812, .705), i=(.180, .925, .634)).items()}; o = (0, .82, .45)
    lipat({k: v + [.0, 0, -.010] for k, v in Q.items()}, ['a b c d e f g h i'], KILAP, o, b=.002, tebal=.02, nama='rim_lampu')
    A, B = np.array([Q[k] for k in 'abcd']), np.array([Q[k] for k in 'ihgf']); s_ = lambda P, s: np.array([np.interp(s, [0, .42, .76, 1], P[:, j]) for j in range(3)]); T = lambda s, t, d=0: s_(A, s) * (1 - t) + s_(B, s) * t + V3(0, .3, .95) * (.004 * np.sin(np.pi * s) - .004 + d)
    S = [.03, .17, .30, .43, .56, .68, .79, .90, .985]; H = lambda s: .20 + .16 * np.sin(np.pi * min(1, .10 + s))
    for i in range(8): a, b = S[i], S[i + 1]; lipat(dict(a=T(a, .02), b=T(b, .02), c=T(b, H(b)), d=T(a, H(a))), ['a b c d'], DRL if i > 1 else PUTIHL, o, b=.0003, tebal=.004, lapis=False, nama='lampu')
    lipat(dict(a=T(.05, .40, -.001), b=T(.20, .42, -.001), c=T(.33, .93, -.001), d=T(.20, .95, -.001)), ['a b c d'], (.30, .30, .31, .3, .3), o, b=.001, tebal=.003, lapis=False, nama='lampu')
    lipat(dict(a=T(.26, .42, -.005), b=T(.60, .42, -.005), c=T(.68, .92, -.005), d=T(.40, .92, -.005)), ['a b c d'], ABUG, o, b=.002, tebal=.004, lapis=False, nama='lampu')
    n = V3(.16, .12, .98); n /= np.linalg.norm(n)
    for s in (1, -1):
        for u, t, r in ((.40, .66, .0165), (.55, .68, .0165)): c = T(u, t, -.003) * [s, 1, 1]; m = n * [s, 1, 1]; putar(c, m, [(-.004, r * 1.2), (.004, r * 1.14), (.004, r), (.007, r * .8), (.009, 1e-9)], (.10, .11, .125, .06, .5), 14, 'lampu'); putar(c + m * .0062, m, [(0, r * .55), (.002, r * .3), (.002, 1e-9)], DRL, 8, 'lampu')
    for i in range(6): u0, u1 = .70 + .048 * i, .70 + .048 * (i + 1); d = -.0015 if i % 2 else .001; lipat(dict(a=T(u0, .42, d), b=T(u1, .42, d), c=T(u1, .97, d), d=T(u0, .97, d)), ['a b c d'], (.46, .48, .50, .10, .3) if i % 2 else (.66, .68, .70, .10, .2), o, b=.0005, tebal=.003, lapis=False, nama='lampu')
    # centre piece between the lamps
    C = dict(a0=(0, .786, .793), a=(.030, .784, .788), b=(.015, .668, .821), b0=(0, .664, .827)); lipat(C, ['a0 a b b0'], KILAP, o, utuh=True, b=.002, tebal=.006, nama='bilah_tengah')
    lipat(dict(a=(.031, .796, .792), b=(.031, .787, .793), c=(0, .780, .799), d=(0, .788, .798)), ['a b c d'], DRL, o, utuh=True, b=.0008, tebal=.003, lapis=False, nama='lampu')
    for y in (.752, .732, .712): z = .793 + (.786 - y) * .28; x = .015 + (y - .668) * .125; lipat(dict(a=(x, y + .008, z - .001), b=(x, y + .003, z), c=(0, y - .005, z + .003), d=(0, y, z + .002)), ['a b c d'], (.030, .031, .034, .3, .1), o, utuh=True, b=.0008, tebal=.003, lapis=False, nama='rusuk')

# ---------- fork like a motorcycle's under painted covers, mudguard ----------
def garpu():
    Z = lambda y: .797 + (AD[0] - y) * .50; L = lambda y, r, s: (s * .110, y, Z(y), r)
    for s in (1, -1):
        pipa([L(.72, .0165, s), L(.50, .0165, s)], TABUNG, 12, 'garpu'); pipa([L(.54, .021, s), L(.52, .0235, s), L(.32, .0215, s), L(.285, .0225, s), L(.236, .017, s)], RANGKA, 12, 'kaki_garpu'); lempeng(bulat([(.775, .285), (.832, .272), (.838, .240), (.805, .226), (.775, .240)], .010), s * .094, s * .128, RANGKA, .004, 'kaki_garpu'); putar((s * .128, *AD), (s, 0, 0), [(0, .0135), (.007, .0125), (.007, .006), (.003, .005), (.003, 1e-9)], BAJA, 8, 'as')
        baut([(s * .127, .238, .825)], .0065)
    y = .645; kulit([[(x, y + e, Z(y) - .5 * e + z) for x, z in bulat([(-.142, .024), (-.142, -.026), (-.06, -.050), (.06, -.050), (.142, -.026), (.142, .024), (.07, .008), (-.07, .008)], .016)] for e in (-.017, .017)], RANGKA, 'segitiga'); pipa([(0, .60, .610, .026), (0, 1.02, .405, .026)], RANGKA, 12, 'kepala'); pipa([(-.09, *AD, .009), (.09, *AD, .009)], BAJA, 8, 'as'); putar((.044, *AD), (1, 0, 0), [(0, .026), (.030, .026), (.032, .021), (.050, .020)], ALU, 14, 'as')
    # painted covers: a folded outer face, a narrow face towards the front, a tongue that bridges the mudguard; the lower bolt sits in a triangular step
    K = dict(fc1=(.107, .573, .716), fc2=(.084, .525, .812), fc3=(.156, .508, .632), fc4=(.148, .405, .683), fc5=(.137, .384, .738), P=(.133, .250, .824), fc6=(.112, .292, .858), cr0=(.143, .545, .689), cr1=(.146, .448, .752), cr2=(.147, .385, .781), cf1=(.124, .492, .806), cf2=(.127, .310, .842), fe=(.086, .45, .846), t1=(.066, .536, .715), t2=(.055, .523, .795))
    lipat(K, ['fc1 fc2 cf1 cr0', 'cr0 cf1 cf2 P cr2 cr1', 'fc1 cr0 fc3', 'fc3 cr0 cr1 fc5 fc4', 'cr1 cr2 P fc5', 'cf1 fc2 fe fc6 cf2', 'cf2 fc6 P', 'fc1 t1 t2 fc2'], CAT, (.04, .42, .73), b=.003, tebal=.006, nama='tutup_garpu')
    for a, b in (((.1475, .372, .786), (.1355, .352, .834)), ((.1475, .372, .786), (.1375, .268, .820)), ((.1355, .352, .834), (.1335, .300, .836))): [pipa([(s * a[0], a[1], a[2], .0016), (s * b[0], b[1], b[2], .0014)], (.030, .031, .031, .5, .1), 4, 'lipatan') for s in (1, -1)]
    for s in (1, -1):
        for x, y_, z in ((.1475, .457, .738), (.1395, .331, .812)): putar((s * x, y_, z), (s, 0, 0), [(-.002, .0145), (.002, .0140), (.002, .0100)], (.030, .031, .031, .4, .2), 12, 'baut'); putar((s * x, y_, z), (s, 0, 0), [(-.002, .0095), (.004, .0085), (.004, .0045), (.001, .004), (.001, 1e-9)], ALU, 8, 'baut')
    # caliper and its bracket behind the right leg, brake hose, sensor cable
    P = bulat([(.655, .345), (.700, .352), (.722, .300), (.712, .238), (.672, .222), (.645, .262)], .012); lempeng(P, -.052, -.098, RANGKA, .006, 'kaliper'); lempeng(bulat([(.690, .390), (.722, .390), (.765, .300), (.740, .245), (.705, .255)], .010), -.082, -.095, MESIN, .003, 'kaliper'); [putar((-.098, y_, z), (-1, 0, 0), [(0, .017), (.006, .016), (.008, .012), (.008, 1e-9)], MESIN, 12, 'kaliper') for y_, z in ((.305, .682), (.262, .682))]; baut([(-.095, .378, .708), (-.095, .305, .738), (-.095, .262, .728)], .0085, ALU)
    selang([(-.095, .335, .655), (-.125, .385, .630), (-.128, .455, .612), (-.112, .54, .600), (-.09, .62, .59)], .0048, KARET, 5); selang([(-.100, .27, .74), (-.118, .36, .672), (-.112, .47, .625), (-.108, .55, .612)], .0034, KARET, 4)
    sabuk(AD, 40, 196, 22, garis([(40, .279), (60, .286), (80, .290), (120, .283), (170, .272), (196, .268)]), garis([(40, .050), (44, .066), (50, .080), (75, .100), (110, .100), (150, .088), (180, .078), (196, .070)]), garis([(40, .010), (52, .040), (75, .062), (110, .06), (196, .045)]), KASAR, 'spatbor')
def sabuk(ax, q0, q1, n, rr, ww, dd, mat, nama):  # a trough round a wheel from angle q0 to q1: radius, half width, depth of its sides
    R = []; t = np.array([-1, -.97, -.84, -.62, -.33, 0, .33, .62, .84, .97, 1]); h = np.array([1, .52, .30, .14, .04, 0, .04, .14, .30, .52, 1])
    for q in np.linspace(q0, q1, n): a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, ax[0] + g * np.sin(a), ax[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
    kulit(R, mat, nama)

# ---------- screen: its frame (the pane itself is KACA_ASLI in modif.js), the hood behind it ----------
ATAS = [(0, 1.300, .492), (.050, 1.299, .490), (.092, 1.294, .485), (.117, 1.281, .479), (.131, 1.245, .487), (.146, 1.205, .502), (.158, 1.175, .515), (.166, 1.150, .527)]
BAWAH = [(0, .950, .728), (.030, .963, .712), (.058, .982, .694), (.080, .976, .690), (.110, 1.030, .640), (.138, 1.085, .586), (.158, 1.125, .546)]
def kaca():
    m = lambda L: [(-x, y, z) for x, y, z in L[:0:-1]] + L
    pipa([(*p, .0026) for p in kurva(m(ATAS), 2)], (.055, .060, .066, .12, .1), 5, 'kaca')
    # hood round the instrument: two peaks, a round brow over the dial between them
    V = dict(a=(.108, 1.176, .500), g=(.168, 1.112, .520), a1=(.050, 1.140, .520), f=(0, 1.142, .520), d=(.106, 1.130, .420), e=(.054, 1.108, .425), f1=(0, 1.112, .425), l=(.160, 1.075, .400), g1=(.176, 1.070, .500), i=(.140, 1.04, .620), j=(0, .985, .680), k=(.070, 1.000, .672), x=(.180, 1.03, .40))
    lipat(V, ['a d e a1', 'a1 e f1 f', 'a g l d', ('g g1 x l', KASAR), ('a a1 k i', KASAR), ('a1 f j k', KASAR), ('a i g', KASAR), ('g i g1', KASAR)], PLASTIK, (0, 1.05, .52), utuh=True, b=.0025, nama='topi_jam', belakang=PLASTIK)
    G_ = dict(a=(.168, 1.112, .520), b=(.196, 1.09, .47), c=(.182, 1.025, .40), d=(.170, 1.07, .40), e=(.225, 1.022, .42), f=(.215, 1.03, .50)); lipat(G_, ['a b c d', 'b f e c'], KASAR, (.1, 1.0, .45), nama='geladak')

def jam():  # one round dial in the middle, a display at its left, a dark panel with small lamps at its right
    n = V3(0, .80, -.60); n /= np.linalg.norm(n); o = V3(0, 1.052, .430); u, v = V3(-1, 0, 0), V3(0, .60, .80); T = lambda a, b, h=0: o + u * a + v * b + n * h
    Q = lambda k, h: [T(a * k, b * k, h) for a, b in ((-.150, .030), (-.112, .062), (-.050, .050), (.050, .050), (.112, .062), (.150, .030), (.128, -.040), (.050, -.056), (-.050, -.056), (-.128, -.040))]; kulit([Q(.9, -.05), Q(1.02, -.02), Q(1.02, .004), Q(.97, .004), Q(.95, -.004)], PLASTIK, 'jam'); kulit([Q(.96, -.010), Q(.96, -.0035)], (.014, .014, .015, .5, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; kotak_ = lambda L, mt, h: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); PUT, BIRU, MRH = (.62, .66, .74, .5, 0), (.12, .34, .62, .5, 0), (.70, .04, .03, .5, 0)
    putar(T(0, 0, -.006), n, [(0, .0555), (.014, .0545), (.017, .0520), (.016, .0485), (.0065, .0470), (.0065, 1e-9)], KASAR, 30, 'jam'); putar(T(0, 0, .0006), n, [(0, .0468), (.0004, 1e-9)], (.012, .012, .014, .45, 0), 28, 'jam')
    g = np.linspace(-2.15, 2.15, 31); r = .0445; busur = lambda q0, q1, a, b, mt: gores([(q * np.sin(w), q * np.cos(w)) for w in np.linspace(a, b, 15) for q in (q0, q1)], [t for i in range(14) for t in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])], mt, .0020)
    busur(r * .95, r * .98, -2.15, 1.35, PUT); busur(r * .93, r * .98, 1.35, 2.15, MRH); busur(r * .60, r * .625, -2.15, 1.6, BIRU)
    gores([(q * np.sin(b + d), q * np.cos(b + d)) for i, b in enumerate(g) for q, d in ((r * (.82 if i % 4 == 0 else .89), -.013), (r * .96, -.013), (r * .96, .013), (r * (.82 if i % 4 == 0 else .89), .013))], kisi(31), PUT, .0024)
    for i in range(0, 9): b = -2.15 + 4.3 * i / 8; c = V3(np.sin(b), np.cos(b), 0)[:2] * r * .72; kotak_([(c[0] - .0030, c[1] - .0016, c[0] - .0004, c[1] + .0016), (c[0] + .0006, c[1] - .0016, c[0] + .0030, c[1] + .0016)], PUT, .0022)
    j = -2.05; d = V3(np.sin(j), np.cos(j), 0)[:2]; e = V3(d[1], -d[0], 0)[:2]; gores([-d * .009 - e * .0017, d * r * .86 - e * .0006, d * r * .86 + e * .0006, -d * .009 + e * .0017], kisi(1), (.80, .82, .84, .5, 0), .0036); gores([.0062 * V3(np.sin(q), np.cos(q), 0)[:2] for q in np.arange(10) * np.pi / 5], [[0, i, i + 1] for i in range(1, 9)], (.05, .05, .055, .4, 0), .0042)
    kotak_([(-.008, -.022, -.001, -.0195), (.001, -.022, .008, -.0195)], PUT, .0022); [putar(T(s * .011, -.034, .0008), n, [(0, .0062), (.004, .0060), (.005, .004), (.005, 1e-9)], KILAP, 10, 'jam') for s in (1, -1)]
    # display at the left (the rider's left is u < 0)
    kotak_([(-.124, -.030, -.060, .030)], (.012, .016, .022, .3, 0), -.0025); B = (.16, .50, .85, .5, 0)
    kotak_([(-.112, .022 , -.106, .0235), (-.102, .022, -.096, .0235), (-.092, .022, -.086, .0235), (-.082, .022, -.077, .0235), (-.116, .013, -.077, .0142), (-.116, -.003, -.077, -.0018), (-.104, .003, -.101, .010), (-.099, .003, -.093, .0045), (-.099, .0087, -.093, .010), (-.0945, .0045, -.093, .0087), (-.090, .003, -.084, .0045), (-.090, .0087, -.084, .010), (-.094, -.013, -.0925, -.006), (-.090, -.013, -.084, -.0115), (-.090, -.0075, -.084, -.006), (-.086, -.013, -.0845, -.006), (-.084, -.025, -.078, -.0235), (-.084, -.0195, -.078, -.018), (-.076, -.025, -.070, -.0235), (-.0715, -.025, -.070, -.018)] + [(-.0715 + .0004 * i, -.012 + .0055 * i, -.0655 + .0004 * i, -.0080 + .0055 * i) for i in range(6)], B, -.0018)
    kotak_([(.062, -.030, .124, .030)], (.013, .013, .014, .3, 0), -.0025); kotak_([(.074, .004, .080, .010), (.088, .004, .094, .010), (.110, -.002, .116, .003), (.076, -.012, .100, -.007)], (.11, .115, .12, .5, 0), -.0018); kotak_([(.076, -.024, .084, -.019)], (.03, .45, .12, .5, 0), -.0018)

# ---------- handlebar: grips, switches, cups and levers of the donor under a wide cover ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: RANGKA, 111: RANGKA, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DY, DZ = .052, .056
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156 + DY, P[:, 2] - (.060 if s > 0 else .068) + DZ]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        A = V3(s * .334, 1.049 + DY, .1525 + DZ); t = V3(s, 0, -.47); t /= np.linalg.norm(t)
        pipa([(s * .345, 1.049 + DY, .147 + DZ, .0112), (s * .235, 1.046 + DY, .199 + DZ, .0112), (s * .150, 1.085, .285, .0112)], RANGKA, 9, 'stang'); putar(A, t, [(0, .0172), (.002, .0178), (.014, .0168), (.036, .0162), (.046, .0150), (.050, .0115), (.050, .005), (.046, .0045), (.046, 1e-9)], (.50, .50, .51, .30, .75), 16, 'ujung_stang'); pipa([(s * .247, 1.0465 + DY, .193 + DZ, .0165), (s * .334, 1.049 + DY, .1525 + DZ, .0165)], KARET, 10, 'gagang')
        for a in range(5): q = a * 2 * np.pi / 5; w = V3(0, 1, 0); g = np.cross(t, w); e = w * np.cos(q) + g * np.sin(q); p0, p1 = V3(s * .258, 1.0468 + DY, .1875 + DZ) + e * .0168, A - t * .008 + e * .0168; pipa([(*p0, .0016), (*p1, .0016)], KASAR, 4, 'gagang')
        kotak((s * .205, 1.118, .266), (.030, .014, .020), -20, (.42, .02, .015, .4, 0) if s < 0 else (.05, .05, .052, .5, 0), .003, 'sakelar')
        # mirrors: thin bent stems, six-cornered heads that rise outwards
        pipa([(s * .204, 1.130, .300, .0115), (s * .204, 1.160, .298, .0100), (s * .2045, 1.166, .2975, .0070)], KARET, 10, 'spion'); selang([(s * .2045, 1.160, .298), (s * .206, 1.188, .294), (s * .222, 1.208, .286), (s * .276, 1.249, .262)], .0052, RANGKA, 7, 3); pipa([(s * .256, 1.234, .271, .0070), (s * .284, 1.255, .258, .0100)], KARET, 8, 'spion')
        P = np.array([(.271, 1.262, .266), (.325, 1.310, .252), (.411, 1.304, .213), (.399, 1.262, .211), (.343, 1.224, .231), (.284, 1.232, .256)]) * [s, 1, 1]; c = P.mean(0); m = np.cross(P[1] - P[4], P[3] - P[0]); m /= np.linalg.norm(m); m *= -np.sign(m[2]); P = P - np.outer((P - c) @ m, m); ex = V3(s, 0, 0); ex = ex - m * (ex @ m); ex /= np.linalg.norm(ex); ey = np.cross(m, ex); ey *= np.sign(ey[1]); B = np.array(bulat([((p - c) @ ex, (p - c) @ ey) for p in P], .010, 3)); O = lambda k, dn, g=0, h=0: [c + ex * (a * k + g) + ey * (b * k + h) + m * dn for a, b in B]
        kulit([O(.22, -.044, -.016, -.004), O(.62, -.036, -.010), O(.92, -.016), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin')
        selang([(s * .195, 1.075, .310), (s * .160, 1.035, .325), (s * .110, .985, .350), (s * .06, .92, .39)], .0060, KARET, 5); selang([(s * .205, 1.068, .295), (s * .180, 1.020, .310), (s * .130, .980, .335), (s * .07, .90, .39)], .0045, KARET, 5)
    # cover: two arms with a broad light-catching facet on top, dropping to a block in the middle
    C = dict(a=(.190, 1.144, .286), a1=(.135, 1.143, .291), b=(.190, 1.116, .250), b1=(.139, 1.119, .258), c=(.186, 1.052, .258), cc=(.152, 1.042, .262), d=(.037, 1.079, .332), e=(.031, 1.041, .294), f=(.036, .980, .306), g=(.186, 1.128, .338), h=(.130, 1.130, .348), i=(.040, 1.070, .376), j=(.180, 1.052, .322), k=(.050, .984, .362), d0=(0, 1.076, .333), e0=(0, 1.036, .294), f0=(0, .975, .305), i0=(0, 1.068, .377), k0=(0, .980, .363))
    lipat(C, ['a a1 b1 b', 'a1 d e b1', 'b b1 cc c', 'b1 e f cc', 'd d0 e0 e', 'e e0 f0 f', ('a1 a g h', PLASTIK), 'a1 h i d', 'd i i0 d0', ('c cc j', KASAR), ('cc f k j', KASAR), ('f f0 k0 k', KASAR), ('g j k i h', KASAR), ('i k k0 i0', KASAR), 'a b c j g'], PLASTIK, (0, 1.05, .32), utuh=True, b=.004, lembut=20, nama='tutup_stang')
    lipat(dict(a=(.130, 1.1425, .2905), b=(.0365, 1.0800, .3315), c=(.0315, 1.0470, .2945), d=(.134, 1.1215, .2590)), ['a b c d'], (.040, .040, .042, .36, .2), (0, 1.05, .32), b=.002, tebal=.002, lapis=False, nama='tutup_stang'); lipat(dict(a=(.0355, 1.0805, .3325), b=(.0305, 1.0445, .2925), c=(0, 1.0385, .2925), d=(0, 1.0775, .3335)), ['a b c d'], (.040, .040, .042, .36, .2), (0, 1.05, .32), utuh=True, b=.002, tebal=.002, lapis=False, nama='tutup_stang')
    putar((0, 1.013, .2995), (0, .1, -1), [(-.004, .0062), (.003, .0058), (.003, .004), (.001, .0035), (.001, 1e-9)], KARET, 8, 'baut')

# ---------- leg shield with two compartments, key block, tunnel, floor, intake behind the front wheel ----------
def perisai():
    P = dict(a=(.238, 1.004, .326), rn=(.250, .832, .380), r2=(.262, .823, .405), C=(.254, .606, .494), C1=(.250, .606, .540), r1=(.260, .823, .445), G1=(.221, .998, .314), G2=(.216, .785, .381), G3=(.152, .701, .386), G4=(.120, .722, .312), p1=(.107, .952, .312), p2=(.090, .810, .326), p3=(.070, .775, .330), p0=(0, .765, .334), t0=(0, .975, .325), q=(.232, .619, .490), kn=(.189, .574, .470), tA=(0, .722, .374), g1=(.120, 1.000, .345), g0=(0, 1.000, .345), dk=(.170, 1.000, .43), dk2=(.215, 1.004, .43), b=(.212, 1.020, .530))
    lipat(P, [('a G1 G2 rn', KASAR), ('rn G2 r2', KASAR), 'r2 G2 q C', 'q kn C', ('r2 C C1 r1', KASAR), 'G2 G3 kn q', 'G1 p1 p2 G4 G3 G2', 'p2 p3 G4', 'p3 p0 tA G4', 'G4 tA G3', ('p1 t0 p0 p3 p2', KASAR), ('G1 g1 p1', KASAR), ('p1 g1 g0 t0', KASAR), ('a dk2 dk g1 G1', KASAR), ('a b dk2', KASAR)], PLASTIK, (0, .80, .62), utuh=True, b=.0025, lembut=30, nama='perisai')
    for s in (1, -1):
        L = [(.219, .985, .3155), (.2145, .795, .3745), (.170, .722, .3755), (.110, .742, .3125), (.096, .815, .3215), (.110, .945, .3095)]; pipa([(s * x, y, z - .0010, .0017) for x, y, z in kurva(L + L[:1], 2)], HITAM, 3, 'celah'); putar((s * .168, .930, .3150), (0, .24, -1), [(-.004, .0125), (.0012, .0120), (.0012, .0100), (.0002, .0095), (.0002, 1e-9)], KASAR, 16, 'laci')
        lipat(dict(a=(s * .240, .800, .3935), b=(s * .257, .796, .4085), c=(s * .250, .730, .4355)), ['a b c'], HITAM, (0, .7, .6), sisi=(1,), b=.001, tebal=.001, lapis=False, nama='celah')
    # key block: a rounded shield that stands out, the lock in a pocket with a chromed face, a small label without words
    B = [(-.098, .092), (-.090, -.06), (-.062, -.100), (.062, -.100), (.090, -.06), (.098, .092)]; K = lambda k, z: [(x * k, .872 + y * k, z + (.92 - (.872 + y * k)) * -.10) for x, y in bulat(B, .028, 3)]; kulit([K(1.03, .325), K(1.0, .292), K(.95, .285), K(.93, .287)], PLASTIK, 'kunci')
    lipat(dict(a=(-.045, .945, .2775), b=(.045, .945, .2775), c=(.045, .885, .2840), d=(-.045, .885, .2840)), ['a b c d'], HITAM, (0, .9, .5), sisi=(1,), b=.003, tebal=.002, lapis=False, nama='kunci'); c = V3(.010, .916, .280); n = V3(0, .10, -1.); lipat(dict(a=(-.022, .940, .2745), b=(.034, .940, .2745), c=(.034, .892, .2795), d=(-.022, .892, .2795)), ['a b c d'], (.42, .42, .43, .28, .7), (0, .9, .5), sisi=(1,), b=.002, tebal=.003, lapis=False, nama='kunci'); putar(c + n * .003, n, [(0, .0130), (.006, .0125), (.008, .010), (.008, 1e-9)], KILAP, 16, 'kunci'); kotak(c + n * .014, (.005, .020, .012), 6, ALU, .001, 'kunci'); kotak(c + n * .024 + [0, -.020, 0], (.012, .034, .007), 6, KARET, .003, 'kunci'); putar((-.012, .915, .2775), n, [(0, .0045), (.003, .004), (.003, 1e-9)], BAJA, 8, 'kunci')
    kotak((0, .845, .2862), (.056, .040, .0012), 6, (.030, .030, .032, .3, 0), .0003, 'kunci'); [kotak((x, .853, .2844), (.012, .012, .001), 6, (.10, .20, .42, .4, 0), .0003, 'kunci') for x in (-.018, -.003)]; [kotak((x, y, .2852 + (.845 - y) * .1), (.013, .0035, .001), 6, (.35, .35, .36, .4, 0), .0003, 'kunci') for x, y in ((.016, .853), (-.013, .836), (.012, .836))]
    # tunnel: a lid down the middle between two sloping cheeks, the dip in front of the seat, the pedestal under it
    T = dict(A=(0, .728, .372), k1=(.146, .697, .392), l1=(.058, .727, .372), B=(0, .563, .242), l2=(.058, .562, .242), t=(.130, .538, .240), kn=(.189, .574, .474), f3=(.168, .496, .323), D=(0, .565, .180), d=(.058, .565, .180), I=(.121, .563, .162), E=(0, .640, .150), e=(.062, .640, .150), e2=(.080, .640, .05), i2=(.140, .588, .05))
    lipat(T, ['A l1 l2 B', 'l1 k1 t l2', 'k1 kn f3 t', 'B l2 d D', 'l2 t I d', ('D d e E', KASAR), ('d I i2 e2 e', KASAR)], PLASTIK, (0, .45, .35), utuh=True, lembut=22, nama='terowongan')
    for s in (1, -1): pipa([(s * .058, .7285, .3705, .0018), (s * .058, .5635, .2405, .0018), (s * .058, .5665, .185, .0018)], HITAM, 3, 'celah')
    # cheeks beside the radiator and the grille between them, a horn on each side
    Q = dict(C=(.255, .604, .497), B=(.192, .513, .563), u=(.198, .447, .492), N2=(.149, .295, .466), N=(.107, .219, .460), si=(.222, .361, .428), M=(.256, .478, .386), kn=(.190, .572, .472), f3=(.170, .494, .325), Mr=(.262, .458, .370), kf=(.153, .423, .319))
    lipat(Q, ['C B u N2 si M', 'C M Mr kf f3 kn', ('N2 N si', KASAR)], PLASTIK, (.05, .42, .35), nama='pipi')
    F_ = dict(B=(.188, .512, .560), u=(.194, .447, .490), N2=(.146, .295, .464), N=(.104, .217, .458), b0=(0, .60, .515), b1=(.120, .59, .530), c1=(.105, .455, .488), c0=(0, .455, .488), d1=(.095, .272, .462), d0=(0, .272, .462), n0=(0, .200, .455), ax=(.165, .600, .600)); lipat(F_, [('ax B u c1 b1', KASAR), 'u N2 d1 c1', 'N2 N n0 d0 d1', ('b1 c1 c0 b0', KASAR), ('c1 d1 d0 c0', HITAM)], PLASTIK, (0, .45, .25), utuh=True, nama='dinding_depan')
    for i in range(9): y = .285 + .0195 * i; kulit([[(x, y - .006 * abs(x / .1) ** 2 * 1.6 + e, .452 + .10 * (y - .27) + .012 * (1 - (x / .1) ** 2) + f) for e, f in ((-.0045, -.010), (-.0035, .006), (.002, .010), (.0045, -.010))] for x in np.linspace(-.099, .099, 7)], PLASTIK, 'kisi')
    for s in (1, -1): putar((s * .118, .515, .510), (s * .25, -.05, 1), [(-.02, .034), (.012, .034), (.018, .030), (.018, .022), (.012, .020), (.012, .010), (.020, .009), (.020, 1e-9)], KILAP, 20, 'klakson'); putar((s * .1235, .514, .531), (s * .25, -.05, 1), [(-.002, .006), (.003, .0055), (.003, 1e-9)], ALU, 8, 'klakson')

# ---------- sides: painted sweep, black side cover with the long slot, floor boards, silver blade, belly ----------
def samping():
    S = dict(H=(.222, .666, -.271), H2=(.216, .632, -.244), J=(.152, .540, .092), I=(.121, .564, .162), s1=(.184, .684, -.156)); lipat(S, ['H s1 I J', 'H J H2'], CAT, (0, .48, .0), nama='sapuan')
    o = (0, .50, .05)
    K = dict(H=(.217, .664, -.268), H2=(.214, .630, -.244), J=(.150, .539, .092), I=(.119, .562, .162), t=(.129, .536, .240), f3=(.168, .494, .323), f2=(.137, .442, .243), f1=(.200, .549, -.164), s1=(.180, .682, -.156), g=(.186, .553, -.187))
    lipat(K, ['H2 J I t f3 f2 f1', 'H2 f1 g'], PLASTIK, o, nama='tutup_samping')
    lipat(dict(a=(.216, .666, -.268), b=(.180, .682, -.156), c=(.119, .562, .162), d=(.090, .600, .150), e=(.140, .700, -.150), f=(.170, .720, -.270)), ['a b e f', 'b c d e'], KASAR, (0, .55, -.1), nama='sapuan_dalam')
    # below the slot: wall, floor, step at the front
    B = dict(f1=(.196, .540, -.166), f2=(.133, .432, .242), kf=(.151, .423, .317), fi=(.166, .366, .343), fr=(.188, .425, -.135), l1=(.253, .352, .350), l2=(.227, .414, -.132), Mr=(.262, .457, .369), o2=(.258, .312, .326), ku=(.253, .352, .009), K=(.214, .406, -.197), f3=(.166, .492, .322), g=(.184, .545, -.189), k0=(.200, .455, -.212))
    lipat(B, ['f1 f2 kf fi fr', ('fi l1 l2 fr', KASAR), ('kf Mr l1 fi', KASAR), 'l2 l1 o2 ku K', ('f2 f3 kf', KASAR), 'g f1 fr l2 K k0'], PLASTIK, (.24, .60, .10), nama='pijakan_kaki', lembut=20)
    for s in (1, -1): pipa([(s * .1975, .5475, -.166, .0042), (s * .136, .4405, .240, .0042), (s * .166, .4935, .321, .0036)], HITAM, 5, 'celah'); putar((s * .146, .475, .180), (s, .1, .1), [(-.004, .0085), (.0025, .008), (.0025, .006), (0, .0055), (0, 1e-9)], KILAP, 12, 'baut')
    fl = lambda u, v, d=0: (V3(.166, .366, .343) * (1 - u) + V3(.188, .425, -.135) * u) * (1 - v) + (V3(.253, .352, .350) * (1 - u) + V3(.227, .414, -.132) * u) * v + [0, d, 0]
    for i in range(4): v = .24 + .19 * i; lipat(dict(a=fl(.10, v, .003), b=fl(.10, v + .07, .003), c=fl(.86, v + .07, .003), d=fl(.86, v, .003)), ['a b c d'], KARET, (.2, .2, .15), b=.001, tebal=.004, lapis=False, nama='karet_kaki')
    # rear side cover under the tail with the bracket of the folded foot rest
    R = dict(Gb=(.194, .597, -.532), H2=(.213, .630, -.246), rk=(.234, .622, -.330), g=(.190, .553, -.187), f0=(.216, .520, -.232), a1=(.172, .455, -.312), a0=(.170, .592, -.545), k0=(.202, .455, -.212), K=(.214, .404, -.198), L=(.202, .266, -.102), z=(.156, .212, -.185), y=(.165, .330, -.235))
    lipat(R, ['a0 Gb rk f0 a1', 'rk H2 g f0', 'f0 g k0 K y a1', 'K L z y'], PLASTIK, (0, .42, -.2), nama='tutup_belakang')
    for s in (1, -1):
        balok([(.276, .566, -.320, .0085, .012), (.275, .520, -.286, .0100, .014), (.268, .474, -.250, .0110, .015)], SILVER, 'pijakan_belakang', (s,)); [kotak((s * .2850, .555 - .017 * i, -.311 + .013 * i), (.003, .004, .014), -40, KARET, .001, 'pijakan_belakang') for i in range(5)]; kotak((s * .246, .464, -.240), (.050, .036, .038), 35, RANGKA, .005, 'pijakan_belakang'); putar((s * .268, .463, -.238), (s, 0, 0), [(0, .010), (.006, .009), (.006, 1e-9)], BAJA, 8, 'baut'); baut([(s * .214, .425, -.176)], .006)
    # silver blade: rail along the floor, an upright horn before the feet, a triangular dent where they meet
    A = dict(M=(.258, .478, .384), Mr=(.264, .458, .368), si=(.225, .361, .427), N2=(.151, .295, .467), N=(.109, .217, .461), N3=(.112, .210, .438), nb=(.146, .225, .300), L2=(.203, .278, .047), L=(.204, .267, -.102), K=(.217, .404, -.197), ku=(.255, .351, .009), kl=(.240, .317, .019), o2=(.260, .311, .325), oi=(.263, .338, .367), O=(.261, .324, .381), o3=(.253, .289, .317), r1=(.243, .310, .381), r2=(.249, .282, .326), r3=(.196, .268, .410), rx=(.212, .286, .366))
    lipat(A, ['K ku kl L', 'L kl L2', 'ku o2 o3 kl', 'kl o3 nb L2', 'o2 oi O o3', 'oi Mr M si O', 'O si N2 N N3 r3 r1', 'r3 N3 nb o3 r2', 'O r1 r2 o3', ('r1 r3 rx', (.16, .16, .165, .4, .5)), ('r3 r2 rx', SILVER), ('r2 r1 rx', (.16, .16, .165, .4, .5))], SILVER, (0, .32, .05), nama='bilah', lembut=16)
    B = dict(L=(.200, .265, -.102), L2=(.199, .276, .047), nb=(.142, .223, .300), N3=(.108, .208, .438), z=(.155, .211, -.185), y=(.140, .188, .10), x=(.100, .178, .330), n=(.085, .205, .455), z0=(0, .205, -.185), y0=(0, .186, .10), x0=(0, .176, .330), n0=(0, .200, .455)); lipat(B, ['L L2 y z', 'L2 nb x y', 'nb N3 n x', ('z y y0 z0', KASAR), ('y x x0 y0', KASAR), ('x n n0 x0', KASAR)], KASAR, (0, .32, .05), utuh=True, nama='perut')
    kotak((0, .40, .05), (.24, .26, .46), 0, HITAM, .02, 'rongga'); kotak((0, .56, -.10), (.24, .10, .30), 0, HITAM, .02, 'rongga'); kotak((0, .33, -.22), (.28, .20, .10), 0, HITAM, .02, 'rongga')

# ---------- tail: painted flank, lamps, beak, tray, plate holder, grab rails ----------
def badan():
    o = (0, .72, -.45)
    E = dict(A1=(.157, .937, -.844), gr=(.215, .840, -.546), tu=(.243, .763, -.367), u=(.212, .884, -.690), H=(.226, .668, -.272), H2=(.221, .630, -.244), e2=(.268, .724, -.411), e3=(.268, .668, -.397), e4=(.258, .648, -.491), m=(.254, .786, -.610), tc1=(.168, .840, -.809), tc2=(.242, .608, -.477), G=(.200, .598, -.536), n2=(.168, .688, -.664), n=(.181, .702, -.674), n3=(.172, .771, -.797), la=(.142, .793, -.808), L5=(.160, .866, -.821))
    lipat(E, ['A1 u m', 'u gr e2 m', 'gr tu e2', 'tu H H2 e3 e2', 'A1 m tc1 L5', 'e2 e3 e4 m', 'm e4 tc2 tc1', 'H2 tc2 e4 e3', 'tc1 tc2 G n2 n n3 la L5'], CAT, o, nama='ekor_cat', lembut=48)
    for s in (1, -1): pipa([(s * x, y, z, .0016) for x, y, z in ((.2475, .800, -.500), (.2690, .720, -.418), (.2690, .670, -.402), (.2590, .6495, -.490))], (.030, .031, .031, .5, .1), 4, 'lipatan')
    K = dict(c0=(0, .986, -.944), c1=(.090, .982, -.938), c2=(.137, .968, -.920), A1=(.157, .937, -.844), s2=(.150, .930, -.740), s1=(.112, .978, -.830), s0=(0, 1.000, -.850), r0=(0, .976, -.957), r1=(.092, .970, -.950), lt=(.118, .963, -.930)); lipat(K, ['c0 c1 s1 s0', 'c1 c2 A1 s2 s1', ('c0 r0 r1 c1', KASAR), ('c1 r1 lt c2', KASAR)], CAT, o, utuh=True, nama='topi_ekor')
    # lamps: red glass that wraps the corner, a clear ribbed field in it
    M = dict(lt=(.117, .961, -.931), A1=(.156, .934, -.846), L6=(.128, .911, -.897), L5=(.161, .863, -.823), la=(.142, .794, -.810), L3=(.061, .842, -.888), L2=(.039, .942, -.966), L1=(.058, .964, -.944), p1=(.082, .904, -.931), p2=(.094, .862, -.892), p3=(.136, .818, -.834))
    lipat(M, ['lt L1 L2 p1 L6 A1', 'L2 L3 la p3 p2 p1', 'p3 la L5', ('p1 p2 p3 L5 L6', (.36, .30, .29, .12, .15)), ('A1 L6 L5', CAT)], MERAH, o, b=.0018, tebal=.004, nama='lampu_belakang', belakang=HITAM, lembut=14); m = {k: V3(*v) for k, v in M.items()}; n = V3(.35, .25, -.9); n /= np.linalg.norm(n)
    q = lambda u, v, d=.0014: (m['p1'] * (1 - u) + m['L6'] * u) * (1 - v) + (m['p2'] * (1 - u) + m['p3'] * u) * v + n * d
    for i in range(5): v = .10 + .18 * i; lipat(dict(a=q(.10, v), b=q(.92, v), c=q(.92, v + .07), d=q(.10, v + .07)), ['a b c d'], (.10, .09, .09, .2, .3), o, b=.0005, tebal=.001, lapis=False, nama='lampu_belakang')
    g = lambda *L: [lipat(dict(a=a, b=b, c=b + V3(0, -.006, 0), d=a + V3(0, -.006, 0)), ['a b c d'], (.86, .10, .07, .12, 0), o, b=.0006, tebal=.001, lapis=False, nama='lampu_belakang') for a, b in zip(L, L[1:])]; d = n * .0045
    g(m['L1'] * .75 + m['L2'] * .25 + d + [.006, -.006, 0], m['L1'] * .1 + m['A1'] * .75 + m['L6'] * .15 + d); w = lambda a, b, t: m[a] * (1 - t) + m[b] * t
    lipat(dict(a=w('L2', 'p1', .28) + d, b=w('L2', 'p1', .42) + d, c=w('L3', 'p2', .42) + d, d=w('L3', 'p2', .28) + d), ['a b c d'], (.80, .07, .05, .12, 0), o, b=.0006, tebal=.001, lapis=False, nama='lampu_belakang'); lipat(dict(a=w('L3', 'p2', .28) + d, b=w('L3', 'p2', .42) + d, c=w('la', 'p3', .50) + d, d=w('la', 'p3', .20) + d), ['a b c d'], (.80, .07, .05, .12, 0), o, b=.0006, tebal=.001, lapis=False, nama='lampu_belakang')
    C = dict(r0=(0, .975, -.955), L1=(.057, .964, -.942), L2=(.038, .941, -.963), L3=(.059, .842, -.886), i=(.024, .930, -.930), j=(.030, .846, -.868), i0=(0, .930, -.930), j0=(0, .846, -.868), r1=(.092, .969, -.948)); lipat(C, ['r0 r1 L1 L2 i i0', 'L2 L3 j i', 'i j j0 i0'], KILAP, (0, .85, -.60), utuh=True, b=.002, nama='sela_lampu')
    # black beak under the lamps, tray below it
    P = dict(t0=(0, .800, -1.026), t1=(.050, .798, -1.016), s=(.118, .782, -.910), la=(.143, .792, -.806), L3=(.060, .842, -.884), j=(0, .845, -.868), u0=(0, .780, -1.022), u1=(.048, .778, -1.012), v=(.120, .758, -.900), n3=(.170, .769, -.795), n=(.179, .700, -.672), w=(.150, .690, -.690), w0=(0, .745, -.90), w1=(.085, .742, -.90), G=(.194, .597, -.532), x=(.166, .592, -.545), y=(.150, .455, -.315), y0=(0, .555, -.330), x0=(0, .665, -.560), xm=(.100, .665, -.560), ym=(.100, .555, -.330))
    lipat(P, ['t0 t1 s L3 j', 's la L3', 't0 u0 u1 t1', 't1 u1 v s', 's v n3 la', 'v w n n3', ('u0 w0 w1 v u1', KASAR), ('v w1 w', KASAR), 'n w x G', ('w0 x0 xm w1', KASAR), ('w1 xm x w', KASAR), ('x0 y0 ym xm', KASAR), ('xm ym y x', KASAR)], PLASTIK, (0, .80, -.65), utuh=True, b=.003, nama='buntut', lembut=24)
    kotak((0, .770, -.995), (.050, .012, .030), 0, KASAR, .003, 'lampu_pelat'); kotak((0, .7625, -.996), (.036, .004, .020), 0, (.62, .66, .72, .2, 0), .001, 'lampu_pelat')
    kotak((0, .7455, -.994), (.100, .036, .012), -14, PLASTIK, .003, 'mata_kucing'); kotak((0, .7455, -1.000), (.086, .026, .010), -14, MERAH, .002, 'mata_kucing')
    H = dict(a0=(0, .757, -.965), a=(.084, .753, -.985), b=(.137, .717, -.953), c=(.133, .683, -.990), d=(.108, .655, -1.012), m0=(0, .640, -1.045), e=(.068, .510, -1.118), f=(.056, .487, -1.138), f0=(0, .466, -1.148), b2=(.125, .722, -.925), d2=(.100, .650, -.985), f2=(.052, .487, -1.112), n0=(0, .700, -1.005), n=(.066, .700, -1.012)); lipat(H, ['a0 a n n0', 'a b c d n', 'n0 n d m0', 'm0 d e', 'm0 e f f0', 'b b2 d2 c', 'c d2 d', 'd d2 f2 e', 'e f2 f'], PLASTIK, (0, .62, -.92), utuh=True, b=.003, nama='spatbor_belakang')
    # grab rails: a flat bar from the foot beside the seat back to a free end over the lamp
    for s in (1, -1): balok([(.222, .838, -.545, .006, .012), (.238, .862, -.590, .010, .016), (.238, .900, -.648, .011, .015), (.220, .940, -.715, .012, .011), (.188, .969, -.780, .012, .0085), (.150, .990, -.845, .012, .0075), (.113, .999, -.893, .011, .006)], PLASTIK, 'behel', (s,)); kotak((s * .198, .925, -.700), (.060, .022, .030), 30, PLASTIK, .004, 'behel'); lipat(dict(a=(.152, .932, -.840), u=(.208, .882, -.690), b=(.212, .843, -.552), c=(.241, .766, -.370), d=(.190, .790, -.370), e=(.170, .880, -.560), f=(.120, .960, -.835)), ['a u b e f', 'b c d e'], KASAR, o, sisi=(s,), nama='sela')
    kotak((0, .66, -.40), (.30, .14, .36), 0, HITAM, .02, 'rongga'); kotak((0, .80, -.70), (.24, .14, .26), 0, HITAM, .02, 'rongga')

# ---------- seat: rider's part, bolster, passenger's part ----------
def jok():
    at = garis([(-.900, .978), (-.890, .990), (-.870, .996), (-.832, .996), (-.752, .984), (-.633, .964), (-.54, .959), (-.48, .968), (-.461, .969), (-.435, .961), (-.403, .921), (-.372, .888), (-.345, .866), (-.300, .850), (-.228, .841), (-.086, .838), (-.035, .833), (.016, .818), (.054, .794), (.085, .760), (.110, .722), (.135, .676), (.150, .648)]); bw = garis([(-.900, .965), (-.70, .898), (-.546, .842), (-.363, .764), (-.28, .680), (-.200, .686), (-.127, .688), (-.008, .650), (.063, .627), (.112, .620), (.150, .628)]); lb = garis([(-.900, .070), (-.885, .098), (-.84, .122), (-.76, .150), (-.65, .182), (-.546, .208), (-.45, .226), (-.363, .230), (-.28, .208), (-.20, .196), (-.127, .182), (-.03, .158), (.03, .134), (.08, .108), (.120, .082), (.150, .060)])
    zz = [-.900, -.890, -.870, -.832, -.79, -.74, -.68, -.62, -.56, -.51, -.482, -.461, -.445, -.425, -.403, -.380, -.355, -.32, -.27, -.21, -.15, -.09, -.035, .010, .042, .070, .096, .118, .137, .150]; R = []
    prof = lambda z: (lambda t, b, w, h, d: [(0, t - d), (w * .30, t - d * .6), (w * .56, t - .002), (w * .74, t - .010 - .05 * h), (w * .88, t - .34 * h), (w * .97, t - .72 * h), (w, b + .012), (w * .985, b), (w * .5, b - .004)])(at(z), bw(z), lb(z), at(z) - bw(z), float(np.interp(z, [-.60, -.46, -.38, -.15, 0], [.004, .002, .008, .005, .012])))
    for z in zz: k = prof(z); R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok'); ti = lambda u, z, d=.0018: (np.interp(u, range(9), [p[0] for p in prof(z)]) + d, np.interp(u, range(9), [p[1] for p in prof(z)]) + d, z)
    U = garis([(-.880, 2.3), (-.70, 2.9), (-.56, 3.2), (-.50, 2.5), (-.44, 2.7), (-.375, 3.7), (-.30, 4.3), (-.22, 4.7), (-.17, 5.4), (-.135, 6.2)])  # seams: along the edge of the passenger's part, down before the rider's thigh, across the bolster, round the nose
    for d in (0, .16):
        for s in (1, -1): pipa([(s * p[0], p[1], p[2], .0011) for p in (ti(U(z) + d, z) for z in np.linspace(-.870, -.135, 26))], (.17, .17, .165, .7, 0), 3, 'jahitan')
        for z in (-.392 + d * .05,): Q = [(*ti(u, z + .012 * (u / 3.4) ** 2), .0012) for u in np.linspace(0, 3.4, 8)]; pipa([(-x, y, z_, r) for x, y, z_, r in Q[:0:-1]] + Q, (.17, .17, .165, .7, 0), 3, 'jahitan')
    for d in (0, .007):
        for s in (1, -1): pipa([(s * p[0], p[1], p[2], .0011) for p in [ti(u, z + d) for u, z in ((.1, .010), (1.2, .010), (2.2, .012), (3.0, .022), (4.0, .046), (5.0, .062), (6.0, .070))]], (.17, .17, .165, .7, 0), 3, 'jahitan')
    kotak((0, .640, .070), (.12, .06, .12), 0, KASAR, .01, 'alas_jok')

# ---------- drive: the motor sits in the middle of the arm, a wide housing on both sides with a round window; belt and pulley on the left ----------
def lengan():
    U = [(-.700, .213), (-.702, .366), (-.628, .405), (-.564, .432), (-.508, .441), (-.453, .433), (-.393, .404), (-.318, .377), (-.280, .288), (-.214, .264), (-.316, .238), (-.492, .217)]; D = [(-.622, .402), (-.655, .334), (-.594, .326), (-.617, .283), (-.690, .266), (-.691, .219), (-.492, .222), (-.330, .243), (-.250, .272), (-.297, .362), (-.398, .396), (-.453, .426), (-.508, .434), (-.562, .425)]; ds = V3(0, .313, -.439)
    for s in (1, -1):
        lempeng(bulat(U, .014), s * .075, s * .158, KASAR, .010, 'rumah_lengan'); lempeng(bulat(D, .008), s * .150, s * .166, PLASTIK, .007, 'rumah_lengan')
        c = ds + [s * .172, 0, 0]; putar(c, (s, 0, 0), [(-.02, .094), (.006, .092), (.011, .088), (.011, .080), (.006, .076), (.005, .054), (-.004, .051), (-.005, 1e-9)], KASAR, 36, 'rumah_lengan')
        for i in range(3): a = np.radians(90 + 120 * i + (0 if s > 0 else 0)); p = c + [s * .004, .067 * np.sin(a), .067 * np.cos(a)]; putar(p, (s, 0, 0), [(-.003, .0105), (.0022, .0100), (.0010, .0078), (.0010, 1e-9)], HITAM, 10, 'baut')
        putar(c - [s * .0045, 0, 0], (s, 0, 0), [(0, .050), (.001, .046), (.001, 1e-9)], HITAM, 24, 'motor')  # the turned face of the motor: curved ribs round a hub
        for i in range(5): a0 = i * 2 * np.pi / 5; Q = [(c[0] - s * .001, c[1] + r * np.sin(a0 + s * w), c[2] + r * np.cos(a0 + s * w), .0042) for r, w in ((.010, 0), (.022, .25), (.034, .65), (.042, 1.15))]; pipa(Q, (.045, .045, .048, .28, .5), 5, 'motor')
        putar(c - [s * .003, 0, 0], (s, 0, 0), [(0, .012), (.006, .010), (.007, 1e-9)], ABUG, 12, 'motor')
        lipat(dict(a=(.1672, .370, -.302), b=(.1672, .362, -.290), c=(.1672, .283, -.262), d=(.1672, .280, -.275)), ['a b c d'], HITAM, (0, .3, -.3), sisi=(s,), b=.001, tebal=.001, lapis=False, nama='celah'); putar((s * .160, .305, -.632), (s, 0, 0), [(-.002, .011), (.002, .010), (.002, .007), (-.001, .006), (-.001, 1e-9)], KILAP, 10, 'baut'); baut([(s * .160, .305, -.632)], .0055, ALU, .003)
        # arm that carries the axle, adjuster block, bolts
        lempeng(bulat([(-.690, .335), (-.700, .235), (-.775, .222), (-.836, .240), (-.838, .285), (-.780, .310)], .010), s * .106, s * .132, RANGKA, .004, 'lengan'); lempeng(bulat([(-.735, .295), (-.745, .242), (-.812, .240), (-.822, .285), (-.780, .300)], .006), s * .130, s * .138, MESIN, .002, 'lengan'); putar((s * .138, *AB), (s, 0, 0), [(0, .0165), (.004, .0160), (.004, .0125), (.012, .0115), (.012, .006), (.018, .0055), (.018, 1e-9)], ALU, 10, 'as'); kotak((s * .125, .262, -.846), (.016, .010, .026), 0, ALU, .002, 'as')
    pipa([(-.13, *AB, .010), (.13, *AB, .010)], BAJA, 8, 'as'); kotak((0, .318, -.42), (.22, .17, .26), 0, MESIN, .03, 'karter'); kotak((0, .33, -.62), (.030, .09, .10), 0, MESIN, .01, 'karter'); pipa([(-.17, .345, -.265, .020), (.17, .345, -.265, .020)], RANGKA, 10, 'poros')
    # right: caliper over the disc on its bracket, hose along the arm
    lempeng(bulat([(-.905, .338), (-.868, .374), (-.828, .352), (-.842, .312), (-.872, .296), (-.900, .310)], .010), -.066, -.118, MESIN, .005, 'kaliper'); lempeng(bulat([(-.880, .300), (-.850, .322), (-.800, .355), (-.770, .345), (-.778, .272), (-.815, .280)], .008), -.090, -.104, RANGKA, .003, 'kaliper'); baut([(-.104, .350, -.826), (-.104, .345, -.788), (-.104, .296, -.876)], .0085, ALU, .005); selang([(-.118, .368, -.870), (-.128, .392, -.838), (-.132, .388, -.760), (-.140, .378, -.700), (-.150, .402, -.640)], .0055, KARET, 6)
    # left: thin toothed pulley on V-shaped arms, the belt round it and into the housing, guards above and below
    c = V3(.092, *AB); r = .128; k = 40; an = np.arange(k) * 2 * np.pi / k
    kulit_ring = [[(x, c[1] + q * np.sin(a), c[2] + q * np.cos(a)) for x, q in ((.081, r - .013), (.081, r), (.104, r), (.104, r - .013))] for a in list(an) + [2 * np.pi]]; V = [p for R in kulit_ring for p in R]; F = [t for i in range(k) for j in range(4) for a, b in [(4 * i + j, 4 * i + (j + 1) % 4)] for t in ([a, b, a + 4], [b, b + 4, a + 4])]; _isi('puli', V, F, RANGKA)['roda'] = AB
    kulit_b = [[(x, c[1] + q * np.sin(a), c[2] + q * np.cos(a)) for x, q in ((.0835, r - .001), (.0835, r + .005), (.1015, r + .005), (.1015, r - .001))] for a in np.radians(np.linspace(97, 263, 24))]; kulit(kulit_b, KARET, 'sabuk')
    for s_, y0, y1 in ((1, .393, .362), (-1, .131, .262)): lipat(dict(a=(.0835, y0, -.816), b=(.1015, y0, -.816), c=(.1015, y1, -.640), d=(.0835, y1, -.640)), ['a b c d'], KARET, (.092, .262, -.70), sisi=(1,), b=.001, tebal=.005, nama='sabuk')
    for i in range(5):
        a = np.radians(90 + 72 * i); q = lambda r_, b: (c[2] + r_ * np.cos(a + b), c[1] + r_ * np.sin(a + b))
        for s in (1, -1): lempeng(np.array([q(.026, s * .10), q(.026, s * .60), q(r - .010, s * .47), q(r - .010, s * .33)]) if s > 0 else np.array([q(.026, -.60), q(.026, -.10), q(r - .010, -.33), q(r - .010, -.47)]), .086, .099, RANGKA, .002, 'puli')['roda'] = AB
    putar((.040, *AB), (1, 0, 0), [(0, .040), (.050, .036), (.062, .030), (.062, 1e-9)], RANGKA, 16, 'puli')['roda'] = AB
    lipat(dict(a=(.112, .424, -.664), b=(.112, .414, -.846), c=(.112, .396, -.826), d=(.112, .398, -.694), a1=(.078, .430, -.664), b1=(.078, .420, -.846)), ['a b c d', 'a a1 b1 b'], KASAR, (.08, .36, -.75), sisi=(1,), nama='pelindung_sabuk'); lipat(dict(a=(.112, .205, -.600), b=(.112, .180, -.715), c=(.112, .160, -.712), d=(.112, .188, -.600), a1=(.078, .198, -.600), d1=(.078, .158, -.712)), ['a b c d', 'd c d1 a1'], KASAR, (.08, .25, -.68), sisi=(1,), nama='pelindung_sabuk')
    # shock absorber in the middle over the arm, the orange high-voltage cables beside it
    A, C = V3(-.02, .585, -.335), V3(-.02, .425, -.420); L = np.linalg.norm(C - A); d = (C - A) / L; f = lambda t, r_: (*(A + d * t), r_); pipa([f(0, .014), f(.020, .016), f(.021, .031), f(.030, .031), f(.031, .013), f(L - .030, .013), f(L - .029, .030), f(L - .020, .030), f(L - .019, .016), f(L, .014)], RANGKA, 12, 'peredam'); u = V3(1, 0, 0); v = np.cross(d, u); v /= np.linalg.norm(v); t = np.linspace(0, 1, 60); g = 2 * np.pi * 5.5 * t; pipa([(*(A + d * (.032 + (L - .064) * a) + .029 * (u * np.cos(b) + v * np.sin(b))), .0052) for a, b in zip(t, g)], KILAP, 5, 'per')
    for i in range(3): selang([(-.095 + .012 * i, .560, -.300 - .008 * i), (-.100 + .012 * i, .500, -.335 - .010 * i), (-.098 + .013 * i, .455, -.340 - .012 * i), (-.092 + .013 * i, .425, -.330 - .012 * i)], .0065, OREN, 6)

def belakang():
    # mudguard that rides on the arm: a pointed blade over the tyre and two wings down to the housing
    H = dict(t0=(0, .570, -.788), t1=(.040, .564, -.782), a=(.070, .556, -.752), b=(.078, .525, -.640), c=(.084, .452, -.400), c0=(0, .456, -.400), b0=(0, .532, -.640), a0=(0, .562, -.752), w1=(.098, .420, -.676), w2=(.104, .430, -.590), w3=(.090, .480, -.640), e=(.092, .424, -.396), e0=(0, .436, -.390)); lipat(H, ['t0 t1 a a0', 'a0 a b b0', 'b0 b c c0', 'a w1 w2 w3 b', 'b w3 c', 'c e e0 c0', 'w3 w2 e c'], KASAR, (0, .30, -.70), utuh=True, b=.003, tebal=.005, nama='spatbor_dalam', lembut=20)
    # side stand folded back under the left side, its springs
    pipa([(.150, .235, -.030, .013), (.200, .262, -.050, .012), (.212, .292, -.120, .0115), (.214, .296, -.250, .011), (.240, .306, -.275, .010), (.300, .312, -.285, .011)], RANGKA, 8, 'standar'); kotak((.300, .308, -.285), (.044, .012, .030), 0, RANGKA, .003, 'standar'); lempeng(bulat([(-.080, .262), (.010, .262), (.020, .210), (-.060, .205)], .010), .150, .205, RANGKA, .003, 'braket')
    A, B = V3(.214, .286, .005), V3(.224, .300, -.125); d = (B - A) / np.linalg.norm(B - A); u = V3(1, 0, 0); u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); t = np.linspace(0, 1, 50); pipa([(*(A + (B - A) * q + .0068 * (u * np.cos(g) + v * np.sin(g))), .0018) for q, g in zip(t, t * 11 * 2 * np.pi)], ALU, 3, 'per')

# ---------- together: smoothing and wear as in tools/srgt.py ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    L, im = G.aus(L)
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_fox500', [L], im, size); print('p_fox500:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--miring' in sys.argv:
        o = [(round(float(np.arctan(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min()), 3), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(o)[:14])
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()

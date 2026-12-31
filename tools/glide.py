# Builds the big V-twin touring cruiser with the fixed nose fairing (jalan-desa/assets/models/p_glide.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/glide.py  and then  python -P tools/cat_motor.py glide        (--daftar, --potong, --miring as in tools/gs.py)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers
# (tools/srgt_donor.npz). All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, tools/srgt.py and
# tools/gs.py. Seven photographs were fitted together (axles at z = +-0.8125). The cameras of the two side pictures are kept below: K(u, v, x) gives the place of a pixel
# of the right side picture (2020 x 1347) on the plane x, J(u, v, x) the same for the left side. The fairing, its lamps and its screen are fixed to the frame.
# No maker's name, badge or lettering is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G0, gs as Q
import xmax as XM
from PIL import Image, ImageDraw
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, cincin, garis, arahkan, cakram
from srgt import balok, RATA
from xmax import lipat
from gs import baut, bilah, dua, cap, pipa2, batang, bidang, piringan
from gs import PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, KROM, HITAM, COR, MERAH, AMBER, BENING, KACA
_isi = X._isi

AD, AB = np.array([.319, .8125]), np.array([.3276, -.8125])  # axles: y, z
CAT = (.17, .006, .011, .20, .22)  # the paint: deep wine red. Nothing else has this pair of roughness and metalness (aus() of gs.py looks for it)
GARIS = (.46, .33, .15, .20, .22)  # our own pinstripe: pale gold. It lies in the chart of the paint too, so it vanishes under a colour chosen in the menu
HGLOS = (.010, .010, .011, .14, .1)  # polished black of the inner fairing and the console
SIRIP, TEPI = (.020, .020, .021, .42, .4), (.17, .17, .172, .36, .6)  # cooling fins and their bare edges
COVER = (.015, .015, .016, .25, .2)  # gloss black covers of the engine: no pair of the wear table, so they stay clean
PIPA_H, PELEK = (.016, .016, .017, .34, .3), (.013, .013, .014, .28, .35)
SKALA, ZP, YP = 328, -1.315, 1.175  # pixels per metre and upper left corner (z, y) of the chart of the paint
CR = np.array([[172.70838, -4.9910967, 640.25145, 1016.0838], [73.275742, -651.42471, -6.0619675, 1099.7564], [0.13268305, -0.0032788073, -0.0079291384, 1.0]]) * [-1, 1, 1, 1]
CL = np.array([[-91.779407, -2.9377507, -662.303, 1010.4799], [-71.342772, -657.14699, -5.5370003, 1101.6112], [-0.13328293, -0.0037557408, -0.0087418464, 1.0]])
def _letak(m, u, v, x): A = np.array([m[0, 1:3] - u * m[2, 1:3], m[1, 1:3] - v * m[2, 1:3]]); b = -np.array([(m[0, 0] - u * m[2, 0]) * x + m[0, 3] - u, (m[1, 0] - v * m[2, 0]) * x + m[1, 3] - v]); y, z = np.linalg.solve(A, b); return float(y), float(z)
def K(u, v, x): return (x, *_letak(CR, u, v, x))  # x counted positive on the near side of either picture
def J(u, v, x): return (x, *_letak(CL, u, v, x))
def sisR(P, x): return [(*_letak(CR, u, v, x)[::-1], *r) for u, v, *r in P]  # outline (z, y) for lempeng()
def sisL(P, x): return [(*_letak(CL, u, v, x)[::-1], *r) for u, v, *r in P]
_bidang, _pipa = Q.bidang, X.pipa
def bidang(baris, nu, nv, mat, dalam, nama, sisi=(1, -1), ke=False):  # as in gs.py, but the side that is seen is really decided by the point `dalam` behind it (_isi() of xsr.py turns every part by its volume round the origin, which is wrong for the walls of a hollow)
    n = len(out); _bidang(baris, nu, nv, mat, dalam, nama, sisi)
    for p, s in zip(out[n:], sisi): T = p['V'][p['F']]; c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g = (c * (T.mean(1) - np.array(dalam) * [s, 1, 1])).sum(); p['F'] = p['F'][:, ::-1] if (g < 0) != ke else p['F']
def cekung(*a): bidang(*a, ke=True)  # seen from the point: walls of a hollow
def pipa(L, mat, seg=8, nama='pipa'): r = max(q[3] for q in L); return _pipa(L, mat, min(seg, 4 if r < .0045 else 5 if r < .007 else 7 if r < .0115 else 8 if r < .014 else 10 if r < .022 else 12), nama)  # as many sides as the thickness needs
kan = lambda p: (-p[0], *p[1:])  # the point on the right side

# ---------- wheels: cast, ten pairs of thin spokes that cross ----------
def roda(ax, R, RP, w, rw, nama, putarS):
    y, z = ax; i0 = len(out); k = 40; H = R - RP; n = 10; BAN = X.BAN; D = .034
    prof = [(-rw - .001, RP + .001), (-rw - .006, RP + .007)] + [(-w * a, RP + H * b) for a, b in ((1.0, .42), (.99, .62), (.93, .78))]; tap = [(a * w, RP + H * b) for a, b in ((-.93, .78), (-.74, .895), (-.4, .975), (0, 1), (.4, .975), (.74, .895), (.93, .78))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    for s in (1, -1): arahkan(ling([(s * x, r) for x, r in ((rw, RP + .002), (rw + .003, RP - .004), (rw, RP - .012))], PELEK), y, z, 0); arahkan(ling([(s * x, r) for x, r in ((rw, RP - .012), (rw - .010, RP - .020), (rw - .014, RP - D))], PELEK), y, z, -1)
    arahkan(ling([(-rw + .014, RP - D), (rw - .014, RP - D)], PELEK), y, z, -1)
    q = lambda a, r, x=0: np.array([x, y + r * np.sin(a), z + r * np.cos(a)]); N = 10; rx = RP - D - .052; W = 2 * np.pi / N
    def jari(e0, e1, b0, c0, b1, c1): d = e1 - e0; o = np.cross(d / np.linalg.norm(d), [1., 0, 0]); kulit([[m_ + o * u * b + np.array([v * c, 0, 0]) for u, v in ((1, 0), (.55, 1), (-.55, 1), (-1, 0), (-.55, -1), (.55, -1))] for m_, b, c in ((e0, b0, c0), (e1, b1, c1))], PELEK, nama)
    for i in range(N):  # each spoke runs from the hub past its neighbour to the rim: the crossing lies near the rim
        a = putarS + i * W
        for s in (1, -1): e0, e1 = q(a - s * W * .56, .045), q(a + s * W * .17, RP - D + .003); jari(e0, e1, .0085, .015, .0052, .011)
    for p in out[i0:]: p['roda'] = ax

def bangun():
    i0 = len(out); roda(AD, .319, .243, .066, .046, 'roda_depan', np.pi / 2); roda(AB, .3276, .232, .089, .068, 'roda_belakang', np.pi / 2)
    putar((0, *AD), (1, 0, 0), [(-.058, 1e-9), (-.058, .030), (-.050, .044), (-.020, .052), (.020, .052), (.050, .044), (.058, .030), (.058, 1e-9)], PELEK, 14, 'tromol')['roda'] = AD
    putar((0, *AB), (1, 0, 0), [(-.078, 1e-9), (-.078, .036), (-.060, .052), (-.02, .058), (.05, .058), (.070, .075), (.088, .075), (.090, 1e-9)], PELEK, 14, 'tromol')['roda'] = AB
    for ax, x, s in ((AD, .072, 1), (AD, -.072, -1), (AB, -.094, -1)):
        piringan(ax, x, .150, .113, s, .06, 5, PELEK)
        for i in range(5): a = i * 2 * np.pi / 5 + .3; c = lambda r, b: (ax[1] + r * np.cos(a + b), ax[0] + r * np.sin(a + b)); lempeng(np.array([c(.106, -.13), c(.106, .13), c(.128, .10), c(.128, -.10)]), x - s * .0005, x + s * .0022, (.42, .42, .43, .32, .85), .0008, 'dudukan', False)['roda'] = ax
    lempeng(np.array([(AB[1] + .110 * np.cos(t), AB[0] + .110 * np.sin(t)) for t in np.arange(24) * np.pi / 12]), .088, .112, (.035, .035, .036, .5, .5), .003, 'puli')['roda'] = AB  # belt pulley
    fairing(); lampu(); dalam(); layar(); garpu(); kemudi(); tangki(); jok(); tas(); ekor(); rangka(); mesin(); i1 = len(out); knalpot()
    for p in out[i1:]: p['lepas'] = p['V'][:, 2].max() < -.55 and p['V'][:, 0].max() < 0  # the right silencer: left out for the racing exhaust of modif.js, which reaches only the right side of a bike

# ---------- fairing: hood, flanks with a pinstripe, chin. All of it stands on the frame ----------
F_ = np.array([(.435, 1.071, .507), (.424, 1.068, .56), (.385, 1.060, .64), (.327, 1.048, .72), (.262, 1.034, .792), (.180, 1.022, .853), (.092, 1.0175, .884), (0, 1.016, .892)])  # the fold from the rear edge to the lip of the nose
T_ = np.array([(.369, 1.148, .557), (.350, 1.150, .588), (.316, 1.151, .640), (.272, 1.149, .695), (.212, 1.143, .751), (.140, 1.144, .762), (.070, 1.147, .768), (0, 1.149, .770)])  # the edge below the screen
def fairing():
    o = np.array([0, .98, .45]); lengkung = np.array([(.020, .006, .004), (.018, .008, .006), (.015, .010, .010), (.012, .011, .013), (.010, .012, .016), (0, .009, .013), (0, .009, .013), (0, .009, .013)])
    baris = [T_ * (1 - t) + F_ * t + lengkung * 4 * t * (1 - t) for t in (0, .25, .5, .75, 1)]
    bidang([b[:5] for b in baris], 14, 9, CAT, o, 'fairing')
    CT = (*CAT[:3], CAT[3] + .006, CAT[4])  # the panel in the middle shades by itself: its two edges stay sharp
    tepi = [(.212, 1.143, .751), (.194, 1.108, .788), (.172, 1.073, .822), (.164, 1.044, .844), (.180, 1.022, .853)]
    # between the outer skin and the middle panel: a narrow slope that ends at the lip
    bidang([[tuple(b[4]) for b in baris], tepi], 9, 2, CAT, o, 'fairing')
    bidang([[(0, b[7][1] + (0 if i in (0, 4) else -.008), b[7][2]), (tepi[i][0] * .5, b[7][1] * .55 + tepi[i][1] * .45 - (0 if i in (0, 4) else .006), b[7][2] * .55 + tepi[i][2] * .45 + .004), tepi[i]] for i, b in enumerate(baris)], 8, 8, CT, o, 'fairing')
    # flank: eight stations from the rounded rear end to the edge of the lamp mouth, from the fold (or the trimmed edge) down to the lower edge
    A = np.array([(.422, .966, .3085), (.440, .986, .335), (.452, 1.005, .380), (.456, 1.026, .440), *F_[:5]]); B = np.array([(.408, .910, .3095), (.368, .832, .331), (.322, .780, .378), (.300, .770, .437), (.288, .777, .500), (.276, .786, .56), (.248, .795, .64), (.222, .802, .705), (.196, .812, .748)])
    b_ = np.array([.004, .014, .020, .022, .020, .018, .014, .010, .006]); fl = lambda t: A * (1 - t) + B * t + np.column_stack([b_ * 4 * t * (1 - t), 0 * b_, np.r_[0 * b_[:-1], -.004] * 4 * t * (1 - t)])
    bidang([fl(t) for t in (0, .05, .10)], 26, 2, CAT, o, 'fairing'); bidang([fl(t) for t in (.10, .125)], 26, 1, GARIS, o, 'garis'); bidang([fl(t) for t in (.125, .3, .5, .7, .86, 1)], 26, 9, CAT, o, 'fairing')
    # chin below the lamps
    C0, C1, C2 = fl(.70)[-1], fl(.86)[-1], fl(1.)[-1]
    bidang([[C0, (.180, .867, .776), (.100, .863, .790), (0, .862, .795)], [C1, (.172, .842, .778), (.098, .836, .793), (0, .835, .798)], [C2, (.150, .806, .738), (.080, .803, .722), (0, .803, .716)]], 10, 5, CAT, o, 'fairing')
    # lip over the lamps, and the dark mouth
    atas = [fl(.12)[-1], (.176, 1.0085, .846), (.092, 1.005, .874), (0, 1.0035, .881)]
    cekung([F_[4:], atas], 10, 1, CAT, np.array([.1, .5, 1.0]), 'fairing')
    for q, a, b in ((atas[0], atas[1], fl(.42)[-1]), (C0, (.180, .867, .776), fl(.45)[-1])):  # rounded outer corners of the lamp mouth
        q, a, b = np.array(q), np.array(a), np.array(b); a = q + (a - q) / np.linalg.norm(a - q) * .034; b = q + (b - q) / np.linalg.norm(b - q) * .034; t = np.linspace(0, 1, 7)[:, None]; n = np.array([.0008, 0, .0008]); bidang([[tuple(q + n)] * 7, a * (1 - t) ** 2 + 2 * t * (1 - t) * (q * .85 + (a + b) / 2 * .15) + b * t ** 2 + n], 6, 1, CAT, np.array([0, .94, .5]), 'fairing')
    mulut = [atas[3], atas[2], atas[1], atas[0], fl(.3)[-1], fl(.5)[-1], C0, (.180, .867, .776), (.100, .863, .790), (0, .862, .795)]; dlm = [(0, .997, .772), (.09, .997, .768), (.160, .994, .755), (.196, .984, .742), (.206, .962, .732), (.204, .93, .726), (.190, .900, .726), (.160, .886, .734), (.09, .882, .744), (0, .881, .748)]
    cekung([mulut, [tuple(np.array(a) * .45 + np.array(b) * .55) for a, b in zip(mulut, dlm)], dlm], 18, 2, KASAR, np.array([.06, .94, .82]), 'mulut')
    cekung([dlm, [(0, .94, .735)] * len(dlm)], 9, 1, KASAR, np.array([0, .94, 1.5]), 'mulut')

def lampu():  # two deep bowls side by side, each with a bar and a lens in its middle
    for s in (1, -1):
        c = np.array([s * .084, .941, .752]); n = np.array([s * .16, .02, 1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); a = np.arange(28) * 2 * np.pi / 28
        O = lambda w, h, d, g=0: [c + u * np.sign(np.cos(t)) * w * abs(np.cos(t)) ** .82 + v * (g + np.sign(np.sin(t)) * h * abs(np.sin(t)) ** .82) + n * d for t in a]
        def ring(R, m): p = kulit(R, m, 'lampu'); return p
        ring([O(.083, .0590, -.012), O(.083, .0590, .010), O(.0800, .0560, .0125), O(.0765, .0525, .0105), O(.0740, .0500, .004), O(.0725, .0485, .004)], KROM); ring([O(.0735, .0495, .003), O(.0700, .0460, .0035)], HGLOS)
        g = lambda t: 1 + .035 * np.cos(9 * t); ring([[c + (p - c) * g(t) for p, t in zip(O(w, h, d), a)] for w, h, d in ((.0690, .0450, .0045), (.0560, .0370, -.003), (.0360, .0260, -.008), (.004, .003, -.010))], (.46, .48, .50, .10, .7))
        for w, h, d, m in ((.0700, .0062, .008, HGLOS), (.0670, .0026, .0125, (.85, .87, .90, .10, .05))): kotak(c + n * d, (2 * w, 2 * h, .006), 0, m, .0015, 'lampu')
        putar(c + n * .006, n, [(-.004, .0215), (.010, .0205), (.012, .017)], HGLOS, 16, 'lampu'); putar(c + n * .010, n, [(0, .0165), (.006, .0150), (.010, .009), (.011, 1e-9)], (.66, .70, .74, .07, .2), 14, 'lampu')
        for q in (1, -1): kotak(c + n * .009 + v * q * .030, (.062, .0035, .004), 0, (.75, .78, .80, .1, .1), .001, 'lampu')

# ---------- inner side of the fairing: shell, trim, dials ----------
B1_ = [(0, 1.108, .498), (.08, 1.108, .498), (.15, 1.106, .500), (.215, 1.096, .508), (.29, 1.086, .518), (.36, 1.090, .522), (.400, 1.108, .533)]
def dalam():
    o = np.array([0, 1.0, .75]); atas = [(0, 1.256, .535), (.08, 1.254, .535), (.14, 1.240, .537), (.19, 1.208, .543), (.250, 1.172, .552), (.318, 1.154, .557), (.365, 1.147, .555)]
    baris = [atas, [(0, 1.18, .520), (.08, 1.18, .520), (.145, 1.172, .522), (.200, 1.150, .528), (.265, 1.128, .537), (.335, 1.122, .542), (.388, 1.129, .545)], B1_, [(0, 1.02, .490), (.08, 1.02, .490), (.15, 1.018, .492), (.215, 1.010, .490), (.29, 1.000, .478), (.37, 1.000, .455), (.446, 1.018, .428)], [(0, .93, .490), (.08, .93, .490), (.15, .925, .487), (.21, .915, .470), (.28, .905, .438), (.36, .915, .378), (.424, .955, .312)], [(0, .845, .515), (.08, .843, .510), (.14, .838, .495), (.19, .828, .470), (.24, .822, .430), (.31, .822, .375), (.385, .868, .318)], [(0, .800, .56), (.07, .80, .55), (.13, .797, .52), (.18, .79, .49), (.22, .782, .46), (.26, .776, .435), (.312, .776, .395)]]
    cekung(baris, 14, 10, HGLOS, np.array([0, 1.25, -1.0]), 'dalam')
    bidang([atas, [(0, 1.146, .560), (.08, 1.146, .560), (.14, 1.145, .560), (.20, 1.144, .562), (.265, 1.145, .566), (.325, 1.147, .566), (.366, 1.1465, .557)], [(0, 1.146, .764), (.08, 1.145, .760), (.14, 1.143, .756), (.212, 1.142, .745), (.272, 1.148, .690), (.316, 1.150, .636), (.369, 1.146, .558)]], 12, 4, KASAR, np.array([0, .9, .60]), 'dalam')
    # trim: a black rubber edge round the opening
    T = kurva([(0, 1.258, .533), (.08, 1.256, .533), (.14, 1.242, .535), (.19, 1.210, .541), (.250, 1.174, .550), (.318, 1.156, .554), (.366, 1.149, .552), (.402, 1.116, .528), (.436, 1.072, .503), (.456, 1.026, .436), (.452, 1.004, .376), (.440, .985, .331), (.422, .964, .304), (.408, .910, .305), (.368, .832, .327), (.322, .779, .374), (.300, .769, .433)], 2)
    pipa2([(*p, .0060) for p in T], HGLOS, 4, 'karet_tepi')
    from scipy.interpolate import LinearNDInterpolator
    A = np.array(baris).reshape(-1, 3); f = LinearNDInterpolator(A[:, :2], A[:, 2]); muka = lambda x, y: np.array([x, y, float(f(abs(x), y))])
    # loudspeaker grilles, dark panels beside the dials
    for s in (1, -1):
        c = muka(s * .335, 1.005) + [0, 0, -.006]; n = np.array([-s * .38, .18, -.90]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); q = [(-.075, .058), (.040, .062), (.082, .030), (.070, -.040), (.030, -.070), (-.045, -.066), (-.086, -.020)]; O = lambda k, d: [c + u * s * a * k + v * b * k + n * d for a, b in bulat(q, .03, 2)]
        kulit([O(1.06, -.03), O(1.06, .004), O(1.02, .009), O(.97, .008), O(.95, .003)], PLASTIK, 'pengeras'); kulit([O(.955, .000), O(.955, .0045), O(.55, .0085), O(.05, .0095)], (.030, .030, .031, .72, .3), 'pengeras')
        for k, r in ((0, .034),): putar(c - v * .004 + n * .009, n, [(0, r), (.002, r - .001), (.002, r - .005), (0, r - .006)], (.018, .018, .019, .5, .3), 20, 'pengeras')
        lempeng_ = muka(s * .19, .985) + [0, 0, -.003]; kulit([[lempeng_ + [a * k, b * k, d] for a, b in bulat([(-.026, .052), (.026, .052), (.022, -.052), (-.022, -.052)], .02, 3)] for k, d in ((1.12, .02), (1.12, -.004), (1.0, -.006), (.95, .004))], KASAR, 'dalam')
        # small round gauge
        jam(muka(s * .205, 1.122) + [0, .002, -.010], (0, .26, -.96), .036, 5 if s > 0 else 4, .35 if s > 0 else -.3, 0, 40 if s > 0 else -50)
    # colour display in its frame: a map without words
    c = np.array([0, 1.168, .506]); n = np.array([0, .24, -.97]); n /= np.linalg.norm(n); u = np.array([-1., 0, 0]); v = np.cross(u, n) * -1; v *= np.sign(v[1]); O = lambda w, h, d, r=.012: [c + u * a + v * b + n * d for a, b in bulat([(-w, -h), (w, -h), (w, h), (-w, h)], r, 3)]
    kulit([O(.118, .066, -.030), O(.116, .064, .004), O(.112, .060, .010), O(.103, .052, .010), O(.099, .048, .003)], HGLOS, 'layar'); kulit([O(.100, .049, .0), O(.100, .049, .0032)], (.010, .015, .022, .5, 0), 'layar')
    def gores(P, m, h): V = [c + u * a + v * b + n * h for a, b in P]; T = X.telinga(P); p = _isi('jarum', V, T, m); t = p['V'][p['F']]; w = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((w < 0)[:, None], p['F'][:, ::-1], p['F'])
    gores([(-.062, -.046), (.096, -.046), (.096, .046), (-.062, .046)], (.030, .058, .050, .6, 0), .0038); gores([(-.062, .012), (-.020, .020), (.030, .046), (-.062, .046)], (.040, .085, .055, .6, 0), .0044); gores([(.050, -.046), (.096, -.046), (.096, .000), (.070, -.012)], (.022, .060, .095, .6, 0), .0044)
    gores([(-.010, -.046), (.000, -.046), (.018, -.006), (.050, .016), (.062, .046), (.053, .046), (.042, .021), (.010, -.002)], (.62, .66, .70, .5, 0), .0050); gores([(.012, -.010), (.026, -.010), (.019, .008)], (.10, .45, .80, .4, 0), .0056); [gores([(-.093, y), (-.072, y), (-.072, y + .010), (-.093, y + .010)], (.12, .14, .17, .5, 0), .0044) for y in (-.040, -.018, .004, .026)]
    # the pod with the two large dials
    c = np.array([0, 1.046, .418]); n = np.array([0, .46, -.888]); n /= np.linalg.norm(n); u = np.array([-1., 0, 0]); v = np.array([0, .888, .46]); O = lambda w, h, d, r=.05, g=0: [c + u * a + v * (b + g) + n * d for a, b in bulat([(-w, -h), (w, -h), (w, h), (-w, h)], r, 5)]
    kulit([O(.112, .046, -.100, .04, -.010), O(.128, .060, -.040), O(.131, .063, .010), O(.129, .061, .016), O(.121, .054, .016), O(.119, .052, .006)], HGLOS, 'jam'); kulit([O(.120, .053, .002), O(.120, .053, .0065)], (.020, .020, .021, .45, .1), 'jam')
    for s, k in ((1, 11), (-1, 8)): jam(c + u * -s * .0605 + n * .0075, n, .048, k, 0, 1, -118)
def jam(c, n, r, k, geser, besar, sudut):  # a round dial: chrome ring, dark face, ticks, needle. k: number of long ticks
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.array([-1., 0, 0]); v = np.cross(n, u); v *= np.sign(v[1]); T = lambda a, b, h: c + u * a + v * b + n * h; sg = 24 if besar else 16
    putar(c, n, [(-.012, r * 1.10), (.003, r * 1.10), (.0050, r * 1.05), (.0045, r * .98), (.0015, r * .95)], KROM, sg, 'jam'); putar(c, n, [(.0004, r * .96), (.0008, 1e-9)], (.013, .013, .014, .6, 0), sg, 'jam')
    def pas(p): t = p['V'][p['F']]; w = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((w < 0)[:, None], p['F'][:, ::-1], p['F'])
    V, F = [], []; m = (k - 1) * 2 + 1 if besar else k; a0 = 128 if besar else 60
    for i in range(m): a = np.radians(-a0 + 2 * a0 * i / (m - 1)); p = i % 2 == 0 or not besar; r0, w = r * (.74 if p else .81), (.0011 if p else .0007) * (1 if besar else .9); d = np.array([np.sin(a), np.cos(a)]); e = np.array([d[1], -d[0]]); o = len(V); V += [T(*(d * q + e * w * g), .0016) for q, g in ((r0, -1), (r * .89, -1), (r * .89, 1), (r0, 1))]; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    pas(_isi('jarum', V, F, (.72, .73, .72, .5, 0)))
    if besar: a = np.radians(np.linspace(-128, 128, 27)); pas(_isi('jarum', [T(q * r * np.sin(g), q * r * np.cos(g), .0016) for g in a for q in (.90, .925)], [t for i in range(26) for t in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])], (.60, .61, .60, .5, 0))); pas(_isi('jarum', [T(a_ * r, b_ * r, .0016) for a_, b_ in ((-.34, -.62), (.34, -.62), (.34, -.44), (-.34, -.44))], [[0, 1, 2], [0, 2, 3]], (.16, .20, .15, .5, 0)))
    if besar: a = np.radians(np.linspace(-128, 128, k))[1:-1]; V, F = [], [];  [(V.extend([T(r * .60 * np.sin(g) + x * r, r * .60 * np.cos(g) + y * r, .0016) for x, y in ((-.050, -.055), (.050, -.055), (.050, .055), (-.050, .055))]), F.extend([[4 * i, 4 * i + 1, 4 * i + 2], [4 * i, 4 * i + 2, 4 * i + 3]])) for i, g in enumerate(a)]; pas(_isi('jarum', V, F, (.20, .20, .20, .5, 0)))  # small grey marks where numerals would be
    a = np.radians(sudut); d, e = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)]); pas(_isi('jarum', [T(*(d * q * r + e * g), .0032) for q, g in ((-.16, -.0022), (.84, -.0006), (.84, .0006), (-.16, .0022))], [[0, 1, 2], [0, 2, 3]], (.85, .12, .03, .5, 0) if besar else (.8, .8, .8, .5, 0))); putar(T(0, 0, .002), n, [(0, r * .15), (.003, r * .13), (.003, 1e-9)], (.02, .02, .02, .4, .2), 12, 'jarum')

# ---------- screen: a dark foot and a thin rim in the model, the smoked pane itself comes from KACA_ASLI in modif.js ----------
KB = [(0, 1.186, .780), (.070, 1.185, .772), (.145, 1.180, .757), (.190, 1.166, .748), (.215, 1.140, .750), (.275, 1.146, .696), (.322, 1.147, .642), (.370, 1.146, .560)]
KA = [(0, 1.342, .640), (.070, 1.340, .639), (.130, 1.326, .636), (.180, 1.302, .632), (.225, 1.274, .624), (.275, 1.238, .610), (.325, 1.197, .589), (.371, 1.153, .5595)]
def layar():
    pipa2([(*p, .0022) for p in kurva(KA, 2)], (.05, .05, .055, .12, 0), 3, 'bibir_kaca'); t = np.array([0, .046, -.040])
    A, B = np.array(KB), np.array(KA); D = B - A; D /= np.linalg.norm(D, axis=1)[:, None]; h = np.array([.030, .030, .032, .036, .040, .036, .028, .002])[:, None]
    for d, s in ((.0024, 1), (-.0014, -1)): N = np.array([0, .55, .83]); bidang([A + N * d, A + D * h * .5 + N * d, A + D * h + N * d], 14, 2, KACA if s > 0 else KASAR, np.array([0, .9, .4]) if s > 0 else np.array([0, 1.4, 1.2]), 'kaki_kaca')
    bidang([[(p[0], p[1] - .001, p[2] + .004) for p in KB[:5]], [(0, 1.144, .770), (.070, 1.142, .767), (.140, 1.139, .761), (.186, 1.138, .755), (.213, 1.138, .750)]], 9, 1, HGLOS, np.array([0, 1.17, .60]), 'kaki_kaca'); cekung([[(p[0], p[1] + .002, p[2] - .002) for p in KB[:5]], [(0, 1.142, .764), (.070, 1.140, .762), (.140, 1.137, .757), (.186, 1.136, .751), (.213, 1.136, .746)]], 9, 1, KASAR, np.array([0, 1.3, 0]), 'kaki_kaca'); pipa2([(*p, .0042) for p in kurva([(q[0], q[1], q[2] + .003) for q in KB[:5]], 2)], HGLOS, 5, 'kaki_kaca')  # the raised air slot in the middle
    for p in ((.316, 1.165, .651), (.236, 1.163, .735)): cap(p, (.35, .5, .8), [(-.002, .0075), (.003, .007), (.005, .004), (.005, 1e-9)], KROM, 9, 'baut')

# ---------- front end ----------
def garpu():
    A, B = np.array(K(1549, 899, .118)), np.array(K(1392, 612, .118)); d = (B - A) / np.linalg.norm(B - A); L = np.linalg.norm(B - A); f = lambda t, r, s: (*((A + d * t) * [s, 1, 1]), r)
    for s in (1, -1):
        pipa([f(-.002, .026, s), f(.030, .0305, s), f(.265, .0305, s), f(.268, .034, s), f(.290, .034, s)], PIPA_H, 14, 'garpu'); pipa([f(.286, .0375, s), f(.290, .0385, s), f(L, .0385, s), f(L + .05, .037, s)], KILAP, 14, 'garpu'); pipa([f(L + .04, .021, s), f(L + .20, .021, s)], RANGKA, 10, 'garpu')
        lempeng(bulat([(AD[1] - .032, AD[0] + .030), (AD[1] + .020, AD[0] + .036), (AD[1] + .036, AD[0] - .008), (AD[1] + .022, AD[0] - .030), (AD[1] - .026, AD[0] - .026)], .012), s * .092, s * .146, PIPA_H, .005, 'kaki_garpu'); putar((s * .145, *AD), (s, 0, 0), [(0, .0205), (.005, .020), (.005, .013), (-.002, .012), (-.002, 1e-9)], KROM, 14, 'as')
        # reflector on the leg
        a, b = np.array([.150, .505, .716]), np.array([.150, .382, .776]); e = np.array([0, .47, .88]) * .0135; kulit([[(s * (a[0] + x), *(p + e * w)[1:]) for x, w in ((-.012, -1), (.002, -1), (.006, -.7), (.006, .7), (.002, 1), (-.012, 1))] for p in (a, b)], PLASTIK, 'reflektor'); kulit([[(s * (a[0] + x), *(p + e * w)[1:]) for x, w in ((.002, -.7), (.0085, -.6), (.0085, .6), (.002, .7))] for p in (a * .96 + b * .04, a * .04 + b * .96)], AMBER, 'reflektor')
        # caliper behind the leg, its hose
        P = bulat([(z - AD[1] + AD[1], y) for z, y in sisR([(1446, 812), (1428, 850), (1419, 906), (1434, 916), (1457, 905), (1482, 882), (1492, 850), (1480, 818), (1462, 804)], .11)], .008); lempeng(P, s * .042, s * .066, MESIN, .004, 'kaliper'); lempeng(P, s * .078, s * .118, MESIN, .007, 'kaliper'); q = sisR([(1450, 830), (1438, 856), (1433, 892), (1446, 894), (1458, 845)], .12); lempeng(bulat(q, .003), s * .117, s * .1195, ALU, .0008, 'kaliper', False); cap(K(1459, 875, .117), (1, 0, 0), [(0, .0095), (.004, .009), (.004, 1e-9)], ALU, 6, 'baut', (s,)); [cap(K(u, v, .118), (1, 0, 0), [(-.006, .0082), (.005, .008), (.005, 1e-9)], BAJA, 6, 'baut', (s,)) for u, v in ((1466, 804), (1474, 821), (1498, 860), (1457, 838), (1442, 904))]
        selang([K(1453, 806, .100), K(1420, 775, .108), K(1378, 730, .110), K(1382, 680, .100), K(1372, 630, .080)], .0045, KARET, 5, 2) if s < 0 else selang([kan(kan(K(1453, 806, .100))), K(1420, 775, .108), K(1378, 730, .110), K(1382, 680, .100), K(1372, 630, .080)], .0045, KARET, 5, 2)
        cap(K(1513, 777, .094), (1, 0, 0), [(-.02, .011), (.006, .011), (.006, 1e-9)], ALU, 6, 'baut', (s,)); lempeng(bulat(sisR([(1500, 748), (1520, 748), (1524, 778), (1506, 786)], .09), .004), s * .080, s * .092, CAT, .002, 'spatbor')
    if 1:  # lower and upper yoke, the black panel under the fairing
        T = lambda t, x, w: tuple(A * [0, 1, 1] + d * t + np.array([x, 0, 0]) + np.array([0, d[2], -d[1]]) * -w)
        for t, h in ((L - .035, .040), (L + .150, .030)): kulit([[T(t + e, x, w) for x, w in bulat([(-.165, .030, .03), (-.160, -.035, .02), (-.05, -.070, .02), (.05, -.070, .02), (.160, -.035, .02), (.165, .030, .03), (.11, .046, .02), (-.11, .046, .02)])] for e in (0, .004, h - .004, h)], RANGKA, 'segitiga')
        lipat(dict(a=(.150, .800, .600), b=(.130, .806, .655), c=(0, .810, .672), d=(.110, .762, .640), e=(0, .766, .652), f=(.150, .760, .560), g=(.160, .800, .520)), ['a b d f', 'b c e d', 'a f g'], KASAR, (0, .80, .50), utuh=True, lembut=30, nama='panel')
        pipa([T(L - .06, 0, -.050) + (.030,), T(L + .19, 0, -.050) + (.030,)], RANGKA, 14, 'kepala'); pipa([(-.10, *AD, .012), (.10, *AD, .012)], BAJA, 8, 'as')
        putar((0, .700, .600), (0, 0, 1), [(-.02, .02), (-.012, .036), (.010, .037), (.015, .030), (.012, .010), (.012, 1e-9)], RANGKA, 16, 'klakson')
    for s in (1, -1):  # indicators in dark bullets
        c = np.array([s * .272, .792, .515]); W = np.array([s * .10, .02, 1.]); W /= np.linalg.norm(W); putar(c, W, [(-.062, 1e-9), (-.055, .007), (-.030, .017), (0, .024), (.030, .027), (.034, .0265)], KILAP, 12, 'sein'); putar(c, W, [(.030, .0255), (.037, .024), (.042, .016), (.0435, 1e-9)], AMBER, 12, 'sein'); balok([(.205, .806, .505, .010, .012), (.255, .796, .512, .010, .010)], KILAP, 'sein', (s,))
    # mudguard: deep, with long flanks and a pointed front
    R = []; rl = garis([(36, .368), (42, .370), (60, .368), (90, .366), (130, .369), (165, .374), (199, .374)]); rd = garis([(36, .366), (39, .352), (45, .322), (52, .295), (60, .269), (70, .250), (80, .240), (100, .237), (180, .237), (192, .245), (199, .264)]); w = garis([(36, .030), (39, .048), (45, .066), (55, .080), (70, .086), (150, .088), (199, .086)])
    for q in (36, 38, 41, 46, 53, 61, 70, 80, 90, 102, 114, 126, 138, 150, 162, 174, 186, 194, 199):
        a = np.radians(q); r, r0, b = rl(q), rd(q), w(q); h = max(r - r0, .004); L_ = [(-1.0, 1), (-1.0, .62), (-.97, .34), (-.86, .15), (-.62, .05), (-.32, .012), (0, 0), (.32, .012), (.62, .05), (.86, .15), (.97, .34), (1.0, .62), (1.0, 1)]; D = min(h, .13); P = [(b * x, r - (h if e == 1 else e * D)) for x, e in L_]; P += [(x * .965, g - .0035 if abs(x) < b * .9 else g) for x, g in reversed(P)]; R.append([(x, AD[0] + g * np.sin(a), AD[1] + g * np.cos(a)) for x, g in P])
    kulit(R, CAT, 'spatbor')

# ---------- handlebar ----------
G0_, G1_ = np.array([.448, 1.010, .098]), np.array([.345, 1.050, .186])  # outer and inner end of the grip
def kemudi():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, k_ = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    a0, b0 = np.array([.444, 1.201, .1705]), np.array([.340, 1.199, .2185]); m0 = (a0 + b0) / 2; m1 = (G0_ + G1_) / 2
    def bingkai(e, naik): e = e / np.linalg.norm(e); v = naik - e * (naik @ e); v /= np.linalg.norm(v); return np.array([e, v, np.cross(e, v)])
    Rm = bingkai(G0_ - G1_, np.array([0, 1., -.10])).T @ bingkai(a0 - b0, np.array([0, 1., 0]))
    for i, k in enumerate(d['k0']):
        s_ = k_ == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; f = f.reshape(-1, 3)
        if np.ptp(P, axis=0).max() < .014: continue
        _, a, w = np.unique(np.round(P / .0044).astype(int), axis=0, return_index=True, return_inverse=True); f = w.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; P, u = P[a], a; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] + s * .021, P[:, 1] - .0035, P[:, 2] - (.038 if s > 0 else .046)]); q = P.max(0) - P.min(0); P = ((P * [s, 1, 1] - m0) @ Rm.T + m1) * [s, 1, 1]; m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    e = (G0_ - G1_) / np.linalg.norm(G0_ - G1_); W = lambda p, s: tuple(np.array(p) * [s, 1, 1])
    for s in (1, -1):
        L = kurva([G0_ - e * .01, G1_, G1_ - e * .055, (.262, 1.112, .262), (.243, 1.142, .296), (.232, 1.138, .338), (.215, 1.085, .382), (.180, 1.022, .412), (.120, .990, .420), (.045, .985, .420)], 2); pipa([(*W(p, s), .0155) for p in L], KILAP, 12, 'stang')
        pipa([(*W(G1_ + e * .004, s), .0178), (*W(G0_ - e * .004, s), .0178)], KARET, 12, 'gagang'); putar(W(G0_ - e * .005, s), W(e, s), [(0, .0195), (.010, .0195), (.014, .015), (.014, 1e-9)], KARET, 14, 'ujung_stang'); [putar(W(G1_ + e * t, s), W(e, s), [(0, .0178), (.001, .0192), (.004, .0192), (.005, .0178)], KARET, 12, 'gagang') for t in np.linspace(.016, .100, 4)]
        kotak((s * .045, .965, .425), (.040, .070, .045), -20, KILAP, .006, 'jepit')
        # mirror
        c = np.array([s * .438, 1.150, .158]); n = np.array([-s * .22, .05, -1.]); n /= np.linalg.norm(n); u = np.array([s * .985, -.12, 0]); u -= n * (u @ n); u /= np.linalg.norm(u); v = np.cross(n, u); v *= np.sign(v[1]); Q_ = [(-.074, .012, .030), (-.052, .040, .030), (.050, .040, .034), (.076, .010, .034), (.056, -.040, .034), (-.040, -.044, .034)]; O = lambda k, h: [c + u * a * k + v * b * k + n * h for a, b in bulat(Q_, .03, 3)]
        kulit([O(.35, -.032), O(.72, -.027), O(.95, -.012), O(1.0, .000), O(.985, .004)], KILAP, 'spion'); kulit([O(.93, .000), O(.925, .0048)], (.5, .55, .6, .05, 1), 'cermin')
        selang([W(G1_ - e * .030 + [0, .016, .012], s), (s * .345, 1.105, .222), (s * .372, 1.140, .200), c - n * .026 - u * .015], .0050, KILAP, 6, 3); putar(W(G1_ - e * .032 + [0, .006, .010], s), (0, 1, 0), [(0, .010), (.014, .010), (.018, .006), (.018, 1e-9)], KILAP, 9, 'spion')
        selang([W(G1_ - e * .04 + [0, -.008, .018], s), (s * .275, 1.085, .285), (s * .250, 1.070, .345), (s * .220, 1.00, .405), (s * .160, .93, .44)], .0052, KARET, 5, 2)
    # ignition switch in front of the console
    putar((0, .985, .405), (0, .70, -.70), [(-.02, .030), (.010, .030), (.014, .026), (.014, 1e-9)], HGLOS, 18, 'kontak'); putar((0, .985, .405), (0, .70, -.70), [(.013, .014), (.024, .013), (.026, .010), (.026, 1e-9)], ALU, 14, 'kontak'); kotak((0, .962, .420), (.150, .030, .060), -20, KILAP, .008, 'jepit')
    for x in (-.115, -.090, .090, .115): kotak((x, .968, .385), (.020, .012, .024), 40, KASAR, .003, 'tombol')

# ---------- tank and console ----------
def tangki():
    at = [(925, 600), (930, 590), (945, 574), (962, 561), (1000, 536), (1060, 507), (1120, 489), (1180, 482), (1215, 486), (1240, 500), (1262, 530), (1272, 560)]; bw = [(925, 604), (932, 614), (950, 622), (1010, 632), (1080, 641), (1150, 646), (1200, 645), (1235, 634), (1256, 612), (1272, 575)]
    A, B = garis([sisR([p], .10)[0] for p in at]), garis([sisR([p], .12)[0] for p in bw]); w = garis([(-.150, .030), (-.140, .060), (-.115, .092), (-.06, .124), (.0, .150), (.08, .178), (.16, .194), (.23, .197), (.30, .188), (.345, .165), (.375, .125), (.39, .09)])
    zz = [-.147, -.142, -.130, -.110, -.080, -.040, .01, .06, .11, .16, .21, .26, .30, .335, .362, .380]; R = []; lum = lambda f, z, d=.016: np.mean([f(np.clip(z + e, -.15, .39)) for e in np.linspace(-d, d, 7)]) if -.12 < z < .35 else f(z)
    ring = []; n = 30
    for z in zz:
        t, b, h = lum(A, z), lum(B, z), lum(w, z); t += .012 * np.clip((z + .13) / .1, 0, 1); c = b + .42 * (t - b); a = np.arange(n) * 2 * np.pi / n + np.pi / n; cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.15), c - (c - b) * np.abs(sn) ** (2 / 2.6)); x = h * np.sign(cs) * np.where(sn > 0, np.abs(cs) ** (2 / 2.15), np.abs(cs) ** (2 / 2.6)); ring.append(np.column_stack([x, y, np.full(n, z)]))
    kulit(ring, CAT, 'tangki')
    # pinstripe: a thin line that runs along the flank and comes to a point at the rear
    G = np.array(ring); L = []
    for j in range(2, 13):
        q = G[j]; k = q[(q[:, 0] > 0)]; k = k[np.argsort(k[:, 1])]; y0 = np.polyval(np.polyfit([-.13, .05, .30], [.770, .845, .882], 2), zz[j]); x0 = np.interp(y0, k[:, 1], k[:, 0]); L.append((x0, y0, zz[j]))
    for s in (1, -1): L_ = np.array(L) * [s, 1, 1]; h = .0021; kulit([[p + [s * -.004, h, 0], p + [s * .0016, h * .7, 0], p + [s * .0016, -h * .7, 0], p + [s * -.004, -h, 0]] for p in kurva(L_, 2)], GARIS, 'garis')
    # console: a black band from the seat to the dash, higher at the front, with the filler cap on its right
    ct = garis([(z, y) for z, y in sisR([(948, 566), (965, 551), (1000, 527), (1060, 493), (1105, 470), (1130, 454), (1160, 441), (1190, 434), (1215, 447), (1235, 470)], .03)]); cw = garis([(-.12, .036), (-.05, .050), (.08, .060), (.16, .072), (.24, .085), (.31, .085), (.35, .070)]); R = []
    for z in (-.108, -.098, -.07, -.03, .02, .07, .11, .15, .185, .22, .26, .295, .32, .335):
        t, h = lum(ct, z, .010), cw(z); dasar = lum(A, z) - .035; R.append([(x * h, y, z) for x, y in ((-1.02, dasar), (-1, t - .020), (-.93, t - .008), (-.72, t - .001), (-.30, t + .003), (.30, t + .003), (.72, t - .001), (.93, t - .008), (1, t - .020), (1.02, dasar))])
    kulit(R, HGLOS, 'konsol'); r = [(x, ct(z) + .0045, z) for x, z in ((-.034, -.055), (.034, -.055), (.040, .105), (-.040, .105))]; _isi('konsol', [*r, *[(p[0], p[1] - .006, p[2]) for p in r]], [[0, 3, 2], [0, 2, 1], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]], (.020, .020, .021, .55, .1)); [kotak((x, ct(.02) + .0052, .02), (.004, .003, .125), -np.degrees(np.arctan2(ct(.08) - ct(-.04), .12)), HGLOS, .001, 'konsol') for x in (-.018, 0, .018)]
    n = np.array([-.42, .88, -.16]); n /= np.linalg.norm(n); putar((-.098, .940, .205), n, [(-.030, .044), (.006, .043), (.011, .038), (.013, .020), (.013, 1e-9)], KILAP, 22, 'tutup_tangki'); putar((-.098, .940, .205), n, [(.004, .0445), (.007, .0445)], KROM, 22, 'tutup_tangki')
    kotak((0, .74, .12), (.16, .10, .40), 0, HITAM, .02, 'rongga')

# ---------- seat: deep bucket for the rider, a pad behind it with a strap ----------
def jok():
    at = garis([(z, y) for z, y in sisR([(460, 602), (464, 591), (478, 580), (500, 570), (530, 560), (570, 552), (610, 547), (640, 546), (655, 547), (668, 549), (680, 557), (692, 573), (706, 585), (735, 602), (765, 614), (800, 620), (830, 618), (855, 612), (875, 600), (895, 580), (915, 561), (930, 548), (943, 543), (953, 547), (957, 556)], .02)]); bw = garis([(z, y) for z, y in sisR([(460, 610), (475, 622), (500, 632), (560, 640), (620, 650), (680, 678), (740, 685), (800, 688), (860, 686), (895, 676), (912, 655), (922, 628), (935, 600), (957, 566)], .10)])
    w = garis([(-.862, .055), (-.852, .078), (-.82, .100), (-.76, .118), (-.68, .132), (-.60, .140), (-.54, .146), (-.47, .166), (-.40, .182), (-.32, .186), (-.25, .172), (-.19, .138), (-.15, .108), (-.12, .084), (-.10, .066), (-.092, .045)])
    lum = lambda f, z, d=.008: np.mean([f(z + e) for e in np.linspace(-d, d, 5)]); a = np.radians([-90, -52, -24, -4, 12, 28, 46, 66, 90]); a = np.r_[a, np.pi - a[-2:0:-1]]
    def bagian(zz, nama, dw=0):
        R = []
        for z in zz:
            t, b, h = lum(at, z), lum(bw, z), lum(w, z) + dw; c = b + .52 * (t - b); cs, sn = np.cos(a), np.sin(a); k = np.interp(z, [-.60, -.50, -.40, -.25, -.16], [0, .012, .026, .024, 0]); x = h * np.sign(cs) * np.abs(cs) ** (2 / 2.7); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.7), c - (c - b) * np.abs(sn) ** (2 / 2.2)); y = y + np.where(sn > 0, k * np.clip(np.abs(x) / max(h, .01), 0, 1) ** 2.5 * np.clip(1.6 - 1.6 * np.abs(cs) ** 8, 0, 1), 0); R.append(np.column_stack([x, y, np.full(len(a), z)]))
        kulit(R, JOK, nama); return R
    bagian([-.095, -.100, -.110, -.125, -.145, -.17, -.20, -.235, -.27, -.31, -.35, -.39, -.43, -.465, -.495, -.518, -.532, -.545, -.552], 'jok_depan'); bagian([-.549, -.556, -.57, -.61, -.65, -.69, -.73, -.77, -.805, -.832, -.850, -.859, -.862], 'jok_belakang', -.004)
    # strap and seams
    for z0, z1, d in ((-.622, -.594, .0035),): bagian_ = [[(x * (1 + d / .13), y + d * (1 if y > lum(bw, z) + .03 else 0), z) for x, y, z_ in [(p[0], p[1], z) for p in _cincin_jok(at, bw, w, a, z, lum)]] for z in (z0, z0 + .002, z1 - .002, z1)]; kulit(bagian_, (.022, .021, .021, .6, 0), 'tali_jok')
    for s in (1, -1):
        L = [(s * (w(z) * .955 - .001), y, z) for z, y in sisR([(500, 592), (560, 586), (620, 584), (655, 585), (672, 592), (700, 618), (740, 636), (790, 652), (812, 668), (820, 684)], .14)]; selang(L, .0016, (.009, .009, .009, .8, 0), 3, 3)
def _cincin_jok(at, bw, w, a, z, lum): t, b, h = lum(at, z), lum(bw, z), lum(w, z); c = b + .52 * (t - b); cs, sn = np.cos(a), np.sin(a); x = h * np.sign(cs) * np.abs(cs) ** (2 / 2.7); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.7), c - (c - b) * np.abs(sn) ** (2 / 2.2)); return np.column_stack([x, y])

# ---------- hard bags, side covers, tail ----------
def tas():
    d = (.27, .50, -.85); q = lambda u, v, x: K(u, v, x)
    P = dict(o1=q(284, 696, .388), o1b=q(270, 696, .368), o2=q(628, 693, .388), o3=q(694, 691, .330), i3=q(694, 691, .175), c1=q(262, 752, .394), c1b=q(246, 752, .372), c2=q(600, 752, .394), c3=q(648, 752, .336), c0=q(268, 744, .391), c0b=q(251, 744, .371), c02=q(604, 744, .391), c03=q(654, 744, .335),
             b1=q(188, 904, .346), b1b=q(174, 902, .322), b2=q(520, 886, .352), b3=q(557, 872, .312), k1=q(196, 916, .325), k1b=q(180, 914, .30), km=q(330, 911, .328), k2=q(520, 896, .330), k3=q(546, 888, .295), i1=q(270, 696, .180), i0=q(174, 902, .200), i2=q(180, 914, .205), i4=q(557, 872, .185), i5=q(546, 888, .20), iM=q(648, 752, .175))
    lipat(P, ['o1 o2 c02 c0', 'c0 c02 c2 c1', 'c1 c2 b2 b1', 'o2 o3 c03 c02', 'c02 c03 c3 c2', 'c2 c3 b3 b2', 'o3 i3 iM c3 c03', 'c3 iM i4 b3', 'o1b o1 c0 c0b', 'c0b c0 c1 c1b', 'c1b c1 b1 b1b', 'i1 o1b c0b c1b b1b i0', 'b1 b2 k2 km k1', 'b1b b1 k1 k1b', 'i0 b1b k1b i2', 'b2 b3 k3 k2', 'b3 i4 i5 k3', ('k1 km k2 k3 i5 i2 k1b', KASAR), ('i1 i0 i2 i5 i4 iM i3', KASAR)], CAT, d, b=.004, tebal=.004, lapis=False, lembut=50, nama='tas')
    # lid with its lip
    T = dict(a=q(268, 706, .374), b=q(284, 706, .395), c=q(630, 700, .395), d=q(699, 694, .334), e=q(699, 694, .170), f=q(268, 706, .175), a2=q(274, 694, .374), b2=q(288, 696, .395), c2=q(632, 689, .395), d2=q(699, 680, .334), e2=q(699, 680, .170), f2=q(274, 694, .175),
             r1=q(300, 680, .352), r1b=q(293, 676, .335), r2=q(440, 652, .352), r3=q(560, 638, .352), r4=q(594, 640, .350), r5=q(616, 655, .356), r6=q(634, 680, .366), t1=q(297, 670, .185), t2=q(400, 645, .180), t3=q(500, 630, .180), t4=q(590, 624, .180), t5=q(632, 627, .180), t6=q(660, 645, .180), t7=q(690, 677, .175), m6=q(664, 672, .300))
    lipat(T, ['a b b2 a2', 'b c c2 b2', 'c d d2 c2', 'd e e2 d2', 'f a a2 f2', 'a2 b2 r1 r1b', 'b2 c2 r6 r5 r4 r3 r2 r1', 'f2 a2 r1b t1', 'r1b r1 r2 t2 t1', 'r2 r3 t3 t2', 'r3 r4 t4 t3', 'r4 r5 t5 t4', 'r5 m6 t6 t5', 'r5 r6 m6', 'r6 c2 d2 m6', 'm6 d2 e2 t7 t6', 'f f2 t1 t2 t3 t4 t5 t6 t7 e2 e', ('a f e d c b', KASAR)], CAT, (.27, .64, -.80), b=.0028, tebal=.004, lapis=False, lembut=36, nama='tutup_tas')
    # pinstripe: a frame on the lower part of the flat side
    R_ = [(288, 771), (577, 771), (513, 868), (222, 884)]; xs = lambda v: np.interp(v, [752, 904], [.394, .3465]) + .0010; I = ciut(np.array(R_, float), 3.4)
    for s in (1, -1): V = [np.array(q(u, v, xs(v))) * [s, 1, 1] for L in (R_, I) for u, v in L]; p = _isi('garis', V, [t for i in range(4) for a, b in [(i, (i + 1) % 4)] for t in ([a, b, a + 4], [b, b + 4, a + 4])], GARIS); t = p['V'][p['F']]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 0] * s; p['F'] = np.where((n < 0)[:, None], p['F'][:, ::-1], p['F'])
    # latch with the reflector
    L = lambda Z, x: [q(u, v, x) for u, v in Z]; Z0, Z1 = [(383, 728), (394, 703), (533, 699), (516, 728)], [(388, 725), (398, 706), (528, 702), (514, 725)]
    for s in (1, -1): f = lambda Z, x: [tuple(np.array(p) * [s, 1, 1]) for p in L(Z, x)]; kulit([f(Z0, .386), f(Z0, .399), f(Z1, .4035)], CAT, 'kait'); kulit([f([(388, 720), (395, 707), (493, 706), (483, 720)], x) for x in (.402, .4055)], MERAH, 'kait'); cap(q(503, 712, .403), (1, 0, 0), [(0, .0075), (.003, .007), (.003, .004), (.001, 1e-9)], KROM, 12, 'kait', (s,))
    # side covers
    S = dict(a=q(686, 703, .245), b=q(790, 700, .225), c=q(874, 690, .180), d=q(858, 726, .180), e=q(826, 792, .184), f=q(792, 862, .178), g=q(772, 797, .238), h=q(742, 859, .222), i=q(655, 862, .222), j=q(646, 838, .228), k=q(625, 816, .236), l=q(626, 797, .250), m=q(700, 740, .256), n=q(806, 735, .230), g2=q(776, 806, .232), l2=q(620, 806, .242))
    lipat(S, ['a b n m', 'b c d n', 'n d e g', 'm n g l', 'l g g2 l2', 'g e g2', 'l2 g2 h i j k', 'e f h g2', 'a m l'], CAT, (.05, .60, -.35), b=.004, tebal=.004, lembut=44, belakang=KASAR, nama='tutup_samping')

def sabuk(q0, q1, n, rr, ww, dd, mat, nama, pusat=AB):  # a mudguard: sweep round an axle, degrees counted from the front over the top
    R = []
    for q in np.linspace(q0, q1, n): a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); L = [(w * b, r - e * c) for b, c in ((-1, 1), (-1, .45), (-.95, .20), (-.80, .07), (-.45, .012), (0, 0), (.45, .012), (.80, .07), (.95, .20), (1, .45), (1, 1))]; R.append([(c, pusat[0] + g * np.sin(a), pusat[1] + g * np.cos(a)) for c, g in L + [(c * .97, g - .004 if abs(c) < w * .9 else g) for c, g in reversed(L)]])
    return kulit(R, mat, nama)
def ekor():
    rr = garis([(50, .430), (90, .437), (108, .434), (125, .426), (140, .432), (155, .443), (170, .452), (186, .458)])
    sabuk(52, 186, 19, rr, garis([(50, .100), (120, .106), (186, .112)]), garis([(50, .10), (120, .125), (160, .105), (186, .095)]), CAT, 'spatbor_belakang')
    k = lambda q, x, d=0: (x, AB[0] + (rr(q) + d) * np.sin(np.radians(q)), AB[1] + (rr(q) + d) * np.cos(np.radians(q)))
    putar(k(103.5, 0, .002), (0, 1, .2), [(-.002, .014), (.004, .013), (.007, .006), (.007, 1e-9)], KROM, 12, 'baut')
    # two bullets with red lamps on a crossbar, the middle lamp, plate holder
    pipa([(-.110, .574, -1.196, .0085), (0, .582, -1.212, .0095), (.110, .574, -1.196, .0085)], KILAP, 8, 'lampu_belakang'); kotak((0, .575, -1.206), (.080, .030, .036), 12, KILAP, .006, 'lampu_belakang'); lipat(dict(a=(.034, .600, -1.222), b=(.032, .622, -1.210), c=(0, .624, -1.216), d=(0, .600, -1.228), e=(.034, .602, -1.18), f=(.032, .624, -1.17), g=(0, .626, -1.17)), ['d a b c', 'a e f b', 'c b f g'], MERAH, (0, .615, -1.17), utuh=True, b=.002, nama='lampu_belakang'); kotak((0, .597, -1.198), (.100, .010, .050), 10, KILAP, .003, 'lampu_belakang')
    for s in (1, -1): c = (s * .128, .572, -1.186); putar(c, (0, 0, -1), [(-.050, 1e-9), (-.044, .008), (-.020, .021), (0, .0285), (.020, .030), (.024, .0295)], KILAP, 12, 'lampu_belakang'); putar(c, (0, 0, -1), [(.020, .0285), (.030, .0275), (.037, .020), (.040, .008), (.040, 1e-9)], MERAH, 12, 'lampu_belakang')
    lempeng(bulat([(-1.228, .56), (-1.216, .56), (-1.262, .42), (-1.274, .42)], .002), -.092, .092, KASAR, .002, 'dudukan_plat'); balok([(.0, .56, -1.200, .05, .012), (0, .50, -1.232, .05, .012)], KASAR, 'dudukan_plat', (1,))
    for i in range(3): L = [k(177.5 + 2.0 * i, x, .0012 - .10 * abs(x / .112) ** 6 * .10) for x in np.linspace(-.080, .080, 7)]; pipa([(*p, .0036) for p in L], MERAH, 4, 'lampu_belakang')
    # inner mudguard and the dark space between the bags
    kotak((0, .62, -.52), (.18, .16, .42), 14, HITAM, .02, 'rongga'); kotak((0, .56, -.32), (.20, .20, .10), -28, HITAM, .02, 'rongga')

# ---------- frame, swingarm, foot boards, guards ----------
def rangka():
    for s in (1, -1):
        g = lambda L, r, m=RANGKA, sg=10: pipa([(p[0] * s, *p[1:], r) for p in kurva(L, 2)], m, sg, 'rangka')
        g([K(1322, 600, .070), K(1290, 690, .100), K(1255, 790, .118), K(1222, 890, .122), K(1204, 950, .115), K(1170, 985, .110), K(1060, 989, .110), K(900, 989, .110), K(840, 986, .110), K(800, 966, .110)], .0165); g([K(935, 640, .070), K(900, 672, .100), K(868, 730, .120), K(838, 790, .125), K(815, 860, .118), K(800, 966, .110)], .0145); g([K(925, 640, .06), K(1100, 640, .05), K(1290, 620, .05)], .019)
        g([K(850, 760, .115), K(790, 815, .15), K(700, 850, .16)], .012); pipa([(s * .11, *K(1140, 989, .11)[1:], .013), (s * .11, *K(900, 989, .11)[1:], .013)], RANGKA, 8)
        # swingarm with the axle block
        balok([(.128, .345, -.300, .024, .042), (.130, .340, -.50, .020, .034), (.132, .330, -.72, .018, .030), (.132, .328, -.86, .018, .028)], RANGKA, 'lengan', (s,)); putar((s * .150, *AB), (s, 0, 0), [(-.01, .024), (.006, .023), (.008, .015), (.008, 1e-9)], BAJA, 12, 'as'); lempeng(bulat(sisR([(765, 855), (800, 838), (812, 870), (806, 905), (770, 905), (752, 885)], .15), .012), s * .108, s * .142, MESIN, .008, 'poros'); putar((s * .142, *K(778, 885, .14)[1:]), (s, 0, 0), [(0, .026), (.004, .025), (.004, 1e-9)], KASAR, 16, 'poros')
        # engine guard: a wide hoop on each side
        L = kurva([K(1322, 668, .060), K(1328, 664, .150), K(1334, 690, .255), K(1344, 760, .335), K(1356, 845, .362), K(1346, 885, .345), K(1310, 912, .270), K(1262, 938, .170), K(1235, 950, .105)], 2); pipa([(p[0] * s, *p[1:], .0160) for p in L], KILAP, 12, 'pelindung_mesin')
        cap(K(1320, 668, .068), (1, 0, 0), [(-.02, .030), (.02, .030), (.024, .024), (.024, 1e-9)], KILAP, 16, 'pelindung_mesin', (s,)); lempeng(bulat(sisR([(1340, 598), (1372, 598), (1350, 660), (1326, 690), (1306, 672), (1316, 648)], .07), .008), s * .050, s * .076, RANGKA, .004, 'rangka')
        # foot board: a tray with ribbed rubber
        a, b = np.array(K(1034, 934, .24)), np.array(K(1246, 896, .24)); e = (b - a) / np.linalg.norm(b - a); v = np.array([0, e[2], -e[1]]); l = np.linalg.norm(b - a); O = lambda k, h, dz=0: [(s * (.225 + x * k), *(a + e * (l / 2 + t * (l / 2 - dz)) + v * h)[1:]) for x, t in bulat([(-.056, -1, .30), (.056, -.96, .42), (.060, .80, .42), (.030, 1.0, .30), (-.056, 1.0, .20)], .3, 4)]
        O = lambda k, h, dz=0: [(s * (.226 + x * k), *(a + e * (l / 2 + t * (l / 2 - dz)) + v * h)[1:]) for x, t in ((-.050, -.96), (-.030, -1), (.030, -1), (.052, -.94), (.060, -.82), (.062, .70), (.054, .86), (.034, .98), (.010, 1), (-.050, 1))]
        kulit([O(.94, -.016, .006), O(1, -.010), O(1, .000), O(.95, .002, .004)], KILAP, 'pijakan'); kulit([O(.90, .000, .010), O(.90, .0055, .010), O(.87, .0070, .013)], KARET, 'pijakan'); [bilah(tuple(np.array([s * (.226 + x), 0, 0]) + (a + e * l * .5 + v * .0082) * [0, 1, 1]), (.006, .004, .002), KARET, 'pijakan') for x in ()]
        for i in range(6): x = .186 + .0165 * i; p0, p1 = a + e * .022 + v * .0072, a + e * (l - .022) + v * .0072; kulit([[(s * (x + q * w), *(p + v * h)[1:]) for q, h in ((-1, 0), (-.6, .003), (.6, .003), (1, 0))] for p in (p0, p1) for w in (.0042,)], KARET, 'pijakan')
        kotak((s * .150, *(a + e * l * .30 - v * .022)[1:]), (.10, .014, .030), 0, RANGKA, .003, 'pijakan'); kotak((s * .150, *(a + e * l * .80 - v * .022)[1:]), (.10, .014, .030), 0, RANGKA, .003, 'pijakan')
        # passenger's peg, folded down, on its arm
        lempeng(bulat(sisR([(806, 775), (826, 778), (822, 812), (800, 838), (786, 828)], .16), .006), s * .150, s * .166, KASAR, .004, 'pijakan_belakang'); pipa([(s * .162, *K(806, 818, .16)[1:], .013), (s * .176, *K(806, 818, .16)[1:], .0165), (s * .262, *K(806, 818, .16)[1:], .0175), (s * .268, *K(806, 818, .16)[1:], .012)], KARET, 10, 'pijakan_belakang')
        lempeng(bulat(sisR([(1140, 935), (1205, 925), (1218, 950), (1210, 975), (1160, 990), (1126, 975)], .12), .010), s * .100, s * .128, MESIN, .005, 'rangka'); [cap(K(u, w_, .127), (1, 0, 0), [(-.002, .0105), (.006, .010), (.006, 1e-9)], BAJA, 6, 'baut', (s,)) for u, w_ in ((1146, 957), (1197, 957), (1194, 985))]
    # oil cooler before the engine
    P = sisR([(1240, 940), (1290, 940), (1295, 990), (1224, 992), (1220, 965)], .10); lempeng(bulat(P, .010), -.112, .112, KASAR, .008, 'pendingin'); lempeng(bulat(sisR([(1255, 835), (1268, 832), (1272, 885), (1262, 900), (1250, 895)], .06), .006), -.085, .085, KASAR, .005, 'pendingin'); lempeng(bulat(sisR([(1262, 850), (1284, 862), (1294, 935), (1268, 938)], .08), .006), -.095, .095, (.03, .03, .031, .5, .3), .004, 'pendingin'); [kotak((0, .290 + .0125 * i, K(1289, 936 - 8.2 * i, 0)[2] + .004), (.17, .004, .010), 0, HITAM, .001, 'pendingin') for i in range(9)]
    # brake pedal right, shifter left with its rod, side stand
    pipa([(-.150, .245, .150, .009), (-.168, .262, .270, .009), (-.185, .330, .345, .009)], KILAP, 8, 'tuas'); kotak((-.205, .345, .352), (.075, .014, .050), 40, KARET, .005, 'tuas')
    pipa([(.165, .310, .270, .009), (.180, .345, .355, .009)], KILAP, 8, 'tuas'); pipa([(.172, .352, .358, .011), (.232, .352, .358, .011)], KARET, 9, 'tuas'); pipa([(.165, .310, .270, .009), (.175, .372, .055, .009)], KILAP, 8, 'tuas'); pipa([(.170, .376, .050, .011), (.225, .376, .050, .011)], KARET, 9, 'tuas'); pipa([(*J(845, 803, .19), .0050), (*J(1055, 815, .19), .0050)], KROM, 7, 'tuas'); cap(J(844, 803, .186), (1, 0, 0), [(0, .010), (.010, .010), (.010, 1e-9)], BAJA, 9, 'tuas', (1,)); cap(J(1060, 816, .186), (1, 0, 0), [(0, .010), (.010, .010), (.010, 1e-9)], BAJA, 9, 'tuas', (1,)); pipa([(*J(844, 803, .186), .009), (*J(884, 862, .18), .010)], KILAP, 8, 'tuas')
    lempeng(bulat(sisL([(826, 932), (862, 932), (868, 975), (858, 994), (828, 990), (818, 962)], .13), .006), .108, .142, ALU, .005, 'standar'); pipa([(*J(866, 988, .130), .012), (*J(930, 994, .140), .0105), (*J(1040, 1000, .150), .0095), (*J(1072, 992, .165), .0085)], ALU, 9, 'standar'); kotak(J(1074, 975, .165), (.018, .050, .030), 0, KASAR, .004, 'standar'); selang([J(868, 996, .128), J(900, 1003, .13), J(930, 1008, .13)], .0062, BAJA, 5, 3)

# ---------- engine: an air-cooled V of 45 degrees ----------
AP = np.array(K(1083, 922, 0))  # where the two cylinder lines meet: the crankshaft
def mesin():
    # cases
    lempeng(bulat(sisR([(1010, 830), (1160, 830), (1215, 880), (1205, 960), (1160, 984), (840, 984), (820, 930), (830, 850), (880, 800), (960, 800)], .10), .03), -.095, .100, MESIN, .012, 'karter')
    for s in (-1, 1):
        a = np.radians(22.5) * s; ey = np.array([0, np.cos(a), np.sin(a)]); ez = np.array([0, -np.sin(a), np.cos(a)]); T = lambda x, h, f: AP + np.array([x, 0, 0]) + ey * h + ez * f; sk = -np.degrees(a) * -1
        # barrel, fins with bare edges, head with its fins, rocker cover with bare strips
        kulit([[T(x, h, f) for x, f in bulat([(-.066, -.070), (.066, -.070), (.066, .070), (-.066, .070)], .045, 4)] for h in (.150, .400)], SIRIP, 'silinder')
        for i in range(12):
            h = .178 + .0168 * i; lb, pj = (.083, .088 + .0011 * i) if i < 11 else (.080, .096); E = bulat([(-lb, -pj), (lb, -pj), (lb, pj), (-lb, pj)], .022, 1); n = len(E)
            V = [T(x * k, h + d, f * k) for k, d in ((.70, .0016), (1, .0016), (1, -.0016), (.70, -.0016)) for x, f in E]; F = lambda r: [t for i_ in range(n) for u, w in [(r * n + i_, r * n + (i_ + 1) % n)] for t in ([u, w, u + n], [w, w + n, u + n])]
            for r, m in ((0, SIRIP), (1, TEPI), (2, SIRIP)): p = _isi('sirip', V, F(r), m); t = p['V'][p['F']]; c = t.mean(1) - T(0, h, 0); w = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); arah = {0: ey, 2: -ey}.get(r); g = w @ arah if arah is not None else (w * c).sum(1); p['F'] = np.where((g < 0)[:, None], p['F'][:, ::-1], p['F'])
        blok = lambda h0, h1, x, f, m, b=.006, r=.018, nama='kepala_silinder': kulit([[T(p * k, h, q * k) for p, q in bulat([(-x, -f), (x, -f), (x, f), (-x, f)], r, 2)] for h, k in ((h0, .97), (h0 + b, 1), (h1 - b, 1), (h1, .95))], m, nama)
        blok(.378, .408, .082, .100, SIRIP); [blok(.384 + .012 * i, .3875 + .012 * i, .087, .104, TEPI if i == 1 else SIRIP, .0008) for i in range(3)]
        blok(.412, .432, .092, .100, TEPI, .002); blok(.430, .470, .094, .101, MESIN); blok(.468, .492, .080, .088, MESIN, .008); kotak(T(0, .492, 0), (.13, .016, .05), sk, KILAP, .006, 'kepala_silinder')
        for x in (-1, 1): [putar(T(x * .062, .470, f), ey, [(0, .009), (.010, .009), (.010, 1e-9)], ALU, 8, 'baut') for f in (-.080, .080)]; kotak(T(x * .0945, .451, 0), (.004, .012, .13), sk, TEPI, .001, 'kepala_silinder'); [baut([tuple(T(x * .094, .451, f))], .006, BAJA) for f in (-.086, .086)]
        # push rods on the right, their bright sleeves
        for f, g in ((-.026, -.010), (.014, .026)): f, g = f * -s, g * -s; p0, p1 = T(-.108, .118, f * .6 - s * .010), T(-.094, .420, g - s * .018); d = p1 - p0; pipa([(*p0, .0095), (*(p0 + d * .52), .0095), (*(p0 + d * .53), .0080), (*p1, .0080)], COR, 9, 'batang_klep'); pipa([(*(p0 + d * .48), .0112), (*(p0 + d * .54), .0112)], COR, 9, 'batang_klep')
        kotak(T(-.110, .112, -s * .010), (.030, .030, .062), sk, TEPI, .004, 'tutup_tapet'); kotak(T(-.112, .090, -s * .010), (.030, .020, .074), sk, KILAP, .004, 'tutup_tapet')
        selang([T(-.05, .488, .02 * -s), T(-.05, .53, -.02 * -s), (.06, .665, AP[2] + .02 * s), (.085, .62, AP[2] + .012 * s)], .0050, KARET, 5, 2); putar(T(.090, .425, -s * .062), (1, 0, 0), [(0, .010), (.018, .010), (.020, .007), (.020, 1e-9)], KARET, 8, 'busi')
    kotak((0, .58, AP[2]), (.10, .10, .09), 0, KASAR, .015, 'masuk'); kotak((0, .655, AP[2] - .02), (.12, .06, .24), 0, HITAM, .02, 'rongga')
    # right side: cam cover with its round plate, gear box covers
    P = bulat(sisR([(1030, 838), (1048, 812), (1125, 818), (1134, 850), (1118, 895), (1085, 925), (1045, 930), (1030, 900)], .13), .016, 3); lempeng(P, -.095, -.150, COVER, .007, 'tutup_mesin', False); c = K(1080, 867, .150); putar(kan(c), (-1, 0, 0), [(-.002, .056), (.012, .055), (.018, .050), (.018, .047), (.013, .0455), (.013, .041), (.018, .039), (.020, .020), (.0205, 1e-9)], KILAP, 28, 'tutup_mesin'); putar(kan(c), (-1, 0, 0), [(.0125, .0465), (.0135, .0465), (.0135, .0415), (.0125, .0415)], TEPI, 28, 'tutup_mesin')
    [cap(K(u, v, .150), (1, 0, 0), [(-.004, .0068), (.004, .0064), (.004, 1e-9)], ALU, 6, 'baut', (-1,)) for u, v in ((1050, 829), (1083, 819), (1116, 836))]; [cap(K(u, v, .112), (1, 0, 0), [(-.012, .0068), (.004, .0064), (.004, 1e-9)], ALU, 6, 'baut', (-1,)) for u, v in ((1024, 870), (1024, 912), (1008, 929))]
    putar(kan(K(886, 808, .10)), (-1, 0, 0), [(-.02, .046), (.030, .045), (.036, .038), (.034, .022), (.038, .018), (.038, 1e-9)], KASAR, 20, 'tutup_mesin'); lempeng(bulat(sisR([(842, 795), (870, 768), (925, 762), (940, 800), (965, 830), (965, 900), (940, 908), (870, 908), (850, 890), (848, 850)], .11), .014), -.090, -.122, KASAR, .008, 'tutup_mesin', False)
    G = sisR([(885, 822), (940, 822), (948, 868), (958, 892), (948, 906), (880, 906), (870, 892), (880, 868)], .14); lempeng(bulat(G, .008), -.120, -.140, COVER, .008, 'tutup_mesin', False)
    for v0, v1, x, m in ((848, 853, .146, TEPI), (862, 872, .150, COVER), (882, 904, .156, COVER)): lempeng(bulat(sisR([(882, v0), (944, v0), (948, v1), (877, v1)], .145), .004), -.138, -x, m, .003, 'tutup_mesin', False)
    [cap(K(u, v, .124), (1, 0, 0), [(-.006, .0085), (.005, .008), (.005, 1e-9)], ALU, 6, 'baut', (-1,)) for u, v in ((890, 832), (941, 834), (855, 868), (962, 872), (860, 894), (962, 897), (852, 793), (915, 785))]
    # air cleaner on the right: a long rounded housing with a bright plate
    H = [(1004, 748), (1012, 706), (1034, 680), (1080, 664), (1142, 658), (1164, 672), (1176, 694), (1166, 735), (1138, 790), (1102, 796), (1032, 776)]; O = lambda k, x, dv=0: [kan(K(1088 + (u - 1088) * k, 726 + (v - 726) * k + dv, x)) for u, v in bulat([(a, b) for a, b in H], 14, 3)]
    kulit([O(.90, .120), O(.97, .128), O(1.0, .150), O(1.0, .196), O(.965, .212), O(.90, .220), O(.86, .221)], KASAR, 'saringan'); kulit([O(.88, .218), O(.86, .2265), O(.80, .231)], KILAP, 'saringan')
    D = bulat([(1050, 706), (1064, 698), (1162, 693), (1156, 728), (1066, 727), (1052, 718)], 6, 2); kulit([[kan(K(u, v, x)) for u, v in (D if k == 1 else ciut(D, 1.6))] for k, x in ((1, .229), (1, .2325), (0, .2340))], (.36, .36, .37, .34, .8), 'saringan'); kulit([[kan(K(u, v, x)) for u, v in ciut(D, 3.6)] for x in (.233, .2347)], (.045, .045, .047, .4, .5), 'saringan'); cap(K(1090, 711, .2345), (1, 0, 0), [(0, .0095), (.003, .009), (.004, .005), (.002, 1e-9)], KROM, 14, 'baut', (-1,)); kotak((-.115, *K(1088, 726, .115)[1:]), (.10, .08, .07), 0, KASAR, .01, 'saringan')
    # left side: primary cover, round derby plate, horn in the V, alternator
    P = bulat(sisL([(892, 890), (905, 858), (960, 838), (1080, 826), (1140, 806), (1190, 818), (1222, 860), (1224, 930), (1190, 966), (1120, 984), (960, 968), (910, 945)], .16), .022, 3); lempeng(P, .095, .165, COVER, .014, 'tutup_primer', False); lempeng(ciut(P, .016), .160, .172, COVER, .008, 'tutup_primer', False)
    c = J(1146, 898, .17); putar(c, (1, 0, 0), [(-.02, .118), (.006, .116), (.014, .110), (.016, .102), (.013, .099), (.014, .096), (.020, .093), (.022, .080), (.0225, 1e-9)], KILAP, 36, 'tutup_primer'); putar(c, (1, 0, 0), [(.0125, .1015), (.0145, .1015), (.0145, .0985), (.0125, .0985)], TEPI, 36, 'tutup_primer'); [putar(np.array(c) + [.019, .089 * np.sin(q), .089 * np.cos(q)], (1, 0, 0), [(0, .006), (.004, .0055), (.004, 1e-9)], ALU, 7, 'baut') for q in np.radians(90 + 72 * np.arange(5))]
    q = sisL([(930, 905), (945, 893), (970, 893), (985, 908), (975, 926), (945, 928)], .17); lempeng(bulat(q, .010, 3), .170, .176, KILAP, .002, 'tutup_primer', False); q = sisL([(990, 880), (1062, 866), (1062, 872), (990, 887)], .172); lempeng(q, .171, .176, KILAP, .002, 'tutup_primer', False)
    [cap(J(u, v, .165), (1, 0, 0), [(-.02, .0068), (.006, .0064), (.006, 1e-9)], ALU, 6, 'baut', (1,)) for u, v in ((921, 851), (992, 834), (1060, 818), (884, 900), (990, 972), (1053, 978), (1112, 982), (1184, 974), (1225, 920), (1212, 842))]
    lempeng(bulat(sisL([(1072, 822), (1100, 784), (1190, 786), (1210, 840)], .12), .014), .085, .122, KASAR, .008, 'tutup_primer', False); [cap(J(u, v, .122), (1, 0, 0), [(-.002, .008), (.005, .0075), (.005, 1e-9)], ALU, 6, 'baut', (1,)) for u, v in ((1116, 788), (1178, 797))]
    putar(J(823, 834, .02), (1, 0, 0), [(0, .046), (.10, .046), (.105, .040), (.105, 1e-9)], KASAR, 18, 'karter'); lempeng(bulat(sisL([(840, 850), (900, 842), (905, 900), (880, 940), (835, 930), (828, 880)], .12), .02), .08, .125, MESIN, .01, 'karter', False)
    HR = lambda k, x, L: [J(938 + (u - 938) * k, v, x) for u, v in L]; kulit([HR(1, x, [(898, 700), (912, 684), (964, 684), (978, 700), (962, 768), (914, 768)]) for x in (.09,)] + [HR(k, x, [(898, 700), (912, 684), (964, 684), (978, 700), (962, 768), (914, 768)]) for k, x in ((1, .128), (.95, .142), (.80, .150))], KILAP, 'klakson'); kulit([[J(u, v, x) for u, v in bulat([(898, 688), (908, 678), (968, 678), (980, 688), (972, 712), (904, 712)], 6, 2)] for x in (.085, .146, .155)], HGLOS, 'klakson'); lempeng(bulat(sisL([(922, 684), (922, 664), (938, 657), (954, 664), (954, 684)], .10), .006), .09, .106, ALU, .002, 'klakson'); cap(J(938, 673, .106), (1, 0, 0), [(0, .010), (.005, .009), (.005, 1e-9)], KASAR, 10, 'baut', (1,)); [lempeng([(z_ - .0012, y_) for z_, y_ in q_] + [(z_ + .0012, y_) for z_, y_ in q_[::-1]], .1495, .1515, HITAM, .0002, 'klakson', False) for q_ in (sisL([(927, 716), (931, 762)], .15), sisL([(949, 716), (945, 762)], .15))]

# ---------- exhaust: both pipes on the right, one silencer under each bag ----------
def knalpot():
    r = [.0215] * 40
    F1 = kurva([kan(K(1238, 722, .080)), kan(K(1240, 745, .110)), kan(K(1215, 800, .140)), kan(K(1180, 858, .150)), kan(K(1130, 912, .155)), kan(K(1080, 950, .150)), kan(K(1000, 962, .150)), kan(K(890, 958, .165)), kan(K(800, 950, .19))], 3); pipa([(*p, .0290) for p in F1], PIPA_H, 12, 'pipa_knalpot')
    F2 = kurva([kan(K(955, 712, .080)), kan(K(942, 730, .110)), kan(K(944, 765, .140)), kan(K(972, 815, .160)), kan(K(996, 868, .168)), kan(K(988, 905, .170)), kan(K(950, 926, .175)), kan(K(890, 930, .185)), kan(K(800, 932, .20))], 3); pipa([(*p, .0320) for p in F2], PIPA_H, 14, 'pipa_knalpot')
    for p, d in ((F1[1], F1[2] - F1[1]), (F2[1], F2[2] - F2[1])): putar(p, d, [(-.006, .038), (.008, .038), (.010, .030)], ALU, 14, 'klem')
    R = [((-.190, *K(884, 938, .19)[1:]), .038, .046), ((-.196, *K(840, 938, .196)[1:]), .040, .048), ((-.215, *K(720, 936, .215)[1:]), .040, .043), ((-.236, *K(610, 932, .236)[1:]), .040, .040)]; kulit([[(p[0] + a, p[1] + b, p[2]) for a, b in cincin(w, h, 18, 2.2)] for p, w, h in R], PIPA_H, 'pipa_knalpot'); kulit([[(-.190 + a, K(884, 938, .19)[1] + b, K(u, 938, .19)[2]) for a, b in cincin(w, h, 18, 2.2)] for u, w, h in ((890, .037, .044), (889, .040, .048), (880, .040, .048), (879, .038, .046))], RANGKA, 'klem')
    # link to the left side, below the gear box
    S = kurva([(-.150, .245, -.10), (-.10, .222, -.20), (0, .205, -.30), (.10, .205, -.40), (.180, .235, -.49), (.225, .268, -.575), (.236, .278, -.64)], 2); pipa([(*p, .0265) for p in S], PIPA_H, 10, 'pipa_kiri'); putar((.06, .205, -.36), (.8, 0, -.6), [(-.05, .03), (-.03, .042), (.03, .042), (.05, .03)], RANGKA, 14, 'pipa_kiri')
    for s in (1, -1):
        A, B = np.array([s * .236, .2795, -.612]), np.array([s * .236, .2700, -1.262]); d = B - A; O = lambda t, w, h, g=0, ujung=0: [tuple(A + d * t + np.array([a, b + g, -ujung * (b + .045) * .30])) for a, b in cincin(w, h, 20, 2.15)]
        kulit([O(.0, .040, .040), O(.004, .0445, .0455), O(.030, .0450, .046), O(.038, .0435, .0440), O(.050, .0445, .0455), O(.55, .0455, .0460), O(.93, .0450, .0440, 0), O(.955, .0445, .0435, 0, 1), O(.957, .0400, .0390, 0, 1), O(.900, .0385, .0375, 0, 1)], PIPA_H, 'knalpot'); kulit([O(.905, .0383, .0373, 0, 1), O(.900, .010, .010)], HITAM, 'knalpot')
        kotak((s * .200, .335, -.98), (.030, .060, .040), 0, RANGKA, .004, 'braket')

# ---------- wear and saving: the functions of gs.py with the measures of this bike ----------
def gambar():  # the picture of gs.py with another chart of the paint: hardly any marks, light dust low down behind the wheels
    im = _gambar(); G = np.asarray(im, float) / 255; G = np.where(G <= .04045, G / 12.92, ((G + .055) / 1.055) ** 2.4); g = np.random.default_rng(1750); x0, y0, x1, y1 = Q.PETAK['cat']; h, w = y1 - y0, x1 - x0
    def bising(s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    yy, zz = (YP - (np.arange(h) - 4) / SKALA)[:, None], ((np.arange(w) - 4) / SKALA + ZP)[None]; f = np.clip((.62 - yy) / .32, 0, 1) * (.16 + .06 * bising(40) + .05 * bising(9)) * np.where(np.abs(zz) > .35, 1, .6); f = np.clip(f + .10 * np.clip(bising(3) - 1.2, 0, 1) * np.clip((.70 - yy) / .3, 0, 1), 0, .4)
    G[y0:y1, x0:x1] = Q.DASAR * np.clip(np.exp(.020 * bising(30) + .010 * bising(4))[..., None] * (1 - f[..., None] * np.array([.30, .05, .10])) + f[..., None] * np.array([.0, .10, .06]), .3, 1.5); G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))
_gambar = Q.gambar; Q.gambar = gambar
def susun():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); q = np.abs(np.column_stack([L['C'][:, :3], L['RM']]) - np.array((*CAT[:3], CAT[3] + .006, CAT[4]))).max(1) < 2e-3; L['RM'][q, 0] = CAT[3]
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    Q.CAT, Q.AD, Q.AB, Q.EMAS, Q.SKALA, Q.ZP, Q.YP = CAT, AD, AB, PELEK, SKALA, ZP, YP; L, im = Q.aus(L); q = np.abs(L['C'][:, :3] - np.array(GARIS[:3])).max(1) < 2e-3; y0 = Q.PETAK['cat'][1]; L['UV'][q] = np.column_stack([(L['V'][q, 2] - ZP) * SKALA + 4, (YP - L['V'][q, 1]) * SKALA + y0 + 4]) / Q.NP; L['C'][q, :3] /= Q.DASAR; return L, im
def simpan():
    L, im = susun(); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_glide', [L], im, size); print('p_glide:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:14]: print(f'  {a:.3f} {np.arctan(a):.3f} rad', k, q)

if __name__ == '__main__': bangun(); simpan()

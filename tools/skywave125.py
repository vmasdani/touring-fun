# Builds the Swave 125 (jalan-desa/assets/models/p_skywave125.glb and .jpg), a scooter of 2007 with large thin 16 inch wheels, after photographs. Needs nothing outside the repository.
#
#   python -P tools/skywave125.py  and then  python -P tools/cat_motor.py skywave125        (--daftar: triangles per part, --miring: what touches the road first, --potong: points of the silencer, --licin: how far soft corners moved)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: the two hand levers and their holders (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the blocks of tools/xsr.py, srgt.py, aerok.py and the smooth skin licin() of wing.py. Nine photographs were fitted together
# (axles at z = +-0.6425). A(), B() and D() turn a pixel of an enlarged side photograph and a width x into a point: A the front half and B the rear half of the right side, D the rear half of the left side.
# No maker's name, model name or badge is on the bike; the colours are those of the real one.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G, aerok as A0, satria, wing
from srgt import balok, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, KROM, HITAM, PERAK, MERAH, RATA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, cincin, garis, cakram, arahkan
from aerok import lipat, sabuk, cer
from wing import licin, NORMAL
_isi = X._isi

AD, AB = np.array([.266, .6425]), np.array([.275, -.6425])  # axles: y, z
CAT, AKSEN = (.400, .006, .008, .30, .25), (.050, .051, .055, .30, .25)  # the paint: red all over, as in the sharpest photographs; the second paint of srgt.py is not used
PELEK = (.20, .203, .21, .38, .55); OREN = (.62, .25, .04, .14, 0); COR = (.24, .24, .245, .44, .6); GELAS = (.34, .35, .37, .08, .35); PER = (.42, .020, .012, .34, .1); LANTAI = (.024, .024, .025, .74, 0); DALAMAN = (.011, .011, .012, .56, 0); SILVER = (.34, .345, .355, .30, .55)
G.AD, G.AB, G.CAT, G.HITAMCAT, G.PELEK, G.SKALA, G.ZP, G.YP = AD, AB, CAT, AKSEN, PELEK, 452, -.925, .925  # the functions of srgt.py read these: wheels, wear and the chart of the paint (pixels per metre, its upper left corner)

# ---------- cameras of the two side photographs: focal length, place, turn ----------
def _kamera(c, W, T, s, x0, y0, sisi):
    c = np.array(c); w = c[4:]; t = np.linalg.norm(w); k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
    def f(a, b, x): d = np.array([(a / s + x0 - W / 2) / c[0], (b / s + y0 - T / 2) / c[0], 1.]) @ R; q = c[1:4] + d * ((x * sisi - c[1]) / d[0]); return np.array([x, q[1], q[2]])
    return f
K1, K7 = (1572.11725, -3.78642, .78498, -.11953, -2.17851, .03445, -2.21227), (1312.45505, 2.32806, .86369, -.23381, -2.06052, -.06689, 2.19066)
A, B, D = _kamera(K1, 801, 520, 3.6, 420, 0, -1), _kamera(K1, 801, 520, 3.6, 0, 140, -1), _kamera(K7, 1280, 720, 2.2, 540, 140, 1)
zy = lambda p: (p[2], p[1])  # for lempeng(): z, y
dua = lambda P, x0, x1, *a, **k: [lempeng(P, s * x0, s * x1, *a, **k) for s in (1, -1)]
def sekrup(p, n, r, mat=BAJA): putar(p, n, [(-.003, r), (.0012, r * .95), (.0016, r * .6), (-.0008, r * .5), (-.0008, 1e-9)], mat, 10, 'baut')
kembar = lambda p, n, r, mat=BAJA: [sekrup((s * p[0], p[1], p[2]), (s * n[0], n[1], n[2]), r, mat) for s in (1, -1)]

# ---------- wheels: six broad arms that sweep forward and fork into two spokes ----------
def roda(ax, R, RP, w, rw, nama, sudut):
    n0 = len(out); G.roda(ax, R, RP, w, rw, nama, sudut); del out[n0 + 3:]; y, z = ax; k = 48
    L = [(-rw, RP + .002), (-rw - .001, RP - .006), (-rw + .005, RP - .011), (-rw + .009, RP - .0155), (0, RP - .0165), (rw - .009, RP - .0155), (rw - .005, RP - .011), (rw + .001, RP - .006), (rw, RP + .002)]; m = len(L)
    arahkan(_isi(nama, [[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(m - 1) for a in [i * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])], PELEK), y, z, -1)
    putar((-.036, y, z), (1, 0, 0), [(0, 1e-9), (0, .028), (.005, .032), (.020, .036), (.052, .036), (.067, .032), (.072, .028), (.072, 1e-9)], PELEK, 16, nama)
    ti = lambda a, r: np.array([0, y + r * np.sin(a), z + r * np.cos(a)])
    def bilah(S):
        S = [(ti(np.radians(a), r), b, c) for a, r, b, c in S]; E = np.array([q[0] for q in S]); d = np.gradient(E, axis=0); R_ = []
        for (q0, b, c), t in zip(S, d): q = np.cross(t / np.linalg.norm(t), [1., 0, 0]); R_.append([q0 + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .30), (.72, 1), (-.72, 1), (-1, .30), (-1, -.30), (-.72, -1), (.72, -1), (1, -.30))])
        kulit(R_, PELEK, nama)
    for i in range(6):
        a = sudut + 60 * i; bilah([(a - 44, .028, .016, .024), (a - 30, .052, .0215, .0215), (a - 20, .078, .0235, .0185), (a - 13, .100, .0215, .0165), (a - 9, .114, .0185, .0155)])
        bilah([(a - 4, .098, .0085, .0150), (a + .5, .125, .0090, .0140), (a + 4.5, .152, .0075, .0125), (a + 7.5, RP - .013, .0085, .0125)]); bilah([(a - 18, .098, .0085, .0150), (a - 15.5, .125, .0080, .0140), (a - 12, .152, .0070, .0125), (a - 8, RP - .013, .0085, .0125)])
    for p in out[n0:]: p['roda'] = ax

def bangun():
    roda(AD, .2660, .2030, .037, .026, 'roda_depan', 28); roda(AB, .2750, .2030, .043, .030, 'roda_belakang', 20)
    cakram(AD, -.0560, .1060, .070, .0042, 48)
    for i in range(6): a = i * np.pi / 3 + .3; q = lambda r_, b: (AD[1] + r_ * np.cos(a + b), AD[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.42), q(.050, -.20), q(.078, -.13), q(.078, .07), q(.050, .05), q(.026, .42)]), -.034, -.0565, RANGKA, .002, 'dudukan')['roda'] = AD; c = q(.074, -.03); putar((-.0605, c[1], c[0]), (-1, 0, 0), [(0, .0066), (.0030, .0058), (.0030, .003), (.001, 1e-9)], BAJA, 8, 'baut')['roda'] = AD
    depan(); lampu(); garpu(); spatbor(); kepala(); jam(); stang(); perisai(); lantai(); badan(); buntut(); jok(); mesin(); kiri(); kanan(); knalpot(); belakang()

# ---------- apron: painted wings, black cowl between the lamps ----------
b, o1, o2, o3, o4, o5, o6, bi = (.157, .854, .383), (.156, .834, .411), (.150, .803, .448), (.140, .767, .490), (.124, .729, .529), (.100, .697, .553), (.066, .675, .590), (.019, .666, .632)  # outer edge of the lamp from its upper corner down
i1, i2, i3, i4, i5, i6 = (.126, .838, .418), (.094, .819, .455), (.066, .799, .492), (.050, .777, .530), (.038, .744, .574), (.028, .705, .609)  # its inner edge
a, p1, p2, c = (.162, .880, .316), (.170, .836, .345), (.180, .783, .402), (.168, .728, .487)
d, q = tuple(A(613, 850, .186)), tuple(A(690, 833, .180)); g1, g2, g3, g4, g5, g6, g7 = (tuple(A(*v)) for v in ((648, 912, .200), (700, 935, .204), (767, 966, .197), (710, 1040, .192), (600, 1125, .174), (530, 1185, .165), (490, 1255, .165)))
W = dict(a=a, p1=p1, p2=p2, c=c, b=b, o1=o1, o2=o2, o3=o3, o4=o4, o5=o5, o6=o6, d=d, q=q, g1=g1, g2=g2, g3=g3, g4=g4, g5=g5, g6=g6, g7=g7, k1=A(655, 868, .194), k2=A(760, 885, .187), k3=A(850, 902, .172), et=A(922, 928, .156), e=A(932, 985, .158), e1=A(890, 1050, .155), e2=A(800, 1130, .142), e3=A(740, 1180, .132), e4=A(690, 1225, .124), l=A(630, 1258, .118),
         u0=A(590, 560, .115), u1=(.078, .835, .405), u2=(.056, .806, .468), i1=i1, i2=i2, i3=i3, i4=(.046, .779, .533))
DALAM = (.03, .72, .25)
def depan():
    licin(W, ['a p1 o1 b', 'p1 p2 o2 o1', 'p2 c o3 o2', 'c q k2 k3 o4 o3', 'q d k1 k2', 'd g1 k1', 'k1 g1 g2 g3 k2', 'k2 g3 e k3', 'k3 e et', 'o4 k3 et o5', 'g3 g4 e1 e', 'g4 g5 e2 e1', 'g5 g6 e3 e2', 'g6 g7 l e4 e3'], CAT, DALAM, tekuk='k1-k2-k3-et k2-g3', nama='sayap', h=.042)
    licin(W, ['a b i1 u0', 'u0 i1 i2 u1', 'u1 i2 i3 u2', 'u2 i3 i4'], CAT, DALAM, nama='sayap_atas', h=.05)
    # chin under the lamps: painted lip that runs over to the wings
    R = dict(bi=(.0195, .664, .631), o6=o6, o5=o5, et=W['et'], e=W['e'], n0=(0, .662, .636), c0=(0, .642, .617), c1=(.040, .640, .603), c2=(.085, .636, .585), c3=(.125, .610, .578), c4=(.140, .585, .565), x0=(0, .640, .560), x1=(.085, .632, .535), x2=(.130, .585, .530))
    lipat(R, ['n0 bi o6 c1 c0', 'o6 o5 c2 c1', 'o5 et c3 c2', 'et e c4 c3', ('c0 c1 c2 x1 x0', KASAR), ('c2 c3 c4 x2 x1', KASAR)], CAT, (0, .70, .45), utuh=True, b=.0025, nama='dagu', lembut=36)
    # glossy cowl: mid line from the neck to the tip between the lamps, its edge along the painted strip and then along the lamps
    M = [A(x, y, 0) for x, y in ((568, 540), (612, 524), (660, 534), (712, 564), (770, 610), (832, 664), (888, 732), (938, 808), (974, 868), (988, 890))]
    E = [(.126, .884, .338), (.118, .886, .355), (.097, .864, .380), (.077, .837, .407), (.055, .808, .470), (.045, .781, .535), (.036, .746, .578), (.026, .707, .613), (.017, .678, .636), (.008, .668, .642)]; R_ = []; kk = [(0, 0), (.42, .004), (.62, -.001), (.80, .004), (1, -.001)]
    for m, e in zip(M, E): m = np.array(m); e = np.array(e); n = np.cross(e - m, [0, -.6, .8]); R_.append([m + (e - m) * t + np.array([0, .7, .7]) * (h + .012 * (1 - (2 * t - 1) ** 2) * (t > 0)) for t, h in kk])
    V = {f'{i}_{j}': v for i, r in enumerate(R_) for j, v in enumerate(r)}; lipat(V, [f'{i}_{j} {i}_{j+1} {i+1}_{j+1} {i+1}_{j}' for i in range(9) for j in range(4)], KILAP, (0, .72, .35), utuh=True, b=.0006, tebal=.005, nama='moncong', lembut=44)
    lipat(dict(a=(0, .862, .492), b=(.016, .858, .490), c=(.020, .838, .520), d=(0, .812, .548), a1=(0, .866, .500)), ['a b c d'], (.07, .07, .073, .25, .6), (0, .72, .35), utuh=True, b=.002, tebal=.003, nama='lencana')  # the plain shield where the badge was
    # shelf where the cowl meets the neck
    lipat(dict(a=(0, .884, .335), b=(.120, .884, .335), c=(.160, .878, .314), d=(.10, .872, .270), e=(0, .868, .262)), ['a b c d e'], PLASTIK, (0, .70, .30), utuh=True, b=.002, nama='rak_leher')
    for c_, s_ in (((0, .74, .345), (.20, .18, .07)), ((0, .68, .46), (.10, .05, .10)), ((0, .58, .365), (.19, .26, .07))): kotak(c_, s_, 0, HITAM, .02, 'rongga')
    lipat(dict(a=(0, .640, .562), b=(.088, .632, .538), c=(.128, .585, .528), d=(.122, .520, .440), e=(.112, .440, .372), f=(.110, .300, .340), a0=(0, .560, .440), e0=(0, .440, .368), f0=(0, .300, .338)), ['a b c d a0', 'd e e0 a0', 'e f f0 e0'], KASAR, (0, .55, .10), utuh=True, b=.003, nama='dinding_roda')
    putar((-.030, .612, .560), (0, -.1, 1), [(0, .030), (.018, .030), (.022, .026), (.022, .010), (.026, .009), (.026, 1e-9)], RANGKA, 18, 'klakson')
    W2 = {k: np.array(W[k]) for k in ('e', 'e1', 'e2', 'e3', 'e4', 'l')}; lipat({**W2, **{k + 'i': v * [1, 1, 1] + [-.022, -.006, -.020] for k, v in W2.items()}}, [f'{u} {v} {v}i {u}i' for u, v in zip(list(W2), list(W2)[1:])], KASAR, (.16, .55, .30), b=.002, tebal=.003, lapis=False, nama='bibir_sayap')

def lampu():  # an almond with a deep silver bowl: round main reflector below with its bulb, amber bulb in the narrow upper end, clear glass over it (modif.js)
    O = np.array([b, o1, o2, o3, o4, o5, o6, bi]); I = np.array([b, i1, i2, i3, i4, i5, i6, bi]); n = np.array([.28, .38, .88]); t_ = np.linspace(0, 1, 8); K = lambda P, s: np.array([np.interp(s, t_, P[:, j]) for j in range(3)])
    T = lambda s, t, h=0: K(O, s) * (1 - t) + K(I, s) * t + n * h; ring = [K(O, s) for s in t_] + [K(I, s) for s in t_[6:0:-1]]
    def bidang(P, F, m, nama='lampu'): P = np.array(P); F = np.array(F); t = P[F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n < 0; F[f] = F[f][:, ::-1]; [out.append(dict(name=nama, V=P * [s, 1, 1], F=F if s > 0 else F[:, ::-1], mat=m, UV=np.tile(X.PUTIH, (len(P), 1)), roda=None)) for s in (1, -1)]
    kisi = lambda a_, b_: [[i * b_ + j + k for k in t] for i in range(a_ - 1) for j in range(b_ - 1) for t in ((0, 1, b_), (1, b_ + 1, b_))]
    L0 = np.array(ring); m0 = L0.mean(0); dlm = lambda k, h: L0 * (1 - k) + m0 * k - n * h; P = np.vstack([L0 - n * .002, dlm(.06, .012), dlm(.12, .030)]); k = len(ring); F = [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + i] for j in range(2) for i in range(k)] + [[j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(2) for i in range(k)]; bidang(P, F, (.060, .060, .064, .2, .5))  # the black sloping wall round the bowl
    TR, GL = (.60, .61, .63, .12, .55), (.36, .365, .375, .16, .70); s = np.linspace(.05, .98, 21); t = np.linspace(.04, .96, 5); Q = [T(u, v, -.030 - .010 * np.sin(np.pi * v) + .0045 * (i % 2)) for i, u in enumerate(s) for v in t]; K_ = kisi(21, 5)  # the bowl: ribs across it in two tones
    for w, m in ((0, TR), (1, GL)): bidang(Q, [q_ for q_ in K_ if (min(q_) // 5) % 2 == w], m)
    c_ = T(.66, .50, -.026); u = T(.66, 0) - T(.66, 1); r0 = np.linalg.norm(u) * .47; u /= np.linalg.norm(u); v = np.cross(n / np.linalg.norm(n), u); N = n / np.linalg.norm(n); J = 24  # the main reflector: a dark rim, then a bowl of bright and dark sectors round the bulb
    P = [c_ + N * h + (u * np.cos(w) + v * np.sin(w) * 1.18) * r * r0 for r, h in ((1.06, .010), (1, .019), (.92, .017), (.86, .008), (.60, -.006), (.30, -.014)) for w in np.arange(J) * 2 * np.pi / J]; F = [[x, i, j] for j in range(5) for i in range(J) for x in ([j * J + i, j * J + (i + 1) % J, (j + 1) * J + i], [j * J + (i + 1) % J, (j + 1) * J + (i + 1) % J, (j + 1) * J + i])]
    for m, pil in ((GL, lambda i, j: j < 2), (TR, lambda i, j: j > 1 and (i // 2 + j) % 2 == 0), ((.27, .275, .285, .12, .75), lambda i, j: j > 1 and (i // 2 + j) % 2)): bidang(P, [x for x, i, j in F if pil(i, j)], m)
    bidang(P, [[5 * J, 5 * J + i, 5 * J + i + 1] for i in range(1, J - 1)], GL)
    for s_ in (1, -1):
        f = lambda p: np.array(p) * [s_, 1, 1]; putar(f(c_ - N * .016), f(N), [(0, .013), (.016, .012), (.026, .009), (.030, 1e-9)], (.66, .68, .70, .10, .3), 12, 'lampu'); putar(f(c_ + N * .012), f(N), [(0, .010), (.0025, .0095), (.003, 1e-9)], (.10, .10, .105, .2, .4), 12, 'lampu')
        z_ = T(.22, .48, -.026); putar(f(z_), f(N), [(0, .0165), (.004, .0160), (.006, .0115), (.006, .0110)], (.40, .405, .41, .12, .8), 16, 'lampu'); putar(f(z_), f(N), [(.002, .0110), (.010, .0100), (.015, .0065), (.017, 1e-9)], OREN, 14, 'sein')
        putar(f(T(.86, .42, -.022)), f(N), [(0, .0095), (.004, .009), (.004, .0065), (.001, .006), (.001, 1e-9)], (.06, .06, .065, .2, .4), 12, 'lampu')

# ---------- fork and front mudguard ----------
Zg = lambda y: .6425 - (y - .266) * .488
def garpu():
    L = lambda y, r, s: (s * .082, y, Zg(y), r); SL = RANGKA
    for s in (1, -1):
        pipa([L(.70, .0130, s), L(.48, .0130, s)], KROM, 12, 'garpu'); pipa([L(.500, .0145, s), L(.497, .0195, s), L(.470, .0195, s), L(.462, .0185, s), L(.320, .0180, s), L(.255, .0172, s), L(.240, .010, s)], SL, 14, 'kaki_garpu'); pipa([L(.506, .0165, s), L(.498, .0190, s)], KARET, 12, 'garpu')
        lempeng(bulat([(AD[1] - .020, .248), (AD[1] + .016, .244), (AD[1] + .022, .268), (AD[1] + .004, .300), (AD[1] - .030, .300)], .008), s * .066, s * .096, SL, .004, 'kaki_garpu'); putar((s * .094, *AD), (s, 0, 0), [(0, .0125), (.006, .0118), (.006, .0070), (.011, .0065), (.011, 1e-9)], BAJA, 8, 'as')
    y = .655; kulit([[(q[0], y + e, Zg(y) + q[1]) for q in bulat([(-.104, .022, .02), (-.104, -.022, .02), (-.04, -.040, .015), (.04, -.040, .015), (.104, -.022, .02), (.104, .022, .02)])] for e in (-.013, .013)], RANGKA, 'segitiga'); pipa([(0, .62, Zg(.62) - .030, .022), (0, .93, Zg(.93) - .030, .022)], RANGKA, 12, 'kepala'); pipa([(-.085, *AD, .007), (.085, *AD, .007)], BAJA, 8, 'as')
    putar((.034, *AD), (1, 0, 0), [(0, .030), (.012, .029), (.022, .022), (.028, .016), (.028, 1e-9)], SL, 18, 'roda_gigi_meter'); selang([(.056, .276, .625), (.070, .290, .585), (.094, .340, .520), (.096, .44, .475), (.070, .58, .41), (.04, .70, .33)], .0038, KARET, 5)
    # caliper behind the right leg with two pistons, its bracket, the hose
    z0 = lambda X_, Y_: zy(A(X_, Y_, .07)); lempeng(bulat([z0(845, 1415), z0(880, 1440), z0(882, 1490), z0(862, 1520), z0(826, 1530), z0(780, 1510), z0(772, 1450), z0(800, 1420)], .010), -.046, -.082, (.42, .33, .14, .38, .6), .005, 'kaliper')
    for X_, Y_ in ((850, 1442), (840, 1494)): p = A(X_, Y_, .07); putar((-.080, p[1], p[2]), (-1, 0, 0), [(0, .0205), (.009, .0195), (.012, .0150), (.012, 1e-9)], (.42, .33, .14, .38, .6), 16, 'kaliper')
    lempeng(bulat([z0(872, 1352), z0(905, 1390), z0(945, 1450), z0(925, 1475), z0(880, 1440), z0(840, 1400), z0(830, 1370)], .008), -.050, -.060, RANGKA, .002, 'kaliper')
    for X_, Y_, r in ((876, 1378, .0085), (915, 1458, .0095), (838, 1388, .0065), (778, 1480, .0062), (802, 1502, .0062), (795, 1450, .006)): p = A(X_, Y_, .07); sekrup((-.0835, p[1], p[2]), (-1, 0, 0), r)
    selang([A(795, 1425, .085) * [-1, 1, 1], A(800, 1330, .092) * [-1, 1, 1], A(815, 1270, .096) * [-1, 1, 1], A(780, 1215, .098) * [-1, 1, 1], A(770, 1130, .09) * [-1, 1, 1], (-.05, .66, .44)], .0048, KARET, 6); p = A(812, 1275, .096); kotak((-.096, p[1], p[2]), (.018, .016, .018), 10, BAJA, .003, 'klem')

def spatbor():  # a long blade over the tyre that grows into a lobe outside each fork leg
    S = dict(t0=A(1201, 1138, 0), t1=A(1190, 1139, .024), m1=A(1110, 1098, 0), m2=A(1010, 1066, 0), m3=A(915, 1050, 0), m4=(0, .566, .520), c1=A(1115, 1108, .030), c2=A(1015, 1085, .046), c3=A(925, 1075, .060), c4=(.072, .560, .520),
             w1=A(1095, 1146, .046), w2=A(1035, 1166, .058), w3=A(985, 1194, .070), w4=A(935, 1238, .091), w5=A(895, 1253, .105), w6=A(850, 1240, .111), w7=A(806, 1208, .112), h2=A(1000, 1115, .064), h3=A(930, 1112, .087), h4=A(868, 1122, .104), h5=A(800, 1150, .108))
    licin(S, ['t0 t1 c1 m1', 'm1 c1 c2 m2', 'm2 c2 c3 m3', 'm3 c3 c4 m4', 't1 w1 h2 c1', 'c1 h2 c2', 'c2 h2 h3 c3', 'w1 w2 h2', 'w2 w3 w4 h3 h2', 'w4 w5 w6 h4 h3', 'c3 h3 h4 c4', 'h4 h5 c4', 'w6 w7 h5 h4'], CAT, (0, .30, .62), utuh=True, tekuk='c1-h2-h3-h4', h=.040, R=.5, tebal=.004, b=.002, nama='spatbor')
    sabuk(AD, 98, 176, 9, garis([(98, .272), (115, .275), (150, .286), (176, .294)]), garis([(98, .050), (130, .062), (176, .060)]), garis([(98, .03), (176, .03)]), KASAR, 'spatbor_dalam')

# ---------- cover of the handlebar, neck ----------
def kepala():
    o = (0, .98, .22)
    # smoked visor: a tall rounded shell with two long flutes
    st = [(470, 290, .086, 500, 300), (512, 312, .108, 522, 345), (556, 354, .121, 545, 388), (600, 404, .094, 572, 428), (640, 450, .055, 616, 466), (668, 488, .018, 660, 492)]; V = {}
    for i, (x, y, w, X_, Y_) in enumerate(st):
        m, e = A(x, y, 0), A(X_, Y_, w)
        for j, (t, h) in enumerate(((0, 0), (.30, .0), (.46, .0055), (.60, .0), (.84, .0), (1, 0))): an = t * np.pi / 2; V[f'{i}_{j}'] = np.array([w * np.sin(an) ** .92, m[1] + (e[1] - m[1]) * (1 - np.cos(an)) ** .9, m[2] + (e[2] - m[2]) * (1 - np.cos(an)) ** .9]) + np.array([.3, .6, .7]) * h * (1 if 1 <= i <= 4 else 0)
    lipat(V, [f'{i}_{j} {i}_{j+1} {i+1}_{j+1} {i+1}_{j}' for i in range(5) for j in range(5)], KILAP, o, utuh=True, b=.0006, tebal=.005, nama='topeng_stang', lembut=46)
    L = {f'e{i}': np.array(V[f'{i}_5']) for i in range(6)}
    f = lambda i, t: np.array([np.interp(t, range(6), [V[f'{i}_{j}'][k] for j in range(6)]) for k in range(3)]) + [.0012, .0016, .0016]; W_ = lambda u, t: f(int(u), t) * (1 - u % 1) + f(min(int(u) + 1, 5), t) * (u % 1)
    lipat(dict(a=W_(4.55, 2.5), b=W_(4, 2.75), c=W_(3, 2.9), d=W_(2.35, 3.0), e=W_(2.15, 2.45), f=W_(3, 2.35), g=W_(4, 2.3)), ['a b g', 'b c f g', 'c d e f'], HITAM, o, utuh=True, b=.0008, tebal=.003, nama='topeng_stang', lembut=40)  # the long cut beside the ridge
    C = dict(L, n0=A(655, 499, 0), n1=A(610, 490, .050), n2=A(576, 500, .066), n00=A(590, 497, 0), nb0=A(566, 560, 0), nb=A(556, 560, .070), s1=A(505, 330, .170), s2=A(540, 400, .168), s3=A(535, 440, .165), s4=A(480, 455, .160), r1=A(470, 335, .172), b1=A(500, 500, .088), b2=A(500, 560, .078))
    lipat(C, ['e5 e4 n1 n0', 'e4 e3 n2 n1', 'n0 n1 n2 n00', 'e0 e1 s1 r1', 'e1 e2 s2 s1', 'e2 e3 s3 s2', 'e3 n2 b1 s4 s3', 'n2 nb b2 b1', 'n2 n00 nb0 nb'], PLASTIK, o, utuh=True, b=.003, nama='tutup_stang', lembut=34)
    # towards the rider: round bowl of the dials, arms to both sides, a pointed V below it
    bd = lambda x, t: O_ + np.array([x, .5426 * t, .84 * t])
    R = dict(r1=C['r1'], s4=C['s4'], e0=L['e0'], t0=A(470, 290, 0), h0=bd(0, .064), h1=bd(.060, .057), h2=bd(.098, .035), h3=bd(.108, .002), h4=bd(.084, -.032), h5=bd(.044, -.055), h6=bd(0, -.066), a1=(.168, 1.012, .226), a2=(.160, .968, .226), a3=(.122, .955, .216), g1=(.085, .942, .212), g2=(.046, .926, .214), g3=(0, .910, .222), v0=A(412, 615, 0), v1=A(415, 617, .050), b1=C['b1'], b2=C['b2'], j=(.140, .938, .252))
    lipat(R, ['t0 e0 h1 h0', 'e0 r1 h2 h1', 'r1 a1 h3 h2', 'a1 a2 a3 h3', 'h3 a3 g1 h4', 'h4 g1 g2 h5', 'h5 g2 g3 h6', 'a2 s4 j a3', 'a3 j b1 g1', 'g1 b1 b2 v1 g2', 'g2 v1 v0 g3', 'a1 r1 s4 a2'], PLASTIK, o, utuh=True, b=.0035, nama='tutup_stang_belakang', lembut=36)
    for c_, s_ in (((0, .99, .285), (.30, .06, .06)), ((0, .92, .292), (.10, .12, .06))): kotak(c_, s_, 0, HITAM, .01, 'rongga')
    for s in (1, -1): sekrup((s * .142, 1.003, .2275), (0, .3, -.95), .0065, HITAM)
    kotak((.140, .978, .2235), (.020, .010, .010), 20, (.45, .03, .02, .3, 0), .002, 'sakelar'); kotak((-.140, .980, .2235), (.024, .026, .010), 20, KASAR, .003, 'sakelar'); kotak((-.140, .980, .2215), (.016, .018, .010), 20, HITAM, .002, 'sakelar')

O_ = np.array([0, 1.019, .2360]); NJ = np.array([0, .84, -.5426])  # middle of the instrument, its normal
def jam():  # two round dials in chromed rims: a large speedometer at the left, a small fuel gauge at the right, warning lamps in the corners
    n = NJ; u, v = np.array([-1., 0, 0]), np.array([0, .5426, .84]); T = lambda a_, b_, h=0: O_ + u * a_ + v * b_ + n * h
    K = [(-.092, .008), (-.084, .034), (-.052, .054), (0, .060), (.052, .054), (.084, .034), (.092, .008), (.078, -.020), (.040, -.048), (0, -.062), (-.040, -.048), (-.078, -.020)]; Kb = lambda k, h: [T(a_ * k, b_ * k, h) for a_, b_ in K]; kulit([Kb(1.0, -.060), Kb(1.05, -.006), Kb(1.06, .0075), Kb(1.02, .0100), Kb(.97, .0075), Kb(.93, -.002)], KASAR, 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a_, b_, h) for a_, b_ in P], F, mt); t = p['V'][p['F']]; c_ = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c_ < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a_ for a_ in q_] for i in range(k) for q_ in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, h: gores([q_ for x0, y0, x1, y1 in L for q_ in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); PUT, RED = (.78, .80, .80, .5, 0), (.60, .06, .03, .5, 0); BIRU = (.018, .030, .105, .45, 0)
    def muka(c, r):
        Bt = [(np.cos(w), np.sin(w)) for w in np.arange(32) * np.pi / 16]; q_ = lambda k, h: [T(c[0] + x * r * k, c[1] + y * r * k, h) for x, y in Bt]; kulit([q_(1.10, -.004), q_(1.10, .0075), q_(1.04, .0115), q_(.985, .0105), q_(.975, .004)], (.42, .43, .44, .22, .8), 'jam'); gores([(c[0] + x * r, c[1] + y * r) for x, y in Bt], [[0, i, i + 1] for i in range(1, 31)], BIRU, .0046)
    def angka(x, y, w, h, s, t): B_ = dict(a=(0, h - t, w, h), d=(0, 0, w, t), g=(0, h / 2 - t / 2, w, h / 2 + t / 2), f=(0, h / 2, t, h), b=(w - t, h / 2, w, h), e=(0, 0, t, h / 2), c=(w - t, 0, w, h / 2)); return [(x + p, y + q_, x + r, y + z) for k in s for p, q_, r, z in [B_[k]]]
    DG = {'0': 'abcdef', '2': 'abged', '4': 'fgbc', '6': 'afgedc', '8': 'abcdefg', '1': 'bc'}; c = (-.029, .004); r = .039; muka(c, r); pol = lambda r_, a_, c_=c: (c_[0] + r_ * np.cos(np.radians(a_)), c_[1] + r_ * np.sin(np.radians(a_))); sd = lambda i: 188 - 13.2 * i
    gores([p for i in range(17) for p in (pol(.0365, sd(i)), pol(.0375, sd(i)), pol(.0375, sd(i + .96)), pol(.0365, sd(i + .96)))][:64], kisi(16), PUT, .0052); gores([p for i in range(17) for w, r_ in [(1.5, .0315) if i % 2 == 0 else (.8, .0340)] for p in (pol(r_, sd(i) + w * .6), pol(.0375, sd(i) + w), pol(.0375, sd(i) - w), pol(r_, sd(i) - w * .6))], kisi(17), PUT, .0054)
    for i, t in ((0, '0'), (2, '20'), (4, '40'), (6, '60'), (8, '80'), (10, '100'), (12, '120'), (14, '140'), (16, '160')): x, y = pol(.0258, sd(i)); [seg(angka(x - .0019 * len(t) + .0038 * j, y - .0026, .0030, .0052, DG[k], .0007), PUT, .0054) for j, k in enumerate(t)]
    seg([(c[0] - .012, c[1] - .0200, c[0] + .012, c[1] - .0135)], (.006, .006, .007, .5, 0), .0052); [seg(angka(c[0] - .0110 + .0039 * j, c[1] - .0190, .0028, .0046, DG[k], .0006), PUT, .0056) for j, k in enumerate('012486')]
    def jarum(c_, a_, L, w): e = np.radians(a_); d_ = np.array([np.cos(e), np.sin(e)]); k = np.array([-d_[1], d_[0]]); m = np.array(c_); gores([m - d_ * .007 + k * w, m - d_ * .007 - k * w, m + d_ * L - k * w * .4, m + d_ * L + k * w * .4], [[0, 1, 2], [0, 2, 3]], (.82, .80, .74, .5, 0), .0066); putar(T(*c_, .0045), n, [(0, .0048), (.0028, .0044), (.0034, 1e-9)], HITAM, 12, 'jarum')
    jarum(c, sd(0) - 1, .030, .0011); c2 = (.046, .006); muka(c2, .0275); pl = lambda r_, a_: pol(r_, a_, c2); gores([p for i in range(8) for p in (pl(.0205, 150 - 15 * i), pl(.0225, 150 - 15 * i), pl(.0225, 150 - 15 * (i + 1)), pl(.0205, 150 - 15 * (i + 1)))], kisi(8), PUT, .0054); gores([p for a_ in (150, 90, 30) for p in (pl(.0175, a_ + 1.5), pl(.0240, a_ + 2), pl(.0240, a_ - 2), pl(.0175, a_ - 1.5))], kisi(3), PUT, .0056)
    gores([pl(.0205, 150), pl(.0225, 150), pl(.0225, 132), pl(.0205, 132)], [[0, 1, 2], [0, 2, 3]], RED, .0058); x, y = c2[0] + .006, c2[1] - .017; seg([(x, y, x + .005, y + .008), (x - .001, y - .001, x + .006, y + .0005), (x + .006, y + .002, x + .0072, y + .007)], PUT, .0054); seg([(x + .001, y + .0045, x + .004, y + .0070)], BIRU, .0057); jarum(c2, 128, .020, .0009)
    for x, y, m in ((-.073, .024, (.50, .26, .03, .3, 0)), (.078, .022, (.05, .35, .12, .3, 0))): putar(T(x, y, -.002), n, [(0, .0082), (.0055, .0078), (.006, .0055), (.0045, .005)], HITAM, 14, 'jam'); putar(T(x, y, -.002), n, [(.0045, .0052), (.005, 1e-9)], tuple(np.array(m[:3]) * .4) + m[3:], 12, 'jam')

def stang():
    dt = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = dt['V'].astype(float), dt['F'].astype(int), dt['K'].astype(int); P0, P1 = np.array([.190, .996, .250]), np.array([.338, .986, .183])
    G2 = lambda P: (lambda a_: np.column_stack([np.sign(P[:, 0]) * (.186 + (a_ - .165) * .690), P[:, 1] - .047 - (a_ - .165) * .075, P[:, 2] + .006 + (a_ - .165) * .14]))(np.abs(P[:, 0]))
    for i, k in enumerate(dt['k0']):
        if int(k) not in (105, 111, 58, 59, 150, 152): continue
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u].copy(); s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); out.append(dict(name='kemudi', V=G2(P), F=f.reshape(-1, 3), mat=ALU if int(k) in (105, 111) else RANGKA, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        S_ = np.array([s, 1, 1]); f = lambda t, r: (*((P0 + (P1 - P0) * t) * S_), r); pipa([(s * .06, .985, .262, .011), f(-.1, .011), f(.9, .011)], RANGKA, 10, 'stang'); d_ = (P1 - P0) * S_; d_ /= np.linalg.norm(d_)
        pipa([f(.0, .0255), f(.20, .0255), f(.205, .0225), f(.255, .0225), f(.26, .0190), f(.285, .0158), f(.50, .0152), f(.86, .0158), f(.862, .0200), f(.93, .0200), f(.95, .0170), f(1.0, .0168), f(1.01, .0135)], KARET, 14, 'gagang'); [pipa([f(t, .0165), f(t + .016, .0171), f(t + .032, .0165)], KARET, 10, 'gagang') for t in np.linspace(.31, .79, 7)]
        # switch housing in two halves with its buttons
        pipa([f(-.02, .0235), f(.0, .0262), f(.19, .0262), f(.205, .0235)], RANGKA, 16, 'sakelar'); pipa([f(.095, .0268), f(.103, .0268)], HITAM, 16, 'sakelar'); up = np.array([0, .62, -.78])
        for t, w, h, m in ((.05, .016, .012, KASAR), (.15, .014, .014, (.06, .06, .062, .4, 0))) if s > 0 else ((.05, .014, .012, (.45, .03, .02, .35, 0)), (.15, .014, .012, KASAR)): kotak(np.array(f(t, 0))[:3] + up * .0255, (w, h, .009), 38, m, .002, 'sakelar')
        # lever holder and the rubber boot (left), brake pump with its cup (right)
        if s > 0: pipa([(.140, .990, .312, .016), (.180, .985, .316, .019), (.208, .982, .314, .017), (.228, .978, .312, .012)], KARET, 10, 'kemudi')
        else: kotak((-.162, .986, .300), (.050, .036, .030), 0, MESIN, .005, 'kemudi'); kotak((-.160, 1.026, .292), (.044, .032, .032), 8, KASAR, .006, 'kemudi'); kotak((-.160, 1.045, .293), (.048, .007, .036), 8, PLASTIK, .002, 'kemudi')
        # mirrors: rubber foot, stem with one bend, oval head with a fold along its back
        e0 = np.array([s * .174, 1.018, .276]); pipa([(*e0, .0130), (*(e0 + [s * .002, .030, -.002]), .0110), (*(e0 + [s * .002, .032, -.002]), .0080)], KARET, 12, 'spion'); H_ = np.array([s * .268, 1.148, .243]); selang([e0 + [s * .002, .028, -.002], e0 + [s * .005, .055, -.004], e0 + [s * .020, .080, -.010], H_ + [-s * .030, -.026, .010]], .0050, RANGKA, 8, 3)
        m = np.array([-s * .17, -.04, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); Bt = bulat([(.066, .020, .020), (.040, .043, .026), (-.020, .040, .026), (-.056, .012, .020), (-.058, -.014, .014), (-.030, -.034, .018), (.030, -.036, .024), (.064, -.016, .018)], .010, 3); O = lambda k, dn, gx=0, gy=0: [H_ + e * (x * k + gx) + v * (y * k + gy) + m * dn for x, y in Bt]
        kulit([O(.20, -.036, -.008, .004), O(.55, -.033, -.006, .003), O(.82, -.024, -.003), O(.97, -.010), O(1, -.001), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.925, -.001), O(.92, .0042)], (.5, .55, .6, .05, 1), 'cermin'); pipa([(*(H_ + e * x + v * y + m * h), .0016) for x, y, h in ((-.050, .000, -.020), (-.004, .010, -.0355), (.054, .012, -.019))], HITAM, 4, 'spion')
        selang([(s * .165, .975, .300), (s * .160, .945, .300), (s * .125, .925, .310), (s * .09, .905, .325), (s * .06, .875, .33)], .0052, KARET, 6); selang([(s * .150, .965, .290), (s * .138, .938, .290), (s * .09, .915, .312), (s * .05, .880, .32)], .0042, KARET, 5)

# ---------- inside of the leg shield: two open pockets, glossy flanks, the column that runs down into the spine ----------
def perisai():
    o = (.10, .60, .62); T = dict(a=a, p1=p1, p2=p2, c=c, q=q, d=d, **{k: W[k] for k in ('g1', 'g2', 'g3', 'g4', 'g5', 'g6')}); T = {k: np.array(v) + [-.004, 0, -.004] for k, v in T.items()}
    T.update({k: A(*v) for k, v in dict(c0=(413, 622, 0), c1=(425, 626, .050), d0=(440, 690, 0), d1=(447, 692, .054), e0=(459, 790, 0), e1=(468, 792, .058), f0=(465, 900, 0), f1=(474, 905, .062), h0=(457, 975, 0), h1=(466, 980, .063), j0=(400, 1140, 0), j1=(412, 1142, .058), k0=(345, 1240, 0), k1=(357, 1245, .050), l0=(290, 1297, 0), l1=(300, 1302, .040),
                                            m1=(500, 690, .088), m2=(690, 728, .160), m3=(694, 772, .166), m4=(600, 768, .140), m5=(502, 722, .090), n1=(540, 765, .112), n2=(505, 860, .092), n3=(560, 850, .150),
                                            r1=(520, 900, .096), r2=(565, 935, .140), r3=(640, 965, .172), r4=(660, 1010, .172), r5=(600, 1060, .158), r6=(556, 1105, .140), r7=(545, 1020, .115), t1=(482, 965, .070), t2=(515, 985, .092), t4=(460, 1325, .172), t5=(430, 1368, .128), t6=(365, 1298, .070)).items()})
    lipat(T, ['c0 c1 d1 d0', 'd0 d1 e1 e0', 'e0 e1 f1 f0', 'f0 f1 h1 h0', 'h0 h1 j1 j0', 'j0 j1 k1 k0', 'k0 k1 l1 l0', 'c1 a p1 m1 d1', 'p1 p2 m2 m1', 'd1 m1 m5 n1 n2 e1', 'n1 n3 n2', 'm5 m4 n3 n1', 'm4 m3 c q n3', 'p2 c m3 m2', 'n3 q d', 'e1 n2 r1 f1', 'n2 n3 d r2 r1', 'd g1 r3 r2', 'g1 g2 g3 r3', 'g3 g4 r4 r3', 'g4 g5 r5 r4', 'g5 g6 r6 r5', 'f1 r1 t2 t1 h1', 'r1 r2 r7 t2', 'r7 r6 t2'], DALAMAN, o, utuh=True, b=.0028, nama='perisai', lembut=30)
    # floors of the two pockets
    dlm = np.array([-.030, -.004, .050]); P = {k: np.array(T[k]) for k in ('m1', 'm2', 'm3', 'm4', 'm5')}; lipat({**P, **{k + 'i': v + dlm for k, v in P.items()}}, [f'{u} {v} {v}i {u}i' for u, v in zip(('m1', 'm2', 'm3', 'm4', 'm5'), ('m2', 'm3', 'm4', 'm5', 'm1'))] + ['m1i m2i m3i m4i m5i'], HITAM, tuple(sum(P.values()) / 5 + [0, 0, -.2]), b=.001, tebal=.002, lapis=False, nama='saku', lembut=0); out[-1]['F'] = out[-1]['F']
    P = {k: np.array(T[k]) for k in ('r2', 'r3', 'r4', 'r5', 'r6', 'r7')}; L = list(P); dlm = np.array([-.020, .0, .045]); lipat({**P, **{k + 'i': v + dlm for k, v in P.items()}}, [f'{u} {v} {v}i {u}i' for u, v in zip(L, L[1:] + L[:1])] + [' '.join(k + 'i' for k in L)], HITAM, tuple(sum(P.values()) / 6 + [0, 0, -.2]), b=.001, tebal=.002, lapis=False, nama='saku', lembut=0)
    lipat(dict(a=A(528, 1020, .118), b=A(648, 1018, .176), c=A(640, 1034, .174), d=A(532, 1036, .118)), ['a b c d'], KILAP, o, b=.002, nama='palang_saku')
    # glossy flank from the pocket down to the foot board
    licin({k: T[k] for k in ('h1', 't1', 't2', 'r6', 'g6', 'j1', 'k1', 'l1', 't4', 't5', 't6')} | dict(g7=np.array(g7) + [-.004, 0, -.004]), ['h1 t1 t2 r6 j1', 'r6 g6 g7 t4 k1 j1', 'k1 t4 t5 t6', 'k1 t6 l1'], DALAMAN, o, nama='panggul_dalam', h=.06, tekuk='k1-t4')
    # key with its ring, bag hook, screws
    p = A(482, 640, .086) * [-1, 1, 1] + [-.002, 0, -.003]; N_ = np.array([-.50, .22, -.84]); putar(p, N_, [(-.004, .0245), (.0015, .0240), (.0025, .0215), (.0015, .0205), (.0015, 1e-9)], ALU, 22, 'kunci'); putar(p, N_, [(.001, .0100), (.006, .0095), (.006, 1e-9)], BAJA, 14, 'kunci'); kotak(p + N_ * .007, (.0022, .011, .003), 0, HITAM, .0003, 'kunci'); kotak(p + N_ * .020 + [0, -.002, 0], (.0025, .020, .026), 14, BAJA, .0008, 'kunci'); kotak(p + N_ * .036 + [0, -.006, 0], (.006, .024, .022), 14, KASAR, .004, 'kunci')
    kotak((0, .735, .2890), (.050, .044, .014), -8, KASAR, .005, 'gantungan_tas'); kulit([[(x * w, y, z + dz) for x, dz in ((-1, 0), (-.6, -.004), (.6, -.004), (1, 0), (.6, .004), (-.6, .004))] for y, z, w in ((.722, .290, .012), (.722, .270, .013), (.732, .262, .014), (.748, .259, .014), (.756, .263, .011))], KASAR, 'gantungan_tas')
    kembar(A(583, 877, .172), (.3, .1, -.95), .0068); kembar(A(520, 648, .118), (.3, .2, -.93), .0060, HITAM)

# ---------- lower leg shield and sill (painted), foot boards, wall of the spine ----------
ps = dict(f0=(.080, .256, .275), f1=(.177, .2215, .300), f2=(.184, .262, .306), f3=(.176, .2455, .050), f4=(.159, .2925, -.147), f5=(.126, .300, -.120), f6=(.108, .293, -.030), f7=(.086, .272, .120))
def lantai():
    S = dict(g7=g7, t4=A(460, 1325, .176), t7=A(515, 1535, .166), l=W['l'], w1=A(578, 1308, .122), w2=A(541, 1370, .118), w3=A(542, 1480, .128), w4=A(553, 1592, .130), f2=ps['f2'], f1=(.180, .2185, .303), v=A(515, 1628, .140), v2=(.120, .196, .250), f3=(.179, .2425, .050), f4=(.162, .2895, -.150), s1=(.150, .205, .050), s2=(.140, .235, -.130))
    licin(S, ['g7 l w1 t4', 't4 w1 w2 t7', 't7 w2 w3 f2', 'f2 w3 w4 f1', 'f1 w4 v', 'f1 v v2 s1 f3', 'f3 s1 s2 f4'], CAT, (.05, .32, .15), nama='panggul', h=.045, R=1.5)
    lipat({**ps, 't4': A(460, 1325, .172), 't5': A(430, 1368, .124), 't7': A(515, 1535, .162), 'h1': A(425, 1450, .058), 'hb': A(432, 1520, .066)}, ['t4 t5 f0 t7', 't7 f0 f1 f2', 't5 h1 hb f0'], PLASTIK, (.16, .22, .40), b=.002, nama='panggul_bawah')
    lipat(ps, ['f0 f1 f3 f7', 'f7 f3 f6', 'f3 f4 f5 f6'], LANTAI, (.10, .10, .05), b=.003, tebal=.010, nama='papan')
    Pd = lambda u, t, h=.0: (lambda z: np.array([np.interp(z, [-.12, -.03, .12, .275], [.126, .108, .086, .080]) * (1 - t) + np.interp(z, [-.147, .05, .30], [.159, .176, .177]) * t, np.interp(z, [-.12, -.03, .12, .275], [.300, .293, .272, .256]) * (1 - t) + np.interp(z, [-.147, .05, .30], [.2925, .2455, .2215]) * t + h, z]))(u)
    for i in range(9): z = .262 - .036 * i; L = [(*Pd(z - .030 * t, t, .001), .0028) for t in (.10, .5, .92)]; [pipa([(s * x, y, zz, r) for x, y, zz, r in L], KASAR, 4, 'alur_kaki') for s in (1, -1)]
    for t in (.06, .96): L = [(*Pd(z, t, .0015), .0030) for z in (.285, .12, .04, -.04, -.11)]; [pipa([(s * x, y, zz, r) for x, y, zz, r in L], PLASTIK, 4, 'alur_kaki') for s in (1, -1)]
    for z, t in ((.232, .55), (-.055, .5)): kembar(Pd(z, t, .003), (.15, 1, 0), .0085, HITAM)
    # wall between the side panel and the board
    D_ = dict(w0=A(425, 1450, .056), w1=A(300, 1425, .051), w2=A(200, 1395, .054), w3=A(100, 1365, .066), w4=A(0, 1325, .088), w5=B(1500, 870, .104), w6=B(1440, 905, .122), w7=B(1390, 960, .136), f0=ps['f0'], f7=ps['f7'], f6=ps['f6'], f5=ps['f5'], ff=A(436, 1522, .064)); lipat(D_, ['w0 w1 w2 f7 f0 ff', 'w2 w3 w4 f6 f7', 'w4 w5 w6 f5 f6', 'w6 w7 f5'], PLASTIK, (0, .32, .05), b=.003, nama='dinding_kaki', lembut=34)
    for p in (A(389, 1427, .050), A(405, 1500, .062), (.099, .302, -.044)): kembar(p, (1, .1, 0), .0078)
    lipat(dict(a=(.150, .207, .050), b=(.140, .233, -.130), v=(.122, .194, .250), w=A(553, 1594, .126), x=(.110, .260, .330), a0=(0, .205, .050), b0=(0, .225, -.130), v0=(0, .192, .250), w0=(0, .205, .320), x0=(0, .30, .338)), ['a b b0 a0', 'a v v0 a0', 'v w w0 v0', 'w x x0 w0'], KASAR, (0, .32, .10), utuh=True, b=.003, nama='perut')
    for c_, s_ in (((0, .31, .12), (.09, .14, .30)), ((0, .30, -.06), (.17, .10, .16))): kotak(c_, s_, 0, HITAM, .02, 'rongga')

# ---------- spine and cowl under the seat (black), painted side panels ----------
def badan():
    S = dict(t0=A(80, 888, 0), t1=A(70, 893, .062), t2=B(1584, 392, .086), t3=B(1440, 415, .108), t4=B(1250, 438, .118), t5=B(1060, 455, .117), m0=A(50, 1005, 0), m1=A(46, 1005, .056), m2=A(0, 1010, .080), b0=A(31, 1095, 0), b1=A(34, 1098, .050), b2=A(5, 1110, .078),
             u1=B(1300, 556, .113), u2=B(1450, 621, .116), u3=A(20, 1156, .119), u4=A(100, 1215, .101), u5=A(200, 1275, .072), u6=A(300, 1306, .050), n1=B(1440, 540, .106), s0=A(100, 1190, 0), s1=A(96, 1193, .036), r0=A(200, 1264, 0), r1=A(196, 1267, .034), q0=A(284, 1297, 0), q1=A(284, 1299, .034))
    licin(S, ['t0 t1 m1 m0', 't1 t2 m2 m1', 't2 t3 n1 m2', 't3 t4 u1 n1', 't4 t5 u1', 'm0 m1 b1 b0', 'm1 m2 b2 b1', 'm2 n1 b2', 'n1 u1 u2 b2', 'b0 b1 s1 s0', 'b1 b2 u3 u4 s1', 'b2 u2 u3', 's0 s1 r1 r0', 's1 u4 u5 r1', 'r0 r1 q1 q0', 'r1 u5 u6 q1'], PLASTIK, (0, .45, -.10), utuh=True, tekuk='b1-s1-r1-q1', nama='tulang', h=.055)
    P = dict(k0=B(905, 556, .134), k1=B(1100, 581, .144), k2=B(1300, 616, .146), k3=B(1440, 634, .141), k4=A(20, 1158, .129), k5=A(100, 1217, .106), k6=A(200, 1277, .076), k7=A(305, 1309, .054), l0=A(425, 1448, .060), l1=A(300, 1423, .055), l2=A(200, 1393, .058), l3=A(100, 1363, .070), l4=A(0, 1323, .092), l5=B(1500, 868, .108), l6=B(1440, 903, .126), l7=B(1390, 957, .141), l8=B(1300, 949, .153), l9=B(1200, 829, .160), la=B(1125, 740, .158), lb=B(1110, 700, .156), lc=B(1040, 647, .151), ld=B(995, 638, .141), le=B(930, 588, .134),
             n0=B(1240, 690, .156), n1=B(1365, 676, .149), n2=B(1480, 668, .138), n3=B(1584, 712, .116), n4=B(1590, 786, .108), n5=B(1505, 828, .124), n6=B(1425, 765, .146), c1=B(1440, 850, .140), c2=B(1290, 800, .163), m5=A(100, 1290, .090), m6=A(200, 1335, .068))
    licin(P, ['k0 k1 n0 lc ld le', 'k1 k2 n1 n0', 'k2 k3 n2 n1', 'k3 k4 n3 n2', 'k4 k5 m5 n4 n3', 'k5 k6 m6 m5', 'k6 k7 l0 l1 m6', 'm6 l1 l2', 'm5 m6 l2 l3', 'n4 m5 l3 l4', 'n5 n4 l4 l5', 'n5 l5 l6 c1', 'n6 n5 c1', 'n0 n1 n6 c2', 'n6 c1 c2', 'lc n0 c2 la lb', 'la c2 l9', 'c2 c1 l6 l7 l8 l9'], CAT, (0, .42, -.10), tekuk='la-c2-c1-l6', nama='sisi', h=.046)
    # the intake behind the knee: a dark hollow with one painted blade across it
    H = {k: P[k] for k in ('n1', 'n2', 'n3', 'n4', 'n5', 'n6')}; L = list(H); g = np.array([-.026, -.004, -.006]); lipat({**H, **{k + 'i': np.array(v) + g for k, v in H.items()}}, [f'{u} {v} {v}i {u}i' for u, v in zip(L, L[1:] + L[:1])] + [' '.join(k + 'i' for k in L)], HITAM, tuple(np.mean(list(H.values()), 0) + [.25, 0, 0]), b=.001, tebal=.002, lapis=False, nama='lubang_sisi', lembut=0)
    lipat(dict(a=B(1368, 682, .149), b=B(1450, 705, .144), c=B(1590, 768, .111), d=B(1588, 786, .109), e=B(1470, 742, .140), f=B(1410, 712, .146)), ['a b c d e f'], CAT, (0, .42, -.10), b=.003, tebal=.008, nama='bilah_sisi')
    kembar(B(1362, 650, .1475), (1, .2, 0), .0078); kembar(B(1315, 888, .158), (1, -.1, .1), .0078); kembar(B(943, 576, .1355), (1, .2, 0), .0070); kembar(A(300, 1365, .0555), (1, .1, 0), .005, HITAM)
    for c_, s_ in (((0, .50, -.20), (.18, .18, .20)), ((0, .44, -.04), (.07, .16, .14)), ((0, .605, -.35), (.17, .07, .22)), ((0, .37, .09), (.05, .07, .20))): kotak(c_, s_, 0, HITAM, .02, 'rongga')
    lipat(dict(a=B(905, 560, .128), b=B(930, 592, .128), c=B(1000, 645, .132), d=B(1108, 705, .148), e=B(1125, 745, .150), f=B(1200, 835, .150), g=B(1300, 952, .145), a1=(.06, .54, -.40), c1=(.06, .47, -.34), e1=(.06, .42, -.27), g1=(.06, .30, -.15)), ['a b c c1 a1', 'c d e e1 c1', 'e f g g1 e1'], KASAR, (.10, .45, -.05), b=.002, lapis=True, nama='tutup_dalam')

# ---------- painted tail, grab rail, rear lamp, mudguard ----------
TL = dict(t0=B(212, 190, 0), t1=B(222, 194, .036), y1=B(428, 340, .092), y2=B(420, 352, .088), b1=B(283, 318, .046), b0=B(279, 320, 0), m0=B(240, 250, 0), m1=B(250, 255, .040))
def buntut():
    S = dict(c0=B(208, 146, 0), c1=B(330, 178, 0), c2=B(450, 214, 0), c3=B(560, 240, 0), U0=B(213, 149, .020), M0=B(213, 164, .036), L0=B(222, 186, .036), U1=B(330, 188, .072), M1=B(318, 212, .094), L1=B(310, 254, .070), U2=B(450, 230, .108), M2=B(440, 272, .125), L2=B(430, 340, .092), U3=B(640, 288, .121), M3=B(620, 342, .138), L3=B(600, 430, .094), U4=B(800, 340, .120), M4=B(790, 408, .139), L4=B(760, 509, .102), U5=B(1060, 455, .117), M5=B(1040, 505, .136), L5=B(1000, 566, .124), U6=B(1300, 555, .116), M6=B(1290, 588, .133), L6=B(1300, 614, .137), E=B(1452, 626, .122))
    licin(S, ['c0 c1 U1 U0', 'c1 c2 U2 U1', 'c2 c3 U3 U2', 'c0 U0 M0', 'U0 U1 M1 M0', 'M0 M1 L1 L0', 'U1 U2 M2 M1', 'M1 M2 L2 L1', 'U2 U3 M3 M2', 'M2 M3 L3 L2', 'U3 U4 M4 M3', 'M3 M4 L4 L3', 'U4 U5 M5 M4', 'M4 M5 L5 L4', 'U5 U6 M6 M5', 'M5 M6 L6 L5', 'U6 E M6', 'M6 E L6'], CAT, (0, .60, -.50), utuh=True, tekuk='U0-U1-U2-U3', lembut=46, nama='buntut_cat', h=.045)
    # rear lamp: clear glass with the red pane low in the middle, amber bulbs at the sides, a fluted bowl behind
    o = (0, .76, -.55); lipat(TL, ['t0 t1 m1 m0', ('m0 m1 b1 b0', MERAH), 't1 y1 y2 b1 m1'], GELAS, o, utuh=True, b=.0018, tebal=.004, nama='lampu_belakang', belakang=HITAM, lembut=20); qq = {k: np.array(v) for k, v in TL.items()}
    for s in (1, -1):
        for i in range(7): x = .004 + .0048 * i; f = lambda t, h: (lambda p0, p1: (s * x, *(p0 + (p1 - p0) * t + [h, -h])[:2]))(qq['t0'][1:], qq['m0'][1:]); pipa([(*f(.12, .0010), .0012), (*f(.94, .0010), .0012)], (.62, .63, .65, .12, .3), 4, 'lampu_belakang')
        nn = np.cross(qq['y1'] - qq['t1'], qq['b1'] - qq['t1']); nn *= np.sign(nn[0]) / np.linalg.norm(nn)
        for i in range(6): t = .18 + .12 * i; p0, p1 = qq['t1'] * (1 - t) + qq['y1'] * t, qq['b1'] * (1 - t) + qq['y2'] * t; pipa([(*((p0 * .92 + p1 * .08 + nn * .0012) * [s, 1, 1]), .0012), (*((p0 * .10 + p1 * .90 + nn * .0012) * [s, 1, 1]), .0012)], (.60, .58, .56, .12, .3), 4, 'lampu_belakang')
        p0 = (qq['t1'] + qq['y1'] * 1.6 + qq['b1'] * 1.4) / 4; putar(p0 * [s, 1, 1] - nn * [s, 1, 1] * .002, nn * [s, 1, 1], [(0, .0170), (.0035, .0165), (.0055, .0110), (.0062, 1e-9)], OREN, 16, 'sein_belakang'); kotak((s * .038, *((qq['m1'] + qq['b1']) / 2 + [0, -.002, -.003])[1:]), (.008, .010, .006), 35, BAJA, .002, 'lampu_belakang')
    lipat(dict(b0=B(282, 324, 0), b1=B(286, 322, .044), y2=B(424, 356, .086), L2=B(434, 344, .090), L3=B(604, 434, .090), L4=B(764, 513, .096), L5=B(1000, 570, .118), i3=B(600, 452, .060), i4=B(760, 520, .065), i5=B(960, 560, .080), r1=B(440, 365, .070), r0=B(445, 365, 0), i30=B(600, 452, 0), i40=B(760, 520, 0), i50=B(960, 560, 0)), ['b0 b1 y2 r1 r0', 'y2 L2 L3 i3 r1', 'L3 L4 i4 i3', 'L4 L5 i5 i4', 'r0 r1 i3 i30', 'i30 i3 i4 i40', 'i40 i4 i5 i50'], KASAR, (0, .74, -.50), utuh=True, b=.002, nama='alas_buntut')
    # mudguard: a broad tongue with a raised middle, plate holder on top
    U = dict(a0=B(440, 352, 0), a1=B(440, 358, .070), b0=B(345, 408, 0), b1=B(350, 412, .076), c0=B(290, 498, 0), c1=B(300, 502, .070), d0=B(205, 620, 0), d1=B(216, 628, .064), e0=B(122, 726, 0), e1=B(134, 736, .058), f0=B(34, 826, 0), f1=B(52, 818, .040), B1=B(470, 450, .092), B2=B(395, 482, .092), C1=B(330, 545, .084), D1=B(240, 660, .076), E1=B(146, 770, .068), F1=B(80, 800, .052), G1=B(600, 448, .096), G0=B(560, 400, .090))
    lipat(U, ['a0 a1 b1 b0', 'b0 b1 c1 c0', 'c0 c1 d1 d0', 'd0 d1 e1 e0', 'e0 e1 f1 f0', 'a1 B1 B2 b1', 'b1 B2 C1 c1', 'c1 C1 D1 d1', 'd1 D1 E1 e1', 'e1 E1 F1 f1', 'a1 G0 G1 B1'], PLASTIK, (0, .48, -.72), utuh=True, b=.003, tebal=.004, nama='spatbor_belakang', lembut=40)
    p0, p1 = B(338, 424, 0), B(250, 515, 0); lempeng(bulat([zy(p0), (p0[2] - .016, p0[1] + .004), (p1[2] - .012, p1[1] - .002), zy(p1)], .002), -.055, .055, KASAR, .002, 'dudukan_pelat'); m = B(196, 634, 0); kotak((0, m[1], m[2] - .004), (.050, .036, .010), 32, MERAH, .002, 'mata_kucing')
    sabuk(AB, 70, 150, 9, garis([(70, .300), (150, .300)]), garis([(70, .062), (150, .070)]), garis([(70, .03), (150, .03)]), KASAR, 'spatbor_dalam')
    # grab rail: one flat bar from the left foot round the end of the seat to the right foot
    O = [(298, 92, 0, 106), (310, 94, .046, 108), (345, 104, .082, 134), (420, 142, .110, 192), (520, 198, .124, 234), (600, 246, .132, 272), (646, 288, .133, 294)]; R = {}
    for i, (x, y, w, yb) in enumerate(O): p0, p1 = B(x, y, w), B(x + 6, yb, w * .97); q0 = np.array([max(w - .022, 0), p0[1] - .002, p0[2] + (.030 if i < 2 else .010)]); R.update({f'a{i}': p0, f'b{i}': p1, f'c{i}': [q0[0], p1[1] + .004, q0[2]], f'd{i}': q0})
    lipat(R, [f'{u}{i} {u}{i+1} {v}{i+1} {v}{i}' for i in range(5) for u, v in ('ab', 'bc', 'cd', 'da')] + ['a5 a6 b6 b5', 'b5 b6 c5', 'c5 b6 a6 d5', 'd5 a6 a5'], SILVER, tuple(B(430, 180, .07)), utuh=True, b=.0035, tebal=.003, lapis=False, nama='pegangan', lembut=30)
    kotak((0, .735, -.66), (.15, .05, .20), 0, HITAM, .02, 'rongga'); kotak((0, .67, -.54), (.16, .08, .20), 0, HITAM, .02, 'rongga')

# ---------- seat: two levels, a narrow nose ----------
def jok():
    top = [B(x, y, 0) for x, y in ((425, 128), (440, 124), (520, 128), (650, 142), (760, 152), (860, 169), (960, 196), (1060, 215), (1160, 226), (1260, 227), (1360, 218), (1440, 211), (1500, 220), (1540, 238), (1580, 268))] + [A(x, y, 0) for x, y in ((20, 756), (50, 781), (85, 815), (118, 842), (131, 847))]; at = garis([(p[2], p[1]) for p in top])
    bawah = [B(x, y, w) for x, y, w in ((430, 140, .07), (560, 214, .115), (700, 284, .125), (800, 334, .125), (1060, 452, .125), (1250, 436, .124), (1440, 412, .112), (1584, 390, .092))] + [A(70, 890, .07), A(110, 878, .04), A(128, 862, .02)]; bw = garis([(p[2], p[1]) for p in bawah]); z0, z1 = top[0][2], top[-1][2]
    lb = garis([(z0, .040), (z0 + .012, .062), (-.66, .090), (-.58, .108), (-.48, .122), (-.38, .131), (-.28, .134), (-.18, .128), (-.10, .114), (-.03, .094), (.02, .076), (.05, .060), (.068, .040), (z1, .016)]); zz = [z0, z0 + .006, z0 + .018, -.68, -.64, -.59, -.54, -.49, -.44, -.40, -.36, -.32, -.27, -.22, -.17, -.12, -.08, -.04, -.01, .015, .035, .050, .062, .071, z1]; R = []
    prof = lambda z: (lambda t, b_, w, h, ce: [(0, t - ce), (w * .32, t - ce * .6), (w * .60, t - .001), (w * .78, t - .005 - .05 * h), (w * .90, t - .24 * h), (w * .965, t - .55 * h), (w, b_ + .016), (w * .985, b_), (w * .5, b_ - .004)])(at(z), min(bw(z), at(z) - .003), lb(z), max(at(z) - bw(z), .004), float(np.interp(z, [-.68, -.44, -.30, -.10, 0], [.001, .003, .006, .004, .001])))
    for z in zz: k = prof(z); R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok'); ts = lambda z, q_: (float(np.interp(q_, range(9), [p[0] for p in prof(z)])), float(np.interp(q_, range(9), [p[1] for p in prof(z)])))
    for zs in (((0, -.040), (1, -.040), (2, -.038), (3, -.034), (4, -.022), (5, -.006), (6, .006)), ((0, -.395), (1, -.398), (2, -.408), (3, -.425), (4, -.470), (5, -.52), (6, -.56))): Q = [(x + .0006, y + .0006, z, .0015) for z, (x, y) in [(z, prof(z)[k]) for k, z in zs]]; pipa([(-x, y, z_, r) for x, y, z_, r in Q[:0:-1]] + Q, KASAR, 4, 'jahitan')
    for s in (1, -1): pipa([(s * (ts(z, 3.5)[0] + .0008), ts(z, 3.5)[1] + .0008, z, .0010) for z in (-.68, -.60, -.52, -.44, -.36, -.28, -.20, -.12, -.06, -.02)], (.10, .10, .10, .7, 0), 3, 'jahitan')
    lipat(dict(a=B(440, 150, .055), b=B(700, 292, .108), c=B(1060, 460, .112), d=B(1440, 420, .100), e=A(68, 895, .050), a0=(0, .80, -.70), b0=(0, .70, -.52), d0=(0, .655, -.10), e0=(0, .655, .050)), ['a b b0 a0', 'b c d d0 b0', 'd e e0 d0'], KASAR, (0, .90, -.30), utuh=True, b=.002, nama='alas_jok'); kotak((0, .655, .050), (.070, .020, .020), 0, KASAR, .004, 'engsel_jok')

# ---------- engine, stands, pegs of the passenger ----------
def mesin():
    kotak((0, .255, -.32), (.17, .17, .24), 0, COR, .02, 'karter'); kotak((0, .245, -.15), (.13, .11, .18), 0, COR, .015, 'silinder'); [kotak((0, .245, -.215 + .016 * i), (.152, .124, .006), 0, COR, .001, 'silinder') for i in range(8)]; kotak((.02, .285, -.53), (.10, .12, .22), 0, COR, .015, 'karter'); kotak((0, .245, -.050), (.10, .09, .030), 0, MESIN, .010, 'silinder')
    lempeng(bulat([(-.36, .172), (-.14, .172), (-.10, .195), (-.11, .225), (-.34, .235)], .012), -.078, .090, COR, .006, 'karter'); pipa([(-.135, .345, -.215, .014), (.135, .345, -.215, .014)], RANGKA, 10, 'poros')
    dua(bulat([(-.300, .420), (-.215, .410), (-.150, .320), (-.165, .285), (-.245, .350)], .012), .108, .120, RANGKA, .003, 'braket'); baut([(s * .121, y, z) for s in (1, -1) for y, z in ((.385, -.250), (.318, -.172))], .0085)
    pipa([(-.020, .405, -.38, .021), (-.040, .425, -.34, .022), (-.040, .420, -.30, .019), (-.02, .38, -.22, .019), (0, .31, -.15, .018)], KARET, 10, 'karburator'); kotak((-.040, .425, -.315), (.05, .050, .050), 10, COR, .006, 'karburator'); putar((-.040, .385, -.315), (0, -1, 0), [(0, .022), (.022, .020), (.026, .012), (.026, 1e-9)], COR, 14, 'karburator')
    selang([(.085, .44, -.33), (.118, .40, -.27), (.126, .33, -.20), (.110, .24, -.13), (.06, .20, -.10)], .0060, KARET, 6); selang([(-.05, .46, -.30), (-.112, .43, -.26), (-.126, .36, -.20), (-.11, .27, -.12), (-.05, .22, -.08)], .0055, KARET, 5); selang([(.06, .188, .180), (.105, .182, .00), (.112, .165, -.20), (.110, .162, -.36), (.104, .165, -.50), (.100, .174, -.58)], .0048, KARET, 6); selang([(-.02, .47, -.34), (.03, .50, -.28), (.05, .49, -.20)], .005, KARET, 5)
    # centre stand folded up, side stand along the left sill with its spring
    for s in (1, -1): pipa([(s * .062, .182, -.300, .0115), (s * .076, .160, -.380, .0105), (s * .086, .154, -.450, .0095), (s * .100, .158, -.500, .0085)], RANGKA, 7, 'standar'); kotak((s * .100, .152, -.505), (.034, .009, .028), 0, RANGKA, .002, 'standar')
    pipa([(-.076, .161, -.378, .008), (.076, .161, -.378, .008)], RANGKA, 7, 'standar'); pipa([(-.075, .184, -.298, .010), (.075, .184, -.298, .010)], RANGKA, 7, 'standar'); pipa([(.090, .156, -.44, .006), (.118, .172, -.49, .006), (.128, .186, -.53, .006)], RANGKA, 7, 'standar')
    lempeng(bulat([(.030, .206), (.080, .208), (.082, .174), (.050, .158), (.025, .166)], .008), .100, .112, RANGKA, .003, 'braket'); putar((.112, .186, .056), (1, 0, 0), [(0, .010), (.010, .0095), (.010, 1e-9)], BAJA, 6, 'baut'); pipa([(.118, .184, .058, .0085), (.121, .176, .000, .0085), (.122, .174, -.140, .0080)], RANGKA, 8, 'standar_samping'); pipa([(.122, .175, -.136, .0055), (.131, .204, -.148, .0055), (.131, .214, -.128, .0055)], RANGKA, 6, 'standar_samping')
    P0, P1 = np.array([.117, .209, .065]), np.array([.119, .207, -.005]); t = np.linspace(0, 1, 44); pipa([(*(P0 + (P1 - P0) * q_ + .006 * np.array([np.cos(g), np.sin(g), 0])), .0016) for q_, g in zip(t, t * 9 * 2 * np.pi)], BAJA, 3, 'per')
    # pegs on polished triangular hangers, folded up
    al = (.46, .465, .475, .28, .75)
    for s in (1, -1):
        f = lambda *v: tuple(B(*v) * [s, 1, 1]); tb = lambda a_, b_, w, h: balok([(*B(*a_), w, h), (*B(*b_), w, h)], al, 'gantungan', (s,))
        tb((1014, 660, .166), (1108, 706, .168), .0075, .0068); tb((1110, 704, .168), (1120, 742, .172), .0085, .0068); tb((1118, 738, .172), (985, 800, .190), .0075, .0065); tb((1020, 664, .168), (972, 778, .188), .0070, .0058); tb((1000, 650, .162), (1040, 655, .164), .0095, .0066)
        p = B(970, 790, .196); putar((s * p[0], p[1], p[2]), (s, 0, 0), [(-.014, .0125), (.014, .0120), (.016, .008), (.016, 1e-9)], al, 12, 'gantungan'); sekrup(f(1108, 712, .177), (s, 0, 0), .0080); sekrup(f(1030, 655, .172), (s, 0, 0), .0065)
        balok([(*B(985, 785, .202), .010, .014), (*B(955, 745, .204), .012, .0165), (*B(880, 660, .202), .012, .0165), (*B(852, 630, .200), .011, .012)], al, 'pijakan_belakang', (s,)); balok([(*(B(968, 740, .208) + [.006, .003, .010]), .010, .0085), (*(B(905, 668, .206) + [.006, .003, .010]), .010, .0085)], KARET, 'pijakan_belakang', (s,))
        for i in range(7): t = .08 + .14 * i; p = (B(968, 740, .208) * (1 - t) + B(905, 668, .206) * t) + [.016, .006, .012]; kotak((s * p[0], p[1], p[2]), (.004, .0030, .020), 42, KASAR, .001, 'pijakan_belakang')
        pipa([(s * .158, .470, -.315, .010), (s * .10, .470, -.300, .010)], RANGKA, 7, 'gantungan'); pipa([(s * .168, .452, -.262, .010), (s * .10, .455, -.255, .010)], RANGKA, 7, 'gantungan')

# ---------- left: belt case, starter cover, kick starter, air box ----------
def kiri():
    z = lambda L, x: [zy(D(*q_, x)) for q_ in L]; AL, AL2 = (.30, .30, .305, .42, .65), (.25, .25, .255, .46, .6)
    E = [(436, 865), (446, 825), (474, 800), (520, 770), (590, 745), (650, 760), (650, 838), (760, 838), (800, 800), (868, 778), (960, 782), (1012, 800), (1046, 840), (1050, 885), (1034, 922), (990, 940), (900, 950), (840, 945), (790, 925), (752, 938), (590, 948), (520, 955), (470, 935), (444, 900)]; lempeng(bulat(z(E, .150), .008), .066, .140, RANGKA, .005, 'kotak_sabuk')
    F_ = [(442, 866), (452, 828), (486, 802), (486, 790), (520, 758), (592, 752), (582, 800), (556, 850), (566, 900), (580, 935), (560, 952), (510, 950), (468, 928), (448, 898)]; lempeng(bulat(z(F_, .165), .008), .120, .166, AL, .006, 'kotak_sabuk'); H_ = [(505, 768), (584, 762), (530, 880), (512, 890), (466, 885)]; lempeng(bulat(z(H_, .172), .006), .160, .177, AL, .007, 'kotak_sabuk', False)
    for X_, Y_ in ((452, 842), (462, 918), (516, 942), (572, 900), (492, 782), (598, 755)): p = D(X_, Y_, .165); sekrup((.168, p[1], p[2]), (1, 0, 0), .0072)
    J_ = [(750, 880), (760, 830), (800, 798), (862, 780), (900, 785), (948, 830), (975, 876), (962, 910), (915, 938), (850, 940), (800, 922), (768, 905)]; lempeng(bulat(z(J_, .165), .012), .120, .164, AL, .009, 'kotak_sabuk'); lempeng(bulat(X.ciut(np.array(z(J_, .165)), .012), .014), .160, .170, AL, .005, 'kotak_sabuk', False)
    N_ = [(870, 779), (960, 783), (1010, 802), (1042, 842), (1046, 885), (1030, 918), (985, 936), (905, 944), (900, 790)]; lempeng(bulat(z(N_, .155), .010), .110, .150, AL2, .007, 'kotak_sabuk')
    for X_, Y_ in ((940, 772), (1000, 786), (1048, 860), (1020, 934), (950, 946), (880, 952), (820, 942), (660, 938), (706, 950), (560, 958)): p = D(X_, Y_, .150); putar((.108, p[1], p[2]), (1, 0, 0), [(0, .0085), (.036, .0080), (.038, .0055), (.042, .0055), (.042, 1e-9)], AL2, 8, 'baut')
    lempeng(bulat(z([(660, 730), (780, 730), (792, 815), (650, 815)], .150), .006), .100, .150, KASAR, .005, 'tutup_kipas'); [sekrup((.151, *D(X_, Y_, .150)[1:]), (1, 0, 0), .0055) for X_, Y_ in ((672, 772), (756, 772))]; lempeng(bulat(z([(662, 838), (676, 824), (730, 826), (730, 850), (660, 850)], .150), .003), .136, .1425, HITAM, .001, 'tutup_kipas')
    putar((.060, *D(414, 940, .09)[1:]), (1, 0, 0), [(0, .034), (.040, .033), (.050, .026), (.056, .012), (.056, 1e-9)], AL, 20, 'dinamo'); putar((.070, *D(310, 975, .09)[1:]), (1, 0, 0), [(0, .019), (.030, .018), (.034, .012), (.030, .010), (.030, 1e-9)], AL2, 14, 'karter'); lempeng(bulat(z([(290, 960), (320, 950), (372, 960), (380, 992), (300, 998)], .09), .006), .060, .086, AL2, .004, 'karter')
    # kick starter: round boss, cranked lever, flat pedal folded against the case
    p = D(602, 880, .176); putar((.138, p[1], p[2]), (1, 0, 0), [(0, .043), (.018, .042), (.024, .037), (.026, .025), (.031, .022), (.036, .015), (.036, 1e-9)], AL, 26, 'kotak_sabuk'); putar((.172, p[1], p[2]), (1, 0, 0), [(0, .010), (.016, .0095), (.016, .006), (.012, 1e-9)], BAJA, 10, 'engkol')
    balok([(*D(598, 880, .184), .006, .014), (*D(640, 884, .186), .006, .011), (*D(725, 888, .190), .0055, .0085), (*D(790, 862, .194), .0055, .0085), (*D(812, 842, .195), .006, .0095)], AL2, 'engkol', (1,)); balok([(*D(818, 850, .200), .008, .009), (*D(812, 838, .202), .010, .008), (*D(720, 828, .204), .010, .0065)], AL, 'engkol', (1,)); [balok([(*D(800 - 16 * i, 832 - 1.2 * i, .204), .0115, .0030), (*D(794 - 16 * i, 831.4 - 1.2 * i, .204), .0115, .0030)], KARET, 'engkol', (1,)) for i in range(5)]
    # air box: flat back shell, domed cover with two folds
    K = [(655, 660), (700, 612), (760, 600), (870, 558), (985, 540), (1080, 545), (1100, 568), (1128, 690), (1118, 738), (1052, 762), (1000, 760), (900, 722), (780, 712), (672, 712)]; lempeng(bulat(z(K, .120), .008), .060, .108, KASAR, .004, 'rumah_filter')
    C = dict(a=D(780, 612, .110), b=D(872, 566, .110), c=D(990, 546, .110), d=D(1076, 549, .110), e=D(1098, 572, .110), f=D(1124, 690, .110), g=D(1112, 735, .110), h=D(1050, 756, .110), i=D(900, 716, .110), j=D(786, 708, .110), a1=D(800, 632, .146), b1=D(880, 590, .152), c1=D(988, 568, .152), d1=D(1066, 572, .148), e1=D(1080, 590, .146), f1=D(1104, 690, .140), g1=D(1094, 718, .138), h1=D(1046, 732, .140), i1=D(905, 696, .152), j1=D(806, 690, .150), m1=D(806, 660, .162), m2=D(1085, 640, .158))
    lipat(C, ['a b b1 a1', 'b c c1 b1', 'c d d1 c1', 'd e e1 d1', 'e f f1 m2 e1', 'f g g1 f1', 'g h h1 g1', 'h i i1 h1', 'i j j1 i1', 'j a a1 m1 j1', 'a1 b1 c1 m1', 'c1 d1 e1 m2 m1', 'm1 m2 f1 g1 h1 i1 j1'], PLASTIK, (.05, .42, -.58), sisi=(1,), b=.004, tebal=.004, lapis=False, nama='rumah_filter', lembut=30)
    for X_, Y_ in ((715, 628), (884, 572), (1074, 556), (676, 704)): p = D(X_, Y_, .110); putar((.106, p[1], p[2]), (1, 0, 0), [(0, .0110), (.014, .0105), (.014, .0065), (.009, .006), (.009, 1e-9)], KASAR, 12, 'baut')
    Q = D(700, 680, .100); pipa([(*Q, .020), (.07, .47, -.42, .022), (.01, .46, -.38, .021), (-.03, .43, -.34, .020)], KARET, 10, 'karburator'); Q0, Q1 = D(645, 520, .07), D(690, 590, .085); [pipa([(*(Q0 * (1 - t) + Q1 * t), .0205), (*(Q0 * (1 - t - .05) + Q1 * (t + .05)), .0165)], KARET, 12, 'bellow') for t in np.linspace(0, .9, 8)]
    # drum brake arm with its rod, brake cam
    lempeng(bulat([(-.655, .262), (-.685, .258), (-.706, .182), (-.696, .170), (-.682, .176)], .006), .100, .108, AL2, .002, 'tuas_rem'); pipa([(.104, .178, -.712, .0030), (.104, .176, -.580, .0030)], BAJA, 5, 'tuas_rem'); pipa([(.104, .176, -.640, .0055), (.104, .175, -.60, .0055)], KARET, 7, 'tuas_rem'); putar((.030, *AB), (1, 0, 0), [(0, .074), (.022, .073), (.028, .066), (.028, 1e-9)], COR, 26, 'tromol'); lempeng(bulat([(-.560, .330), (-.640, .335), (-.700, .300), (-.702, .240), (-.670, .205), (-.560, .200)], .016), .050, .100, AL2, .007, 'girboks')

# ---------- right: fan cover, engine plate, hanger of the wheel ----------
def kanan():
    c = B(1072, 978, .15)[1:]; L = lambda P, x: [zy(B(*q_, x)) for q_ in P]
    lempeng(bulat(L([(960, 950), (985, 890), (1040, 845), (1110, 825), (1175, 835), (1230, 890), (1290, 960), (1310, 985), (1215, 1060), (1190, 1115), (1110, 1120), (1030, 1105), (975, 1060)], .12), .012), -.060, -.112, KASAR, .006, 'rumah_kipas')
    putar((-.108, *c), (-1, 0, 0), [(0, .086), (.014, .085), (.024, .078), (.030, .066), (.034, .060), (.034, .0545), (.022, .052), (.020, .0515)], RANGKA, 32, 'rumah_kipas'); putar((-.1275, *c), (-1, 0, 0), [(0, .052), (.0004, 1e-9)], HITAM, 28, 'rumah_kipas')
    for r in (.020, .034, .047): t = np.arange(25) * np.pi / 12; pipa([(-.1385, c[0] + r * np.sin(w), c[1] + r * np.cos(w), .0015) for w in t], RANGKA, 4, 'kisi')
    for i in range(18): w = i * np.pi / 9; pipa([(-.1385, c[0] + .009 * np.sin(w), c[1] + .009 * np.cos(w), .0013), (-.1385, c[0] + .0535 * np.sin(w + .35), c[1] + .0535 * np.cos(w + .35), .0017)], RANGKA, 4, 'kisi')
    putar((-.130, *c), (-1, 0, 0), [(0, .011), (.011, .0105), (.011, 1e-9)], RANGKA, 12, 'kisi'); [sekrup((-.1135, *B(X_, Y_, .113)[1:]), (-1, 0, 0), .0070) for X_, Y_ in ((1164, 880), (1164, 1078), (1010, 1086), (965, 880))]
    # cast arm that carries the right end of the rear axle, silver in front
    lempeng(bulat(L([(720, 862), (770, 828), (870, 820), (955, 825), (970, 852), (955, 875), (905, 900), (890, 960), (950, 1000), (960, 1025), (920, 1030), (860, 960), (790, 910), (720, 890)], .105), .012), -.062, -.092, COR, .006, 'lengan_kanan'); [sekrup((-.093, *B(X_, Y_, .09)[1:]), (-1, 0, 0), r) for X_, Y_, r in ((947, 848, .011), (930, 1012, .0085), (765, 865, .013))]
    lempeng(bulat([(-.56, .395), (-.48, .385), (-.44, .345), (-.52, .315), (-.64, .238), (-.685, .245), (-.690, .300), (-.655, .315)], .014), -.056, -.078, RANGKA, .006, 'lengan_kanan'); putar((-.074, *AB), (-1, 0, 0), [(0, .024), (.006, .023), (.008, .015), (.018, .014), (.018, .009), (.024, .0085), (.024, 1e-9)], BAJA, 12, 'as')

# ---------- exhaust: header under the engine, black silencer, chromed shield with two long cuts ----------
KN = (B(815, 976, .125), B(262, 782, .135))
def knalpot():
    c_ = np.array([-1, 1, 1]); HT = (.16, .15, .135, .42, .6)
    P = kurva([(-.020, .215, -.070), (-.055, .190, -.060), B(1340, 1092, .078) * c_, B(1200, 1132, .085) * c_, B(1060, 1150, .092) * c_, B(985, 1118, .098) * c_, B(910, 1060, .108) * c_, B(850, 1010, .118) * c_], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 15, 21], [.0135, .0145, .0190])]), HT, 12, 'pipa_knalpot'); pipa([(*P[-5], .0165), (*P[-4], .0205), (*P[-3], .0205), (*P[-3], .0165)][:3], RANGKA, 12, 'pipa_knalpot')
    P0, P1 = KN[0] * c_, KN[1] * c_; l = np.linalg.norm(P1 - P0); d_ = (P1 - P0) / l; u = np.cross(d_, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d_); v *= np.sign(v[1]); O = lambda t, w, h, m=22: [P0 + d_ * t + u * a_ + v * b_ for a_, b_ in cincin(w, h, m, 2.2)]
    kulit([O(-.030, .020, .021), O(-.010, .030, .034), O(.015, .038, .044), O(.060, .042, .047), O(l * .55, .042, .046), O(l - .050, .042, .044), O(l - .020, .041, .043), O(l - .004, .034, .036), O(l + .002, .024, .025)], RANGKA, 'knalpot')
    q_ = lambda r, t: [P0 + d_ * (l + t) + r * (u * np.cos(a_) + v * np.sin(a_)) for a_ in np.arange(16) * np.pi / 8]; kulit([q_(.0215, -.006), q_(.0210, .020), q_(.0195, .024), q_(.0155, .024), q_(.0145, .010)], KASAR, 'ujung_knalpot'); kulit([q_(.0145, .006), q_(.0145, .011)], HITAM, 'ujung_knalpot')
    # shield: half a shell round the outside, rounded ends; the cuts are dark inlays under the chrome's edge
    SB, ST = np.linspace(.030, l - .004, 11), np.radians([-62, -46, -28, -10, 8, 26, 44, 62, 82]); CH = (.60, .61, .63, .10, .95)
    def titik(t, a_, h=0): k = np.interp(t, [.030, .055, .12, l - .07, l - .02, l - .004], [.045, .049, .0515, .0505, .049, .045]) + h; g = np.array([np.cos(a_), np.sin(a_)]); g = np.sign(g) * np.abs(g) ** .92; return P0 + d_ * (t + .030 * np.sin(a_) * (1 if t < .1 else .3)) + u * g[0] * k + v * g[1] * k * 1.04
    m, n = len(SB), len(ST); V = [titik(t, a_, h) for h in (0, -.0035) for t in SB for a_ in ST]; F = [x for h in (0, 1) for i in range(m - 1) for j in range(n - 1) for a_ in [h * m * n + i * n + j] for x in (([a_, a_ + 1, a_ + n], [a_ + 1, a_ + n + 1, a_ + n]) if h == 0 else ([a_, a_ + n, a_ + 1], [a_ + 1, a_ + n, a_ + n + 1]))]
    tp = [i * n for i in range(m)] + [(m - 1) * n + j for j in range(1, n)] + [i * n + n - 1 for i in range(m - 2, -1, -1)] + [j for j in range(n - 2, 0, -1)]; F += [x for a_, b_ in zip(tp, tp[1:] + tp[:1]) for x in ([a_, b_, a_ + m * n], [b_, b_ + m * n, a_ + m * n])]; p = _isi('tameng', V, F, CH); T_ = p['V'][p['F'][0]]
    if np.cross(T_[1] - T_[0], T_[2] - T_[0]) @ (T_.mean(0) - P0 - d_ * ((T_.mean(0) - P0) @ d_)) < 0: p['F'] = p['F'][:, ::-1]
    for t0, t1, a0, a1 in ((l * .36, l * .88, 44, 60), (l * .22, l * .80, -30, -14)):  # two long tapering cuts
        R_ = []
        for t in np.linspace(t0, t1, 9): w = np.sin(np.pi * np.clip((t - t0) / (t1 - t0), .04, .96)) ** .45; m_ = np.radians((a0 + a1) / 2); h_ = np.radians((a1 - a0) / 2) * w; R_.append([titik(t, m_ + h_ * s, .0006) for s in (-1, 0, 1)])
        V = [x for r in R_ for x in r]; F = [x for i in range(8) for j in range(2) for a_ in [i * 3 + j] for x in ([a_, a_ + 1, a_ + 3], [a_ + 1, a_ + 4, a_ + 3])]; p = _isi('tameng', V, F, (.010, .010, .011, .5, 0)); T_ = p['V'][p['F'][0]]
        if np.cross(T_[1] - T_[0], T_[2] - T_[0]) @ (T_.mean(0) - P0 - d_ * ((T_.mean(0) - P0) @ d_)) < 0: p['F'] = p['F'][:, ::-1]
    for t in (l * .24, l * .64): p_ = titik(t, np.radians(14)); g = p_ - P0 - d_ * ((p_ - P0) @ d_); g /= np.linalg.norm(g); putar(p_, g, [(-.002, .0115), (.0025, .0108), (.0030, .0080), (.0012, .0075), (.0012, 1e-9)], RANGKA, 16, 'tameng'); putar(p_, g, [(0, .0060), (.0045, .0055), (.0045, 1e-9)], BAJA, 6, 'tameng')
    for X_, Y_ in ((450, 985), (600, 1035)): p_ = B(X_, Y_, .100) * c_; putar(p_, (-1, 0, 0), [(-.020, .010), (.014, .0095), (.014, .0055), (.010, .005), (.010, 1e-9)], COR, 12, 'dudukan_knalpot'); pipa([(p_[0] + .016, p_[1], p_[2], .008), (-.100, p_[1] + .030, p_[2] + .006, .008)], RANGKA, 6, 'dudukan_knalpot')

# ---------- one shock absorber at the right with a red spring ----------
def belakang():
    a_, b_ = np.array([-.082, .382, -.598]), np.array([-.080, .590, -.470]); d_ = (b_ - a_) / np.linalg.norm(b_ - a_); l = np.linalg.norm(b_ - a_); f = lambda t, r: (*(a_ + d_ * t), r)
    pipa([f(.0, .013), f(.030, .013), f(.034, .0165), f(.095, .0165), f(.098, .0060), f(l, .0060)], (.40, .40, .41, .25, .8), 12, 'sokbreker'); [pipa([f(t, .0255), f(t + .006, .0260)], RANGKA, 16, 'sokbreker') for t in (.045, l - .030)]; putar(tuple(a_ - [.016, 0, 0]), (1, 0, 0), [(0, .0145), (.032, .0145)], RANGKA, 12, 'sokbreker'); putar(tuple(a_ - [.020, 0, 0]), (1, 0, 0), [(0, 1e-9), (0, .0085), (.040, .0085), (.040, 1e-9)], BAJA, 6, 'baut'); pipa([f(l - .060, .0125), f(l - .020, .0135)], KARET, 10, 'sokbreker')
    n1 = np.cross(d_, [1., 0, 0]); n1 /= np.linalg.norm(n1); n2 = np.cross(d_, n1); t = np.linspace(0, 1, 88); pipa([(*(a_ + d_ * (.052 + (l - .084) * q_) + (n1 * np.cos(g) + n2 * np.sin(g)) * .0235), .0043) for q_, g in zip(t, t * 8.6 * 2 * np.pi)], PER, 5, 'per')

# ---------- together: smoothing and wear as in tools/srgt.py ----------
KNALPOT = ('knalpot', 'ujung_knalpot', 'tameng', 'pipa_knalpot', 'dudukan_knalpot')
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k; assert np.isfinite(p['V']).all(), p['name']
    V, UV, C, RM, WH, F = (np.vstack(a_).astype(float) for a_ in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q_)) for q_ in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q_ in enumerate(k) if q_ is not None and q_ @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    k = [NORMAL.get(tuple(q_)) for q_ in np.round(L['V'] * 1e5).astype(int)]; i = [j for j, q_ in enumerate(k) if q_ is not None and q_ @ L['N'][j] > .75]; L['N'][i] = np.array([k[j] for j in i])
    dekat = lambda m: np.abs(np.column_stack([L['C'][:, :3], L['RM']]) - np.array(m)).max(1) < 2e-3; L['cat'], L['aks'], L['pel'] = dekat(CAT), dekat(AKSEN), dekat(PELEK); L, im = G.aus(L)
    for k, m, t, b_ in (('cat', CAT, .45, satria.DASAR), ('aks', AKSEN, .45, satria.DASAR), ('pel', PELEK, .6, satria.DASAR)): q_ = L.pop(k); L['C'][q_, :3] = (1 - t) * L['C'][q_, :3] + t * np.array(m[:3]) / b_; L['RM'][q_] = (1 - t) * L['RM'][q_] + t * np.array(m[3:])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_skywave125', [L], im, size); print('p_skywave125:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:22s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--miring' in sys.argv:  # smallest y / |x| per part
        for s in (1, -1): print('left' if s > 0 else 'right', sorted((round(float((p['V'][q_][:, 1] / np.abs(p['V'][q_][:, 0])).min()), 3), p['name']) for p in out if p['roda'] is None for q_ in [p['V'][:, 0] * s > .03] if q_.any())[:8])
    if '--potong' in sys.argv:  # one point on each loose part of the silencer: the corner farthest from all other parts
        O = np.vstack([p['V'] for p in out if p['name'] not in KNALPOT]); print('potong:', [[*(round(float(v), 3) for v in q_[np.argmax([((O - a_) ** 2).sum(1).min() for a_ in q_])]), -.36 if p['name'] == 'pipa_knalpot' else 0] for p in out if p['name'] in KNALPOT for q_ in [p['V'][p['V'][:, 2] < -.38]] if len(q_)])

if __name__ == '__main__': bangun(); simpan()

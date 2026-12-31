# Builds the United TX3000, an electric maxi scooter made in Indonesia from 2022 on (jalan-desa/assets/models/p_tx3000.glb and .jpg) after the maker's own pictures.
# Needs nothing outside the repository.
#
#   python -P tools/tx3000.py  and then  python -P tools/cat_motor.py tx3000        (--miring: what touches the road first; --daftar: the triangles per part)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md; tools/srgt_donor.npz) and moved to their new places: grips, switches, brake fluid cups and levers.
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, tools/srgt.py, tools/omo.py and tools/wing.py. The five
# pictures of the maker's page and leaflet (left side, front left, front right, rear right, from above) were fitted together with the wheelbase of the data sheet, 1.39 m; corners seen in
# two or more of them are typed in metres, the others as the pixel of one picture and one known coordinate (sinar()). No maker's name and no lettering is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as S1, omo as M, wing as W
from PIL import Image, ImageDraw
from srgt import lipat as _lipat, balok, RATA
from omo import sabuk, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, ABU, ALU, BAJA, HITAM, MERAH, AMBER, BENING
from wing import licin
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram, arahkan
_isi = X._isi

AD, AB = np.array([.24, .695]), np.array([.24, -.695])  # axles: y, z
CAT = (.69, .70, .705, .29, .06)  # the paint: pearl white. Nothing else has this pair of roughness and metalness
PELEK = (.014, .014, .015, .32, .25); PERAK = (.46, .465, .475, .36, .55); JOK = (.150, .024, .038, .54, 0); KROM = (.50, .51, .53, .18, .9); TERANG = (.52, .55, .60, .14, .1); LAMPU = (.12, .13, .145, .16, .4); CAKRAM_MERAH = (.52, .012, .018, .34, .05); PER = (.50, .010, .020, .32, .1); EMAS = (.60, .38, .10, .26, .8); SAMPING = (.032, .032, .034, .66, 0); LED = (.80, .82, .85, .12, 0); LAMPU_MERAH = (.45, .012, .010, .12, .05); NYALA = (.90, .055, .040, .25, 0)
S1.PELEK = PELEK; M.AD, M.AB, M.CAT, M.PELEK, M.SKALA, M.ZP, M.YP = AD, AB, CAT, PELEK, 478, -.72, 1.015  # the functions of omo.py read these: wear and the chart of the paint (pixels per metre, its upper left corner)
KAMERA = dict(S=[[-113.2810, -.7189670, -379.0988, 460.4054], [-59.02047, -382.6395, -2.673718, 559.8288], [-.2428711, -.008868883, .002471745, 1]], A=[[427.6438, -2.694713, -643.7666, 943.8390], [-52.99964, -759.1407, -67.94648, 1068.601], [-.1414331, -.01250039, -.1503732, 1]],
    L=[[425.7874, 8.362428, 333.6784, 459.0874], [79.04377, -532.8413, -50.38211, 824.4746], [.1775189, -.008017876, -.1489719, 1]], R=[[-247.2293, 32.65707, 609.7456, 823.5731], [166.2295, -559.7236, 201.0023, 806.3358], [.2799365, .04231017, .3312472, 1]],
    T=[[3.727516, -158.7305, 462.5966, 568.9270], [-456.8474, -112.5312, -5.469202, 316.1533], [.01685788, -.2906675, 0, 1]])  # left side (900 x 600), front left (1700 x 1272), front right (960 x 960), rear right (1413 x 942), from above (1090 x 590)
def sinar(f, px, py, **k):  # the point on the ray of a pixel at which x, y or z has the given value
    m = np.array(KAMERA[f]); c = -np.linalg.solve(m[:, :3], m[:, 3]); d = np.linalg.solve(m[:, :3], [px, py, 1]); (a, v), = k.items(); i = 'xyz'.index(a); return c + d * (v - c[i]) / d[i]
S = lambda px, py, x: sinar('S', px, py, x=x)
def P_(nama_, **k): d = {q: T[q] for q in nama_.split()}; d.update({q: np.array(v, float) for q, v in k.items()}); return d

def lipat(P, L, *a, lembut=24, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curve (from tools/xmax.py)
    P = {q: np.array(v, float) for q, v in P.items()}; lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T_ = np.array([v * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T_[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
def tempel(P, mt, o, nama='tempel', t=.002, sisi=(1, -1), b=.0008): lipat({c: q for c, q in zip('abcdefghijkl', P)}, [' '.join('abcdefghijkl'[:len(P)])], mt, o, b=b, tebal=t, lapis=False, sisi=sisi, nama=nama)  # one thin face laid on a panel
def petak(A, B, C, D): A, B, C, D = (np.array(q, float) for q in (A, B, C, D)); return lambda u, v, n=0: (lambda p, m: p + m / np.linalg.norm(m) * n)((A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v, np.cross(B - A, D - A))  # a point on a four-cornered face, n metres off it
def dinding(a, b, c, d, g, mt, sisi=(1, -1), nama='mangkuk'):  # one face of a hollow, turned towards the point g in front of it
    for s in sisi:
        V = np.array([a, b, c, d]) * [s, 1, 1]; F = np.array([[0, 1, 2], [0, 2, 3]]); n = np.cross(V[1] - V[0], V[2] - V[0]) + np.cross(V[2] - V[0], V[3] - V[0]); p = _isi(nama, V, F, mt); p['F'] = F if n @ (np.array(g) * [s, 1, 1] - V.mean(0)) > 0 else F[:, ::-1]
def papan(Q, t, mt, nama='papan', b=.003, sisi=(1, -1)):  # a flat board: its outline from above (x, y, z), t thick, with broken edges
    Q = np.array(Q, float); c = Q.mean(0); k = lambda e: c + (Q - c) * (1 - e / np.linalg.norm((Q - c) * [1, 0, 1], axis=1))[:, None]
    for s in sisi: kulit([a * [s, 1, 1] for a in (k(b), Q - [0, b, 0], Q - [0, t - b, 0], k(b) - [0, t, 0])], mt, nama)

def bangun():
    S1.roda(AD, .240, .160, .058, .044, 'roda_depan', 90); roda_motor()
    for s in (1, -1): putar((s * .0445, *AD), (s, 0, 0), [(-.002, .1585), (.0015, .1575), (.0015, .150), (-.003, .147), (-.005, .147)], KROM, 48, 'roda_depan')['roda'] = AD  # polished lip of the front rim
    sayap(); lampu(); dagu(); kaca(); stang(); layar(); perisai(); terowongan(); badan(); jok(); ekor(); behel(); perut(); depan(); lengan(); pijakan(); belakang()

T = dict(h0=(0, .888, .603), h1=(0, .826, .664), h2=(0, .764, .710), h3=(0, .715, .744), h4=(0, .682, .756), hc=(.044, .682, .746), wi=(.127, 1.000, .335), wt=(.232, .983, .288), e2=(.230, .850, .407), ke=(.225, .815, .440), k2=(.212, .661, .528), kn=(.238, .585, .556), lo=(.197, .787, .609), lp=(.202, .755, .599), lu=(.158, .620, .662), lt=(.152, .604, .700), sp=(.142, .577, .702), sq=(.151, .576, .667),
         kn2=(.222, .475, .454), kn3=(.223, .376, .375), sil=(.218, .320, .294), sr=(.187, .390, -.137), sf=(.150, .180, .409), ar1=(.180, .545, .640), ar2=(.190, .500, .585), ar3=(.165, .292, .404), sl=(.195, .188, .200), sl2=(.206, .255, .044), sl3=(.204, .310, -.045), lb=(.168, .647, .693), ci=(.110, .606, .690),
         bf=(.127, .501, .042), bu=(.112, .603, -.089), bn=(.206, .546, -.383), bb=(.183, .454, -.347), tl4=(.156, .785, -.604), tl5=(.150, .705, -.521), kot1=(.158, .784, .405), kot2=(.053, .806, .315), kot3=(.075, .612, .360), kot4=(.165, .550, .405), fl1=(.112, .393, .365), fl2=(.092, .475, .257), blk=(.222, .780, .399), blk2=(.172, .600, .445), b_in=(.226, .551, .459))
T = {k: np.array(v) for k, v in T.items()}
T.update(wb=S(254, 208, .045), m1=sinar('A', 797, 402, x=.180), m2=sinar('A', 795, 473, x=.236), s1=S(401, 442, .222), s1b=S(470, 427, .206), sg=S(312, 499, .166))

# ---------- the painted front: hood, sides, legs and sills as one skin ----------
def sayap():
    P = P_('h0 h1 h2 h3 h4 hc wi wt e2 ke k2 kn lo lp lu lt sp sq wb m1 m2 kn2 kn3 sil sr sf ar1 ar2 ar3 sl sl2 sl3 s1 s1b sg')
    licin(P, ['h0 h1 h2 h3 h4 hc lo m1 wi wb', 'wi wt e2 m2 lp lo m1', 'e2 ke k2 sq lu lp m2', 'sq lu lt sp', 'k2 kn ar1 sq', 'kn kn2 kn3 sil sg sf ar3 ar2 ar1', 'sil s1 s1b sr sl3 sl2 sl sg'], CAT, (0, .60, .20), utuh=True, tekuk='wi-m1-lo e2-m2-lp k2-sq kn-ar1 sq-lu sil-sg', nama='sayap', h=.042, R=1.1)
    baut([(*S(340, 460, .2165),), (*S(322, 490, .182),)], .0045, ABU, .0015)

# ---------- headlamps: a dark bowl under the hood's edge with a chromed V, a reflector, a clear upright bar at the side ----------
def lampu():
    o = (0, .70, .45); lbs = np.array((.196, .768, .628)); lbb = np.array((.160, .640, .697)); A = {k: T[k] for k in ('lo', 'lp', 'lu', 'lt')}
    lipat(dict(A, a=lbs, b=lbb), ['lo a lp', 'a b lt lu lp'], (.44, .46, .49, .12, .15), o, b=.002, tebal=.010, lembut=12, nama='sein')  # the bar of the turn signal and the day light
    f = petak(lbs, T['lp'], T['lu'], lbb)
    tempel([f(.60, .04, .0032), f(.80, .03, .0032), f(.80, .96, .0032), f(.60, .95, .0032)], LED, o, 'sein', .005); tempel([f(.10, .06, .0032), f(.17, .06, .0032), f(.17, .95, .0032), f(.10, .95, .0032)], TERANG, o, 'sein', .005)
    for i in range(11): v0 = .06 + .08 * i; tempel([f(.24, v0, .0032), f(.52, v0 + .012, .0032), f(.52, v0 + .045, .0032), f(.24, v0 + .033, .0032)], TERANG, o, 'sein', .005)
    d = np.array([-.006, .004, -.050]); a, b, c, e = lbs + [-.006, .004, 0], T['hc'] + [.010, -.006, .000], np.array((.052, .650, .738)), T['lb'] + [-.008, .002, .002]; g = np.array([.10, .74, 1.0]); q = lambda p, k=1: p + d * k; pus = np.array([.125, .69, .655])
    for u, v in ((a, b), (b, c), (c, e), (e, a)): dinding(u, v, q(v), q(u), g, LAMPU)
    dinding(q(a), q(b), q(c), q(e), g, HITAM)
    # chromed V along the hood and back along the sill; second dark line inside
    for L_, r, m in (([a + [.002, -.006, -.002], b + [.004, -.006, -.004], c + [.012, .006, -.004], e + [-.006, .006, -.004]], .0032, KROM), ([a + [-.004, -.022, -.010], b + [.022, -.012, -.014], c + [.030, .014, -.014], e + [-.014, .014, -.012]], .0018, TERANG)):
        for s in (1, -1): pipa([(*(p * [s, 1, 1]), r) for p in L_], m, 5, 'krom_lampu')
    # reflector: a fan of bright facets round a small bulb house, in the outer half of the bowl
    R0 = [np.array(p) for p in ((.180, .743, .640), (.150, .726, .664), (.108, .692, .698), (.080, .670, .716), (.112, .660, .712), (.158, .656, .690))]; m0 = np.array([.134, .690, .640])
    for i in range(6): u, v = R0[i], R0[(i + 1) % 6]; w = (u + v) / 2; [dinding(p_, q_, m0 + (q_ - m0) * .25 + [0, 0, -.004], m0 + (p_ - m0) * .25 + [0, 0, -.004], g, mt, nama='reflektor') for p_, q_, mt in ((u, w, (.66, .68, .72, .14, .3)), (w, v, (.40, .415, .44, .14, .3)))]
    for s in (1, -1):
        putar(m0 * [s, 1, 1] + [0, 0, .001], (s * .12, .02, 1), [(0, .013), (.010, .013), (.016, .010), (.0185, .005), (.019, 1e-9)], LED, 12, 'led')
        for k, y in ((0, .7), (1, -.1)): pipa([(*(np.array([s * (.108 + .028 * k), .690 + .020 * k, .700 - .022 * k])), .0022), (*(np.array([s * (.160 + .006 * k), .678 + .052 * k, .678 - .016 * k])), .0022)], KROM, 4, 'reflektor')
    # clear bridge between the lamps
    o0 = (0, .66, .60); lipat(dict(a=(0, .677, .748), b=(.046, .677, .739), c=(.056, .650, .736), d=(0, .648, .745)), ['a b c d'], (.20, .21, .23, .12, .35), o0, utuh=True, b=.0015, tebal=.004, nama='jembatan'); lipat(dict(a=(0, .672, .7505), b=(.026, .672, .7465), c=(.030, .654, .7445), d=(0, .653, .7485)), ['a b c d'], TERANG, o0, utuh=True, b=.0012, tebal=.003, nama='jembatan')

# ---------- chin under the lamps, the dark shell round the front wheel ----------
def dagu():
    P = P_('ci', lt=(.157, .602, .692), sp=(.146, .577, .699), t0=(0, .645, .742), t1=(.056, .647, .733), c0=(0, .603, .722), t2=(.162, .640, .686)); licin(P, ['t0 t1 t2 ci c0', 't2 lt sp ci'], CAT, (0, .62, .50), utuh=True, tekuk='t2-ci', nama='dagu', h=.05, R=1.2)
    D = P_('sq ar1 ar2 ar3 sf', c0=(0, .605, .712), ci=(.108, .612, .670), sp=(.134, .592, .680), a0=(0, .625, .52), a=(.130, .605, .545), b0=(0, .46, .42), b=(.105, .45, .435), d0=(0, .30, .375), d=(.100, .29, .380), e0=(0, .165, .385), e=(.110, .163, .385)); D.update({k: D[k] - [.010, -.003, .010] for k in ('sq', 'ar1', 'ar2', 'ar3', 'sf')})
    lipat(D, ['c0 ci a a0', 'ci sp sq a', 'sq ar1 a', 'ar1 ar2 b a', 'a0 a b b0', 'ar2 ar3 d b', 'b0 b d d0', 'ar3 sf e d', 'd0 d e e0'], KASAR, (0, .50, .25), utuh=True, b=.002, tebal=.004, lembut=20, nama='kolong_depan')

# ---------- dark frame of the screen, cowl under it; the pane itself is drawn by the game (KACA_ASLI) ----------
def kaca():
    o = (0, 1.0, .30); F = dict(t0=(0, .893, .604), t1=(0, .915, .626), g0=(0, .950, .606), g1=(.034, .957, .598), g2=(.080, .998, .560), g3=(.121, 1.076, .497), f1=(.128, 1.092, .462), f2=(.108, .985, .548), f3=(.050, .925, .598), t2=(.030, .932, .614)); F = {k: np.array(v) for k, v in F.items()}
    lipat(F, ['t1 t2 g1 g0', 't0 f3 t2 t1', 't2 f3 f2 g2 g1', 'g2 f2 f1 g3'], PLASTIK, o, utuh=True, b=.0025, tebal=.006, lembut=14, nama='rangka_kaca')
    B = dict(a=(0, .962, .588), b=(.034, .966, .584), c=(.078, 1.008, .545), d=(.112, 1.078, .484), e=(.090, 1.165, .438), f=(.052, 1.176, .452), g=(.034, 1.130, .480), h=(0, 1.122, .490)); lipat(B, ['a b g h', 'b c f g', 'c d e f'], HITAM, o, utuh=True, b=.002, tebal=.004, lembut=14, nama='rangka_kaca')
    for a, b, c, d in (((.042, .985, .5745), (.092, 1.072, .5055), (.086, 1.078, .5005), (.036, .991, .5705)), ((.062, .990, .5615), (.108, 1.062, .5045), (.104, 1.068, .5005), (.057, .996, .5575))): tempel([np.array(p) + [0, 0, .004] for p in (a, b, c, d)], (.30, .305, .315, .2, .3), o, 'garis_kaca', .003)  # bright blades behind the pane
    putar((0, .984, .600), (0, .42, .9), [(-.014, .013), (.002, .013), (.0035, .011), (.0035, 1e-9)], KASAR, 16, 'baut_kaca')
    wb = T['wb'] + [0, .003, -.004]; K = dict(wb=wb, wb0=np.array((0, .893, .555)), k2=(.092, 1.047, .458), k3=(.116, 1.030, .403), wi=T['wi'] + [-.003, .003, 0], j=S(300, 186, .108), k20=(0, 1.050, .468), f0=(0, .960, .59), f=(.060, .950, .565))
    lipat(K, ['wb j k3 k2 f', 'j wi k3', 'wb wb0 f0 f', 'f f0 k20 k2'], SAMPING, (0, .92, .30), utuh=True, b=.0025, tebal=.004, lembut=12, nama='kowl')
    W_ = dict(a0=(0, 1.046, .462), a=(.088, 1.043, .452), b=(.110, 1.026, .402), c=(.120, .998, .338), a10=(0, .975, .440), a1=(.070, .975, .435), b1=(.088, .965, .400), c1=(.095, .945, .330), d0=(0, .955, .33)); lipat(W_, ['a0 a a1 a10', 'a b b1 a1', 'b c c1 b1', 'a10 a1 b1 c1 d0'], HITAM, (0, 1.3, .38), utuh=True, b=.002, tebal=.003, lembut=0, nama='lubang_kowl')
    for p in out[-1:]: q = p['V'][p['F']]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); p['F'] = p['F'] if (n * (np.array([0, 1.2, .38]) - q.mean(1))).sum() > 0 else p['F'][:, ::-1]

# ---------- handlebar: grips, switches, cups and levers of the donor, mirrors, the wide cover ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: RANGKA, 111: RANGKA, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    az, G0, G1 = np.radians(1.), np.array([.247, 1.0465, .193]), np.array([.243, 1.113, .193])
    def pindah(P, s, az=az): q = (P - G0 * [s, 1, 1]) * [s, 1, 1]; q = np.column_stack([q[:, 0] * np.cos(az) - q[:, 1] * np.sin(az), q[:, 0] * np.sin(az) + q[:, 1] * np.cos(az), q[:, 2]]); return (q + G1) * [s, 1, 1]
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); q = P.max(0) - P.min(0); cawan = abs(P[:, 0]).mean() < .205 and P[:, 1].mean() > 1.05; pusat = np.array([s * .165, 1.075, .20]); P = pusat + (P - pusat) * .84 if cawan else P; m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=pindah(P, s), F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    g = lambda s, x, y=1.0475, z=0: tuple(pindah(np.array([[s * x, y, .193 - (x - .247) * .45 + z]]), s)[0])
    for s in (1, -1):
        pipa([(*g(s, .120), .0112), (*g(s, .345), .0112)], RANGKA, 9, 'stang'); a, b = np.array(g(s, .332)), np.array(g(s, .380)); putar(a, b - a, [(0, .0172), (.036, .0172), (.043, .013), (.043, 1e-9)], KARET, 10, 'ujung_stang'); pipa([(*g(s, .247), .0165), (*g(s, .338), .0165)], KARET, 10, 'gagang')
        # mirrors: bent stems, six-cornered heads that point outwards
        pipa([(s * .187, 1.142, .222, .0125), (s * .187, 1.178, .223, .0105), (s * .187, 1.184, .223, .0075)], KARET, 10, 'spion'); selang([(s * .187, 1.176, .223), (s * .195, 1.196, .221), (s * .246, 1.250, .198), (s * .298, 1.296, .180)], .0062, RANGKA, 7, 3); pipa([(s * .285, 1.285, .185, .0075), (s * .315, 1.308, .176, .012), (s * .345, 1.318, .180, .014)], KARET, 8, 'spion')
        c = np.array([s * .392, 1.322, .158]); m = np.array([-s * .16, .05, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); B = bulat([(.082, .024, .008), (.036, .050, .012), (-.052, .026, .012), (-.076, -.012, .010), (-.058, -.036, .010), (.042, -.040, .014)], .006, 2); O = lambda k, dn, g_=0, h_=0: [c + e * (a * k + g_) + v * (b * k + h_) + m * dn for a, b in B]
        kulit([O(.30, -.052, -.020, -.006), O(.66, -.042, -.010, -.003), O(.94, -.016), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin')
        kotak((s * .172, 1.125, .165), (.030, .014, .018), -20, (.42, .02, .015, .4, 0) if s < 0 else (.05, .05, .052, .5, 0), .003, 'sakelar')
        selang([(s * .180, 1.095, .232), (s * .150, 1.050, .270), (s * .100, 1.010, .320), (s * .06, .95, .36)], .0055, KARET, 5); selang([(s * .192, 1.090, .226), (s * .165, 1.030, .262), (s * .115, .985, .305), (s * .07, .93, .34)], .0042, KARET, 5)
    # cover: a Y of two arms that carries the bar and leaves the dial free between them, and the foot under it
    C = dict(a=(.168, 1.138, .236), a1=(.168, 1.130, .176), a2=(.168, 1.082, .180), a3=(.168, 1.086, .234), b=(.118, 1.136, .258), b1=(.092, 1.100, .176), b2=(.100, 1.048, .196), b3=(.100, 1.050, .262), c=(.082, 1.110, .300), d1=(.062, 1.040, .186), d2=(.050, .944, .244), d3=(.060, .950, .300), e1=(0, 1.020, .182), e2=(0, .936, .240), e3=(0, .945, .306), c0=(0, 1.112, .322), f=(.088, 1.118, .215))
    lipat(C, ['a b f a1', 'a1 f b1 b2 a2', 'a a3 b3 b', 'a2 b2 b3 a3', 'b c f', 'b b3 d3 c', 'f c d1 b1', 'b1 d1 d2 b2', 'd1 e1 e2 d2', 'b2 d2 d3 b3', 'c d3 e3 c0', 'd2 e2 e3 d3', 'a a1 a2 a3'], PLASTIK, (0, 1.04, .245), utuh=True, b=.004, lembut=26, nama='tutup_stang')
    putar((0, .972, .2065), (0, .5, -.85), [(-.004, .0065), (.003, .006), (.003, .004), (.001, .0035), (.001, 1e-9)], BAJA, 8, 'baut'); [putar((s * .150, 1.1365, .206), (0, 1, 0), [(-.004, .006), (.0015, .0055), (.0015, 1e-9)], KASAR, 8, 'baut') for s in (1, -1)]
    pipa([(0, .94, .270, .030), (0, .60, .43, .030)], RANGKA, 10, 'kepala')

# ---------- the display: a wide light screen in a six-cornered dark glass, a hood ahead of it ----------
def layar():
    a, b = np.array([0, 1.112, .300]), np.array([0, 1.052, .200]); v = (a - b) / np.linalg.norm(a - b); n = np.cross([1., 0, 0], v); n *= np.sign(n[1]); o = (a + b) / 2 + n * .004; Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d; w, h = .080, .050
    R = lambda k, d: [Q(p * k, q * k, d) for p, q in ((-w, -.012), (-w * .97, .010), (-w * .72, h), (w * .72, h), (w * .97, .010), (w, -.012), (w * .66, -h), (-w * .66, -h))]
    kulit([R(.80, -.034), R(1.02, -.022), R(1.06, -.002), R(1.04, .006), R(.965, .005), R(.955, -.001)], PLASTIK, 'layar'); kulit([R(.95, -.012), R(.945, .0004)], (.010, .011, .013, .22, 0), 'layar')
    lipat(dict(a=Q(-.060, .048, .003), b=Q(-.078, .014, .003), c=Q(-.080, .020, .030), d=Q(-.060, .064, .034), a0=Q(0, .049, .003), d0=Q(0, .066, .038)), ['a b c d', 'a0 a d d0'], KASAR, (0, 1.02, .22), utuh=True, b=.002, tebal=.004, lembut=20, nama='topi_layar')
    def gores(P, F, mt, d): p = _isi('layar', [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    seg = lambda L, mt, d=.0018: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + a for a in q] for i in range(len(L)) for q in ((0, 1, 2), (0, 2, 3))], mt, d); m = lambda *c: (*c, .6, 0); G = m(.012, .030, .040)
    gores([(-.047, -.040), (.047, -.040), (.047, .034), (.024, .039), (0, .0405), (-.024, .039), (-.047, .034)], [[0, i, i + 1] for i in range(1, 6)], m(.30, .56, .62), .0012)
    t = .0031; dig = lambda x0, y0, S_, kx, ky, t=t: [(x0 + a * kx, y0 + b * ky, x0 + c * kx + (t if a == c else 0), y0 + d * ky + (t if b == d else t)) for a, b, c, d in S_]; NOL = [(0, 0, 1, 0), (0, 2, 1, 2), (0, 0, 0, 2), (1, 0, 1, 2)]
    seg(dig(-.013, .006, NOL, .009, .0095) + dig(.003, .006, NOL, .009, .0095), G); seg(dig(-.038, .029, NOL, .0028, .0022, .0007) + dig(-.033, .029, NOL, .0028, .0022, .0007), G); seg([(.018, .006, .027, .0078)], G)
    seg([(-.043, -.0065, .043, -.0058)] + [(-.043 + .0043 * i - .0003, -.0065, -.043 + .0043 * i + .0003, -.0065 + (.0055 if i % 5 == 0 else .0034)) for i in range(21)], G)
    for x0, x1 in ((-.043, -.022), (-.019, .018), (.021, .043)): seg([(x0, -.036, x1, -.0353), (x0, -.0145, x1, -.0138), (x0, -.036, x0 + .0007, -.0138), (x1 - .0007, -.036, x1, -.0138)], G)
    seg([(-.031, -.031, -.027, -.0302), (-.031, -.0195, -.027, -.0187), (-.031, -.0252, -.027, -.0244), (-.0277, -.031, -.027, -.0187)] + [(-.011 + .0022 * i, y, -.0095 + .0022 * i, y + .0045) for y in (-.0245, -.0325) for i in range(8)] + [(.026 + .0042 * i, y, .0285 + .0042 * i, y + .0040) for y in (-.0225, -.0315) for i in range(4)], G)
    seg([(-.066, .004, -.059, .0085), (-.0700, .0045, -.066, .0080)], m(.04, .55, .16), .0008); seg([(.059, .004, .066, .0085), (.066, .0045, .0700, .0080)], m(.012, .07, .028), .0008); seg([(-.064, .013, -.058, .017)], m(.05, .16, .62), .0008); seg([(-.064, -.006, -.058, -.002), (.058, -.006, .064, -.002)], m(.05, .055, .065), .0008)

# ---------- leg shield seen by the rider: two boxes beside the column, their pockets, the sloping foot board ----------
def perisai():
    o = (0, .72, .60); d = np.array([-.005, 0, -.002]); P = P_('kot1 kot2 kot3 kot4 fl1 fl2 blk blk2 b_in', ke=T['ke'] + d, k2=T['k2'] + d, kn=T['kn'] + d, wt=T['wt'] + d - [0, .003, 0], kn2=T['kn2'] + d, kn3=T['kn3'] + d, sil=T['sil'] + d, wi=T['wi'] + [-.006, -.004, 0], t1=(.200, .925, .268), t2=(.070, .925, .285), s2=(.058, .860, .285), c1=(.044, .915, .264), c10=(0, .920, .262), c2=(.044, .840, .252), c20=(0, .845, .248), c3=(.050, .625, .345), c30=(0, .625, .340), f0=(0, .500, .250), f1=(.060, .496, .252), u1=(.175, .82, .420), u2=(.075, .83, .365))
    lipat(P, ['ke k2 blk', 'k2 kn b_in blk2 blk', 'wt ke blk t1', 'wi wt t1 t2', ('t1 u1 u2 t2', HITAM), ('t1 blk kot1 u1', KASAR), ('u1 kot1 kot2 u2', KASAR), 'blk blk2 kot4 kot1', ('kot1 kot4 kot3 kot2', SAMPING), 't2 s2 c2 c1', ('t2 u2 kot2 s2', KASAR), 'c1 c2 c20 c10', 's2 kot2 kot3 c3 c2', 'c2 c3 c30 c20', ('c3 c30 f0 f1', SAMPING), ('kot3 fl2 f1 c3', SAMPING), ('kot3 kot4 fl1 fl2', SAMPING), 'kot4 blk2 b_in', 'kot4 b_in kn2 fl1', 'kn2 kn3 sil fl1', 'kn kn2 b_in'], PLASTIK, o, utuh=True, b=.0035, lembut=40, nama='perisai')
    f = petak(T['kot2'], T['kot1'], T['kot4'], T['kot3']); lubang_ = [f(u, v, .0015) for u, v in ((.30, .14), (.62, .12), (.90, .42), (.86, .92), (.60, .80), (.22, .40))]; n_ = lambda P: P if np.cross(P[1] - P[0], P[2] - P[0])[2] < 0 else P
    tempel([p + [0, 0, -.008] for p in lubang_], KASAR, o, 'kisi_suara', .010); c = f(.52, .50); putar(c + [0, 0, -.0085], (.1, .25, -1), [(-.002, .024), (.0015, .0235), (.0015, .020), (.0005, .0195), (.0005, 1e-9)], HITAM, 20, 'kisi_suara'); putar((c + [0, 0, -.0085]) * [-1, 1, 1], (-.1, .25, -1), [(-.002, .024), (.0015, .0235), (.0015, .020), (.0005, .0195), (.0005, 1e-9)], HITAM, 20, 'kisi_suara')
    # left: a lid over the pocket with the buttons of the sound system and a socket; right: the pocket is open, the round key stands in it
    L = dict(a=(.190, .915, .272), b=(.076, .915, .287), c=(.064, .812, .312), d=(.164, .790, .392)); lipat(L, ['a b c d'], SAMPING, o, b=.003, tebal=.006, sisi=(1,), nama='tutup_laci'); g = petak(L['a'], L['b'], L['c'], L['d']); nn = np.cross(np.array(L['b']) - L['a'], np.array(L['d']) - L['a']); nn = nn / np.linalg.norm(nn); nn = nn if nn[2] < 0 else -nn
    putar(g(.52, .34), nn, [(-.002, .021), (.003, .0205), (.004, .019), (.004, .008), (.0052, .0075), (.0052, 1e-9)], ABU, 20, 'tombol'); [kotak(g(.52, .34) + nn * .0042 + np.array([.0135 * np.cos(q), .0135 * np.sin(q), 0]), (.0015, .0085, .001), 8, PLASTIK, .0002, 'tombol') for q in (.8, 2.36, 3.9, 5.5)]; kotak(g(.55, .66) + nn * .002, (.022, .011, .006), 8, ABU, .002, 'tombol')
    c = np.array([-.092, .822, .345]); ax = (0, .35, -.94); putar(c, ax, [(-.03, .024), (.004, .024), (.007, .021), (.005, .018)], KASAR, 20, 'kunci'); putar(c, ax, [(.003, .0195), (.0085, .019), (.0085, .015), (.004, .0145)], KROM, 20, 'kunci'); putar(c, ax, [(.003, .015), (.012, .0135), (.014, .011), (.014, 1e-9)], ABU, 14, 'kunci'); kotak(c + np.array([0, .006, -.0145]), (.005, .022, .007), 20, KROM, .0015, 'kunci')
    # small framed opening on the column, a bag hook under it
    q = petak((-.040, .835, .2525), (.040, .835, .2525), (.045, .640, .337), (-.045, .640, .337)); K_ = [q(.5 + a, b, 0) for a, b in ((-.14, .10), (.14, .10), (.20, .20), (.13, .50), (-.13, .50), (-.20, .20))]; nn = np.cross(K_[1] - K_[0], K_[2] - K_[0]); nn /= np.linalg.norm(nn); nn = nn if nn[2] < 0 else -nn
    K_ = [p + nn * .001 for p in K_]; pipa([(*p, .0026) for p in K_ + K_[:1]], ALU, 5, 'kunci_jok'); tempel(K_, HITAM, o, 'kunci_jok', .002, (1,)); kotak(np.mean(K_, 0) + nn * .002, (.010, .026, .006), 25, KASAR, .002, 'kunci_jok')
    [putar(T['t1'] * [s, 1, 1] + [0, 0, 0] if 't1' in T else np.array([s * .186, .921, .271]), (0, .4, -.9), [(-.004, .005), (.002, .0045), (.002, 1e-9)], ABU, 6, 'baut') for s in (1, -1)]; [putar(S(254, 308, .206) * [s, 1, 1], (s, .1, -.7), [(-.004, .006), (.003, .0055), (.003, 1e-9)], ABU, 6, 'baut') for s in (1, -1)]

# ---------- tunnel with the battery lid, foot boards ----------
def terowongan():
    o = (0, .25, .05); A = [(360, 374), (420, 352), (475, 331)]; B = [(357, 387), (440, 373), (486, 360)]; C = [(330, 416), (400, 396), (478, 390), (512, 396)]; P = {}
    for i, q in enumerate(A): P[f'a{i}'] = S(*q, .090); P[f'z{i}'] = P[f'a{i}'] * [0, 1, 1] + [0, .010, 0]
    for i, q in enumerate(B): P[f'b{i}'] = S(*q, .104)
    for i, q in enumerate(C): P[f'c{i}'] = S(*q, .114)
    P['a0'] = T['fl2']; P['z0'] = np.array((0, .500, .250)); P['c0'] = T['fl1'] + [0, .004, -.012]; L = P_('sil s1 s1b sr'); D = np.array([-.006, -.004, 0]); L = {k: v + D for k, v in L.items()}; P.update(L); P.update(f0=(.118, .322, .285), f1=(.122, .330, .14), f2=(.124, .345, -.03), f3=(.126, .386, -.135), a3=(.092, .612, -.10), z3=(0, .620, -.10), b3=(.106, .56, -.10))
    P = {k: np.array(v) for k, v in P.items()}
    lipat(P, ['z0 a0 a1 z1', 'z1 a1 a2 z2', 'z2 a2 a3 z3', 'a0 b0 b1 a1', 'a1 b1 b2 a2', 'a2 b2 b3 a3', ('b0 c0 c1 b1', KASAR), ('b1 c1 c2 b2', KASAR), ('b2 c2 c3 b3', KASAR), 'c0 f0 f1 c1', 'c1 f1 f2 c2', 'c2 f2 f3 c3', ('f0 sil s1 f1', KASAR), ('f1 s1 s1b f2', KASAR), ('f2 s1b sr f3', KASAR), 'a0 c0 b0', ], SAMPING, o, utuh=True, b=.004, lembut=20, nama='terowongan')
    n = lambda a, b, c: (lambda m: m / np.linalg.norm(m) * np.sign(m[0]))(np.cross(P[b] - P[a], P[c] - P[a]))
    for s in (1, -1): pipa([(*((P[k] + [.0005, 0, 0]) * [s, 1, 1]), .0013) for k in ('b0', 'b1', 'b2')], HITAM, 4, 'garis_tutup'); pipa([(s * x, y, z, .0013) for x, y, z in (P['a2'] + [0, .001, .004], P['b2'] + [0, .001, .004])], HITAM, 4, 'garis_tutup')
    for (a, b) in (((345, 407), (385, 397)), ((388, 396), (412, 390))): tempel([S(*a, .1185), S(*b, .1185), S(b[0] - 3, b[1] + 6, .1190), S(a[0] + 8, a[1] + 6, .1190)], PLASTIK, o, 'rusuk', .008)
    # flap of the charging socket with the picture of a plug
    m = [S(q, w, .1205) for q, w in ((468, 389), (497, 388), (502, 392), (504, 407), (475, 408), (469, 402))]; tempel(m, KILAP, o, 'tutup_colok', .010); f = petak(S(468, 389, .1225), S(500, 389, .1225), S(503, 408, .1225), S(470, 408, .1225)); w = (.55, .56, .58, .5, 0)
    for u0, u1, v0, v1 in ((.12, .30, .36, .58), (.14, .17, .22, .36), (.25, .28, .22, .36), (.195, .225, .58, .82)): tempel([f(u, v, .0004) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], w, o, 'tutup_colok', .001, b=.0003)
    # bright plate with a slot let into the foot board
    Y = lambda x, z: np.interp(z, [-.137, -.03, .14, .29], [.387, .352, .330, .320]) + .005
    E_ = [(.205, .245), (.206, .10), (.190, .030), (.168, .028), (.160, .055), (.160, .235)]; tempel([np.array([x, Y(x, z), z]) for x, z in E_], PERAK, o, 'pelat_kaki', .010); tempel([np.array([x, Y(x, z) + .0012, z]) for x, z in ((.187, .235), (.187, .11), (.177, .070), (.172, .075), (.178, .115), (.178, .235))], HITAM, o, 'pelat_kaki', .001); [putar((s * x, Y(x, z) + .001, z), (0, 1, .05), [(0, .004), (.0015, .0035), (.0015, 1e-9)], BAJA, 6, 'baut') for s in (1, -1) for x, z in ((.198, .20), (.198, .12), (.168, .20))]
    [putar((s * .172, Y(0, -.03) + .001, -.028), (0, 1, .15), [(0, .015), (.002, .014), (.002, 1e-9)], HITAM, 16, 'pelat_kaki') for s in (1, -1)]
    dalam_ = dict(a=(.092, .612, -.030), b=(.092, .53, -.030), a0=(0, .625, -.030), b0=(0, .53, -.030)); kotak((0, .600, -.13), (.17, .05, .20), 0, HITAM, .01, 'rongga'); kotak((0, .40, .02), (.19, .16, .30), 0, HITAM, .02, 'rongga')

# ---------- rear body: one bent sheet on each side; dark side panel under it ----------
def badan():
    P = P_('bf bu bn bb tl4 tl5', t1=S(560, 291, .168), t2=S(600, 275, .180), t3=S(660, 260, .170), r1=S(640, 330, .200), b1=S(480, 384, .172), b2=S(530, 389, .200), c1=S(500, 345, .182), c2=S(555, 325, .226), c3=S(605, 305, .230), c4=S(655, 285, .186), k1=S(615, 374, .196), n1=S(605, 386, .186))
    A_ = lambda q: np.column_stack([np.ones(len(q)), q[:, 1], q[:, 2], q[:, 1] ** 2, q[:, 1] * q[:, 2], q[:, 2] ** 2]); q = np.array(list(P.values())); k = np.linalg.lstsq(A_(q), q[:, 0], rcond=None)[0]  # the measured widths differ by some millimetres: one even bulge through them all, or the sheet looks dented
    for i in P: x = float((A_(np.array(P[i])[None]) @ k)[0]); P[i] = np.array([.15 * P[i][0] + .85 * x + (.003 if i in ('c1', 'c2', 'c3', 'c4') else 0), *P[i][1:]])
    licin(P, ['bf bu c1', 'bu t1 c2 c1', 't1 t2 c3 c2', 't2 t3 c4 c3', 't3 tl4 tl5 c4', 'bf c1 b1', 'c1 c2 b2 b1', 'c2 c3 bn k1 n1 bb b2', 'c3 c4 tl5 r1 bn'], CAT, (0, .58, -.25), tekuk='c1-c2-c3-c4', nama='bodi', h=.040, R=1.6, lembut=45)
    Q = dict(tl5=T['tl5'] + [-.006, .002, .004], r1=P['r1'] - [.010, 0, 0], bn=T['bn'] - [.012, 0, 0], k1=P['k1'] - [.012, 0, 0], bd=(.152, .664, -.566), a=S(690, 323, .150), b=S(662, 342, .152), c=S(632, 372, .156), d=S(612, 416, .160), e=S(592, 418, .164), f=S(588, 392, .172), g=S(702, 300, .140), h=S(700, 312, .140))
    lipat(Q, ['tl5 r1 b a bd', 'r1 bn c b', 'bn k1 d c', 'k1 f e d', 'tl5 bd h g'], SAMPING, (0, .55, -.30), b=.003, lembut=26, nama='sisi_gelap'); [putar((s * .1545, .662, -.563), (s, .1, -.2), [(-.003, .0065), (.003, .006), (.003, 1e-9)], KROM, 6, 'baut') for s in (1, -1)]; putar(S(629, 360, .158), (1, 0, 0), [(-.004, .012), (.002, .0115), (.002, 1e-9)], PLASTIK, 14, 'sumbat'); putar(S(629, 360, .158) * [-1, 1, 1], (-1, 0, 0), [(-.004, .012), (.002, .0115), (.002, 1e-9)], PLASTIK, 14, 'sumbat')
    # dark band between seat and body, floor of the tail, inside
    L = [T['bu'], P['t1'], P['t2'], P['t3'], T['tl4']]
    for s in (1, -1):
        for a, b in zip(L, L[1:]): dinding(a + [-.004, -.004, 0], b + [-.004, -.004, 0], b * [.80, 1, 1] + [0, -.004, 0], a * [.80, 1, 1] + [0, -.004, 0], (0, 2, -.3), KASAR, sisi=(s,), nama='alas_jok')
    I = dict(a=T['tl5'] - [.012, .004, 0], b=(.140, .615, -.47), c=(.140, .52, -.37), d=(.140, .43, -.25), a0=(0, .690, -.60), b0=(0, .610, -.47), c0=(0, .515, -.37), d0=(0, .42, -.25), e0=(0, .37, -.13), e=(.150, .37, -.13)); lipat(I, ['a a0 b0 b', 'b b0 c0 c', 'c c0 d0 d', 'd d0 e0 e'], KASAR, (0, .90, -.10), utuh=True, b=.002, lembut=20, nama='kolong')
    kotak((0, .66, -.38), (.26, .12, .34), 14, HITAM, .02, 'rongga'); kotak((0, .52, -.17), (.24, .18, .20), 0, HITAM, .02, 'rongga')

# ---------- seat: a skin through rows that run from the middle over the edge down to the body; piping and seams ----------
def jok():
    C = [(.612, .040), (.655, .049), (.712, .047), (.765, .030), (.803, -.004), (.818, -.050), (.828, -.130), (.835, -.250), (.844, -.345), (.866, -.410), (.889, -.462), (.901, -.540), (.908, -.616), (.907, -.655), (.893, -.681), (.862, -.694)]
    E = [(.080, .612, .024), (.086, .656, .032), (.090, .712, .028), (.093, .760, .010), (.096, .790, -.022), (.102, .804, -.064), (.112, .816, -.140), (.130, .821, -.250), (.134, .829, -.345), (.132, .850, -.410), (.128, .874, -.462), (.121, .887, -.540), (.110, .895, -.616), (.098, .893, -.650), (.082, .882, -.670), (.066, .860, -.683)]
    N = [(.097, .610, .004), (.104, .640, .006), (.111, .672, -.004), (.119, .698, -.028), (.128, .716, -.060), (.140, .730, -.100), (.158, .754, -.165), (.177, .783, -.255), (.176, .802, -.340), (.167, .820, -.400), (.159, .842, -.455), (.146, .858, -.540), (.130, .870, -.612), (.116, .872, -.643), (.100, .866, -.660), (.080, .855, -.672)]
    B = [(.104, .608, -.018), (.108, .608, -.034), (.112, .608, -.052), (.116, .609, -.070), (.122, .613, -.092), (.134, .632, -.125), (.156, .672, -.185), (.170, .722, -.260), (.170, .757, -.335), (.166, .772, -.395), (.160, .785, -.455), (.148, .806, -.540), (.134, .832, -.606), (.122, .842, -.636), (.104, .846, -.652), (.082, .848, -.664)]; baris = []
    for i, (c, e, m, b) in enumerate(zip(C, E, N, B)): g = [np.interp(i, [0, 3, 8], [.80, .85, 1]), 1, 1]; e, m, b = (np.array(q) * g for q in (e, m, b)); k = np.array([0, c[0], c[1]]); e, m, b = np.array(e), np.array(m), np.array(b); h = k * .5 + e * .5 + [0, (c[0] - e[1]) * .28, (c[1] - e[2]) * .28 if c[0] < .8 else 0]; K = kurva([h * [-1, 1, 1], k, h, e, m, b], 3)[3:]; baris.append(np.vstack([K, b - [.012, .004, 0]]))
    R = np.array(baris); R = np.stack([kurva(R[:, j], 2) for j in range(R.shape[1])], 1); n, m = R.shape[:2]
    for s in (1, -1):
        V = (R * [s, 1, 1]).reshape(-1, 3); F = np.array([t for i in range(n - 1) for j in range(m - 1) for a in [i * m + j] for t in ([a, a + 1, a + m], [a + 1, a + m + 1, a + m])]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); p = _isi('jok', V, F, JOK); p['F'] = F if (w * (q.mean(1) - [0, .70, -.30])).sum() > 0 else F[:, ::-1]
    for r, mt, arah in ((R[0], KASAR, 1), (R[-1], JOK, -1)):  # closed below the front and behind
        V = np.vstack([[[0, r[0][1] + (.004 if arah > 0 else -.012), r[0][2] - (.05 if arah > 0 else -.0)]], r, r[1:] * [-1, 1, 1]]); N_ = len(r); F = np.array([[0, i, i + 1] for i in range(1, N_)] + [[0, N_ + i, N_ + i - 1] if i > 1 else [0, N_ + 1, 1] for i in range(1, N_)]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); _isi('jok', V, F, mt)['F'] = F if (w[:, 1].sum() < 0 if arah > 0 else w[:, 2].sum() < 0) else F[:, ::-1]
    jh = (.055, .010, .016, .6, 0)
    for s in (1, -1):
        pipa([(*(p * [s, 1, 1] + [s * .0006, .0010, .0008]), .0018) for p in kurva([R[i, 6] for i in (0, 2, 4, 6)] + [R[7, 5], R[8, 4], R[9, 2], R[9, 0]], 2)], jh, 4, 'jahitan')  # round the front face
        L = [R[i, j] for i, j in ((15, m - 2), (16, m - 3), (17, m - 4), (18, m - 5), (19, 9), (19, 7), (19, 5), (19, 3), (19, 0))]; L = kurva(L, 2); pipa([(*(p * [s, 1, 1] + [s * .0004, .0006, 0]), .0016) for p in L], jh, 4, 'jahitan')
    kotak((0, .598, -.075), (.19, .040, .10), 0, KASAR, .008, 'dudukan_jok'); kotak((0, .860, -.655), (.12, .030, .05), 0, KASAR, .006, 'dudukan_jok')

# ---------- tail lamp: a red band round two dark faces that meet in the middle ----------
def ekor():
    o = (0, .73, -.45); q0 = np.array((0, .833, -.790)); q1 = np.array((.070, .796, -.790)); q2 = np.array((.040, .690, -.735)); q3 = np.array((.104, .822, -.690)); q4, q5 = T['tl4'] + [0, 0, -.002], T['tl5'] + [0, 0, -.003]; q6 = np.array((.118, .722, -.610)); q7 = np.array((.098, .690, -.655))
    # upper band, the pointed side with its clear window, the lower band
    a3 = np.array((.108, .807, -.697)); a0 = np.array((0, .817, -.793)); a1 = np.array((.060, .793, -.792)); w1 = np.array((.140, .782, -.655)); w2 = np.array((.158, .757, -.580)); w3 = np.array((.155, .722, -.545)); b6 = np.array((.128, .738, -.625))
    lipat(dict(q0=q0, q3=q3, q4=q4, a3=a3, a1=a1, a0=a0, q1=q1, w1=w1, w2=w2, q5=q5, w3=w3, q6=q6, b6=b6), ['q0 q3 a3 a1 a0', 'q3 q4 w2 w1 a3', ('w1 w2 w3', (.42, .40, .42, .10, .2)), 'w1 w3 q5 q6 b6', 'a3 w1 b6'], (.30, .27, .285, .12, .2), o, utuh=True, b=.0018, tebal=.006, lembut=16, nama='lampu_belakang')
    f = petak(a3 * .5 + q3 * .5, w1 * .45 + q4 * .55, w1 * .8 + q4 * .2, a3 * .82 + q3 * .18); tempel([f(u, v, .0022) for u, v in ((-.6, .15), (.96, .1), (.92, .9), (-.6, .8))], NYALA, o, 'lampu_nyala', .003); g = petak(w1, w3, q5, q6); tempel([w1 * .55 + b6 * .45 + [.0015, 0, -.002], w3 * .85 + q5 * .15 + [.002, 0, -.001], w3 * .35 + q5 * .65 + [.002, 0, -.001], q6 * .45 + b6 * .55 + [.0015, 0, -.002]], NYALA, o, 'lampu_nyala', .003)
    f = petak(w1, w2, w3, (w1 + w3) / 2); [kotak(w2 * k + w3 * (1 - k) + (w1 - w2) * .16 + [.002, 0, 0], (.006, .011, .011), 30, LED, .002, 'sein_belakang') for k in (.75, .48, .2)]
    for s in (1, -1): pipa([(*(p * [s, 1, 1]), r) for p, r in ((a0 * .5 + q0 * .5 + [0, .001, -.001], .0055), (a1 * .5 + q1 * .5 + [-.004, .002, -.002], .0055), (a1 * .75 + q2 * .25 + [.004, 0, -.003], .004), (q2 + [.002, .006, -.004], .003))], NYALA, 6, 'lampu_nyala'); pipa([(*(p * [s, 1, 1]), .0045) for p in (a1 * .8 + a3 * .2 + [.003, .005, 0], a3 * .5 + q3 * .5 + [.002, 0, 0])], NYALA, 6, 'lampu_nyala')
    # dark faces between the bands, with the brake light in them; pale rim on the inner side
    lipat(dict(a0=a0, a1=a1, a3=a3, b6=b6, q6=q6, q7=q7, q2=q2, q20=q2 * [0, 1, 1] + [0, 0, -.012], m=(.030, .745, -.770), m0=(0, .748, -.778)), ['a0 a1 m m0', 'a1 a3 b6 q7 q2 m', 'b6 q6 q7', 'm q2 q20 m0'], KILAP, o, utuh=True, b=.002, tebal=.005, lembut=10, nama='muka_ekor')
    f = petak(a1, a3, b6 * .4 + q7 * .6, q2); tempel([f(u, v, .002) for u, v in ((.12, .10), (.32, .08), (.62, .80), (.44, .86))], (.62, .02, .012, .16, 0), o, 'rem', .004); [tempel([f(.17 + .075 * i, .16 + .14 * i, .0045), f(.27 + .075 * i, .15 + .14 * i, .0045), f(.30 + .075 * i, .24 + .14 * i, .0045), f(.20 + .075 * i, .25 + .14 * i, .0045)], NYALA, o, 'rem', .002) for i in range(4)]
    tempel([f(u, v, .002) for u, v in ((.60, .22), (.72, .20), (.90, .56), (.74, .66))], (.10, .10, .11, .14, .2), o, 'rem', .003); pipa([(*(p * [1, 1, 1]), .0022) for p in (a1, np.array((.030, .745, -.772)), q2 + [0, 0, -.002])], ABU, 4, 'rem'); pipa([(*(p * [-1, 1, 1]), .0022) for p in (a1, np.array((.030, .745, -.772)), q2 + [0, 0, -.002])], ABU, 4, 'rem')
    # reflector and tail floor
    kotak((0, .676, -.735), (.052, .030, .010), -14, MERAH, .0015, 'mata_kucing'); kotak((0, .676, -.728), (.060, .038, .010), -14, KASAR, .002, 'mata_kucing')
    lipat(dict(a=q2 + [0, -.002, .004], b=q7, c=q6, d=T['tl5'] - [.010, .012, 0], e=(.120, .655, -.575), a0=(0, .688, -.742), e0=(0, .650, -.590), k=(.050, .655, -.700), k0=(0, .650, -.710)), ['a0 a k k0', 'a b k', 'b c d e k', 'k e e0 k0'], KASAR, (0, .80, -.55), utuh=True, b=.002, tebal=.004, lembut=20, nama='kolong_ekor'); kotak((0, .735, -.64), (.13, .070, .15), 0, HITAM, .02, 'rongga')

# ---------- grab rail and carrier in one cast piece ----------
def behel():
    y = lambda z: float(np.interp(z, [-.945, -.80, -.70, -.60, -.56], [.878, .877, .872, .848, .836])); q = lambda *L: [np.array([x, y(z), z]) for x, z in L]; t = .016
    for L in (((.090, -.925), (.112, -.785), (.082, -.790), (.066, -.905)), ((.112, -.785), (.136, -.705), (.098, -.700), (.082, -.790)), ((.136, -.705), (.190, -.590), (.158, -.578), (.098, -.700)), ((.190, -.590), (.178, -.515), (.150, -.520), (.158, -.578))): papan(q(*L), t, PERAK, 'behel')
    foot = lambda x, z, yy: np.array([x, yy, z]); papan([foot(.190, -.590, .848), foot(.180, -.500, .795), foot(.146, -.505, .793), foot(.152, -.575, .840)], .020, PERAK, 'behel')
    for L in (((.0, -.945), (.050, -.940), (.090, -.925), (.066, -.900), (.0, -.905)), ((0, -.850), (.075, -.845), (.080, -.822), (0, -.822)), ((0, -.770), (.092, -.770), (.112, -.728), (.098, -.700), (0, -.735))):  # rear bar, bar across, front web
        for s in (1, -1): papan([p * [s, 1, 1] - [0, .001, 0] for p in q(*L)], t, PERAK, 'behel', sisi=(1,))
    papan(q((.026, -.93), (.034, -.76), (-.034, -.76), (-.026, -.93)), .018, PERAK, 'behel', sisi=(1,)); [papan([p + [0, .003, 0] for p in q((x + .004, -.90), (x + .010, -.76), (x + .002, -.76), (x - .004, -.90))], .005, ALU, 'behel', sisi=(1, -1)) for x in (.024,)]
    papan([foot(.075, -.700, .868), foot(.050, -.715, .868), foot(.050, -.690, .835), foot(.080, -.675, .835)], .03, PERAK, 'behel'); kotak((0, .838, -.715), (.11, .046, .045), 20, PERAK, .008, 'behel'); putar((0, .8745, -.720), (0, 1, .1), [(0, .010), (.003, .009), (.003, .005), (.001, .0045), (.001, 1e-9)], KROM, 12, 'baut')
    [selang([(s * .150, .825, -.590), (s * .110, .832, -.660), (s * .06, .835, -.705)], .010, PERAK, 6) for s in (1, -1)]

# ---------- belly: dark side covers, floor, stand ----------
def perut():
    o = (0, .30, .05); P = P_('sl sl2 sl3 sr', sg=T['sg'], sf=T['sf'], a=S(500, 452, .194), b=S(588, 417, .186), c=S(592, 446, .172), d=S(548, 474, .170), e=S(541, 506, .150), f=S(440, 505, .150), g=S(390, 500, .150), h=(.125, .163, .37), h0=(0, .160, .38), g0=(0, .155, .20), f0=(0, .150, .05), e0=(0, .152, -.21), g1=(.120, .158, .20), f1=(.120, .152, .05), e1=(.120, .154, -.21), r1=(.120, .30, -.21), r0=(0, .30, -.21)); P.update({k: P[k] - [.007, -.002, 0] for k in ('sl', 'sl2', 'sl3', 'sr', 'sg', 'sf')})
    lipat(P, ['sg sl g', 'sl sl2 f g', 'sl2 sl3 a d e f', 'a b c d', 'sl3 sr b a', 'sf sg g h', 'h g g1', 'h h0 g0 g1', 'g f f1 g1', 'g1 g0 f0 f1', 'f e e1 f1', 'f1 f0 e0 e1', 'e1 e0 r0 r1', 'e e1 r1 d'], SAMPING, o, utuh=True, b=.003, lembut=24, nama='perut')
    kotak((0, .258, -.10), (.20, .14, .26), 0, HITAM, .02, 'rongga'); kotak((0, .27, .20), (.22, .16, .26), 0, HITAM, .02, 'rongga'); baut([(.158, .172, .115), (-.158, .172, .115)], .006, KROM)
    # swing arm mount: plates with two bolts, the pivot
    for s in (1, -1):
        lempeng(bulat([(q[2], q[1]) for q in (S(572, 443, .14), S(593, 441, .14), S(597, 462, .14), S(588, 478, .14), S(586, 494, .14), S(570, 496, .14), S(563, 480, .14))], .008), s * .110, s * .146, RANGKA, .004, 'dudukan_lengan'); baut([(s * .147, *S(584, 459, .147)[1:]), (s * .147, *S(581, 489, .147)[1:])], .009, KROM, .008)
    pipa([(-.14, .278, -.316, .012), (.14, .278, -.316, .012)], BAJA, 8, 'as')
    # side stand, folded; the lug it turns on
    p = lambda a, b, x: tuple(S(a, b, x)); putar(S(450, 492, .160), (1, 0, 0), [(-.02, .024), (.014, .022), (.018, .014), (.024, .012), (.024, 1e-9)], KROM, 14, 'standar'); pipa([(*p(455, 494, .172), .012), (*p(480, 497, .182), .010), (*p(512, 495, .186), .010)], PERAK, 8, 'standar'); kotak(S(516, 493, .188), (.020, .026, .030), 0, PERAK, .004, 'standar'); pipa([(*p(490, 495, .186), .005), (*p(499, 482, .200), .004)], PERAK, 6, 'standar'); selang([p(452, 485, .176), p(478, 490, .188), p(500, 492, .190)], .0045, BAJA, 5)

# ---------- fork with bellows, mudguard, disc and red caliper ----------
def depan():
    y, z = AD; u = np.array([0, .932, -.362]); u /= np.linalg.norm(u)
    for s in (1, -1):
        A = np.array([s * .092, y - .010, z + .006]); q = lambda t, dx=0, dz=0: A + u * t + [s * dx, 0, dz]
        pipa([(*q(-.01), .019), (*q(.02), .0225), (*q(.235), .0215), (*q(.245), .024), (*q(.262), .024)], RANGKA, 12, 'garpu'); L = []
        for i in range(9): t = .262 + .0145 * i; L += [(*q(t), .0225), (*q(t + .007), .0290)]
        pipa(L + [(*q(.395), .022), (*q(.398), .0165), (*q(.50), .0165)], KARET, 14, 'karet_garpu'); kotak(q(.000), (.034, .046, .050), 21, RANGKA, .008, 'garpu')
        B = [S(a, b, .105) for a, b in ((191, 380), (160, 398), (176, 419), (166, 451), (168, 468), (186, 463), (207, 409), (210, 383))]; lempeng(bulat([(p[2], p[1]) for p in B], .004), s * .080, s * .117, PLASTIK, .007, 'penutup_garpu'); lempeng(bulat([(p[2], p[1]) for p in (S(196, 388, .117), S(180, 397, .117), S(186, 416, .117), S(178, 446, .117), S(186, 447, .117), S(200, 410, .117))], .003), s * .115, s * .1195, KASAR, .002, 'penutup_garpu'); baut([(s * .118, *S(199.5, 397, .118)[1:]), (s * .118, *S(168.5, 448, .118)[1:])], .0065, KROM)
    pipa([(-.115, y, z, .009), (.115, y, z, .009)], BAJA, 8, 'as'); [putar((s * .113, y, z), (s, 0, 0), [(-.004, .016), (.006, .015), (.006, .008), (.010, .007), (.010, 1e-9)], KROM, 12, 'as') for s in (1, -1)]
    cakram(AD, .066, .122, .084, .0045, 40)
    for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (z + r_ * np.cos(a + b), y + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(.090, -.13), q(.090, .13), q(.026, .5)]), .030, .0625, PELEK, .002, 'dudukan_cakram')['roda'] = AD; c = q(.084, 0); putar((.0665, c[1], c[0]), (1, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], KROM, 6, 'baut')['roda'] = AD
    K = [S(a, b, .10) for a, b in ((221, 453), (229, 455), (238, 453), (244, 462), (239, 470), (243, 482), (239, 494), (226, 491), (216, 489), (215, 480), (221, 474), (219, 462))]; lempeng(bulat([(p[2], p[1]) for p in K], .004), .072, .104, CAKRAM_MERAH, .006, 'kaliper'); lempeng(bulat([(p[2], p[1]) for p in (S(225, 460, .1), S(237, 459, .1), S(237, 486, .1), S(224, 484, .1))], .006), .100, .112, CAKRAM_MERAH, .004, 'kaliper'); baut([(.104, *S(212, 437, .1)[1:]), (.104, *S(212, 460, .1)[1:])], .008, KROM); lempeng(bulat([(p[2], p[1]) for p in (S(207, 432, .1), S(217, 434, .1), S(224, 462, .1), S(220, 478, .1), S(208, 465, .1))], .005), .080, .098, RANGKA, .003, 'kaliper'); baut([(.112, *S(231, 466, .112)[1:]), (.112, *S(230, 481, .112)[1:])], .005, BAJA)
    selang([(.10, .27, .575), (.105, .33, .555), (.104, .42, .545), (.085, .56, .50)], .0045, KARET, 5); selang([(-.06, .26, .66), (-.095, .34, .60), (-.095, .48, .55), (-.07, .58, .49)], .0035, KARET, 5)
    P = {k: np.array(v) for k, v in dict(a0=(0, .418, .936), a=(.038, .411, .922), a1=(.060, .404, .884), b0=(0, .468, .876), b=(.048, .460, .866), b1=(.074, .420, .840), c0=(0, .502, .800), c=(.052, .495, .794), c1=(.078, .447, .772), c2=(.080, .418, .790), d0=(0, .518, .710), d=(.052, .511, .706), d1=(.079, .462, .702), d2=(.082, .372, .750), e0=(0, .508, .620), e=(.050, .501, .620), e1=(.078, .462, .640), e2=(.081, .440, .690), f0=(0, .474, .548), f=(.046, .468, .550), f1=(.074, .436, .562), f2=(.074, .366, .497), g0=(0, .430, .500), g=(.044, .424, .500)).items()}
    licin(P, ['a0 a b b0', 'a a1 b1 b', 'b0 b c c0', 'b b1 c1 c', 'b1 c2 c1', 'c0 c d d0', 'c c1 d1 d', 'c1 c2 d2 d1', 'd0 d e e0', 'd d1 e1 e', 'd1 d2 e2 e1', 'e0 e f f0', 'e e1 f1 f', 'f0 f g g0', 'f f1 f2 g'], CAT, (0, .30, .695), utuh=True, tebal=.005, tekuk='c1-d1-e1', nama='spatbor_depan', h=.028, R=.4, lembut=60)
    kotak((0, .610, .480), (.23, .030, .070), 25, RANGKA, .006, 'segitiga')

# ---------- rear wheel with the motor in its hub ----------
def roda_motor():
    y, z = AB; i0 = len(out); S1.roda(AB, .240, .160, .060, .047, 'roda_belakang', 90); del out[i0 + 4:]
    for s in (1, -1):
        p = putar((0, y, z), (s, 0, 0), [(.030, .158), (.036, .150), (.036, .145), (.047, .142), (.050, .132), (.050, .124), (.045, .120), (.045, .098), (.052, .092), (.056, .060), (.066, .052), (.068, .030), (.068, 1e-9)], (.013, .013, .014, .28, .3), 48, 'motor'); p['roda'] = AB
        for i in range(12): a = i * np.pi / 6 + .15; putar((s * .0495, y + .137 * np.sin(a), z + .137 * np.cos(a)), (s, 0, 0), [(-.002, .0052), (.003, .0048), (.003, 1e-9)], KROM, 6, 'baut')['roda'] = AB
        putar((s * .0455, y, z), (s, 0, 0), [(0, .1195), (.0012, .1190), (.0012, .1165), (0, .1160)], ABU, 40, 'motor')['roda'] = AB
        for i in range(10): a = i * np.pi / 5; c = np.array([s * .0465, y + .109 * np.sin(a), z + .109 * np.cos(a)]); kotak(c, (.004, .018, .006), 90 - np.degrees(a), (.013, .013, .014, .34, .3), .001, 'motor')['roda'] = AB
    pipa([(-.125, y, z, .009), (.125, y, z, .009)], BAJA, 8, 'as')

# ---------- cast arms on both sides, shock absorbers with red springs and gold reservoirs, inner mudguard, cable ----------
def lengan():
    y, z = AB; q = lambda a, b, x: S(a, b, x); L = dict(a=q(594, 456, .136), b=q(602, 447, .137), c=q(650, 439, .138), d=q(700, 448, .126), e=q(718, 455, .122), f=q(738, 457, .120), g=q(746, 469, .118), h=q(738, 483, .120), i=q(640, 482, .134), j=q(600, 478, .137), k=q(593, 468, .136), m=q(642, 470, .143), n=q(700, 468, .130), o=q(606, 462, .144))
    K = {k + '_': v * [0, 1, 1] + [v[0] - .045, 0, 0] for k, v in L.items() if k in 'abcdefghijk'}; R = 'abcdefghijk'; ob = np.array((.095, .26, -.50))
    lipat({**L, **K}, ['a b c m o', 'c d n m', 'd e f g n', 'g h n', 'h i m n', 'i j o m', 'j k a o', *[f'{a} {b} {b}_ {a}_' for a, b in zip(R, R[1:] + R[0])]], PERAK, ob, b=.0035, tebal=.004, lembut=16, nama='lengan_ayun')
    for s in (1, -1):
        for a, b, r in ((620, 455, .009), (618, 473, .0095)): putar(q(a, b, .1405) * [s, 1, 1], (s, 0, 0), [(-.004, r), (.0018, r * .95), (.0012, r * .8), (.0012, 1e-9)], KASAR if b > 460 else PERAK, 14, 'sumbat')
        lempeng(bulat([(p[2], p[1]) for p in (q(708, 469, .12), q(714, 462, .12), q(742, 462, .12), q(744, 477, .12), q(714, 477, .12))], .003), s * .116, s * .1255, HITAM, .002, 'ujung_lengan'); kotak((s * .125, *q(719, 469, .12)[1:]), (.010, .017, .020), 0, KROM, .003, 'as'); putar((s * .121, y, z), (s, 0, 0), [(0, .013), (.010, .0125), (.010, .008), (.018, .007), (.018, 1e-9)], BAJA, 10, 'as')
        lempeng(bulat([(p[2], p[1]) for p in (q(697, 449, .12), q(704, 430, .12), q(711, 430, .12), q(719, 455, .12))], .004), s * .098, s * .108, PERAK, .003, 'kuping'); lempeng(bulat([(p[2], p[1]) for p in (q(697, 449, .12), q(704, 430, .12), q(711, 430, .12), q(719, 455, .12))], .004), s * .130, s * .138, PERAK, .003, 'kuping'); baut([(s * .138, *q(707, 442, .13)[1:])], .008, KROM)
        A, B = np.array([s * .124, .600, -.508]), np.array([s * .119, .330, -.625]); d = B - A; l = np.linalg.norm(d); d /= l; e = np.cross(d, [1., 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); p = lambda t, r=0, a=0: A + d * t + (e * np.cos(a) + f * np.sin(a)) * r
        t0, t1, t2, r_ = .062, .115, l - .034, .0225; tt = np.concatenate([np.linspace(t0, t1, 49), np.linspace(t1, t2, 34)[1:]]); aa = np.concatenate([np.linspace(0, 6 * 2 * np.pi, 49), 6 * 2 * np.pi + np.linspace(0, 3.6 * 2 * np.pi, 34)[1:]]); pipa([(*p(t, r_, a), .0046) for t, a in zip(tt, aa)], PER, 6, 'pegas')
        pipa([(*p(-.004), .010), (*p(.012), .016), (*p(.030), .0175), (*p(.034), .0215), (*p(.046), .0215), (*p(.048), .0255), (*p(.060), .0255)], RANGKA, 14, 'peredam'); pipa([(*p(.044), .0235), (*p(.052), .0235)], ALU, 14, 'peredam'); pipa([(*p(.055), .0095), (*p(l - .045), .0095)], KROM, 9, 'peredam'); pipa([(*p(l - .036), .0255), (*p(l - .028), .0255), (*p(l - .024), .014), (*p(l), .012)], ABU, 14, 'peredam')
        for P0, ax_ in ((A, 1), (B, 1)): putar(P0 - [s * .014, 0, 0], (s, 0, 0), [(0, .015), (.026, .015), (.030, .010), (.034, .009), (.034, 1e-9)], RANGKA, 12, 'peredam'); putar(P0 + [s * .012, 0, 0], (s, 0, 0), [(0, .008), (.007, .0075), (.007, 1e-9)], KROM, 6, 'baut')
        a, b = q(695, 350, .120) * [s, 1, 1], q(707, 381, .120) * [s, 1, 1]; dd = (b - a) / np.linalg.norm(b - a); w = lambda t: a + dd * t; H = np.linalg.norm(b - a); pipa([(*w(-.008), .015), (*w(0), .0205), (*w(.004), .0205)], RANGKA, 16, 'tabung'); pipa([(*w(.003), .0200), (*w(H * .72), .0200), (*w(H * .725), .0190), (*w(H * .76), .0190), (*w(H * .765), .0200), (*w(H - .003), .0200), (*w(H), .017)], EMAS, 18, 'tabung'); kotak((A + a) / 2 + [0, -.006, 0], (.026, .026, .052), -20, RANGKA, .006, 'tabung')
        lempeng(bulat([(p_[2], p_[1]) for p_ in (q(622, 440, .09), q(630, 412, .09), q(645, 398, .09), q(668, 395, .09), q(690, 446, .09), q(650, 438, .09))], .005), s * .074, s * .088, SAMPING, .003, 'spatbor_dalam'); baut([(s * .089, *q(640, 430, .09)[1:]), (s * .089, *q(678, 437, .09)[1:])], .007, KROM)
    sabuk(AB, 118, 186, 8, garis([(118, .262), (186, .262)]), garis([(118, .072), (186, .076)]), garis([(118, .045), (186, .05)]), KASAR, 'spatbor_dalam')
    selang([q(586, 476, .128), q(610, 484, .128), q(640, 482, .122), q(680, 486, .118), q(708, 490, .114), q(728, 483, .108)], .0065, (.48, .055, .012, .5, 0), 6)
    # right side: disc, red caliper above the arm, its hose
    cakram(AB, -.0745, .082, .052, .0045, 32); [out[-1].update(roda=AB)]; putar((-.066, y, z), (-1, 0, 0), [(0, .056), (.006, .055), (.006, .03)], PELEK, 20, 'dudukan_cakram')['roda'] = AB
    K = [sinar('R', a, b, x=-.092) for a, b in ((497, 607), (520, 583), (572, 587), (580, 616), (556, 640), (500, 640))]; lempeng(bulat([(p[2], p[1]) for p in K], .004), -.062, -.104, CAKRAM_MERAH, .008, 'kaliper'); c = np.mean(K, 0); lempeng(bulat([(c[2] - .022, c[1] + .018), (c[2] + .020, c[1] + .016), (c[2] + .022, c[1] - .014), (c[2] - .018, c[1] - .018)], .006), -.100, -.112, CAKRAM_MERAH, .004, 'kaliper'); baut([(-.112, c[1] + .006, c[2] - .010), (-.112, c[1], c[2] + .012)], .006, KROM); lempeng(bulat([(c[2] - .02, c[1] - .015), (c[2] + .03, c[1] - .005), (z + .03, y + .02), (z - .02, y + .03)], .008), -.080, -.092, PERAK, .003, 'kaliper')
    selang([(-.105, c[1] + .025, c[2] + .02), (-.128, .375, -.62), (-.142, .372, -.50), (-.146, .400, -.40), (-.144, .36, -.33), (-.140, .275, -.25)], .0055, KARET, 6, 4)

# ---------- cast bracket with the folded pillion peg ----------
def pijakan():
    q = lambda a, b, x=.212: S(a, b, x); o = (.10, .36, -.20)
    for L, x in (([(511, 400), (518, 395), (586, 392), (592, 399), (583, 412), (553, 424), (500, 455), (480, 457), (490, 447), (527, 420), (516, 409)], .206),):
        lubang_ = [(531, 407), (560, 408), (546, 420)]; P = {f'p{i}': q(a, b, x + (.004 if a > 540 else 0)) for i, (a, b) in enumerate(L)}; P.update({f'h{i}': q(a, b, x) for i, (a, b) in enumerate(lubang_)}); D = {k + '_': v - [.018, 0, 0] for k, v in P.items()}
        muka = ['p0 p1 h0 p10', 'p1 p2 h1 h0', 'p2 p3 p4 h1', 'p4 p5 h2 h1', 'p5 p6 p9 h2', 'p9 p10 h0 h2', 'p6 p7 p8 p9']; R = [f'p{i}' for i in range(11)]; lipat({**P, **D}, muka + [f'{a} {b} {b}_ {a}_' for a, b in zip(R, R[1:] + R[:1])] + [f'{a} {b} {b}_ {a}_' for a, b in (('h0', 'h1'), ('h1', 'h2'), ('h2', 'h0'))][:0], PERAK, o, b=.0035, tebal=.003, lapis=False, lembut=10, nama='penyangga')
        for a, b in (('h0', 'h1'), ('h1', 'h2'), ('h2', 'h0')): dinding(P[a], P[b], P[b] - [.018, 0, 0], P[a] - [.018, 0, 0], np.mean([P[k] for k in ('h0', 'h1', 'h2')], 0) + [.0, 0, 0], PERAK, nama='penyangga')
    for s in (1, -1): baut([(s * .2065, *q(520, 404)[1:]), (s * .2065, *q(498, 447)[1:])], .0085, ABU, .003); baut([(s * .2065, *q(520, 404)[1:]), (s * .2065, *q(498, 447)[1:])], .005, KROM, .005)
    a, b = S(560, 411, .218), S(592, 384, .232); r = np.array([0, a[1], a[2]])
    for s in (1, -1):
        a_, b_ = a * [s, 1, 1], b * [s, 1, 1]; d = (b_ - a_) / np.linalg.norm(b_ - a_); u = np.cross(d, [s, 0, 0]); u /= np.linalg.norm(u); w = np.cross(u, d); ring = lambda p, h, t: [p + u * i * h + w * j * t for i, j in ((1, .5), (.6, 1), (-.6, 1), (-1, .5), (-1, -.5), (-.6, -1), (.6, -1), (1, -.5))]; H = np.linalg.norm(b_ - a_); kulit([ring(a_ - d * .004, .011, .008), ring(a_, .014, .010), ring(b_ - d * .010, .013, .0095), ring(b_, .009, .007)], PERAK, 'pijakan'); [kotak(a_ + d * (H * (.35 + .12 * i)) + np.array([s * .0095, 0, 0]), (.004, .004, .020), 40, KARET, .001, 'pijakan') for i in range(5)]; putar(a_, (s, 0, 0), [(-.018, .012), (.012, .012), (.014, .008), (.014, 1e-9)], ABU, 12, 'pijakan')
        kotak((s * .180, *S(574, 402, .19)[1:]), (.05, .026, .040), 0, PERAK, .005, 'pijakan')

# ---------- short rear mudguard on its arm, plate, reflectors ----------
def belakang():
    P = {k: np.array(v) for k, v in dict(a0=(0, .672, -.640), a=(.070, .668, -.630), a1=(.118, .655, -.575), a2=(.112, .632, -.575), b0=(0, .640, -.720), b=(.050, .634, -.720), b1=(.078, .612, -.720), b2=(.074, .594, -.715), c0=(0, .608, -.810), c=(.036, .602, -.810), c1=(.056, .583, -.810), c2=(.054, .560, -.805), d0=(0, .575, -.880), d=(.034, .568, -.880), d1=(.052, .552, -.878), d2=(.050, .530, -.868), e0=(0, .540, -.905), e=(.034, .538, -.905), e1=(.048, .525, -.900)).items()}
    lipat(P, ['a0 a b b0', 'a a1 b1 b', 'a1 a2 b2 b1', 'b0 b c c0', 'b b1 c1 c', 'b1 b2 c2 c1', 'c0 c d d0', 'c c1 d1 d', 'c1 c2 d2 d1', 'd0 d e e0', 'd d1 e1 e', 'd1 d2 e1'], SAMPING, (0, .50, -.70), utuh=True, b=.003, tebal=.006, lembut=22, nama='spatbor_belakang')
    kotak((0, .592, -.905), (.056, .022, .070), 6, PLASTIK, .005, 'lampu_pelat'); kotak((0, .588, -.945), (.036, .014, .010), 6, TERANG, .002, 'lampu_pelat')
    a, b = np.array([0, .548, -.902]), np.array([0, .378, -.994]); d = (b - a) / np.linalg.norm(b - a); n = np.cross([1., 0, 0], d); n *= -np.sign(n[2]); p = lambda x, t, k=0: a + np.array([x, 0, 0]) + d * t + n * k
    lipat(dict(a=p(.088, 0), b=p(.092, .105), c=p(.050, .115), e=p(.026, .190), a0=p(0, 0), e0=p(0, .194), c0=p(0, .115)), ['a0 a b c c0', 'c0 c e e0'], PLASTIK, (0, .47, -.70), utuh=True, b=.003, tebal=.006, nama='pelat'); lipat({k: v - n * .006 for k, v in dict(a=p(.088, 0), b=p(.092, .105), c=p(.050, .115), e=p(.026, .190), a0=p(0, 0), e0=p(0, .194), c0=p(0, .115)).items()}, ['a0 a b c c0', 'c0 c e e0'], KASAR, (0, .47, -1.4), utuh=True, b=.003, tebal=.002, lapis=False, nama='pelat')
    for s in (1, -1): c = np.array([s * .118, .487, -.905]); pipa([(s * .070, .505, -.905, .008), (s * .112, .488, -.905, .008)], KASAR, 7, 'reflektor_samping'); putar(c, (s, 0, 0), [(-.010, .022), (.004, .031), (.008, .031), (.009, .0285), (.0075, .028)], KASAR, 20, 'reflektor_samping'); putar(c + [s * .0076, 0, 0], (s, 0, 0), [(0, .0282), (.0025, .025), (.003, 1e-9)], (.72, .24, .03, .16, 0), 18, 'reflektor_samping')

# ---------- picture: the chart of the paint gets a field of dark dots on the sills, in slanted bars without letters ----------
def gambar(im):
    x0, y0, x1, y1 = M.PETAK['cat']; k = 4; W_, H_ = (x1 - x0) * k, (y1 - y0) * k; a = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(a); at = lambda z, y: (((z - M.ZP) * M.SKALA + 4) * k, ((M.YP - y) * M.SKALA + 4) * k); atas = garis([(-.137, .385), (-.02, .355), (.12, .323), (.20, .312)]); bawah = garis([(-.137, .375), (-.045, .322), (.044, .268), (.20, .205)]); h = .0082
    for i in range(60):
        for j in range(30):
            z, y = .205 - i * h * .62, .19 + j * h + (i % 2) * h / 2; t = (z + (y - .28) * .55 - .19) / -.30  # along the sill, slanted
            if y > atas(z) - .010 or y < bawah(z) + .010 or not (0 < t < 1): continue
            if any(p < t < q for p, q in ((.02, .20), (.27, .52), (.60, .97))): r = .0036 * (1 - .55 * abs(((t * 3.2) % 1) - .5) * 2) * M.SKALA * k; c = at(z, y); d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=255)
    m = np.asarray(a.resize((x1 - x0, y1 - y0), Image.BOX), float)[..., None] / 255; G = np.asarray(im, float).copy(); G[y0:y1, x0:x1] = G[y0:y1, x0:x1] * (1 - .34 * m); return Image.fromarray(np.round(G).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); assert np.isfinite(V).all(); Q = V[F]; F = F[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); kunci = [tuple(q) for q in np.round(L['V'] * 1e5).astype(int)]
    k = [RATA.get(q) for q in kunci]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    k = [W.NORMAL.get(q) for q in kunci]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .3]); L['N'][i] = np.array([k[j] for j in i])  # the skins of licin() bring their own
    L, im = M.aus(L) if '--polos' not in sys.argv else (L, Image.new('RGB', (8, 8), 'white')); im = gambar(im) if im.size[0] > 8 else im
    if '--miring' in sys.argv: o = [(round(float(np.arctan((p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min())), 3), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(o)[:12])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_tx3000', [L], im, size); print('p_tx3000:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()

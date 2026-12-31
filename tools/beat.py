# Builds the Bit 110 (jalan-desa/assets/models/p_beat.glb and .jpg), a small step-through scooter of 2020 and later, after photographs. Needs nothing outside the repository.
#
#   python -P tools/beat.py  and then  python -P tools/cat_motor.py beat        (--daftar: triangles per part, --miring: what touches the road first, --potong: points of the silencer)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: the two hand levers and their holders (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, tools/srgt.py and tools/aerok.py. The corner points of the
# folded panels were solved from a turntable of 36 photographs with one fitted camera (axles at z = +-0.628, 0.8 px a millimetre, errors of 1 to 3 px).
# No maker's name, model name or badge is on the bike; the two colours and the slashes on the panels are drawn for the game.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G, aerok as A0, satria
from srgt import balok, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, KROM, HITAM, PERAK, MERAH, RATA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, cincin, garis, cakram
from aerok import lipat, tempel, sabuk, cer
_isi = X._isi

AD, AB = np.array([.247, .628]), np.array([.256, -.628])  # axles: y, z
CAT, AKSEN = (.46, .016, .014, .30, .25), (.66, .66, .64, .30, .10)  # the paint: red, and white below the crease
PELEK = (.016, .016, .017, .36, .3); OREN = (.55, .24, .05, .14, 0); ABUG = (.05, .05, .055, .16, .2); COR = (.17, .17, .175, .46, .5); GELAS = (.24, .25, .27, .08, .35); LANTAI = (.026, .026, .026, .78, 0)
G.AD, G.AB, G.CAT, G.HITAMCAT, G.PELEK, G.SKALA, G.ZP, G.YP = AD, AB, CAT, AKSEN, PELEK, 512, -.725, 1.07  # the functions of srgt.py read these: wheels, wear and the chart of the paint (pixels per metre, its upper left corner)

def roda(ax, R, RP, w, rw, nama, sudut):  # the tyre and rim of srgt.roda with four roots that fork into two thin spokes each
    n0 = len(out); G.roda(ax, R, RP, w, rw, nama, sudut); del out[n0 + 5:]
    y, z = ax; ti = lambda a, r, x=0: np.array([x, y + r * np.sin(a), z + r * np.cos(a)])
    def bilah(S):
        S = [(ti(np.radians(a), r), b, c) for a, r, b, c in S]; E = np.array([q[0] for q in S]); d = np.gradient(E, axis=0); R_ = []
        for (m, b, c), t in zip(S, d): q = np.cross(t / np.linalg.norm(t), [1., 0, 0]); R_.append([m + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .35), (.5, 1), (-.5, 1), (-1, .35), (-1, -.35), (-.5, -1), (.5, -1), (1, -.35))])
        kulit(R_, PELEK, nama)
    for i in range(4):
        a = sudut + 90 * i; bilah([(a, .026, .017, .024), (a, RP * .36, .0135, .019), (a, RP * .47, .010, .015)])
        for s in (1, -1): bilah([(a + s * 5, RP * .36, .0072, .015), (a + s * 13, RP * .56, .0064, .0125), (a + s * 21.5, RP * .82, .0050, .0105), (a + s * 23.5, RP - .012, .0075, .0115)])
    for p in out[n0:]: p['roda'] = ax

def bangun():
    roda(AD, .2465, .186, .042, .027, 'roda_depan', 86); roda(AB, .2560, .186, .047, .031, 'roda_belakang', 82)
    cakram(AD, .0600, .0955, .064, .0040, 40)
    for i in range(4): a = i * np.pi / 2 + .3; q = lambda r_, b: (AD[1] + r_ * np.cos(a + b), AD[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.022, -.5), q(.070, -.16), q(.070, .16), q(.022, .5)]), .034, .0565, PELEK, .002, 'dudukan')['roda'] = AD; c = q(.050, 0); putar((.0600, c[1], c[0]), (1, 0, 0), [(0, .0062), (.0035, .0054), (.0035, 1e-9)], BAJA, 6, 'baut')['roda'] = AD
    putar((-.034, *AB), (-1, 0, 0), [(0, .070), (.012, .069), (.016, .064), (.022, .038), (.034, .030), (.034, 1e-9)], PELEK, 24, 'naf')['roda'] = AB; putar((-.067, *AB), (-1, 0, 0), [(0, .0145), (.006, .0135), (.006, .009), (.012, .008), (.012, 1e-9)], BAJA, 8, 'as')['roda'] = AB
    depan(); lampu(); garpu(); kepala(); jam(); stang(); perisai(); papan(); kotak_jok(); badan(); buntut(); jok(); mesin(); kiri(); kanan(); knalpot(); belakang(); coretan()

# ---------- apron ----------
W = dict(E1=(.161, .905, .296), E2=(.097, .902, .337), V2=(.045, .818, .546), V4=(0, .782, .561), I1=(.163, .876, .355), I2=(.112, .839, .449), I2b=(.106, .820, .474), I3=(.094, .740, .573), I5=(.145, .778, .488), I4=(.167, .824, .422), mx=(.056, .762, .593), m0=(0, .747, .612), N0=(0, .696, .647), n1=(.046, .714, .624), Hi=(.093, .732, .576), HO=(.137, .757, .499), F2=(.188, .794, .402), NO=(.149, .691, .499), F1=(.109, .676, .565), HL=(.082, .659, .612), hm=(.042, .643, .619), H3=(0, .632, .619), L0=(0, .613, .582), L1=(.082, .627, .608),
    N1=(.182, .680, .349), ST=(.183, .599, .276), SQ=(.186, .565, .335), S3=(.190, .547, .305), TP=(.137, .381, .354), M1=(.152, .510, .363), M2=(.150, .527, .379), M3=(.120, .579, .484), M4=(.083, .611, .574))
def depan():
    o = (0, .72, .20)
    lipat(W, ['E1 I1 E2', 'E2 I1 I2 V2', 'V2 I2 I2b mx', 'V2 mx m0 V4', 'I2b I3 n1 mx', 'mx n1 N0 m0', 'E1 F2 I4 I1', 'F2 NO I5 I4', 'NO F1 HO I5', 'HO F1 HL', 'F1 L1 HL', 'HL L1 L0 H3 hm', 'I3 I5 HO Hi'], CAT, o, utuh=True, b=.0025, nama='sayap', lembut=34)
    lipat(W, ['ST N1 NO SQ', 'NO F1 M3 SQ', 'F1 L1 M4 M3', ('SQ M3 M2 S3', AKSEN), ('S3 M2 M1 TP', AKSEN)], CAT, (0, .60, .15), b=.0025, nama='sayap_bawah', lembut=30)
    # black cowl between the wings, the dark gap under its tip
    V = dict(E2=(.0955, .9035, .3385), V0=(0, .932, .363), V1=(.055, .917, .352), V2=(.0445, .8215, .549), V3=(0, .799, .563), vc=(.028, .857, .497), v0=(0, .868, .505), r0=(0, .905, .300), r1=(.080, .895, .300))
    lipat(V, ['V0 V1 vc v0', 'v0 vc V3', 'V1 E2 V2 vc', 'vc V2 V3', 'V0 r0 r1 V1', 'V1 r1 E2'], PLASTIK, (0, .75, .30), utuh=True, b=.002, lembut=24, nama='moncong'); lipat(dict(a=(.043, .8165, .5445), b=(0, .7935, .5575), c=(0, .782, .5625), d=(.040, .809, .5475)), ['a b c d'], HITAM, (0, .7, .4), utuh=True, b=.001, nama='celah')
    # indicators: fluted clear glass over a bright bowl with an amber bulb
    P = {k: np.array(W[k]) for k in ('I1', 'I2', 'I2b', 'I3', 'I4', 'I5')}; oi = (.05, .75, .30); n = np.array([.35, .35, .85])
    lipat({k: v - n * .010 for k, v in P.items()}, ['I1 I2 I2b I3 I5 I4'], KASAR, oi, b=.001, tebal=.004, nama='rumah_sein')
    lipat({**P, **{k + 'i': v - n * .010 for k, v in P.items()}}, [f'{a} {b} {b}i {a}i' for a, b in zip(('I1', 'I2', 'I2b', 'I3', 'I5', 'I4'), ('I2', 'I2b', 'I3', 'I5', 'I4', 'I1'))], ABUG, tuple(P['I4'] * .5 + P['I2'] * .5 + n * .05), b=.0005, tebal=.002, lapis=False, nama='rumah_sein', lembut=0)
    D_ = [garis([(0, P['I1'][j]), (.30, P['I2'][j]), (.42, P['I2b'][j]), (1, P['I3'][j])]) for j in range(3)]; L_ = [garis([(0, P['I1'][j]), (.38, P['I4'][j]), (.74, P['I5'][j]), (1, P['I3'][j])]) for j in range(3)]; T = lambda s, t, d=0: np.array([D_[j](s) * (1 - t) + L_[j](s) * t for j in range(3)]) + n * d
    q = [.05, .16, .27, .38, .49, .60, .71, .82, .93]
    for i, (a, b) in enumerate(zip(q, q[1:])): lipat(dict(a=T(a, .06, -.004), b=T(b - .012, .06, -.004), c=T(b - .012, .94, -.004), d=T(a, .94, -.004)), ['a b c d'], (.21, .205, .195, .08, .35) if i % 2 else (.15, .147, .138, .08, .4), oi, b=.0016, tebal=.003, lapis=False, nama='sein')
    c = T(.36, .5, -.0065); kulit([[c + n * h + r * (np.array([.93, 0, -.38]) * np.cos(a) + np.array([-.13, .93, -.33]) * np.sin(a)) for a in np.arange(12) * np.pi / 6] for r, h in ((.0200, -.002), (.0190, .001), (.014, .0035), (.005, .0045))], OREN, 'sein'); p = out[-1]; out.append(dict(p, V=p['V'] * [-1, 1, 1], F=p['F'][:, ::-1]))
    # what lies behind the panels, the plate over the wheel
    kotak((0, .775, .365), (.12, .14, .08), 0, HITAM, .02, 'rongga'); kotak((0, .705, .405), (.28, .11, .10), 0, HITAM, .02, 'rongga'); kotak((0, .68, .47), (.13, .10, .17), 0, HITAM, .02, 'rongga'); lipat(dict(a=(.083, .610, .572), b=(.118, .578, .480), c=(.146, .528, .377), c0=(0, .560, .372), b0=(0, .610, .480), a0=(0, .611, .580), a1=(.080, .582, .558), b1=(.113, .548, .468), c1=(.138, .505, .372)), ['a b b0 a0', 'b c c0 b0', 'a a1 b1 b', 'b b1 c1 c'], KASAR, (0, .75, .45), utuh=True, b=.002, nama='rongga')

def lampu():  # one wide lamp: sunken tray, clear strip above, two dark projector bowls and a ribbed one between them, a white light guide along the lower edge
    A = np.array([(.136, .756, .500), (.093, .731, .577), (.046, .713, .625), (0, .695, .648)]); B = np.array([(.130, .744, .505), (.082, .660, .612), (.042, .644, .619), (0, .633, .619)]); o = (0, .70, .35); si = (0, .36, .68, 1)
    s_ = lambda P, s: np.array([np.interp(s, si, P[:, j]) for j in range(3)]); T = lambda s, t, d=0: s_(A, s) * (1 - t) + s_(B, s) * t + np.array([.05, .10, .99]) * (d - .006)
    lipat({**{f'a{i}': p for i, p in enumerate(A)}, **{f'b{i}': p for i, p in enumerate(B)}, **{f'A{i}': T(s, 0, -.012) for i, s in enumerate(si)}, **{f'B{i}': T(s, 1, -.012) for i, s in enumerate(si)}}, [f'{k}{i} {k}{i+1} {k.upper()}{i+1} {k.upper()}{i}' for k in 'ab' for i in range(3)] + ['a0 b0 B0 A0'] + [f'A{i} A{i+1} B{i+1} B{i}' for i in range(3)], KILAP, (0, .60, .20), utuh=True, b=.0012, tebal=.004, lapis=False, nama='rim_lampu', lembut=0)
    S = (.10, .40, .70, .985)
    for i, (a, b) in enumerate(zip(S, S[1:])): lipat(dict(a=T(a, .06, .001), b=T(b - .01, .06, .001), c=T(b - .01, .34, -.004), d=T(a, .34 + .10 * (i == 0), -.004)), ['a b c d'], (.36, .38, .40, .08, .3) if i % 2 else (.42, .44, .47, .08, .25), o, b=.0012, tebal=.003, lapis=False, nama='lampu'); pipa([(*T(a + .01, .20, .0016), .0010), (*T(b - .02, .20, .0016), .0010)], (.62, .63, .65, .1, .2), 4, 'lampu'); p = out[-1]; out.append(dict(p, V=p['V'] * [-1, 1, 1], F=p['F'][:, ::-1]))
    for s0, s1, m, r in ((.33, .52, (.30, .31, .33, .10, .45), 1), (.54, .80, (.052, .054, .062, .06, .3), 0)):
        E = lambda s, t, d: T(s0 + (s1 - s0) * s, .42 + .44 * t, d); lipat(dict(a=E(0, .1, .002), b=E(1, 0, .002), c=E(.94, 1, .002), d=E(.10, .92, .002), e=E(.16, .22, -.006), f=E(.84, .18, -.006), g=E(.80, .82, -.006), h=E(.22, .78, -.006)), ['a b f e', 'b c g f', 'c d h g', 'd a e h', ('e f g h', m)], (.33, .34, .36, .08, .4), o, b=.0008, tebal=.003, lapis=False, nama='lampu', lembut=0)
        for i in range(3 * r): u = .26 + .18 * i; lipat(dict(a=E(u, .26, -.0035), b=E(u + .10, .26, -.0035), c=E(u + .10, .76, -.0035), d=E(u, .76, -.0035)), ['a b c d'], (.55, .56, .58, .10, .3), o, b=.001, tebal=.002, lapis=False, nama='lampu')
    lipat(dict(a=T(.84, .44, -.003), a0=T(1, .44, -.001), b0=T(1, .84, .001), b=T(.86, .84, -.001)), ['a a0 b0 b'], (.34, .35, .38, .08, .35), o, utuh=True, b=.0015, tebal=.003, lapis=False, nama='lampu')
    for x in (.012, -.012, 0): pipa([(x, .667, .6385, .0016), (x, .645, .6245, .0016)], (.60, .61, .63, .1, .2), 4, 'lampu')
    S = (.30, .36, .52, .68, .84, 1); lipat({**{f'a{i}': T(s, .885, .003) for i, s in enumerate(S)}, **{f'b{i}': T(s, .965, .002) for i, s in enumerate(S)}}, [f'a{i} a{i+1} b{i+1} b{i}' for i in range(5)], (.66, .68, .71, .14, .05), o, utuh=True, b=.0008, tebal=.003, lapis=False, nama='lampu')

# ---------- fork, front mudguard, caliper ----------
def garpu():
    Z = lambda y: .590 - (y - .247) * .50; L = lambda y, r, s: (s * .078, y, Z(y), r)
    for s in (1, -1):
        pipa([L(.72, .0128, s), L(.45, .0128, s)], KROM, 12, 'garpu'); pipa([L(.470, .0150, s), L(.467, .0205, s), L(.440, .0205, s), L(.434, .0185, s), L(.300, .0185, s), L(.220, .0180, s), L(.196, .0165, s), L(.194, .010, s)], RANGKA, 14, 'kaki_garpu')
        lempeng(bulat([(.572, .230), (.628, .222), (.650, .247), (.628, .272), (.560, .330), (.545, .300)], .012), s * .064, s * .090, RANGKA, .004, 'kaki_garpu'); putar((s * .088, *AD), (s, 0, 0), [(0, .0125), (.007, .0118), (.007, .007), (.012, .0065), (.012, 1e-9)], BAJA, 8, 'as')
    y = .640; kulit([[(q[0], y + e, Z(y) + q[1]) for q in bulat([(-.100, .022, .02), (-.100, -.022, .02), (-.04, -.040, .015), (.04, -.040, .015), (.100, -.022, .02), (.100, .022, .02)])] for e in (-.013, .013)], RANGKA, 'segitiga'); pipa([(0, .60, .425, .022), (0, .93, .265, .022)], RANGKA, 12, 'kepala'); pipa([(-.08, *AD, .007), (.08, *AD, .007)], BAJA, 8, 'as')
    # caliper behind the left leg, hose with its clamp, sensor wire
    lempeng(bulat([(.560, .262), (.520, .276), (.486, .262), (.480, .222), (.500, .196), (.545, .196), (.566, .220)], .012), .034, .088, MESIN, .005, 'kaliper'); [putar((.086, yy, zz), (1, 0, 0), [(0, r), (.006, r * .95), (.008, r * .7), (.008, 1e-9)], MESIN, 12, 'kaliper') for yy, zz, r in ((.236, .518, .019),)]; lempeng(bulat([(.560, .200), (.588, .206), (.600, .276), (.560, .310), (.540, .270)], .010), .046, .056, RANGKA, .002, 'kaliper'); baut([(.090, .210, .572), (.090, .276, .546), (.090, .207, .508), (.090, .262, .496)], .0075)
    selang([(.082, .232, .492), (.092, .280, .478), (.088, .330, .496), (.086, .365, .490), (.082, .420, .455), (.074, .52, .425), (.05, .62, .41)], .0045, KARET, 5); kotak((.080, .366, .492), (.020, .018, .022), 0, RANGKA, .003, 'braket'); baut([(.090, .372, .492)], .006); pipa([(.074, .330, .448, .002), (.074, .400, .440, .002), (.074, .415, .468, .002), (.074, .372, .488, .002)], RANGKA, 4, 'braket')
    # mudguard
    M = dict(T0=(0, .611, .600), T1=(.057, .609, .598), g0=(0, .570, .720), gr=(.040, .562, .725), t0=(0, .531, .792), t1=(.034, .528, .786), G7=(0, .500, .811), G6=(.032, .502, .791), G5=(.062, .515, .705), G4=(.089, .533, .590), GC=(.092, .575, .559), G1=(.117, .549, .465), G2=(.121, .511, .481), G3=(.115, .503, .512))
    lipat(M, ['T0 T1 gr g0', 'g0 gr t1 t0', 't0 t1 G6 G7', 'T1 GC G4 G5 gr', 'gr G5 G6 t1', 'GC G1 G2 G3 G4'], CAT, (0, .30, .60), b=.003, tebal=.004, utuh=True, nama='spatbor', lembut=30)
    sabuk(AD, 86, 176, 11, garis([(86, .272), (150, .272), (176, .285)]), garis([(86, .060), (130, .066), (176, .052)]), garis([(86, .05), (150, .03), (176, .02)]), KASAR, 'spatbor_belakang_roda')

# ---------- cover of the handlebar ----------
H = dict(c1=(.200, 1.042, .249), c2=(.196, 1.018, .253), c3=(.151, 1.013, .328), c4=(.130, .964, .331), c5=(.125, .947, .316), c6=(.194, .946, .251), v1=(.112, 1.054, .271), v2=(.043, 1.020, .372), v3=(0, .978, .401), n0=(0, .957, .407), k1=(.118, 1.017, .362), b2=(.078, .940, .327))
def kepala():
    o = (0, .98, .22)
    C = dict(H, k0=(.034, .985, .392), d1=(.191, .935, .243), d2=(.120, .934, .306), e1=(.203, 1.036, .232), e2=(.198, .948, .232), p0=(0, .930, .350), p1=(.048, .930, .326), q0=(0, .870, .336), q1=(.046, .870, .312))
    lipat(C, ['v1 c1 c2 c3 k1', 'v1 k1 v2', 'v2 k1 k0 v3', 'v3 k0 n0', 'k1 c3 c4', 'k1 c4 b2 k0', 'k0 b2 n0', 'c4 c5 b2', 'c5 c6 d1 d2', 'c5 d2 b2', 'c1 e1 e2 c6 c2', 'n0 b2 p1 p0', 'p0 p1 q1 q0'], CAT, o, utuh=True, b=.0028, nama='tutup_stang', lembut=32)
    kotak((0, .985, .285), (.36, .050, .060), 0, HITAM, .01, 'rongga'); lipat(dict(a=(.194, 1.032, .240), b=(.190, 1.012, .213), c=(.187, .975, .206), d=(.180, .947, .216), e=(.188, .948, .250), f=(.191, 1.016, .252)), ['a b c d e f'], KASAR, (0, .99, .235), b=.001, nama='rongga')
    lipat(dict(v0=(0, 1.080, .281), v4=(.079, 1.059, .280), v1=(.111, 1.0555, .273), v2=(.0425, 1.0225, .374), v3=(0, .980, .403), a0=(0, 1.076, .262), a1=(.080, 1.053, .262)), ['v0 v4 v2 v3', 'v4 v1 v2', 'v0 a0 a1 v4', 'v4 a1 v1'], PLASTIK, (0, 1.0, .25), utuh=True, b=.002, nama='topeng_stang', lembut=20)
    # towards the rider: black shell with a deep V that carries the instrument
    R = dict(v1=(.111, 1.053, .268), c1=(.199, 1.041, .247), e1=(.199, 1.035, .231), g1=(.196, 1.014, .212), g2=(.192, .975, .204), m2=(.078, 1.050, .252), m1=(.084, 1.012, .213), m3=(.036, .986, .177), m4=(.014, .944, .169), m0=(0, .944, .1685), rA=(.176, .943, .214), rB=(.080, .930, .250), h=(.066, .960, .190), nb=(.050, .868, .218), q0=(0, .866, .206), d1=(.188, .934, .240), d2=(.120, .932, .304), p1=(.047, .928, .323), q1=(.045, .869, .310), mt=(0, 1.050, .252), a0=(0, 1.0755, .263), a1=(.080, 1.0525, .263))
    lipat(R, ['m2 a1 a0 mt', 'v1 a1 m2', ('m2 mt m0 m4 m3 m1', KASAR), 'v1 c1 e1 g1 m1 m2', 'm1 g1 g2 h', 'g2 rA rB h', 'm1 h m3', 'm3 h nb m4', 'm4 nb q0 m0', 'h rB nb', 'rA d1 d2 rB', 'rB d2 p1', 'rB p1 q1 nb'], PLASTIK, o, utuh=True, b=.003, nama='tutup_stang_belakang', lembut=34)
    for s in (1, -1):
        g = np.array([.12, .05, -1.]) * [s, 1, 1]
        for x, y, z, w, h in (((.150, 1.022, .2220, .020, .017), (.150, .992, .2060, .022, .015), (.140, .955, .2125, .024, .012)) if s > 0 else ((-.150, .960, .2110, .020, .014),)): kotak((x, y, z), (w, h, .010), 16, HITAM, .001, 'sakelar'); kotak((x, y, z - .0025), (w * .8, h * .74, .010), 20, (.045, .045, .047, .42, 0) if s > 0 else (.05, .05, .052, .4, 0), .002, 'sakelar')

O_, NJ = np.array([0, 1.018, .2195]), np.array([0, .61, -.792])  # middle of the instrument, its normal
def jam():  # round dial, a small window over its right upper part, three tell-tales in an arc
    n = NJ; o = O_; u, v = np.array([-1., 0, 0]), np.array([0, .792, .61]); T = lambda a, b, h=0: o + u * a + v * b + n * h; Q = lambda k, h: [T(a * k, b * k, h) for a, b in ((-.080, .006), (-.076, .046), (-.040, .066), (.040, .066), (.076, .046), (.080, .006), (.036, -.042), (.012, -.078), (-.012, -.078), (-.036, -.042))]
    kulit([Q(.9, -.05), Q(1.0, -.012), Q(1.0, .0060), Q(.95, .0085), Q(.88, .0040)], KILAP, 'jam'); c = (-.012, .008); B = [T(c[0] + .047 * np.cos(a), c[1] + .047 * np.sin(a), 0) for a in np.arange(32) * np.pi / 16]
    kulit([[p + n * h + (p - T(*c)) * k for p in B] for k, h in ((.06, .003), (.05, .0088), (.0, .0088), (-.03, .0052))], (.020, .020, .021, .30, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c_ = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c_ < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, h: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); PUT, BIRU, RED = (.74, .76, .76, .5, 0), (.05, .07, .40, .5, 0), (.55, .06, .03, .5, 0)
    pol = lambda r, a: (c[0] + r * np.cos(np.radians(a)), c[1] + r * np.sin(np.radians(a))); gores([pol(.0455, 15 * i) for i in range(24)], [[0, i, i + 1] for i in range(1, 23)], (.010, .011, .013, .45, 0), .0056)
    sd = lambda i: 268 - 15 * i  # scale from below clockwise over the left to the upper right
    gores([p for i in range(1, 15) for p in (pol(.0405, sd(i)), pol(.0440, sd(i)), pol(.0440, sd(i + 1)), pol(.0405, sd(i + 1)))], kisi(14), BIRU, .0060); gores([p for i in range(15) for w, r in [(1.6, .034) if i % 2 == 0 else (.9, .038)] for p in (pol(r, sd(i) + w * .6), pol(.0445, sd(i) + w), pol(.0445, sd(i) - w), pol(r, sd(i) - w * .6))], kisi(15), PUT, .0064)
    def angka(x, y, w, h, s, t): B_ = dict(a=(0, h - t, w, h), d=(0, 0, w, t), g=(0, h / 2 - t / 2, w, h / 2 + t / 2), f=(0, h / 2, t, h), b=(w - t, h / 2, w, h), e=(0, 0, t, h / 2), c=(w - t, 0, w, h / 2)); return [(x + p, y + q, x + r, y + z) for k in s for p, q, r, z in [B_[k]]]
    D = {'0': 'abcdef', '2': 'abged', '4': 'fgbc', '6': 'afgedc', '8': 'abcdefg', '1': 'bc'}
    for i, t in ((0, '0'), (2, '20'), (4, '40'), (6, '60'), (8, '80'), (10, '100')): x, y = pol(.0285, sd(i)); [seg(angka(x - .0021 * len(t) + .0042 * j, y - .003, .0034, .0060, D[k], .0008), PUT, .0064) for j, k in enumerate(t)]
    a = pol(.040, 268 - 3); w = .0010; gores([(c[0] - w, c[1]), (c[0] + w, c[1]), (a[0] + .0005, a[1]), (a[0] - .0005, a[1])], [[0, 1, 2], [0, 2, 3]], (.75, .10, .03, .5, 0), .0072)
    K = [(-.004, -.006), (.004, -.014), (.030, -.008), (.052, .010), (.048, .034), (.030, .034), (-.006, .012)]; K_ = lambda k, h: [T(.024 + (a - .024) * k, .012 + (b - .012) * k, h) for a, b in K]; kulit([K_(1, .005), K_(1, .010), K_(.86, .0125), K_(.80, .0118)], KILAP, 'jam')
    LCD = [(.012, -.001), (.040, .007), (.042, .024), (.016, .014)]; gores(LCD, [[0, 1, 2], [0, 2, 3]], (.10, .20, .34, .4, 0), .0126); L_ = lambda s, t: tuple(np.array(LCD[0]) * (1 - s) * (1 - t) + np.array(LCD[1]) * s * (1 - t) + np.array(LCD[2]) * s * t + np.array(LCD[3]) * (1 - s) * t); gores([L_(*p) for i in range(5) for p in ((.10 + .15 * i, .42), (.20 + .15 * i, .42), (.20 + .15 * i, .84), (.10 + .15 * i, .84))] + [L_(*p) for i in range(4) for p in ((.12 + .16 * i, .12), (.24 + .16 * i, .12), (.24 + .16 * i, .28), (.12 + .16 * i, .28))], kisi(9), (.012, .022, .045, .5, 0), .0131)
    for a, m in ((150, (.05, .12, .5, .4, 0)), (118, (.03, .42, .10, .4, 0)), (80, (.50, .24, .02, .4, 0))): gores([pol(.051, a + 12), pol(.058, a + 11), pol(.058, a - 11), pol(.051, a - 12)], [[0, 1, 2], [0, 2, 3]], tuple(np.array(m[:3]) * .5) + m[3:], .0098)

def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int)
    G2 = lambda P: (lambda a: np.column_stack([np.sign(P[:, 0]) * (.190 + (a - .165) * .665), P[:, 1] - .045 - (a - .165) * .15, P[:, 2] + .008 + (a - .165) * .31]))(np.abs(P[:, 0]))
    for i, k in enumerate(d['k0']):
        if int(k) not in (105, 111, 58, 59, 150, 152): continue
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u].copy(); s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); out.append(dict(name='kemudi', V=G2(P), F=f.reshape(-1, 3), mat=ALU if int(k) in (105, 111) else RANGKA, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        A, B = np.array([s * .196, .9965, .2495]), np.array([s * .327, .9745, .2165]); f = lambda t, r: (*(A + (B - A) * t), r); pipa([(s * .06, .985, .262, .011), f(-.1, .011), f(.9, .011)], RANGKA, 10, 'stang')
        pipa([f(0, .0225), f(.10, .0225), f(.105, .0175), f(.13, .0158), f(.50, .0150), f(.86, .0158), f(.862, .0200), f(.93, .0200), f(.95, .0170), f(1.0, .0168), f(1.02, .0135)], KARET, 14, 'gagang'); [pipa([f(t, .0166), f(t + .018, .0170), f(t + .036, .0166)], KARET, 14, 'gagang') for t in np.linspace(.17, .80, 9)]
        # lever holder and the rubber boot (left), brake pump with its cup (right)
        if s > 0: pipa([(.140, .990, .315, .018), (.185, .985, .318, .020), (.215, .982, .315, .017), (.232, .978, .314, .012)], KARET, 10, 'kemudi')
        else: kotak((-.158, .984, .308), (.050, .038, .030), 0, MESIN, .005, 'kemudi'); kotak((-.150, 1.030, .300), (.044, .030, .030), 8, KASAR, .005, 'kemudi'); kotak((-.150, 1.047, .301), (.048, .007, .034), 8, PLASTIK, .002, 'kemudi'); lempeng(bulat([(.295, .985), (.330, .985), (.330, .955), (.300, .955)], .004), -.150, -.176, ALU, .002, 'kemudi')
        c = np.array([s * .327, .955, .3165]); kulit([[c + .0112 * np.array([np.cos(b) * s, np.sin(b) * np.cos(a), np.sin(b) * np.sin(a)]) for a in np.arange(10) * np.pi / 5] for b in np.radians([20, 55, 90, 125, 160])], ALU, 'kemudi')
        # mirrors: rubber foot, stem with one bend, six-cornered head with a fold across its back
        pipa([(s * .182, 1.030, .297, .0125), (s * .184, 1.062, .294, .0105), (s * .184, 1.064, .294, .0080)], KARET, 12, 'spion'); selang([(s * .184, 1.060, .294), (s * .1875, 1.085, .290), (s * .194, 1.103, .287), (s * .212, 1.116, .282), (s * .262, 1.146, .272)], .0052, RANGKA, 8, 3)
        c = np.array([s * .313, 1.172, .272]); m = np.array([-s * .16, .02, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); Bt = bulat([(.077, .032, .010), (.054, .048, .010), (-.016, .044, .016), (-.069, -.010, .012), (-.054, -.032, .010), (-.014, -.047, .012), (.058, -.006, .014)], .010, 3); O = lambda k, dn, gx=0, gy=0: [c + e * (a * k + gx) + v * (b * k + gy) + m * dn for a, b in Bt]
        kulit([O(.28, -.034, -.016, -.006), O(.64, -.029, -.010, -.003), O(.92, -.014), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.925, -.001), O(.92, .0042)], (.5, .55, .6, .05, 1), 'cermin'); pipa([(*(c + e * a + v * b + m * h), .0014) for a, b, h in ((-.050, -.022, -.020), (.002, .004, -.0325), (.068, .026, -.014))], HITAM, 4, 'spion')
        selang([(s * .165, .972, .305), (s * .160, .945, .300), (s * .125, .928, .310), (s * .07, .915, .335), (s * .04, .88, .36)], .0055, KARET, 6); selang([(s * .150, .965, .295), (s * .135, .938, .290), (s * .09, .922, .318), (s * .04, .90, .35)], .0042, KARET, 5)

# ---------- inside of the leg shield ----------
def perisai():
    o = (0, .72, .55)
    P = dict(c0=(0, .905, .330), E2=(.096, .900, .336), E1=(.1595, .903, .295), d4=(.070, .889, .292), d3=(.026, .852, .222), d0=(0, .851, .212), SB=(.171, .788, .392), NO=(.148, .690, .497), N1=(.181, .679, .348), k1=(.053, .838, .298), k2=(.124, .842, .322), k3=(.131, .776, .309), k4=(.063, .780, .283), e0=(0, .744, .262), e1=(.059, .736, .254), e2=(.130, .744, .280), e3=(.158, .719, .320), b0=(0, .655, .281), b1=(.044, .655, .281), b2=(.118, .655, .306), dc=(0, .800, .238))
    lipat(P, ['c0 E2 d4 d3 d0', 'E2 E1 d4', 'd0 d3 k1 k4 e1 e0', 'd3 d4 k2 k1', 'k1 k2 k3 k4', 'k4 k3 e2 e1', 'd4 E1 SB k2', 'k2 SB NO N1 e3 k3', 'k3 e3 e2', 'e0 e1 b1 b0', 'e1 e2 b2 b1', 'e2 e3 b2'], PLASTIK, o, utuh=True, b=.003, nama='perisai')
    # tunnel with its smooth lid, the hollows beside it, the wall that leans in from the rim
    T = dict(b0=(0, .654, .282), b1=(.043, .654, .282), t1=(.043, .628, .296), t2=(.066, .537, .287), t3=(.090, .330, .308), t10=(0, .628, .296), t20=(0, .537, .285), t30=(0, .330, .306), b2=(.117, .654, .307), d8=(.074, .600, .331), w2=(.112, .328, .352), e3=(.157, .718, .321), N1=(.180, .678, .347), ST=(.1815, .598, .275), r1=(.178, .588, .259), r2=(.157, .327, .328), S3=(.188, .546, .303), TP=(.139, .381, .350), k=(.128, .620, .300), r3=(.150, .285, .345), w3=(.108, .285, .350), t4=(.094, .285, .276), t40=(0, .285, .274))
    lipat(T, ['b0 b1 t1 t10', 't10 t1 t2 t20', 't20 t2 t3 t30', 'b1 b2 d8 t1', 't1 d8 w2 t3 t2', 'e3 N1 ST k b2', 'ST r1 k', 'b2 k d8', 'k r1 r2 w2 d8', 'ST S3 r1', 'S3 TP r2 r1', 'r2 TP r3', 'r2 r3 w3 w2', 't3 w2 w3 t4', 't30 t3 t4 t40'], PLASTIK, (0, .45, .60), utuh=True, b=.0035, nama='terowongan')
    lipat(dict(a=(.0375, .618, .2925), a0=(0, .618, .2915), b=(.056, .539, .2830), b0=(0, .539, .2810), c=(.074, .352, .3000), c0=(0, .352, .2990)), ['a a0 b0 b', 'b b0 c0 c'], KASAR, (0, .45, .50), utuh=True, b=.002, tebal=.003, nama='terowongan')
    # wall behind the wheel
    lipat(dict(a=(.150, .528, .374), b=(.152, .508, .361), c=(.139, .381, .3535), d=(.092, .176, .356), a0=(0, .550, .374), b0=(0, .505, .362), c0=(0, .380, .360), d0=(0, .176, .360)), ['a b b0 a0', 'b c c0 b0', 'c d d0 c0'], KASAR, (0, .42, .10), utuh=True, nama='dinding')
    # key panel on the right, lid of the right pocket, open left pocket, hook
    K4 = [np.array(P[k]) * [-1, 1, 1] for k in ('k1', 'k2', 'k3', 'k4')]; c = sum(K4) / 4; u = K4[1] + K4[2] - K4[0] - K4[3]; u /= np.linalg.norm(u); n = np.cross(u, K4[0] - K4[3]); n *= -np.sign(n[2]) / np.linalg.norm(n); v = np.cross(n, u); v *= np.sign(v[1]); Tk = lambda a, b, h: c + u * a + v * b + n * h
    B = bulat([(-.030, .018), (-.012, .027), (.030, .027), (.036, -.016), (.030, -.027), (-.014, -.027), (-.026, -.014)], .008, 2); kulit([[Tk(a * k, b * k, h) for a, b in B] for k, h in ((1.03, -.006), (1.0, .0035), (.95, .0045), (.90, .002))], KASAR, 'kunci'); kulit([[Tk(a * .87, b * .87, h) for a, b in B] for h in (-.002, .0024)], (.030, .030, .032, .30, 0), 'kunci')
    putar(Tk(-.010, .004, .002), n, [(0, .0100), (.005, .0095), (.0055, .0075), (.003, .007), (.003, 1e-9)], BAJA, 18, 'kunci'); kotak(Tk(-.010, .004, .006), (.0022, .010, .003), 0, HITAM, .0003, 'kunci'); putar(Tk(-.012, -.013, .002), n, [(0, .0060), (.003, .0055), (.003, 1e-9)], ALU, 12, 'kunci'); kotak(Tk(.017, .000, .004), (.017, .034, .010), 6, KASAR, .003, 'kunci'); kotak(Tk(.017, .008, .008), (.014, .012, .008), 14, (.045, .045, .047, .4, 0), .002, 'kunci')
    q = lambda s, t: np.array(P['e1']) * (1 - s) * (1 - t) + np.array(P['e2']) * s * (1 - t) + np.array(P['b2']) * s * t + np.array(P['b1']) * (1 - s) * t + np.array([0, 0, -.0025]); L = {k: v_ for k, v_ in dict(a=q(.06, .05), b=q(.96, .05), c=q(.93, .90), d=q(.16, .90)).items()}; lipat(L, ['a b c d'], PLASTIK, (.05, .70, .50), sisi=(-1,), b=.0025, tebal=.004, lapis=False, nama='laci')
    lipat(dict(a=(.064, .7405, .2590), b=(.122, .7470, .2830), c=(.116, .7690, .3140), d=(.066, .7620, .2820)), ['a b c d'], HITAM, (.09, .60, .30), sisi=(1,), b=.002, tebal=.002, lapis=False, nama='laci')
    kotak((0, .742, .252), (.046, .044, .022), -10, KASAR, .005, 'gantungan_tas'); kulit([[(x * w, y, z + dz) for x, dz in ((-1, 0), (-.6, -.004), (.6, -.004), (1, 0), (.6, .004), (-.6, .004))] for y, z, w in ((.730, .254, .011), (.732, .240, .012), (.744, .231, .014), (.766, .226, .015), (.780, .226, .012))], PLASTIK, 'gantungan_tas')
    baut([(s * .1535, .886, .2975) for s in ()], .006); [putar((s * x, y, z), (s * .55, .1, -.8), [(-.002, .0066), (.0015, .0062), (.0015, .0040), (-.001, .0036), (-.001, 1e-9)], HITAM, 10, 'baut') for s in (1, -1) for x, y, z in ((.1500, .885, .2985), (.1690, .789, .3890), (.1770, .5955, .2690))]
    kotak((0, .50, .335), (.10, .34, .03), 0, HITAM, .01, 'rongga')

# ---------- flat foot board, belly ----------
def papan():
    F = dict(f1=(.202, .353, -.209), f2=(.204, .354, -.120), f3=(.178, .333, -.077), f4=(.176, .293, .071), f5=(.179, .262, .285), f6=(.160, .300, .334), i2=(.176, .349, -.118), i3=(.146, .329, -.050), i4=(.146, .295, .080), i5=(.140, .268, .262), c3=(0, .337, .010), c4=(0, .308, .110), c5=(0, .280, .262), c6=(0, .290, .285), i6=(.096, .290, .290), r3=(.150, .287, .344), i1=(.150, .352, -.205))
    lipat(F, ['f1 f2 i2 i1', 'f2 f3 i3 i2', 'f3 f4 i4 i3', 'f4 f5 i5 i4', ('i3 i4 c4 c3', LANTAI), ('i4 i5 c5 c4', LANTAI), 'i5 i6 c6 c5', 'f5 f6 i6 i5', 'f6 r3 i6'], PLASTIK, (0, .10, .05), utuh=True, b=.003, nama='papan')
    for s in (1, -1):
        for i in range(7): a = .018 + .0185 * i; z0, z1 = .245, .088 - .010 * i; y = lambda z: np.interp(z, [-.05, .08, .262], [.331, .2965 + .0125 * (1 - a / .146), .2685 + .0125 * (1 - a / .146)]); lipat(dict(a=(a, y(z0) + .001, z0), b=(a + .006, y(z0) + .001, z0), c=(a + .006, y(z1) + .001, z1), d=(a, y(z1) + .001, z1)), ['a b c d'], KARET, (a, .1, .1), b=.001, tebal=.003, sisi=(s,), lapis=False, nama='karet_kaki')
    B = dict(f1=(.203, .352, -.210), f2=(.206, .353, -.120), f3=(.180, .332, -.077), f4=(.178, .292, .071), f5=(.181, .261, .286), f6=(.166, .306, .337), k1=(.196, .300, -.178), k2=(.192, .243, .120), k3=(.184, .222, .278), f7=(.127, .163, -.094), f8=(.108, .167, .295), f9=(.093, .176, .354), TP=(.142, .378, .354), g1=(.148, .345, -.200), g7=(.095, .165, -.085), z7=(0, .160, -.080), z8=(0, .165, .295), z9=(0, .176, .358))
    lipat(B, ['f1 f2 f3 k1', 'f3 f4 k2 k1', 'f4 f5 k3 k2', 'k1 k2 f7', 'k2 k3 f8 f7', 'f5 f6 k3', 'f6 TP f9 k3', 'k3 f9 f8', 'f1 k1 f7 g7 g1', ('f7 f8 z8 z7 g7', KASAR), ('f8 f9 z9 z8', KASAR)], PLASTIK, (0, .27, .08), utuh=True, b=.0035, nama='panggul', lembut=26)
    [putar((s * .1862, .250, .237), (s, 0, 0), [(-.004, .0115), (.001, .0110), (.001, .0070), (-.002, .0066), (-.002, 1e-9)], HITAM, 14, 'baut') for s in (1, -1)]; [pipa([(s * .1822, .259, .286, .0011), (s * .1848, .222, .2775, .0011), (s * .1090, .1675, .298, .0011)], HITAM, 4, 'celah') for s in (1, -1)]
    kotak((0, .25, .10), (.20, .10, .34), 0, HITAM, .02, 'rongga')

# ---------- black box under the seat, painted blades ----------
def kotak_jok():
    U = dict(a0=(0, .578, .020), a1=(.030, .577, .018), a2=(.059, .577, -.004), a3=(.110, .578, -.140), b0=(0, .480, -.016), b1=(.032, .480, -.019), c0=(0, .333, .030), c1=(.032, .333, .028), u3=(.100, .507, -.079), u4=(.136, .422, -.053), u5=(.116, .329, -.008), w8=(.139, .424, -.075), w9=(.163, .526, -.225), w10=(.176, .566, -.255), TB=(.128, .364, -.033), k=(.146, .505, -.150))
    lipat(U, ['a0 a1 b1 b0', 'b0 b1 c1 c0', 'a1 a2 u3 b1', 'b1 u3 u4 u5 c1', 'a2 a3 u3', 'a3 w10 w9 k u3', 'u3 k w8 u4', 'k w9 w8', 'u4 w8 TB u5'], PLASTIK, (0, .45, -.25), utuh=True, b=.003, nama='kotak_jok', lembut=24)
    S = dict(TB=(.127, .362, -.032), wl=(.186, .447, -.212), w6=(.175, .516, -.365), p1=(.176, .495, -.345), u8=(.208, .372, -.208), u8b=(.209, .384, -.135), u5=(.117, .330, -.008), q=(.190, .352, -.122), q1=(.188, .345, -.205), wm=(.158, .405, -.122))
    lipat(S, ['TB wm u8b u5', 'wm wl u8b', 'wl w6 p1 u8 u8b', 'u8b u8 q1 q', 'u5 u8b q'], PLASTIK, (0, .45, -.15), b=.003, nama='penutup_bawah', lembut=24)
    kotak((0, .46, -.19), (.16, .20, .18), 0, HITAM, .02, 'rongga'); kotak((0, .605, -.36), (.18, .07, .26), 0, HITAM, .02, 'rongga')

def badan():
    B = dict(w1=(.090, .776, -.710), w2=(.129, .716, -.639), w3=(.143, .695, -.607), w4=(.158, .622, -.480), w5=(.170, .576, -.425), w6=(.177, .518, -.363), wl=(.188, .449, -.210), TB=(.129, .364, -.032), w8=(.140, .424, -.074), w9=(.165, .526, -.224), w10=(.178, .567, -.254), w11=(.156, .580, -.196), w12=(.113, .578, -.109), w13=(.109, .571, -.097), TA=(.081, .586, -.027), w14=(.084, .615, -.110), w15=(.118, .623, -.180), w16=(.127, .690, -.334), w17=(.121, .700, -.339), w18=(.124, .740, -.522), g2=(.168, .700, -.500), g3=(.182, .628, -.395), w20=(.164, .605, -.262), wc=(.185, .562, -.332))
    lipat(B, ['w1 w18 g2 w2', 'w2 g2 w4 w3', 'w18 w17 g2', 'w17 w16 w20 g3 g2', 'g2 g3 w5 w4', 'g3 w20 wc', 'g3 wc w5', 'w16 w15 w11 w20', 'w15 w14 TA w13 w12 w11', 'w20 w11 w10', 'w20 w10 wc', ('w5 wc w6', AKSEN), ('wc w10 w9 w6', AKSEN), ('w9 w8 wl w6', AKSEN), ('w8 TB wl', AKSEN)], CAT, (0, .55, -.35), b=.0028, nama='badan', lembut=30)
    lipat(dict(a=(.110, .708, -.345), b=(.118, .690, -.338), c=(.112, .625, -.184), d=(.080, .616, -.112), e=(.060, .590, -.010), f=(.060, .640, -.05), g=(.100, .690, -.25)), ['a b c g', 'c d f g', 'd e f'], KASAR, (0, .55, -.25), b=.002, nama='alas_jok')

# ---------- lamp, tail, grab rail, flap of the plate ----------
def buntut():
    L = dict(l0=(0, .797, -.826), l1=(.027, .795, -.816), l4=(.076, .727, -.746), l5=(.040, .720, -.769), l6=(0, .733, -.776), w1=(.088, .777, -.711), w2=(.127, .717, -.641), k=(.062, .748, -.766), m=(.018, .760, -.800), m0=(0, .762, -.802)); q = {k: np.array(v) for k, v in L.items()}
    lipat(L, [('l1 k m l0', MERAH), ('l0 m m0', MERAH), ('k l4 l5 m', MERAH), ('m l5 l6 m0', (.30, .006, .005, .12, 0))], MERAH, (0, .77, -.55), utuh=True, b=.0018, tebal=.004, nama='lampu_belakang', belakang=HITAM, lembut=0)
    lipat({k: q[k] for k in ('l1', 'w1', 'w2', 'l4', 'k')}, ['l1 w1 w2 l4 k'], GELAS, (0, .77, -.55), b=.0018, tebal=.004, nama='sein_belakang', belakang=HITAM)
    e = lambda a, b, t: q[a] * (1 - t) + q[b] * t; nn = np.array([.55, .30, -.78]); nn /= np.linalg.norm(nn)
    for i in range(5): t0, t1 = .10 + .16 * i, .20 + .16 * i; lipat(dict(a=e('l1', 'l4', t0) * .94 + e('w1', 'w2', t0) * .06 + nn * .0024, b=e('l1', 'l4', t0) * .08 + e('w1', 'w2', t0) * .92 + nn * .0024, c=e('l1', 'l4', t1) * .08 + e('w1', 'w2', t1) * .92 + nn * .0024, d=e('l1', 'l4', t1) * .94 + e('w1', 'w2', t1) * .06 + nn * .0024), ['a b c d'], (.40, .40, .41, .08, .2), (0, .77, -.55), b=.0014, tebal=.002, lapis=False, nama='sein_belakang')
    c = e('l1', 'l4', .72) * .42 + e('w1', 'w2', .72) * .58 + nn * .002; a_, b_ = q['w2'] - q['l4'], np.cross(nn, q['w2'] - q['l4']); a_, b_ = a_ / np.linalg.norm(a_), b_ / np.linalg.norm(b_); kulit([[c + nn * h + r * (a_ * np.cos(t) + b_ * np.sin(t)) for t in np.arange(12) * np.pi / 6] for r, h in ((.0120, -.004), (.0115, .001), (.007, .0025), (.003, .003))], OREN, 'sein_belakang'); p = out[-1]; out.append(dict(p, V=p['V'] * [-1, 1, 1], F=p['F'][:, ::-1]))
    for x in (0, .017): pipa([(x, .789 - x * .1, -.8215 + x * .25, .0022), (x * 1.5, .742, -.788 + x * .3, .0022)], (.85, .07, .05, .12, 0), 5, 'lampu_belakang'); x and pipa([(-x, .789 - x * .1, -.8215 + x * .25, .0022), (-x * 1.5, .742, -.788 + x * .3, .0022)], (.85, .07, .05, .12, 0), 5, 'lampu_belakang')
    # black lid above the lamp, tail below the blades, trunk of the plate carrier
    lipat(dict(t0=(0, .808, -.812), t1=(.026, .806, -.803), t2=(.086, .788, -.706), l0=(0, .799, -.827), l1=(.028, .797, -.817), w1=(.091, .779, -.711), s0=(0, .812, -.690), s1=(.070, .802, -.680), w=(.118, .748, -.560), s2=(.095, .775, -.560)), ['t0 t1 l1 l0', 't1 t2 w1 l1', 't0 s0 s1 t2 t1', 't2 s1 s2 w w1'], PLASTIK, (0, .70, -.60), utuh=True, b=.002, nama='tutup_lampu')
    D = dict(l6=(0, .731, -.775), l5=(.040, .718, -.768), l4=(.076, .725, -.745), w2=(.127, .715, -.639), w3=(.141, .694, -.606), w4=(.156, .621, -.479), w5=(.168, .575, -.424), w6=(.175, .517, -.363), r1=(.074, .634, -.690), r0=(0, .640, -.705), n=(.040, .690, -.752), n0=(0, .690, -.758), r2=(.148, .588, -.545), r3=(.158, .553, -.410), rm=(.092, .622, -.612), v=(.108, .690, -.660), x3=(.110, .560, -.400), x2=(.105, .600, -.540))
    lipat(D, ['l6 l5 n n0', 'l5 l4 r1 n', 'n r1 r0 n0', 'l4 w2 v', 'l4 v rm r1', 'w2 w3 v', 'v w3 w4 r2 rm', 'w4 w5 r3 r2', 'w5 w6 r3', 'r2 r3 x3 x2', 'rm r2 x2'], PLASTIK, (0, .72, -.50), utuh=True, b=.003, nama='buntut', lembut=22)
    lipat(dict(h2=(0, .672, -.841), h2a=(.030, .668, -.832), h3=(.048, .686, -.738), h30=(0, .690, -.742), h0=(0, .640, -.877), h0a=(.026, .638, -.866), h1=(.043, .628, -.766), h10=(0, .632, -.770)), ['h30 h3 h2a h2', 'h2 h2a h0a h0', 'h3 h1 h0a h2a', 'h0 h0a h1 h10'], PLASTIK, (0, .655, -.78), utuh=True, b=.0025, nama='lampu_pelat')
    P = dict(c0=(0, .640, -.752), c1=(.046, .640, -.748), g0=(.092, .640, -.680), g1=(.110, .606, -.722), m0=(0, .560, -.866), m1=(.050, .560, -.856), g2=(.074, .500, -.842), q0=(0, .344, -1.000), q1=(.040, .352, -.976), s0=(.080, .620, -.640), s1=(.100, .590, -.690), s2=(.066, .490, -.812), s3=(.036, .345, -.958), k=(.098, .640, -.600))
    lipat(P, ['c0 c1 m1 m0', 'c1 g0 g1 m1', 'g1 g2 m1', 'm0 m1 g2 q1 q0', 'g1 s1 s2 g2', 'g2 s2 s3 q1', 'g0 k s0 s1 g1'], PLASTIK, (0, .50, -.72), utuh=True, b=.003, tebal=.004, nama='spatbor_belakang', lembut=20)
    kotak((0, .597, -.829), (.056, .038, .010), 40, KASAR, .003, 'mata_kucing'); kotak((0, .598, -.8345), (.048, .030, .008), 40, MERAH, .002, 'mata_kucing'); kotak((0, .515, -.905), (.120, .050, .010), 33, KASAR, .003, 'dudukan_pelat')
    # grab rail
    R = dict(n0=(0, .862, -.742), n1=(.040, .852, -.728), n2=(.090, .806, -.625), n3=(.106, .770, -.530), g0=(0, .866, -.788), g1=(.044, .852, -.771), g2=(.132, .786, -.655), g3=(.141, .757, -.560), tp=(.128, .738, -.512), b0=(0, .840, -.782), b1=(.042, .828, -.764), b2=(.123, .768, -.650), b3=(.134, .745, -.560), i0=(0, .836, -.748), i1=(.036, .826, -.734), i2=(.092, .782, -.630), i3=(.108, .758, -.540))
    lipat(R, ['n0 n1 g1 g0', 'n1 n2 g2 g1', 'n2 n3 g3 g2', 'n3 tp g3', 'g0 g1 b1 b0', 'g1 g2 b2 b1', 'g2 g3 b3 b2', 'g3 tp b3', 'b0 b1 i1 i0', 'b1 b2 i2 i1', 'b2 b3 i3 i2', 'b3 tp i3', 'i0 i1 n1 n0', 'i1 i2 n2 n1', 'i2 i3 n3 n2', 'i3 tp n3'], PLASTIK, (0, .80, -.62), utuh=True, b=.003, tebal=.003, lapis=False, nama='pegangan', lembut=26)
    kotak((0, .73, -.62), (.17, .10, .24), 0, HITAM, .02, 'rongga'); kotak((0, .67, -.52), (.20, .10, .20), 0, HITAM, .02, 'rongga')

# ---------- seat ----------
def jok():
    at = garis([(-.705, .806), (-.697, .816), (-.680, .8205), (-.649, .823), (-.577, .813), (-.481, .799), (-.421, .791), (-.391, .784), (-.331, .768), (-.271, .7565), (-.211, .750), (-.139, .747), (-.075, .747), (-.043, .742), (-.028, .732), (-.010, .708), (.008, .679), (.025, .649), (.036, .620), (.040, .603)]); bw = garis([(-.705, .800), (-.66, .795), (-.607, .772), (-.524, .745), (-.352, .703), (-.234, .649), (-.175, .627), (-.116, .620), (-.018, .601), (.040, .597)]); lb = garis([(-.705, .040), (-.697, .054), (-.66, .078), (-.60, .098), (-.52, .118), (-.35, .124), (-.25, .127), (-.17, .121), (-.10, .108), (-.03, .087), (.012, .072), (.036, .058), (.040, .050)])
    zz = [-.705, -.697, -.680, -.65, -.61, -.56, -.51, -.46, -.42, -.39, -.36, -.33, -.29, -.25, -.20, -.15, -.10, -.06, -.043, -.028, -.012, .006, .022, .033, .040]; R = []
    prof = lambda z: (lambda t, b, w, h, d: [(0, t - d), (w * .32, t - d * .6), (w * .60, t - .001), (w * .78, t - .006 - .05 * h), (w * .90, t - .26 * h), (w * .97, t - .60 * h), (w, b + .012), (w * .985, b), (w * .5, b - .004)])(at(z), bw(z), lb(z), max(at(z) - bw(z), .004), float(np.interp(z, [-.68, -.44, -.30, -.10, 0], [.001, .003, .005, .003, .001])))
    for z in zz: k = prof(z); R.append([(x, max(y, bw(z) - .004), z) for x, y in k] + [(-x, max(y, bw(z) - .004), z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok'); ts = lambda z, q: (float(np.interp(q, range(9), [p[0] for p in prof(z)])), float(np.interp(q, range(9), [p[1] for p in prof(z)])))
    Q = [(x + .0006, y + .0006, z, .0015) for z, (x, y) in [(z, prof(z)[k]) for k, z in ((0, -.030), (1, -.030), (2, -.030), (3, -.027), (4, -.020), (5, -.006), (6, .008))]]; pipa([(-x, y, z_, r) for x, y, z_, r in Q[:0:-1]] + Q, KASAR, 4, 'jahitan')
    for s in (1, -1): pipa([(s * (ts(z, 3.6)[0] + .0008), ts(z, 3.6)[1] + .0008, z, .0010) for z in (-.66, -.60, -.52, -.44, -.39, -.33, -.26, -.18, -.10, -.05)], (.10, .10, .10, .7, 0), 3, 'jahitan')
    kotak((0, .590, .000), (.08, .030, .060), 0, KASAR, .008, 'engsel_jok')

# ---------- engine: crankcase, cylinder, hoses, stands, folded pegs of the passenger ----------
def mesin():
    kotak((0, .255, -.33), (.17, .16, .26), 0, COR, .02, 'karter'); kotak((0, .240, -.17), (.13, .10, .16), 0, COR, .015, 'silinder'); [kotak((0, .240, -.225 + .016 * i), (.150, .118, .006), 0, COR, .001, 'silinder') for i in range(5)]; kotak((.02, .285, -.54), (.10, .12, .20), 0, COR, .015, 'karter'); lempeng(bulat([(-.40, .175), (-.16, .175), (-.12, .195), (-.14, .235), (-.38, .235)], .012), -.078, .090, COR, .006, 'karter')
    pipa([(-.13, .330, -.225, .014), (.13, .330, -.225, .014)], RANGKA, 10, 'poros'); lempeng(bulat([(-.300, .385), (-.215, .395), (-.150, .300), (-.170, .270), (-.250, .330)], .012), -.108, -.120, RANGKA, .003, 'braket'); lempeng(bulat([(-.300, .385), (-.215, .395), (-.150, .300), (-.170, .270), (-.250, .330)], .012), .108, .120, RANGKA, .003, 'braket'); baut([(s * .121, y, z) for s in (1, -1) for y, z in ((.370, -.250), (.300, -.172))], .0085)
    pipa([(-.030, .405, -.40, .021), (-.045, .425, -.36, .022), (-.045, .420, -.32, .019), (-.02, .38, -.24, .019), (0, .30, -.17, .018)], KARET, 10, 'karburator'); kotak((-.045, .425, -.335), (.05, .045, .045), 10, COR, .006, 'karburator'); lempeng(bulat([(-.43, .405), (-.30, .430), (-.24, .400), (-.27, .370), (-.42, .365)], .010), -.080, -.098, (.008, .008, .0085, .7, 0), .004, 'saringan')
    selang([(.085, .44, -.33), (.120, .40, -.27), (.128, .33, -.20), (.112, .24, -.14), (.06, .20, -.10)], .0065, KARET, 6); selang([(-.05, .46, -.30), (-.115, .43, -.26), (-.128, .36, -.20), (-.11, .27, -.13), (-.05, .22, -.08)], .0055, KARET, 5); selang([(.075, .198, -.12), (.105, .185, -.20), (.112, .162, -.29), (.108, .158, -.40), (.100, .165, -.52), (.092, .170, -.62)], .0060, KARET, 6); kotak((.108, .164, -.335), (.012, .024, .018), 0, BAJA, .002, 'klem'); selang([(-.02, .47, -.36), (.03, .50, -.30), (.05, .49, -.22)], .005, KARET, 5)
    # centre stand folded up under the engine, side stand along the left sill with its spring
    for s in (1, -1): pipa([(s * .062, .180, -.340, .011), (s * .074, .158, -.420, .010), (s * .078, .152, -.480, .009)], RANGKA, 7, 'standar'); kotak((s * .080, .149, -.488), (.030, .009, .028), 0, RANGKA, .002, 'standar')
    pipa([(-.074, .160, -.415, .008), (.074, .160, -.415, .008)], RANGKA, 7, 'standar'); pipa([(-.075, .182, -.335, .010), (.075, .182, -.335, .010)], RANGKA, 7, 'standar'); pipa([(.076, .158, -.430, .006), (.110, .164, -.470, .006), (.124, .174, -.520, .006)], RANGKA, 7, 'standar')
    lempeng(bulat([(.060, .200), (.110, .205), (.112, .170), (.080, .152), (.055, .160)], .008), .100, .112, RANGKA, .003, 'braket'); putar((.112, .180, .086), (1, 0, 0), [(0, .010), (.010, .0095), (.010, 1e-9)], BAJA, 6, 'baut'); pipa([(.118, .178, .088, .0085), (.121, .170, .030, .0085), (.122, .170, -.095, .0080)], RANGKA, 8, 'standar_samping'); pipa([(.122, .171, -.092, .0055), (.130, .200, -.104, .0055), (.130, .212, -.085, .0055), (.126, .212, .000, .0050)], RANGKA, 6, 'standar_samping')
    A, B = np.array([.117, .205, .095]), np.array([.119, .205, .025]); t = np.linspace(0, 1, 44); pipa([(*(A + (B - A) * q + .006 * np.array([np.cos(g), np.sin(g), 0])), .0016) for q, g in zip(t, t * 9 * 2 * np.pi)], BAJA, 3, 'per')
    for s in (1, -1):
        balok([(.196, .360, -.256, .009, .010), (.201, .378, -.276, .013, .012), (.209, .403, -.303, .013, .012), (.214, .421, -.325, .010, .009)], KARET, 'pijakan_belakang', (s,)); [balok([(.2015 + .0035 * i, .392 + .0085 * i, -.268 - .0105 * i, .0135, .0022), (.2020 + .0035 * i, .3935 + .0085 * i, -.2695 - .0105 * i, .0135, .0022)], KASAR, 'pijakan_belakang', (s,)) for i in range(5)]
        kotak((s * .172, .352, -.246), (.060, .026, .030), 0, RANGKA, .004, 'pijakan_belakang'); pipa([(s * .150, .345, -.240, .010), (s * .100, .335, -.235, .010)], RANGKA, 7, 'pijakan_belakang'); baut([(s * .203, .352, -.246)], .006)

# ---------- left: belt case with the kick starter, air box, gear case with the brake arm ----------
def kiri():
    B = [(-.209, .274), (-.216, .303), (-.245, .332), (-.300, .344), (-.355, .338), (-.450, .340), (-.544, .336), (-.586, .323), (-.623, .293), (-.634, .262), (-.627, .229), (-.584, .194), (-.542, .180), (-.458, .190), (-.349, .200), (-.281, .207), (-.235, .227), (-.217, .248)]; lempeng(bulat(B, .012), .070, .176, MESIN, .006, 'kotak_sabuk'); lempeng(bulat(X.ciut(np.array(B), .010), .010), .172, .184, MESIN, .005, 'kotak_sabuk', False)
    D = [(-.222, .274), (-.230, .303), (-.252, .323), (-.300, .334), (-.336, .331), (-.366, .304), (-.412, .286), (-.412, .258), (-.350, .214), (-.285, .217), (-.243, .234)]; lempeng(bulat(D, .010), .180, .194, MESIN, .006, 'kotak_sabuk', False)
    E = dict(a=(.183, .330, -.375), b=(.183, .325, -.545), c=(.183, .286, -.612), d=(.183, .245, -.614), e=(.183, .205, -.548), f=(.183, .212, -.400), g=(.183, .270, -.426), a1=(.196, .314, -.402), b1=(.199, .312, -.535), c1=(.197, .278, -.590), d1=(.195, .248, -.590), e1=(.194, .222, -.540), f1=(.194, .226, -.428), g1=(.198, .272, -.440)); lipat(E, ['a b b1 a1', 'b c c1 b1', 'c d d1 c1', 'd e e1 d1', 'e f f1 e1', 'f g g1 f1', 'g a a1 g1', 'a1 b1 c1 d1 e1 f1 g1'], MESIN, (.10, .27, -.48), sisi=(1,), b=.004, tebal=.004, lapis=False, nama='kotak_sabuk', lembut=50)
    putar((.192, .279, -.350), (1, 0, 0), [(0, .044), (.004, .042), (.007, .030), (.012, .026), (.014, .015), (.014, 1e-9)], MESIN, 26, 'kotak_sabuk'); [putar((x, y, z), (1, 0, 0), [(0, .0095), (.002, .009), (.002, .006), (-.001, .0055), (-.001, 1e-9)], RANGKA, 12, 'baut') for x, y, z in ((.194, .320, -.300), (.193, .250, -.262), (.194, .277, -.386))]; [putar((x, y, z), (1, 0, 0), [(0, r), (.0008, r * .9), (.0008, 1e-9)], HITAM, 14, 'celah') for x, y, z, r in ((.197, .272, -.452, .0085), (.1955, .262, -.590, .0085))]
    baut([(.177, y, z) for y, z in ((.350, -.360), (.345, -.440), (.342, -.520), (.200, -.290), (.190, -.390), (.186, -.480))], .0072, BAJA, .005); kotak((.150, .184, -.440), (.040, .022, .034), 0, COR, .003, 'kotak_sabuk')
    # kick starter: shaft, bent lever, ribbed pedal
    putar((.206, .279, -.350), (1, 0, 0), [(0, .0095), (.020, .009), (.020, .006), (.016, 1e-9)], BAJA, 10, 'engkol'); balok([(.216, .270, -.338, .006, .012), (.218, .281, -.356, .006, .013), (.224, .300, -.410, .0055, .0085), (.230, .316, -.458, .005, .007), (.232, .322, -.505, .005, .0065), (.232, .332, -.515, .005, .0065)], RANGKA, 'engkol', (1,)); pipa([(.232, .324, -.513, .0065), (.232, .362, -.514, .0065)], RANGKA, 8, 'engkol'); pipa([(.234, .341, -.516, .0085), (.236, .339, -.462, .0080)], KARET, 9, 'engkol'); [putar((.234, .341 - .0003 * i, -.508 + .007 * i), (0, 0, 1), [(0, .0098), (.003, .0098)], KARET, 9, 'engkol') for i in range(6)]
    # air box: flat back plate, folded cover
    A = [(-.322, .400), (-.366, .458), (-.451, .492), (-.545, .518), (-.572, .505), (-.590, .440), (-.600, .366), (-.580, .354), (-.462, .364), (-.340, .376)]; lempeng(bulat(A, .010), .075, .158, KASAR, .004, 'rumah_filter')
    C = dict(a=(.158, .396, -.336), b=(.158, .436, -.370), c=(.158, .474, -.425), d=(.158, .478, -.558), e=(.158, .440, -.580), f=(.158, .368, -.594), g=(.158, .372, -.500), h=(.158, .392, -.350), a1=(.176, .402, -.352), b1=(.187, .428, -.385), c1=(.192, .460, -.436), d1=(.192, .462, -.550), e1=(.202, .436, -.558), f1=(.197, .381, -.574), g1=(.196, .386, -.505), m=(.203, .420, -.440)); lipat(C, ['a b b1 a1', 'b c c1 b1', 'c d d1 c1', 'd e e1 d1', 'e f f1 e1', 'f g g1 f1', 'g h a1 g1', 'h a a1', 'a1 b1 m g1', 'b1 c1 m', 'c1 d1 e1 m', 'm e1 f1 g1'], PLASTIK, (.12, .42, -.47), sisi=(1,), b=.005, tebal=.004, lapis=False, nama='rumah_filter', lembut=40)
    [putar((.158, y, z), (1, 0, 0), [(0, .0085), (.006, .008), (.006, .0055), (.004, .005), (.004, 1e-9)], RANGKA, 10, 'baut') for y, z in ((.484, -.438), (.506, -.556), (.366, -.588), (.412, -.332))]; pipa([(-.03, .42, -.36, .020), (.04, .425, -.39, .021), (.09, .42, -.42, .022)], KARET, 10, 'karburator')
    # gear case beside the wheel, arm of the drum brake with its rod
    lempeng(bulat([(-.560, .330), (-.637, .322), (-.680, .316), (-.700, .276), (-.696, .229), (-.674, .200), (-.635, .185), (-.560, .190)], .016), .050, .098, COR, .007, 'girboks'); lempeng(bulat([(-.590, .372), (-.628, .372), (-.640, .310), (-.585, .310)], .010), .070, .104, COR, .004, 'girboks'); baut([(.099, y, z) for y, z in ((.300, -.675), (.240, -.682), (.206, -.650), (.310, -.632))], .0070, BAJA, .006); putar((.034, *AB), (1, 0, 0), [(0, .072), (.018, .071), (.022, .066), (.022, 1e-9)], COR, 26, 'tromol'); lempeng(bulat([(-.664, .244), (-.684, .240), (-.700, .170), (-.690, .158), (-.678, .166)], .006), .098, .106, COR, .002, 'tuas_rem'); pipa([(.102, .167, -.706, .0030), (.102, .168, -.590, .0030)], BAJA, 5, 'tuas_rem'); pipa([(.102, .168, -.625, .0055), (.102, .168, -.590, .0055)], KARET, 7, 'tuas_rem'); putar((.102, .167, -.700), (0, 0, -1), [(0, .006), (.010, .006), (.010, 1e-9)], BAJA, 6, 'tuas_rem')
    lempeng(bulat([(-.640, .300), (-.685, .335), (-.672, .372), (-.640, .366), (-.625, .330)], .008), .100, .114, PLASTIK, .003, 'girboks')

# ---------- right: cover of the fan with its honeycomb ----------
def kanan():
    kulit([[(x, .286 + ry * np.sin(a), -.285 + rz * np.cos(a)) for a in np.arange(28) * np.pi / 14] for x, ry, rz in ((-.070, .080, .078), (-.115, .078, .076), (-.142, .072, .070), (-.158, .064, .064), (-.166, .058, .058), (-.166, .0535, .0535), (-.150, .0505, .0505), (-.148, .050, .050))], RANGKA, 'rumah_kipas'); putar((-.1475, .286, -.285), (-1, 0, 0), [(0, .0505), (.0002, 1e-9)], HITAM, 24, 'rumah_kipas')
    r = .0088; [pipa([(-.1535, .286 + y, -.285 + z, .0016), (-.1535, .286 + y1, -.285 + z1, .0016)], RANGKA, 4, 'kisi') for i in range(-5, 6) for j in range(-4, 5) for cz, cy in [((i + .5 * (j % 2)) * r * 1.9, j * r * 1.5)] for a in (90, 30, -30) for z, y, z1, y1 in [(cz + r * 1.1 * np.cos(np.radians(a)), cy + r * np.sin(np.radians(a)), cz + r * 1.1 * np.cos(np.radians(a - 60)), cy + r * np.sin(np.radians(a - 60)))] if max(np.hypot(z, y), np.hypot(z1, y1)) < .0525]
    lempeng(bulat([(-.360, .240), (-.300, .200), (-.215, .195), (-.190, .240), (-.200, .330), (-.250, .365), (-.330, .350)], .015), -.070, -.108, COR, .005, 'karter'); baut([(-.109, y, z) for y, z in ((.215, -.205), (.340, -.215), (.262, -.194))], .0078)
    lempeng(bulat([(-.398, .372), (-.378, .378), (-.345, .330), (-.352, .300), (-.385, .310)], .008), -.110, -.122, BAJA, .003, 'braket')

# ---------- exhaust ----------
def knalpot():
    HT = (.022, .022, .023, .50, .15); P = kurva([(-.030, .190, -.130), (-.068, .188, -.150), (-.085, .194, -.230), (-.092, .184, -.320), (-.105, .186, -.375), (-.130, .200, -.425), (-.146, .218, -.465)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 12, 18], [.0130, .0140, .0200])]), (.16, .15, .135, .42, .6), 10, 'pipa_knalpot'); pipa([(*P[-6], .0150), (*P[-5], .0205), (*P[-3], .0225), (*P[-1], .0235)], RANGKA, 10, 'pipa_knalpot')
    A, B = np.array([-.148, .214, -.462]), np.array([-.134, .341, -.738]); l = np.linalg.norm(B - A); d = (B - A) / l; u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1]); O = lambda t, w, h, m=20: [A + d * t + u * a + v * b for a, b in cincin(w, h, m, 2.2)]
    kulit([O(-.012, .024, .024), O(.015, .036, .036), O(.050, .045, .046), O(.090, .048, .050), O(l - .030, .048, .050), O(l - .026, .0495, .0515), O(l - .016, .0495, .0515), O(l - .010, .046, .048), O(l - .002, .036, .038), O(l + .002, .024, .025)], HT, 'knalpot')
    q = lambda r, t: [A + d * (l + t) + u * .004 + r * (u * np.cos(a) + v * np.sin(a)) for a in np.arange(14) * np.pi / 7]; kulit([q(.0165, -.006), q(.0165, .014), q(.0140, .0145), q(.0130, .004)], RANGKA, 'ujung_knalpot'); kulit([q(.0130, .003), q(.0130, .005)], HITAM, 'ujung_knalpot')
    S = dict(a0=(.166, .390, -.752), a1=(.178, .401, -.700), a2=(.183, .363, -.598), a3=(.186, .322, -.512), a4=(.188, .289, -.424), a5=(.182, .246, -.377), f1=(.206, .342, -.698), f2=(.213, .318, -.640), f3=(.215, .281, -.583), f4=(.214, .236, -.498), f5=(.203, .233, -.405), l1=(.186, .352, -.738), l2=(.196, .321, -.703), l3=(.203, .268, -.609), l4=(.205, .223, -.516), l5=(.200, .190, -.463), l6=(.190, .210, -.411), t0=(.150, .391, -.740), t1=(.150, .404, -.690), t2=(.150, .368, -.592), t3=(.152, .328, -.506), t4=(.160, .294, -.424))
    lipat(cer(S), ['a0 a1 f1 l1', 'a1 a2 f2 f1', 'a2 a3 f3 f2', 'a3 a4 f4 f3', 'a4 a5 f5 f4', 'l1 f1 l2', 'f1 f2 l3 l2', 'f2 f3 l3', 'f3 f4 l4 l3', 'f4 f5 l6 l5 l4', 'a5 l6 f5', 'a0 t0 t1 a1', 'a1 t1 t2 a2', 'a2 t2 t3 a3', 'a3 t3 t4 a4', 'a4 t4 a5'], PLASTIK, (-.10, .30, -.58), sisi=(1,), b=.0035, tebal=.004, nama='tameng', lembut=24)
    T_ = {k: np.array(q_) for k, q_ in S.items()}; e = lambda a, b, t: T_[a] * (1 - t) + T_[b] * t; f = lambda D, m, h, b=.002: lipat(cer({a: np.array(p) + [h, .0003, 0] for a, p in D.items()}), [' '.join(D)], m, (-.10, .30, -.58), sisi=(1,), b=b, tebal=.003, lapis=False, nama='tameng')
    f(dict(a=e('a1', 'f1', .12), b=e('a2', 'f2', .14), c=e('a2', 'f2', .84), d=e('f1', 'a1', .14)), KASAR, .0024, .003); f(dict(a=e('a2', 'f2', .16), b=e('a3', 'f3', .16), c=e('a3', 'f3', .80), d=e('a2', 'f2', .82)), KASAR, .0024, .003)
    f(dict(a=(.2005, .3270, -.545), b=(.2005, .3200, -.522), c=(.2075, .2940, -.500), d=(.2060, .2960, -.508)), HITAM, .0030, .001); f(dict(a=(.2120, .259, -.549), b=(.2125, .262, -.503), c=(.2115, .254, -.532)), HITAM, .0030, .001); f(dict(a=(.2095, .2380, -.476), b=(.2055, .2340, -.430), c=(.2050, .2285, -.433), d=(.2080, .2320, -.468)), HITAM, .0030, .001)
    for x, y, z in ((-.2015, .342, -.614), (-.2070, .273, -.451)): putar((x, y, z), (-1, .35, 0), [(-.002, .0105), (.003, .0098), (.003, .0070), (.001, .0065), (.001, 1e-9)], RANGKA, 14, 'tameng'); putar((x - .001, y, z), (-1, .35, 0), [(0, .0060), (.004, .0055), (.004, 1e-9)], BAJA, 6, 'tameng')
    lempeng(bulat([(-.530, .335), (-.445, .352), (-.390, .362), (-.364, .356), (-.358, .340), (-.375, .328), (-.420, .316), (-.448, .288), (-.500, .290)], .010), -.140, -.158, RANGKA, .004, 'gantungan'); putar((-.158, .346, -.385), (-1, 0, 0), [(0, .012), (.004, .0115), (.004, .008), (.010, .0075), (.010, 1e-9)], BAJA, 8, 'gantungan'); pipa([(-.145, .346, -.385, .010), (-.080, .330, -.390, .012)], RANGKA, 8, 'gantungan')

# ---------- shock absorber on the left, mudguard inside ----------
def belakang():
    A, C = np.array([.098, .610, -.528]), np.array([.111, .342, -.612]); L = np.linalg.norm(C - A); d = (C - A) / L; f = lambda t, r: (*(A + d * t), r); pipa([f(0, .013), f(.016, .016), f(.018, .024), f(.064, .025), f(.066, .029), f(.074, .029), f(.075, .016), f(.160, .016), f(.161, .012), f(.224, .012), f(.225, .026), f(.236, .026), f(.238, .016), f(L, .012)], RANGKA, 12, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); v /= np.linalg.norm(v); u = np.cross(v, d); t = np.linspace(0, 1, 90); g = 2 * np.pi * 10 * t; pipa([(*(A + d * (.076 + .148 * (.6 * a + .4 * a ** 1.3)) + .0255 * (u * np.cos(b) + v * np.sin(b))), .0042) for a, b in zip(t, g)], KILAP, 5, 'per'); kotak(C, (.024, .032, .032), 0, COR, .005, 'peredam'); kotak(C + [0, .016, .004], (.040, .020, .034), 0, BAJA, .004, 'peredam'); baut([(C[0] + .012, C[1], C[2])], .0085)
    sabuk(AB, 52, 108, 9, garis([(52, .290), (108, .285)]), garis([(52, .060), (108, .055)]), garis([(52, .04), (108, .04)]), KASAR, 'spatbor_dalam'); kotak((0, .500, -.45), (.12, .06, .14), 0, KASAR, .01, 'spatbor_dalam')
    pipa([(.07, .56, -.30, .013), (.085, .60, -.45, .013), (.085, .62, -.60, .012)], RANGKA, 8, 'rangka'); pipa([(-.07, .56, -.30, .013), (-.085, .60, -.45, .013), (-.085, .62, -.60, .012)], RANGKA, 8, 'rangka'); pipa([(-.095, .470, -.335, .011), (-.092, .420, -.330, .011)], RANGKA, 8, 'rangka')

# ---------- the drawing on the panels: slashes made for the game, no letters ----------
def coretan():
    def bilah(z0, y0, z1, y1, t, nama, mat=AKSEN, m=.10): d = np.array([z1 - z0, y1 - y0]); n = np.array([-d[1], d[0]]) / np.hypot(*d); p = np.array([z0, y0]); q = d * m; tempel([p - q * .5, p + n * t, p + d + n * t + q, p + d + q * .5], nama, mat, h=.0026)
    bilah(.345, .643, .455, .662, .013, ('sayap_bawah',)); bilah(.335, .619, .428, .635, .006, ('sayap_bawah',))
    bilah(-.500, .700, -.392, .655, .014, ('badan',)); bilah(-.440, .652, -.362, .614, .007, ('badan',)); bilah(-.310, .518, -.115, .424, .010, ('badan',), CAT, m=.06)

# ---------- together: smoothing and wear as in tools/srgt.py ----------
KNALPOT = ('knalpot', 'ujung_knalpot', 'tameng', 'pipa_knalpot')
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    dekat = lambda m: np.abs(np.column_stack([L['C'][:, :3], L['RM']]) - np.array(m)).max(1) < 2e-3; L['cat'], L['aks'], L['pel'] = dekat(CAT), dekat(AKSEN), dekat(PELEK); L, im = G.aus(L)
    for k, m, t, b in (('cat', CAT, .45, satria.DASAR), ('aks', AKSEN, .45, satria.DASAR), ('pel', PELEK, .6, satria.DASAR)): q = L.pop(k); L['C'][q, :3] = (1 - t) * L['C'][q, :3] + t * np.array(m[:3]) / b; L['RM'][q] = (1 - t) * L['RM'][q] + t * np.array(m[3:])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_beat', [L], im, size); print('p_beat:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--miring' in sys.argv:  # smallest y / |x| per part
        for s in (1, -1): print('left' if s > 0 else 'right', sorted((round(float((p['V'][q][:, 1] / np.abs(p['V'][q][:, 0])).min()), 3), p['name']) for p in out if p['roda'] is None for q in [p['V'][:, 0] * s > .03] if q.any())[:6])
    if '--potong' in sys.argv:  # one point on each loose part of the silencer: the corner farthest from all other parts
        O = np.vstack([p['V'] for p in out if p['name'] not in KNALPOT]); print('potong:', [[*(round(float(v), 3) for v in q[np.argmax([((O - a) ** 2).sum(1).min() for a in q])]), -.36 if p['name'] == 'pipa_knalpot' else 0] for p in out if p['name'] in KNALPOT for q in [p['V'][p['V'][:, 2] < -.38]] if len(q)])

if __name__ == '__main__': bangun(); simpan()

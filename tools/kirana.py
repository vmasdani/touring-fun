# Builds the "Kirani 125" (key kirana), an Indonesian 125 cc underbone of 2002 to 2005 with spoked wheels (jalan-desa/assets/models/p_kirana.glb and .jpg), after photographs.
# Needs nothing outside the repository.
#
#   python -P tools/kirana.py  and then  python -P tools/cat_motor.py kirana        (--potong: the cut points for DUDUK.kirana in modif.js, --miring: what touches the road first, --daftar: triangles per part)
#   --cakram  a disc brake in front, as owners fit it, in place of the drum the bike left the factory with
#
# Only the grips come from another model, the game's own "King 150" (p_mxking.glb, CC BY 4.0, see CREDITS.md). The engine, the wear and the tiles of the picture are those of tools/suprax.py (the same maker's engine family), moved
# to their place here; the spoked wheels follow tools/grand.py. All else is built here in metres (nose at +z, y = 0 at the road, +x the left side). The cameras of six photographs (both sides, two from the front left, the rear,
# one from the rear right) were fitted together, with the rims as circles of known size; the free wheelbase came out at 1.204 m, the data sheet says 1.199. No maker's name is on the bike, the stripes are drawn for the game.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, suprax as S, grand as G
from srgt import RATA
from cat_motor import Motor
from PIL import Image, ImageDraw, ImageFont
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, donor
from satria import muka, panel, lembar, landai, derau, _campur
from suprax import PLASTIK, RANGKA, KARET, JOK, HITAM, KILAP, BAN, COR, COR2, ALU, BAJA, KROM, KALIPER, SENYAP, MERAH, AMBER, KACA, GAMBAR, CERMIN, lebih, petak, NP, DASAR
_isi = X._isi

AD, AB = np.array([.276, .600]), np.array([.287, -.600])  # axles: y, z
CAT, CATP = (.25, .25, .25, .3, .25), (.25, .25, .26, .3, .25)  # the paint: its colour lies in the picture. CATP: the same where the chart from the side is taken already (the inner side of the leg shield): plain blue
CATD, DEPAN = (.25, .255, .25, .3, .25), (404, 644, 1020, 784)  # the paint of the leg shield's face, which has a chart of its own from the front (height along the picture, distance from the middle down it): from the side it is too steep for clean stripes
petak_depan = lambda x, y: (DEPAN[0] + 6 + (np.asarray(y) - .185) * 860, DEPAN[1] + 4 + (np.abs(x) - .068) * 860)
CAKRAM = '--cakram' in sys.argv
JARI, KAKI = (.50, .50, .51, .3, .85), (.44, .445, .455, .33, .6)
S.AD, S.AB, S.CAT, S.PERAK, S.OREN, S.PERISAI, S.PELEK, S.KAKI = AD, AB, CAT, CAT, CAT, (9., 9., 9., .33, .2), (8., 8., 8., .36, .3), (7., 7., 7., .38, .5)  # the wear of suprax.py works on these finishes
S.PETAK.update(cat=(0, 216, 800, 640)); S.SKALA, S.ZP, S.YP = 466, -.868, 1.068
BIRU, PERAKP = (808, 448, 1024, 500), (808, 504, 1024, 556)  # fields of the picture: plain blue paint, plain silver
PERAKC = (.47, .48, .50, .33, .45)  # the silver of handlebar cover and crest: the same on every colour of the real bike, so a chosen colour leaves it alone
WARNA = dict(biru=(14, 50, 150), putih=(226, 228, 230), kuning=(244, 190, 20), hitam=(14, 15, 20), jingga=(232, 84, 22))
ALUR = np.array([(-.840, .712), (-.70, .692), (-.55, .664), (-.42, .630), (-.30, .580), (-.19, .513), (-.09, .452), (.02, .400)])  # the line along which the sweeps of the side run: z, y
def sapu(c, a, b, lebar=(.45, .65, .85, 1.05, 1.3, 1.5, 1.55, 1.6)): w = np.array(lebar); return c, ALUR - np.column_stack([w * 0, w * a]), ALUR - np.column_stack([w * 0, w * b])  # a stripe beside that line, wider to the front
LIVERI = [('putih', [(-.80, .713), (-.62, .703), (-.46, .684), (-.34, .668), (-.22, .640), (-.08, .560), (.06, .525), (.165, .572)], [(-.80, .705), (-.62, .679), (-.46, .642), (-.34, .598), (-.22, .532), (-.08, .446), (.06, .458), (.165, .566)]), sapu('hitam', -.001, .006), sapu('kuning', .006, .018), sapu('hitam', .018, .022), sapu('jingga', .022, .030)]
SA, SB = np.array([-.166, .228, -.235]), np.array([-.189, .277, -.806]); S.SA, S.SB = SA, SB

def halusi(R, n=2, m=2, patah=()):  # rows of points made finer: n steps from row to row, m from column to column (Catmull-Rom); no smoothing across the rows listed in `patah`
    R = np.array(R, float); ruas = [0, *patah, len(R) - 1]; B = []
    for a, b in zip(ruas, ruas[1:]): q = kurva(R[a:b + 1].reshape(b + 1 - a, -1), n); B.append(q if b == len(R) - 1 else q[:-1])
    R = np.vstack(B).reshape(-1, R.shape[1], 3); return np.array([kurva(r, m) for r in R]) if m > 1 else R
cermin = lambda r: [np.array(p) * [-1, 1, 1] for p in r[:0:-1]] + [np.array(p, float) for p in r]  # a row from the middle outwards, completed on the right side
def kulitan(R, mat, nama, luar, t=.0035, sisi=(1,), belakang=PLASTIK):  # like lembar(), shaded as one skin; on the sides named
    R = np.array(R, float)
    for s in sisi: S.kisi(R * [s, 1, 1], [mat] * (R.shape[1] - 1), t, np.array(luar) * [s, 1, 1], nama, (1,), belakang)

# ---------- wheels with spokes; disc or drum in front, drum behind ----------
def rem():
    i0 = len(out)
    if CAKRAM:
        putar((0, *AD), (1, 0, 0), [(-.034, .044), (-.030, .050), (-.026, .050), (-.022, .030), (.016, .030), (.020, .050), (.026, .050), (.034, .030), (.040, .024), (.040, 1e-9)], COR2, 24, 'naf')
        xx, k = -.056, 40; putar((xx, *AD), (-1, 0, 0), [(0, .080), (0, .110), (.0042, .110), (.0042, .080), (0, .080)], (.42, .42, .43, .30, .85), k, 'cakram')
        for i in range(20): a = i * 2 * np.pi / 20; [putar((xx - .00435, AD[0] + r * np.sin(a + b), AD[1] + r * np.cos(a + b)), (-1, 0, 0), [(-.0006, .0032), (.0002, .0032), (.0002, 1e-9)], HITAM, 6, 'cakram') for r, b in ((.1035, 0), (.0905, .157))]
        for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (AD[1] + r_ * np.cos(a + b), AD[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.55), q(.058, -.24), q(.086, -.13), q(.086, .13), q(.058, .10), q(.026, .55)]), -.030, xx + .0025, COR2, .002, 'dudukan'); c = q(.0845, 0); putar((xx - .003, c[1], c[0]), (-1, 0, 0), [(0, .0065), (.004, .0060), (.004, 1e-9)], BAJA, 6, 'baut')
        for p in out[i0:]: p['roda'] = AD
        # the caliper behind the leg of the fork, its bracket, the hose; all stand still
        C = bulat([(.468, .322), (.497, .336), (.521, .312), (.527, .266), (.512, .232), (.484, .226), (.464, .248), (.461, .294)], .012); lempeng(C, -.0440, -.0775, COR, .004, 'kaliper'); [putar((-.0775, yy, zz), (-1, 0, 0), [(0, .0165), (.005, .0160), (.007, .0135), (.007, 1e-9)], COR, 14, 'kaliper') for yy, zz in ((.302, .491), (.260, .493))]; baut([(-.0775, .326, .488), (-.0775, .238, .498)], .006, BAJA, .006); lempeng(bulat([(.515, .325), (.548, .340), (.585, .300), (.590, .250), (.560, .240), (.520, .250)], .006), -.062, -.070, COR, .002, 'kaliper')
    else:
        # a full-width drum: two flanges with the holes of the spokes, a dished cover on the right; on the left, standing still, the brake plate with the cam, its arm and the end of the cable
        putar((0, *AD), (1, 0, 0), [(-.024, .060), (-.022, .0725), (-.014, .0730), (-.012, .064), (.012, .064), (.014, .0730), (.0225, .0735), (.0245, .0718), (.0245, .0600), (.0180, .0590)], COR2, 32, 'tromol'); putar((0, *AD), (-1, 0, 0), [(.0238, .0605), (.028, .058), (.036, .046), (.040, .034), (.041, 1e-9)], COR2, 28, 'tromol')
        [putar((s * .0243, AD[0] + .0668 * np.sin(a), AD[1] + .0668 * np.cos(a)), (s, 0, 0), [(-.001, .0030), (.0005, .0028), (.0005, 1e-9)], HITAM, 6, 'tromol') for s in (1, -1) for a in np.arange(18) * np.pi / 9 + (s < 0) * .17]
        for p in out[i0:]: p['roda'] = AD
        putar((0, *AD), (1, 0, 0), [(.016, .0586), (.0250, .0582), (.0270, .0560), (.0275, .0500), (.0310, .0440), (.0400, .0300), (.0420, 1e-9)], COR, 30, 'piring_rem'); q = bulat([(.598, .289), (.644, .293), (.659, .284), (.659, .270), (.644, .262), (.598, .262)], .007); lempeng(q, .028, .044, COR, .003, 'piring_rem')
        putar((.040, .278, .646), (1, 0, 0), [(0, .0125), (.008, .0120), (.008, .0075), (.019, .0070), (.019, 1e-9)], COR, 14, 'piring_rem'); lempeng(bulat([(.636, .285), (.656, .285), (.6575, .212), (.6530, .199), (.6440, .199), (.6400, .212)], .005), .049, .054, BAJA, .0015, 'lengan_rem'); putar((.0535, .278, .646), (1, 0, 0), [(0, .0072), (.005, .0068), (.005, 1e-9)], BAJA, 6, 'baut'); pipa([(.045, .206, .6485, .0068), (.060, .206, .6485, .0068)], BAJA, 8, 'lengan_rem')
        pipa([(.0525, .212, .603, .0024), (.0525, .2045, .664, .0024)], BAJA, 6, 'lengan_rem'); putar((.0525, .2050, .660), (0, -.12, 1), [(-.004, .0055), (.006, .0055), (.006, 1e-9)], BAJA, 6, 'lengan_rem'); t = np.linspace(0, 1, 40); pipa(np.column_stack([.0525 + .0052 * np.cos(t * 8 * 2 * np.pi), .2115 - .0045 * t + .0052 * np.sin(t * 8 * 2 * np.pi), .606 + .034 * t, np.full(40, .0011)]), ALU, 4, 'per')
        kotak((.040, .215, .598), (.028, .016, .012), -10, COR, .003, 'piring_rem'); pipa([(.046, .283, .566, .0080), (.052, .286, .548, .0070), (.056, .290, .536, .0052)], COR, 10, 'piring_rem')  # the stop of the cable's sleeve, the drive of the speedometer
    putar((-.040, *AD), (-1, 0, 0), [(0, .022), (.024, .021), (.027, .016), (.027, 1e-9)], COR, 14, 'mur'); putar((.040, *AD), (1, 0, 0), [(0, .028), (.014, .028), (.018, .024), (.028, .018), (.028, 1e-9)], COR, 18, 'mur')
    # rear: a deep drum with a flange full of spoke holes on the right, its plate with the cam lever outside it
    i0 = len(out); putar((0, *AB), (1, 0, 0), [(-.040, .060), (-.038, .0740), (-.029, .0740), (-.027, .067), (.018, .062), (.020, .070), (.027, .070), (.029, .050), (.040, .046), (.042, 1e-9)], COR2, 30, 'tromol')
    [putar((-.0382, AB[0] + .0685 * np.sin(a), AB[1] + .0685 * np.cos(a)), (-1, 0, 0), [(-.001, .0032), (.0006, .0030), (.0006, 1e-9)], BAJA, 6, 'tromol') for a in np.arange(18) * np.pi / 9]
    for p in out[i0:]: p['roda'] = AB
    putar((0, *AB), (-1, 0, 0), [(.039, .0575), (.046, .0570), (.050, .053), (.053, .042), (.060, .037), (.064, .026), (.072, .021), (.074, 1e-9)], COR, 28, 'piring_rem'); lempeng(bulat([(-.546, .228), (-.530, .233), (-.524, .172), (-.534, .160), (-.545, .166)], .005), -.060, -.067, BAJA, .002, 'piring_rem')
    for a in np.radians([20, 80, 140, 200, 260, 320]): kulit([[(x, AB[0] + r * np.sin(a + b), AB[1] + r * np.cos(a + b)) for r, b in ((.040, -.05), (.0545, -.035), (.0545, .035), (.040, .05))] for x in (-.050, -.0565)], COR, 'piring_rem')
    pipa([(-.066, .168, -.534, .0030), (-.092, .178, -.34, .0030), (-.104, .196, -.12, .0030)], BAJA, 5, 'batang_rem'); selang_ = [putar((-.0665, .168, -.541), (0, 0, -1), [(-.008, .0052), (.010, .0052), (.012, .0035), (.022, .0034), (.022, 1e-9)], BAJA, 8, 'batang_rem')]

# ---------- fork and front mudguard ----------
GZ = lambda yy: .604 - .515 * (yy - .255)
def garpu():
    for s in (1, -1):
        L = lambda yy, r: (s * .083, yy, GZ(yy), r); pipa([L(.222, .011), L(.228, .0165), L(.300, .0185), L(.440, .0195), L(.462, .0215), L(.476, .0215), L(.480, .0145), L(.66, .0140)], KAKI, 14, 'kaki_garpu'); lempeng(bulat([(GZ(.31) - .004, .312), (.598, .306), (.618, .292), (.618, .262), (.602, .250), (GZ(.24), .242)], .008), s * .068, s * .095, KAKI, .004, 'kaki_garpu')
        putar((s * .094, *AD), (s, 0, 0), [(0, .0145), (.003, .0145), (.003, .0105), (.009, .0098), (.009, 1e-9)], BAJA, 6, 'mur')
    pipa([(-.092, *AD, .0075), (.092, *AD, .0075)], BAJA, 8, 'as'); pipa([(0, .90, .266, .022), (0, .62, .408, .022)], RANGKA, 10, 'kepala'); kotak((0, .645, .405), (.196, .026, .052), 26, RANGKA, .006, 'segitiga')
    # mudguard: z and y of the crown, height of the lip, half width, half width of the flat crown, lean of the side to the rear
    T = [(.764, .565, .561, .014, .004, 0), (.752, .580, .560, .030, .010, 0), (.722, .600, .562, .044, .016, 0), (.670, .624, .568, .055, .022, 0), (.610, .648, .574, .063, .026, 0), (.562, .663, .574, .072, .030, 0), (.535, .670, .558, .086, .034, 0), (.513, .675, .524, .102, .040, .01), (.497, .678, .494, .111, .046, .02), (.474, .680, .486, .115, .050, .03), (.446, .677, .488, .115, .052, .04), (.426, .668, .520, .112, .050, .03), (.408, .650, .560, .102, .046, .01), (.396, .628, .590, .088, .040, 0)]; R = []
    for z, y, l, w, c, m in T: h = y - l; e = float(landai(.540, .505, z)) * .16; g = lambda q: z - m * q; R.append(cermin([(0, y + .002, z), (c, y - .001, z), (c + (w - c) * (.38 + e), y - h * .09, g(.1)), (c + (w - c) * (.80 + e * .9), l + h * .68, g(.35)), (w, l + h * .30, g(.7)), (w, l, g(1))]))
    kulitan(halusi(R, 2, 1), CAT, 'spatbor', (0, .45, .50)); [putar((s * .1135, .628, .425), (s, .25, 0), [(-.004, .0070), (.002, .0068), (.003, .0045), (.0015, .0035), (.0015, 1e-9)], BAJA, 10, 'baut') for s in (1, -1)]
    kulit([[(x, y, z + .5 * (.60 - y)) for x, z in bulat([(-.060, .395), (.060, .395), (.048, .425), (-.048, .425)], .008, 2)] for y in (.50, .62)], HITAM, 'gelap')
    R = [[(x * w, y, z + .030 * abs(x) ** 2) for x in (-1, -.8, -.4, 0, .4, .8, 1)] for y, z, w in ((.640, .356, .058), (.560, .352, .068), (.480, .346, .072), (.400, .328, .070), (.330, .300, .064), (.262, .272, .054), (.226, .262, .040))]; lembar(R, PLASTIK, .003, 'kolong', luar=(0, .40, 0))

# ---------- handlebar cover with the three lamps, dial, controls ----------
TEPI_A = [(0, 1.008, .322), (.045, 1.006, .313), (.090, .999, .293), (.130, .9955, .275), (.166, .990, .256)]  # upper and lower edge of the lamps, from the middle to the left
TEPI_B = [(0, .9185, .3585), (.033, .9215, .3505), (.065, .9300, .326), (.105, .9370, .308), (.145, .944, .290)]
JP, JU, JV = np.array([0, 1.000, .1985]), np.array([1., 0, 0]), np.array([0, .530, .848])  # the dial: middle, directions in its face
def kepala(m):
    A = TEPI_A + [(.190, .9925, .224), (.207, .994, .180)]; D = [(0, 1.0525, .262), (.045, 1.047, .250), (.071, 1.032, .229), (.092, 1.017, .214), (.140, 1.0095, .197), (.180, 1.004, .180), (.2055, .9985, .166)]
    B1 = [(0, 1.030, .304), (.046, 1.027, .294), (.084, 1.0125, .274), (.126, 1.0045, .252), (.166, .9995, .231), (.190, .9985, .207), (.2065, .997, .175)]; B2 = [(0, 1.045, .284), (.046, 1.040, .273), (.078, 1.022, .252), (.110, 1.0115, .232), (.152, 1.007, .214), (.184, 1.0025, .194), (.206, .998, .170)]
    kulitan(halusi([cermin(r) for r in (A, B1, B2, D)], 2, 2), PERAKC, 'batok', (0, .97, .20))
    # beside and under the lamps, out to the end of the grips' mounts
    kulitan(halusi([[(.166, .990, .256), (.1635, .973, .266), (.156, .956, .2755), (.145, .944, .290)], [(.190, .9925, .224), (.1905, .971, .232), (.186, .950, .238), (.178, .932, .243)], [(.207, .994, .180), (.2105, .970, .184), (.2095, .943, .187), (.2045, .916, .190)]], 3, 2), PERAKC, 'batok', (0, .96, .15), sisi=(1, -1))
    U = TEPI_B + [(.178, .932, .243), (.2045, .916, .190)]; L = [(0, .9045, .342), (.034, .9070, .333), (.066, .9125, .311), (.106, .9205, .287), (.143, .9235, .262), (.176, .9175, .222), (.2035, .9090, .184)]; L2 = [(0, .8985, .312), (.034, .9000, .303), (.066, .9040, .285), (.106, .9120, .262), (.143, .9155, .236), (.176, .9100, .200), (.2020, .9055, .165)]
    kulitan(halusi([cermin(r) for r in (U, L, L2)], 1, 2), PERAKC, 'batok', (0, .97, .18)); kulitan(halusi([cermin([(x * k, y, z - .30 * abs(x)) for x in (0, .030, .050, .058)]) for y, z, k in ((.905, .322, 1.10), (.885, .318, 1.0), (.862, .300, .97))], 2, 2), PERAKC, 'batok', (0, .88, .15))
    [putar((s * .040, .886, .3085), (s * .5, 0, 1), [(-.004, .0090), (.0012, .0085), (.0012, .0062), (-.003, .0058), (-.003, .0040), (-.001, .0036), (-.001, 1e-9)], RANGKA, 12, 'baut') for s in (1, -1)]
    # the black rear cover: rings from its outer edge over its bulge to the rim of the dial
    sd = np.radians([90, 66, 46, 27, 10, -6, -22, -40, -58, -75, -90]); oval = lambda k, h: [JP + JU * .0885 * k * np.cos(a) * (1 - .10 * np.sin(a)) + JV * .058 * k * np.sin(a) * (1 if np.sin(a) > 0 else .93 + .12 * abs(np.sin(a)) ** 6) + np.cross(JV, JU) * h for a in sd]
    C0 = [(0, 1.0515, .261), (.045, 1.046, .249), (.071, 1.031, .228), (.092, 1.016, .213), (.145, 1.008, .194), (.2055, .9975, .165), (.204, .930, .160), (.150, .913, .165), (.098, .907, .160), (.060, .897, .158), (0, .893, .157)]
    C1 = [(0, 1.0505, .252), (.044, 1.045, .241), (.070, 1.030, .219), (.094, 1.010, .196), (.150, .996, .160), (.203, .985, .137), (.204, .945, .128), (.152, .930, .128), (.102, .930, .136), (.060, .928, .142), (0, .927, .144)]
    R = [cermin(r) for r in (C0, C1, oval(1.10, .004), oval(1.05, .0055), oval(.99, .002), oval(.965, -.008))]; R = [np.vstack([r, r[:0:-1] * 0 + np.array(r)[-2:0:-1]])[:0] if 0 else np.array(r) for r in R]
    R = halusi(R, 1, 2); R0 = halusi(R[:3], 2, 1); kulitan(np.vstack([R0[:-1], R[2:]]), PLASTIK, 'dasbor', (0, .96, .24))
    O = np.array(oval(.972, -.006)); O = np.vstack([O, (O * [-1, 1, 1])[-2:0:-1]]); a, b = (O - JP) @ JU, (O - JP) @ JV; p = _isi('jam', O, X.telinga(np.column_stack([a, b])), GAMBAR, petak('jam', (.090 - a) * 1160 / 940, (.062 - b) * 940 / 940, 940)); t = p['V'][p['F']]; n = np.cross(JV, JU); c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    for x in (.050, -.050): putar(JP + [x, 0, 0] + JV * .057 + n * .004, n, [(-.004, .0050), (.0010, .0048), (.0010, .0030), (-.002, .0028), (-.002, 1e-9)], HITAM, 8, 'baut')
    lembar([[(-.20, .94, .165), (0, .915, .175), (.20, .94, .165)], [(-.20, .985, .190), (0, .975, .228), (.20, .985, .190)]], HITAM, .002, 'gelap', luar=(0, 1.2, .1))  # closes the view down to the road between cover and dial
    # headlamp and indicators: bowls behind one clear glass (KACA_ASLI in modif.js), a black frame round and between them
    bing = [*TEPI_A[:3], (.0865, .975, .305), (.0765, .950, .3165), TEPI_B[2], TEPI_B[1]]; kb = [lebih(p, (0, 0, -.006)) for p in bing] + [lebih(TEPI_B[0], (0, 0, -.006))]; kb = np.array(kb[:1] + kb[1:-1] + kb[-1:] + [p * [-1, 1, 1] for p in kb[-2:0:-1]]); kb = np.vstack([kurva(np.vstack([kb, kb[:1]]), 2)[:-1]]); c0 = np.array([0, .962, .246]); k = len(kb); R = [kb]
    for f, d in ((.90, .30), (.68, .74), (.40, .95)): R.append(np.array([[c0[0] + (p[0] - c0[0]) * f, c0[1] + (p[1] - c0[1]) * f, p[2] + (c0[2] - p[2]) * d + .003 * (i % 2) * (f > .5)] for i, p in enumerate(kb)]))
    V = np.vstack(R + [c0[None]]); F = np.array([t for j in range(3) for i in range(k) for a, b in [(j * k + i, j * k + (i + 1) % k)] for t in ([a, b, a + k], [b, b + k, a + k])] + [[3 * k + i, 3 * k + (i + 1) % k, 4 * k] for i in range(k)]); T_ = V[F]; q = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); F = np.where((q[:, 2] < 0)[:, None], F[:, ::-1], F); W = np.tile(CERMIN, (len(V), 1)).astype(float); W[2 * k:, :3] = (.36, .37, .39)
    out.append(dict(name='lampu', V=V[F].reshape(-1, 3), F=np.arange(3 * len(F)).reshape(-1, 3), mat=W[F].reshape(-1, 5), UV=np.tile(X.PUTIH, (3 * len(F), 1)), roda=None)); putar((0, .964, .250), (0, -.06, 1), [(0, .018), (.006, .018), (.010, .0105), (.026, .0100), (.032, .0075), (.034, 1e-9)], (.50, .51, .53, .16, .6), 14, 'lampu'); putar((.016, .9395, .262), (0, 0, 1), [(0, .0062), (.010, .0060), (.015, .004), (.017, 1e-9)], AMBER, 10, 'lampu')
    for s in (1, -1):
        P = np.array([lebih(p, (0, 0, -.006)) for p in ((.0945, .9965, .290), (.130, .9930, .274), (.1630, .988, .257), (.1605, .972, .265), (.1535, .957, .274), (.1425, .9465, .289), (.105, .9395, .307), (.071, .9335, .323), (.082, .953, .315), (.0905, .976, .304))]) * [s, 1, 1]; c = P.mean(0) + [0, 0, -.030]; n_ = len(P); Q = np.vstack([P, c + (P - c) * [.80, .80, .25], c + (P - c) * [.35, .35, 0]]); F = [t for j in range(2) for i in range(n_) for a, b in [(j * n_ + i, j * n_ + (i + 1) % n_)] for t in ([a, b, a + n_], [b, b + n_, a + n_])] + [[2 * n_, 2 * n_ + i, 2 * n_ + i + 1] for i in range(1, n_ - 1)]; F = np.array(F); T_ = Q[F]; q = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); F = np.where((q[:, 2] < 0)[:, None], F[:, ::-1], F); W = np.tile(CERMIN, (len(Q), 1)).astype(float); W[n_:2 * n_, :3] = (.50, .52, .54)
        out.append(dict(name='sein', V=Q[F].reshape(-1, 3), F=np.arange(3 * len(F)).reshape(-1, 3), mat=W[F].reshape(-1, 5), UV=np.tile(X.PUTIH, (3 * len(F), 1)), roda=None)); putar(c + [0, .002, .002], (s * .35, .05, 1), [(0, .0075), (.008, .0074), (.015, .0060), (.019, .0035), (.020, 1e-9)], AMBER, 12, 'sein')
        for t in (.30, .48, .66): a, b = P[0] * (1 - t) + P[2] * t, P[7] * (1 - t) + P[5] * t; pipa([(*(a + (b - a) * q_ + [0, 0, -.010 - .012 * np.sin(q_ * np.pi)]), .0008) for q_ in (.08, .5, .92)], KACA, 4, 'sein')
        pipa([(*lebih(p, (0, 0, .0015)) * [s, 1, 1], .0032) for p in ((.0905, .999, .2925), (.0885, .975, .3045), (.0785, .950, .3165), (.066, .931, .325))], KILAP, 6, 'bingkai'); pipa([(*(np.array(p) + [0, 0, .0015]) * [s, 1, 1], .0024) for p in (*TEPI_A, (.1640, .973, .2665), (.1565, .957, .2755), *TEPI_B[::-1])], KILAP, 6, 'bingkai')
    # column under the cover
    kulit([[(x, yy, z) for x, z in bulat([(-w, a), (w, a), (w * .9, b), (-w * .9, b)], .020, 3)] for yy, w, a, b in ((.916, .052, .144, .235), (.897, .047, .152, .290), (.870, .043, .166, .300), (.835, .042, .180, .296))], PLASTIK, 'kolom'); baut_ = putar((0, .858, .169), (0, .25, -1), [(-.003, .0055), (.002, .0050), (.002, 1e-9)], BAJA, 8, 'baut')
    K = lambda *a: np.isin(m.komp, a) & m.ada
    for s, k in ((-1, 27), (1, 28)):  # the grip of the donor, its end brought to the end of the handlebar, swept back
        Q = m.V[m.F[K(k)]].reshape(-1, 3); e = Q[np.abs(Q[:, 0]) > np.abs(Q[:, 0]).max() - .01].mean(0); a, b = np.radians(17) * s, np.radians(-1) * s
        def geser(V, e=e, s=s, a=a, b=b): d = (V - e) * [.90, .94, .94]; x, z = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a); return np.column_stack([s * .327 + x * np.cos(b) - d[:, 1] * np.sin(b), .963 + d[:, 1] * np.cos(b) + x * np.sin(b), .121 + z]) - V
        donor(m, K(k), geser, nama='gagang', mat=KARET); putar((s * .325, .963, .1215), (s, 0, -.30), [(0, .0158), (.010, .0158), (.013, .0125), (.013, 1e-9)], RANGKA, 12, 'gagang')
        kulit([[(s * x, y, z - .28 * (x - .2)) for y, z in bulat([(.928 - a, .128 - a), (.994 + a, .134 - a), (.992 + a, .176 + a), (.924 - a, .172 + a)], .012, 3)] for x, a in ((.196, -.004), (.200, 0), (.216, 0), (.221, -.004))], PLASTIK, 'saklar'); kotak((s * .208, .932, .1245), (.018, .010, .006), 6, (.62, .40, .05, .4, 0), .0015, 'saklar'); kotak((s * .2075, .9530, .1265), (.016, .012, .005), 6, KILAP, .0015, 'saklar')
        if s < 0: Lv = kurva([(-.212, .944, .205), (-.236, .942, .222), (-.272, .939, .228), (-.315, .936, .222), (-.342, .936, .214)], 3); pipa(np.column_stack([Lv, np.interp(np.arange(len(Lv)), [0, 3, 11, 12], [.0075, .0062, .0052, .0085])]), RANGKA, 7, 'tuas'); lempeng(bulat([(.170, .962), (.222, .958), (.222, .930), (.170, .926)], .006), -.205, -.232, RANGKA, .004, 'tuas')
        if s < 0 and CAKRAM: lempeng(bulat([(.166, 1.010), (.206, 1.006), (.206, .972), (.166, .976)], .005), -.214, -.258, RANGKA, .003, 'tabung_rem'); kotak((-.236, 1.011, .186), (.046, .006, .042), -6, RANGKA, .0015, 'tabung_rem')
        # mirror: rubber foot, straight stem, oval shell and glass
        c = np.array([s * .318, 1.103, .124]); n_ = np.array([-s * .20, .03, -1.]); n_ /= np.linalg.norm(n_); u = np.cross([0, 1., 0], n_); u /= np.linalg.norm(u); u = u * np.sign(u[0] * s); v = np.cross(n_, u); v = v * np.sign(v[1]); B = bulat([(-.050, .018, .020), (-.022, .037, .026), (.032, .038, .024), (.053, .012, .022), (.046, -.022, .024), (.008, -.037, .026), (-.040, -.030, .022), (-.054, -.008, .016)], .02, 3); O = lambda k_, h, d: [c + u * a + v * b + n_ * d for a, b in B * [k_, h]]
        putar((s * .183, .998, .208), (0, 1, 0), [(0, .0145), (.006, .0140), (.024, .0120), (.027, .0095), (.040, .0092), (.042, .0055)], KARET, 12, 'spion'); pipa([(s * .183, 1.036, .208, .0046), (s * .187, 1.046, .205, .0046), (*(c - u * .046 - n_ * .010 - v * .010), .0046)], RANGKA, 7, 'spion'); kulit([O(.34, .32, -.032), O(.70, .68, -.027), O(.93, .93, -.015), O(1, 1, -.003), O(1, 1, .001), O(.95, .94, .0035)], PLASTIK, 'spion'); kulit([O(.93, .91, 0), O(.92, .90, .0040)], (.50, .55, .60, .05, 1), 'cermin')
    selang([(-.208, .930, .190), (-.13, .885, .235), (-.052, .845, .29), (-.034, .74, .375)], .0040, KARET, 5); selang([(.208, .926, .180), (.12, .880, .230), (.045, .840, .29), (.030, .72, .385)], .0045, KARET, 5); selang([(.050, .60, .405), (.088, .47, .395), (.094, .35, .455), (.076, .305, .505), (.057, .290, .536)], .0036, KARET, 5)
    if not CAKRAM: selang([(-.034, .74, .375), (.020, .64, .405), (.078, .50, .396), (.096, .37, .430), (.084, .262, .505), (.060, .219, .568), (.0525, .2125, .602)], .0036, KARET, 5)
    else: selang([(-.045, .60, .405), (-.082, .50, .400), (-.092, .42, .415), (-.088, .35, .445), (-.064, .318, .480)], .0036, KARET, 5)

# ---------- front: crest, leg shield, its inner side, body with the two windows ----------
SISI_A = [(.085, .870, .270), (.081, .852, .300), (.077, .820, .334), (.073, .785, .364), (.073, .735, .391), (.082, .690, .410), (.098, .655, .406), (.117, .607, .387), (.134, .550, .369), (.142, .450, .329), (.142, .350, .280), (.134, .260, .229), (.120, .190, .154)]  # leg shield: its inner front edge and its rim, from the top to the foot
SISI_E = [(.112, .866, .262), (.148, .859, .262), (.177, .842, .266), (.194, .800, .273), (.204, .740, .292), (.208, .690, .314), (.208, .645, .307), (.206, .590, .296), (.206, .540, .282), (.208, .450, .252), (.197, .353, .222), (.186, .260, .180), (.165, .198, .144)]
LIPAT = [(.262, .853, .080), (.258, .828, .081), (.253, .795, .083), (.250, .762, .086), (.250, .718, .089), (.250, .686, .092), (.249, .645, .098), (.249, .590, .108), (.248, .540, .117), (.232, .450, .121), (.198, .353, .119), (.150, .262, .113), (.118, .203, .106)]  # where the inner side of the shield meets the body: z, y, x
BADAN = muka([*LIPAT, (.229, .639, .092), (.162, .580, .089), (.095, .518, .076), (.034, .486, .070), (-.005, .487, .072), (.104, .444, .096), (.170, .483, .103), (.222, .500, .114), (.222, .470, .115), (.208, .433, .117), (.092, .412, .102), (.169, .395, .110), (.138, .362, .107), (-.022, .420, .088), (-.060, .405, .084), (.023, .369, .092), (.066, .340, .099), (.107, .324, .108), (.104, .200, .104), (.085, .285, .102), (.10, .25, .106)])
def depan():
    G_ = lambda p: np.array(p, float); R = []
    for (y, z), a in zip(((.8725, .272), (.8690, .306), (.826, .339), (.782, .371), (.737, .398), (.696, .418), (.668, .424)), [(.084, .8700, .268), (.0815, .8585, .293), (.077, .820, .335), (.073, .785, .366), (.073, .735, .393), (.080, .694, .411), (.084, .668, .411)]): a = G_(a); M = G_((0, y, z)); u = a - M; R.append(cermin([M, M + u * .45 + [0, .0005, .0015], M + u * .80 + [0, .0015, .0040], M + u * .94 + [0, .0010, .0020], a + [0, -.001, -.004]]))
    kulitan(halusi(R, 2, 1), PERAKC, 'tutup_depan', (0, .78, .20)); R = []
    for a, e in zip(SISI_A, SISI_E): a, e = G_(a), G_(e); w = np.linalg.norm(e - a); n = np.array([.55, .05, .83]); h = .0075 * min(1, w / .09); R.append([a + [-.004, 0, -.006], a, a + (e - a) * .30 + n * h * .8, a + (e - a) * .65 + n * h, a + (e - a) * .92 + n * h * .45, e, e + [-.003, 0, -.007]])
    kulitan(halusi(R, 2, 1, (5,)), CATD, 'perisai', (0, .55, .15), sisi=(1, -1)); R = []
    for e, (z, y, x), i in zip(SISI_E, LIPAT, range(99)): e, k = G_(e) + [-.003, 0, -.007], G_((x, y, z)); d = (k - e); R.append([e, e + d * .30 + [-.002, 0, -.010], e + d * .62 + [-.003, 0, -.010], e + d * .88 + [-.001, 0, -.004], k])
    kulitan(R, CATP, 'perisai_dalam', (0, .60, .60), sisi=(1, -1))
    lub = ([(.100, .4465, .004), (.170, .4845, .012), (.216, .4975, .010), (.2215, .480, .010), (.2030, .4395, .008)], [(.093, .4115, .004), (.163, .3985, .008), (.1385, .3655, .008)])
    P = [(z, y, .0005) for z, y, x in LIPAT] + [(.100, .196, .004), (.082, .285), (.070, .322), (.050, .351), (.018, .372), (-.022, .393), (-.062, .406, .004), (-.040, .430), (-.016, .455), (-.004, .486, .003), (.034, .4855), (.095, .5175), (.162, .5795), (.229, .6385), (.2405, .686, .003), (.241, .762), (.243, .828)]
    panel(P, BADAN, CAT, .004, lub, b=.0022, h=.030, r=.02, nama='badan_depan')
    for L in lub:  # the walls of the windows run 20 mm inwards, with a raised lip round them
        p = bulat(L, .008, 3); x = BADAN(p); q = ciut(p, .004); o = ciut(p, -.0060); xo = BADAN(o); i = [*range(len(p)), 0]
        for s in (1, -1): R = [[(s * (xo[j] - .0008), o[j][1], o[j][0]) for j in i], [(s * (x[j] + .0032), (p[j][1] * .5 + o[j][1] * .5), p[j][0] * .5 + o[j][0] * .5) for j in i], [(s * (x[j] + .0016), p[j][1], p[j][0]) for j in i], [(s * (x[j] - .022), q[j][1], q[j][0]) for j in i]]; kulitan(R, CATP, 'jendela', (s * (x.mean() - .2), p[:, 1].mean(), p[:, 0].mean()))
    for s in (1, -1):
        for z, y, r in ((.107, .324, .0085), (-.020, .421, .0080)): x = float(BADAN(np.array([[z, y]]))[0]); putar((s * x, y, z), (s, 0, 0), [(-.001, r), (.0030, r), (.0044, r * .8), (.0030, r * .5), (.0030, 1e-9)], BAJA, 12, 'baut')
    lembar([[(s_ * .074, y, z) for s_ in (-1, -.3, .3, 1)] for y, z in ((.62, .30), (.50, .26), (.40, .22), (.34, .17))], HITAM, .002, 'gelap', luar=(0, .5, 0))

# ---------- column and step in one black skin, box under the seat, side covers, tail ----------
def badan():
    C = [(.196, .846), (.194, .790), (.188, .715), (.174, .655), (.152, .612), (.122, .583), (.085, .552), (.045, .523), (.010, .506), (-.040, .496), (-.088, .498), (-.128, .510), (-.151, .529), (-.155, .553), (-.139, .582), (-.117, .615), (-.105, .650), (-.100, .680)]
    K = [(.262, .852, .066), (.260, .790, .074), (.2475, .706, .0875), (.2385, .662, .0935), (.215, .6235, .0915), (.178, .592, .090), (.135, .5535, .0835), (.085, .511, .075), (.040, .488, .0705), (-.002, .486, .0715), (-.060, .494, .0785), (-.110, .501, .087), (-.165, .512, .0945), (-.200, .540, .0995), (-.225, .566, .1035), (-.250, .595, .1075), (-.270, .630, .111), (-.285, .655, .111)]; W = [.040, .042, .046, .048, .050, .051, .053, .055, .057, .060, .062, .062, .062, .062, .062, .060, .058, .056]; R = []
    for (z, y), (zs, ys, x), w in zip(C, K, W): R.append(cermin([(0, y, z), (w * .55, y, z), (w, y - .003 * 0, z * .94 + zs * .06), ((w + x) / 2 + .004, y * .62 + ys * .38, z * .62 + zs * .38), (x * .97, y * .2 + ys * .8, z * .2 + zs * .8), (x, ys, zs)]))
    kulitan(R, PLASTIK, 'pijak_tengah', (0, .42, .05), belakang=HITAM)
    [kotak((s * .016, y, z), (.030, .0032, .006), 40, HITAM, .001, 'pijak_tengah') for s in (1, -1) for y, z in ((.6435, .1655), (.6340, .1605), (.6245, .1555))]; putar((-.056, .812, .204), (-.45, .12, -1), [(-.014, .0190), (.004, .0185), (.006, .0165), (.006, .0115), (.003, .0110), (.003, 1e-9)], KROM, 18, 'kunci'); kotak((-.0585, .8125, .1985), (.0028, .015, .004), -8, HITAM, .0006, 'kunci'); [putar((s * .066, y, z), (s * .8, .2, -.6), [(-.003, .0068), (.002, .0064), (.003, .0045), (.0015, .0035), (.0015, 1e-9)], BAJA, 10, 'baut') for s in (1, -1) for y, z in ((.688, .2005),)]
    putar((0, .5015, -.060), (0, 1, 0), [(-.002, .0050), (.0012, .0046), (.0012, 1e-9)], BAJA, 8, 'baut'); kotak((0, .600, -.215), (.150, .13, .10), 0, HITAM, .01, 'gelap')
    # lower cover between step and wheel
    f = muka([(.000, .484, .078), (-.060, .492, .0845), (-.120, .5005, .0935), (-.180, .508, .103), (-.280, .524, .113), (-.360, .530, .115), (-.396, .522, .114), (-.386, .498, .117), (-.335, .455, .122), (-.290, .382, .114), (-.255, .374, .111), (-.140, .380, .099), (-.090, .397, .094), (-.040, .418, .090), (-.012, .447, .083), (-.20, .445, .122), (-.27, .45, .126), (-.11, .445, .104), (-.33, .50, .124)])
    panel([(.000, .4835, .003), (-.060, .4915), (-.120, .500), (-.180, .5075), (-.280, .5235), (-.360, .5295), (-.3965, .523, .006), (-.386, .497), (-.335, .452), (-.312, .415), (-.290, .382, .012), (-.255, .373, .012), (-.140, .380), (-.090, .397), (-.040, .419), (-.012, .449)], f, CAT, .004, b=.0030, h=.032, r=.014, nama='badan_bawah'); [putar((s * .1155, .5165, -.379), (s, 0, 0), [(-.003, .0085), (.002, .0080), (.0035, .006), (.0020, .004), (.0020, 1e-9)], BAJA, 12, 'baut') for s in (1, -1)]
    lembar([[(x, y, z) for x in (-.100, -.03, .03, .100)] for y, z in ((.53, -.385), (.45, -.335), (.38, -.285), (.33, -.255))], PLASTIK, .003, 'kolong_blk', luar=(0, .45, -.1))
    # side cover: stations from the edge of the tail lamp to the slanted front edge, each from the seat down
    Q = [[(.036, .742, -.856), (.062, .717, -.845), (.0805, .688, -.829), (.0865, .665, -.813), (.0785, .643, -.803), (.0610, .623, -.795)],
         [(.064, .7385, -.795), (.088, .712, -.787), (.0995, .688, -.779), (.1020, .662, -.771), (.0940, .634, -.764), (.0770, .614, -.757)],
         [(.0850, .7320, -.735), (.1010, .7090, -.731), (.1085, .6850, -.727), (.1095, .6560, -.722), (.1020, .6240, -.717), (.0860, .6030, -.712)],
         [(.0980, .7180, -.660), (.1090, .6990, -.658), (.1150, .6750, -.656), (.1155, .6450, -.654), (.1080, .6110, -.652), (.0930, .5900, -.650)],
         [(.1060, .7000, -.560), (.1140, .6820, -.560), (.1200, .6550, -.560), (.1225, .6220, -.560), (.1250, .5870, -.558), (.1230, .5620, -.556)],
         [(.1110, .6840, -.460), (.1170, .6650, -.461), (.1225, .6380, -.463), (.1260, .6070, -.466), (.1305, .5700, -.470), (.1315, .5400, -.474)],
         [(.1130, .6680, -.365), (.1180, .6480, -.367), (.1215, .6200, -.371), (.1225, .5900, -.376), (.1205, .5590, -.383), (.1150, .5300, -.392)],
         [(.1130, .6550, -.285), (.1175, .6330, -.291), (.1195, .6080, -.299), (.1195, .5800, -.309), (.1175, .5530, -.319), (.1135, .5275, -.329)],
         [(.1090, .5950, -.249), (.1120, .5820, -.252), (.1130, .5680, -.256), (.1130, .5530, -.261), (.1120, .5370, -.266), (.1095, .5185, -.272)],
         [(.1010, .5410, -.201), (.1035, .5350, -.202), (.1045, .5290, -.203), (.1045, .5230, -.205), (.1040, .5170, -.207), (.1030, .5110, -.209)],
         [(.0955, .5150, -.169), (.0965, .5130, -.169), (.0970, .5110, -.169), (.0970, .5095, -.169), (.0968, .5080, -.170), (.0965, .5065, -.170)]]
    kulitan(halusi(Q, 2, 2), CAT, 'badan', (0, .60, -.45), sisi=(1, -1)); [lembar([[np.array(r[-1]) * [s, 1, 1], np.array(r[-1]) * [s * .72, 1, 1] + [0, .012, 0]] for r in Q[:8]], PLASTIK, .003, 'badan_bawah', luar=(0, .72, -.5)) for s in (1, -1)]
    T = [(.036, .742, -.856, .003), (.050, .7405, -.825, .006), (.064, .7385, -.795, .008), (.075, .7355, -.765, .010), (.085, .732, -.735, .010), (.098, .718, -.660, .012)]; kulitan(halusi([cermin([(0, y + h, z), (x * .45, y + h * .95, z), (x * .84, y + h * .6, z), (x, y, z)]) for x, y, z, h in T], 1, 1), CAT, 'ekor_atas', (0, .55, -.6)); kulitan(halusi([cermin([(0, .7455, -.858), (.018, .7445, -.858), (.036, .742, -.856)]), cermin([(0, .7300, -.872), (.030, .7275, -.868), (.053, .7200, -.851)])], 2, 2), CAT, 'ekor_atas', (0, .70, -.80)); kotak((0, .655, -.60), (.15, .030, .36), 10, HITAM, .01, 'gelap')

def buntut():
    # one lens: red above, a reflector in its middle below, clear corners with amber bulbs behind ribs
    L = [(.050, .7215, -.8480, -.8640), (.066, .708, -.8410, -.8640), (.0785, .687, -.8275, -.8600), (.0845, .665, -.8125, -.8520), (.0765, .644, -.8015, -.8380), (.0600, .626, -.7940, -.8220)]; b = lambda i, u: np.array([L[i][0] * u, L[i][1], L[i][2] + (L[i][3] - L[i][2]) * (1 - abs(u) ** 2.4)])
    gr = lambda v, u, h=0: (lambda q: q + np.array([.5 * np.sign(u) * abs(u) ** 3, 0, -1]) * h)((lambda i, t: b(i, u) * (1 - t) + b(min(i + 1, 5), u) * t)(int(min(v, 4.999)), min(v, 4.999) - int(min(v, 4.999))))
    U = np.linspace(-1, 1, 15); kulitan([[gr(v, u) for u in U] for v in np.linspace(0, 5, 11)], MERAH, 'lampu_belakang', (0, .68, -.70), .003)
    for v in (1.0, 1.6): pipa([(*gr(v, u, .0006), .0011) for u in np.linspace(-.86, .86, 11)], (.44, .010, .010, .12, 0), 4, 'lampu_belakang')
    kulitan([[gr(v, u, .0022) for u in np.linspace(-k, k, 9)] for v, k in ((2.75, .50), (3.3, .47), (3.9, .40), (4.15, .36))], (.34, .010, .010, .40, 0), 'reflektor', (0, .68, -.70), .002); [putar(gr(2.45, s * .47, .001), (0, .2, -1), [(-.002, .0042), (.0008, .0040), (.0008, .0022), (-.001, .0020), (-.001, 1e-9)], HITAM, 8, 'lampu_belakang') for s in (1, -1)]
    for s in (1, -1):
        kulitan([[gr(v, s * u, .0026) for u in np.linspace(a, e, 7)] for v, a, e in ((2.35, .70, .93), (2.65, .58, .975), (3.2, .52, .98), (3.8, .54, .975), (4.3, .60, .96), (4.6, .68, .92))], (.46, .47, .48, .12, .30), 'sein', (0, .68, -.70), .002); [pipa([(*gr(v, s * u, .0034), .0010) for v in (2.7, 3.2, 3.7, 4.2)], (.74, .76, .78, .10, .1), 4, 'sein') for u in (.66, .74, .82, .90)]; c = gr(3.35, s * .76, .0026); putar(c, (s * .5, 0, -1), [(-.002, .0095), (.0022, .0078), (.0034, .0050), (.0038, 1e-9)], AMBER, 12, 'sein')
    # rear mudguard with the holder of the plate
    M = [((-.740, .618), (-.700, .600), .060), ((-.795, .590), (-.735, .565), .060), ((-.825, .545), (-.770, .520), .0595), ((-.850, .495), (-.800, .472), .058), ((-.882, .447), (-.840, .430), .057), ((-.912, .408), (-.878, .398), .052), ((-.938, .380), (-.912, .370), .048), ((-.952, .354), (-.932, .348), .040)]; R = []
    for (z, y), (zi, yi), w in M: R.append(cermin([(0, y + .002, z - .002), (w * .45, y + .001, z - .001), (w * .84, y, z), (w * .98, y * .65 + yi * .35, z * .65 + zi * .35), (w, yi, zi)]))
    kulitan(halusi(R, 2, 1), PLASTIK, 'spatbor_blk', (0, .55, -.60)); kotak((0, .610, -.795), (.100, .034, .030), -14, PLASTIK, .004, 'pelat'); lembar([[(x, y, z) for x in (-.060, .060)] for y, z in ((.598, -.824), (.540, -.850), (.478, -.882))], PLASTIK, .003, 'pelat', luar=(0, .54, -.7)); [putar((s * .0605, .565, -.755), (s, 0, 0), [(-.002, .0095), (.004, .0090), (.005, .006), (.004, .0035), (.004, 1e-9)], BAJA, 12, 'baut') for s in (1, -1)]
    lembar([[(x, y, z) for x in (-.060, -.02, .02, .060)] for z, y in ((-.705, .600), (-.62, .594), (-.53, .585), (-.43, .552), (-.36, .495), (-.315, .42), (-.290, .35))], PLASTIK, .004, 'kolong_blk', luar=(0, .30, -.60))
    # grab rail: flat chromed tubes along the seat that rise behind it, joined by a black rubber grip
    for s in (1, -1):
        g = kurva([(.150, .682, -.466), (.150, .690, -.530), (.149, .697, -.600), (.145, .705, -.665), (.136, .722, -.718), (.121, .748, -.762), (.104, .772, -.798), (.088, .788, -.826)], 2); d = np.gradient(g, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; R = []
        for p, t in zip(g, d): w = np.cross(t, [0, 1., 0]); w /= np.linalg.norm(w); v = np.cross(w, t); v *= np.sign(v[1]); R.append([(p + w * a + v * b_) * [s, 1, 1] for a, b_ in [(.0072 * np.sign(np.cos(q)) * abs(np.cos(q)) ** .7, .0120 * np.sign(np.sin(q)) * abs(np.sin(q)) ** .7) for q in np.arange(10) * np.pi / 5]])
        kulit(R, KROM, 'behel'); [pipa([(s * .147, y, z, .0062), (s * .108, y - .006, z + .004, .0062)], KROM, 8, 'behel') for y, z in ((.690, -.520), (.707, -.672))]
    pipa([(*p, r) for p, r in zip(kurva([(.0895, .7865, -.8235), (.064, .7965, -.8420), (.030, .8015, -.8510), (0, .8025, -.8530), (-.030, .8015, -.8510), (-.064, .7965, -.8420), (-.0895, .7865, -.8235)], 2), (.0120, .0140, .0135, .0140, .0135, .0140, .0135, .0140, .0135, .0140, .0135, .0140, .0120))], KARET, 12, 'behel')

def jok():
    top = garis([(-.806, .760), (-.802, .778), (-.790, .791), (-.755, .801), (-.69, .8045), (-.60, .8020), (-.52, .7970), (-.45, .7850), (-.38, .7670), (-.32, .7530), (-.26, .7460), (-.19, .7430), (-.135, .7410), (-.105, .7330), (-.085, .7170), (-.074, .6980), (-.069, .6820)]); bot = garis([(-.806, .752), (-.790, .742), (-.75, .731), (-.68, .720), (-.58, .701), (-.48, .684), (-.38, .670), (-.28, .661), (-.17, .660), (-.12, .664), (-.085, .670), (-.069, .676)]); wid = garis([(-.806, .040), (-.798, .060), (-.775, .080), (-.73, .096), (-.66, .107), (-.56, .117), (-.46, .124), (-.37, .127), (-.28, .124), (-.20, .114), (-.14, .098), (-.11, .084), (-.085, .064), (-.075, .048), (-.069, .034)])
    zz = [-.806, -.802, -.792, -.775, -.745, -.70, -.64, -.58, -.52, -.47, -.43, -.39, -.35, -.31, -.26, -.21, -.17, -.14, -.118, -.100, -.088, -.079, -.073, -.069]; a = np.radians([-90, -20, 2, 16, 32, 50, 68, 90]); a = np.r_[a, np.pi - a[-2:0:-1]]; R = []
    for z in zz: t, b, w = top(z), bot(z), wid(z); c = b + .40 * (t - b); sn, cs = np.sin(a), np.cos(a); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.7), c - (c - b) * np.abs(sn) ** .55); x = w * np.sign(cs) * np.abs(cs) ** (2 / 2.7) * np.where(sn < 0, .985, 1); x[np.abs(cs) < 1e-9] = 0; R.append(np.column_stack([x, y, np.full(len(a), z)]))
    p = kulit(R, JOK, 'jok'); n = len(a); s = np.array([np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:8], axis=0), axis=1))] for r in R]); s = np.array([np.r_[q, q[6:0:-1]] for q in s]); p['UV'][:len(zz) * n] = petak('jok', np.repeat(np.array(zz) + .806, n), s.ravel(), 510); p['UV'][len(zz) * n:] = petak('jok', [0, .737], [0, 0], 510)
    lembar([[(-w, y, z), (0, y + .004, z), (w, y, z)] for z, y, w in ((-.74, .733, .078), (-.56, .697, .104), (-.34, .664, .112), (-.11, .664, .070))], PLASTIK, .008, 'jok', luar=(0, .9, -.4))

# ---------- swing arm, chain case, shock absorbers, brackets with the passenger's pegs, stands, pedals ----------
def rangka():
    lempeng(bulat([(-.235, .360), (-.160, .390), (-.100, .375), (-.100, .250), (-.160, .205), (-.235, .215), (-.250, .29)], .015), -.066, .040, RANGKA, .006, 'rangka'); kotak((0, .435, -.13), (.13, .07, .20), 0, HITAM, .01, 'gelap')
    for s in (1, -1): X.pita([(-.200, .322, -.200, .276, s * .088), (-.32, .316, -.32, .270, s * .090), (-.48, .310, -.48, .264, s * .092), (-.575, .309, -.575, .260, s * .094), (-.650, .304, -.650, .270, s * .094)], .020, COR2, .004, nama='lengan'); putar((s * .094, *AB), (s, 0, 0), [(0, .0145), (.004, .0145), (.004, .0105), (.012, .0100), (.012, 1e-9)], BAJA, 6, 'mur'); lempeng(bulat([(-.645, .298), (-.572, .302), (-.572, .272), (-.645, .276)], .004), s * .0935, s * .0965, ALU, .001, 'setelan'); pipa([(s * .095, .287, -.635, .0045), (s * .095, .287, -.668, .0040)], BAJA, 6, 'setelan')
    # the full chain case: a broad silver shell in two halves, its rubber plug, screws
    P = bulat([(-.165, .365), (-.210, .381), (-.380, .393), (-.560, .395), (-.628, .386), (-.672, .358), (-.697, .310), (-.700, .268), (-.690, .226), (-.655, .199), (-.600, .190), (-.480, .190), (-.324, .196), (-.200, .212), (-.165, .250)], .026, 3); lempeng(P, .030, .060, COR2, .004, 'rumah_rantai'); lempeng(ciut(P, -.004), .0590, .0625, COR2, .0012, 'rumah_rantai'); lempeng(ciut(P, .004), .0615, .0800, COR2, .007, 'rumah_rantai', False)
    putar((.0795, .236, -.350), (1, 0, 0), [(-.002, .0185), (.0012, .0180), (.0016, .0135), (.0040, .0125), (.0055, .0090), (.0060, 1e-9)], RANGKA, 20, 'sumbat'); lempeng(bulat([(-.668, .300), (-.560, .298), (-.560, .276), (-.668, .274)], .008), .0795, .0805, HITAM, .0003, 'rumah_rantai', False); baut([(.0800, .375, -.236), (.0800, .352, -.640), (.0800, .214, -.560), (.0800, .222, -.255)], .0060, BAJA, .004)
    for s in (1, -1):
        # shock: a long chromed cover over the spring, silver foot
        A, B = np.array([s * .1035, .556, -.502]), np.array([s * .109, .333, -.571]); q = lambda t, r: (*(A + (B - A) * t), r); pipa([q(-.03, .014), q(.0, .0215), q(.02, .0230), q(.655, .0230), q(.668, .0205), q(.668, .016)], KROM, 16, 'peredam'); pipa([q(.655, .0170), q(.72, .0170), q(.84, .0140), q(.91, .0125), q(.985, .0125)], COR2, 12, 'peredam'); putar(B - [s * .014, 0, 0], (s, 0, 0), [(0, .0165), (.022, .0165), (.024, .0110), (.030, .0105), (.032, .0080), (.032, 1e-9)], COR2, 14, 'peredam'); putar(B + [s * .0165, 0, 0], (s, 0, 0), [(0, .0092), (.006, .0088), (.006, 1e-9)], BAJA, 6, 'peredam'); putar(A - [s * .014, 0, 0], (s, 0, 0), [(0, .0145), (.018, .0145), (.018, 1e-9)], RANGKA, 10, 'peredam')
        # bracket: a cast silver plate from the engine back to the passenger's peg, with a long hollow
        P = bulat([(-.150, .352, .010), (-.180, .368, .010), (-.236, .371, .012), (-.262, .352, .012), (-.330, .345, .03), (-.428, .345, .010), (-.446, .334, .010), (-.444, .312, .010), (-.418, .304, .010), (-.340, .296, .02), (-.262, .272, .02), (-.215, .248, .012), (-.178, .244, .012), (-.152, .270, .01)], .01); xa, xb = (.084, .104) if s > 0 else (.098, .116); lempeng(P, s * xa, s * xb, COR2, .004, 'penyangga'); lempeng(bulat([(-.262, .334), (-.410, .331), (-.418, .320), (-.340, .312), (-.272, .297), (-.248, .306)], .006), s * (xb - .0002), s * (xb + .0006), (.20, .205, .215, .5, .5), .0002, 'penyangga', False); lempeng(bulat([(-.258, .318), (-.400, .326), (-.400, .320), (-.268, .305)], .002), s * xb, s * (xb + .0032), COR2, .0012, 'penyangga', False)
        putar((s * xb, .325, -.196), (s, 0, 0), [(-.001, .0135), (.003, .0130), (.003, .0090), (.006, .0085), (.006, 1e-9)], BAJA, 12, 'mur'); putar((s * xb, .320, -.424), (s, 0, 0), [(-.004, .0155), (.010, .0150), (.012, .0110), (.012, 1e-9)], COR2, 14, 'penyangga')
        # passenger's peg, folded out: a thick ribbed block
        kotak((s * (xb + .020), .321, -.424), (.026, .022, .026), 0, COR2, .003, 'pijakan_belakang'); V = np.array([[s * (xb + .030), .322, -.424], [s * (xb + .132), .329, -.418]]); K = bulat([(-.0165, -.020), (.0165, -.020), (.0165, .020), (-.0165, .020)], .007, 3); kulit([[V[0] + (V[1] - V[0]) * t + [0, a * k, b * k] for a, b in K] for t, k in ((0, .86), (.05, .95), (.94, .95), (1, .82))], KARET, 'pijakan_belakang'); [kulit([[V[0] + (V[1] - V[0]) * (t + e) + [0, a * k, b * k] for a, b in K] for e, k in ((-.018, .94), (-.008, 1.08), (.008, 1.08), (.018, .94))], KARET, 'pijakan_belakang') for t in np.linspace(.12, .90, 7)]
        # rider's peg on a bar under the engine
        pipa([(s * .070, .206, -.085, .010), (s * .112, .214, -.078, .010), (s * .146, .252, -.066, .010), (s * .166, .271, -.064, .010)], RANGKA, 8, 'pijakan'); pipa([(s * .164, .2720, -.064, .0120), (s * .168, .2722, -.064, .0175), (s * .268, .2800, -.064, .0165), (s * .276, .2806, -.064, .0120)], KARET, 12, 'pijakan'); [putar((s * h, .2722 + (h - .168) * .078, -.064), (s, .078, 0), [(0, .0172), (.002, .0192), (.005, .0172)], KARET, 12, 'pijakan') for h in np.linspace(.176, .258, 8)]
    # on the right the bracket ends in an open ring
    pipa([(*p, .0048) for p in ((-.112, .338, -.420), (-.116, .372, -.446), (-.118, .392, -.484), (-.118, .391, -.514), (-.117, .376, -.520), (-.114, .350, -.494), (-.110, .318, -.452))], COR2, 8, 'penyangga')
    pipa([(-.094, *AB, .0075), (.096, *AB, .0075)], BAJA, 8, 'as'); kotak((0, .288, -.290), (.160, .040, .035), 0, RANGKA, .004, 'lengan'); pipa([(-.104, .325, -.196, .009), (.092, .325, -.196, .009)], RANGKA, 8, 'rangka')
    # stands, folded for the ride, with the spring
    pipa([(-.10, .192, -.200, .010), (.10, .192, -.200, .010)], RANGKA, 8, 'standar')
    for s in (1, -1): pipa([(s * .070, .192, -.200, .0110), (s * .074, .170, -.300, .0100), (s * .078, .160, -.405, .0100)], RANGKA, 8, 'standar'); kotak((s * .080, .157, -.416), (.034, .010, .030), 8, RANGKA, .002, 'standar')
    lempeng(bulat([(-.215, .205), (-.215, .165), (-.300, .150), (-.300, .172)], .006), -.030, .030, RANGKA, .002, 'standar'); pipa([(.100, .203, -.130, .0085), (.106, .184, -.220, .0078), (.109, .174, -.330, .0070), (.118, .178, -.358, .0070)], RANGKA, 7, 'standar'); t = np.linspace(0, 1, 46); pipa(np.column_stack([-.062 - .006 * t + .0058 * np.cos(t * 9 * 2 * np.pi), .216 - .038 * t + .0058 * np.sin(t * 9 * 2 * np.pi), -.235 - .105 * t, np.full(46, .0013)]), ALU, 4, 'per')
    # brake pedal on the right, shift lever on the left with a pad for the toe and one for the heel
    P = kurva([(-.096, .196, -.140), (-.116, .172, -.085), (-.144, .164, -.010), (-.166, .172, .055), (-.172, .202, .082), (-.172, .224, .078)], 3); pipa(np.column_stack([P, np.full(len(P), .0066)]), KROM, 8, 'pedal'); kotak((-.172, .231, .070), (.050, .010, .038), -8, KROM, .003, 'pedal'); [kotak((-.172, .2370, .070 + a), (.044, .003, .004), -8, BAJA, .0008, 'pedal') for a in (-.012, -.004, .004, .012)]
    P = kurva([(.152, .234, .070), (.146, .220, .045), (.136, .218, .005), (.130, .222, -.040), (.134, .222, -.095), (.142, .234, -.140), (.150, .252, -.162)], 3); pipa(np.column_stack([P, np.full(len(P), .0060)]), KROM, 7, 'pedal'); putar((.100, .222, -.041), (1, 0, 0), [(0, .009), (.026, .009), (.028, .012), (.036, .012), (.036, 1e-9)], BAJA, 10, 'pedal')
    for y, z, l in ((.240, .070, .050), (.256, -.166, .034)): kotak((.152, y, z), (.038, .009, l), -6, KROM, .003, 'pedal'); [kotak((.152, y + .0052, z + a * l), (.030, .002, .004), -6, BAJA, .0006, 'pedal') for a in (-.28, 0, .28)]

def mesin():  # the engine of tools/suprax.py, moved back to its place in this frame; over the gearbox sprocket a smooth cover that runs on into the chain case
    i0 = len(out); S.mesin()
    for p in out[i0:]: p['V'] = p['V'] + [0, -.003, -.045]
    P = bulat([(-.075, .385), (-.150, .385), (-.182, .362), (-.186, .300), (-.172, .240), (-.075, .236)], .018, 3); lempeng(P, .070, .0935, COR2, .007, 'tutup_gir', False)

def knalpot():
    P = kurva([(-.026, .269, .161), (-.034, .240, .172), (-.054, .208, .160), (-.082, .192, .110), (-.112, .187, .030), (-.134, .190, -.050), (-.148, .199, -.130), (-.160, .214, -.200)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 21], [.0125, .0150])]), KROM, 12, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(-.004, .024), (.004, .024), (.006, .015)], BAJA, 10, 'pipa_knalpot'); putar((-.156, .2085, -.176), (-.16, .20, -1), [(-.012, .0165), (-.010, .0195), (.010, .0195), (.012, .0165)], KROM, 14, 'klem')['lepas'] = 1; kotak((-.156, .186, -.176), (.014, .014, .012), 0, BAJA, .002, 'klem')['lepas'] = 1
    d = SB - SA; l = np.linalg.norm(d); d = d / l; u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u = u * np.sign(-u[0]); v = np.cross(u, d); v *= np.sign(v[1]); ring = lambda t, r, n=26, k=1.: [SA + d * t + (u * np.cos(a) + v * np.sin(a) * k) * r for a in np.arange(n) * 2 * np.pi / n]; r_ = lambda t: float(np.interp(t, [-.03, .0, .04, .09, .14, .58], [.0165, .0215, .0285, .0375, .0425, .0450]))
    kulit([ring(t, r_(t)) for t in (-.030, -.015, 0, .02, .04, .065, .09, .115, .14, .25, .40, l - .012)] + [ring(l - .004, .0448), ring(l, .0425)], SENYAP, 'knalpot')['lepas'] = 1; putar(SB - d * .002, d, [(0, .0405), (.006, .0395), (.012, .0330), (.013, .0150), (.022, .0140), (.022, .0105), (.014, .0100), (.014, 1e-9)], RANGKA, 20, 'knalpot')['lepas'] = 1
    # shield: a shell over the outer and upper side, notched at the rear, a dark slot across its middle, screws
    f = lambda t, a, h: SA + d * t + (u * np.cos(a) + v * np.sin(a)) * (r_(t) + h); W = np.radians([-46, -38, -10, 20, 50, 80, 106, 114])
    for a0, a1 in ((.085, .300), (.335, .545)):
        T = np.linspace(a0, a1, 6); miring = lambda t, a: t + (.045 * (a - .6) if (a0 > .3) == (t < (a0 + a1) / 2) else (.030 * (a - .6) if a0 > .3 else 0)) * (1 - min(1, min(abs(t - a0), abs(t - a1)) / .08)); p = lembar([[f(miring(t, a), a, .0005 if i in (0, 7) else .0060) for i, a in enumerate(W)] for t in T], SENYAP, .0015, 'pelindung', luar=SA + d * (a0 + a1) / 2); p['lepas'] = 1
    lembar([[f(t + .045 * (a - .6), a, .0026) for a in np.linspace(W[1], W[-2], 15)] for t in (.292, .318, .344)], HITAM, .0006, 'pelindung', luar=SA + d * .31)['lepas'] = 1
    for t, a in ((.118, .12), (.475, .12)): putar(f(t, a, .0055), u * np.cos(a) + v * np.sin(a), [(0, .0098), (.0028, .0096), (.0028, .0066), (.0060, .0062), (.0060, 1e-9)], BAJA, 12, 'pelindung')['lepas'] = 1
    lempeng(bulat([(-.445, .322), (-.405, .322), (-.395, .285), (-.455, .285)], .005), -.112, -.150, COR, .003, 'gantungan')['lepas'] = 1

def bangun():
    m = Motor('mxking'); G.roda(AD, .276, .0300, 0, 'roda_depan', 8, (.023, .0435), (-.028, .0435)) if CAKRAM else G.roda(AD, .276, .0300, 0, 'roda_depan', 8, (.0205, .0668), (-.0205, .0668)); rem(); G.roda(AB, .287, .0345, .104, 'roda_belakang', 0, (.0235, .0655), (-.0335, .0685)); garpu(); kepala(m); depan(); badan(); buntut(); jok(); rangka(); mesin(); knalpot()

# ---------- colour, wear and picture ----------
def ubin(P, n, a=6):  # a part laid flat into a place of the picture: [x0, y0, x1, y1] in pixels, seen from its broadest side
    x0, y0, x1, y1 = n; h = np.ptp(P, 0); k = int(h.argmin()); s = np.column_stack([P[:, 2], -P[:, 1]] if k == 0 else [P[:, 2], P[:, 0]] if k == 1 else [P[:, 0], -P[:, 1]]); s = s - s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(700, (x1 - x0 - 2 * a) / h[0], (y1 - y0 - 2 * a) / h[1]); return (s * m + [x0 + a, y0 + a]) / NP
def aus(L):  # the wear of tools/suprax.py; the silver plastic and the inner panels, which that one does not know, get theirs here
    b = np.column_stack([L['C'][:, :3], L['RM']]); sama = lambda *ms: np.any([np.abs(b - np.array(m)).max(1) < 2e-3 for m in ms], axis=0); pk, dl = sama(PERAKC, KAKI), sama(CATP, CATD); U0 = L['UV'].copy(); L['_u'] = U0; L['_s'] = pk * 1. + dl * 2.; L = S.aus(L)
    u, s = L.pop('_u'), L.pop('_s'); V, N, C, RM = L['V'], L['N'], L['C'], L['RM']; pk, dl = s == 1, s == 2; q = pk | dl; L['UV'][q] = u[q]; n1, n2 = derau(V, .070), derau(V, .020); DEBU = np.array([.185, .150, .108]); y = V[:, 1]; W, K, M = C[:, :3].copy(), RM[:, 0].copy(), RM[:, 1].copy()
    _campur(W, K, M, pk, .10 * n1 + .25 * landai(.55, .2, y) * n1, (.25, .245, .235), .46, .4); _campur(W, K, M, pk, landai(.55, .2, y) * (.25 + .4 * n2), DEBU, .7, .2); _campur(W, K, M, dl, landai(.50, .18, y) * (.3 + .5 * n1) * .30 * DASAR, DEBU * 2, None, None)
    C[q, :3] = W[q] / DASAR; RM[q] = np.column_stack([K, M])[q]; return L

def gambar():  # the picture of tools/suprax.py with its paint, dial and seat drawn anew
    im0 = S.gambar(); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); A = lin(im0); g = np.random.default_rng(2002); k = 4
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    # paint: blue with sweeps of my own, no words
    x0, y0, x1, y1 = S.PETAK['cat']; h, w = y1 - y0, x1 - x0; im = Image.new('RGB', (w * k, h * k), WARNA['biru']); d = ImageDraw.Draw(im); q = lambda P: [((4 + (z - S.ZP) * S.SKALA) * k, (4 + (S.YP - y) * S.SKALA) * k) for z, y in P]
    for c, atas_, bawah_ in LIVERI: a, b = (kurva(P, 8) for P in (atas_, bawah_)); d.polygon(q(np.vstack([a, b[::-1]])), fill=WARNA[c])
    A[y0:y1, x0:x1] = lin(im.resize((w, h), Image.LANCZOS)) * (A[y0:y1, x0:x1] / DASAR)
    x0, y0, x1, y1 = DEPAN; h, w = y1 - y0, x1 - x0; im = Image.new('RGB', (w * k, h * k), WARNA['biru']); d = ImageDraw.Draw(im); tepi = lambda y, f: (lambda a, e: a + (e - a) * f)(*(np.interp(y, [p[1] for p in L[::-1]], [p[0] for p in L[::-1]]) for L in (SISI_A, SISI_E)))  # height and share of the width
    for c, L in (('putih', [(.846, .16), (.846, .50), (.828, .70), (.770, .50), (.715, .24), (.690, .06), (.690, -.3), (.846, -.3)]), ('hitam', [(.846, .12), (.846, .46), (.775, .24), (.712, .04), (.712, -.06), (.775, .02)]), ('kuning', [(.846, .18), (.846, .38), (.775, .185), (.720, .02), (.720, -.02), (.775, .07)]), ('hitam', [(.822, .74), (.768, .55), (.712, .30), (.684, .10), (.688, .06), (.715, .24), (.772, .49)]), ('jingga', [(.812, .79), (.762, .61), (.706, .36), (.672, .10), (.681, .10), (.711, .31), (.767, .55)])): d.polygon([((a - x0) * k, (b - y0) * k) for y, f in L for a, b in [petak_depan(tepi(y, f), y)]], fill=WARNA[c])
    A[y0:y1, x0:x1] = lin(im.resize((w, h), Image.LANCZOS)) * np.clip(np.exp(.030 * bising(h, w, 24) + .022 * bising(h, w, 3)) * (1 + .25 * np.clip(bising(h, w, 2) - 2.2, 0, 1)), .5, 1.6)[..., None]
    for (x0, y0, x1, y1), c in ((BIRU, lin(np.array([[WARNA['biru']]]))), (PERAKP, DASAR)): h, w = y1 - y0, x1 - x0; r = np.exp(.030 * bising(h, w, 24) + .022 * bising(h, w, 3)) * (1 + .22 * np.clip(bising(h, w, 2) - 2.2, 0, 1)); A[y0:y1, x0:x1] = np.clip(r, .5, 1.6)[..., None] * c
    # dial: an arc for the speed over the whole width, lamps for the gears on top, violet crescents with the arrows at both ends, an orange ring and hand, the gauge for the fuel at the bottom
    x0, y0, x1, y1 = S.PETAK['jam']; k = 5; m = 1160 * k; im = Image.new('RGB', ((x1 - x0) * k, round((y1 - y0) * k * 1160 / 940)), (52, 64, 78)); d = ImageDraw.Draw(im); q = lambda a, b: (4 * k + (a + .090) * m, 4 * k * 1160 / 940 + (.062 - b) * m); ft = lambda s: ImageFont.load_default(s); PT, OR = (232, 234, 232), (246, 118, 22)
    c = np.array([0, -.010]); el = lambda v, r: c + np.array([np.sin(v) * r * 1.10, np.cos(v) * r]); busur = lambda a, b, r0, r1, n=40: [q(*el(t, r0)) for t in np.linspace(a, b, n)] + [q(*el(t, r1)) for t in np.linspace(b, a, n)]; sud = lambda v: np.radians(-118 + v / 160 * 236)
    d.polygon(busur(sud(0) - .05, sud(160) + .05, .0265, .0455), fill=(66, 80, 94)); d.polygon(busur(sud(0), sud(160), .0238, .0250), fill=OR); d.polygon(busur(sud(0), sud(160), .0447, .0455), fill=PT)
    for v in range(0, 161, 5): d.line([q(*el(sud(v), .0405 if v % 20 == 0 else .0425)), q(*el(sud(v), .0450))], fill=PT, width=11 if v % 20 == 0 else 5)
    for v in range(0, 161, 20): d.text(q(*el(sud(v), .0340)), str(v), font=ft(46), fill=PT, anchor='mm', stroke_width=2, stroke_fill=PT)
    for s in (-1, 1): P = [(s * (.0575 + .0215 * np.cos(t) ** .8), .002 + .030 * np.sin(t)) for t in np.linspace(-1.45, 1.45, 24)] + [(s * (.0565 + .0070 * np.cos(t)), .002 + .027 * np.sin(t)) for t in np.linspace(1.45, -1.45, 24)]; d.polygon([q(*p) for p in P], fill=(92, 62, 150)); z = s * .0712; d.polygon([q(z + s * .0058, .002), q(z - s * .0005, .0085), q(z - s * .0005, .0045), q(z - s * .0050, .0045), q(z - s * .0050, -.0005), q(z - s * .0005, -.0005), q(z - s * .0005, -.0045)], fill=(40, 120, 62))
    for i, t in enumerate('N1234'): x = -.030 + .015 * i; yy = .0475 - .0016 * abs(i - 2) ** 2 * .5; d.rounded_rectangle((*q(x - .0052, yy + .0038), *q(x + .0052, yy - .0038)), 10, fill=(38, 84, 50) if t == 'N' else (58, 62, 70)); d.text(q(x, yy), t, font=ft(38), fill=PT, anchor='mm')
    d.text(q(0, .0085), 'km/h', font=ft(30), fill=(170, 172, 172), anchor='mm'); d.rectangle((*q(-.0125, -.0185), *q(.0125, -.0265)), fill=(226, 226, 220)); [d.text(q(-.0100 + i * .0050, -.0225), t, font=ft(42), fill=(16, 16, 18), anchor='mm') for i, t in enumerate('20418')]
    f = np.array([0, -.0520]); [d.line([q(*(f + [np.sin(t) * .0165, np.cos(t) * .0125])), q(*(f + [np.sin(t) * .0200, np.cos(t) * .0155]))], fill=PT if t > -1 else (220, 50, 40), width=10) for t in np.linspace(-1.1, 1.1, 5)]; d.text(q(-.0245, -.0450), 'E', font=ft(38), fill=(226, 70, 56), anchor='mm'); d.text(q(.0245, -.0450), 'F', font=ft(38), fill=PT, anchor='mm'); d.line([q(*f), q(f[0] + .0085, f[1] + .0140)], fill=OR, width=9)
    u = el(sud(2), .0385); d.line([q(*(c - (u - c) * .16)), q(*u)], fill=OR, width=16); d.ellipse((*q(c[0] - .0062, c[1] + .0062), *q(c[0] + .0062, c[1] - .0062)), fill=(24, 24, 27), outline=(70, 70, 74), width=4); A[y0:y1, x0:x1] = lin(im.resize((x1 - x0, y1 - y0), Image.LANCZOS))
    # seat: grain, a seam along the side and one across between rider and passenger
    x0, y0, x1, y1 = S.PETAK['jok']; h, w = y1 - y0, x1 - x0; im = Image.new('L', (w * 4, h * 4), 0); d = ImageDraw.Draw(im); q = lambda z, s: ((4 + (z + .806) * 510) * 4, (4 + s * 510) * 4); [d.line([q(*p) for p in kurva(P, 6)], fill=255, width=6, joint='curve') for P in ([(-.79, .050), (-.70, .078), (-.55, .088), (-.40, .084), (-.25, .070), (-.12, .050), (-.08, .035)], [(-.455, .085), (-.440, .120), (-.425, .155), (-.420, .235)])]
    c = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255; r = np.exp(.10 * bising(h, w, 2) + .07 * bising(h, w, 18)) * (1 - .62 * c) + .55 * np.roll(c, 1, 0) * (1 - c); A[y0:y1, x0:x1] = DASAR * np.clip(r, .2, 3)[..., None]
    A = np.clip(A, 0, 1); return Image.fromarray(np.round(255 * np.where(A <= .0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out:
        k = len(p['V']); W = np.tile(p['mat'], (k, 1)).astype(float) if isinstance(p['mat'], tuple) else np.array(p['mat'], float); U = np.array(p['UV'], float)
        for ms, t in (((CATP,), BIRU), ((PERAKC, KAKI), PERAKP)):
            s = np.any([np.abs(W - np.array(m)).max(1) < 1e-6 for m in ms], axis=0)
            if s.any(): U[s] = ubin(np.asarray(p['V'])[s], t)
        s = np.abs(W - np.array(CATD)).max(1) < 1e-6; U[s] = np.column_stack(petak_depan(np.asarray(p['V'])[s, 0], np.asarray(p['V'])[s, 1])) / NP
        V.append(p['V']); UV.append(U); C.append(np.column_stack([W[:, :3], np.ones(k)])); RM.append(W[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    L = aus(L); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_kirana', [L], gambar(), size); print('p_kirana:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: L_ = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in L_])
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f} {np.arctan(a):.3f} rad', k, q)

if __name__ == '__main__': bangun(); simpan()

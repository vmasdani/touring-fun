# Builds the "Neo Retro 155 Cafe" (jalan-desa/assets/models/p_xsrcafe.glb and .jpg): a cafe racer of our own design, made by stripping down the bike of tools/xsr.py.
# No production model and no photographs behind it. Needs nothing outside the repository.
#
#   python -P tools/xsrcafe.py  and then  python -P tools/cat_motor.py xsrcafe      (--daftar, --miring, --potong as in the other builders)
#
# bangun() of tools/xsr.py builds the whole bike; its functions for tail and tank are replaced here first (xsr.py itself is not changed and writes the same files as before).
# buang() then takes out what a cafe racer does not have: wide bar with risers, tall mirrors, both long mudguards, the pillion pegs with their hangers.
# New here: clip-ons under the top yoke, round mirrors at the bar ends, the ribbed saddle for one, the hump, the loop of the frame below it, two short mudguards, tail lamp, plate holder.
# From the donor p_naked.glb (CC BY 4.0) come the same small parts as on the xsr. The wear is that of tools/zx6r.py (patches of the picture, dust, rubbed edges).
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, zx6r as Z
from cbr import TAMBALAN, bising, awan, tambal
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, PLASTIK, RANGKA, MESIN, KARET, ALU, BAJA, KILAP, AMBER, MERAH

AD, AB = X.AD, X.AB
CAT = (1., 1., 1., .27, .06)  # the paint; its colours are in the picture. Nothing else has this pair of roughness and metalness, tools/cat/xsrcafe.json asks for it
KULIT, SIKAT = (.150, .058, .022, .52, 0), (.50, .50, .51, .34, .85)  # saddle leather; brushed aluminium of the mudguards
BERGAMBAR, BUTA = {'tangki', 'buritan'}, {'cermin', 'jam', 'jarum', 'celah', 'lampu', 'lampu_belakang'}  # parts that show the livery; parts in plain colour without wear
PETAK, PX = dict(tangki=(382, 516, .290), buritan=(6, 516, -.500)), 1000  # the livery in the picture: left and upper edge (pixels), z at the left edge (it runs to the rear); pixels to a metre
G = lambda y: AD[1] - .012 - .455 * (y - AD[0])  # z of the fork legs

# ---------- the grips on their clip-ons ----------
P0, P1 = np.array([.35, 1.0276, .256]), np.array([.318, .8900, .318])  # middle of the left grip on the xsr and here
D0, D1 = np.array([.105, -.005, -.046]), np.array([.25, -.026, -.094]); D0, D1 = D0 / np.linalg.norm(D0), D1 / np.linalg.norm(D1)  # outward along the bar
def putaran(a, b, guling=0.):  # the turn that takes direction a to b, then a roll about b (degrees, the levers go down)
    v, c = np.cross(a, b), a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / (1 + c); t = np.radians(guling); K = np.array([[0, -b[2], b[1]], [b[2], 0, -b[0]], [-b[1], b[0], 0]]); return (np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K) @ R
RG = putaran(D0, D1, 9)
def pindah(V): s = np.where(V[:, :1] < 0, -1., 1.) * [1, 0, 0] + [0, 1, 1]; return ((V * s - P0) @ RG.T + P1) * s
def cermin(P, s): return [(s * p[0], *p[1:]) for p in P]

def buang():
    def keluar(p):
        n, V = p['name'], p['V']; lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2
        return n in ('spion', 'cermin', 'ujung_stang', 'spatbor', 'pijakan_belakang') or (n == 'stang' and hi[0] - lo[0] > .7 and len(V) < 400) or (n == 'dudukan' and p['roda'] is None) \
            or (n == 'pipa' and -.49 < lo[2] < -.445 and lo[1] < .48) or (n == 'kotak' and c[1] > .955) or (n == 'kotak' and abs(c[2] + .47) < .02 and abs(c[1] - .40) < .02) \
            or (n == 'bubut' and c[1] > 1.0) or (n == 'selang' and hi[1] > .97)
    S = [p for p in out if keluar(p)]; out[:] = [p for p in out if not any(p is q for q in S)]; return S

def kemudi():
    p, = [p for p in out if p['name'] == 'stang']; p['V'] = pindah(p['V'])
    for s in (1, -1):
        a, b = P1 - D1 * ((P1[0] - .118) / D1[0]), P1 + D1 * .064; b2 = b + D1 * .016; pipa(cermin([(*a, .0111), (*b, .0111)], s), RANGKA, 10, 'stang')
        yy = .912; d = np.array([0, 1, -.455]); c = np.array([s * .1, yy, G(yy)]); putar(c, d, [(-.017, .0245), (-.017, .031), (-.015, .0325), (.012, .0325), (.014, .031), (.014, .0245)], MESIN, 18, 'klem')  # the clamp round the fork leg, a lug towards the tube
        kulit([[(s * (x + u * .001), y + e, z) for u, e, z in ((0, -.013, a[2] - .016), (0, .013, a[2] - .016), (0, .013, a[2] + .012), (0, -.013, a[2] + .012))] for x, y in ((.094, a[1] + .002), (.140, a[1] - .002))], MESIN, 'klem'); baut([(s * .1395, a[1] - .002, a[2] - .002)], .0055, BAJA, .005)
        # a round mirror at the end of the bar
        putar((s * b[0], *b[1:]), (s * D1[0], *D1[1:]), [(-.002, .0165), (.0, .0175), (.014, .0175), (.017, .014), (.017, 1e-9)], MESIN, 14, 'ujung_stang'); n = np.array([-s * .28, .24, -.93]); n /= np.linalg.norm(n); c = np.array([s * .424, .946, .296])
        pipa(cermin([(*p, .0052) for p in kurva([b2 - D1 * .010, (b2[0] + .012, b2[1] + .012, b2[2] + .006), (.418, .918, .306), (.424, .940, .310)], 3)], s), RANGKA, 6, 'spion')
        putar(c, n, [(-.019, .0005), (-.0185, .012), (-.014, .029), (-.007, .0405), (0, .0445), (.0045, .0445), (.0055, .0425), (.0035, .041)], RANGKA, 26, 'spion'); putar(c, n, [(.0036, .0412), (.0037, 1e-9)], (.5, .55, .6, .05, 1), 26, 'cermin')
    # the top yoke without its risers: the nut of the steering stem, the ignition lock
    d = np.array([0, 1, -.455]); putar((0, .953, G(.953) - .030), d, [(0, .021), (.004, .021), (.0045, .0165), (.0145, .0165), (.016, .0145), (.016, .007), (.012, .006), (.012, 1e-9)], ALU, 6, 'mur'); putar((0, .950, G(.950) + .018), d, [(0, .0165), (.010, .0165), (.012, .0145), (.012, 1e-9)], KILAP, 14, 'kunci'); kotak((0, .9625, G(.9625) + .018), (.0026, .001, .012), 24, BAJA, .0002, 'kunci')
    # hoses to the new places of the levers
    selang([(-.10, .385, .54), (-.125, .43, .515), (-.130, .54, .465), (-.128, .68, .432), (-.136, .82, .405), (-.150, .875, .395), (-.172, .888, .385)], .0042, KARET); selang([(.170, .888, .385), (.140, .860, .41), (.075, .80, .405), (.05, .74, .33)], .0045, KARET); selang([(-.176, .880, .380), (-.125, .845, .425), (-.065, .80, .40), (-.05, .74, .33)], .0045, KARET)

# ---------- tank, saddle, hump ----------
def petak(R, nama):  # places in the picture for rings of points: along z, and down from the middle line of the top, the same on both sides
    x0, y0, z0 = PETAK[nama]; U = []
    for r in R:
        r = np.array(r); n = len(r); i = np.argsort(np.arctan2(np.abs(r[:, 0]), r[:, 1] - r[:, 1].mean())); s = np.zeros(n)
        for sisi in (r[:, 0] >= 0, r[:, 0] < 0): j = [k for k in i if sisi[k]]; s[j] = np.abs(r[j[0], 0]) + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r[j], axis=0), axis=1))])
        U.append(np.column_stack([x0 + (z0 - r[:, 2]) * PX, y0 + 3 + s * PX]))
    U.append(np.array([U[0].mean(0)])); U.insert(len(U) - 1, U.pop()); U.append(np.array([U[len(R) - 1].mean(0)])); return np.vstack(U) / 1024
def tangki(m, K):
    i = len(out); X.tangki_xsr(m, K); T = [p for p in out[i:] if p['name'] == 'tangki'][0]; tutup = [p for p in out[i:] if p['name'] == 'tutup_tangki'][0]; tutup['V'][:, 1] -= .0035; c = tutup['V'].mean(0); putar((0, X.ATAS(.1) - .004, c[2]), (0, 1, 0), [(0, .033), (.0055, .031), (.0065, .012), (.0065, 1e-9)], (.10, .10, .104, .38, .6), 20, 'tutup_tangki')  # the open middle of the cap, black on the xsr
    out[i:] = [p for p in out[i:] if p['name'] not in ('jok', 'tangki_atas')]; R = T['V'][:-2].reshape(-1, 32, 3); T['mat'] = CAT; T['UV'] = petak(R, 'tangki')  # the paint runs over the top, where the xsr has a black strip
    # saddle for one: cross ribs, at its rear end it climbs the front of the hump
    top = garis([(-.598, .893), (-.588, .901), (-.575, .8975), (-.560, .8855), (-.535, .862), (-.510, .838), (-.48, .816), (-.43, .802), (-.35, .797), (-.27, .799), (-.2, .806)]); bot = garis([(-.598, .76), (-.52, .737), (-.48, .724), (-.2, .716)]); wid = garis([(-.598, .058), (-.590, .068), (-.575, .078), (-.55, .088), (-.50, .101), (-.45, .108), (-.40, .110), (-.33, .106), (-.26, .094), (-.2, .083)]); p = .0365
    zz = sorted(set([-.598, -.595, -.588, -.580] + [round(-.21 - p * i - p * f, 5) for i in range(12) for f in (0, .13, .5, .87) if -.21 - p * i - p * f > -.577])); R = []; sudut = np.radians([-160, -90, -20, 4, 20, 36, 54, 76, 104, 126, 144, 160, 176])
    for z in zz:
        f = ((-.21 - z) / p) % 1; al = .0055 * (1 - min(1, min(f, 1 - f) / .28) ** .5) if z > -.57 else 0; cs, sn = np.cos(sudut), np.sin(sudut); t, b, w = X.lumat(top, z) if -.52 < z < -.23 else top(z), bot(z), wid(z); c = b + .46 * (t - b); naik = np.clip((sn + .25) * 1.6, 0, 1)
        y = np.where(sn > 0, c + (t - c - al) * np.abs(sn) ** (2 / 2.9), c - (c - b) * np.abs(sn) ** .5); x = (w - al * naik) * np.sign(cs) * np.abs(cs) ** (2 / 2.9); R.append(np.column_stack([x, y, np.full(len(cs), z)]))
    kulit(R, KULIT, 'jok')
def buritan():  # the hump: flat sides under a soft shoulder, open towards the saddle, cut off square for the lamp
    top = garis([(-.836, .861), (-.828, .866), (-.80, .879), (-.76, .892), (-.71, .902), (-.66, .907), (-.625, .906), (-.600, .900), (-.580, .888), (-.560, .869), (-.535, .844), (-.510, .821), (-.500, .813)]); bot = garis([(-.836, .798), (-.80, .789), (-.74, .776), (-.62, .754), (-.5, .736)]); wid = garis([(-.836, .050), (-.828, .054), (-.80, .066), (-.74, .084), (-.66, .100), (-.58, .109), (-.5, .1125)])
    a = np.radians([90, 80, 68, 56, 45, 35, 25, 14, 0, -14, -35, -60, -90]); a = np.concatenate([a, np.pi - a[1:-1][::-1]]); a = a[np.argsort(-a)]; R = []
    for z in (-.500, -.512, -.525, -.540, -.555, -.568, -.580, -.592, -.605, -.625, -.65, -.68, -.71, -.74, -.77, -.795, -.815, -.828, -.8345, -.836):
        t, b, w = top(z) if z < -.82 or z > -.51 else np.mean([top(z + d) for d in np.linspace(-.008, .008, 5)]), bot(z), wid(z); e = .004 if z == -.836 else 0; t, b, w = t - e, b + e, w - e; c = b + .42 * (t - b); cs, sn = np.cos(a), np.sin(a); R.append(np.column_stack([w * (1 - .10 * np.clip(-sn, 0, 1)) * np.sign(np.round(cs, 6)) * np.abs(cs) ** (2 / 2.7), np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.5), c - (c - b) * np.abs(sn) ** (2 / 5)), np.full(len(a), z)]))
    kulit(R, CAT, 'buritan', petak(R, 'buritan'))

# ---------- behind the saddle ----------
def belakang():
    buritan(); kulit([[(x, y, z) for x, y in bulat([(-w, a), (-w, b), (w, b), (w, a)], .006, 2)] for z, a, b, w in ((-.40, .722, .702, .078), (-.50, .738, .714, .088), (-.62, .757, .737, .086), (-.72, .775, .757, .076), (-.80, .792, .775, .056))], PLASTIK, 'alas')  # the dark pan below
    o, ax = (0, .829, -.834), (0, .04, -1); lamp = lambda P, mt, n=24: putar(o, ax, P, mt, n, 'lampu_belakang')
    lamp([(-.02, .0005), (-.018, .030), (.002, .0345), (.012, .0345), (.015, .0325), (.0135, .0305)], KILAP); lamp([(.0135, .031), (.0185, .0295), (.0215, .0245), (.021, .0185)], MERAH); lamp([(.0212, .019), (.0175, .0155), (.0175, 1e-9)], (.5, .16, .15, .12, .3), 18)
    for s in (1, -1): lempeng(bulat([(-.372, .708), (-.40, .650), (-.425, .646), (-.515, .674), (-.537, .690), (-.53, .708)], .008), s * .0925, s * .0945, RANGKA, .0005, 'pelat_perak')  # a back for the plates with three holes: they are open on the inside
    # the loop that closes the frame, carried on from the rails of the xsr
    pipa([(*p, .010) for p in kurva([(.080, .735, -.62), (.0785, .7445, -.70), (.070, .7535, -.765), (.044, .7605, -.806), (0, .763, -.820), (-.044, .7605, -.806), (-.070, .7535, -.765), (-.0785, .7445, -.70), (-.080, .735, -.62)], 3)], RANGKA, 9, 'rangka')
    pelindung(AB, .345, .074, np.linspace(80, 139, 13), 'spatbor_buntut')  # degrees from the front over the top to the rear
    T = lambda a, r=.345: (AB[0] + r * np.sin(np.radians(a)), AB[1] + r * np.cos(np.radians(a)))
    for s in (1, -1):
        y, z = T(103, .322); pipa([(s * .0785, .742, -.68, .0055), (s * .0785, .728, -.688, .0055), (s * .0735, y, z, .0055)], RANGKA, 7, 'penyangga'); baut([(s * .0745, y, z)], .0065)
        y, z = T(133, .318); a = (s * .121, AB[0] + .010, AB[1] - .012); pipa([(*a, .0048), (s * .121, AB[0] + .035, AB[1] - .034, .0048), (s * .0765, y, z, .0048)], ALU, 7, 'penyangga'); putar(a, (s, 0, 0), [(-.006, .009), (.004, .009), (.005, .007), (.005, 1e-9)], ALU, 10, 'penyangga'); baut([(s * .0775, y, z)], .006)
        # small round indicators on the loop
        pipa([(s * .074, .748, -.735, .0065), (s * .112, .745, -.742, .0055), (s * .122, .745, -.744, .0065)], KARET, 7, 'sein'); c = (s * .136, .745, -.746); putar(c, (0, 0, -1), [(-.026, .0005), (-.0245, .008), (-.014, .0155), (0, .0175), (.004, .0175)], PLASTIK, 14, 'sein'); putar(c, (0, 0, -1), [(.003, .0165), (.010, .0145), (.015, .009), (.0165, 1e-9)], AMBER, 14, 'sein')
    # the plate holder on the end of the mudguard, a small lamp over the plate
    c, m = np.array([0, *PLAT[:2]]), PLAT[2]; d = np.array([0, np.cos(m), np.sin(m)]); n = np.array([0, np.sin(m), -np.cos(m)])  # up along the plate; out of it, to the rear
    kotak(c - n * .0075 + d * .013, (.200, .092, .004), np.degrees(m), PLASTIK, .001, 'dudukan_pelat'); q = c + d * .060 - n * .001; kotak(q, (.055, .014, .026), np.degrees(m), PLASTIK, .003, 'dudukan_pelat'); kotak(q - d * .0072 + n * .003, (.036, .002, .014), np.degrees(m), (.75, .75, .72, .3, 0), .0005, 'dudukan_pelat')
    for s in (1, -1): y, z = T(119, .343); pipa([(s * .030, y, z, .0055), (s * .030, *(c + d * .012 - n * .030)[1:], .0055), (s * .030, *(c + d * .012 - n * .007)[1:], .0055)], RANGKA, 7, 'dudukan_pelat')
    # the silencer hangs on a flat strap at the plate of the right foot peg
    lempeng(bulat([(-.298, .442), (-.318, .448), (-.452, .396), (-.462, .376), (-.452, .356), (-.434, .356), (-.426, .374), (-.316, .418), (-.300, .424)], .006), -.137, -.131, RANGKA, .0015, 'gantungan'); baut([(-.1375, .434, -.312)], .008, BAJA, .005); lempeng(bulat([(-.262, .498), (-.262, .512), (-.200, .548), (-.186, .540), (-.196, .524)], .004), -.120, -.116, RANGKA, .001, 'gantungan')  # and one for the brake fluid bottle
def cincin_knalpot():
    A, B = np.array([-.138, .232, -.29]), np.array([-.176, .418, -.700]); d = (B - A) / np.linalg.norm(B - A); q = A + d * .165; putar(q, d, [(-.0095, .066), (-.0095, .0738), (-.0075, .0752), (.0075, .0752), (.0095, .0738), (.0095, .066)], RANGKA, 24, 'cincin_knalpot')
def pelindung(ax, r, w, A, nama, tebal=.0035):  # a short round mudguard of sheet metal with a rolled edge
    R = []; t = np.linspace(-1, 1, 9)
    for i, a in enumerate(np.radians(A)): k = np.interp(i, [0, 1, 2, len(A) - 3, len(A) - 2, len(A) - 1], [.80, .94, 1, 1, .94, .80]); L = [(w * k * b, r - .030 * abs(b) ** 2.6) for b in t]; R.append([(c, ax[0] + d * np.sin(a), ax[1] + d * np.cos(a)) for c, d in L + [(c * .955, d - tebal) for c, d in reversed(L)]])
    kulit(R, SIKAT, nama)
PLAT = (.640, -.945, .30)  # the rear number plate, as in jalan-desa/src/plat.js

def bangun():
    out.clear(); X.tangki_xsr = X.__dict__.setdefault('tangki_xsr', X.tangki); X.tangki, X.belakang = tangki, belakang; X.bangun(); buang(); kemudi(); cincin_knalpot()
    pelindung(AD, .330, .066, np.linspace(74, 142, 14), 'spatbor_depan')

# ---------- picture ----------
HIJAU, KREM, EMAS = (17, 52, 38), (226, 214, 184), (176, 138, 70)
def livery(nama, w, h):  # deep green, a cream band over the middle with a thin line beside it, a gold line round the side of the tank
    k = 4; L = Image.new('RGB', (w * k, h * k), HIJAU); d = ImageDraw.Draw(L); x0, y0, z0 = PETAK[nama]; q = lambda z, s: ((z0 - z) * PX * k, (3 + s * PX) * k)
    d.rectangle((0, 0, w * k, q(0, .031)[1]), fill=KREM); d.rectangle((0, q(0, .039)[1], w * k, q(0, .0425)[1]), fill=KREM)
    if nama == 'tangki': P = bulat([q(z, s) for z, s in ((.205, .150), (.110, .118), (-.050, .108), (-.165, .100), (-.180, .135), (-.120, .205), (.02, .245), (.150, .255), (.205, .225))], 26 * k, 10); d.line([tuple(p) for p in P] + [tuple(P[0]), tuple(P[1])], fill=EMAS, width=int(2.6 * k), joint='curve')
    return L.resize((w, h), Image.LANCZOS)
def gambar(n=1024):
    im = Image.new('RGB', (n, n), (255, 255, 255)); im.paste(X.gambar(1024).resize((n // 2, n // 2), Image.LANCZOS), (0, 0)); UK = dict(tangki=(1024 - PETAK['tangki'][0], 1024 - PETAK['tangki'][1]), buritan=(372, 238))
    for nama in PETAK: im.paste(livery(nama, *UK[nama]), PETAK[nama][:2])
    A = np.asarray(im, float) / 255; kali = lambda x0, y0, x1, y1, m: A.__setitem__((slice(y0, y1), slice(x0, x1)), np.clip(A[y0:y1, x0:x1] * (m if m.ndim == 3 else m[..., None]), 0, 1))  # tread, radiator, chain and discs, as in tools/zx6r.py
    v = np.abs(np.linspace(-1, 1, 262))[:, None]; tengah = np.clip(1.15 - v * 1.5, 0, 1); kali(0, 0, 512, 262, (.72 + .28 * tengah + .045 * bising(262, 512, (3, 9), 100, True) + .04 * bising(262, 512, .9, 101, True))[..., None] * np.array([1, .985, .955]))
    kali(0, 272, 159, 430, .82 + .16 * bising(158, 159, 9, 102)); kali(159, 272, 512, 352, (.62 + .10 * bising(80, 353, (4, 9), 103))[..., None] * np.array([1, .93, .82])); kali(343, 357, 507, 472, .86 + .07 * bising(115, 1, (1.1, 0), 104) + .05 * bising(115, 164, (.7, 18), 105, True) - .16 * np.exp(-((np.linspace(0, 1, 115)[:, None] - .97) / .06) ** 2))
    g = np.random.default_rng(109)
    for j, nama in enumerate(PETAK):  # the paint: a thin film of dust, hair scratches, small chips where knees, buckles and stones reach it
        (w, h), (x0, y0, z0) = UK[nama], PETAK[nama]; L = A[y0:y0 + h, x0:x0 + w]; s = np.arange(h)[:, None] / PX; z = z0 - np.arange(w)[None] / PX; b = bising(h, w, 22, 110 + j); f = np.clip(.045 + .03 * b + .05 * np.clip((s - .16) / .12, 0, 1), 0, .3)[..., None]; L[:] = L * (1 - f) + np.array([.50, .45, .37]) * f
        B = Image.new('L', (w * 3, h * 3), 0); d = ImageDraw.Draw(B)
        for _ in range(70 if nama == 'tangki' else 30): a, c = g.uniform(0, w * 3), abs(g.normal(.12, .07)) * PX * 3; t = g.normal(0, .5); l = g.exponential(26) + 6; d.line([(a, c), (a + l * np.cos(t), c + l * np.sin(t))], fill=int(g.uniform(35, 95)), width=2)
        for zz, ss in (zip(-.19 + np.abs(g.normal(0, .02, 24)), g.uniform(.0, .14, 24)) if nama == 'tangki' else zip(-.56 - np.abs(g.normal(0, .03, 16)), g.uniform(.02, .2, 16))): a, c, e = (z0 - zz) * PX * 3, ss * PX * 3, g.uniform(1.2, 3.4); d.polygon([(a + e * r * np.cos(t), c + e * r * np.sin(t)) for t, r in zip(np.arange(6) * 1.047, g.uniform(.5, 1.2, 6))], fill=int(g.uniform(110, 210)))
        m = np.asarray(B.resize((w, h), Image.LANCZOS), float)[..., None] / 255; gelap = L.mean(2, keepdims=True) < .4; L[:] = L * (1 - m) + np.where(gelap, .52, .24) * m
    for k, q in tambal().items(): x0, y0, x1, y1 = TAMBALAN[k]; A[y0:y1, x0:x1] = q if k != 'jok' else q.mean((0, 1)) + .45 * (q - q.mean((0, 1)))  # brown leather shows the grain more than black
    A[492:504, 492:504] = 1; return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))

# ---------- together, as in tools/ninja.py ----------
KNALPOT = ('knalpot', 'ujung_knalpot', 'tameng', 'cincin_knalpot')
def simpan():
    KEL = {}; rata = {k: ((q ** 2.2).mean((0, 1)) @ [.3, .6, .1]) for k, q in tambal().items()}; L = None
    for i, p in enumerate(out): KEL.setdefault(p['name'] if p['name'] in BERGAMBAR | BUTA else i, []).append(p)
    for kk, P in KEL.items():
        V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
        for p in P: k = len(p['V']); M = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(np.array(p['UV']) * (1 if p['name'] in BERGAMBAR else .5)); C.append(np.column_stack([M[:, :3], np.ones(k)])); RM.append(M[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(np.array(p['F']) + n); n += k  # the picture of tools/xsr.py fills the first quarter
        V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; q = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); p = P[0]
        if isinstance(kk, int) and np.allclose(p['UV'], X.PUTIH) and p['name'] != 'sein': q = Z.ausi(q, p, kk, rata)
        elif p['name'].startswith('roda'): q['C'][:, :3] = q['C'][:, :3] * 1.75 + [.006, .004, .001]  # the tread, made up for its darker picture
        L = kd.join(L, q) if L else q
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_xsrcafe', [L], gambar(), size); print('p_xsrcafe:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--potong' in sys.argv: S = [p for p in out if p['name'] in KNALPOT]; O = np.vstack([p['V'] for p in out if p['name'] not in KNALPOT]); print('potong:', [[p['name'], *(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.arctan(np.min(r := p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), .03)))), p['name'], tuple(p['V'][np.argmin(r)].round(3))) for p in out if p['roda'] is None)[:10]: print(f'  {a:.3f}', k, q)
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()

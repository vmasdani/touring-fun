# Builds two bikes in one run: the two-stroke Kawasaki Ninja 150 R and Ninja 150 RR as sold in Indonesia from 2012 to 2015 (jalan-desa/assets/models/p_ninjar and
# p_ninjarr, .glb and .jpg), after photographs. Needs nothing outside the repository.
#
#   python -P tools/ninja.py  and then  python -P tools/cat_motor.py ninjar  and  python -P tools/cat_motor.py ninjarr
#   --potong prints the points for DUDUK in modif.js, --miring the parts that touch the road first, --daftar the triangles per part (all three also write the models)
#
# The building blocks come from tools/xsr.py, tools/cbr.py and tools/zx6r.py. From the game's own "Neo Retro 900" (p_naked.glb, "Three Cylinder Naked Street Bike"
# by Jamie Hamel-Smith, CC BY 4.0) come levers, switches, grips, rear sprocket, rear caliper and tank cap. All else is built here in metres (nose at +z, y = 0 at the
# road, +x the left side). Wheels, fork, brakes, engine, radiator, expansion chamber, silencer, swing arm and the way tank and seat are made are shared; cowl, fairing,
# lamps, frame covers, tail and livery are each bike's own. The cameras of five photographs were solved together; outlines are typed as pixels of the two side
# photographs: b(X, Y, x) for the RR, h(X, Y, x) for the R, x the distance from the middle (the photograph of the R is squeezed 5 % in width, h() makes up for it).
# No maker's name, badge or model lettering is on the bikes, and the livery is our own.
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, cbr as C, zx6r as Z
from xsr import pipa, putar, kurva, selang, bulat, ciut, lempeng, kulit, pita, kotak, baut, cincin, garis, cakram, donor, out, PLASTIK, RANGKA, MESIN, MESIN2, KARET, JOK, PELEK, ALU, BAJA, HITAM, KILAP, AMBER, MERAH
from cbr import TAMBALAN, bising, awan, tambal, X_K
from zx6r import jala, dua
from cat_motor import Motor

AD, AB = np.array([.297, .6525]), np.array([.304, -.6525]); C.AD, C.AB, Z.AD, Z.AB = AD, AB, AD, AB  # axles: y, z (wheelbase 1.305, tyres 90/90-17 and 110/80-17)
CAT = (1., 1., 1., .27, .06)  # the paint; its colours are in the picture. Nothing else has this pair of roughness and metalness, tools/cat/ninjar.json and ninjarr.json ask for it
Z0, Z1, Y0, Y1 = -1.02, .86, .13, 1.08  # the part of the side view that the lower half of the picture shows
uvsisi = lambda V: np.column_stack([np.clip((V[:, 2] - Z0) / (Z1 - Z0), .002, .998), .5 + .5 * np.clip((Y1 - V[:, 1]) / (Y1 - Y0), .004, .996)])
M_ = (.40, .425)  # the nose has its own drawing, seen from the front, in the corner of the side view where the front wheel is: height along u, distance from the middle along v
uvmuka = lambda V: uvsisi(np.column_stack([V[:, 0] * 0, M_[1] - np.clip(np.abs(V[:, 0]), .001, .235) * 1.2, M_[0] + (np.clip(V[:, 1], .69, 1.075) - .69) * 1.15 + .004]))
def _tepat(ky, kz): return lambda X_, Y_, x: (x, *(float(np.dot(k, (1, X_, Y_, -x, -x * X_, -x * Y_))) for k in (ky, kz)))
b = _tepat((1.33826, 2.97969e-05, -.00377467, .127021, 5.23239e-06, -.000659816), (-1.04842, .00377516, 2.99436e-05, -.187432, .000659799, 5.21488e-06))
h = _tepat((1.20964, .000233923, -.00417788, -.0770496, 2.28035e-05, -.000406683), (-1.05203, .00437965, .000219322, -.101405, .000434295, 2.17246e-05))
sis = lambda P, x=.14, g=b: [(*g(p[0], p[1], x)[:0:-1], *p[2:]) for p in P]  # an outline of pixels as (z, y), the way lempeng() wants it
HIJAU, HITAM_, PUTIH_ = (74, 186, 30), (19, 19, 21), (238, 239, 241)
LAMPU, EKOR, LAYAR = (.505, .005, .245, .245), (.76, .005, .235, .12), (.162, .352, .172, .105)  # places in the picture: u, v, width, height
BERGAMBAR = {'fairing', 'muka', 'perut', 'sayap', 'tangki', 'ekor', 'spatbor', 'lampu', 'lampu_belakang', 'layar'}  # parts that show a drawing
BUTA = {'kaca', 'cermin', 'jam', 'celah', 'garis_pelek'}  # plain colour, no wear
Z.BERGAMBAR = BERGAMBAR; Z.PANAS = {'pipa_kepala'}
def bid(*a, **k): return Z.bid(*a, **{'uv': uvsisi, **k})
PERUNGGU, PERAK, ABU = (.085, .056, .034, .40, .4), (.40, .40, .41, .40, .55), (.085, .080, .080, .42, .45)  # bronze covers of the engine, silver paint, dark grey paint
CHROM = (.50, .50, .515, .17, .9)

# ---------- picture ----------
def gambar(rr, n=1024):
    k = 3; im = Image.new('RGB', (n, n), (255, 255, 255)); im.paste(X.gambar(1024).resize((n // 2, n // 2), Image.LANCZOS), (0, 0))
    W, H = n * k, n * k // 2; L = Image.new('RGB', (W, H), HIJAU); d = ImageDraw.Draw(L); q = lambda p: ((p[0] - Z0) / (Z1 - Z0) * W, (Y1 - p[1]) / (Y1 - Y0) * H); A = lambda P, c: d.polygon([q(p) for p in P], fill=c); G = lambda P, c, w: d.line([q(p) for p in P], fill=c, width=int(w * W / (Z1 - Z0)), joint='curve')
    if rr:  # our own livery: a black arrow over the shoulder, a stepped black belly, white edges
        A([(-.05, .505), (.03, .512), (.13, .512), (.21, .575), (.33, .585), (.40, .640), (.52, .640), (.60, .66), (.60, .10), (-.30, .10), (-.30, .30)], HITAM_); G([(.02, .530), (.122, .530), (.202, .593), (.324, .603), (.394, .658), (.50, .658), (.60, .676)], PUTIH_, .010)
        A([(.335, .555), (.275, .555), (.215, .515), (.165, .435), (.085, .375), (.02, .335), (.06, .30), (.135, .335), (.215, .385), (.262, .465), (.300, .500), (.345, .505)], HIJAU); G([(.345, .488), (.310, .484), (.278, .455), (.232, .372), (.150, .316), (.085, .286)], PUTIH_, .007)  # a bent spear down the side
        A([(.13, .182), (.33, .160), (.335, .178), (.22, .200), (.10, .232)], HIJAU); G([(.10, .246), (.22, .214), (.335, .192)], PUTIH_, .005)
        A([(.10, .684), (.155, .722), (.24, .762), (.33, .792), (.42, .807), (.60, .825), (.66, .85), (.63, .782), (.44, .775), (.30, .750), (.20, .702)], HITAM_); G([(.19, .690), (.295, .739), (.44, .764), (.635, .771)], PUTIH_, .006)  # over the shoulder
        A([(-.30, .755), (-.20, .755), (-.10, .80), (.04, .80), (.07, .765), (-.06, .765), (-.17, .715), (-.30, .715)], HITAM_); G([(-.30, .706), (-.165, .706), (-.055, .756), (.075, .756)], PUTIH_, .008); A([(.09, .765), (.125, .765), (.095, .80), (.06, .80)], HITAM_)  # tank
        A([(-1.0, .87), (-.86, .845), (-.70, .765), (-.60, .735), (-.52, .735), (-.46, .70), (-.40, .70), (-.40, .60), (-1.0, .60)], HITAM_); G([(-.90, .866), (-.855, .857), (-.695, .777), (-.597, .747), (-.515, .747), (-.455, .712), (-.42, .712)], PUTIH_, .008)  # tail
    else:
        A([(-.40, .76), (-.20, .76), (-.09, .815), (.035, .815), (.085, .785), (-.05, .775), (-.17, .705), (-.40, .705)], HITAM_); G([(-.30, .694), (-.165, .694), (-.045, .764), (.09, .772)], PUTIH_, .008)  # tank
        A([(-1.02, 1.0), (-.36, 1.0), (-.36, .60), (-1.02, .60)], HITAM_); A([(-.93, .845), (-.80, .805), (-.66, .745), (-.52, .735), (-.46, .775), (-.60, .785), (-.72, .845), (-.88, .895)], HIJAU); G([(-.93, .832), (-.80, .792), (-.66, .732), (-.52, .722), (-.30, .722)], PUTIH_, .007)  # tail
        A([(.0, .700), (.069, .757), (.153, .807), (.237, .857), (.44, .80), (.44, .40), (.0, .40)], HITAM_)  # beside the radiator
        A([(.10, .725), (.19, .80), (.25, .80), (.235, .73), (.30, .60), (.34, .52), (.31, .46), (.23, .62), (.18, .70)], HIJAU); G([(.265, .80), (.250, .735), (.315, .605), (.36, .50)], PUTIH_, .009)
    A([(.76, .64), (.84, .64), (.84, .56), (.76, .56)], HIJAU)  # the front mudguard takes its colour here
    if not rr: A([(.36, 1.06), (.485, 1.06), (.455, .97), (.505, .87), (.56, .80), (.60, .762), (.36, .70)], HITAM_); A([(.36, 1.06), (.420, 1.06), (.415, .985), (.440, .90), (.44, .82), (.36, .80)], HIJAU); G([(.500, 1.06), (.470, .97), (.520, .875), (.575, .805), (.62, .765)], PUTIH_, .008)  # side of the cowl
    L = L.resize((n, n // 2), Image.LANCZOS); im.paste(L, (0, n // 2))
    # headlamp: x 0 to .12, y .73 to .88. A bright bowl behind clear glass, cut into facets, with a dark bulb cover in the middle and a dark rim
    u, v, w, t = (int(a * n * k) for a in LAMPU); L = Image.new('RGB', (w, t), (150, 154, 162)); d = ImageDraw.Draw(L); q = lambda x, y: (x / .12 * w, (.88 - y) / .15 * t); A = lambda P, c: d.polygon([q(*p) for p in P], fill=c); E = lambda c, r, col: d.ellipse((*q(c[0] - r, c[1] + r), *q(c[0] + r, c[1] - r)), fill=col); g = np.random.default_rng(3)
    a, c = np.meshgrid(np.linspace(0, .12, w), np.linspace(.88, .73, t)); e = np.clip(165 + 34 * np.sin(a * 260) * np.clip(a / .03, 0, 1) + 50 * np.sin((c - .74) * 60 + a * 25) - 55 * np.clip(np.abs(c - .80) / .07, 0, 1.4) + 25 * np.exp(-((a / .05) ** 2 + ((c - .79) / .03) ** 2)), 40, 250); L.paste(Image.fromarray(np.stack([e, e * 1.01, np.minimum(e * 1.05, 255)], 2).astype(np.uint8))); d = ImageDraw.Draw(L)  # a bright bowl with upright flutes
    A([(0, .80), (.030, .806), (.026, .775), (0, .765)], (60, 62, 68)); E((.0, .793), .022, (92, 95, 102)); E((.0, .793), .015, (250, 248, 238)); E((.062, .825), .013, (232, 236, 244)); A([(.0, .835), (.10, .856), (.10, .866), (0, .846)], (40, 42, 46)); A([(.0, .742), (.08, .757), (.10, .81), (.112, .86), (.12, .86), (.12, .73), (0, .73)], (30, 31, 34))
    im.paste(L.resize((w // k, t // k), Image.LANCZOS), (u // k, v // k))
    # tail lamp: x -.1 to .1 across, 0 to 1 upward; dark red glass, two rows of facets, the bulbs
    u, v, w, t = (int(a * n) for a in EKOR); L = Image.new('RGB', (w * k, t * k), (135, 135, 135)); d = ImageDraw.Draw(L)
    for i in range(14):
        for j in range(4): x0, y0 = i / 14 * w * k, j / 4 * t * k; c = int(g.uniform(95, 190)); d.polygon([(x0, y0), (x0 + w * k / 14, y0 + 8), (x0 + w * k / 14, y0 + t * k / 4), (x0, y0 + t * k / 4 - 8)], fill=(c, c, c))
    for x in (.30, .70): d.ellipse((x * w * k - 50, .5 * t * k - 42, x * w * k + 50, .5 * t * k + 42), fill=(235, 235, 235))
    d.line([(w * k / 2, 0), (w * k / 2, t * k)], fill=(70, 70, 70), width=7); im.paste(L.resize((w, t), Image.LANCZOS), (u, v))
    # the dials: speed, revs, water, three small lamps
    u, v, w, t = (int(a * n) for a in LAYAR); s = 4; W, H = w * s, t * s; L = Image.new('RGB', (W, H), (74, 68, 60)); d = ImageDraw.Draw(L)
    def jam(x, y, r, dari, ke, m, jarum, merah=2.):
        x, y, r = x * W, y * H, r * H; d.ellipse((x - r * 1.1, y - r * 1.1, x + r * 1.1, y + r * 1.1), fill=(12, 12, 13)); d.ellipse((x - r, y - r, x + r, y + r), fill=(226, 227, 226)); T = lambda a, q: (x + r * q * np.sin(np.radians(a)), y - r * q * np.cos(np.radians(a)))
        for i in range(m + 1): f = i / m; a = dari + (ke - dari) * f; c = (190, 24, 20) if f > merah else (20, 20, 22); d.line([T(a, .93), T(a, .70 if i % 2 == 0 else .80)], fill=c, width=5 if i % 2 == 0 else 3)
        d.ellipse((x - r * .42, y - r * .42, x + r * .42, y + r * .42), fill=(24, 24, 26)); a = dari + (ke - dari) * jarum; d.line([T(a + 180, .2), T(a, .82)], fill=(206, 30, 22), width=7); d.ellipse((x - r * .1, y - r * .1, x + r * .1, y + r * .1), fill=(30, 30, 32))
    jam(.175, .60, .30, -130, 130, 18, .02); jam(.50, .47, .385, -130, 120, 14, .10, .80); jam(.83, .66, .21, -60, 60, 6, .45, .85); [d.ellipse((x * W - 15, .24 * H - 15, x * W + 15, .24 * H + 15), fill=c) for x, c in ((.76, (30, 120, 60)), (.84, (30, 110, 60)), (.92, (40, 70, 140)))]
    im.paste(L.resize((w, t), Image.LANCZOS), (u, v)); im = aus_gambar(im)
    # the nose from the front: green, black beside the lamp, a white line; stone marks
    u, v = (int(a * n) for a in uvmuka(np.array([[0, .69, 0.]]))[0]); W, H = int((.385 * 1.15 + .012) / (Z1 - Z0) * n), int(.235 * 1.2 / (Y1 - Y0) * n / 2) + 2; L = Image.new('RGB', (W * 4, H * 4), HIJAU); d = ImageDraw.Draw(L); q = lambda x, y: (((y - .69) * 1.15 + .004) / (Z1 - Z0) * n * 4, x * 1.2 / (Y1 - Y0) * n * 2)
    if rr:
        T = [(.122, .70), (.128, .77), (.146, .86), (.166, .93), (.196, .985)]; d.polygon([q(*p) for p in T] + [q(.24, .985), q(.24, .69)], fill=HITAM_); d.polygon([q(x - .013, y) for x, y in T] + [q(x - .006, y) for x, y in T[::-1]], fill=PUTIH_)
    g = np.random.default_rng(91 + rr)
    for _ in range(40): x, y = np.abs(g.normal(0, .07)), g.uniform(.70, .97); r = g.uniform(1.6, 4.2); a, c = q(x, y); d.polygon([(a + r * k_ * np.cos(o), c + r * k_ * np.sin(o)) for o, k_ in zip(np.arange(6) * 1.047, g.uniform(.5, 1.2, 6))], fill=tuple(int(e) for e in g.choice([96, 120, 60]) * np.array([1, 1, .96])))
    im.paste(L.resize((W, H), Image.LANCZOS), (u, v)); return im

# ---------- wear, as in tools/zx6r.py with this bike's measures ----------
def aus_gambar(im):
    A = np.asarray(im, float) / 255; kali = lambda x0, y0, x1, y1, m: A.__setitem__((slice(y0, y1), slice(x0, x1)), np.clip(A[y0:y1, x0:x1] * (m if m.ndim == 3 else m[..., None]), 0, 1))
    v = np.abs(np.linspace(-1, 1, 262))[:, None]; tengah = np.clip(1.15 - v * 1.5, 0, 1); kali(0, 0, 512, 262, (.72 + .28 * tengah + .045 * bising(262, 512, (3, 9), 80, True) + .04 * bising(262, 512, .9, 81, True))[..., None] * np.array([1, .985, .955]))
    kali(0, 272, 159, 430, .82 + .16 * bising(158, 159, 9, 82)); kali(159, 272, 512, 352, (.62 + .10 * bising(80, 353, (4, 9), 83))[..., None] * np.array([1, .93, .82]))
    kali(343, 357, 507, 472, .86 + .07 * bising(115, 1, (1.1, 0), 84) + .05 * bising(115, 164, (.7, 18), 85, True) - .16 * np.exp(-((np.linspace(0, 1, 115)[:, None] - .97) / .06) ** 2))
    Y, Z_ = np.mgrid[0:512, 0:1024]; y = Y1 - Y / 512 * (Y1 - Y0); z = Z0 + Z_ / 1024 * (Z1 - Z0); hal = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1)); L = A[512:]; aw = bising(512, 1024, 30, 86) * .5 + bising(512, 1024, (14, 5), 87) * .5
    a = hal(.46, .15, y) * (.18 + .15 * hal(.05, .32, z)) * np.clip(.85 + .30 * aw, .2, 1.4); bintik = np.clip(bising(512, 1024, .75, 88) - 1.9, 0, 1) * hal(.60, .20, y) * .6; a = np.clip(a + bintik, 0, .6)[..., None]; L[:] = L * (1 - a) + np.array([.50, .44, .36]) * a; L *= 1 - (.035 * np.clip(aw + .4, 0, 2) * hal(.98, .55, y))[..., None]
    g = np.random.default_rng(89); d = ImageDraw.Draw(B := Image.new('L', (3072, 1536), 0)); q = lambda zz, yy: ((zz - Z0) / (Z1 - Z0) * 3072, (Y1 - yy) / (Y1 - Y0) * 1536)
    for zz, yy in zip(.335 - np.abs(g.normal(0, .045, 46)), g.uniform(.17, .55, 46)): x_, y_ = q(zz, yy); e = g.uniform(1.6, 4.2); d.polygon([(x_ + e * r * np.cos(t), y_ + e * r * np.sin(t)) for t, r in zip(np.arange(6) * 1.047, g.uniform(.5, 1.2, 6))], fill=int(g.uniform(150, 255)))
    for _ in range(26): x_, y_ = q(g.uniform(-.85, .6), g.uniform(.45, .90)); t = g.normal(0, .5); w = g.exponential(38) + 8; d.line([(x_, y_), (x_ + w * np.cos(t), y_ + w * np.sin(t))], fill=int(g.uniform(40, 95)), width=2)
    m = np.asarray(B.resize((1024, 512), Image.LANCZOS), float)[..., None] / 255; gelap = L.mean(2, keepdims=True) < .25; L[:] = L * (1 - m) + np.where(gelap, .46, .20) * m
    for k, q_ in tambal().items(): x0, y0, x1, y1 = TAMBALAN[k]; A[y0:y1, x0:x1] = q_
    return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))

# ---------- wheels, brakes, fork ----------
def jari(ax, sudut, w, mat):  # three broad spokes with a raised rib in the middle
    y, z = ax
    for i in range(3):
        a = np.radians(sudut + i * 120); d, q = np.array([0, np.sin(a), np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)]); R = []
        for r, l, c in ((.028, .030, .026), (.070, .026, .022), (.140, .021, .017), (.185, .024, w * .8), (.202, .036, w)): R.append([np.array([v * c, 0, 0]) + np.array([0, y, z]) + d * r + q * u * l for u, v in ((1, .45), (.72, .80), (.30, .80), (.18, 1), (-.18, 1), (-.30, .80), (-.72, .80), (-1, .45), (-1, -.45), (-.72, -.80), (-.30, -.80), (-.18, -1), (.18, -1), (.30, -.80), (.72, -.80), (1, -.45))])
        kulit(R, mat, 'jari')['roda'] = ax
def pelek(ax, xx, mat):  # a thin line on the rim: four arcs on each side
    for s in (1, -1):
        for a0 in (20, 200): t = np.radians(np.linspace(a0, a0 + 130, 13)); jala([[(s * xx, ax[0] + r * np.sin(a), ax[1] + r * np.cos(a)) for r in (.2095, .2138)] for a in t], mat, 'garis_pelek', (s, 0, 0), cermin=False); out[-1]['roda'] = ax
def dudukan(xx, ax, r, n, w, mat):  # arms between hub and disc
    for i in range(n):
        a = i * 2 * np.pi / n + .3; q = [np.array([xx, ax[0] + p * np.sin(a + c), ax[1] + p * np.cos(a + c)]) for p, c in ((.036, -.32), (r, -w), (r, w), (.036, .32))]; X._isi('dudukan', [v + [e, 0, 0] for e in (-.003, .0035) for v in q], [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]] + [t for i_ in range(4) for j_ in [(i_ + 1) % 4] for t in ([i_, i_ + 4, j_], [j_, i_ + 4, j_ + 4])], mat)['roda'] = ax
def roda(rr):
    PL = (.050, .040, .033, .40, .4) if rr else (.016, .016, .017, .38, .3)
    for ax, w, rw, n, a in ((AD, .046, .034, 'roda_depan', 12 if rr else 0), (AB, .056, .042, 'roda_belakang', 40)):
        i0 = len(out); X.roda(ax, ax[0], w, rw, n); del out[-10:]; [p.update(mat=PL) for p in out[i0:] if p['mat'] is PELEK]; jari(ax, a, rw * .62, PL); pelek(ax, rw + .0035, (.055, .40, .020, .35, 0) if rr else (.42, .43, .44, .35, 0))
    cakram(AD, -.0605, .141, .104); cakram(AB, -.082, .108, .072); PG = (.018, .018, .019, .42, .3) if rr else (.30, .235, .15, .38, .5)
    for ax, xx, r, n in ((AD, -.060, .107, 6), (AB, -.081, .075, 5)):
        putar((xx, *ax), (-1, 0, 0), [(-.022, .034), (-.004, .044), (.002, .044), (.003, .028)], PG, 20, 'dudukan')['roda'] = ax; dudukan(xx, ax, r, n if rr else 10, (.13 if ax is AD else .15) if rr else .24, PG)
        for a in np.arange(n) * 2 * np.pi / n + .3: putar((xx - .003, ax[0] + r * .985 * np.sin(a), ax[1] + r * .985 * np.cos(a)), (-1, 0, 0), [(0, .0085), (.0035, .008), (.0035, 1e-9)], ALU, 6, 'baut')['roda'] = ax
GP = lambda y: AD[1] + .004 - .47 * (y - AD[0])  # z of the fork at height y
def garpu(rr, atas=.945):
    L = lambda yy, r, s, e=0: (s * .098, yy, GP(yy) + e, r); KK = (.020, .020, .022, .36, .35) if rr else PERAK
    for s in (1, -1):
        pipa([L(atas, .0185, s), L(.56, .0185, s)], CHROM, 14, 'garpu'); pipa([L(.605, .0215, s), L(.602, .0265, s), L(.575, .0270, s), L(.565, .0245, s), L(.34, .0245, s), L(.315, .0235, s), L(.285, .018, s)], KK, 14, 'garpu'); pipa([L(.612, .021, s), L(.600, .0225, s)], KARET, 14, 'garpu')
        putar((s * .098, atas, GP(atas)), (0, 1, -.47), [(-.004, .0215), (.003, .0215), (.0055, .0185), (.0055, .0125), (.011, .012), (.011, 1e-9)], CHROM, 16, 'kepala'); lempeng(bulat([(AD[1] - .030, .335), (AD[1] + .020, .335), (AD[1] + .024, .290), (AD[1] + .010, .272), (AD[1] - .014, .272), (AD[1] - .030, .300)], .010), s * .082, s * .112, KK, .006, 'kaki_garpu'); putar((s * .110, *AD), (s, 0, 0), [(0, .0145), (.007, .0135), (.0075, .008), (.003, .007), (.003, 1e-9)], BAJA, 6)
    for yy, e in ((atas - .035, .046), (.700, .05)):
        a = GP(yy); kulit([[(q[0], yy + o, a - .47 * o + q[1]) for q in bulat([(-.126, .020, .02), (-.126, -.020, .02), (-.085, -.032, .012), (-.035, -e, .012), (.035, -e, .012), (.085, -.032, .012), (.126, -.020, .02), (.126, .020, .02), (.09, .031, .012), (.030, .012, .01), (-.030, .012, .01), (-.09, .031, .012)])] for o in (-.013, .009, .013)], ABU if yy > .8 else RANGKA, 'segitiga')
    pipa([(0, atas - .04, GP(atas - .04) - .035, .026), (0, .69, GP(.69) - .035, .030)], RANGKA, 14, 'kepala'); pipa([(-.085, *AD, .009), (.085, *AD, .009)], BAJA, 8, 'as'); n = np.array([0, 1, -.47]); n /= np.linalg.norm(n); y = atas - .022
    putar((0, y, GP(y) - .034), n, [(0, .019), (.006, .018), (.0065, .010), (.003, .009), (.003, 1e-9)], ALU, 6, 'kepala'); putar((0, y - .004, GP(y) + .032), n, [(-.02, .023), (.014, .023), (.020, .020), (.020, 1e-9)], PLASTIK, 14, 'kepala'); putar((0, y + .013, GP(y) + .024), n, [(.003, .0125), (.0055, .012), (.0055, 1e-9)], (.30, .30, .31, .35, .7), 12, 'kepala')
    # front caliper on its bracket behind the leg, hoses
    EM = (.030, .030, .032, .42, .45) if rr else (.46, .30, .09, .36, .6); a = GP(.37)
    lempeng(bulat([(a - .098, .405), (a - .058, .425), (a - .030, .405), (a - .030, .330), (a - .062, .305), (a - .098, .325)], .012), -.085, -.050, EM, .007, 'kaliper'); lempeng(bulat([(a - .092, .395), (a - .060, .410), (a - .045, .390), (a - .048, .340), (a - .068, .322), (a - .092, .335)], .010), -.100, -.084, EM, .006, 'kaliper'); lempeng(bulat([(a - .055, .420), (a, .440), (a + .012, .345), (a - .040, .330)], .008), -.098, -.090, RANGKA if rr else PERAK, .002, 'kaliper'); baut([(-.098, .400, a - .040), (-.098, .350, a - .034), (-.100, .366, a - .070)], .0075)
    selang([(-.078, .425, a - .075), (-.100, .47, a - .098), (-.106, .60, .485), (-.070, .72, .435), (-.045, .80, .420), (-.090, atas - .02, .375), (-.165, atas + .005, .345)], .0042, KARET); selang([(.165, atas, .345), (.090, atas - .04, .42), (.05, .82, .43), (.04, .72, .38)], .0045, KARET)
    if not rr: baut([(-.118, *AD)], .012, BAJA)
def spatbor(depan, blk, tinggi=.318):  # front mudguard: a ridge in the middle, a pointed front, ears down to the fork
    uh = lambda V: np.tile([(.80 - Z0) / (Z1 - Z0), .5 + .5 * (Y1 - .60) / (Y1 - Y0)], (len(V), 1)); t = np.array([-1, -.99, -.84, -.5, -.14, 0, .14, .5, .84, .99, 1]); R = []
    for q in np.concatenate([[depan, depan + 3, depan + 7], np.linspace(depan + 14, blk - 8, 13), [blk - 3, blk]]):
        a = np.radians(q); r = np.interp(q, [depan, depan + 12, 95, 125, blk], [tinggi - .002, tinggi + .008, tinggi + .010, tinggi + .003, tinggi + .001]); w = np.interp(q, [depan, depan + 3, depan + 10, depan + 22, 95, blk - 12, blk], [.012, .030, .049, .060, .066, .058, .034]); dl = np.interp(q, [depan, depan + 10, depan + 30, 120, blk], [.006, .020, .040, .044, .022]); g = np.interp(np.abs(t), [0, .14, .5, .84, .99, 1], [0, .002, .007, .015, .62 * dl, dl]); S = [(w * c, r - e) for c, e in zip(t, g)]; R.append([(c, AD[0] + e * np.sin(a), AD[1] + e * np.cos(a)) for c, e in S + [(c * .94, e - .004) for c, e in S[::-1]]])
    kulit(R, CAT, 'spatbor', uh(np.zeros((sum(map(len, R)) + 2, 3)))); return uh

# ---------- engine: one cylinder, two-stroke, water cooled ----------
def geser(i0, dy, dz):  # moves the parts built since i0
    for p in out[i0:]: p['V'] = np.array(p['V']) + [0, dy, dz]
def mesin(rr):
    i0 = len(out); y0, z0 = .396, -.007; BR = PERUNGGU; o = lambda P: bulat([(z0 + a, y0 + c, *r) for a, c, *r in P], .012, 3); AL = (.30, .30, .305, .44, .5)
    lempeng(o([(-.115, .045), (-.08, .095), (.03, .105), (.10, .055), (.115, -.03), (.09, -.085), (-.09, -.095), (-.125, -.03)]), -.098, .098, BR, .010, 'karter'); lempeng(o([(-.10, -.075), (.10, -.070), (.09, -.098), (-.09, -.105)]), -.080, .080, MESIN, .006, 'karter')
    # right side: clutch cover with its silver cap, the water pump ahead of it, the kick starter boss
    lempeng(o([(-.105, .035), (-.070, .083), (.020, .088), (.085, .055), (.125, .000), (.112, -.055), (.060, -.082), (-.075, -.080), (-.110, -.035)]), -.096, -.122, BR, .008, 'tutup_mesin', False); putar((-.120, y0, z0), (-1, 0, 0), [(0, .074), (.016, .072), (.022, .067), (.024, .058), (.022, .0565), (.022, 1e-9)], BR, 32, 'kopling')
    t = np.radians(np.arange(28) * 360 / 28); P = np.column_stack([.0545 * np.cos(t), np.clip(.0545 * np.sin(t), -.0455, .0455)]) + [z0, y0]; lempeng(P, -.140, -.1465, (.56, .56, .57, .30, .8), .002, 'kopling'); lempeng([(z0 - .030, y0 - .0065), (z0 + .030, y0 - .0065), (z0 + .030, y0 + .0065), (z0 - .030, y0 + .0065)], -.1463, -.1470, (.012, .012, .013, .5, .1), .0003, 'celah', False); baut([(-.1462, y0 + c * .030, z0 + a * .031) for a in (1, -1) for c in (1, -1)], .0060, BAJA, .003)
    putar((-.120, y0 - .008, z0 + .092), (-1, 0, 0), [(0, .030), (.012, .029), (.017, .024), (.018, .010), (.023, .009), (.023, 1e-9)], BR, 18, 'pompa'); putar((-.120, y0 - .052, z0 - .062), (-1, 0, 0), [(0, .016), (.010, .015), (.012, .011), (.012, 1e-9)], MESIN2, 14, 'pompa'); putar((-.112, y0 + .030, z0 - .098), (-1, 0, 0), [(-.02, .020), (.016, .019), (.018, .015), (.022, .014), (.022, 1e-9)], (.035, .035, .037, .4, .3), 14, 'pompa')
    baut([(-.1215, y0 + c, z0 + a) for a, c in ((-.092, .040), (-.060, .076), (.022, .080), (.074, .054), (.112, .004), (.103, -.048), (.055, -.074), (-.030, -.074), (-.070, -.074), (-.101, -.030))], .0056, ALU, .005)
    # left side: generator cover, sprocket cover
    lempeng(o([(-.020, .070), (.060, .068), (.112, .020), (.105, -.045), (.055, -.078), (-.020, -.078), (-.045, -.020)]), .096, .118, BR, .008, 'tutup_mesin', False); putar((.116, y0 - .004, z0 + .035), (1, 0, 0), [(0, .062), (.013, .060), (.019, .054), (.020, .036), (.018, .034), (.018, 1e-9)], BR, 26, 'magnet'); baut([(.134, y0 - .004 + .045 * np.sin(a), z0 + .035 + .045 * np.cos(a)) for a in np.radians((45, 135, 225, 315))], .006, ALU, .005)
    lempeng(o([(-.130, .050), (-.050, .060), (-.040, -.040), (-.060, -.075), (-.115, -.070), (-.140, -.020)]), .092, .114, MESIN2, .010, 'tutup_gir', False); [lempeng([(z0 - .124, y0 + e), (z0 - .056, y0 + e + .004), (z0 - .056, y0 + e + .009), (z0 - .124, y0 + e + .005)], .1135, .1150, HITAM, .0004, 'celah', False) for e in (-.030, -.012, .006, .024)]
    # cylinder and head, leaning forward; water stubs, plug, exhaust valve housing, carburettor behind with its rubber and the air box
    a = 24; d = lambda e, q=0., x=0.: (x, y0 + .070 + e * np.cos(np.radians(a)) - q * np.sin(np.radians(a)), z0 + .030 + e * np.sin(np.radians(a)) + q * np.cos(np.radians(a)))
    kotak(d(.030), (.128, .075, .125), a, AL, .008, 'silinder'); kotak(d(.080), (.118, .040, .112), a, AL, .006, 'silinder'); kotak(d(.103), (.130, .010, .122), a, AL, .002, 'silinder'); kotak(d(.125), (.120, .036, .112), a, AL, .010, 'kepala_silinder'); baut([(x, *d(.143, q)[1:]) for x in () for q in ()], .005); [putar(d(.142, q, x), (0, np.cos(np.radians(a)), np.sin(np.radians(a))), [(0, .008), (.007, .0075), (.007, 1e-9)], BAJA, 6, 'baut') for x in (-.045, 0, .045) for q in (-.042, .042)]
    putar(d(.138), (0, np.cos(np.radians(a)), np.sin(np.radians(a))), [(0, .016), (.014, .015), (.016, .009), (.040, .009), (.044, .006), (.044, 1e-9)], KARET, 10, 'busi'); selang([d(.180), d(.190, -.05, -.01), (-.03, y0 + .24, z0 + .06)], .0042, KARET); putar((-.056, *d(.052, .035)[1:]), (-1, 0, 0), [(0, .024), (.016, .023), (.020, .018), (.020, 1e-9)], AL, 14, 'pompa'); putar((.056, *d(.052, .035)[1:]), (1, 0, 0), [(0, .024), (.016, .023), (.020, .018), (.020, 1e-9)], AL, 14, 'pompa')
    pipa([(-.012, y0 + .118, z0 - .010, .026), (-.014, y0 + .134, z0 - .055, .026)], KARET, 12); putar((-.014, y0 + .134, z0 - .052), (0, .25, -1), [(0, .029), (.052, .029), (.054, .024), (.080, .024)], AL, 14, 'karburator'); kotak((-.014, y0 + .100, z0 - .082), (.052, .050, .046), 0, AL, .006, 'karburator'); putar((-.044, y0 + .140, z0 - .082), (-1, 0, 0), [(0, .017), (.010, .016), (.012, 1e-9)], MESIN2, 12, 'karburator'); pipa([(-.014, y0 + .152, z0 - .13, .030), (-.010, y0 + .190, z0 - .20, .036)], KARET, 12)
    kotak((0, .60, -.20), (.155, .16, .14), 10, PLASTIK, .012, 'saringan'); selang([(-.05, y0 + .165, z0 + .10), (-.095, y0 + .15, z0 + .13), (-.105, y0 + .05, z0 + .15), (-.118, y0 - .002, z0 + .125)], .0105, KARET, 8); selang([(-.119, y0 - .018, z0 + .095), (-.125, y0 + .02, z0 + .16), (-.115, y0 + .02, z0 + .235)], .010, KARET, 8); selang([(.05, y0 + .165, z0 + .10), (.09, y0 + .20, z0 + .18), (.10, y0 + .20, z0 + .24)], .0105, KARET, 8); selang([(-.05, y0 + .14, z0 - .08), (-.100, y0 + .10, z0 - .09), (-.115, y0 + .045, z0 - .096)], .004, KARET)
    # radiator
    a = 12; c = np.array([0, .545, .275]); ey, ez = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([0, -np.sin(np.radians(a)), np.cos(np.radians(a))]); tt = lambda x, y, z: c + np.array([x, 0, 0]) + ey * y + ez * z; AR = (.05, .05, .052, .45, .4)
    kotak(c, (.215, .235, .026), a, AR, .003, 'radiator'); p = X._isi('kisi_radiator', [tt(*q) for q in ((-.098, -.110, .0142), (.098, -.110, .0142), (.098, .110, .0142), (-.098, .110, .0142))], [[0, 1, 2], [0, 2, 3]], (.10, .10, .104, .6, .2), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); p['F'] = np.array([[0, 1, 2], [0, 2, 3]]); [kotak(tt(s * .110, 0, .001), (.020, .235, .034), a, MESIN, .005, 'radiator') for s in (1, -1)]; putar(tt(-.085, .118, 0), ey, [(0, .015), (.012, .015), (.016, .010), (.016, 1e-9)], BAJA, 12)
    if not rr: geser(i0, .022, -.022)

# ---------- expansion chamber and silencer, right side ----------
def knalpot(rr):
    dy, dz = (0, 0) if rr else (.012, -.018); HT = (.024, .023, .023, .52, .25); P = kurva([(0, .470, .115), (0, .440, .180), (-.010, .375, .228), (-.022, .290, .232), (-.030, .225, .185), (-.040, .200, .09), (-.052, .196, -.02), (-.066, .200, -.12)] + ([(-.090, .225, -.220), (-.118, .275, -.315), (-.142, .345, -.430), (-.152, .392, -.505)] if rr else [(-.082, .213, -.185)]), 3); N = len(P)
    r = np.interp(np.arange(N), [0, 5, 9, 13, 16, 20, 23, 26, 29, 33], [.024, .027, .037, .047, .051, .050, .040, .028, .023, .021]) if rr else np.interp(np.arange(N), [0, 5, 9, 13, 16, 20, 24], [.024, .028, .040, .050, .054, .053, .045]); pipa(np.column_stack([P + [0, dy, dz], r]), HT, 14, 'ruang_knalpot'); putar(P[0] + [0, dy, dz], P[1] - P[0], [(-.006, .034), (.004, .034), (.004, .024)], BAJA, 12, 'baut')
    for i in (10, 13, 16, 19) if rr else (9, 13, 16, 19): u = (P[i + 1] - P[i - 1]) / np.linalg.norm(P[i + 1] - P[i - 1]); putar(P[i] + [0, dy, dz], u, [(-.002, r[i] - .002), (-.001, r[i] + .0018), (.001, r[i] + .0018), (.002, r[i] - .002)], HT, 14, 'las')  # welds between the cones
    if rr: A, B = np.array([-.152, .392, -.505]), np.array(b(40, 210, .182)) * [-1, 1, 1]
    else: A, B = np.array(h(118, 219, .165)) * [-1, 1, 1], np.array(h(37, 175, .182)) * [-1, 1, 1]
    if not rr:  # a bright cone between chamber and silencer
        Q = P[-1] + [0, dy, dz]; e = lambda t: Q + (A - Q) * t; pipa([(*e(-.02), .040), (*e(.0), .045), (*e(.04), .0455), (*e(.24), .034), (*e(.50), .0235), (*e(.80), .021), (*e(1.02), .021)], CHROM, 18, 'knalpot'); putar(e(.0), A - Q, [(-.004, .046), (-.003, .049), (.004, .049), (.005, .046)], CHROM, 18, 'knalpot')
    d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); putar(A, d, [(-.004, .021), (.002, .030), (.012, .0395), (.014, .0420), (.022, .0432), (.030, .0432), (.033, .0415)], KILAP if not rr else HT, 26, 'knalpot'); putar(A, d, [(.030, .0418), (.032, .0425), (l - .026, .0425), (l - .024, .0418)], CHROM, 28, 'knalpot'); putar(A, d, [(l - .026, .0420), (l - .024, .0440), (l - .010, .0440), (l - .002, .0400), (l + .008, .0250), (l + .008, .0150)], CHROM, 28, 'ujung_knalpot')
    e = B + d * .006; T = np.array(b(24, 207.5, .184) if rr else h(23.5, 172.5, .184)) * [-1, 1, 1]; g = T - e; K = kurva([e - d * .01, e + d * .022, e + d * .035 + (T - e - d * .035) * .4, T], 3); pipa(np.column_stack([K, np.full(len(K), .0165)]), CHROM, 14, 'ujung_knalpot'); u = (K[-1] - K[-2]) / np.linalg.norm(K[-1] - K[-2]); putar(K[-1], u, [(-.001, .0165), (.001, .0172), (.002, .0150), (-.02, .0140), (-.0201, 1e-9)], HITAM, 14, 'ujung_knalpot')
    m = A + d * l * .36; kotak(m + [.016, .046, 0], (.016, .050, .030), 20, ABU if rr else PERAK, .003, 'gantungan_knalpot'); baut([(m[0] - .001 + .0, m[1] + .058, m[2] + .004)], .009, BAJA, .006)

# ---------- swing arm, chain, foot rests that both bikes have ----------
def lengan(rr, m):
    W, g = (ABU, b) if rr else (PERAK, h); S = [((235, 252), (235, 268), .070), ((205, 257), (205, 272), .092), ((170, 262), (170, 276), .100), ((130, 266), (130, 280), .106), ((96, 270), (96, 284), .108), ((84, 272), (84, 283), .108)] if rr else [((165, 203), (165, 219), .075), ((150, 206), (150, 221), .092), ((120, 211), (120, 227), .100), ((95, 216), (95, 231), .105), ((70, 220), (70, 234), .108), ((60, 222), (60, 234), .108)]
    for s in (1, -1):
        pita([(*g(*a, x)[:0:-1], *g(*c, x)[:0:-1], s * x) for a, c, x in S], .028, W, .005, nama='lengan'); kotak((s * .110, AB[0], AB[1] + .004), (.008, .040, .058), 0, BAJA, .003, 'as_belakang'); putar((s * .113, *AB), (s, 0, 0), [(0, .0155), (.009, .0155), (.009, .009), (.016, .009), (.016, 1e-9)], ALU, 6, 'as_belakang'); pipa([(s * .108, AB[0], AB[1] - .02, .0045), (s * .108, AB[0], AB[1] - .058, .0045)], ALU, 6, 'as_belakang')
        P = [np.array(q) * [s, 1, 1] for q in ((.100, .285, -.655), (.092, .235, -.47), (.080, .185, -.305), (.060, .200, -.268), (.040, .235, -.255))]; pipa([(*q, .0085) for q in P], W, 8, 'batang')  # the rod of the rear suspension under the arm
    kotak((0, .335, -.36), (.185, .055, .060), 0, W, .008, 'lengan'); pipa([(-.10, *AB, .011), (.10, *AB, .011)], BAJA, 8, 'as_belakang'); pipa([(-.13, .368, -.150, .017), (.13, .368, -.150, .017)], RANGKA, 10); kotak((0, .225, -.255), (.10, .045, .04), 0, RANGKA)
    A, B = np.array([0, .615, -.285]), np.array([0, .27, -.250]); pipa([(*A, .018), (*(A * .55 + B * .45), .018), (*(A * .54 + B * .46), .009), (*B, .009)], MESIN, 8); t = np.linspace(0, 1, 40); q = t * 6.5 * 2 * np.pi; d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*(A + (B - A) * (.1 + .8 * a) + .034 * (u * np.cos(c) + v * np.sin(c))), .0062) for a, c in zip(t, q)], (.30, .012, .012, .35, .1) if rr else (.045, .045, .047, .35, .1), 4, 'per')
    mundur = AB[1] + .70; donor(m, X_K(m, 32), (-.012, AB[0] - .3, mundur), (.40, .40, .41, .38, .75), AB, 'gir'); donor(m, X_K(m, 45), (-.012, AB[0] - .3, mundur), MESIN if rr else PERAK, nama='kaliper'); donor(m, X_K(m, 50, 177, 179), (-.012, AB[0] - .3, mundur), MESIN if rr else (.46, .30, .09, .36, .6), nama='kaliper'); C.rantai((.365, -.085))
    lempeng(bulat([(-.700, .440), (-.650, .452), (-.330, .468), (-.300, .455), (-.300, .425), (-.64, .418), (-.700, .425)], .008), .086, .112, PLASTIK, .004, 'tutup_rantai')  # the long cover above the chain
    R = []
    for a in np.radians(np.linspace(97, 22 if rr else 20, 15)): q = np.degrees(a); r = np.interp(q, [14, 60, 100], [.338, .334, .330]) + (0 if rr else .006); w = .066 * np.interp(q, [14, 26, 70, 97], [.8, 1, 1, .7]); t = np.linspace(-1, 1, 7); S = [(w * c, r - .045 * abs(c) ** 3) for c in t]; R.append([(c, AB[0] + e * np.sin(a), AB[1] + e * np.cos(a)) for c, e in S + [(c * .95, e - .004) for c, e in reversed(S)]])
    kulit(R, PLASTIK, 'spatbor_belakang')
def pijakan(rr, y, z):  # rider's pegs, brake pedal, gear lever; y, z: root of the peg
    for s in (1, -1): kotak((s * .150, y, z), (.030, .030, .034), 0, ALU, .004, 'pijakan'); pipa([(s * .158, y, z, .010), (s * .166, y, z, .0125), (s * .238, y + .004, z - .004, .0125), (s * .246, y + .004, z - .004, .009)], KARET, 10, 'pijakan'); pipa([(s * .236, y - .008, z - .004, .004), (s * .240, y - .036, z - .006, .004)], ALU, 6, 'pijakan')
    pipa([(-.150, y - .030, z + .020, .008), (-.152, y - .058, z + .070, .007), (-.156, y - .052, z + .150, .007), (-.158, y - .036, z + .182, .007)], ALU if not rr else RANGKA, 7, 'pedal'); kotak((-.178, y - .034, z + .182), (.044, .011, .022), 0, ALU, .003, 'pedal')
    pipa([(.150, y - .010, z + .075, .007), (.154, y + .006, z + .165, .0065)], ALU if not rr else RANGKA, 7, 'pedal'); pipa([(.154, y + .006, z + .165, .008), (.196, y + .006, z + .165, .008)], KARET, 8, 'pedal'); pipa([(.146, y - .010, z + .072, .0045), (.142, y + .030, z + .110, .0045), (.130, y + .040, z + .14, .0045)], BAJA, 6, 'pedal')
    pipa([(.112, .262, -.155, .013), (.128, .232, -.21, .0105), (.136, .205, -.36, .0095)], RANGKA if rr else PERAK, 8, 'standar'); kotak((.140, .202, -.375), (.034, .012, .046), 0, RANGKA, .003, 'standar'); kotak((.108, .272, -.150), (.03, .05, .05), 0, RANGKA, .004, 'standar')

# ---------- bars and dials ----------
def stang(m, OJ, a, c, atas):  # levers, switches and grips of the donor on tubes clamped over the fork; OJ: outer end of the grip; a: droop, c: sweep added
    q = m.V[m.F]; k = m.komp.max() + 1; y0, x0 = np.full(k, 9.), np.full(k, 9.); np.minimum.at(y0, m.komp, q[:, :, 1].min(1)); np.minimum.at(x0, m.komp, np.abs(q[:, :, 0]).min(1)); kend = m.ada & (y0 > .995)[m.komp] & (x0 > .135)[m.komp]
    def pindah(V): s = np.sign(V[:, 0]); x, y, z = np.abs(V[:, 0]) - .369, V[:, 1] - 1.059, V[:, 2] - .252; e, f = np.radians(-c), np.radians(a); x, z = x * np.cos(e) - z * np.sin(e), x * np.sin(e) + z * np.cos(e); x, y = x * np.cos(f) + y * np.sin(f), -x * np.sin(f) + y * np.cos(f); return np.column_stack([s * (OJ[0] + x), OJ[1] + y, OJ[2] + z]) - V
    donor(m, kend, pindah, tukar=lambda G: np.where(G[:, :1] > .3, np.where(G[:, 1:2] < .1, G, np.array([.03, .03, .032, .4, .5])), G), nama='stang')
    for s in (1, -1): A = np.array([[s * .369, 1.059, .252], [s * .179, 1.064, .335]]); A = A + pindah(A); d = (A[1] - A[0]) / np.linalg.norm(A[1] - A[0]); e = A[1] + d * (abs(A[1][0]) - .105) / abs(d[0]); pipa([(*(A[0] - d * .004), .0111), (*e, .0125)], RANGKA, 10, 'stang'); putar(A[0], -d, [(0, .0165), (.024, .0165), (.028, .013), (.028, 1e-9)], PLASTIK, 12, 'ujung_stang'); yy = min(e[1] - .006, atas - .012); putar(np.array([s * .098, yy, GP(yy)]), (0, 1, -.47), [(-.014, .022), (-.014, .029), (.018, .029), (.020, .022)], ABU, 14, 'stang'); pipa([(*e, .012), (s * .098, yy + .002, GP(yy) + .018, .014)], ABU, 8, 'stang')
    putar((-.150, atas + .010, .385), (0, 1, -.1), [(0, .012), (.003, .019), (.026, .021), (.027, .023), (.036, .023), (.038, .019), (.038, 1e-9)], PLASTIK, 14, 'minyak_rem')
def jam(o, k, miring):  # the panel with three round dials, drawn; its rims are real
    o = np.array(o, float); n = np.array([0, np.cos(np.radians(miring)), -np.sin(np.radians(miring))]); u, v = np.array([-1., 0, 0]), np.cross(n, [-1., 0, 0]); v *= np.sign(v[1]); T = lambda a, c, e=0.: o + (u * a + v * c) * k + n * e; w, t = .100, .061
    S = bulat([(-.100, -.030, .02), (-.075, -.052, .02), (.085, -.050, .02), (.100, -.030, .02), (.100, .032, .012), (.050, .036, .01), (.030, .058, .012), (-.035, .058, .012), (-.055, .030, .012), (-.100, .026, .012)], .01); bt = lambda f, e: [T(p[0] * f, p[1] * f, e) for p in S]
    kulit([bt(.55, -.045), bt(.92, -.036), bt(1.03, -.008), bt(1.03, .001), bt(1.0, .0035)], PLASTIK, 'jam'); uv = lambda a, c: (LAYAR[0] + LAYAR[2] * (.5 + a / (2 * w)), LAYAR[1] + LAYAR[3] * (.5 - c / (2 * t))); V = [T(0, 0, .0042)] + bt(.985, .0042); p = X._isi('layar', V, [[0, i + 1, (i + 1) % len(S) + 1] for i in range(len(S))], (1.05, 1.05, 1.05, .6, 0), [uv(0, 0)] + [uv(*(q * .985)) for q in S]); e = p['V'][p['F']]; r = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]) @ n < 0; p['F'][r] = p['F'][r][:, ::-1]
    for x, y, r in ((.175, .60, .30), (.50, .47, .385), (.83, .66, .21)): c = T((x - .5) * 2 * w, (.5 - y) * 2 * t, .0042); r = r * 2 * t * k; putar(c, n, [(-.002, r * 1.12), (.006, r * 1.12), (.0085, r * 1.07), (.0065, r * 1.0), (.0005, r * .99)], (.010, .010, .011, .35, .1), 24, 'jam')
def spion(kaki, tengah, w, t, kerut=.010):  # a mirror: foot, stem, housing with a flat edge, glass
    for s in (1, -1):
        A, c = np.array(kaki) * [s, 1, 1], np.array(tengah) * [s, 1, 1]; n = np.array([-s * .14, .04, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); u *= np.sign(u[0]) * s; v = np.cross(n, u); v *= np.sign(v[1]); O = bulat([(-w * .92, -t * .70, .018), (-w * .30, -t, .02), (w * .62, -t * .92, .02), (w, -t * .30, .02), (w * .90, t * .62, .02), (w * .35, t, .02), (-w * .62, t * .95, .02), (-w, t * .25, .02)], .01, 3); lp = lambda k, d, g=0: [c + u * (p[0] * k + g) + v * p[1] * k + n * d for p in O]
        kulit([lp(.20, -.044, -.010), lp(.60, -.036, -.005), lp(.93, -.016), lp(1, -.004), lp(1, .001), lp(.97, .0035)], PLASTIK, 'spion'); kulit([lp(.92, .0), lp(.91, .0042)], (.5, .55, .6, .05, 1), 'cermin'); j = c - u * w * .72 - v * t * .55 - n * .018; yield s, A, j
def sein(c, s, g=1., belakang=False):  # an indicator on a short stem: black housing, amber glass outward
    c = np.array(c, float) * [s, 1, 1]; f = -1 if belakang else 1; O = lambda k, e: [c + [s * e, y * k, f * z * k] for y, z in ((.000, -.034), (-.013, -.022), (-.017, .004), (-.012, .024), (0, .032), (.012, .024), (.016, .004), (.012, -.022))]
    kulit([O(.45 * g, -.030), O(.80 * g, -.022), O(1. * g, -.004), O(1. * g, .004)], PLASTIK, 'sein'); kulit([O(.96 * g, .003), O(.90 * g, .010), O(.62 * g, .017), O(.25 * g, .019)], AMBER, 'sein')

# ---------- tank and seat ----------
def tangki(m, at, bw, le, tutup, bh=.80, lutut=.012, bahu=.022, akhir=None):
    """Rings along z, half of each from the middle of the top down the +x side: a slightly hollow top, a ridge, a flat side that leans out to the widest line, a face that goes in below it. at, bw, le: top, lower edge and half width over z."""
    at, bw, le = garis(at), garis(bw), garis(le); z0, z1 = akhir; zz = np.concatenate([[z0, z0 + .004, z0 + .012, z0 + .026, z0 + .045], np.linspace(z0 + .07, z1 - .06, 14), [z1 - .040, z1 - .024, z1 - .012, z1 - .004, z1]])
    def ring(z):
        f = np.clip((z - z0) / (z1 - z0), 0, 1); t, w, e = at(z), le(z), min(bw(z), at(z) - .012); S = np.array([w * bh, t - bahu * (.5 + .5 * np.sin(np.pi * f))]); W_ = np.array([w, e + (S[1] - e) * np.interp(f, [0, .35, .65, 1], [.40, .42, .52, .50])]); B = np.array([w * np.interp(f, [0, .4, 1], [.95, .90, .92]), e]); H = [np.array([0, t]), np.array([S[0] * .52, t - (t - S[1]) * .28])]; K = (S + W_) / 2 - np.array([lutut * np.interp(f, [0, .1, .4, .62], [0, 1, 1, 0]), 0])
        for a, c, d, r in ((H[1], S, K, .006), (S, K, W_, .02), (K, W_, B, .010)): p, q = a - c, d - c; lp, lq = np.linalg.norm(p), np.linalg.norm(q); H += [c + p / lp * min(r, lp * .4), c + q / lq * min(r, lq * .4)]
        H = np.array(H + [B]); return np.column_stack([H, np.full(len(H), z)])
    R = [(lambda q: np.vstack([q, q[:0:-1] * [-1, 1, 1]]))(ring(z)) for z in zz]; V = np.vstack(R + [[R[0].mean(0)], [R[-1].mean(0)]]); kulit(R, CAT, 'tangki', uvsisi(V)); yt = at(tutup)
    donor(m, X_K(m, 93), (0, 0, 0), (.45, .45, .46, .30, .75), nama='tutup_tangki'); c = out[-1]['V']; out[-1]['V'] = c - [c[:, 0].mean(), c[:, 1].min() - yt - .002, c[:, 2].mean() - tutup]; putar((0, yt - .004, tutup), (0, 1, 0), [(0, .050), (.0055, .050), (.0068, .047), (.0068, 1e-9)], (.52, .52, .53, .28, .8), 28, 'tutup_tangki')
def bantal(zz, top, bot, wid, e=3.):
    t, c_, w = garis(top), garis(bot), garis(wid); a = np.radians([-150, -90, -30, -4, 12, 28, 46, 68, 90, 112, 134, 152, 168, 184]); R = []
    for z in zz: T, B, W = t(z), min(c_(z), t(z) - .006), w(z); c = B + .45 * (T - B); cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (T - c) * np.abs(sn) ** (2 / e), c - (c - B) * np.abs(sn) ** .5); x = W * np.sign(cs) * np.abs(cs) ** (2 / e); R.append(np.column_stack([x, y, np.full(len(a), z)]))
    kulit(R, JOK, 'jok')
def lampu_ekor(P, g):  # P: outline of half the glass from the top in the middle; the drawing spans its box
    P = np.array(P); lo, hi = P[:, 1].min(), P[:, 1].max(); w = P[:, 0].max(); bid([tuple(p) for p in P], (.50, .010, .012, .14, 0), (0, .20, -.98), nama='lampu_belakang', h=.03, tepi=.03, uv=lambda V: np.column_stack([EKOR[0] + EKOR[2] * np.clip(.5 + V[:, 0] / (2 * w), .01, .99), EKOR[1] + EKOR[3] * np.clip((hi - V[:, 1]) / (hi - lo), .01, .99)]), balik=None, bibir=.012)
def pelat_dudukan(P, w):  # the arm under the tail that carries the number plate: stations (z, y, half height)
    kulit([[(x, y + q, z) for x, q in bulat([(-w * .7, t), (-w, 0), (-w * .8, -t), (w * .8, -t), (w, 0), (w * .7, t)], .003)] for z, y, t in P], PLASTIK, 'gantungan')

# ---------- Ninja RR ----------
KACA = [(0, .895, .688), (.040, .902, .678), (.085, .933, .640), (.118, .975, .585), (.146, 1.020, .520), (.168, 1.050, .455)]  # lower edge of the screen, from the middle out
BUSUR = [(0, 1.108, .447), (.045, 1.106, .447), (.085, 1.098, .448), (.125, 1.080, .450), (.168, 1.050, .455)]  # its upper edge
def fairing():
    W1, W2, D1, D2, D3 = (.206, .895, .560), (.206, .838, .605), (.190, .795, .645), (.158, .757, .690), (.112, .722, .712); LB, LA, LT = (.080, .757, .712), (.106, .864, .672), (0, .836, .728)
    TL = [KACA[5], (.176, 1.056, .435), (.165, 1.012, .398, .006), (.203, .966, .515)]; DG = [(.068, .700, .745), (0, .690, .757), (0, .737, .764)]
    bid(KACA[:5] + TL + [W1, W2, D1, D2, D3] + DG + [LB, LA, LT], CAT, (.55, .42, .72), [(.155, .900, .622), (.150, .960, .570), (.180, .990, .490), (.060, .868, .705), (.140, .820, .665), (.100, .735, .722), (.045, .718, .757)], 'muka', h=.030, tepi=.026, uv=uvmuka, bibir=.008)
    jl = lambda V: np.column_stack([LAMPU[0] + LAMPU[2] * np.clip(np.abs(V[:, 0]) / .12, .01, .99), LAMPU[1] + LAMPU[3] * np.clip((.88 - V[:, 1]) / .15, .01, .99)]); bid([LT, LA, LB, (0, .737, .764)], (.95, .96, .99, .08, .10), (0, .15, 1), [(.05, .800, .735), (0, .79, .748)], 'lampu', h=.03, tepi=.035, uv=jl, balik=None, bibir=.004, maju=-.004)
    jala([[(0, .690, .757), (.068, .700, .745), (.112, .722, .712), (.158, .757, .690)], [(0, .705, .66), (.060, .712, .65), (.105, .730, .63), (.150, .755, .61)]], KILAP, 'dagu', (0, -1, .2))
    # side panel: from the cockpit over the shoulder to the hook behind the tank, the front edge down to the bolt
    atas = [(.214, .808, .585), (.223, .803, .50), (.217, .798, .42), (.198, .782, .33), (.170, .752, .24), (.148, .715, .16), (.138, .682, .10)]; kait = [(.172, .662, .128), (.190, .628, .150), (.194, .582, .132), (.192, .539, .064)]; SM = [(.200, .528, .098), (.207, .470, .190), (.202, .407, .285)]; DP = [(.213, .468, .332), (.222, .515, .383), (.224, .583, .447), (.208, .642, .530), (.172, .686, .610)]
    N = bid([W2] + atas + kait + SM + DP + [D3, D2, D1], CAT, (1, .18, .25), [(.236, .705, .40), (.238, .645, .335), (.230, .725, .52), (.218, .600, .215), (.226, .540, .27), (.200, .690, .19), (.218, .765, .49), (.190, .735, .625)], 'fairing', h=.036, tepi=.030, bibir=.009)
    a = np.array([1, .18, .25]); a /= np.linalg.norm(a); e1 = np.cross([0, 1., 0], a); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
    def tempel(P, mat, maju, nama):  # a flat piece laid on the side panel, both sides
        V2, T, _ = C.isi_rapat(bulat([(np.dot((0, y, z), e1), np.dot((0, y, z), e2)) for z, y in P], .004), .03, .02); V = N(V2, maju)
        for s in (1, -1): t = V[T] * [s, 1, 1]; r = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ (a * [s, 1, 1])).sum() > 0; out.append(dict(name=nama, V=V * [s, 1, 1], F=T if r else T[:, ::-1], mat=mat, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))
    tempel([(.145, .560), (.205, .622), (.330, .672), (.352, .666), (.265, .617), (.180, .560)], HITAM, .0035, 'celah')  # the long opening
    TD = [(.208, .642, .526), (.222, .583, .443), (.220, .515, .379), (.211, .468, .328), (.200, .407, .281), (.194, .345, .296), (.170, .245, .318), (.132, .158, .338)]; jala([TD, [(x * .60, y + .01, z - .055) for x, y, z in TD]], PLASTIK, 'dinding', (0, 0, 1))  # the front edge turns inward, dark, and hides the header
    # belly: engine edge, seam, front edge, bottom, the tail under the clutch
    bid([(.213, .507, .012), (.200, .528, .098), (.207, .470, .190), (.202, .407, .285), (.196, .345, .300), (.172, .245, .322), (.134, .155, .342), (.126, .167, .20), (.127, .180, .08), (.134, .200, -.03), (.142, .212, -.105), (.146, .246, -.160), (.150, .272, -.055), (.157, .291, -.010), (.178, .355, .092), (.190, .425, .050)], CAT, (1, -.08, .15), [(.198, .43, .19), (.180, .30, .20), (.160, .22, .15), (.200, .48, .10), (.178, .30, .28)], 'perut', h=.040, tepi=.034, bibir=.009)
    kulit([[(x, y, z) for x, y in ((-w, c + .03), (-w, c + .005), (-w * .8, c), (w * .8, c), (w, c + .005), (w, c + .03))] for z, w, c in ((.12, .080, .158), (.25, .085, .154), (.335, .060, .160))], PLASTIK, 'perut_bawah')
    putar((-.150, .330, .150), (.25, .15, 1), [(-.05, .013), (.05, .013)], ABU, 10, 'pipa_air'); baut([(s * x, y, z) for s in (1, -1) for x, y, z in ((.204, .404, .272), (.204, .509, .070), (.144, .226, -.008), (.236, .690, .330))], .0075, ALU)
    lempeng(bulat([(.30, .70), (.42, .705), (.58, .725), (.70, .735), (.70, .745), (.58, .750), (.30, .735)], .006), -.14, .14, PLASTIK, .003, 'dinding'); jala([[(.040, .700, .73), (.100, .710, .69), (.155, .715, .61), (.190, .680, .54), (.200, .620, .47)], [(.040, .705, .60), (.090, .705, .57), (.125, .700, .52), (.150, .660, .46), (.155, .60, .40)]], PLASTIK, 'dinding', (0, -1, .4))
    # screen: the body has its rim, the dark foot and the bolts; the clear sheet is drawn by the game (KACA_ASLI in modif.js)
    pipa([(*p, .0026) for p in kurva([(-x, y, z) for x, y, z in BUSUR[:0:-1]] + BUSUR, 2)], (.05, .055, .06, .12, .1), 5, 'kaca'); M = [np.array(p) for p in KACA[:4]] + [np.array(KACA[4]) * .5 + np.array(KACA[3]) * .5]; at = lambda p, y: np.array([p[0] * (1 - .25 * (y - p[1]) / .1), y, p[2] - (y - p[1]) * 1.05]); jala([[tuple(p + [0, .001, .001]) for p in M], [tuple(at(p, max(p[1], min(.950, p[1] + .035))) + [0, .003, .003]) for p in M], [tuple(at(p, max(p[1] + .0005, .955)) + [0, .002, .002]) for p in M]], (.012, .013, .016, .09, 0), 'kaca', (0, .6, .8))
    [putar((s * x, y, z), a_, [(0, .0068), (.0035, .0062), (.0038, .003), (.0025, 1e-9)], BAJA, 8, 'baut') for s in (1, -1) for x, y, z, a_ in ((.100, .945, .626, (s * .5, .6, .7)), (.136, .995, .558, (s * .6, .5, .6)))]
    for s, A, j in spion((.182, .985, .500), (.278, 1.096, .468), .062, .046): pipa([(*(A + [0, -.012, .010]), .020), (*A, .019), (*(A * .55 + j * .45), .0135), (*j, .011)], PLASTIK, 10, 'spion')
    for s in (1, -1): pipa([(s * .228, .690, .505, .012), (s * .250, .690, .500, .009)], KARET, 8, 'sein'); sein((.272, .688, .492), s)
def kokpit_rr(m):
    stang(m, (.358, .903, .229), 14, -4, .945); jam((0, .940, .462), 1., 44)
    for s in (1, -1): jala([[(s * .035, .895, .650), (s * .095, .930, .615), (s * .150, .985, .530)], [(s * .060, .900, .560), (s * .110, .915, .540), (s * .165, .955, .480)], [(s * .100, .850, .520), (s * .150, .840, .520), (s * .195, .840, .500)], [(s * .110, .790, .44), (s * .150, .785, .45), (s * .200, .795, .46)]], PLASTIK, 'kokpit', (-s * .5, .7, -.6), cermin=False); p = out[-1]; k = len(p['V']); p['F'] = np.vstack([p['F'], p['F'][:, ::-1] + k]); p['V'] = np.vstack([p['V'], p['V'] - [0, .003, -.003]]); p['UV'] = np.tile(X.PUTIH, (2 * k, 1))
    kotak((0, .885, .50), (.10, .06, .05), 30, PLASTIK, .006, 'kokpit'); kotak((0, .860, .60), (.12, .02, .15), -35, PLASTIK, .004, 'kokpit')
def badan_rr(m):
    f = lambda L, x=0.: [b(a, c, x)[:0:-1] for a, c in L]
    tangki(m, f([(206, 168), (213, 157), (221, 147), (231, 134), (243, 125), (258, 121.5), (281, 121.5), (310, 125.5), (335, 130.5), (347, 135), (354, 141), (359, 150)]), f([(206, 175), (222, 182), (245, 186), (262, 182), (285, 176), (300, 172), (320, 158), (340, 151), (359, 153)], .12), [(-.275, .085), (-.262, .104), (-.23, .118), (-.17, .126), (-.10, .139), (-.02, .153), (.05, .158), (.12, .152), (.19, .134), (.25, .108), (.285, .082), (.31, .050)], .035, akhir=(-.270, .302), lutut=.014)
    bantal(np.concatenate([[-.196, -.200, -.208], np.linspace(-.225, -.535, 15), [-.556, -.570, -.578]]), f([(226, 146), (222, 145.5), (205, 149.5), (185, 148), (160, 143), (140, 138), (125, 139), (119, 143)]), f([(228, 160), (205, 174), (180, 166), (155, 158), (135, 149), (119, 148)]), [(-.196, .080), (-.23, .088), (-.29, .098), (-.36, .114), (-.44, .130), (-.52, .130), (-.578, .112)], 3.2)
    bantal(np.concatenate([[-.574, -.580, -.592], np.linspace(-.61, -.80, 9), [-.822, -.836]]), f([(127, 143), (124, 137), (118, 128), (112, 121.5), (105, 118.5), (90, 114.5), (70, 111), (60, 110), (54, 112)]), f([(127, 148), (112, 139), (90, 129), (70, 120), (54, 115)]), [(-.574, .066), (-.592, .088), (-.62, .098), (-.68, .092), (-.78, .072), (-.836, .054)], 3.4)
    kulit([[(x, y, z) for x, y in bulat([(-w, c), (-w * .9, a), (w * .9, a), (w, c)], .006)] for z, w, a, c in ((-.44, .115, .765, .72), (-.56, .120, .785, .74), (-.70, .098, .835, .80), (-.83, .068, .885, .855), (-.90, .060, .910, .885))], PLASTIK, 'ekor_dalam')
    # tail panel: a ridge from the lamp to the corner beside the rider's seat, a flat side below it
    RG = [(.050, .925, -.900), (.074, .902, -.840), (.098, .872, -.755), (.122, .838, -.660), (.138, .808, -.590), (.146, .775, -.530)]; DL = [(.105, .815, -.575), (.088, .842, -.625), (.082, .878, -.735), (.062, .908, -.835), (.040, .930, -.905)]
    bid(RG[:5] + DL, CAT, (.5, .86, 0), nama='ekor', h=.035, tepi=.034, bibir=.006); bid(RG + [(.149, .735, -.485), (.146, .692, -.445), (.143, .658, -.420, .004), (.140, .656, -.500), (.140, .668, -.560), (.136, .715, -.620), (.118, .775, -.725), (.094, .828, -.820), (.064, .862, -.888)], CAT, (1, .05, -.18), [(.154, .745, -.56), (.152, .700, -.52), (.138, .795, -.66), (.112, .848, -.77)], 'ekor', h=.032, tepi=.030, bibir=.009)
    dua(bulat([(-.655, .745), (-.632, .765), (-.602, .706), (-.606, .700), (-.628, .715)], .004), .118, .1495, HITAM, .001, 'celah')
    lampu_ekor([(0, .928, -.918), (.052, .922, -.908), (.062, .905, -.898), (.046, .860, -.892), (0, .853, -.898)], 1); jala([[(0, .932, -.915), (.040, .932, -.908), (.056, .925, -.900)], [(0, .934, -.86), (.040, .926, -.85), (.066, .908, -.83)]], PLASTIK, 'ekor_dalam', (0, 1, 0))
    kulit([[(x, y, z) for x, y in bulat([(-w, a), (-w * .75, c), (w * .75, c), (w, a)], .008)] for z, w, a, c in ((-.40, .110, .690, .600), (-.52, .118, .690, .628), (-.62, .118, .730, .672), (-.74, .098, .790, .738), (-.84, .076, .840, .795), (-.895, .058, .860, .832))], PLASTIK, 'buntut')
    # textured cover between seat, tank and frame
    bid([b(X_, Y_, x) for X_, Y_, x in ((152, 180, .128), (160, 160, .128), (180, 168, .118), (205, 176, .112), (222, 184, .112), (245, 188, .118), (275, 193, .124), (287, 197, .128), (262, 201, .136), (232, 209, .142), (216, 219, .140), (196, 210, .140), (172, 196, .136))], (.022, .022, .024, .62, 0), (1, .25, 0), [b(200, 192, .140), b(240, 197, .137), b(180, 180, .134)], 'tutup_samping', h=.05, tepi=.045, bibir=.008); dua(bulat(sis([(212, 196), (246, 195), (262, 199), (232, 205), (222, 206)], .14), .004), .110, .1435, HITAM, .001, 'celah'); baut([(s * .137, *b(268, 197, .137)[1:]) for s in (1, -1)], .008, RANGKA)
    # plate holder, indicators
    pelat_dudukan([(-.78, .790, .020), (-.84, .785, .024), (-.885, .770, .022), (-.900, .745, .016), (-.925, .700, .012), (-.952, .640, .010), (-.965, .605, .008)], .036); kotak((0, .608, -.972), (.070, .036, .012), 24, MERAH, .003, 'pantul'); kotak((0, .752, -.912), (.045, .012, .026), 20, (.7, .7, .66, .3, 0), .003, 'lampu_plat')
    for s in (1, -1): pipa([(s * .025, .775, -.862, .012), (s * .085, .765, -.850, .010), (s * .120, .762, -.846, .009)], KARET, 8, 'sein'); sein((.146, .760, -.842), s, 1.05, True)
def rangka_rr():
    for s in (1, -1):
        pipa([(*p, .0185) for p in kurva([(s * .040, .800, .345), (s * .085, .735, .235), (s * .117, *b(300, 187, .117)[1:]), (s * .126, *b(262, 201, .126)[1:]), (s * .130, *b(220, 220, .130)[1:])], 3)], ABU, 12, 'rangka'); pipa([(s * .118, *b(218, 222, .118)[1:], .012), (s * .114, *b(160, 197, .114)[1:], .012), (s * .096, .690, -.60, .010)], ABU, 8, 'rangka')
        HB = np.array([s * .182, .476, -.535]); [pipa([(*(np.array([s * .114, y, z])), .015), (s * .128, y - .008, z - .008, .0095), (*(HB * .75 + np.array([s * .13, y, z]) * .25), .0095), (*HB, .013)], ABU, 8, 'gantungan_kaki') for y, z in ((.583, -.446), (.551, -.393))]; baut([(s * .129, .583, -.446), (s * .129, .551, -.393)], .009, ALU, .006)
        a, c = np.array([s * .190, .478, -.532]), np.array([s * .204, .552, -.602]); kulit([[p + np.array([x, 0, 0]) + np.array([0, .7, .7]) * z for x, z in ((-.013, -.007), (.013, -.007), (.013, .007), (-.013, .007))] for p in (a, a * .5 + c * .5, c)], ALU, 'pijakan_belakang'); kotak(HB + [s * .004, 0, 0], (.030, .036, .036), 30, ABU, .005, 'pijakan_belakang')
        lempeng(bulat(sis([(182, 232), (199, 229.5), (212, 246), (222, 254), (230, 277), (222, 280), (206, 268), (190, 262)], .15), .005), s * .134, s * .140, PERAK, .002, 'pelat_kaki'); lempeng(bulat(sis([(206, 252), (221, 256), (228, 276), (208, 266)], .15), .004), s * .139, s * .143, PERAK, .001, 'pelat_kaki'); baut([(s * .141, *b(a_, c_, .14)[1:]) for a_, c_ in ((201, 236), (202, 253), (218, 253), (226, 274))], .0075, ALU, .005)
    P = bulat(sis([(212, 224), (224, 214), (247, 206), (246, 222), (240, 236), (243, 262), (249, 280), (226, 280), (218, 262)], .13), .007); dua(P, .098, .138, ABU, .007, 'rangka'); dua(bulat(sis([(222, 226), (236, 220), (236, 232), (231, 250), (226, 248)], .13), .005), .136, .1384, (.050, .047, .047, .5, .4), .0004, 'celah', False)
    for s in (1, -1): [putar((s * .137, y, z), (s, 0, 0), [(0, r), (.004, r * .97), (.0055, r * .85), (.0055, 1e-9)], (.40, .40, .41, .35, .7), 18, 'poros') for y, z, r in ((.384, -.151, .021), (.341, -.133, .016))]; pipa([(s * .112, .290, -.130, .012), (s * .108, .285, .02, .012), (s * .090, .300, .12, .011)], ABU, 8, 'rangka')
    kotak((0, .700, -.33), (.18, .07, .30), 6, HITAM); kotak((0, .70, -.02), (.16, .10, .42), 0, HITAM); kotak((0, .625, .13), (.10, .10, .16), 0, HITAM); kotak((0, .63, -.40), (.16, .07, .20), 14, HITAM)

# ---------- Ninja R ----------
def kedok():  # a small cowl round the headlamp with a short dark screen
    AT = [(0, .985, .612), (.050, .995, .598), (.090, 1.018, .548), (.116, 1.040, .470)]; BL = [(.126, 1.036, .398, .008), (.140, .955, .418), (.142, .895, .450, .010), (.132, .850, .488), (.105, .805, .545), (.060, .772, .600), (0, .762, .622), (0, .792, .648)]; LP = [(.070, .808, .622), (.092, .915, .586), (0, .925, .636)]
    bid(AT + BL + LP, CAT, (.55, .32, .77), [(.118, .985, .500), (.122, .900, .540), (.112, .850, .570), (.050, .955, .616), (.080, .955, .585), (.040, .778, .628)], 'muka', h=.030, tepi=.026, bibir=.007)
    jl = lambda V: np.column_stack([LAMPU[0] + LAMPU[2] * np.clip(np.abs(V[:, 0]) / .105, .01, .99), LAMPU[1] + LAMPU[3] * np.clip((.930 - V[:, 1]) / .148, .01, .99)]); bid([LP[2], LP[1], LP[0], (0, .792, .648)], (.95, .96, .99, .08, .10), (0, .10, 1), [(.045, .86, .632), (0, .86, .648)], 'lampu', h=.03, tepi=.035, uv=jl, balik=None, bibir=.004, maju=-.004)
    B = [(0, 1.140, .462), (.040, 1.136, .460), (.075, 1.112, .458), (.100, 1.075, .462), (.116, 1.040, .470)]; Q = [(0, 1.070, .548), (.042, 1.072, .540), (.080, 1.068, .510), (.106, 1.056, .468), (.1165, 1.041, .470)]; A = [AT[0], AT[1], AT[2], (.108, 1.032, .500), (.1163, 1.040, .470)]
    jala([A, Q, B], (.010, .011, .013, .08, 0), 'kaca', (.2, .5, .8)); jala([[tuple(np.array(p) - [0, .002, .003]) for p in r] for r in (A, Q, B)], PLASTIK, 'kedok_dalam', (0, -.5, -.8)); pipa([(*p, .0026) for p in kurva([(-x, y, z) for x, y, z in B[:0:-1]] + B, 2)], (.012, .012, .013, .3, 0), 5, 'kaca')
    kulit([[(x, y, z) for x, y in bulat([(-w, c), (-w, a), (w, a), (w, c)], .012)] for z, w, a, c in ((.572, .060, .945, .805), (.52, .096, .985, .815), (.44, .100, .965, .850))], HITAM, 'kedok_dalam'); jala([[(0, .984, .606), (.048, .992, .592), (.087, 1.014, .545), (.112, 1.034, .470)], [(0, .975, .40), (.040, .975, .40), (.075, .975, .40), (.095, .975, .40)]], HITAM, 'kedok_dalam', (0, 1, -.2)); kotak((0, .765, .560), (.10, .018, .09), -20, PLASTIK, .004, 'kedok_dalam'); lempeng(bulat([(.590, .770), (.612, .770), (.700, .705), (.690, .695), (.60, .745)], .004), -.030, .030, PLASTIK, .003, 'plat_depan')
    for s in (1, -1): pipa([(s * .085, .855, .470, .010), (s * .130, .860, .466, .010), (s * .155, .862, .466, .008)], KARET, 8, 'sein'); sein((.178, .864, .468), s, 1.05); pipa([(s * .095, .845, GP(.845) + .012, .008), (s * .100, .850, .455, .008)], RANGKA, 7, 'kepala')
    for s, A, j in spion((.200, 1.000, .300), (.305, 1.158, .268), .056, .040): pipa([(*A, .009), (*(A + [s * .008, .055, .002]), .0058), (*(A * .4 + j * .6 + [0, .012, 0]), .0055), (*j, .0075)], RANGKA, 7, 'spion')
def badan_r(m):
    stang(m, (.355, .952, .205), 9, -2, .975); jam((0, 1.022, .432), .84, 38); f = lambda L, x=0.: [h(a, c, x)[:0:-1] for a, c in L]
    kulit([[(x, y, z) for x, y in bulat([(-w, c), (-w, a), (w, a), (w, c)], .01)] for z, w, a, c in ((.40, .045, .990, .93), (.47, .050, .985, .93))], PLASTIK, 'kokpit')
    tangki(m, f([(164, 122), (172, 111), (180, 102), (190, 92), (200, 85.5), (211, 83), (230, 83), (260, 84), (280, 86), (290, 88.5), (297, 93), (303, 101)]), f([(164, 125), (176, 131), (190, 135), (212, 135), (233, 134), (250, 124), (270, 113), (290, 102), (303, 103)], .12), [(-.325, .090), (-.30, .108), (-.25, .120), (-.17, .134), (-.08, .150), (.0, .160), (.08, .156), (.16, .140), (.22, .116), (.26, .090), (.29, .055)], .03, akhir=(-.310, .286), lutut=.012, bahu=.026)
    bantal(np.concatenate([[-.262, -.266, -.274], np.linspace(-.29, -.86, 24), [-.876, -.884]]), f([(184, 97.5), (180, 97), (170, 101), (158, 104.5), (147, 104), (135, 100), (124, 93.5), (114, 81), (100, 76.5), (80, 72.5), (60, 69), (45, 66.5), (36, 69)]), f([(186, 106), (165, 121), (151, 129), (125, 119), (103, 111), (95, 98), (70, 89), (50, 81), (36, 73)]), [(-.262, .072), (-.30, .090), (-.38, .112), (-.46, .124), (-.54, .122), (-.60, .112), (-.70, .096), (-.80, .080), (-.86, .064), (-.884, .050)], 3.3)
    pg = [(.050, *h(29, 64.5, .05)[1:]), (.074, *h(31, 66, .074)[1:]), (.092, *h(39, 76, .09)[1:]), (.104, *h(52, 82.5, .10)[1:]), (.108, *h(69, 87.5, .108)[1:])]; pipa([(*p, .0085) for p in kurva([(-x, y, z) for x, y, z in pg[::-1]] + pg, 3)], ALU, 9, 'pegangan')
    # tail panel with its ridge; dark cover under the seat
    S = [(16, 70, .046), (38, 78, .078), (60, 88, .098), (94, 99, .116), (103, 111, .124), (128, 122, .124), (151, 131, .118), (140, 137.5, .124), (125, 141, .126), (95, 136, .128), (62, 121, .118), (40, 109, .096), (21, 97, .066)]; bid([h(*p) for p in S], CAT, (1, .30, -.12), [h(60, 104, .116), h(95, 118, .134), h(120, 129, .134), h(38, 92, .092)], 'ekor', h=.034, tepi=.032, bibir=.009)
    bid([h(*p) for p in ((151, 131, .114), (164, 122, .108), (180, 131, .112), (194, 140, .118), (203, 151, .122), (168, 170, .126), (146, 165, .124), (140, 150, .122), (128, 142, .120))], (.020, .020, .022, .45, 0), (1, .1, 0), [h(170, 150, .128)], 'tutup_samping', h=.05, tepi=.045, bibir=.008); dua(bulat(sis([(166, 127), (188, 134), (190, 140), (163, 132)], .125, h), .004), .108, .1215, HITAM, .001, 'celah'); dua(sis([(150, 134), (200, 151), (198, 153), (150, 137)], .13, h), .105, .1310, PERAK, .0004, 'garis_samping')
    kulit([[(x, y, z) for x, y in bulat([(-w, c), (-w * .9, a), (w * .9, a), (w, c)], .006)] for z, w, a, c in ((-.45, .110, .745, .665), (-.58, .116, .800, .680), (-.72, .104, .855, .735), (-.86, .080, .895, .790), (-.945, .056, .905, .832))], PLASTIK, 'ekor_dalam')
    y1, z1 = h(16, 70, .046)[1:]; lampu_ekor([(0, y1 - .004, z1 + .004), (.048, y1 - .006, z1 + .008), (.062, y1 - .050, z1 + .022), (.056, y1 - .095, z1 + .038), (0, y1 - .102, z1 + .034)], 1); jala([[(0, y1 - .001, z1 + .004), (.046, y1 - .002, z1 + .006)], [(0, y1 - .012, -.87), (.050, y1 - .012, -.87)]], PLASTIK, 'ekor_dalam', (0, 1, 0))
    pelat_dudukan([(-.76, .775, .018), (-.84, .755, .024), (-.905, .725, .022), (-.945, .690, .016), (-.980, .640, .010), (-.996, .588, .008)], .040); kotak((0, .598, -1.000), (.075, .034, .012), 14, MERAH, .003, 'pantul'); kotak((0, .712, -.945), (.045, .012, .026), 20, (.7, .7, .66, .3, 0), .003, 'lampu_plat')
    for s in (1, -1): pipa([(s * .050, .775, -.885, .010), (s * .120, .768, -.892, .009)], KARET, 8, 'sein'); sein((.146, .766, -.895), s, 1.05, True)
    # beside the radiator: an upper panel that shows the livery, a grey edge in front and below
    SH = [(240, 140, .132), (262, 121, .142), (283, 109, .138), (300, 119, .136), (324, 137, .134), (312, 147, .146), (301, 160, .150), (292, 188, .148), (274, 166, .150), (258, 150, .146)]; bid([h(*p) for p in SH], CAT, (1, .05, .25), [h(285, 135, .156), h(270, 140, .154), h(292, 160, .156)], 'sayap', h=.034, tepi=.032, bibir=.009)
    bid([h(*p) for p in ((324, 137, .134), (312, 147, .146), (301, 160, .150), (292, 188, .148), (274, 166, .150), (279, 186, .146), (283, 198, .142), (292, 204, .138), (300, 172, .128), (308, 157, .122))], (.060, .060, .063, .45, .1), (1, 0, .6), nama='sayap_bawah', h=.05, tepi=.04, bibir=.008); baut([(s * .152, *h(a, c, .15)[1:]) for s in (1, -1) for a, c in ((262, 143), (300, 128))], .007, ALU)
def rangka_r():
    BM = [(164, 171, .008), (232, 137, .006), (244, 143, .006), (206, 164), (191, 175), (189, 200), (190, 219), (198, 224), (197, 230), (182, 230), (176, 205), (168, 186)]; dua(bulat(sis(BM, .13, h), .006), .096, .134, PERAK, .006, 'rangka'); dua(bulat(sis([(172, 183), (186, 179), (185, 203), (181, 204)], .13, h), .005), .133, .1350, (.30, .30, .31, .42, .5), .0008, 'rangka', False)
    for s in (1, -1):
        A, B = np.array([s * .114, *h(238, 142, .12)[1:]]), np.array([s * .040, .815, .345]); e = np.array([0, .8, -.6]); kulit([[p + e * u * k + [v, 0, 0] for u, v in ((1, -.013), (1, .013), (-1, .013), (-1, -.013))] for p, k in ((A, .021), (A * .5 + B * .5, .020), (B, .024))], PERAK, 'rangka')
        pipa([(s * .110, *h(166, 172, .11)[1:], .012), (s * .108, *h(140, 158, .11)[1:], .012), (s * .092, .705, -.62, .010)], RANGKA, 8, 'rangka')
        lempeng(bulat(sis([(93, 191), (99, 185), (127, 157), (136, 155), (148, 165), (147, 169), (104, 190), (99, 196)], .16, h), .005), s * .130, s * .142, PERAK, .003, 'gantungan_kaki'); lempeng(bulat(sis([(110, 183), (121, 171), (129, 170), (128, 174)], .16, h), .003), s * .1415, s * .1425, HITAM, .0003, 'celah', False); putar((s * .128, *h(137, 162, .13)[1:]), (s, 0, 0), [(0, .030), (.016, .029), (.018, .022), (.012, .020), (.012, .010), (.017, .009), (.017, 1e-9)], RANGKA, 18, 'gantungan_kaki')
        a, c = np.array([s * .172, *h(96, 189, .17)[1:]]), np.array([s * .182, *h(85, 169, .18)[1:]]); pipa([(*a, .010), (*(a * .8 + c * .2), .0125), (*c, .0125)], KARET, 8, 'pijakan_belakang'); kotak(a + [-s * .020, 0, 0], (.050, .026, .026), 20, ALU, .004, 'pijakan_belakang')
        lempeng(bulat(sis([(139, 181), (143, 183), (160, 203), (171, 202), (184, 222), (177, 229), (155, 231), (147, 214), (140, 192)], .15, h), .005), s * .134, s * .141, PERAK, .002, 'pelat_kaki'); baut([(s * .142, *h(a_, c_, .14)[1:]) for a_, c_ in ((143, 187), (157, 224), (174, 221), (168, 207))], .0075, ALU, .005); [putar((s * .134, *h(a_, c_, .134)[1:]), (s, 0, 0), [(0, .017), (.006, .016), (.0075, .011), (.0075, 1e-9)], (.30, .30, .31, .35, .7), 16, 'poros') for a_, c_ in ((187, 204), (188, 215))]
        pipa([(s * .112, .322, -.150, .012), (s * .108, .300, .0, .012), (s * .090, .312, .11, .012), (s * .080, .39, .185, .012), (s * .060, .60, .270, .012), (s * .030, .74, .335, .013)], ABU, 9, 'rangka')  # the cradle under the engine
    kotak((0, .705, -.03), (.16, .09, .40), 0, HITAM); kotak((0, .64, .13), (.10, .10, .14), 0, HITAM); kotak((0, .67, -.40), (.16, .10, .20), 14, HITAM)

# ---------- together ----------
def simpan(nama, rr):
    KEL = {}; rata = {k: ((q ** 2.2).mean((0, 1)) @ [.3, .6, .1]) for k, q in tambal().items()}; L = None  # panels with a drawing are smoothed together, every other part by itself
    for i, p in enumerate(out): KEL.setdefault(p['name'] if p['name'] in BERGAMBAR | BUTA else i, []).append(p)
    for kk, P in KEL.items():
        V, UV, C_, RM, WH, F = [], [], [], [], [], []; n = 0
        for p in P: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(np.array(p['UV']) * (1 if p['name'] in BERGAMBAR else .5)); C_.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(np.array(p['F']) + n); n += k  # the picture of tools/xsr.py fills the first quarter
        V, UV, C_, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C_, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; q = X.halus(dict(V=V, UV=UV, C=C_, RM=RM, WH=WH, F=F)); p = P[0]
        if isinstance(kk, int) and np.allclose(p['UV'], X.PUTIH) and p['name'] not in ('sein', 'pantul') and not p['name'].startswith('kisi'): q = Z.ausi(q, p, kk, rata)
        elif p['name'] == 'spatbor': a = np.clip((.02 + .20 * np.clip((.58 - q['V'][:, 1]) / .25, 0, 1)) * (1 + .5 * awan(q['V'], 41, 22)), 0, .45)[:, None]; q['C'][:, :3] = q['C'][:, :3] * (1 - a) + np.array([.95, .62, 1.6]) * a * .55  # dust on the ears
        elif p['name'].startswith('roda'): q['C'][:, :3] = q['C'][:, :3] * 1.75 + [.006, .004, .001]  # the tread, made up for its darker picture
        L = kd.join(L, q) if L else q
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_' + nama, [L], gambar(rr), size); print(f'p_{nama}:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--potong' in sys.argv:  # the points of DUDUK.<key>.potong in modif.js: one on each loose part of the silencer, the corner farthest from all other parts
        N = ('knalpot', 'ujung_knalpot', 'gantungan_knalpot'); i = [j for j, p in enumerate(out) if p['name'] == 'gantungan_knalpot'][-1] + 1; bk = lambda j: out[j]['name'] in N or j == i; S = [p for j, p in enumerate(out) if bk(j)]; O = np.vstack([p['V'] for j, p in enumerate(out) if not bk(j)]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for y, k in sorted((min((v[1] / abs(v[0]) if abs(v[0]) > .05 else 9) for v in p['V']), p['name']) for p in out if p['roda'] is None)[:8]: print('  lean', round(float(np.arctan(y)), 3), k)
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
def bangun(rr, m):
    out.clear(); roda(rr); garpu(rr, .945 if rr else .975); mesin(rr); knalpot(rr); lengan(rr, m)
    if rr:
        uh = spatbor(55, 172); bid([(.060, .598, .590), (.062, .600, .690), (.078, .555, .700), (.096, .475, .672), (.103, .412, .655, .004), (.104, .408, .628, .004), (.100, .470, .598), (.088, .545, .575)], CAT, (1, .25, .1), [(.088, .53, .64), (.100, .46, .638)], 'spatbor', h=.04, tepi=.04, uv=uh, bibir=.006)
        fairing(); kokpit_rr(m); badan_rr(m); rangka_rr(); pijakan(True, .322, -.232)
    else:
        uh = spatbor(52, 176, .320); bid([(.060, .598, .585), (.062, .600, .700), (.080, .540, .705), (.098, .470, .668), (.106, .425, .640, .004), (.106, .425, .605, .004), (.100, .480, .575), (.086, .550, .560)], CAT, (1, .25, .1), [(.090, .53, .64), (.102, .46, .625)], 'spatbor', h=.04, tepi=.04, uv=uh, bibir=.006)
        kedok(); badan_r(m); rangka_r(); pijakan(False, .335, -.265)

if __name__ == '__main__':
    m = Motor('naked')
    for nama, rr in (('ninjar', False), ('ninjarr', True)): bangun(rr, m); simpan(nama, rr)

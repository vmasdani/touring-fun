# Builds the "Winning 100" (jalan-desa/assets/models/p_win.glb and .jpg): an Indonesian 100 cc working bike of the 1990s, after photographs. Every part is built here; only the building
# blocks come from tools/xsr.py, tools/es2.py and tools/satria.py.
#
#   python -P tools/win.py  and then  python -P tools/cat_motor.py win          (--daftar: triangles per part, --potong: corners of the exhaust for modif.js, --miring: what touches the road first)
#
# In metres, nose at +z, y = 0 at the road, +x the left side. The cameras of five photographs (both sides, three slanted ones) were fitted together, with the angle of the handlebar as an unknown
# of its own (the bikes stand with the bars at full lock); outlines were read off the two side views and brought back to the plane of each part. No maker's name is on the bike.
# A finish is (r, g, b in linear light, roughness, metalness).
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr, es2, satria
from xsr import _isi, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, cincin, garis, halus, out, PUTIH
from es2 import derau, lembut, hadap, keluar, jala, baut
from satria import muka, panel

AD, AB = np.array([.279, .6225]), np.array([.287, -.6225])  # axles: y, z
CAT = (1., 1., 1., .27, .06)  # the painted panels: black and stripes come from their chart in the picture (P_CAT)
HITAM, BESI, PLASTIK, GELAP, KARET, JOK, BAN = (.0085, .0085, .0095, .2, 0), (.015, .015, .016, .42, .1), (.017, .017, .018, .58, 0), (.004, .004, .004, .9, 0), (.016, .016, .016, .85, 0), (.024, .0235, .0235, .52, 0), (.026, .026, .026, .9, 0)
KROM, ALU, ALU2, BAJA, SIRIP, MERAH, AMBER, KUNING = (.72, .72, .73, .10, 1), (.50, .50, .49, .30, .85), (.36, .36, .355, .44, .7), (.42, .42, .41, .3, .85), (.013, .013, .013, .55, .1), (.42, .010, .010, .14, 0), (.80, .25, .03, .14, 0), (.75, .45, .02, .4, 0)
CERMIN, PIPA, SENYAP = (.42, .47, .52, .07, 1), (.72, .72, .73, .1001, 1), (.72, .72, .73, .1002, 1)
CHAIN, DIAL, KACA = (.02, .285, .66, .42), (.70, .275, .99, .465), (.70, .475, .99, .685)  # places in the picture: u0, v0, u1, v1
P_CAT, D_CAT = (0, 717, 1024, 1024), (.355, -.765, .840, .504)  # chart of the painted panels, pixels, and the metres it shows: z left, z right, y top, y bottom
P_PIPA, P_MESIN, P_JOK, P_HITAM = (22, 446, 346, 500), (22, 514, 346, 702), (532, 446, 700, 702), (362, 446, 516, 702)  # worn areas, in pixels
TERANG = 20  # black parts with wear: the corner colour is so many times the paint and the picture holds the paint as a dark grey, so that dust can be lighter than the paint
hitam = lambda m=HITAM: (*(q * TERANG for q in m[:3]), *m[3:])
def di(K, u, v): return np.column_stack([K[0] + np.clip(u, .01, .99) * (K[2] - K[0]), K[1] + np.clip(v, .01, .99) * (K[3] - K[1])]) / 1024
def cat(p):  # a painted part looks at the chart from the side
    V = p['V']; z0, z1, y0, y1 = D_CAT; p['UV'] = di(P_CAT, (V[:, 2] - z0) / (z1 - z0), (V[:, 1] - y0) / (y1 - y0)); return p
GZ = lambda y: AD[1] - .497 * (y - AD[0])  # the fork legs
SUDUT = np.array([0, .8955, -.445])  # the direction of the steering head

# ---------- the picture ----------
def awan(q, w, h, *S):  # clouds, one grid size after the other, 0..1
    T = 0
    for i, (a, b) in enumerate(S): g = np.pad(q.random((max(2, h // b + 2), max(2, w // a + 2))), 1, 'edge'); T = T + np.asarray(Image.fromarray(g.astype(np.float32)).resize((w, h), Image.BICUBIC)) * .6 ** i
    return (T - T.min()) / (T.max() - T.min())
def bintik(q, w, h, k, r0, r1, f):  # spots; f(x, y) = how likely
    im = Image.new('L', (w * 3, h * 3)); d = ImageDraw.Draw(im)
    for _ in range(k):
        x, y, r, a, e = q.random() * w, q.random() * h, r0 + (r1 - r0) * q.random() ** 3, q.random() * 6.28, 1 + q.random()
        if q.random() < f(x / w, y / h): d.polygon([((x + r * e * np.cos(a + t)) * 3, (y + r * np.sin(a + t)) * 3) for t in np.arange(6) * 1.047], fill=int(130 + 125 * q.random()))
    return np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.
def corak():  # the livery, drawn for this game: a red wedge that runs from the front of the tank to the tail, with a silver line; linear light, one pixel of the chart each
    k = 4; x0, y0, x1, y1 = P_CAT; w, h = x1 - x0, y1 - y0; z0, z1, t0, t1 = D_CAT; im = Image.new('RGB', (w * k, h * k), (0, 0, 0)); d = ImageDraw.Draw(im); T = lambda P: [((z - z0) / (z1 - z0) * w * k, (y - t0) / (t1 - t0) * h * k) for z, y in P]; S = lambda P: [tuple(q) for q in kurva(P, 8)]
    # tank: broad at the front, a point at the seat; a slit of black, then the silver line under it
    a = S([(.350, .768), (.24, .775), (.10, .778), (-.02, .772), (-.105, .755)]); b = S([(-.105, .755), (.0, .741), (.12, .722), (.24, .705), (.350, .694)]); d.polygon(T(a + b[1:]), fill=(255, 0, 0)); g = S([(-.10, .744), (.0, .729), (.12, .709), (.24, .692), (.350, .681)]); m = S([(.350, .673), (.24, .684), (.12, .702), (.0, .724), (-.10, .744)]); d.polygon(T(g + m[1:]), fill=(0, 255, 0))
    c = S([(.350, .748), (.24, .757), (.10, .765), (-.02, .767)]); e = S([(-.02, .767), (.10, .758), (.24, .746), (.350, .735)]); d.polygon(T(c + e[1:]), fill=(0, 0, 255))  # a lighter streak in the red
    # side cover: the same wedge turned round, its point at the front
    d.polygon(T(S([(-.020, .578), (-.100, .596), (-.200, .598), (-.300, .607), (-.420, .629), (-.560, .657), (-.765, .700)]) + S([(-.765, .678), (-.560, .635), (-.420, .604), (-.300, .576), (-.200, .560), (-.100, .560), (-.020, .578)])), fill=(255, 0, 0)); d.polygon(T(S([(-.045, .561), (-.100, .552), (-.200, .551), (-.300, .567), (-.420, .595), (-.560, .626), (-.765, .669)]) + S([(-.765, .663), (-.560, .619), (-.420, .587), (-.300, .559), (-.200, .543), (-.100, .545), (-.045, .561)])), fill=(0, 255, 0))
    A = np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.; dasar = np.array([.0075, .0075, .0085]); W = np.array([[.50, .018, .012], [.46, .46, .48], [.62, .16, .02]]); return dasar * np.clip(1 - A.sum(2, keepdims=True), 0, 1) + A @ W
def aus(n=1024):  # the worn areas in linear light, 1 = left as it is; and the chart of the paint
    q = np.random.default_rng(1995); A = np.ones((n, n, 3))
    def isi(K, B, pad=5): x0, y0, x1, y1 = K; a = min(pad, x0); c = min(pad, n - x1); d = min(pad, n - y1); A[y0 - pad:y1 + d, x0 - a:x1 + c] = np.pad(B, ((pad, d), (a, c), (0, 0)), 'edge')
    x0, y0, x1, y1 = P_CAT; w, h = x1 - x0, y1 - y0; C = corak(); Y = np.linspace(0, 1, h)[:, None]; X = np.linspace(0, 1, w)[None]; debu = np.array([.10, .078, .052]); D = awan(q, w, h, (70, 40), (20, 14), (7, 6)); C = C + (debu - C * .5) * ((.02 + .10 * lembut(.45, 1, Y)) * D ** 1.5)[..., None]
    im = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(im)
    for _ in range(230): x, y, l, a = q.random() * w * 2, q.random() * h * 2, 5 + 34 * q.random() ** 2, (q.random() - .5) * .9; d.line([(x, y), (x + l * np.cos(a), y + l * np.sin(a))], fill=int(60 + 130 * q.random()), width=1)
    s = np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.; C = C + (np.array([.13, .125, .12]) - C) * (.30 * s)[..., None]; isi(P_CAT, np.clip(C, 0, 1), 6)
    x0, y0, x1, y1 = P_MESIN; w, h = x1 - x0, y1 - y0; Y = np.linspace(0, 1, h)[:, None]; a = .97 - .26 * awan(q, w, h, (60, 40), (20, 14), (5, 5)) - .26 * lembut(.45, 1, Y); im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)  # aluminium: uneven, dirtier below, grime round the covers and bolts
    for (z, y), r in (((-.012, .376), .0615), ((-.10, .376), .066)): c_, e_ = (z + .235) / .30 * w, (y - .45) / (.29 - .45) * h; d.ellipse((c_ - r / .30 * w, e_ - r / .16 * h, c_ + r / .30 * w, e_ + r / .16 * h), outline=190, width=3)
    g = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))) / 255.; a = np.repeat((a * (1 - .5 * g))[..., None], 3, 2) * (1 - .35 * bintik(q, w, h, 420, .5, 1.6, lambda x, y: .25 + .7 * y)[..., None] * np.array([.8, .95, 1.])); isi(P_MESIN, np.clip(a, .08, 1))
    x0, y0, x1, y1 = P_HITAM; w, h = x1 - x0, y1 - y0; Y = np.linspace(0, 1, h)[:, None]; c = np.full((h, w, 3), 1 / TERANG) * (.85 + .4 * awan(q, w, h, (3, 3), (2, 2))[..., None]); D = awan(q, w, h, (30, 30), (10, 10), (4, 4)); c += ((.10 + .75 * lembut(.35, 1, Y)) * D ** 1.7)[..., None] * np.array([.20, .16, .11]); s = bintik(q, w, h, 700, .4, 1.6, lambda x, y: .05 + .4 * y); c += (np.array([.62, .55, .45]) - c) * s[..., None] * .5; isi(P_HITAM, c)
    # seat: v from the front to the tail, u across from edge to edge; grain, pressed lines (their light side beside the dark), pale rubbing
    x0, y0, x1, y1 = P_JOK; w, h = x1 - x0, y1 - y0; a = .52 + .26 * (awan(q, w, h, (3, 3), (2, 2)) - .5) + .30 * awan(q, w, h, (30, 24), (10, 10)) ** 2; im = Image.new('L', (w * 3, h * 3)); d = ImageDraw.Draw(im); L = lambda P: d.line([(u * w * 3, v * h * 3) for u, v in P], fill=255, width=4, joint='curve')
    for i in range(6): v = .10 + .062 * i; L([(.27, v - .035), (.38, v + .012), (.50, v + .022), (.62, v + .012), (.73, v - .035)])
    for i in range(5): v = .56 + .075 * i; L([(.27, v), (.5, v + .008), (.73, v)])
    for s in (0, 1): m = (lambda P: [(1 - u, v) for u, v in P]) if s else (lambda P: P); L(m([(.27, .04), (.265, .40), (.24, .50), (.255, .60), (.27, .93)])); L(m([(.17, .22), (.165, .42), (.13, .52), (.05, .565)]))
    c = np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.; a = a * (1 - .62 * c) + .22 * np.roll(c, 2, 0); isi(P_JOK, np.repeat(np.clip(a, .1, 1)[..., None], 3, 2))
    x0, y0, x1, y1 = P_PIPA; w, h = x1 - x0, y1 - y0; W = np.linspace(1, 0, h)[:, None]; a = 1 - .28 * awan(q, w, h, (70, 14), (22, 8), (6, 4)) ** 1.5 - .25 * lembut(.45, 1, W) * awan(q, w, h, (30, 20), (8, 8)); s = bintik(q, w, h, 420, .4, 1.5, lambda x, y: .05 + .6 * lembut(.45, 0, y)); isi(P_PIPA, np.clip(a[..., None] * (1 - s[..., None] * np.array([.45, .55, .66])), .1, 1)); A[962:, 962:] = 1; return A  # the last corner stays white: parts without a picture look there (PUTIH)
def gambar(n=1024):
    k = 2; N = n * k; im = Image.new('RGB', (N, N), (255, 255, 255)); d = ImageDraw.Draw(im); H = .12 * N; g = (52, 52, 52); d.rectangle((0, 0, N, .27 * N), fill=(232, 232, 232))
    for v in (.22, .40, .60, .78): d.line([(0, v * H), (N, v * H)], fill=g, width=int(.04 * H))  # front: ribs along the tyre, slanted cuts at the edge
    for i in range(24): x = i * N / 24; d.line([(x, 0), (x + N * .016, .16 * H)], fill=g, width=int(N * .007)); d.line([(x, H), (x + N * .016, .84 * H)], fill=g, width=int(N * .007))
    o = .14 * N
    for i in range(12):  # rear: a zigzag groove on each side of the middle, cuts in the shoulders
        x = i * N / 12
        for s in (0, 1): V = lambda v: o + (1 - v if s else v) * H; d.line([(x, V(.40)), (x + N / 24, V(.30)), (x + N / 12, V(.40))], fill=g, width=int(N * .009), joint='curve'); d.line([(x + N / 24, V(.30)), (x + N / 24 - N * .012, V(0))], fill=g, width=int(N * .010)); d.line([(x, V(.40)), (x, V(.47))], fill=g, width=int(N * .008))
    u0, v0, u1, v1 = CHAIN; X = lambda i: (u0 + (u1 - u0) * i / 16) * N
    for a, b, atas in ((.285, .345, 0), (.355, .415, 1)):  # chain from the side and from above
        a, b = a * N, b * N; d.rectangle((X(0) - 20, a, X(16) + 20, b), fill=(20, 20, 20)); m, h = (a + b) / 2, (b - a) / 2
        for i in range(-1, 17):
            if atas: [d.rectangle((X(i) + 6, m + h * (e - .1), X(i + 1) - 6, m + h * (e + .1)), fill=(215, 215, 215)) for e in ((-.75, .75) if i % 2 else (-.45, .45))]; d.rectangle((X(i) - 14, m - h * .4, X(i) + 14, m + h * .4), fill=(150, 150, 150)); continue
            d.rectangle((X(i), m - h * .55, X(i + 1), m + h * .55), fill=(235, 235, 235) if i % 2 else (140, 140, 140))
        for i in range(0, 17): e = 0 if atas else h * .8; atas or (d.ellipse((X(i) - e, m - e, X(i) + e, m + e), fill=(225, 225, 225)), d.ellipse((X(i) - e * .4, m - e * .4, X(i) + e * .4, m + e * .4), fill=(90, 90, 90)))
    # instrument: black, a fan of red marks to 120, small numbers, distance counter, two warning lamps
    x0, y0, x1, y1 = (q * N for q in DIAL); w, h = x1 - x0, y1 - y0; d.rectangle((x0, y0, x1, y1), fill=(17, 18, 21)); c = np.array([x0 + .46 * w, y0 + .685 * h]); T = lambda a, r: tuple(c + r * w * np.array([1.12 * np.sin(np.radians(a)), -np.cos(np.radians(a))])); s = lambda v: -72 + v * 1.2; ft = lambda k: ImageFont.load_default(int(w * k))
    for i in range(9): x = x0 + w * (.10 + .10 * i); d.line([(x, y0 + .06 * h), (x, y0 + .62 * h)], fill=(30, 33, 38), width=2)
    for i in range(5): y = y0 + h * (.10 + .12 * i); d.line([(x0 + .05 * w, y), (x1 - .05 * w, y)], fill=(30, 33, 38), width=2)
    for v in range(0, 121, 5): d.line([T(s(v), .345), T(s(v), .27 if v % 10 == 0 else .30)], fill=(226, 74, 40), width=int(w * (.012 if v % 10 == 0 else .007)))
    for v in range(0, 121, 20): x, y = T(s(v), .405); f_ = ft(.062); b = d.textbbox((0, 0), str(v), font=f_); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), str(v), font=f_, fill=(236, 236, 228), stroke_width=1, stroke_fill=(236, 236, 228))
    for a, b in ((-62, -30), (-24, 4), (10, 34)): d.line([T(q, .225) for q in np.linspace(a, b, 9)], fill=(58, 170, 96), width=int(w * .010))
    d.line([T(s(0), .33), tuple(c)], fill=(240, 96, 40), width=int(w * .013)); d.text((c[0] - .055 * w, c[1] - .155 * h), 'km/h', font=ft(.048), fill=(225, 225, 218)); d.rectangle((*(c + [-.09 * w, -.01 * h]), *(c + [.12 * w, .075 * h])), fill=(210, 210, 204)); [d.text((c[0] + (-.082 + i * .034) * w, c[1] - .022 * h), q, font=ft(.05), fill=(15, 15, 15)) for i, q in enumerate('027184')]
    d.rectangle((x0, y0 + .77 * h, x1, y1), fill=(12, 12, 13)); d.line([(x0 + .02 * w, y0 + .77 * h), (x1 - .02 * w, y0 + .77 * h)], fill=(70, 72, 76), width=4)
    for v, f_ in ((.805, (150, 76, 14)), (.895, (20, 92, 66))): d.rectangle((x0 + .06 * w, y0 + v * h, x0 + .24 * w, y0 + (v + .065) * h), fill=f_)
    d.polygon([(x0 + .10 * w, y0 + .8375 * h), (x0 + .125 * w, y0 + .815 * h), (x0 + .125 * w, y0 + .86 * h)], fill=(240, 170, 60)); d.polygon([(x0 + .20 * w, y0 + .8375 * h), (x0 + .175 * w, y0 + .815 * h), (x0 + .175 * w, y0 + .86 * h)], fill=(240, 170, 60)); d.text((x0 + .135 * w, y0 + .882 * h), 'N', font=ft(.045), fill=(120, 230, 180))
    # headlamp: fluted glass over a bright reflector, a block in the middle, dark corners
    x0, y0, x1, y1 = (int(q * N) for q in KACA); w, h = x1 - x0, y1 - y0; d.rectangle((x0, y0, x1, y1), fill=(150, 154, 154)); d.rounded_rectangle((x0 + .05 * w, y0 + .06 * h, x1 - .05 * w, y1 - .06 * h), .16 * h, fill=(196, 200, 198))
    for i in range(46): x = x0 + w * (.06 + .88 * (i + .5) / 46); v = .5 + .5 * np.sin(i * 1.9) * np.cos(i * .37); d.line([(x, y0 + .08 * h), (x, y1 - .08 * h)], fill=tuple(int(q * (.66 + .34 * v)) for q in (244, 246, 240)), width=5)
    d.rectangle((x0 + .30 * w, y0 + .56 * h, x1 - .30 * w, y1 - .10 * h), fill=(232, 234, 228)); [d.line([(x0 + w * e, y0 + .56 * h), (x0 + w * e, y1 - .10 * h)], fill=(172, 176, 172), width=5) for e in np.linspace(.32, .68, 13)]; d.line([(x0 + .06 * w, y0 + .55 * h), (x1 - .06 * w, y0 + .55 * h)], fill=(150, 154, 152), width=6); [d.ellipse((x0 + (.5 - q) * w, y0 + (.40 - q * 1.2) * h, x0 + (.5 + q) * w, y0 + (.40 + q * 1.2) * h), fill=(int(214 + 260 * (.12 - q)),) * 3) for q in (.12, .10, .08, .06, .04)]
    im = im.resize((n, n), Image.LANCZOS); A = aus(n); s = np.where(A <= .0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - .055); return Image.fromarray(np.round(np.asarray(im) * np.clip(s, 0, 1)).astype(np.uint8))

# ---------- wheels: chrome rims of 17 inches, 36 spokes, drum brakes ----------
def ban(ax, R, w, v0, nama, n, rw):  # n: how often the tread goes round; rw: half the width of the rim
    y, z = ax; k = 40; r0 = .2255; H = R - r0; ling = lambda L, m, s: keluar(jala(nama, [[[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in L] for t in np.arange(k + 1) * 2 * np.pi / k], m), ax, s)
    for s in (1, -1): ling([(x * s, r) for x, r in [(rw - .001, r0), (rw + .001, r0 + .004), (w * .93, r0 + H * .28), (w, r0 + H * .52), (w * .95, r0 + H * .74)]], BAN, 0)
    tap = [(a * w, r0 + H * b) for a, b in ((-.95, .74), (-.62, .93), (0, 1), (.62, .93), (.95, .74))]; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]; per = k // n
    for i in range(n): keluar(jala(nama, [[[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap] for t in (i * per + np.arange(per + 1)) * 2 * np.pi / k], BAN, [[.002 + .996 * q / per, v0 + .004 + .112 * c] for q in range(per + 1) for c in s_]), ax, 1)
    ling([(-rw, r0), (-rw - .001, .2300), (-rw + .004, .2275), (-rw + .006, .2180), (-.011, .2130), (0, .2110), (.011, .2130), (rw - .006, .2180), (rw - .004, .2275), (rw + .001, .2300), (rw, r0)], KROM, -1)
def jari(ax, kiri, kanan, sudut=0, nama='jari'):  # kiri, kanan: x of the flange, its radius, how many degrees a spoke runs on from hub to rim
    q = lambda x, r, a: np.array([x, ax[0] + r * np.sin(a), ax[1] + r * np.cos(a)])
    for j, (x, r, e) in enumerate((kiri, kanan)):
        for i in range(18):
            a = np.radians(sudut + i * 20 + j * 10); s = 1 if i % 2 else -1; A, B = q(x + s * .002, r, a - np.radians(e) * s * .8), q(np.sign(x) * .005, .2140, a + np.radians(4) * s * .5); d = (B - A) / np.linalg.norm(B - A); u = np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); c = lambda P, r_: [P + r_ * (u * np.cos(b) + v * np.sin(b)) for b in (0, 2.0944, 4.1888)]; F = [[0, 1, 3], [1, 4, 3], [1, 2, 4], [2, 5, 4], [2, 0, 5], [0, 3, 5]]
            _isi(nama, c(A, .0017) + c(B, .0017), F, KROM); _isi(nama, c(B - d * .013, .0030) + c(B, .0030), F, BAJA)
TROMOL = (.40, .405, .41, .36, .6)  # hubs painted silver
def roda():
    i0 = len(out); ban(AD, .280, .0315, 0, 'roda_depan', 8, .0235); jari(AD, (.028, .080, 24), (-.028, .080, 24), 4); c = (0, *AD); P = lambda *a, **k: putar(c, *a, **k)
    P((1, 0, 0), [(-.036, .078), (-.033, .0830), (-.026, .0830), (-.024, .077), (.020, .077), (.022, .0830), (.030, .0830), (.034, .081), (.040, .070), (.043, .052), (.045, .028), (.044, .017), (.038, .0145), (.037, 1e-9)], TROMOL, 30, 'tromol'); baut([(.0355, AD[0] + .0765 * np.sin(a), AD[1] + .0765 * np.cos(a)) for a in np.arange(9) * 2 * np.pi / 9 + .2], .0032, BAJA, .002)
    for p in out[i0:]: p['roda'] = AD
    i0 = len(out); ban(AB, .288, .0365, .14, 'roda_belakang', 8, .0265); jari(AB, (.022, .044, 46), (-.028, .076, 26), 7); c = (0, *AB)
    P((1, 0, 0), [(-.033, .074), (-.031, .079), (-.024, .079), (-.021, .073), (-.004, .070), (.004, .040), (.017, .036), (.019, .047), (.025, .047), (.027, .036), (.047, .034), (.047, .022)], TROMOL, 28, 'tromol'); gir()
    for p in out[i0:]: p['roda'] = AB
    # what stands still on the axles: brake plates on the right, the front one with ribs, both with an arm for the cable or the rod
    putar((0, *AD), (-1, 0, 0), [(.034, .0765), (.042, .0765), (.046, .072), (.049, .054), (.054, .048), (.057, .030), (.064, .022), (.0675, .013), (.0675, 1e-9)], TROMOL, 28, 'piring_rem')
    for a in np.radians([25, 65, 105, 145, 185, 225, 265, 305, 345]): q = lambda r, x, b=0: np.array([x, AD[0] + r * np.sin(a + b), AD[1] + r * np.cos(a + b)]); kulit([[q(r, x, b / r) for x, b in ((-.044, -.0022), (xx, -.0014), (xx, .0014), (-.044, .0022))] for r, xx in ((.050, -.0545), (.070, -.0500))], TROMOL, 'piring_rem')
    putar((-.044, .238, .598), (-1, 0, 0), [(0, .0095), (.016, .0085), (.018, .006), (.024, .006), (.024, 1e-9)], ALU2, 10, 'piring_rem'); lempeng(bulat([(.592, .240), (.606, .240), (.590, .200), (.580, .202)], .004), -.060, -.066, BAJA, .001, 'piring_rem'); putar((-.063, .2015, .585), (-1, 0, 0), [(-.008, .005), (.008, .005), (.009, 1e-9)], BAJA, 7, 'piring_rem')
    putar((0, *AB), (-1, 0, 0), [(.030, .0735), (.040, .0735), (.045, .069), (.047, .050), (.052, .044), (.054, .022), (.070, .017), (.070, 1e-9)], TROMOL, 28, 'piring_rem'); putar((-.042, .240, -.610), (-1, 0, 0), [(0, .0095), (.018, .0085), (.026, .006), (.026, 1e-9)], ALU2, 10, 'piring_rem'); lempeng(bulat([(-.617, .242), (-.603, .242), (-.612, .186), (-.622, .188)], .004), -.060, -.066, BAJA, .001, 'piring_rem')
def gir():  # rear sprocket: a toothed ring on four arms
    n = 38; x = .052; q = lambda i, r, e: [x + e, AB[0] + r * np.sin(i * np.pi / n), AB[1] + r * np.cos(i * np.pi / n)]; V = [v for i in range(2 * n) for v in (q(i, (.0785, .0845)[i % 2], .003), q(i, (.0785, .0845)[i % 2], -.003), q(i, .063, .003), q(i, .063, -.003))]; m = (.022, .021, .020, .45, .4)
    _isi('gir', V, [t for i in range(2 * n) for a, b in [(i * 4, (i + 1) % (2 * n) * 4)] for t in ([a, b, a + 1], [b, b + 1, a + 1], [a, a + 2, b], [b, a + 2, b + 2], [a + 1, b + 1, a + 3], [b + 1, b + 3, a + 3], [a + 2, a + 3, b + 2], [b + 2, a + 3, b + 3])], m)
    for a in np.radians([20, 110, 200, 290]): w = lambda r, b: (AB[1] + r * np.cos(a + b), AB[0] + r * np.sin(a + b)); lempeng(np.array([w(.030, -.6), w(.064, -.30), w(.066, 0), w(.064, .30), w(.030, .6)]), x - .003, x + .003, m, .0008, 'gir'); putar((x + .003, *w(.049, 0)[::-1]), (1, 0, 0), [(0, .0075), (.005, .0065), (.005, 1e-9)], BAJA, 6, 'baut')
    putar((0, *AB), (1, 0, 0), [(x - .003, .040), (x + .0035, .040), (x + .005, .030), (x + .014, .026), (x + .015, .017)], m, 20, 'gir')
def rantai():
    g0, g1, c1, x = .0800, .029, (.345, -.160), .052; t = np.linspace(-np.pi / 2, np.pi / 2, 15); P = [(AB[0] + g0 * np.sin(q), AB[1] - g0 * np.cos(q)) for q in t] + [(c1[0] + g1 * np.sin(q), c1[1] + g1 * np.cos(q)) for q in t[::-2]]; P = np.array(P); P = np.vstack([np.linspace(P[k], P[(k + 1) % len(P)], 2 + int(np.hypot(*(P[(k + 1) % len(P)] - P[k])) / .05))[:-1] for k in range(len(P))] + [P[:1]]); lk = P[:, 1] * 0; q_ = (P[:, 1] > -.60) & (P[:, 1] < -.18) & (P[:, 0] < .33); lk[q_] = .012 * np.sin((P[q_, 1] + .60) / .42 * np.pi); P[:, 0] -= lk  # the lower run hangs a little
    d = np.gradient(P, axis=0); d[0] = d[-1] = d[0] + d[-1]; d /= np.linalg.norm(d, axis=1)[:, None]; V, F, U = [], [], []; q = np.column_stack([-d[:, 1], d[:, 0]]) * .0072; j = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / .0254; pot = lambda w: CHAIN[0] + (CHAIN[2] - CHAIN[0]) * w; a, b = x + .007, x - .007
    for i in range(len(P) - 1):
        l = (j[i + 1] - j[i]) / 8; u0 = (j[i] / 8) % 1; u0 = u0 if u0 + l <= 1 else 1 - l
        for (xa, sa), (xb, sb), v0, v1 in (((a, 1), (a, -1), .290, .340), ((b, 1), (b, -1), .290, .340), ((a, 1), (b, 1), .360, .410), ((a, -1), (b, -1), .360, .410)): o = len(V); V += [[xx, *(P[k] + q[k] * ss)] for k, xx, ss in ((i, xa, sa), (i, xb, sb), (i + 1, xb, sb), (i + 1, xa, sa))]; U += [[pot(u0), v0], [pot(u0), v1], [pot(u0 + l), v1], [pot(u0 + l), v0]]; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V = np.array(V); F = np.array(F); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.repeat(np.arange(len(P) - 1), 8); c = T.mean(1) - np.column_stack([np.full(len(k), x), (P[k] + P[k + 1]) / 2]); F[(n * c).sum(1) < 0] = F[(n * c).sum(1) < 0][:, ::-1]; out.append(dict(name='rantai', V=V, F=F, mat=(.26, .235, .19, .45, .6), UV=np.array(U), roda=None))

# ---------- mudguards: chrome, with black rubber or plastic at the ends ----------
def spatbor(ax, S, mat, nama, bawah=None):  # S: degrees round the axle from the front over the top, radius of the crown, depth of the sides, half width; bawah: finish of the inside
    R = []
    for a, r, d, w in S:
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); L = [(-w, r - d), (-w * 1.015, r - max(d - .005, d * .8)), (-.97 * w, r - .62 * d), (-.80 * w, r - .30 * d), (-.45 * w, r - .08 * d), (0, r)]; L += [(-x, q) for x, q in L[-2::-1]]; R.append([(x, ax[0] + q * s, ax[1] + q * c) for x, q in L + [(.94 * w, r - d), (.76 * w, r - .33 * d - .003), (0, r - .004), (-.76 * w, r - .33 * d - .003), (-.94 * w, r - d)]])
    p = kulit(R, mat, nama)
    if bawah: k = len(R[0]); G = np.tile(mat, (len(p['V']), 1)).astype(float); G[(np.arange(len(G)) % k >= 11) & (np.arange(len(G)) < len(R) * k)] = bawah; p['mat'] = G
    return p
def tabel(T, A): T = np.array(T, float); return [(a, *(np.interp(a, T[:, 0], T[:, i]) for i in range(1, T.shape[1]))) for a in A]
DALAM = (.10, .098, .094, .5, .5)  # the raw inside of a chrome mudguard
def sayap():
    spatbor(AD, tabel([(59.5, .345, .010, .026), (61, .3465, .020, .038), (65, .349, .031, .048), (74, .352, .037, .052), (90, .354, .040, .053), (105, .350, .041, .053), (125, .339, .042, .053), (150, .331, .042, .053), (172, .328, .041, .052), (183, .331, .038, .050)], [59.5, 61, 64, 69, 76, 84, 92, 100, 109, 118, 127, 136, 145, 154, 163, 173, 183]), KROM, 'spatbor', DALAM)
    spatbor(AD, tabel([(177, .335, .040, .053), (185, .337, .038, .053), (190, .346, .030, .055), (196, .365, .016, .052)], [177, 181, 185, 190, 196]), KARET, 'spatbor_karet'); pipa([(-.050, .276, .300, .0035), (.050, .276, .300, .0035)], BAJA, 5, 'baut')
    spatbor(AB, tabel([(18, .306, .030, .050), (30, .310, .060, .054), (45, .324, .060, .058), (60, .342, .055, .060), (80, .385, .050, .060), (96, .400, .045, .060)], [18, 24, 31, 39, 48, 57, 68, 80, 96]), hitam(PLASTIK), 'spatbor_dalam'); hitamkan(out[-1])
    spatbor(AB, tabel([(92, .398, .050, .058), (105, .405, .050, .058), (117, .404, .048, .057), (128, .387, .046, .056), (134, .3755, .044, .055), (139.5, .371, .042, .054)], [92, 98, 104, 110, 116, 122, 128, 134, 139.5]), KROM, 'spatbor_belakang', DALAM)
    spatbor(AB, tabel([(136, .3745, .046, .056), (141, .374, .046, .056), (147, .376, .040, .055), (152, .386, .028, .055), (157, .402, .014, .052)], [136, 139, 143, 147, 152, 157]), PLASTIK, 'spatbor_belakang')
def hitamkan(p, z=(-.76, .30), y=(.70, .22)):  # black parts look at their worn area from the side
    V = p['V']; p['UV'] = di(P_HITAM, (V[:, 2] - z[0]) / (z[1] - z[0]), (V[:, 1] - y[0]) / (y[1] - y[0])); return p

# ---------- fork, lamp, instrument, handlebar ----------
def depan():
    L = lambda s, y, r: (s * .080, y, GZ(y), r)
    for s in (1, -1):
        pipa([L(s, .897, .0140), L(s, .555, .0140)], KROM, 12, 'garpu'); putar((s * .080, .897, GZ(.897)), SUDUT, [(0, .0140), (.006, .0135), (.007, .008), (.007, 1e-9)], BAJA, 12, 'garpu'); pipa([L(s, .586, .0155), L(s, .580, .0215), L(s, .566, .0235), L(s, .552, .0225), L(s, .550, .0200)], KARET, 14, 'karet_garpu')
        pipa([L(s, .553, .0195), L(s, .535, .0200), L(s, .42, .0190), L(s, .335, .0180), L(s, .315, .0165), L(s, .30, .0150)], ALU, 12, 'kaki_garpu'); lempeng(bulat([(GZ(.33) - .016, .335), (GZ(.33) + .017, .338), (.640, .290), (.637, .264), (.618, .258), (.603, .268)], .009), s * .068, s * .092, ALU, .004, 'kaki_garpu'); putar((s * .090, *AD), (s, 0, 0), [(0, .0155), (.008, .0155), (.008, .009), (.016, .0085), (.016, 1e-9)], BAJA, 6 if s < 0 else 12, 'as')
        # the cast bracket that holds the mudguard, with its large hole; a small lug in front
        lempeng(bulat([(.488, .545), (.470, .553), (.430, .515), (.402, .478), (.398, .462), (.412, .456), (.455, .460), (.520, .470), (.531, .452), (.539, .458), (.522, .492), (.460, .478), (.428, .474), (.446, .505), (.480, .530)], .006), s * .058, s * .071, ALU, .003, 'braket_spatbor'); baut([(s * .071, .470, .412), (s * .071, .516, .443)], .006, BAJA); lempeng(bulat([(.505, .535), (.535, .560), (.548, .548), (.527, .500)], .006), s * .056, s * .066, ALU, .002, 'braket_spatbor')
        # side reflector on its clip; bracket of the lamp and the indicators
        kotak((s * .102, .768, GZ(.768) + .002), (.010, .062, .030), -26, BESI, .003, 'reflektor'); kotak((s * .1085, .768, GZ(.768) + .002), (.006, .054, .024), -26, AMBER, .002, 'reflektor'); kotak((s * .090, .768, GZ(.768)), (.020, .024, .020), -26, BAJA, .003, 'reflektor')
        lempeng(bulat([(.318, .895), (.345, .898), (.415, .888), (.425, .845), (.400, .825), (.362, .820), (.338, .838)], .008), s * .086, s * .092, BESI, .002, 'braket_lampu'); baut([(s * .092, .858, .398)], .010, BAJA, .006); pipa([(s * .09, .846, .372, .0105), (s * .125, .846, .372, .0095), (s * .132, .846, .372, .013)], KARET, 10, 'sein')
        sein(np.array([s * .1715, .846, .372]), .042, .0265, 1)
    pipa([(-.078, *AD, .008), (.078, *AD, .008)], BAJA, 8, 'as')
    a = GZ(.884); kulit([[(x, .884 + e, a + z - .497 * e) for x, z in bulat([(-.103, .020, .02), (-.103, -.024, .02), (-.040, -.052, .02), (.040, -.052, .02), (.103, -.024, .02), (.103, .020, .02), (.05, .008, .02), (-.05, .008, .02)])] for e in (-.010, .008)], HITAM, 'segitiga')
    a = GZ(.690); kulit([[(x, .690 + e, a + z - .497 * e) for x, z in bulat([(-.104, .022, .02), (-.104, -.024, .02), (-.045, -.052, .02), (.045, -.052, .02), (.104, -.024, .02), (.104, .022, .02), (.045, .030, .02), (-.045, .030, .02)])] for e in (-.014, .012)], HITAM, 'segitiga'); [baut([(s * .104, .692, GZ(.692) + .010)], .0075, BAJA, .006) for s in (1, -1)]
    pipa([(0, .875, GZ(.875) - .032, .023), (0, .70, GZ(.70) - .032, .025)], HITAM, 14, 'kepala'); putar((0, .892, GZ(.892) - .032), SUDUT, [(0, .017), (.009, .017), (.011, .012), (.011, 1e-9)], BAJA, 6, 'kepala')
    lampu(); jam(); stang()
def sein(c, w, h, arah):  # an indicator: a black tub and an amber glass with a stepped rim; arah 1 looks ahead, -1 to the rear
    K = lambda a, b, r=.010: [(x, y) for x, y in bulat([(-a, -b), (a, -b), (a, b), (-a, b)], r, 3)]; R = lambda S, m, n: kulit([[(c[0] + x, c[1] + y, c[2] + arah * z) for x, y in K(a, b)] for z, a, b in S], m, n)
    R([(-.034, w * .62, h * .62), (-.026, w * .90, h * .88), (.006, w, h), (.009, w, h)], PLASTIK, 'sein'); R([(.008, w * .985, h * .975), (.022, w * .95, h * .93), (.027, w * .88, h * .84)], AMBER, 'sein')
    for s in (1, -1): putar((c[0] + s * w * .66, c[1], c[2] + arah * .0275), (0, 0, arah), [(-.002, .0034), (.0012, .0030), (.0012, 1e-9)], BAJA, 6, 'sein')
def lampu():
    o = np.array([0, .860, .455]); t = np.radians(4); ez, ey = np.array([0, np.sin(t), np.cos(t)]), np.array([0, np.cos(t), -np.sin(t)]); K = lambda w, h, z, r=.024, n=4: [o + [x, 0, 0] + ey * y + ez * z for x, y in bulat([(-w, -h), (0, -h * 1.03, .06), (w, -h), (w, h), (0, h * 1.03, .06), (-w, h)], r, n)]
    kulit([K(.052, .034, -.105), K(.066, .047, -.095), K(.076, .054, -.060), K(.0835, .0585, -.034)], PLASTIK, 'lampu'); kulit([K(.0845, .0595, -.036), K(.0905, .0650, -.032), K(.0912, .0655, -.006), K(.0885, .0632, .000), K(.0840, .0585, .0015), K(.0800, .0548, -.004)], KROM, 'lampu')
    R = [K(.0815 * q, .0560 * q, z, .024 * q) for q, z in ((1, -.0035), (.97, .0020), (.80, .0052), (.45, .0085), (.01, .0095))]; u0, v0, u1, v1 = KACA; V = np.array([p for r in R for p in r]) - o; U = [((u0 + u1) / 2 - x / .0825 * (u1 - u0) / 2 * .98, (v0 + v1) / 2 - y / .0575 * (v1 - v0) / 2 * .98) for x, y in zip(V[:, 0], V @ ey)]; hadap(jala('kaca_lampu', R, (.66, .68, .66, .10, .25), U, True), (0, 0, 1))
    putar(o + ey * -.0615 + ez * .0005, ez, [(-.002, .0038), (.002, .0032), (.002, 1e-9)], BAJA, 7, 'lampu'); kotak((0, .800, .395), (.030, .050, .030), 0, BESI, .004, 'lampu'); putar((0, .748, .418), (0, -.1, 1), [(-.03, .010), (-.022, .030), (.004, .0335), (.010, .030), (.011, .012), (.014, 1e-9)], KROM, 18, 'klakson'); kotak((0, .752, .385), (.018, .05, .014), 0, BESI, .003, 'klakson')
def jam():
    o = np.array([0, .966, .360]); a = np.radians(23); n, m = np.array([0, np.cos(a), -np.sin(a)]), np.array([0, np.sin(a), np.cos(a)]); T = lambda x, t, h: o + [x, 0, 0] + m * t + n * h; K = lambda w, d0, d1, h, r=.012: [T(x, t, h) for x, t in bulat([(-w, -d0), (w, -d0), (w * 1.03, d1), (-w * 1.03, d1)], r, 3)]
    kulit([K(.050, .034, .030, -.050), K(.062, .042, .042, -.040), K(.0685, .0475, .0475, -.018), K(.0715, .0500, .0500, -.0175), K(.0725, .0505, .0510, -.002), K(.0705, .0485, .0490, .0015), K(.0655, .0440, .0450, .0010), K(.0640, .0425, .0435, -.0035)], PLASTIK, 'jam')
    u0, v0, u1, v1 = DIAL; Q = [(x, t) for x, t in bulat([(-.0645, -.0430), (.0645, -.0430), (.0660, .0440), (-.0660, .0440)], .010, 3)]; hadap(_isi('muka_jam', [T(x, t, -.003) for x, t in Q] + [T(0, 0, -.003)], [[i, (i + 1) % len(Q), len(Q)] for i in range(len(Q))], (.92, .92, .92, .6, 0), [(.5 * (u0 + u1) - x / .0662 * (u1 - u0) / 2 * .985, .5 * (v0 + v1) - (t - .0005) / .0436 * (v1 - v0) / 2 * .985) for x, t in Q] + [(.5 * (u0 + u1), .5 * (v0 + v1))]), n)
    putar(T(-.046, -.030, -.003), n, [(-.002, .0125), (.0055, .0120), (.0055, .0085), (.0020, .0080), (.0020, 1e-9)], PLASTIK, 16, 'kunci'); q = T(-.046, -.030, .002); putar(q, n, [(-.001, .0070), (.0015, .0068), (.0015, 1e-9)], BAJA, 12, 'kunci'); kulit([[q + n * h + [x, 0, 0] + m * t for x, t in ((-.0012, -w), (.0012, -w), (.0012, w), (-.0012, w))] for h, w in ((0, .0032), (.010, .0032), (.0105, .009), (.028, .010), (.031, .007))], KROM, 'kunci')
    kotak((0, .915, .350), (.070, .012, .060), 23, BESI, .003, 'jam'); [pipa([(s * .035, .888, .322, .006), (s * .035, .918, .340, .006)], BESI, 6, 'jam') for s in (1, -1)]; selang([(.02, .925, .375), (.05, .895, .395), (.072, .80, .405), (.066, .68, .430), (.070, .58, .462), (.060, .46, .520), (.050, .35, .590), (.044, .295, .612)], .0036, KARET, 5, 4)
def stang():
    P = [(.345, .989, .138), (.25, .9945, .186), (.215, .996, .204), (.188, .989, .224), (.160, .965, .250), (.130, .936, .278), (.100, .920, .298), (.060, .915, .304), (0, .915, .304)]; P += [(-x, y, z) for x, y, z in P[-2::-1]]; pipa([(*p, .0110) for p in kurva(P, 3)], KROM, 9, 'stang')
    for s in (1, -1):
        kotak((s * .046, .903, .306), (.024, .032, .036), -20, HITAM, .004, 'dudukan_stang'); [putar((s * .046, .919, zz), (0, 1, -.35), [(-.002, .005), (.004, .0045), (.004, 1e-9)], BAJA, 6, 'baut') for zz in (.291, .318)]
        A, B = np.array([s * .236, .9952, .1935]), np.array([s * .364, .988, .1285]); d = B - A; g = lambda t, r: (*(A + d * t), r); pipa([g(-.006, .013), g(0, .0215), g(.045, .0215), g(.055, .0165)], KARET, 12, 'gagang'); S = []
        for i in range(9): S += [g(.075 + .096 * i, .0158), g(.085 + .096 * i, .0172), g(.135 + .096 * i, .0172), g(.145 + .096 * i, .0158)]
        pipa(S + [g(.955, .0165), g(.96, .0175), g(.985, .0175)], KARET, 11, 'gagang'); putar(A + d * .985, d, [(0, .0165), (.010, .0165), (.014, .0135), (.014, 1e-9)], KROM, 12, 'ujung_stang')
        # switch box with its buttons (left), throttle housing (right); lever with a ball at its end, on a clamp
        t = d / np.linalg.norm(d); u = np.cross(t, [0, 1., 0]); u /= np.linalg.norm(u); u = u if u[2] > 0 else -u; v = np.array([0, 1., 0]) - t * t[1]; v /= np.linalg.norm(v); C = lambda x, a, b: A + t * x + u * a + v * b  # t outward, u ahead, v up
        W = [(-.044, .017, .019), (-.041, .020, .022), (-.006, .020, .022), (-.003, .017, .019)] if s > 0 else [(-.036, .016, .018), (-.033, .019, .021), (-.006, .021, .021), (-.003, .018, .018)]; kulit([[C(x, a, b) for a, b in cincin(p, q, 14, 3.4)] for x, p, q in W], PLASTIK, 'sakelar')
        if s > 0: kulit([[C(-.024 + a, -.020 - h, .010 + b) for a, b in ((-.010, -.004), (.010, -.004), (.010, .004), (-.010, .004))] for h in (-.001, .004)], BESI, 'sakelar'); putar(C(-.030, -.019, -.004), -u, [(0, .0052), (.005, .0048), (.005, 1e-9)], BESI, 8, 'sakelar'); putar(C(-.014, -.018, -.012), -u, [(0, .0056), (.006, .0050), (.006, 1e-9)], KUNING, 9, 'sakelar')
        else: selang([C(-.018, .012, -.016), C(-.055, .035, -.030), C(-.12, .070, -.055), (-.045, .86, .335), (-.03, .74, .28)], .0036, KARET, 5)
        kulit([[C(x, a, b) for a, b in cincin(p, q, 12, 3.2)] for x, p, q in ((-.074, .015, .016), (-.072, .0175, .0185), (-.052, .0175, .0185), (-.050, .015, .016))], BESI, 'tuas'); kotak(C(-.062, .030, -.004), (.030, .016, .034), 0, BESI, .003, 'tuas'); putar(C(-.052, .040, .005), v, [(-.018, .007), (.004, .007), (.006, .005), (.006, 1e-9)], BAJA, 8, 'tuas')
        J = [C(x, a, b) for x, a, b in ((-.060, .040, -.004), (-.030, .050, -.005), (.010, .052, -.008), (.055, .048, -.012), (.100, .046, -.016), (.128, .047, -.019))]; J = kurva(J, 2); r = np.interp(np.arange(len(J)), [0, 2, 5, 10], [.0085, .0078, .0060, .0055]); m = ALU if s < 0 else BESI; pipa(np.column_stack([J, r]), BESI, 7, 'tuas'); putar(J[-1], J[-1] - J[-2], [(-.004, .004), (.001, .0085), (.007, .0085), (.011, .005), (.0115, 1e-9)], BESI, 9, 'tuas')
        E = [C(-.066, .044, -.006), C(-.10, .055, -.016)]; selang(E + ([(-.06, .885, .392), (-.075, .80, .400), (-.092, .70, .425), (-.098, .58, .470), (-.092, .42, .520), (-.078, .28, .555), (-.066, .214, .580)] if s < 0 else [(.07, .875, .372), (.045, .76, .345), (.040, .66, .26), (.045, .56, .13), (.060, .46, .055)]), .0038, KARET, 5, 4)
        # mirror: a rectangle with round corners on a bent stem
        q0 = C(-.062, .004, .020); putar(q0, (0, 1, 0), [(-.004, .009), (.012, .009), (.020, .0062), (.022, .004)], KARET, 9, 'spion'); c = np.array([s * .322, 1.140, .186]); mata = np.array([0, 1.42, -.24]); nn = (mata - c) / np.linalg.norm(mata - c) + [0, .0, -1.]; nn /= np.linalg.norm(nn); a = np.cross([0, 1., 0], nn); a /= np.linalg.norm(a); a = a * np.sign(a[0] * s); b = np.cross(nn, a); b = b * np.sign(b[1]); O = lambda w, h, e, r=.014: [c + a * x + b * y + nn * e for x, y in bulat([(-w, -h * .92), (w, -h), (w, h * .94), (-w, h)], r, 3)]
        kulit([O(.030, .018, -.026), O(.050, .032, -.020), O(.0575, .0385, -.008), O(.0590, .0400, .001), O(.0575, .0385, .003)], PLASTIK, 'spion'); hadap(jala('cermin', [O(.0560, .0370, .0032), O(.0005, .0005, .0034, 0)], CERMIN, None, True), nn) if len(O(.0005, .0005, .0034, 0)) == len(O(.056, .037, .0032)) else hadap(_isi('cermin', O(.0560, .0370, .0032) + [c + nn * .0034], [[i, (i + 1) % 12, 12] for i in range(12)], CERMIN), nn)
        pipa([(*p, .0044) for p in kurva([q0 + [0, .018, 0], q0 + [s * .004, .050, .002], q0 + [s * .030, .090, .004], c - a * .030 - b * .010 - nn * .020], 3)], BESI, 6, 'spion'); putar(c - a * .026 - b * .008 - nn * .018, -nn, [(-.004, .012), (.006, .010), (.008, 1e-9)], PLASTIK, 9, 'spion')

# ---------- tank, side covers, seat ----------
ATAS = garis([(-.206, .652), (-.19, .668), (-.14, .715), (-.105, .755), (-.088, .779), (-.06, .7895), (-.03, .8005), (0, .8125), (.04, .8235), (.08, .8300), (.13, .8335), (.18, .8335), (.23, .8290), (.27, .8210), (.30, .8080), (.32, .7880), (.333, .7580), (.338, .7300)])
BAWAH = garis([(-.206, .646), (-.15, .654), (-.09, .644), (-.04, .624), (.0, .602), (.03, .600), (.07, .612), (.12, .628), (.19, .648), (.26, .661), (.31, .669), (.330, .682), (.338, .700)])
LEBAR = garis([(-.206, .058), (-.15, .084), (-.08, .101), (0, .113), (.08, .1205), (.16, .1225), (.23, .1190), (.28, .1095), (.31, .0960), (.330, .0760), (.338, .0580)])
def lumat(g, z, r=.012): d = min(r, max(z + .206, 0), max(.338 - z, 0)); return np.mean([g(z + q) for q in np.linspace(-d, d, 7)])
def tangki():
    n = 36; zz = np.concatenate([[-.2055, -.198, -.185, -.165, -.145, -.125, -.108, -.096, -.086, -.072], np.linspace(-.05, .25, 14), [.268, .284, .298, .311, .322, .331, .3375]]); a = np.arange(n) * 2 * np.pi / n + np.pi / n; cs, sn = np.cos(a), np.sin(a); R = []; PA, PB = 3.0, 3.6
    for z in zz: t, b, w = (lumat(g, z) for g in (ATAS, BAWAH, LEBAR)); c = b + .46 * (t - b); R.append(np.column_stack([w * np.sign(cs) * np.where(sn > 0, np.abs(cs) ** (2 / PA), np.abs(cs) ** (2 / PB)) * np.where(sn > 0, 1 - .10 * np.abs(sn) ** 2, 1 - .05 * np.abs(sn) ** 2), np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / PA), c - (c - b) * np.abs(sn) ** (2 / PB)), np.full(n, z)]))
    cat(kulit(R, CAT, 'tangki')); T = np.array([0, 1, -.02]); o = (0, ATAS(.155) - .001, .155)
    putar(o, T, [(-.003, .034), (.004, .034), (.005, .031)], KROM, 22, 'tutup_tangki'); putar(o, T, [(.003, .026), (.010, .027), (.0105, .0355), (.020, .0355), (.0235, .032), (.0235, .016), (.0265, .0145), (.0265, 1e-9)], PLASTIK, 24, 'tutup_tangki'); [kotak((.031 * np.cos(b), o[1] + .0155, .155 + .031 * np.sin(b)), (.012, .009, .012), 0, PLASTIK, .002, 'tutup_tangki') for b in np.arange(8) * np.pi / 4]
    kotak((0, .668, .14), (.06, .05, .30), -8, GELAP, .01, 'dasar_tangki'); pipa([(.03, .62, .035, .009), (.03, .588, .035, .009)], ALU2, 8, 'keran'); pipa([(.03, .60, .035, .005), (.062, .598, .035, .005)], ALU2, 6, 'keran'); kotak((.064, .598, .042), (.006, .010, .030), 0, BAJA, .002, 'keran'); selang([(.03, .588, .035), (.03, .575, .040), (.018, .562, .055)], .0045, KARET, 6)
TUTUP = [(-.014, .626, .003), (-.050, .643, .006), (-.110, .655), (-.188, .664, .004), (-.256, .624, .010), (-.330, .628), (-.450, .652), (-.600, .682), (-.705, .699, .006), (-.717, .679, .008), (-.660, .642, .02), (-.520, .602), (-.430, .584), (-.300, .547), (-.210, .520, .02), (-.150, .509, .015), (-.098, .510, .015), (-.045, .543, .015), (.002, .588, .008)]
SISI = muka([(-.014, .626, .102), (.0, .59, .098), (-.05, .59, .110), (-.05, .545, .101), (-.12, .65, .100), (-.12, .58, .1165), (-.12, .512, .103), (-.19, .66, .099), (-.22, .59, .119), (-.21, .522, .108), (-.33, .625, .113), (-.33, .56, .116), (-.45, .65, .112), (-.45, .592, .1145), (-.60, .68, .104), (-.60, .628, .106), (-.71, .69, .087)])
def badan():
    i0 = len(out); panel(TUTUP, lambda Q: SISI(Q) + .0, CAT, .005, b=.0035, h=.034, nama='tutup_samping', belakang=PLASTIK)
    for p in out[i0:]: cat(p); b = np.asarray(p['mat'])[:, 0] < .5; p['UV'][b] = PUTIH
    for s in (1, -1): putar((s * SISI([(-.232, .543)])[0], .543, -.232), (s, 0, 0), [(-.002, .0085), (.004, .0080), (.0045, 1e-9)], KROM, 8, 'baut'); putar((s * SISI([(-.10, .530)])[0], .530, -.100), (s, 0, 0), [(-.002, .0065), (.003, .0060), (.0035, 1e-9)], KROM, 8, 'baut')
JT = garis([(-.764, .745), (-.760, .768), (-.752, .787), (-.738, .798), (-.715, .802), (-.65, .8015), (-.58, .8000), (-.52, .7975), (-.48, .7930), (-.44, .7840), (-.40, .7750), (-.35, .7680), (-.30, .7660), (-.25, .7680), (-.20, .7750), (-.16, .7830), (-.125, .7880), (-.105, .7870), (-.092, .7800), (-.086, .7700)])
JB = garis([(-.764, .722), (-.74, .708), (-.70, .699), (-.60, .681), (-.45, .643), (-.33, .616), (-.256, .611), (-.20, .645), (-.15, .698), (-.11, .738), (-.086, .760)]); JW = garis([(-.764, .066), (-.757, .088), (-.74, .104), (-.70, .1155), (-.60, .1215), (-.45, .1235), (-.33, .1195), (-.25, .1130), (-.18, .1010), (-.12, .0900), (-.095, .0820), (-.086, .0720)])
def jok():
    zz = np.concatenate([[-.7635, -.760, -.754, -.745], np.linspace(-.73, -.13, 27), [-.115, -.104, -.096, -.090, -.0865]]); a = np.radians([-168, -90, -12, 2, 13, 25, 38, 54, 74, 106, 126, 142, 155, 167, 178]); R = []; m = lambda g, z: np.mean([g(z + q) for q in np.linspace(-1, 1, 7) * max(0, min(.014, z + .764, -.086 - z))])
    for z in zz: t, b, w = m(JT, z), m(JB, z), m(JW, z); c = b + .36 * (t - b); sn, cs = np.sin(a), np.cos(a); R.append(np.column_stack([w * np.sign(cs) * np.abs(cs) ** (2 / 3.4) * np.where(sn < 0, 1 + sn * .03, 1), np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 3.0), c - (c - b) * np.abs(sn) ** .35), np.full(len(a), z)]))
    n = len(a); kulit(R, (*(q * 1.9 for q in JOK[:3]), *JOK[3:]), 'jok', di(P_JOK, np.append(np.tile((np.arange(n) - 1.) / (n - 2), len(zz)), [.5, .5]), np.append(np.repeat((-.086 - zz) / .678, n), [0, 1]))); C = lambda z: np.array([m(JW, z) - .0005, m(JB, z) + .003, z])
    for s in (1, -1): pipa([(*(C(z) * [s, 1, 1]), .0030) for z in np.concatenate([[-.760, -.748], np.linspace(-.72, -.27, 12), [-.245, -.21, -.16, -.12, -.094]])], KARET, 4, 'pelipit')
    lempeng(bulat([(-.74, .708), (-.45, .655), (-.30, .630), (-.30, .60), (-.62, .655), (-.74, .690)], .006), -.085, .085, GELAP, .003, 'dasar_jok')

# ---------- carrier and grab rail, tail lamp ----------
def ekor():
    P = [(.094, .588, -.500), (.094, .604, -.600), (.094, .627, -.700), (.0935, .644, -.727), (.091, .672, -.746), (.086, .735, -.767), (.080, .795, -.785), (.071, .822, -.792), (.050, .8355, -.795), (0, .8375, -.796)]; P += [(-x, y, z) for x, y, z in P[-2::-1]]; pipa([(*p, .0088) for p in kurva(P, 2)], KROM, 9, 'behel')
    Q = [(.079, .787, -.783), (.0765, .7905, -.86), (.0730, .7965, -.955), (.0690, .7995, -.992), (.0580, .8010, -1.004), (0, .8010, -1.005)]; Q += [(-x, y, z) for x, y, z in Q[-2::-1]]; pipa([(*p, .0052) for p in kurva(Q, 2)], KROM, 7, 'rak')
    for z, y, w in ((-.845, .7900, .077), (-.905, .7935, .0750), (-.955, .7970, .0728)): pipa([(-w, y, z, .0042), (w, y, z, .0042)], KROM, 6, 'rak')
    for s in (1, -1): pipa([(s * .028, .834, -.795, .0040), (s * .030, .795, -.86, .0040), (s * .029, .801, -1.002, .0040)], KROM, 6, 'rak'); pipa([(s * .075, .789, -.905, .0045), (s * .0885, .706, -.756, .0045)], KROM, 6, 'rak'); kotak((s * .094, .597, -.545), (.024, .026, .030), 9, BESI, .003, 'behel'); baut([(s * .103, .592, -.515), (s * .103, .600, -.575)], .0075, BAJA, .005)
    K = lambda w, a, b, z, r=.010: [(x, y, z) for x, y in bulat([(-w, a), (w, a), (w * .96, b), (-w * .96, b)], r, 3)]
    kulit([K(.030, .690, .738, -.730), K(.042, .676, .745, -.770), K(.047, .668, .748, -.820), K(.0525, .663, .750, -.882), K(.0535, .662, .751, -.889)], PLASTIK, 'rumah_lampu')
    for i, (a, b, e) in enumerate(((.7215, .7490, -.9115), (.6930, .7205, -.9180), (.6640, .6920, -.9235))): kulit([K(.0520, a, b, -.886, .004), K(.0520, a, b, e + .008, .004), K(.0505, a + .002, b - .002, e, .004)], MERAH, 'lampu_belakang')
    for s in (1, -1): pipa([(s * .045, .690, -.800, .013), (s * .075, .686, -.808, .0105), (s * .092, .684, -.812, .0125)], KARET, 9, 'sein'); sein(np.array([s * .132, .680, -.822]), .038, .0260, -1)
    # carrier of the number plate, hanging from the mudguard
    lempeng([(-.888, .650), (-.905, .645), (-.968, .540), (-.960, .536)], -.045, .045, PLASTIK, .001, 'pelat'); lempeng([(-.862, .655), (-.905, .650), (-.905, .636), (-.866, .640)], -.030, .030, PLASTIK, .002, 'pelat')

# ---------- frame, swinging arm, shock absorbers, stand ----------
def rangka():
    for s in (1, -1):
        L = kurva([(.022, .680, .318), (.045, .667, .290), (.052, .628, .210), (.055, .578, .108), (.057, .528, .012), (.060, .503, -.045), (.062, .4975, -.105), (.066, .4975, -.200), (.072, .4990, -.262), (.080, .513, -.302), (.086, .545, -.335), (.090, .583, -.370), (.092, .618, -.440)], 2); hitamkan(pipa([(s * x, y, z, .0125) for x, y, z in L], hitam(), 9, 'rangka')); hitamkan(pipa([(s * .035, .690, .20, .012), (s * .050, .668, .0, .012), (s * .072, .640, -.22, .012), (s * .086, .632, -.44, .012), (s * .078, .668, -.66, .010), (s * .060, .690, -.75, .010)], hitam(), 7, 'rangka'))
        # hanger behind the engine down to the pivot of the arm; gussets
        hitamkan(lempeng(bulat([(-.075, .505), (-.180, .505), (-.235, .470), (-.262, .385), (-.258, .330), (-.232, .262), (-.196, .258), (-.192, .330), (-.175, .420), (-.080, .462)], .014), s * .046, s * .056, hitam(), .003, 'rangka')); baut([(s * .057, .4555, -.074), (s * .057, .470, -.17), (s * .057, .284, -.215)], .0085, BAJA, .007)
        putar((s * .060, .360, -.225), (s, 0, 0), [(0, .022), (.030, .022), (.032, .016), (.036, .013), (.036, 1e-9)], BESI, 14, 'poros'); putar((s * .094, .360, -.225), (s, 0, 0), [(0, .0115), (.009, .0115), (.011, .009), (.011, 1e-9)], BAJA, 6, 'poros')
        q = [(.360, -.225, .0165), (.352, -.285, .0160), (.325, -.420, .0150), (.300, -.545, .0140), (.288, -.612, .0135)]; hitamkan(kulit([[(s * .086 + b * .72 * r / .016 * .016 * 1.0, y + c * r, z) for b, c in cincin(1, 1, 10, 3.2)] for y, z, r in q], hitam(), 'lengan')); hitamkan(lempeng(bulat([(-.575, .305), (-.660, .302), (-.678, .287), (-.660, .272), (-.575, .275)], .008), s * .078, s * .090, hitam(), .002, 'lengan')); putar((s * .090, *AB), (s, 0, 0), [(0, .0150), (.005, .0150), (.005, .0115), (.015, .0115), (.016, .0075), (.021, .007), (.021, 1e-9)], BAJA, 6 if s < 0 else 12, 'as'); pipa([(s * .088, .287, -.655, .004), (s * .088, .287, -.700, .0035)], BAJA, 6, 'as')
        # shock absorber: black cap, chrome spring, alloy foot
        A, B = np.array([s * .1175, .622, -.4415]), np.array([s * .1100, .325, -.6000]); d = B - A; w = lambda t, r: (*(A + d * t), r); putar(A, (s, 0, 0), [(-.022, .0215), (.014, .0215), (.017, .018), (.017, 1e-9)], KARET, 14, 'peredam_kejut'); putar(A + [s * .016, 0, 0], (s, 0, 0), [(0, .0125), (.006, .0120), (.009, .008), (.012, .0075), (.012, 1e-9)], KROM, 12, 'peredam_kejut')
        pipa([w(.03, .021), w(.09, .0255), w(.135, .0255), w(.14, .012), w(.66, .012), w(.665, .024), w(.70, .024), w(.705, .017)], BESI, 12, 'peredam_kejut'); pipa([w(.70, .0170), w(.75, .0185), w(.90, .0170), w(.95, .015)], ALU, 12, 'peredam_kejut'); putar(B, (s, 0, 0), [(-.014, .0165), (.013, .0165), (.015, .014), (.015, .0095), (.022, .009), (.022, 1e-9)], ALU, 14, 'peredam_kejut')
        e = d / np.linalg.norm(d); u = np.cross(e, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(e, u); t = np.linspace(0, 1, 8 * 12 + 1); pipa([(*(A + d * (.14 + .52 * q_) + .0212 * (u * np.cos(b) + v * np.sin(b))), .0036) for q_, b in zip(t, t * 12 * 2 * np.pi)], KROM, 4, 'per')
        # pillion pegs, folded up
        kotak((s * .098, .340, -.432), (.022, .030, .030), 10, BESI, .004, 'pijakan_belakang'); S = [(s * .112, .340, -.432, .009)] + [(s * (.113 + .010 * q), .350 + .090 * q, -.437 - .038 * q, r) for i in range(6) for q, r in ((.02 + i * .16, .0125), (.04 + i * .16, .0142), (.13 + i * .16, .0142), (.15 + i * .16, .0125))]; pipa(S, KARET, 9, 'pijakan_belakang')
    pipa([(-.082, .350, -.296, .012), (.082, .350, -.296, .012)], BESI, 8, 'lengan'); pipa([(-.088, *AB, .008), (.088, *AB, .008)], BAJA, 8, 'as')
    # air box and battery between the covers; chain cover of chrome
    hitamkan(kotak((0, .560, -.165), (.150, .100, .27), 0, hitam(PLASTIK), .008, 'kotak_udara')); hitamkan(lempeng(bulat([(-.050, .600), (-.050, .468), (-.144, .452), (-.238, .436), (-.355, .430), (-.368, .460), (-.398, .510), (-.450, .572), (-.450, .610)], .008), -.052, .052, hitam(PLASTIK), .004, 'kotak_aki')); hitamkan(kotak((0, .625, -.50), (.13, .05, .26), 9, hitam(PLASTIK), .006, 'kotak_udara'))
    G = bulat([(-.222, .4340, .004), (-.440, .4250, .05), (-.600, .4130, .05), (-.690, .4030, .03), (-.717, .3830, .015), (-.690, .3700, .006), (-.560, .3760, .03), (-.440, .3745, .03), (-.310, .3690, .02), (-.222, .3840, .004)], .01, 2); lempeng(G, .040, .080, KROM, .004, 'tutup_rantai'); lempeng(bulat([(-.250, .418), (-.440, .4095), (-.640, .3960), (-.660, .3860), (-.440, .3920), (-.250, .4000)], .005), .078, .0815, KROM, .0015, 'tutup_rantai'); baut([(.0815, .404, -.270), (.080, .391, -.690)], .0065, BAJA, .004)
    # side stand, folded back along the left side
    kotak((.066, .243, -.200), (.020, .040, .036), 0, BESI, .004, 'standar'); hitamkan(pipa([(.080, .240, -.200, .0105), (.092, .226, -.27, .0098), (.102, .212, -.38, .0092), (.106, .207, -.425, .0092)], hitam(), 8, 'standar')); hitamkan(kotak((.108, .204, -.438), (.022, .010, .042), 0, hitam(), .003, 'standar')); selang([(.080, .262, -.205), (.092, .246, -.27), (.097, .232, -.32)], .0045, BAJA, 5)

# ---------- engine: a single lying almost level under the frame ----------
def bubuh(p):  # alloy parts look at their worn area from the side
    V = p['V']; p['UV'] = di(P_MESIN, (V[:, 2] + .235) / .30, (V[:, 1] - .45) / (.29 - .45)); return p
def mesin():
    B = bubuh; B(lempeng(bulat([(-.226, .425), (-.12, .440), (.020, .446), (.054, .430), (.060, .350), (.045, .305), (-.03, .296), (-.17, .296), (-.222, .310)], .012), -.072, .068, ALU2, .006, 'karter')); B(lempeng(bulat([(-.12, .444), (-.02, .454), (.010, .446), (-.02, .430), (-.13, .428)], .006), -.045, .045, ALU2, .004, 'karter'))
    # left: one long cover that runs into the chain cover, with a raised round over the generator and a step for the sprocket
    K = bulat([(-.2255, .4350, .006), (-.120, .4385, .03), (-.060, .4400, .02), (-.010, .4400, .03), (.030, .4240, .03), (.050, .3950, .03), (.052, .3600, .03), (.036, .3270, .03), (.005, .3110, .03), (-.060, .3100, .02), (-.150, .3080, .02), (-.206, .3080, .015), (-.222, .3260, .012), (-.2255, .3600, .01)], .02, 3); B(lempeng(K, .066, .0900, ALU, .004, 'tutup_mesin', False)); Z = lambda c, r, a, b, n: [(c[0] + r * np.cos(t), c[1] + r * np.sin(t)) for t in np.radians(np.linspace(a, b, n))]
    J = np.array(Z((-.012, .376), .0610, 100, -100, 18) + Z((-.095, .375), .0620, -96, -254, 16)); B(lempeng(J, .088, .0965, ALU, .003, 'tutup_mesin', False)); B(putar((.0955, .376, -.012), (1, 0, 0), [(0, .0600), (.0065, .0590), (.0095, .0560), (.0098, .0500), (.0090, .0480), (.0094, 1e-9)], ALU, 34, 'tutup_mesin')); baut([(.0960, *q) for q in ((.4255, -.056), (.3265, -.062), (.404, -.146), (.347, -.146))] + [(.0900, *q) for q in ((.424, -.205), (.322, -.196))], .0052, BAJA, .003)
    # right: the clutch cover with its round, bolts along the edge
    C = bulat([(-.155, .404, .02), (-.128, .431, .015), (-.060, .4345, .02), (.020, .4290, .01), (.047, .4210, .012), (.053, .3850, .02), (.060, .3440, .012), (.044, .3080, .015), (.010, .2965, .02), (-.080, .3010, .02), (-.144, .3190, .02), (-.159, .3620, .02)], .015, 3); B(lempeng(C, -.068, -.100, ALU, .006, 'tutup_kopling', False)); B(putar((-.0985, .3660, -.012), (-1, 0, 0), [(0, .0655), (.012, .0640), (.0185, .0590), (.0205, .0520), (.0195, .0480), (.0200, 1e-9)], ALU, 34, 'tutup_kopling')); baut([(-.0985, *q) for q in ((.4215, -.118), (.4245, .008), (.411, .044), (.3190, .044), (.3080, -.082), (.334, -.142))], .0056, BAJA, .005); B(putar((-.095, .336, -.136), (-1, 0, 0), [(0, .0200), (.012, .0185), (.016, .0140), (.017, .010)], ALU, 14, 'tutup_kopling')); lempeng(bulat([(.028, .314), (.078, .300), (.080, .292), (.03, .292)], .004), -.098, -.066, ALU, .003, 'tutup_kopling')
    # cylinder and head, tipped up a few degrees
    i0 = len(out); y0 = .394
    kotak((0, y0, .088), (.090, .096, .075), 0, SIRIP, .008, 'silinder')
    for i in range(9): z = .0545 + .0066 * i; w, h = .0515, .0560; kulit([[(x, y0 + y, z + e) for x, y in bulat([(-w + d, -h + d), (w - d, -h + d), (w - d, h - d), (-w + d, h - d)], .012, 2)] for e, d in ((-.0012, .0008), (.0012, .0008))], SIRIP, 'sirip')
    kotak((0, y0 + .001, .1125), (.108, .118, .010), 0, ALU2, .003, 'kepala_silinder'); kotak((0, y0, .152), (.086, .100, .080), 0, ALU2, .010, 'kepala_silinder')
    for i in range(7): y = y0 - .040 + .0128 * i; w = .0535; f = .206 - .00045 * (i - 3) ** 2 * 3; kulit([[(x, y + e, z) for x, z in bulat([(-w + d, .120), (w - d, .120), (w - d, f - d, .014), (-w + d, f - d, .014)], .002, 3)] for e, d in ((-.0014, .0008), (.0014, .0008))], ALU2, 'sirip_kepala')
    putar((0, y0 + .048, .163), (0, 1, .25), [(0, .0235), (.012, .0235), (.014, .0200), (.017, .0200), (.017, 1e-9)], ALU2, 14, 'tutup_klep'); putar((0, y0 - .048, .168), (0, -1, .25), [(0, .0235), (.012, .0235), (.014, .0200), (.017, .0200), (.017, 1e-9)], ALU2, 14, 'tutup_klep'); putar((.046, y0 + .004, .150), (1, 0, 0), [(0, .0270), (.007, .0265), (.0095, .0225), (.0095, 1e-9)], ALU2, 18, 'kepala_silinder')
    for x in (.030, -.030):
        for y in (.030, -.030): putar((x, y0 + y, .196), (0, 0, 1), [(-.004, .0085), (.008, .0085), (.010, .006), (.013, .0045), (.013, 1e-9)], BAJA, 6, 'baut')
    putar((-.046, y0 - .012, .148), (-1, .25, .1), [(0, .0095), (.008, .0095), (.010, .0125), (.026, .0125), (.030, .0090), (.034, .0070), (.034, 1e-9)], KARET, 10, 'busi')
    a = np.radians(-5); o = np.array([0, .390, .045])
    for p in out[i0:]: d = (p['V'] - o) * (1.05, 1.12, 1.06); p['V'] = np.column_stack([d[:, 0], d[:, 1] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 1] * np.sin(a) + d[:, 2] * np.cos(a)]) + o
    selang([(-.080, .392, .150), (-.100, .420, .140), (-.082, .500, .115), (-.040, .600, .105), (-.02, .65, .11)], .0040, KARET, 5, 4); baut([(s * .052, .394, .0555) for s in (1, -1)], .0075, BAJA, .007)
    # inlet pipe, carburettor, rubber to the air box
    pipa([(*p, .0155) for p in kurva([(0, .452, .150), (0, .485, .153), (0, .518, .145), (0, .541, .122), (0, .548, .100)], 3)], ALU2, 12, 'pipa_masuk'); kotak((0, .458, .151), (.052, .010, .036), 0, ALU2, .003, 'pipa_masuk'); kotak((0, .548, .096), (.050, .036, .010), 0, ALU2, .003, 'karburator'); putar((0, .548, .092), (0, 0, -1), [(0, .0165), (.012, .0175), (.030, .0195), (.044, .0195), (.045, .015)], ALU2, 14, 'karburator'); pipa([(0, .598, .066, .0135), (0, .592, .066, .0165), (0, .572, .066, .0165), (0, .566, .066, .0140), (0, .535, .066, .0140), (0, .531, .066, .0215), (0, .505, .066, .0205), (0, .496, .066, .0150), (0, .492, .066, .006)], ALU2, 14, 'karburator'); selang([(0, .598, .066), (0, .625, .06), (.0, .66, .08)], .0042, KARET, 5)
    pipa([(0, .548, .050, .0225), (0, .549, .030, .0225), (0, .551, .000, .0265), (0, .553, -.035, .0300)], KARET, 14, 'karet_udara'); selang([(.014, .500, .062), (.022, .47, .050), (.030, .42, .062), (.034, .33, .066)], .0032, KARET, 4)
    # foot rests: rubber blocks on a bar under the engine; gear pedal left, brake pedal right, kick starter
    pipa([(-.150, .274, -.098, .0100), (-.060, .270, -.098, .0100), (.060, .270, -.098, .0100), (.150, .274, -.098, .0100)], BESI, 8, 'pijakan'); kotak((0, .282, -.098), (.11, .020, .050), 0, BESI, .003, 'pijakan')
    for s in (1, -1):
        kulit([[(s * x, .294 + y, -.098 + z) for z, y in bulat([(-.0235 + d, -.0165 + d), (.0235 - d, -.0165 + d), (.0215 - d, .0165 - d), (-.0215 + d, .0165 - d)], .005, 2)] for x, d in ((.150, .004), (.153, 0), (.236, 0), (.240, .004))], KARET, 'pijakan'); [kotak((s * x, .3112, -.098), (.0055, .0035, .038), 0, KARET, .001, 'pijakan') for x in np.linspace(.160, .230, 7)]
    L = kurva([(.128, .292, .044), (.126, .306, .016), (.122, .319, -.040), (.122, .322, -.075), (.126, .330, -.130), (.130, .336, -.188)], 2); pipa(np.column_stack([L, np.interp(np.arange(len(L)), [0, 5, 10], [.0055, .0085, .0060])]), BAJA, 7, 'tuas_gigi'); putar((.094, .320, -.052), (1, 0, 0), [(0, .0095), (.022, .0095), (.023, .013), (.036, .013), (.037, 1e-9)], BAJA, 10, 'tuas_gigi'); pipa([(.124, .292, .044, .0065), (.130, .292, .044, .0095), (.162, .292, .044, .0095), (.166, .292, .044, .006)], KARET, 8, 'tuas_gigi'); kotak((.142, .341, -.196), (.036, .007, .034), 4, BAJA, .002, 'tuas_gigi')
    P = kurva([(-.126, .284, .040), (-.123, .270, .020), (-.120, .242, -.015), (-.119, .222, -.060), (-.120, .216, -.110), (-.115, .224, -.160), (-.100, .246, -.200)], 3); pipa(np.column_stack([P, np.full(len(P), .0072)]), BAJA, 8, 'pedal_rem'); kotak((-.138, .291, .042), (.046, .008, .034), 6, BAJA, .002, 'pedal_rem'); pipa([(-.060, .250, -.205, .010), (-.108, .250, -.205, .010)], BESI, 8, 'pedal_rem'); pipa([(-.096, .262, -.215, .0040), (-.074, .200, -.50, .0036), (-.063, .188, -.618, .0036)], BAJA, 5, 'batang_rem'); selang([(-.080, .268, -.215), (-.070, .34, -.222), (-.062, .42, -.215)], .004, BAJA, 5)
    P = kurva([(-.120, .336, -.136), (-.128, .362, -.126), (-.136, .400, -.110), (-.140, .445, -.103), (-.143, .485, -.113), (-.145, .506, -.126)], 2); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 4, 10], [.0095, .0075, .0070])]), KROM, 8, 'engkol'); lempeng(bulat([(-.158, .330), (-.146, .352), (-.122, .352), (-.114, .332), (-.124, .318), (-.150, .316)], .006), -.112, -.128, ALU, .003, 'engkol'); putar((-.145, .508, -.127), (-1, .1, 0), [(-.010, .010), (.010, .010), (.011, 1e-9)], KROM, 9, 'engkol'); q = lambda t, r: (-.157 - .004 * t, .510 + .016 * t, -.124 + .082 * t, r); pipa([q(-.04, .008)] + [q(.04 + .155 * i + e, r) for i in range(6) for e, r in ((0, .0096), (.02, .0112), (.115, .0112), (.135, .0096))] + [q(1, .008)], KARET, 9, 'engkol')

# ---------- exhaust on the right ----------
def knalpot():
    P = kurva([(-.012, .366, .158), (-.017, .340, .167), (-.030, .308, .170), (-.047, .280, .156), (-.064, .260, .122), (-.080, .249, .070), (-.092, .244, .010), (-.101, .242, -.070), (-.112, .244, -.150), (-.121, .249, -.215)], 3); n = 12; p = pipa([(*q, .0128) for q in P], PIPA, n, 'pipa_knalpot'); p['UV'] = di(P_PIPA, np.append(np.repeat(np.arange(len(P)) / (len(P) - 1), n), [0, 1]), np.append(np.tile(np.abs(np.arange(n) / 6 - 1), len(P)), [0, 0])); putar(P[0], P[1] - P[0], [(-.006, .022), (.004, .022), (.006, .017), (.014, .016), (.014, .012)], ALU2, 14, 'klem')
    A, B = np.array([-.1215, .2490, -.215]), np.array([-.1500, .2950, -.776]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); v = np.cross(u, d); v = v * np.sign(v[1]); n = 22  # one closed skin: neck, cone, barrel, end cap with its hole
    S = [(-.012, .0142), (.004, .0150), (.030, .0185), (.048, .0215), (.050, .0232), (.056, .0232), (.058, .0222), (.110, .0262), (.180, .0308), (.260, .0350), (.335, .0374), (.350, .0378), (l - .022, .0378), (l - .020, .0388), (l - .004, .0388), (l, .0370), (l - .003, .0340), (l - .003, .0140), (l + .004, .0125), (l + .004, .0095), (l - .030, .0090), (l - .032, 1e-5)]; R = [[A + d * t + (u * np.cos(b) + v * np.sin(b)) * r for b in np.arange(n) * 2 * np.pi / n] for t, r in S]; p = kulit(R, SENYAP, 'knalpot'); p['UV'] = di(P_PIPA, np.append(np.repeat([q[0] / l for q in S], n), [0, 1]), np.append(np.tile(.5 - .5 * np.sin(np.arange(n) * 2 * np.pi / n), len(S)), [0, 0])); G = np.tile(SENYAP, (len(p['V']), 1)).astype(float); G[19 * n:22 * n] = (.012, .010, .009, .9, 0); G[-1] = G[19 * n]; p['mat'] = G
    lempeng(bulat([(-.415, .292), (-.445, .292), (-.452, .330), (-.425, .338)], .006), -.098, -.106, BESI, .002, 'gantungan_knalpot'); baut([(-.107, .318, -.438)], .0085, BAJA, .006)

# ---------- wear over the whole bike: dust below, dull and rubbed places, rust on the bolts, heat colours on the pipe ----------
def lapuk(L):
    V, N, C, RM = L['V'], L['N'], L['C'], L['RM']; y = V[:, 1]; putaran = L['WH'][:, 0] > 0; asal = np.column_stack([C[:, :3], RM]).copy(); ya = lambda *M: np.any([np.abs(asal - np.array(m)).max(1) < 1e-6 for m in M], 0); a, b, c = derau(V, .09, 2), derau(V, .025, 3), derau(V, .22, 4); DEBU = np.array([.115, .092, .062]); bawah = lembut(.48, .16, y) * ~putaran; atas = np.clip(N[:, 1], 0, 1) ** 2 * ~putaran
    def campur(m, t, w): t = (t[:, None] if np.ndim(t) else t); C[:, :3] = np.where(m[:, None], C[:, :3] * (1 - t) + np.array(w) * t, C[:, :3])
    def kasar(m, r, lo=0): RM[:, 0] = np.where(m, np.clip(RM[:, 0] + r, lo, .95), RM[:, 0])
    m = ya(hitam(), hitam(PLASTIK)); C[m, :3] *= (1 + .9 * bawah * a + .5 * atas * c)[m, None]; kasar(m, .08 + .30 * bawah * (.5 + a) + .10 * atas + .06 * b)
    m = ya(HITAM); campur(m, .40 * bawah * a + .12 * atas * c + .02, DEBU); kasar(m, .06 + .3 * bawah + .1 * atas + .06 * b); m = ya(BESI, KARET); campur(m, .42 * bawah * a + .09 * atas, DEBU); m = ya(PLASTIK); campur(m, .30 * bawah * a + .16 * atas * c + .05 * b, (.085, .082, .078)); kasar(m, .10 * (b - .5))
    m = ya((JOK[0] * 1.9, JOK[1] * 1.9, JOK[2] * 1.9, *JOK[3:])); t = np.exp(-((V[:, 2] + .30) / .12) ** 2) * lembut(.70, .76, y); C[m, :3] *= (1 + .7 * t + .25 * a)[m, None]; kasar(m, -.15 * t + .08 * (b - .5)); m = L['UV'][:, 1] > .7005; kasar(m & ya(CAT), .10 * bawah + .10 * a ** 2 + .05 * b); g = ya(KARET) & (y > .97) & (np.abs(V[:, 0]) > .24); campur(g, .25 * a, (.05, .048, .046)); kasar(g, -.2 * a)
    r = np.hypot(V[:, 1] - np.where(V[:, 2] > 0, AD[0], AB[0]), V[:, 2] - np.where(V[:, 2] > 0, AD[1], AB[1])); R = np.where(V[:, 2] > 0, .280, .288); m = ya(BAN); t = lembut(.955, .985, r / R); campur(m, .8 * t, (.062, .058, .052)); campur(m, (1 - t) * (.10 + .28 * a), (.085, .068, .046))
    m = ya(KROM) & putaran; t = lembut(.2265, .2305, r); campur(m, t * (.20 + .30 * a), (.20, .15, .10)); campur(m, .07 + .10 * b, (.40, .37, .32)); kasar(m, .05 + .22 * t); m = ya(TROMOL); t = lembut(.05, .083, r); campur(m, .10 + .28 * a * t, (.13, .105, .075)); kasar(m, .12 * a); m = ya(BAJA) & putaran; campur(m, .12, DEBU); kasar(m, .15)
    m = ya(ALU, ALU2); kasar(m, .04 + .14 * a + .14 * bawah); campur(m, .20 * bawah * b, (.16, .12, .08)); m = ya(BAJA) & ~putaran; t = lembut(.55, .75, derau(V, .05, 5)) * (.35 + .65 * bawah); campur(m, .55 * t, (.20, .095, .045)); kasar(m, .08 + .3 * t); RM[m, 1] *= (1 - .5 * t)[m]; m = ya(SIRIP); campur(m, .12 * a, (.16, .11, .07))
    m = ya(KROM) & ~putaran; t = lembut(.66, .84, derau(V, .03, 7)) * (.3 + .7 * lembut(.70, .35, y)); kasar(m, .03 + .05 * b + .10 * bawah + .25 * t); campur(m, .04 + .07 * a + .12 * bawah * b + .30 * t, (.30, .22, .15))
    s = .158 - V[:, 2] + 1.6 * np.clip(.36 - y, 0, .12); s = s + (derau(V, .03, 6) - .5) * .05; w = np.array([[-.02, .24, .20, .16], [.05, .40, .29, .13], [.11, .58, .41, .15], [.17, .46, .27, .22], [.24, .30, .24, .38], [.33, .36, .42, .56], [.44, .62, .58, .46], [.60, .68, .64, .56], [.75, .70, .69, .67]]); m = ya(PIPA); C[m, :3] = np.column_stack([np.interp(s, w[:, 0], .5 * w[:, i] + .5 * PIPA[i - 1]) for i in (1, 2, 3)])[m]; kasar(m, .05 + .06 * b + .10 * bawah)
    m = ya(SENYAP); t = lembut(-.55, -.77, V[:, 2]); campur(m, .30 * t, (.34, .30, .24)); campur(m, .8 * lembut(-.7685, -.7735, V[:, 2]), (.10, .085, .070)); campur(m, .22 * a * lembut(.27, .23, y), (.30, .22, .15)); kasar(m, .04 + .12 * t + .08 * a); return L

def bangun(): roda(); rantai(); sayap(); depan(); tangki(); badan(); jok(); ekor(); rangka(); mesin(); knalpot()
def susun(aus_=True):  # all parts as one mesh
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); return lapuk(L) if aus_ else L
def simpan():
    L = susun(); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_win', [L], gambar(), size); print('p_win:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--miring' in sys.argv:
        A = []
        for p in out:
            if p['roda'] is None: V = p['V'][np.abs(p['V'][:, 0]) > .05]; A += [(float(np.arctan2(q[1], abs(q[0]))), p['name'], q.round(3).tolist()) for q in V[np.argsort(V[:, 1] / np.abs(V[:, 0]))[:1]]]
        for q in sorted(A)[:9]: print('  %.3f rad %s %s' % q)
    if '--potong' in sys.argv:
        for p in out:
            if p['name'] in ('pipa_knalpot', 'knalpot'): print('  ', p['name'], p['V'][::11].round(3).tolist()[:24])

if __name__ == '__main__': bangun(); simpan()

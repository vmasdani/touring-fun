# Paints the jackets of the menu that share the model shape `balap`: jalan-desa/assets/models/jk_<key>.jpg, 2048 x 2048.
#   python tools/jaket_cat.py [key ...] [--keluar <folder>]        (no key: all of KARYA)
# Needs numpy, scipy and Pillow; the same input gives the same files. Afterwards: tools/jaket_kaki.py (the walker's pictures).
# Nothing is drawn in the picture by hand. peta() finds for every pixel the point of the jacket it lies on (model jk_balap_vino.bin,
# an upright rider) and gives each point places on the clothing: on the body the height h and the way round s (0 = middle of the front
# or of the back), on a sleeve the way t from the wrist and the way round p (0 = outside). Panels, stripes and checks are written in those
# places, in metres, so they meet at the seams whatever the picture's layout is. The folds come from jk_biasa.jpg (one plain cloth).
import argparse, os, numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from jaket_kaki import jacket, DIR

S = 2048
LAPIS, KERAH = (1, 2, 26), (24, 27)  # islands of the picture: lining of body and sleeves; collar
# middle line of the left arm from the wrist to the shoulder (metres, the model's own axes: x to the rider's left, y up, z forward)
LENGAN = np.array([(0.246, 1.050, 0.215), (0.250, 1.038, 0.170), (0.262, 1.040, 0.110), (0.277, 1.070, 0.035), (0.291, 1.115, -0.040), (0.283, 1.175, -0.110), (0.243, 1.250, -0.155), (0.195, 1.310, -0.175), (0.140, 1.355, -0.190)])


def halus(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def isi(sd, w=0.0006): return halus(w, -w, sd)  # a filled shape from its signed distance (metres, negative inside)
def pita(v, a, b, w=0.0006): return isi(np.maximum(a - v, v - b), w)
def kotak(u, v, cu, cv, hu, hv, r=0.006): a, b = np.abs(u - cu) - hu + r, np.abs(v - cv) - hv + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
def campur(c, warna, m): return c + (np.asarray(warna, 'f4') / 255 - c) * m[..., None] if np.ndim(warna) == 1 else c + (warna - c) * m[..., None]
def derau(seed, sig, n=S): r = ndimage.gaussian_filter(np.random.RandomState(seed).randn(n, n).astype('f4'), sig, mode='wrap'); return r / r.std()


def peta():
    P, UV, I = jacket(); _, q = np.unique(np.round(UV, 5), axis=0, return_inverse=True); q = q.ravel(); J = q[I]; n = q.max() + 1
    pulau = connected_components(coo_matrix((np.ones(len(J) * 2), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), shape=(n, n)))[1][q]
    pos, isl = np.zeros((S, S, 3), 'f4'), np.full((S, S), -1, 'i2'); T = UV * S
    for t in I:
        a, b, c = T[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5); d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; w2 = 1 - w0 - w1; m = (w0 >= -1e-3) & (w1 >= -1e-3) & (w2 >= -1e-3)
        yy, xx = (Y[m] - 0.5).astype(int), (X[m] - 0.5).astype(int); pos[yy, xx] = np.stack([w0[m], w1[m], w2[m]], 1) @ P[t]; isl[yy, xx] = pulau[t[0]]
    ada = isl >= 0; jauh, k = ndimage.distance_transform_edt(~ada, return_indices=True); pos, isl = pos[k[0], k[1]], isl[k[0], k[1]]  # the gaps between the islands repeat their edge
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ax = np.abs(x); q = np.stack([ax, y, z], -1).reshape(-1, 3)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LENGAN, axis=0), axis=1))]; cs = CubicSpline(u, LENGAN); tt = np.linspace(0, u[-1], 400); C = cs(tt); D = cs(tt, 1); D /= np.linalg.norm(D, axis=1)[:, None]
    _, k = cKDTree(C).query(q); r = q - C[k]; t = tt[k] + (r * D[k]).sum(1); r -= D[k] * (r * D[k]).sum(1)[:, None]
    luar = np.array([0.75, -0.25, -0.6]); luar = luar - D[k] * (D[k] @ luar)[:, None]; luar /= np.linalg.norm(luar, axis=1)[:, None]; atas = np.cross(D[k], luar); fi = np.arctan2((r * atas).sum(1), (r * luar).sum(1))
    t, fi, jari = (v.reshape(S, S) for v in (t - 0.03, fi, np.linalg.norm(r, axis=1)))
    th = np.linspace(0, np.pi / 2, 200); el = np.c_[0.165 * np.sin(th), 0.125 * np.cos(th)]; al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(el, axis=0), axis=1))]; zc = -0.185 - 0.10 * (y - 1.1); dz = z - zc; s = np.interp(np.arctan2(ax / 0.165, np.abs(dz) / 0.125), th, al)
    lengan = ax > 0.188 - 0.045 * np.clip((y - 1.2) / 0.18, 0, 1); kerah = np.isin(isl, KERAH)
    return dict(pos=pos, x=x, y=y, z=z, ax=ax, isl=isl, ada=ada, jauh=jauh, t=t, p=fi * 0.055, fi=fi, jari=jari, s=s, depan=dz > 0, lengan=lengan & ~kerah, kerah=kerah, lapis=np.isin(isl, LAPIS), setengah=al[-1])


def gambar(k): return np.asarray(Image.open(DIR + 'jk_%s.jpg' % k).convert('RGB')).astype('f4') / 255


TAMBAL = ((0.196, 0.247, 0.405, 0.462), (0.711, 0.762, 0.430, 0.482), (0.508, 0.552, 0.452, 0.488), (0.898, 0.937, 0.606, 0.642))  # arrows on the sleeves and two dark flags on the belly of the source picture (x0, x1, y0, y1)
def tambal(a, lubang, r=14): w = (~lubang).astype('f4') + 1e-4; f = lambda q: ndimage.gaussian_filter(q * w, r) / ndimage.gaussian_filter(w, r); b = f(a) if a.ndim == 2 else np.stack([f(a[..., i]) for i in range(3)], -1); m = halus(0, 1, ndimage.gaussian_filter(lubang.astype('f4'), 1.5)); return a * (1 - m if a.ndim == 2 else (1 - m)[..., None]) + b * (m if a.ndim == 2 else m[..., None])
def bekas(daftar=TAMBAL): xx, yy = np.meshgrid(np.arange(S) / S, np.arange(S) / S); return np.logical_or.reduce([(xx > a) & (xx < b) & (yy > c) & (yy < d) for a, b, c, d in daftar])


def lipatan(g):  # folds and seams of the plain leather (`kulit`) as a factor round 1, without its zip teeth and the marks of TAMBAL; the different tones of its panels are evened out
    a = gambar('kulit').mean(-1); gigi = ndimage.binary_dilation((a > 0.33) & g['ada'], iterations=3); a = tambal(a, gigi | bekas() | ~g['ada']); a = ndimage.gaussian_filter(a, 1.2)
    w = g['ada'] + 1e-3; rata = ndimage.gaussian_filter(a * w, 26) / ndimage.gaussian_filter(w, 26); f = (a / rata) * (rata / np.median(a[g['ada']])) ** 0.3; return np.clip(f, 0.45, 1.45)


class Kain:  # one jacket being painted: c is the colour of the cloth before the folds are laid on
    def __init__(k, g, warna): k.g, k.c, k.f = g, np.broadcast_to(np.asarray(warna, 'f4') / 255, (S, S, 3)).copy(), np.ones((S, S), 'f4'); k.badan = ~g['lengan'] & ~g['kerah']
    def cat(k, warna, m): k.c = campur(k.c, warna, np.asarray(m, 'f4')); return k
    def gelap(k, f, m): k.f *= 1 + (f - 1) * np.asarray(m, 'f4'); return k
    def garis(k, warna, sd, m=1, tebal=0.0011): return k.cat(warna, pita(sd, -tebal, tebal) * m)
    def jahit(k, warna, sd, along, m=1, jarak=0.0045, tebal=0.0009, isi_=0.62): return k.cat(warna, pita(sd, -tebal, tebal) * halus(0, 0.12, isi_ / 2 - np.abs(along / jarak % 1 - 0.5)) * m)  # a row of stitches on the line sd = 0
    def timbul(k, sd, m=1, lebar=0.004, kuat=0.45): return k.gelap(1 - kuat, halus(lebar, 0, sd) * (sd > 0) * m).gelap(1.14, halus(-0.003, -0.0005, sd) * (sd <= 0) * m)  # the edge of something sewn on: a shadow outside, light on the rim
    def jadi(k, lipat, kuat=1): return np.clip(k.c * k.f[..., None] * (1 + (lipat[..., None] - 1) * kuat), 0, 1)


UV = np.meshgrid(np.arange(S, dtype='f4'), np.arange(S, dtype='f4'))
def tenun(k, kuat=0.05, per=4): d = (UV[0] + UV[1]) % per / per; k.f *= 1 + kuat * np.sin(2 * np.pi * d)
def jala_(k, m, warna=(74, 77, 82), lubang=(9, 9, 11), per=9):  # a net: round holes in rows, every other row shifted
    r = np.floor(UV[1] / (per * 0.866)); u = (UV[0] + (r % 2) * per / 2) % per - per / 2; v = UV[1] % (per * 0.866) - per * 0.433; d = np.hypot(u, v); k.cat(warna, m); k.cat(lubang, m * halus(per * 0.38, per * 0.26, d))
def resleting(k, kain=(20, 20, 22), logam=(172, 174, 178), lebar=0.013):  # the strip down the front: tape and metal teeth
    g = k.g; k.cat(kain, isi(g['ax'] - lebar) * g['depan'] * k.badan * (g['y'] < 1.385)); k.cat(logam, pita(g['ax'], 0, 0.0042) * g['depan'] * k.badan * (g['y'] < 1.385) * halus(0.2, 0.34, np.abs(g['y'] / 0.0042 % 1 - 0.5)))
def tepi(k, warna, hem=0.022, manset=0.03):  # hem and cuffs
    g = k.g; k.cat(warna, k.badan * halus(0.0008, -0.0008, g['y'] - bawah(g) - hem)); k.cat(warna, g['lengan'] * halus(0.0008, -0.0008, g['t'] - manset)); k.gelap(0.6, k.badan * pita(g['y'] - bawah(g) - hem, 0, 0.0016)); k.gelap(0.6, g['lengan'] * pita(g['t'] - manset, 0, 0.0016))
def bawah(g): return 0.795 - 0.032 * halus(-0.05, -0.33, g['z'])  # the height of the lower edge: lower behind
def ketiak(g, lebar=1.25, arah=1.9): return isi((np.abs((g['fi'] - arah + np.pi) % (2 * np.pi) - np.pi) - lebar) * 0.055) * g['lengan']  # the underside of the sleeves
def putar(g): return np.where(g['depan'], g['s'], 2 * g['setengah'] - g['s'])  # the way round the body from the middle of the front, both sides alike


def adv(g, lipat):
    k = Kain(g, (122, 126, 130)); L, B, D = g['lengan'], k.badan, g['depan']; y, s, t, p = g['y'], g['s'], g['t'], g['p']; hitam, neon, abu = (34, 35, 38), (214, 236, 40), (196, 200, 204)
    sisi = B * isi(0.158 - s - 0.03 * halus(1.0, 1.25, y)); k.cat(hitam, sisi); k.cat(hitam, ketiak(g, 1.35, 2.3))  # sides of the body and the inner side of the sleeves
    yk = np.where(D, 1.265, 1.235) + 0.05 * halus(0.02, 0.16, s); k.cat(neon, B * isi(yk - y)); sl = 0.445 + 0.055 * halus(0.03, 0.10, np.abs(p)); k.cat(neon, L * isi(sl - t))  # shoulder yoke
    for d, m in ((y - yk, B), (t - sl, L)): k.cat(hitam, m * pita(d, -0.024, 0)); k.cat(abu, m * pita(d, -0.019, -0.006)); k.garis((20, 20, 22), d, m)
    for cu, lo, hi, m in ((0.085, 1.10, 1.215, D), (0.075, 1.00, 1.175, ~D)):  # vents: net below a zip
        sd = kotak(s, y, cu, (lo + hi) / 2, 0.021, (hi - lo) / 2, 0.008); q = B * m; k.timbul(sd, q); k.cat(hitam, isi(sd) * q); jala_(k, isi(sd + 0.004) * q, (96, 99, 104)); k.cat((26, 26, 28), pita(s - cu, -0.004, 0.004) * isi(sd + 0.003) * q); k.cat((176, 178, 182), pita(s - cu, -0.0013, 0.0013) * isi(sd + 0.006) * q)
    for cu, cv, hu, hv, m in ((0.088, 0.905, 0.050, 0.058, D), (0.088, 1.045, 0.040, 0.030, D)):  # pockets with flaps
        sd = kotak(s, y, cu, cv, hu, hv); k.timbul(sd, B * m); k.jahit((70, 73, 77), sd + 0.005, s + y, B * m); f = kotak(s, y, cu, cv + hv - 0.012, hu + 0.003, 0.018); k.timbul(f, B * m, 0.006, 0.55); k.cat(hitam, isi(f) * B * m); k.jahit((120, 123, 128), f + 0.004, s + y, B * m); k.cat(abu, isi(kotak(s, y, cu, cv + hv - 0.022, hu * 0.55, 0.0022, 0.001)) * B * m)
    for cu, hu, hv in ((0.275, 0.042, 0.062), ): sd = kotak(p, t, 0, cu, hu, hv, 0.03); k.timbul(sd, L); k.cat(hitam, isi(sd) * L); k.jahit((110, 113, 118), sd + 0.006, p + t, L); [k.gelap(1.7, pita(t - cu - d, -0.004, 0.004) * isi(sd + 0.014) * L) for d in (-0.036, -0.018, 0, 0.018, 0.036)]
    k.cat(abu, L * pita(t, 0.125, 0.139)); k.cat(hitam, L * (pita(t, 0.119, 0.125) + pita(t, 0.139, 0.145))); k.cat(hitam, g['kerah']); tepi(k, hitam); resleting(k, hitam); tenun(k, 0.06); return k.jadi(lipat)


def bilah(s, y, a, b, w, bow=0.022, pangkat=0.75):  # a blade as on `balap`: a bow from a (at the armhole) down to b, w wide at the top and a point at its lower end; signed distance
    (u0, v0), (u1, v1) = a, b; n = np.hypot(u1 - u0, v1 - v0); q = ((s - u0) * (u1 - u0) + (y - v0) * (v1 - v0)) / n ** 2; d = ((s - u0) * (v1 - v0) - (y - v0) * (u1 - u0)) / n + bow * 4 * q * (1 - q); return np.maximum(np.maximum(np.abs(d) - w * np.clip(1 - q, 0, 1) ** pangkat, (q - 1) * n), -q * n - 0.02)
def jala(g, lipat):  # the net lies in blades like the white ones of `balap`, not in boxes (the user's wish, 2027-01-01): two on the chest, two on the back, a point down each forearm and a chevron round each upper arm
    k = Kain(g, (42, 43, 47)); L, B, D = g['lengan'], k.badan, g['depan']; y, s, t, p = g['y'], g['s'], g['t'], g['p']; pipa = (150, 153, 158)
    dada = bilah(s, y, (0.150, 1.235), (0.060, 0.930), 0.052, 0.020, 0.6); pung = bilah(s, y, (0.150, 1.270), (0.040, 0.930), 0.062, 0.024, 0.6)
    atas = np.maximum(np.maximum(0.350 - t - 0.45 * np.abs(p), t + 0.45 * np.abs(p) - 0.470), np.abs(p) - 0.125); bwh = np.maximum(np.maximum(np.abs(p) - 0.118 * np.clip((t - 0.045) / 0.16, 0, 1) ** 0.7, t - 0.205), 0.045 - t)
    sisi = np.maximum(np.maximum(0.175 - s, y - 1.20), 0.86 - y)
    for sd, m in ((dada, B * D), (pung, B * ~D), (sisi, B), (atas, L), (bwh, L)): jala_(k, isi(sd) * m, (104, 107, 113)); k.timbul(-sd, m, 0.005, 0.4)
    for sd, m in ((dada, B * D), (pung, B * ~D), (atas, L * (np.abs(p) < 0.12)), (bwh, L * (np.abs(p) < 0.113))): k.garis(pipa, sd, m, 0.0012)
    for cu, hu, hv in ((0.27, 0.042, 0.058), (0.535, 0.045, 0.048)): sd = kotak(p, t, 0, cu, hu, hv, 0.032); k.timbul(sd, L, 0.005, 0.6); k.cat((54, 55, 60), isi(sd) * L); k.garis((92, 94, 99), sd + 0.007, L); [k.gelap(0.55, pita(t - cu - d, -0.0015, 0.0015) * isi(sd + 0.014) * L) for d in (-0.03, -0.015, 0, 0.015, 0.03)]
    k.cat((28, 28, 31), g['kerah']); tepi(k, (28, 28, 31)); resleting(k, (28, 28, 31)); return k.jadi(lipat, 0.9)

def terang(g, lipat):
    k = Kain(g, (212, 236, 30)); L, B, D = g['lengan'], k.badan, g['depan']; y, s, t, p = g['y'], g['s'], g['t'], g['p']; hitam, perak, tp = (36, 37, 40), (200, 204, 208), (120, 124, 128)
    h = 1.045 + 0.05 * halus(0.05, 0.22, s); k.cat(hitam, B * isi(y - h)); k.cat(hitam, ketiak(g)); k.garis((20, 20, 22), y - h, B)
    def reflek(v, a, b, m): k.cat((90, 94, 60), m * pita(v, a - 0.004, b + 0.004)); k.cat(perak, m * pita(v, a, b)); k.gelap(0.93, m * pita(v, a, b) * (((UV[0] + UV[1]) % 14 < 2) | ((UV[0] - UV[1]) % 14 < 2))); k.garis(tp, v - a, m, 0.0007); k.garis(tp, v - b, m, 0.0007)
    reflek(g['ax'], 0.098, 0.128, B * (y > 1.145)); reflek(y, 1.112, 1.150, B); reflek(y, 0.90, 0.938, B); reflek(t, 0.385, 0.423, L); reflek(t, 0.120, 0.155, L)
    for cu, hu, hv in ((0.27, 0.040, 0.055), ): sd = kotak(p, t, 0, cu, hu, hv, 0.03); k.timbul(sd, L); k.cat(hitam, isi(sd) * L); k.jahit((110, 113, 118), sd + 0.006, p + t, L)
    k.cat(hitam, g['kerah']); tepi(k, hitam); resleting(k, hitam); tenun(k, 0.05); return k.jadi(lipat, 0.9)


def denim(g, lipat):
    k = Kain(g, (77, 91, 111)); L, B, D = g['lengan'], k.badan, g['depan']; y, s, t, p = g['y'], g['s'], g['t'], g['p']; benang, tua = (232, 128, 40), (56, 67, 84)
    n = derau(3, 60) * 0.05 + derau(4, 1.0) * 0.035; serat = ndimage.gaussian_filter1d(np.random.RandomState(5).randn(S, S).astype('f4'), 9, axis=0, mode='wrap') * 0.22 + ndimage.gaussian_filter1d(np.random.RandomState(6).randn(S, S).astype('f4'), 9, axis=1, mode='wrap') * 0.14; k.f *= 1 + np.clip(n + serat, -0.3, 0.3)
    k.cat((112, 130, 156), 0.45 * L * np.exp(-(p / 0.05) ** 2 - ((t - 0.27) / 0.09) ** 2)); k.cat((104, 124, 152), 0.3 * B * np.exp(-((s - 0.08) / 0.06) ** 2 - ((y - 1.0) / 0.12) ** 2)); k.cat(tua, g['kerah'] * 0.8)
    def dua(sd, al, m): k.gelap(0.62, pita(sd, -0.001, 0.001) * m); k.gelap(1.12, pita(sd, 0.001, 0.007) * m); k.jahit(benang, sd - 0.003, al, m, 0.005, 0.0012, 0.72); k.jahit(benang, sd - 0.0075, al, m, 0.005, 0.0012, 0.72)  # a seam with two rows of stitches
    yk = np.where(D, 1.245, 1.235 - 0.25 * np.maximum(0, 0.10 - g['ax'])); dua(y - yk, s, B * ((s > 0.022) | ~D)); dua(np.abs(p) - 0.058, t, L); dua(0.158 - s + 0.25 * (1.2 - y) * (y < 1.2) * D * 0.3, y, B * (y < yk)); dua(s - 0.060 - 0.10 * (y - 0.82), y, B * ~D * (y < yk))
    dua(0.030 - g['ax'], y, B * D); dua(t - 0.052, p, L); k.gelap(0.9, L * isi(t - 0.052)); dua(y - bawah(g) - 0.042, s, B); k.gelap(0.9, B * isi(y - bawah(g) - 0.042))
    sd = kotak(s, y, 0.098, 1.165, 0.041, 0.056); k.timbul(sd, B * D); k.jahit(benang, sd + 0.004, s + y, B * D); f = np.maximum(kotak(s, y, 0.098, 1.215, 0.044, 0.034, 0.003), 1.198 - y + np.abs(s - 0.098) * 0.35); k.cat((83, 98, 119), isi(f) * B * D); k.timbul(f, B * D, 0.006, 0.55); k.jahit(benang, f + 0.004, s + y, B * D)
    for cu, hu, hv in ((0.27, 0.044, 0.062), (0.53, 0.046, 0.048)): sd = kotak(p, t, 0, cu, hu, hv, 0.032); k.gelap(0.72, pita(sd, -0.004, 0.006, 0.006) * L); k.gelap(1.10, pita(sd, -0.016, -0.006, 0.005) * L)  # the armour shows through
    def kancing(d, m): k.gelap(0.55, isi(d - 0.0092, 0.002) * m); k.cat((178, 150, 104), isi(d - 0.0075) * m); k.cat((226, 206, 164), isi(np.abs(d - 0.0045) - 0.0011) * m); k.cat((120, 96, 62), isi(d - 0.0018) * m)
    for yb in (0.815, 0.90, 0.985, 1.07, 1.155, 1.24, 1.325): kancing(np.hypot(g['x'] - 0.014, y - yb), B * D)
    kancing(np.hypot(s - 0.098, y - 1.209), B * D); kancing(np.hypot(p - 0.045, t - 0.026), L); k.gelap(0.5, pita(g['x'], -0.0016, 0.0) * B * D); return k.jadi(lipat)


def flanel(g, lipat):
    L, B, D = g['lengan'], ~g['lengan'] & ~g['kerah'], g['depan']; merah, hitam = np.array((164, 27, 30)), np.array((30, 24, 25)); n = 24; q = 2 * g['setengah'] * 2 / n; w = 0.0005
    def kotak2(u, v): a = halus(-w, w, np.abs((u / q) % 2 - 1) * q - q / 2); b = halus(-w, w, np.abs((v / q) % 2 - 1) * q - q / 2); return a, b
    a, b = kotak2(putar(g) + q, g['y'] - 0.01); a2, b2 = kotak2(g['fi'] / np.pi * 5 * q, g['t'] - 0.005); saku = kotak(g['s'], g['y'], 0.092, 1.155, 0.040, 0.052); dl = (saku < 0) & D & B; a3, b3 = kotak2(putar(g) + q / 2, g['y'] + 0.008)
    a = np.where(L, a2, np.where(dl, a3, a)); b = np.where(L, b2, np.where(dl, b3, b)); ulir = ((UV[0] + UV[1]) % 6 < 3).astype('f4'); ulir = ndimage.gaussian_filter(ulir, 0.7); m = a * b + (a * (1 - b) + b * (1 - a)) * (0.30 + 0.40 * ulir)
    k = Kain(g, merah); k.c = (merah + (hitam - merah) * m[..., None]).astype('f4') / 255; k.f *= 1 + np.clip(derau(7, 1.2) * 0.05 + 0.07 * (ulir - 0.5), -0.2, 0.2); tua = (34, 28, 30); y, s, t, p = g['y'], g['s'], g['t'], g['p']
    k.timbul(saku, B * D); f = np.maximum(kotak(s, y, 0.092, 1.195, 0.043, 0.030, 0.003), 1.180 - y + np.abs(s - 0.092) * 0.3); k.cat(tua, isi(f) * B * D); k.timbul(f, B * D, 0.006, 0.55); k.jahit((96, 84, 86), f + 0.004, s + y, B * D)
    k.cat(tua, g['kerah']); k.cat(tua, L * isi(t - 0.055)); k.gelap(0.5, L * pita(t, 0.055, 0.058)); k.jahit((96, 84, 86), t - 0.050, p, L); k.cat(tua, pita(g['ax'], -1, 0.017) * B * D); k.gelap(0.55, pita(g['ax'], 0.017, 0.020) * B * D); k.jahit((96, 84, 86), g['ax'] - 0.0135, y, B * D); k.cat(tua, B * isi(y - bawah(g) - 0.018)); k.gelap(0.55, B * pita(y - bawah(g), 0.018, 0.021))
    def kancing(d, mm): k.gelap(0.4, isi(d - 0.0078, 0.002) * mm); k.cat((206, 200, 190), isi(d - 0.0062) * mm); k.cat((120, 112, 104), isi(np.abs(d - 0.0045) - 0.0006) * mm); k.cat((60, 54, 52), isi(d - 0.0013) * mm)
    for yb in (0.83, 0.915, 1.0, 1.085, 1.17, 1.255, 1.335): kancing(np.hypot(g['x'], y - yb), B * D)
    kancing(np.hypot(s - 0.092, y - 1.189), B * D); kancing(np.hypot(p - 0.045, t - 0.027), L); return k.jadi(lipat, 0.9)


def kanvas(g, lipat):
    k = Kain(g, (98, 92, 54)); L, B, D = g['lengan'], k.badan, g['depan']; y, s, t, p = g['y'], g['s'], g['t'], g['p']; benang, tua = (146, 138, 92), (70, 66, 38); lilin = derau(11, 46) * 0.055 + derau(12, 14) * 0.03; k.f *= 1 + np.clip(lilin + derau(13, 0.9) * 0.02, -0.22, 0.26)
    k.cat((122, 120, 78), 0.35 * L * np.exp(-(p / 0.045) ** 2 - ((t - 0.27) / 0.08) ** 2)); yk = np.where(D, 1.285, 1.245); k.gelap(0.6, B * pita(y, yk - 0.001, yk + 0.001)); k.jahit(benang, y - yk - 0.005, s, B); k.gelap(0.6, L * pita(np.abs(p), 0.060, 0.062)); k.jahit(benang, np.abs(p) - 0.056, t, L)
    for cu, cv, hu, hv, sudut in ((0.096, 1.165, 0.042, 0.052, 0.25), (0.100, 0.915, 0.054, 0.066, 0.0)):  # four pockets with flaps, a pleat in the upper ones
        m = B * D; sd = kotak(s, y, cu, cv, hu, hv, 0.01); k.timbul(sd, m, 0.005, 0.5); k.jahit(benang, sd + 0.004, s + y, m); k.jahit(benang, sd + 0.008, s + y, m)
        if sudut: k.gelap(0.65, pita(np.abs(s - cu), 0.0085, 0.0105) * isi(sd + 0.002) * m)
        f = np.maximum(kotak(s, y, cu, cv + hv - 0.006, hu + 0.004, 0.026, 0.005), cv + hv - 0.026 - y + np.abs(s - cu) * sudut); k.cat((106, 100, 60), isi(f) * m); k.timbul(f, m, 0.007, 0.6); k.jahit(benang, f + 0.004, s + y, m); d = np.hypot(s - cu, y - (cv + hv - 0.016)); k.gelap(0.55, isi(d - 0.0085, 0.002) * m); k.cat((128, 112, 74), isi(d - 0.0066) * m); k.cat((190, 174, 128), isi(np.hypot(s - cu + 0.0015, y - (cv + hv - 0.0145)) - 0.0025, 0.0015) * m)
    for cu, hu, hv in ((0.27, 0.044, 0.070), (0.54, 0.05, 0.045)): sd = kotak(p, t, 0, cu, hu, hv, 0.02); k.timbul(sd, L, 0.004, 0.45); k.cat(tua, isi(sd) * L * 0.55); k.jahit(benang, sd + 0.004, p + t, L); k.jahit(benang, sd + 0.008, p + t, L)
    k.cat(tua, B * ~D * pita(y, 0.935, 0.975) * 0.7); [k.gelap(0.6, B * ~D * pita(y - h, -0.0012, 0.0012)) for h in (0.935, 0.975)]
    k.cat((90, 64, 42), g['kerah']); k.f *= np.where(g['kerah'], 1 + 0.22 * np.sin(2 * np.pi * UV[0] / 8), 1); m = L * isi(t - 0.035); k.cat((90, 64, 42), m); k.f *= np.where(L & (t < 0.035), 1 + 0.2 * np.sin(2 * np.pi * p / 0.005), 1); k.gelap(0.55, L * pita(t, 0.035, 0.038)); k.cat(tua, B * isi(y - bawah(g) - 0.02)); k.gelap(0.6, B * pita(y - bawah(g), 0.020, 0.022))
    k.timbul(np.abs(g['x']) - 0.024, B * D * (y < 1.385), 0.005, 0.5); k.jahit(benang, np.abs(g['x']) - 0.020, y, B * D); resleting(k, (52, 50, 34), (186, 160, 104), 0.008); return k.jadi(lipat, 1.15)


def merah_jambu(g, lipat):  # `pelindung` with its light panels, its red and its white turned into pinks; panels and the white stripe are told apart by their mean tone
    c = gambar('pelindung'); hi, lo = c.max(-1), c.min(-1); merah = halus(0.35, 0.60, (hi - lo) / (hi + 1e-3)) * halus(0.25, 0.42, hi); terang_ = halus(0.36, 0.46, hi) * (1 - merah); lab, n = ndimage.label(ndimage.gaussian_filter(terang_, 0.6) > 0.5); nada = ndimage.median(hi, lab, np.arange(n + 1)); besar = np.bincount(lab.ravel())
    putih = (nada > 0.84)[lab] & (lab > 0) & (besar[lab] > 300); putih = np.clip(ndimage.gaussian_filter(putih.astype('f4'), 0.8), 0, 1); f = (1 + 0.5 * (lipat - 1)) * (1 + 0.35 * (np.clip(hi / 0.68, 0.6, 1.3) - 1)); c = tambal(c, bekas(TAMBAL[2:]))
    for w, m, kk in (((230, 92, 132), terang_ * (1 - putih), f), ((250, 214, 230), terang_ * putih, 0.5 + 0.5 * f), ((158, 24, 84), merah, f)): c = campur(c, np.stack([kk * v / 255 for v in w], -1), m)
    return np.clip(c, 0, 1)


def balap_(warna):
    def buat(g, lipat):  # the leather of `balap` in a colour; white blades and bands where that one has them, sides, undersides, collar and elbows are black
        hitam = (30, 31, 34); L, B, D = g['lengan'], ~g['lengan'] & ~g['kerah'], g['depan']; y, s, t, p = g['y'], g['s'], g['t'], g['p']; k = Kain(g, warna)
        sisi = 0.150 + 0.035 * halus(0.95, 1.20, y); k.cat(hitam, B * isi(sisi - s) * (y < 1.30)); k.garis((90, 92, 96), s - sisi, B * (y < 1.30), 0.0008); k.cat(hitam, ketiak(g, 1.2, 2.2)); k.cat(hitam, B * ~D * isi(y - 0.90 - 0.06 * halus(0.10, 0, s)))
        for (u0, v0), (u1, v1), w, m in (((0.160, 1.215), (0.082, 0.955), 0.036, D), ((0.158, 1.255), (0.052, 0.975), 0.040, ~D)):  # the white blades: a bow from the armhole down, thin at its lower end
            n = np.hypot(u1 - u0, v1 - v0); a = ((s - u0) * (u1 - u0) + (y - v0) * (v1 - v0)) / n ** 2; d = ((s - u0) * (v1 - v0) - (y - v0) * (u1 - u0)) / n + 0.022 * 4 * a * (1 - a); h = w * np.clip(1 - a, 0, 1) ** 0.75; sd = np.maximum(np.maximum(np.abs(d) - h, (a - 1) * n), -a * n - 0.02); m = m * B; k.cat(hitam, isi(sd - 0.005) * m); k.cat((160, 162, 166), isi(np.maximum(sd, d - h + 0.009)) * m); k.cat((236, 237, 239), isi(np.maximum(sd, d - h * 0.45)) * m)
        m = L * halus(0.130, 0.128, np.abs(p)); [k.cat(c, m * pita(t, a, b)) for a, b, c in ((0.452, 0.457, hitam), (0.457, 0.492, (236, 237, 239)), (0.492, 0.506, (160, 162, 166)), (0.506, 0.511, hitam))]  # the band on the upper arm
        sd = kotak(p, t, 0, 0.27, 0.040, 0.058, 0.03); k.timbul(sd, L); k.cat(hitam, isi(sd) * L); [k.gelap(1.8, pita(t - 0.27 - d, -0.003, 0.003) * isi(sd + 0.012) * L) for d in (-0.030, -0.015, 0, 0.015, 0.030)]; k.cat(hitam, g['kerah']); tepi(k, hitam, 0.02, 0.022); resleting(k, (24, 24, 26)); return k.jadi(lipat)
    return buat


def garis(g, lipat):  # dark brown leather with three tan stripes round each upper arm and a tan band at the hem that rises to the zip; nothing across chest or back (the user's wish, 2027-01-01)
    c = tambal(gambar('kulit'), bekas()); L, B, D = g['lengan'], ~g['lengan'] & ~g['kerah'], g['depan']; l = c.mean(-1); f = np.clip(l / 0.135, 0.45, 1.7); logam = halus(0.26, 0.40, l); tan = (186, 118, 84)
    c = campur(np.asarray((66, 53, 46), 'f4') / 255 * f[..., None], c, logam)  # the black leather turned brown by its own light and dark; zip teeth and studs stay metal
    t = g['t']; m = sum(pita(t, a, a + 0.021) for a in (0.392, 0.425, 0.458)) * L; tp = sum(pita(t - a, -0.0011, 0.0011) for a in (0.392, 0.413, 0.425, 0.446, 0.458, 0.479)) * L
    h = np.where(D, 0.024 + 0.062 * np.clip(1 - g['s'] / 0.20, 0, 1), 0.024); sd = g['y'] - bawah(g) - h; zip_ = isi(g['ax'] - 0.012) * D * B; pb = isi(sd) * B * (1 - zip_); m = np.clip(m + pb, 0, 1); tp = tp + pita(sd, -0.0011, 0.0011) * B * (1 - zip_)
    return np.clip(campur(c, np.stack([(0.30 + 0.70 * np.clip(f, 0.5, 1.25)) * v / 255 for v in tan], -1), m * (1 - logam)) * (1 - 0.45 * np.clip(tp, 0, 1))[..., None], 0, 1)


KARYA = dict(pink=merah_jambu, adv=adv, jala=jala, terang=terang, denim=denim, flanel=flanel, kanvas=kanvas, balapm=balap_((178, 24, 24)), balapb=balap_((28, 74, 176)), balapp=balap_((228, 86, 130)), garis=garis)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('key', nargs='*'); ap.add_argument('--keluar', default=DIR); a = ap.parse_args(); g = peta(); lipat = lipatan(g)
    for n in a.key or KARYA:
        c = KARYA[n](g, lipat); luar = halus(6, 14, g['jauh'])[..., None]; rata = c[g['ada']].mean(0); c = c * (1 - luar) + rata * luar  # one colour far from the islands
        f = os.path.join(a.keluar, 'jk_%s.jpg' % n); im = Image.fromarray((c * 255 + 0.5).astype('u1'))
        for q in (90, 87, 84, 81, 78, 75, 72, 68, 64, 60):
            im.save(f, quality=q, optimize=True, subsampling='4:2:0')
            if os.path.getsize(f) < 480000: break
        print('%s quality %d, %d kB' % (f, q, os.path.getsize(f) // 1000))


if __name__ == '__main__':
    main()

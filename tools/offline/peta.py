"""Draws the map of one region from the data of jalan.mjs: relief, fields, road (red in villages), places, landmarks, side roads.

    node --import ./tools/offline/hook.mjs tools/offline/jalan.mjs bali
    python tools/offline/peta.py bali            -> .work/offline/bali/peta.png  (north is up, east is right)

Numbers along the road are sample number : height. Needs numpy and Pillow.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
D = os.path.join('.work', 'offline', sys.argv[1]); d = json.load(open(os.path.join(D, 'road.json'))); N, G = d['N'], d['G']; S = 1600; O = (N - 1) * G / 2
L = lambda n: np.fromfile(os.path.join(D, n + '.f32'), dtype='<f4').reshape(N, N)[::-1, ::-1]  # row 0 = north, column 0 = west
has = lambda n: os.path.exists(os.path.join(D, n + '.f32'))
h = L('ht'); gy, gx = np.gradient(h, G); shade = np.clip(1 + (gx - gy) * 0.7, 0.4, 1.6); t = np.clip(h / 220, 0, 1)[..., None]; c = np.array([90, 130, 75]) * (1 - t) + np.array([140, 130, 110]) * t
for n, col in [('hutan', [25, 75, 30]), ('rice', [160, 190, 90]), ('tea', [70, 120, 60]), ('farm', [120, 150, 70]), ('sabana', [215, 190, 90]), ('ash', [120, 108, 92]), ('wall', [120, 100, 90])]:
    if has(n): m = np.clip(L(n), 0, 1)[..., None] * 0.75; c = c * (1 - m) + np.array(col) * m
c = c * shade[..., None]; c[(h < 3) & (h >= 0)] = [225, 210, 160]; c[h < 0] = [60, 110, 140]
im = Image.fromarray(np.clip(c, 0, 255).astype('uint8')).resize((S, S)); g = ImageDraw.Draw(im); P = lambda e, n: ((e + O) / (2 * O) * S, (O - n) / (2 * O) * S); k = S / (2 * O)
for e, n, r, *_ in d['towns']: x, y = P(e, n); g.ellipse([x - r * k, y - r * k, x + r * k, y + r * k], outline=(255, 160, 120))
R = d['R']
for i, a in enumerate(R): b = R[(i + 1) % len(R)]; g.line([P(a[0], a[1]), P(b[0], b[1])], fill=(200, 40, 40) if a[4] else (20, 20, 20), width=5)
for i in range(0, len(R), 250): g.text(P(R[i][0], R[i][1]), f'{i}:{R[i][2]:.0f}', fill=(0, 0, 120))
for s in d['spurs']: a, u = s['a'], s['u']; g.line([P(*a), P(a[0] + u[0] * 130, a[1] + u[1] * 130)], fill=(255, 0, 255), width=5); g.text(P(a[0] + u[0] * 60, a[1] + u[1] * 60), s['to'] + (' ' + s['port'] if s['port'] else ''), fill=(255, 255, 255))
for q in d['spots']: x, y = P(q[1], q[2]); r = max(q[3], 3) * k; g.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 0)); g.text((x, y), str(q[0]), fill=(255, 255, 0))
for q in d['places']: x, y = P(q[1], q[2]); r = max(3, q[3]) * k + 2; g.ellipse([x - r, y - r, x + r, y + r], fill=(255, 80, 0)); g.text((x + 8, y - 12), f'{q[0]} {q[4]:.0f}', fill=(255, 255, 255))
out = os.path.join(D, 'peta.png'); im.save(out); print('saved', os.path.abspath(out))

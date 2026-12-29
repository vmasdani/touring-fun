# Makes the game's icons from the motorcycle of Noto Emoji (https://github.com/googlefonts/noto-emoji, 2D/svg/emoji_u1f3cd.svg and 2D/png/512/emoji_u1f3cd.png):
#   python -P tools/ikon.py <folder with the two downloaded files> jalan-desa/assets
# ikon.svg is the picture with the bike moved to the middle, ikon.png a 180 px one on the game's dark green for phones.
import sys, re
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
s = open(src + '/emoji_u1f3cd.svg', encoding='utf-8').read()
assert s.count('viewBox="0 0 128 128"') == 1
s = s.replace('viewBox="0 0 128 128"', 'viewBox="0 22 128 128"')
s = re.sub(r'<\?xml[^>]*\?>\s*', '', s); s = re.sub(r'<!--.*?-->\s*', '', s, flags=re.S)
s = s.replace('<svg ', '<!-- Motorcycle from Noto Emoji (Google), see CREDITS.md; moved to the middle of the square -->\n<svg ', 1)
open(out + '/ikon.svg', 'w', encoding='utf-8', newline='\n').write(s)
im = Image.open(src + '/emoji_u1f3cd.png').convert('RGBA')
box = im.getbbox(); bike = im.crop(box); print('bike box', box)
S = 180; pad = 16; k = (S - 2 * pad) / max(bike.size); bike = bike.resize((round(bike.width * k), round(bike.height * k)), Image.LANCZOS)
bg = Image.new('RGBA', (S, S), (15, 93, 59, 255)); bg.alpha_composite(bike, ((S - bike.width) // 2, (S - bike.height) // 2))
bg.convert('RGB').save(out + '/ikon.png', optimize=True)
# app icons of the manifest: 192 and 512 px on a rounded green square, and a 512 px one that fills the square with the bike inside the safe circle (maskable)
from PIL import ImageDraw
def kotak(S, lebar, bulat):
    k = lebar / bike_asli.width; b = bike_asli.resize((round(bike_asli.width * k), round(bike_asli.height * k)), Image.LANCZOS)
    bg = Image.new('RGBA', (S * 4, S * 4), (0, 0, 0, 0)); ImageDraw.Draw(bg).rounded_rectangle([0, 0, S * 4 - 1, S * 4 - 1], radius=bulat * 4, fill=(15, 93, 59, 255)); bg = bg.resize((S, S), Image.LANCZOS)
    bg.alpha_composite(b, ((S - b.width) // 2, (S - b.height) // 2)); return bg
bike_asli = im.crop(box)
kotak(512, 400, 96).save(out + '/ikon-512.png', optimize=True); kotak(192, 150, 36).save(out + '/ikon-192.png', optimize=True); kotak(512, 330, 0).convert('RGB').save(out + '/ikon-topeng.png', optimize=True)

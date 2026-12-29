"""Cover for the Kili Poyi lineup reel (6 Dec): three series stacked, English text (cover style, 3 Dec).
Text stays inside the 3:4 grid crop (y 240-1680). Usage: python3 lineup_cover.py -> schedule/covers/KP_lineup_cover.jpg"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

R = '/home/user/Countdown-'
OUT = f'{R}/schedule/covers/KP_lineup_cover.jpg'
W, H, SH = 1080, 1920, 640
# (image, focus y, series, date line, accent)
STRIPS = [
    (f'{R}/love-story/anime_test/manjusha_sunrise.jpg', .55, 'ONE REPLY', 'Song Dec 8 · Episode 1 Dec 9', (245, 160, 180)),
    (f'{R}/specials/art/heist_cover_art.jpg', .5, 'POROTTA HEIST', 'Dec 20 · A true story', (250, 170, 60)),
    (f'{R}/schedule/covers/src_cd2_tower.jpg', .62, 'COUNTDOWN 2', 'Dec 31 · Forty bells', (230, 80, 70)),
]


def strip(path, fy):
    im = cv2.imread(path); h, w = im.shape[:2]; s = max(W / w, SH / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    y0 = int(np.clip(fy * im.shape[0] - SH / 2, 0, im.shape[0] - SH)); x0 = (im.shape[1] - W) // 2
    return Image.fromarray(cv2.cvtColor(im[y0:y0 + SH, x0:x0 + W], cv2.COLOR_BGR2RGB)).convert('RGBA')


def shadow_text(base, items, blur=7):
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, t, f, c in items: sd.text((xy[0] + 3, xy[1] + 4), t, font=f, fill=(0, 0, 0, 230), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')


base = Image.new('RGBA', (W, H), (10, 10, 14, 255))
for i, (p, fy, *_rest) in enumerate(STRIPS):
    base.alpha_composite(strip(p, fy), (0, i * SH))
# darken bottom of each strip for its label, top for the header
g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)[:, None] % SH
g[..., 3] = (np.clip((ys - 300) / 220, 0, 1) * 215).astype(np.uint8)
top = np.clip((560 - np.arange(H)[:, None]) / 560, 0, 1) * 170
g[..., 3] = np.maximum(g[..., 3], top.astype(np.uint8))
base.alpha_composite(Image.fromarray(g, 'RGBA'))
d = ImageDraw.Draw(base)
for y in (SH, 2 * SH): d.rectangle([0, y - 3, W, y + 3], fill=(246, 236, 220, 255))
# header pill + title
bf = E.font('Bold', 38); badge = '3 NEW STORIES'; bw = d.textlength(badge, font=bf) + 70
d.rounded_rectangle([(W - bw) / 2, 255, (W + bw) / 2, 323], 34, fill=(200, 60, 90, 235))
d.text((W / 2, 289), badge, font=bf, fill=(255, 255, 255, 255), anchor='mm')
shadow_text(base, [((W / 2, 372), 'KILI POYI PRODUCTIONS', E.font('Bold', 54), (246, 236, 220))])
labels = []
for i, (_p, _f, name, date, col) in enumerate(STRIPS):
    y = (505, SH + 505, 2 * SH + 300)[i]     # last one kept inside the grid crop (y <= 1680)
    labels += [((W / 2, y), name, E.font('Bold', 88), (246, 236, 220)), ((W / 2, y + 70), date, E.font('SemiBold', 42), col)]
shadow_text(base, labels)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
base.convert('RGB').save(OUT, quality=93); print(OUT)

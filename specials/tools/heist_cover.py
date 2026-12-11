"""POROTTA HEIST cover (1080x1920 + 4:5 feed copy). Title text in the centre 1080x1440 band so the profile grid still shows it.
Usage: python3 heist_cover.py ART.jpg [OUT_BASENAME]
"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools'); sys.path.insert(0, '/home/user/Countdown-/next-series/tools')
import ep01 as E
from again_ep01 import mixed_len, mixed_text

W, H = 1080, 1920
OUT = '/home/user/Countdown-/specials/cover'
CREAM, ORANGE, RED, YEL = (252, 244, 228), (255, 150, 40), (226, 44, 52), (255, 214, 90)


def shadow_text(base, items, blur=9):
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, t, f, c in items: sd.text((xy[0] + 5, xy[1] + 7), t, font=f, fill=(0, 0, 0, 235), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    return d


def make(art, name='POROTTA_HEIST_cover', en=False, part=None, tag=None):
    im = cv2.imread(art); h, w = im.shape[:2]; s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    base = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)[:, None]
    g[..., 3] = (np.clip((560 - ys) / 560, 0, 1) * 200 + np.clip((ys - 1260) / 480, 0, 1) * 230).astype(np.uint8)
    base.alpha_composite(Image.fromarray(g, 'RGBA'))
    d = ImageDraw.Draw(base)
    # top: badge + presenter
    bt = 'A TRUE HOSTEL STORY'; bf = E.font('Bold', 38); bw = d.textlength(bt, font=bf) + 70
    d.rounded_rectangle([(W - bw) / 2, 362, (W + bw) / 2, 428], 33, fill=RED + (240,))
    d.text((W / 2, 395), bt, font=bf, fill=(255, 255, 255, 255), anchor='mm')
    d = shadow_text(base, [((W / 2, 470), 'K I L I   P O Y I   P R O D U C T I O N S', E.font('SemiBold', 30), CREAM),
                           ((W / 2, 510), 'presents', E.font('Regular', 30), YEL)], 5)
    # REC dot, like a CCTV screen
    d.ellipse([70, 555, 100, 585], fill=RED + (255,)); d.text((112, 570), 'REC  CAM 53', font=E.font('Bold', 32), fill=(255, 255, 255, 230), anchor='lm')
    # title block at the bottom of the safe band
    d = shadow_text(base, [((W / 2, 1400), 'POROTTA', E.font('Bold', 160), CREAM),
                           ((W / 2, 1530), 'HEIST', E.font('Bold', 160), ORANGE),
                           ] + ([] if en else [((W / 2, 1620), 'പൊറോട്ട ഹീസ്റ്റ്', E.mlfont('Bold', 56), YEL)]))
    if part:
        pf = E.font('Bold', 46); pw = d.textlength(part, font=pf) + 80
        d.rounded_rectangle([(W - pw) / 2, 1600, (W + pw) / 2, 1676], 38, fill=YEL + (250,))
        d.text((W / 2, 1638), part, font=pf, fill=(30, 22, 14, 255), anchor='mm')
    tag = tag or ('53 CAMERAS.  1 POROTTA.  1 MISSION.' if en else '53 ക്യാമറകൾ. ഒരു പൊറോട്ട. ഒരു മിഷൻ.'); size = 44
    ty = 1730 if part else 1630 if en else 1680
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh); x = (W - mixed_len(d, tag, size)) / 2
    mixed_text(sd, x + 3, ty, tag, size, (0, 0, 0, 230)); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(base); mixed_text(d, x, ty - 3, tag, size, (240, 234, 222, 255))
    os.makedirs(OUT, exist_ok=True)
    rgb = base.convert('RGB'); p = f'{OUT}/{name}.jpg'; rgb.save(p, quality=93)
    rgb.crop((0, 350, W, 350 + 1350)).save(f'{OUT}/{name}_4x5.jpg', quality=93)
    print(p)


if __name__ == '__main__':
    en = '--en' in sys.argv; args = [a for a in sys.argv[1:] if a != '--en']
    make(args[0], *(args[1:2]), en=en, part=args[2] if len(args) > 2 else None, tag=args[3] if len(args) > 3 else None)

"""NOT ON CCTV cover (1080x1920 + 4:5 feed copy), all English.
Usage: python3 cctv_cover.py ART.jpg [OUT_BASENAME]
"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

W, H = 1080, 1920
OUT = '/home/user/Countdown-/specials/cover'
CREAM, RED, PURPLE, YEL = (240, 238, 232), (220, 36, 44), (176, 120, 255), (255, 214, 90)


def shadow_text(base, items, blur=9):
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, t, f, c in items: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 240), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    return d


def make(art, name='NOT_ON_CCTV_cover', first_look=False):
    im = cv2.imread(art); h, w = im.shape[:2]; s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    base = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)[:, None]
    g[..., 3] = (np.clip((600 - ys) / 600, 0, 1) * 210 + np.clip((ys - 1250) / 470, 0, 1) * 235).astype(np.uint8)
    base.alpha_composite(Image.fromarray(g, 'RGBA'))
    # faint CCTV scanlines
    sl = np.zeros((H, W, 4), np.uint8); sl[::4, :, 3] = 22; base.alpha_composite(Image.fromarray(sl, 'RGBA'))
    d = ImageDraw.Draw(base)
    bt = 'A TRUE HOSTEL HORROR'; bf = E.font('Bold', 38); bw = d.textlength(bt, font=bf) + 70
    d.rounded_rectangle([(W - bw) / 2, 362, (W + bw) / 2, 428], 33, fill=RED + (235,))
    d.text((W / 2, 395), bt, font=bf, fill=(255, 255, 255, 255), anchor='mm')
    d = shadow_text(base, [((W / 2, 470), 'K I L I   P O Y I   P R O D U C T I O N S', E.font('SemiBold', 30), CREAM),
                           ((W / 2, 510), 'presents', E.font('Regular', 30), YEL)], 5)
    d.ellipse([70, 555, 100, 585], fill=RED + (255,)); d.text((112, 570), 'REC   CAM 07   02:14:09', font=E.font('Bold', 32), fill=(255, 255, 255, 225), anchor='lm')
    d = shadow_text(base, [((W / 2, 1385), 'NOT ON', E.font('Bold', 150), CREAM),
                           ((W / 2, 1520), 'CCTV', E.font('Bold', 190), RED)])
    d = shadow_text(base, [((W / 2, 1630), 'He was there.  The camera says he was not.', E.font('Regular', 40), (232, 226, 216)),
                           ((W / 2, 1694), 'Story & Writing by Abin Abraham', E.font('SemiBold', 36), PURPLE),
                           ((W / 2, 1742), 'Sound & Animation: Claude  ·  vidIQ  ·  ElevenLabs', E.font('Regular', 28), (205, 200, 192))], 6)
    if first_look:
        fl = 'FIRST LOOK'; ff = E.font('Bold', 34); fw = d.textlength(fl, font=ff) + 60
        d.rounded_rectangle([(W - fw) / 2, 1800, (W + fw) / 2, 1856], 28, outline=CREAM + (255,), width=3)
        d.text((W / 2, 1828), fl, font=ff, fill=CREAM + (255,), anchor='mm')
    os.makedirs(OUT, exist_ok=True)
    rgb = base.convert('RGB'); p = f'{OUT}/{name}.jpg'; rgb.save(p, quality=93)
    rgb.crop((0, 410, W, 410 + 1350)).save(f'{OUT}/{name}_4x5.jpg', quality=93)
    print(p)


if __name__ == '__main__':
    fl = '--first-look' in sys.argv; a = [x for x in sys.argv[1:] if x != '--first-look']
    make(a[0], *(a[1:2]), first_look=fl)

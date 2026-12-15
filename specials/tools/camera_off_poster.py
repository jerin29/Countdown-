"""CAMERA OFF poster from an anime art plate (1080x1920 + 4:5).
Usage: python3 camera_off_poster.py ART.jpg OUT_BASENAME
"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

W, H = 1080, 1920
OUT = '/home/user/Countdown-/specials/cover'
CREAM, RED, PINK, AMBER = (240, 236, 230), (228, 48, 62), (255, 120, 170), (255, 176, 96)


def make(art, name):
    im = cv2.imread(art); h, w = im.shape[:2]; s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    base = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)[:, None]
    g[..., 3] = (np.clip((330 - ys) / 330, 0, 1) * 200 + np.clip((ys - 1280) / 420, 0, 1) * 240).astype(np.uint8)
    base.alpha_composite(Image.fromarray(g, 'RGBA'))
    items = [((W / 2, 120), 'KILI POYI PRODUCTIONS', E.font('SemiBold', 34), (230, 224, 218)),
             ((W / 2, 166), 'presents', E.font('Regular', 30), AMBER),
             ((W / 2, 1460), 'CAMERA', E.font('Bold', 175), CREAM),
             ((W / 2, 1610), 'OFF', E.font('Bold', 190), RED),
             ((W / 2, 1728), 'Behind every call, there is a story.', E.font('SemiBold', 44), (236, 228, 220)),
             ((W / 2, 1870), 'Animation & Sound by Claude  ·  vidIQ  ·  ElevenLabs', E.font('Regular', 28), (205, 198, 210))]
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, t, f, c in items: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 245), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    ow = d.textlength('OFF', font=E.font('Bold', 190))
    d.line([W / 2 - ow / 2 - 20, 1558, W / 2 + ow / 2 + 20, 1660], fill=CREAM + (255,), width=10)
    pf = E.font('Bold', 32); pw = d.textlength('SEASON 1', font=pf) + 56
    d.rounded_rectangle([(W - pw) / 2, 1768, (W + pw) / 2, 1818], 25, fill=PINK + (255,))
    d.text((W / 2, 1793), 'SEASON 1', font=pf, fill=(20, 10, 18, 255), anchor='mm')
    rgb = base.convert('RGB'); rgb.save(f'{OUT}/{name}.jpg', quality=93)
    rgb.crop((0, 400, W, 400 + 1350)).save(f'{OUT}/{name}_4x5.jpg', quality=93)
    print(f'{OUT}/{name}.jpg')


if __name__ == '__main__': make(sys.argv[1], sys.argv[2])

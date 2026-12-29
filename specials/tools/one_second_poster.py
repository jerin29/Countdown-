"""ONE SECOND (ഒരു സെക്കൻഡ്) cover: anime art + title on top, tagline at the bottom.
Usage: python3 one_second_poster.py   -> cover/ONE_SECOND_cover.jpg (1080x1920) and _4x5 (1080x1350)
"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

D = '/home/user/Countdown-/specials/onesecond'
ART, OUT = f'{D}/art/os_poster_art.jpg', f'{D}/cover/ONE_SECOND_cover.jpg'
W, H = 1080, 1920
font, mlfont = E.font, E.mlfont
RED, GOLD, CREAM = (214, 40, 52), (246, 196, 92), (252, 246, 236)


def main():
    im = cv2.resize(cv2.imread(ART), (W, H), interpolation=cv2.INTER_CUBIC)
    base = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    ys = np.arange(H)[:, None]
    a = np.clip((330 - ys) / 330, 0, 1) * 170 + np.clip((ys - 1500) / 420, 0, 1) * 230
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = np.broadcast_to(a, (H, W)).astype(np.uint8)
    base.alpha_composite(Image.fromarray(g, 'RGBA'))
    items = [((W / 2, 135), 'ONE SECOND', font('Bold', 150), CREAM),
             ((W / 2, 255), 'ഒരു സെക്കൻഡ്', mlfont('Bold', 72), GOLD),
             ((W / 2, 1655), 'A TRUE STORY', font('Bold', 44), CREAM),
             ((W / 2, 1735), '94 കിലോ.  3 മാസം.  ഒരു സെക്കൻഡ്.', mlfont('Bold', 46), GOLD),
             ((W / 2, 1850), 'KILI POYI PRODUCTIONS', font('SemiBold', 30), (225, 218, 205))]
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, t, f, c in items: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 230), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    d.rectangle([440, 1688, 640, 1693], fill=RED + (255,))
    out = base.convert('RGB'); out.save(OUT, quality=93)
    # 4:5 feed crop: keep title and runner, drop part of the sky and ground
    f2 = out.crop((0, 90, W, 90 + 1350))
    f2.save(OUT.replace('.jpg', '_4x5.jpg'), quality=93)
    print('wrote', OUT)


if __name__ == '__main__':
    main()

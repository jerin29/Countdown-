"""First-look poster for JUST ONE SMALL FEE (1080x1920, English text, title inside the 3:4 grid crop).
Usage: python3 fee_firstlook.py -> specials/fee/cover/JUST_ONE_SMALL_FEE_first_look.jpg (+ _4x5)"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

R = '/home/user/Countdown-/specials/fee'
W, H = 1080, 1920
GREEN, CREAM, GREY = (110, 245, 150), (240, 238, 228), (175, 190, 180)

im = Image.open(f'{R}/art/fee_firstlook_art.jpg').convert('RGB')
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
base = im.crop((x0, y0, x0 + W, y0 + H)).convert('RGBA')

g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)[:, None]
g[..., 3] = (np.clip((ys - 1180) / 300, 0, 1) * 235).astype(np.uint8)
base.alpha_composite(Image.fromarray(g, 'RGBA'))


def text(items, glow=None):
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, t, f, c in items: sd.text((xy[0] + 3, xy[1] + 5), t, font=f, fill=(0, 0, 0, 235), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    if glow:
        gl = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(gl)
        for xy, t, f, c in items: gd.text(xy, t, font=f, fill=glow, anchor='mm')
        base.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')


d = ImageDraw.Draw(base)
# FIRST LOOK pill
bf = E.font('Bold', 40); b = 'FIRST LOOK'; bw = d.textlength(b, font=bf) + 70
d.rounded_rectangle([(W - bw) / 2, 1300, (W + bw) / 2, 1370], 35, fill=(30, 150, 80, 240))
d.text((W / 2, 1335), b, font=bf, fill=(255, 255, 255, 255), anchor='mm')
text([((W / 2, 1440), 'JUST ONE', E.font('Bold', 118), CREAM),
      ((W / 2, 1555), 'SMALL FEE', E.font('Bold', 118), GREEN)], glow=(60, 220, 120, 150))
text([((W / 2, 1632), 'The loan is ready… just one small fee.', E.font('Regular', 40), GREY),
      ((W / 2, 1735), 'A TRUE STORY  ·  COMING SOON', E.font('SemiBold', 34), (200, 230, 210)),
      ((W / 2, 1790), 'K I L I   P O Y I   P R O D U C T I O N S', E.font('SemiBold', 28), (160, 175, 165))])
out = f'{R}/cover/JUST_ONE_SMALL_FEE_first_look.jpg'
base.convert('RGB').save(out, quality=93)
# 4:5 feed version (1080x1350), centred on the face + title
base.convert('RGB').crop((0, 440, 1080, 1790)).save(out.replace('.jpg', '_4x5.jpg'), quality=93)
print(out)

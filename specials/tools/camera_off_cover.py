"""CAMERA OFF cover (1080x1920 + 4:5 feed copy), drawn fully in code.
A video-call screen with the camera off and a woman's silhouette behind it.
Usage: python3 camera_off_cover.py [OUT_BASENAME]
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

W, H = 1080, 1920
OUT = '/home/user/Countdown-/specials/cover'
CREAM, RED, PINK, AMBER, GREY = (240, 236, 230), (228, 48, 62), (255, 120, 170), (255, 176, 96), (150, 146, 160)
rng = np.random.default_rng(7)


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([18, 10, 30]), np.array([6, 4, 10])
    g = (top * (1 - ys) + bot * ys) * np.ones((1, W, 1))
    im = Image.fromarray(g.astype(np.uint8)).convert('RGBA')
    bok = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(bok)
    for _ in range(46):                                   # blurred city lights
        x, y, r = rng.integers(0, W), rng.integers(80, 1500), rng.integers(14, 46)
        c = [PINK, AMBER, (120, 140, 255), (255, 90, 120)][rng.integers(0, 4)]
        bd.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(rng.integers(40, 110)),))
    im.alpha_composite(bok.filter(ImageFilter.GaussianBlur(18)))
    return im


def silhouette(size):
    """Woman, head slightly bowed, long hair, shoulders; returns L mask."""
    w, h = size; m = Image.new('L', size); d = ImageDraw.Draw(m)
    cx = w // 2 + 20
    d.ellipse([cx - 120, 190, cx + 110, 470], fill=255)                          # head
    d.polygon([(cx - 150, 260), (cx - 190, 640), (cx - 120, 700), (cx - 60, 430)], fill=255)   # hair left
    d.polygon([(cx + 120, 260), (cx + 175, 620), (cx + 100, 690), (cx + 50, 430)], fill=255)   # hair right
    d.ellipse([cx - 150, 160, cx + 140, 400], fill=255)                          # hair top
    d.rectangle([cx - 55, 440, cx + 45, 560], fill=255)                          # neck
    d.chord([cx - 330, 520, cx + 330, 1100], 180, 360, fill=255)                 # shoulders
    d.rectangle([cx - 330, 810, cx + 330, h], fill=255)
    return m.filter(ImageFilter.GaussianBlur(2))


def camera_off_icon(d, cx, cy, s, col):
    d.rounded_rectangle([cx - 52 * s, cy - 32 * s, cx + 22 * s, cy + 32 * s], 10 * s, outline=col, width=int(6 * s))
    d.polygon([(cx + 26 * s, cy - 6 * s), (cx + 56 * s, cy - 26 * s), (cx + 56 * s, cy + 26 * s), (cx + 26 * s, cy + 6 * s)], outline=col, width=int(6 * s))
    d.line([cx - 60 * s, cy - 48 * s, cx + 60 * s, cy + 48 * s], fill=col, width=int(7 * s))


def make(name='CAMERA_OFF_cover'):
    base = background()
    X0, Y0, X1, Y1 = 170, 300, 910, 1330                 # phone
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle([X0 + 10, Y0 + 30, X1 + 10, Y1 + 40], 80, fill=(0, 0, 0, 220))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([X0, Y0, X1, Y1], 78, fill=(14, 13, 18, 255), outline=(70, 66, 80, 255), width=4)
    sx0, sy0, sx1, sy1 = X0 + 22, Y0 + 22, X1 - 22, Y1 - 22
    sw, shh = sx1 - sx0, sy1 - sy0
    # screen: dark, with a warm phone glow from below on the silhouette
    scr = Image.new('RGBA', (sw, shh), (10, 9, 14, 255))
    glow = Image.new('RGBA', (sw, shh)); ImageDraw.Draw(glow).ellipse([sw * 0.1, shh * 0.55, sw * 0.9, shh * 1.25], fill=AMBER + (90,))
    scr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    m = silhouette((sw, shh))
    rim = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(9)), m).filter(ImageFilter.GaussianBlur(6))
    body = Image.new('RGBA', (sw, shh), (6, 5, 8, 255)); scr.paste(body, (0, 0), m)
    rimc = Image.new('RGBA', (sw, shh), PINK + (255,)); scr.paste(rimc, (0, 0), rim.point(lambda v: min(255, v * 2)))
    veil = Image.new('RGBA', (sw, shh), (8, 7, 12, 120)); scr.alpha_composite(veil)       # "camera off" dimming
    mask = Image.new('L', (sw, shh)); ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw, shh], 58, fill=255)
    base.paste(scr, (sx0, sy0), mask)
    d = ImageDraw.Draw(base)
    # call UI
    d.rounded_rectangle([W / 2 - 70, sy0 + 18, W / 2 + 70, sy0 + 48], 15, fill=(0, 0, 0, 255))           # notch
    d.ellipse([sx0 + 40, sy0 + 92, sx0 + 58, sy0 + 110], fill=RED + (255,))
    d.text((sx0 + 72, sy0 + 101), 'Video call  ·  02:14', font=E.font('SemiBold', 30), fill=CREAM + (255,), anchor='lm')
    camera_off_icon(d, W / 2, sy0 + 330, 1.6, CREAM + (235,))
    d.text((W / 2, sy0 + 450), 'Camera is off', font=E.font('SemiBold', 40), fill=CREAM + (235,), anchor='mm')
    by = sy1 - 110
    for bx, fill in [(W / 2 - 190, (60, 58, 70)), (W / 2, RED), (W / 2 + 190, CREAM)]:
        d.ellipse([bx - 58, by - 58, bx + 58, by + 58], fill=fill + (255,))
    d.rounded_rectangle([W / 2 - 202, by - 30, W / 2 - 178, by + 14], 12, outline=CREAM + (255,), width=5)    # mic
    d.arc([W / 2 - 214, by - 14, W / 2 - 166, by + 30], 0, 180, fill=CREAM + (255,), width=5)
    d.line([W / 2 - 190, by + 30, W / 2 - 190, by + 40], fill=CREAM + (255,), width=5)
    d.arc([W / 2 - 38, by - 22, W / 2 + 38, by + 30], 200, 340, fill=CREAM + (255,), width=12)                 # end call
    camera_off_icon(d, W / 2 + 190, by, 0.55, (20, 18, 24, 255))
    # bottom fade + titles
    g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)[:, None]
    g[..., 3] = (np.clip((ys - 1220) / 260, 0, 1) * 235).astype(np.uint8)
    base.alpha_composite(Image.fromarray(g, 'RGBA'))
    tsh = Image.new('RGBA', (W, H)); td = ImageDraw.Draw(tsh)
    items = [((W / 2, 150), 'KILI POYI PRODUCTIONS', E.font('SemiBold', 34), (225, 220, 214)),
             ((W / 2, 196), 'presents', E.font('Regular', 30), AMBER),
             ((W / 2, 1450), 'CAMERA', E.font('Bold', 175), CREAM),
             ((W / 2, 1600), 'OFF', E.font('Bold', 190), RED),
             ((W / 2, 1720), 'Behind every call, there is a story.', E.font('SemiBold', 44), (236, 228, 220)),
             ((W / 2, 1855), 'Animation & Sound by Claude  ·  vidIQ  ·  ElevenLabs', E.font('Regular', 28), (200, 194, 206))]
    for xy, t, f, c in items: td.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 240), anchor='mm')
    base.alpha_composite(tsh.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(base)
    for xy, t, f, c in items: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    ow = d.textlength('OFF', font=E.font('Bold', 190))                    # slash through OFF, like the icon
    d.line([W / 2 - ow / 2 - 20, 1548, W / 2 + ow / 2 + 20, 1650], fill=CREAM + (255,), width=10)
    pf = E.font('Bold', 32); pw = d.textlength('SEASON 1', font=pf) + 56
    d.rounded_rectangle([(W - pw) / 2, 1762, (W + pw) / 2, 1812], 25, fill=PINK + (255,))
    d.text((W / 2, 1787), 'SEASON 1', font=pf, fill=(20, 10, 18, 255), anchor='mm')
    rgb = base.convert('RGB'); rgb.save(f'{OUT}/{name}.jpg', quality=93)
    rgb.crop((0, 335, W, 335 + 1350)).save(f'{OUT}/{name}_4x5.jpg', quality=93)
    print(f'{OUT}/{name}.jpg')


if __name__ == '__main__': make(*(sys.argv[1:2]))

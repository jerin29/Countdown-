"""Instagram highlight covers (1080x1920; the icon sits in the centre circle Instagram crops to).
Usage: python3 make_highlights.py
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter
W, H, S = 1080, 1920, 3            # draw at 3x, then downscale for smooth edges
CX, CY = W * S // 2, H * S // 2
OUT = os.path.dirname(os.path.abspath(__file__))
WHITE = (250, 246, 238)
SETS = {
    'countdown':  ((12, 10, 18), (150, 20, 30)),
    'one_reply':  ((14, 20, 48), (236, 92, 130)),
    'porotta_heist': ((40, 20, 8), (255, 150, 40)),
    'again':      ((10, 28, 40), (60, 200, 190)),
    'not_on_cctv': ((8, 12, 10), (120, 255, 160)),
    'your_stories': ((30, 18, 40), (255, 214, 90)),
}
s = lambda v: int(v * S)


def base(bg, acc):
    im = Image.new('RGB', (W * S, H * S), bg)
    glow = Image.new('L', im.size, 0); g = ImageDraw.Draw(glow)
    g.ellipse([CX - s(470), CY - s(470), CX + s(470), CY + s(470)], fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(s(120)))
    im = Image.composite(Image.new('RGB', im.size, tuple(int(a * .55 + b * .45) for a, b in zip(acc, bg))), im, glow)
    d = ImageDraw.Draw(im)
    d.ellipse([CX - s(430), CY - s(430), CX + s(430), CY + s(430)], outline=acc, width=s(14))
    return im, d


def countdown(d, acc):
    r = s(250); d.ellipse([CX - r, CY - r, CX + r, CY + r], outline=WHITE, width=s(26))
    for i in range(12):
        a = i / 12 * 2 * math.pi; r1, r2 = s(195), s(225)
        d.line([CX + math.sin(a) * r1, CY - math.cos(a) * r1, CX + math.sin(a) * r2, CY - math.cos(a) * r2], fill=WHITE, width=s(14))
    for ang, ln, w in ((-30, 130, 24), (60, 175, 16)):
        a = math.radians(ang); d.line([CX, CY, CX + math.sin(a) * s(ln), CY - math.cos(a) * s(ln)], fill=acc if w == 16 else WHITE, width=s(w))
    d.ellipse([CX - s(22), CY - s(22), CX + s(22), CY + s(22)], fill=acc)
    d.arc([CX - s(70), CY - s(330), CX + s(70), CY - s(250)], 180, 360, fill=WHITE, width=s(20))   # bell top


def heart(d, cx, cy, r, col):
    pts = []
    for i in range(200):
        t = i / 200 * 2 * math.pi
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 17, cy - y * r / 17))
    d.polygon(pts, fill=col)


def one_reply(d, acc):
    d.rounded_rectangle([CX - s(270), CY - s(210), CX + s(270), CY + s(150)], s(70), outline=WHITE, width=s(26))
    d.polygon([(CX - s(140), CY + s(140)), (CX - s(200), CY + s(260)), (CX - s(40), CY + s(140))], fill=WHITE)
    heart(d, CX, CY - s(35), s(120), acc)


def porotta_heist(d, acc):
    # layered porotta: a spiral of rings, with a steam curl
    for i, r in enumerate(range(250, 20, -38)):
        d.ellipse([CX - s(r), CY + s(30) - s(r * .78), CX + s(r), CY + s(30) + s(r * .78)], outline=WHITE if i % 2 == 0 else acc, width=s(18))
    for k, dx in enumerate((-90, 0, 90)):
        pts = [(CX + s(dx) + math.sin(t / 6) * s(22), CY - s(230) - t * S * 3) for t in range(0, 40)]
        d.line(pts, fill=WHITE, width=s(14), joint='curve')


def again(d, acc):
    r = s(250); d.ellipse([CX - r, CY - r, CX + r, CY + r], outline=WHITE, width=s(26))
    R = 250
    for sg in (-1, 1):
        pts = []
        for i in range(61):
            y = -R + i * 2 * R / 60; x = sg * (95 + 70 * (y / R) ** 2)
            if x * x + y * y < (R - 8) ** 2: pts.append((CX + s(x), CY + s(y)))
        d.line(pts, fill=WHITE, width=s(18), joint='curve')
    d.line([CX - s(95), CY, CX + s(95), CY], fill=WHITE, width=s(18))
    # "again" circular arrow around the ball
    d.arc([CX - s(345), CY - s(345), CX + s(345), CY + s(345)], 200, 520 - 360 + 300, fill=acc, width=s(22))
    a = math.radians(160 - 90); tip = (CX + math.cos(a) * s(345), CY + math.sin(a) * s(345))
    d.polygon([(tip[0] - s(45), tip[1] - s(10)), (tip[0] + s(30), tip[1] - s(45)), (tip[0] + s(15), tip[1] + s(40))], fill=acc)


def not_on_cctv(d, acc):
    d.rounded_rectangle([CX - s(250), CY - s(120), CX + s(150), CY + s(110)], s(30), outline=WHITE, width=s(24))
    d.polygon([(CX + s(150), CY - s(60)), (CX + s(270), CY - s(130)), (CX + s(270), CY + s(120)), (CX + s(150), CY + s(50))], outline=WHITE, width=s(24))
    d.line([CX - s(60), CY + s(110), CX - s(60), CY + s(250)], fill=WHITE, width=s(24))
    d.line([CX - s(170), CY + s(250), CX + s(50), CY + s(250)], fill=WHITE, width=s(24))
    d.ellipse([CX - s(205), CY - s(75), CX - s(145), CY - s(15)], fill=(230, 40, 50))
    d.line([CX - s(320), CY - s(300), CX + s(320), CY + s(330)], fill=acc, width=s(26))    # struck through: "not on"


def your_stories(d, acc):
    d.rounded_rectangle([CX - s(280), CY - s(180), CX + s(280), CY + s(190)], s(36), outline=WHITE, width=s(24))
    d.line([CX - s(265), CY - s(165), CX, CY + s(40), CX + s(265), CY - s(165)], fill=WHITE, width=s(24), joint='curve')
    d.ellipse([CX + s(170), CY - s(290), CX + s(330), CY - s(130)], fill=acc)
    heart(d, CX + s(250), CY - s(205), s(52), (40, 20, 50))


for name, (bg, acc) in SETS.items():
    im, d = base(bg, acc); globals()[name](d, acc)
    im = im.resize((W, H), Image.LANCZOS); im.save(f'{OUT}/highlight_{name}.jpg', quality=94)
print('done')

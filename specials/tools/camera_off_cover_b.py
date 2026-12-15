"""CAMERA OFF cover, design B: a call log where every caller is one episode's woman.
Usage: python3 camera_off_cover_b.py
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/specials/tools')
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E
from camera_off_cover import background, camera_off_icon, W, H, OUT, CREAM, RED, PINK, AMBER

CALLS = [('The Wife', '9:02 PM', '12 min'), ('The Student', '9:41 PM', '8 min'),
         ('The Sister', '10:15 PM', '21 min'), ('The Promise', '11:03 PM', '6 min'),
         ('The Widow', '11:48 PM', '15 min'), ('No One', '12:30 AM', '43 min'),
         ('Unknown', '1:12 AM', 'Missed')]


def make(name='CAMERA_OFF_cover_b'):
    base = background(); d = ImageDraw.Draw(base)
    dim = Image.new('RGBA', (W, H), (6, 5, 10, 150)); base.alpha_composite(dim); d = ImageDraw.Draw(base)
    tsh = Image.new('RGBA', (W, H)); td = ImageDraw.Draw(tsh)
    top = [((W / 2, 130), 'KILI POYI PRODUCTIONS', E.font('SemiBold', 34), (225, 220, 214)),
           ((W / 2, 176), 'presents', E.font('Regular', 30), AMBER),
           ((W / 2, 330), 'CAMERA', E.font('Bold', 175), CREAM),
           ((W / 2, 480), 'OFF', E.font('Bold', 190), RED)]
    for xy, t, f, c in top: td.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 240), anchor='mm')
    base.alpha_composite(tsh.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(base)
    for xy, t, f, c in top: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    ow = d.textlength('OFF', font=E.font('Bold', 190))
    d.line([W / 2 - ow / 2 - 20, 428, W / 2 + ow / 2 + 20, 530], fill=CREAM + (255,), width=10)
    # call log card
    X0, X1, Y0 = 90, 990, 620
    card = Image.new('RGBA', (W, H)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([X0, Y0, X1, Y0 + 1000], 44, fill=(20, 18, 26, 235), outline=(70, 64, 84, 255), width=3)
    base.alpha_composite(card); d = ImageDraw.Draw(base)
    d.text((X0 + 50, Y0 + 62), 'Recent video calls', font=E.font('Bold', 40), fill=CREAM + (255,), anchor='lm')
    d.text((X1 - 50, Y0 + 62), 'Edit', font=E.font('Regular', 34), fill=PINK + (255,), anchor='rm')
    rh = 128
    for i, (who, t, dur) in enumerate(CALLS):
        y = Y0 + 150 + i * rh; missed = dur == 'Missed'
        d.line([X0 + 40, y - rh / 2 + 4, X1 - 40, y - rh / 2 + 4], fill=(48, 44, 58, 255), width=2)
        d.ellipse([X0 + 40, y - 40, X0 + 120, y + 40], fill=(44, 40, 54, 255))                   # faceless avatar
        d.ellipse([X0 + 64, y - 28, X0 + 96, y + 4], fill=(110, 104, 122, 255))
        d.chord([X0 + 50, y + 2, X0 + 110, y + 62], 180, 360, fill=(110, 104, 122, 255))
        d.text((X0 + 150, y - 16), who, font=E.font('SemiBold', 40), fill=(RED if missed else CREAM) + (255,), anchor='lm')
        camera_off_icon(d, X0 + 168, y + 28, 0.28, (150, 144, 160, 255))
        d.text((X0 + 196, y + 28), 'Camera off  ·  ' + dur, font=E.font('Regular', 28), fill=(150, 144, 160, 255), anchor='lm')
        d.text((X1 - 50, y), t, font=E.font('Regular', 32), fill=(170, 164, 180, 255), anchor='rm')
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    bot = [((W / 2, 1700), 'Behind every call, there is a story.', E.font('SemiBold', 44), (236, 228, 220)),
           ((W / 2, 1855), 'Animation & Sound by Claude  ·  vidIQ  ·  ElevenLabs', E.font('Regular', 28), (200, 194, 206))]
    for xy, t, f, c in bot: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 240), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(base)
    for xy, t, f, c in bot: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    pf = E.font('Bold', 32); pw = d.textlength('SEASON 1', font=pf) + 56
    d.rounded_rectangle([(W - pw) / 2, 1752, (W + pw) / 2, 1802], 25, fill=PINK + (255,))
    d.text((W / 2, 1777), 'SEASON 1', font=pf, fill=(20, 10, 18, 255), anchor='mm')
    rgb = base.convert('RGB'); rgb.save(f'{OUT}/{name}.jpg', quality=93)
    rgb.crop((0, 236, W, 236 + 1350)).save(f'{OUT}/{name}_4x5.jpg', quality=93)
    print(f'{OUT}/{name}.jpg')


if __name__ == '__main__': make()

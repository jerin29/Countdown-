"""POROTTA HEIST · Part 2 "മിഷൻ", ~85 s, 1080x1920, 24 fps, Malayalam.
Usage: python3 heist_part2.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools'); sys.path.insert(0, '/home/user/Countdown-/next-series/tools')
import ep01 as E
from again_ep01 import ease, view, mixed_len, mixed_text, cap_layer, over, load, put, SR

ROOT = '/home/user/Countdown-/specials/heist'
ART, AUD, SFX = f'{ROOT}/art', f'{ROOT}/audio/p2', f'{ROOT}/audio/sfx'
SONG = '/home/user/Countdown-/specials/song/porotta-heist-v4-kerala.mp3'
BED = f'{ROOT}/audio/bed.mp3'
OUT = f'{ROOT}/out/POROTTA_HEIST_part2_ml_9x16.mp4'
W, H, FPS, DUR = 1080, 1920, 24, 85.0
XF = .3
font, mlfont = E.font, E.mlfont
CREAM, ORANGE, RED, YEL = (252, 244, 228), (255, 150, 40), (226, 44, 52), (255, 214, 90)


SRC = {k: f'{ART}/{k}.jpg' for k in ['tony_shot', 'junction', 'freeze', 'stairs', 'slide', 'waste_bag', 'feast', 'room_meeting']}
CLIPS = {'freeze': f'{ART}/clip_freeze.mp4', 'slide': f'{ART}/clip_slide.mp4', 'feast': f'{ART}/clip_feast.mp4'}
FALLBACK = {'freeze': 'freeze', 'slide': 'slide', 'feast': 'feast'}
P1 = f'{ROOT}/audio/p1'

SHOTS = [
    (0.0, 2.3, 'tony_shot', (.75, .38, 1.6), (.7, .4, 1.45), ''),         # Jojo: "എന്താ അവിടെ?"
    (2.3, 5.0, 'tony_shot', (.5, .5, 1.05), (.5, .5, 1.12), ''),          # Tony's terrible shot
    (5.0, 8.2, 'tony_shot', (.25, .48, 1.9), (.25, .46, 2.2), ''),          # bag behind Appu
    (8.2, 11.4, 'junction', (.5, .5, 1.15), (.5, .5, 1.05), 'dark'),      # title card
    (11.4, 26.6, 'room_meeting', (.5, .5, 1.1), (.5, .5, 1.2), 'map'),    # the map flashback
    (26.6, 31.0, 'junction', (.5, .5, 1.25), (.42, .55, 1.05), ''),       # ROUTE: LEFT
    (31.0, 36.0, 'clip:freeze', (.5, .5, 1.0), (.5, .5, 1.05), ''),
    (36.0, 39.0, 'freeze', (.35, .32, 1.5), (.35, .32, 1.6), ''),           # Appu's line
    (39.0, 45.0, 'freeze', (.5, .5, 1.1), (.5, .5, 1.02), ''),
    (45.0, 52.0, 'stairs', (.5, .7, 1.15), (.5, .35, 1.25), 'stairs'),
    (52.0, 55.6, 'slide', (.2, .35, 1.6), (.2, .3, 1.75), ''),            # Jojo's shadow, 3-2-1
    (55.6, 60.6, 'clip:slide', (.5, .5, 1.0), (.5, .5, 1.04), ''),
    (60.6, 64.0, 'room_meeting', (.5, .5, 1.2), (.5, .5, 1.3), 'clock'),
    (64.0, 69.0, 'clip:feast', (.5, .5, 1.0), (.5, .5, 1.06), ''),
    (69.0, 76.0, 'feast', (.5, .45, 1.3), (.5, .5, 1.05), ''),
    (76.0, 80.6, 'waste_bag', (.5, .4, 1.05), (.25, .78, 1.7), 'cliff'),
    (80.6, 85.0, 'waste_bag', (.25, .78, 1.7), (.25, .78, 1.75), 'end'),
]
HITS = [8.2, 27.0, 72.6]
VO = [('P1/j1', 0.4), ('j2', 2.5), ('n6', 5.2), ('k2', 11.8), ('t2', 16.3), ('k3', 20.4), ('n7', 24.1),
      ('t3', 34.0), ('a2', 35.4), ('t4', 38.3), ('n8', 41.2), ('n9', 46.2), ('k4', 52.4), ('n10', 58.2),
      ('t5', 65.4), ('n11', 67.6), ('n12', 77.2)]
CAPS = [
    (0.4, 1.9, 'എന്താ അവിടെ?'),
    (2.5, 4.9, 'കളി കഴിഞ്ഞ് നേരെ സ്റ്റഡി ഹാളിൽ കേറണം.'),
    (5.2, 8.1, 'ബാഗ് കയ്യിൽ കിട്ടി. ഇനിയാണ് ശരിക്കുള്ള മിഷൻ.'),
    (11.8, 16.0, 'റൈറ്റ് വഴി പോയാൽ രണ്ട് മിനിറ്റ്. പക്ഷേ, പതിനൊന്ന് ക്യാമറകൾ.'),
    (16.3, 20.1, 'രണ്ട് മിനിറ്റോ! അത് മതി, വിശക്കുന്നു!'),
    (20.4, 23.9, 'ലെഫ്റ്റ്. സ്പെഷ്യൽ ബാച്ചിന്റെ ഏരിയ. ക്യാമറ മൂന്നേ ഉള്ളൂ.'),
    (24.1, 26.5, 'ഷോർട്ട്കട്ട് എടുക്കുന്നവനല്ല മിഷൻ ജയിക്കുന്നത്.'),
    (34.0, 35.2, 'എന്തു ചെയ്യും?'),
    (35.4, 38.1, '…ഉറക്കത്തിൽ നടക്കുവാ. ഗുഡ് നൈറ്റ്.'),
    (38.3, 40.4, 'ഡാ, ഇപ്പൊ അഞ്ചു മണിയാ!'),
    (41.2, 44.1, 'അന്ന് വൈകുന്നേരം അഞ്ചു മണിക്ക് ഞങ്ങൾ sleepwalkers ആയി.'),
    (46.2, 50.7, 'ഏഴ് മിനിറ്റ്. ജീവിതത്തിലെ ഏറ്റവും നീളമുള്ള ഏഴ് മിനിറ്റ്.'),
    (52.4, 55.4, '3… 2… 1…'),
    (58.2, 60.3, 'അവിടുന്നാണ് ഞങ്ങൾ വെട്ടിച്ച് കയറ്റിയത്.'),
    (65.4, 67.1, 'ഇതാണ് സ്വർഗം.'),
    (67.6, 72.2, 'ഹോസ്റ്റൽ മുഴുവൻ മെസ്സിൽ. ഞങ്ങൾ പതിനാലു പേർ… ഒരു പുതപ്പിനുള്ളിൽ.'),
    (77.2, 79.2, 'ഒരു കാര്യം മാത്രം ഞങ്ങൾ മറന്നു…'),
]


@functools.lru_cache(maxsize=None)
def pic(k):
    im = cv2.imread(SRC[k]); h, w = im.shape[:2]; s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2
    return im[y0:y0 + H, x0:x0 + W].astype(np.float32) / 255


@functools.lru_cache(maxsize=None)
def clip(k):
    cap = cv2.VideoCapture(CLIPS[k]); fps = cap.get(cv2.CAP_PROP_FPS) or 24; frs = []
    while True:
        ok, f = cap.read()
        if not ok: break
        frs.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC))
    return fps, frs


def clip_frame(k, s):
    fps, frs = clip(k)
    return frs[min(len(frs) - 1, max(0, int(s * fps)))].astype(np.float32) / 255


def shot(i, t):
    t0, t1, k, a, b, fx = SHOTS[i]
    e = ease((t - t0) / (t1 - t0))
    cx, cy, z = [p + (q - p) * e for p, q in zip(a, b)]
    if k.startswith('clip:'):
        kk = k[5:]; src = clip_frame(kk, t - t0) if os.path.exists(CLIPS[kk]) else pic(FALLBACK[kk])
    else: src = pic(k)
    fr = view(src, cx, cy, z)
    if fx == 'dark': fr = fr * .4
    if fx == 'rewind':                       # VHS rewind: jitter, lines, desaturate
        g = fr.mean(2, keepdims=True); fr = fr * .4 + g * .5
        sh = int(18 * math.sin(t * 40)); fr = np.roll(fr, sh, 1)
        for y in range(int((t * 900) % 120), H, 120): fr[y:y + 6] = fr[y:y + 6] * .3 + .6
    if fx in ('map', 'clock'): fr = fr * .25
    if fx == 'cliff': fr = fr * (1 - .35 * ease((t - t0) / (t1 - t0)))
    if fx == 'end': fr = fr * .3
    return fr



def T(d, xy, s, size, col, anchor='mm', bold='Bold'):
    if any('ഀ' <= ch <= 'ൿ' for ch in s): d.text(xy, s, font=mlfont(bold, size), fill=col, anchor=anchor)
    else: d.text(xy, s, font=font(bold, size), fill=col, anchor=anchor)


def shadowed(items, extra=None):
    im = Image.new('RGBA', (W, H)); sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for xy, s, size, col in items: T(sd, (xy[0] + 4, xy[1] + 6), s, size, (0, 0, 0, 220))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    if extra: extra(d)
    for xy, s, size, col in items: T(d, xy, s, size, col + (255,))
    return im


@functools.lru_cache(maxsize=None)
def card(kind):
    if kind == 'hook':
        return shadowed([((540, 300), 'കയ്യിൽ പൊറോട്ട.', 70, CREAM), ((540, 395), 'മുന്നിൽ 53 ക്യാമറ.', 70, ORANGE)])
    if kind == 'title':
        return shadowed([((540, 760), 'POROTTA', 170, CREAM), ((540, 900), 'HEIST', 170, ORANGE),
                         ((540, 1040), 'PART 2', 56, (235, 228, 214)), ((540, 1135), 'THE MISSION', 96, YEL)],
                        lambda d: d.rectangle([400, 975, 680, 980], fill=RED + (255,)))
    if kind == 'left':
        return shadowed([((540, 330), 'ROUTE: LEFT', 110, YEL)],
                        lambda d: d.polygon([(330, 470), (470, 400), (470, 440), (760, 440), (760, 500), (470, 500), (470, 540)], fill=ORANGE + (255,)))
    if kind == 'done':
        return shadowed([((540, 330), 'MISSION', 130, CREAM), ((540, 470), 'COMPLETE ✓', 110, (110, 230, 120))])
    return shadowed([((540, 700), 'POROTTA', 150, CREAM), ((540, 830), 'HEIST', 150, ORANGE),
                     ((540, 1100), 'PART 3', 60, (240, 234, 222)), ((540, 1205), 'CAUGHT', 100, YEL),
                     ((540, 1340), 'തുടരും…', 56, CREAM),
                     ((540, 1830), 'Animation & Sound: Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', 28, (215, 210, 200))],
                    lambda d: d.rectangle([400, 1000, 680, 1005], fill=RED + (255,)))


@functools.lru_cache(maxsize=None)
def map_layer(stage):
    """Notebook map. stage 0: paper + court, 1: right arrow, 2: left arrow, 3: LEFT slapped (circle)."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([70, 330, 1010, 1430], 26, fill=(246, 238, 214, 245))
    for y in range(400, 1430, 56): d.line([90, y, 990, y], fill=(150, 180, 220, 140), width=2)
    d.line([170, 330, 170, 1430], fill=(220, 90, 90, 180), width=3)
    ink = (40, 50, 90, 255)
    d.rounded_rectangle([400, 1150, 680, 1330], 14, outline=ink, width=6)
    T(d, (540, 1240), 'COURT', 44, ink)
    d.rounded_rectangle([420, 420, 660, 540], 14, outline=ink, width=6)
    T(d, (540, 480), 'ROOM · TOP', 38, ink)
    if stage >= 1:
        d.line([680, 1240, 880, 1240, 880, 560, 660, 500], fill=(200, 40, 40, 255), width=10, joint='curve')
        d.polygon([(660, 480), (700, 470), (690, 520)], fill=(200, 40, 40, 255))
        T(d, (730, 880), 'RIGHT', 44, (200, 40, 40, 255))
        T(d, (730, 940), '2 min · 11 CAM', 34, (200, 40, 40, 255))
    if stage >= 2:
        d.line([400, 1240, 220, 1240, 220, 900, 330, 760, 230, 620, 420, 520], fill=(30, 120, 60, 255), width=10, joint='curve')
        d.polygon([(420, 500), (430, 545), (385, 530)], fill=(30, 120, 60, 255))
        T(d, (345, 1060), 'LEFT', 44, (30, 120, 60, 255))
        T(d, (345, 1120), '7 min · 3 CAM', 34, (30, 120, 60, 255))
    if stage >= 3:
        d.ellipse([205, 1010, 485, 1170], outline=(230, 60, 40, 255), width=8)
        d.line([600, 850, 860, 970], fill=(40, 40, 40, 255), width=8); d.line([600, 970, 860, 850], fill=(40, 40, 40, 255), width=8)
    return im.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, 90))


@functools.lru_cache(maxsize=None)
def timer_layer(sec, floor):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([700, 140, 1030, 250], 18, fill=(10, 8, 6, 190))
    T(d, (865, 195), f'{sec // 60:02d}:{sec % 60:02d}', 80, (255, 90, 80, 255))
    d.rounded_rectangle([50, 140, 300, 250], 18, fill=(250, 214, 90, 230))
    T(d, (175, 195), f'FLOOR {floor}' if floor != 'TOP' else 'TOP', 52, (30, 25, 20, 255))
    return im


@functools.lru_cache(maxsize=None)
def clock_layer(mins):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); cx, cy, r = 540, 820, 300
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 238, 214, 255), outline=(60, 40, 30, 255), width=14)
    for i in range(12):
        a = i / 12 * 2 * math.pi; d.line([cx + math.sin(a) * (r - 40), cy - math.cos(a) * (r - 40), cx + math.sin(a) * (r - 15), cy - math.cos(a) * (r - 15)], fill=(60, 40, 30, 255), width=8)
    h = mins / 60; ah = h / 12 * 2 * math.pi; am = (mins % 60) / 60 * 2 * math.pi
    d.line([cx, cy, cx + math.sin(ah) * 160, cy - math.cos(ah) * 160], fill=(40, 30, 25, 255), width=18)
    d.line([cx, cy, cx + math.sin(am) * 240, cy - math.cos(am) * 240], fill=(200, 40, 40, 255), width=10)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(40, 30, 25, 255))
    hh, mm = divmod(mins, 60)
    T(d, (540, 1250), f'{hh}:{mm:02d} PM', 120, CREAM + (255,))
    if mins >= 480: T(d, (540, 1390), 'മെസ്സ് ബെൽ', 64, YEL + (255,))
    return im


def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    fr = shot(i, t); t1 = SHOTS[i][1]
    if i + 1 < len(SHOTS) and t > t1 - XF:
        k = ease((t - (t1 - XF)) / XF); fr = fr * (1 - k) + shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .3: fr = fr + (1 - fr) * .5 * (1 - (t - h) / .3)
    if 5.0 <= t < 8.2: fr = over(fr, card('hook'), ease((t - 5.1) / .3) * (1 - ease((t - 7.9) / .3)))
    if 8.2 <= t < 11.4: fr = over(fr, card('title'), ease((t - 8.3) / .3) * (1 - ease((t - 11.0) / .4)))
    if 11.4 <= t < 26.6:
        st = 0 if t < 11.8 else 1 if t < 20.4 else 2 if t < 20.9 else 3
        fr = over(fr, map_layer(st), ease((t - 11.4) / .3) * (1 - ease((t - 26.3) / .3)))
    if 27.0 <= t < 31.0: fr = over(fr, card('left'), ease((t - 27.0) / .2) * (1 - ease((t - 30.6) / .4)))
    if 45.0 <= t < 52.0:
        u = (t - 45.0) / 7.0; fl = ['1', '2', '3', 'TOP'][min(3, int(u * 4))]
        fr = over(fr, timer_layer(int(u * 420), fl), ease((t - 45.0) / .2) * (1 - ease((t - 51.7) / .3)))
    if 60.6 <= t < 64.0:
        m = 310 + int(ease((t - 61.0) / 1.6) * 170)
        fr = over(fr, clock_layer(m), ease((t - 60.6) / .2) * (1 - ease((t - 63.7) / .3)))
    if 72.6 <= t < 76.0: fr = over(fr, card('done'), ease((t - 72.6) / .2) * (1 - ease((t - 75.7) / .3)))
    if t >= 80.6: fr = over(fr, card('end'), ease((t - 80.7) / .6))
    for c0, c1, s in CAPS:
        if c0 <= t < c1: fr = over(fr, cap_layer(s), ease((t - c0) / .15) * (1 - ease((t - (c1 - .15)) / .15)))
    fr = fr * E.vign()
    if t > DUR - .8: fr = fr * max(0, (DUR - t) / .8)
    return np.clip(fr, 0, 1)


def mix(out):
    n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); s = lambda k: f'{SFX}/{k}.mp3'
    put(buf, load(BED, 0, 80.0), 0.0, -18, .5, 1.5)
    put(buf, load(s('bounce')), 2.6, -8); put(buf, load(s('claps')), 3.6, -10, .05, .4)
    put(buf, load(SONG, 0.0, 3.4), 8.0, -2, .02, .5)                 # "Porotta! Heist!"
    put(buf, load(s('scratch')), 11.3, -8)
    put(buf, load(s('tok')), 20.4, -2)                               # slap on the map
    put(buf, load(s('whoosh')), 26.8, -6); put(buf, load(s('bass')), 27.0, -6)
    put(buf, load(s('boing')), 33.4, -6)
    put(buf, load(s('growl')), 48.6, -4)
    put(buf, load(s('tick')), 45.0, -16, .2, .5)
    put(buf, load(s('slide')), 56.0, -4, .05, .3); put(buf, load(s('tok')), 59.6, -4)
    put(buf, load(s('tick')), 61.0, -8, .1, .3); put(buf, load(s('bell')), 62.6, -6, 0, .4)
    put(buf, load(s('mess'), 0, 2.0), 62.8, -16, .2, .5)
    put(buf, load(s('pssht')), 64.2, -4); put(buf, load(s('laugh')), 66.8, -14, .3, .8)
    put(buf, load('/home/user/Countdown-/love-story/trial/audio/sfx/heartbeat.mp3', 0, 4.5), 76.2, -6, .3, .5)
    put(buf, load(s('steps')), 77.6, -6, .1, .3)
    put(buf, load(s('dundun')), 80.5, -6)
    put(buf, load(SONG, 45.8, 4.5), 80.5, -6, .3, 1.2)
    for name, t in VO:
        p = f'{P1}/{name[3:]}.mp3' if name.startswith('P1/') else f'{AUD}/{name}.mp3'
        put(buf, load(p), t, 0)
    wav = out + '.f32'; buf.astype(np.float32).tofile(wav)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', wav,
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-c:a', 'pcm_s16le', out], check=True)
    os.remove(wav)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sheet'); ap.add_argument('--out', default=OUT)
    a = ap.parse_args()
    if a.sheet:
        ts = [float(x) for x in a.sheet.split(',')]
        cells = [cv2.resize((frame(t) * 255).astype(np.uint8), (270, 480)) for t in ts]
        for c, t in zip(cells, ts): cv2.putText(c, f'{t:.1f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 1)
        cols = 6; rows = math.ceil(len(cells) / cols)
        while len(cells) < rows * cols: cells.append(np.zeros_like(cells[0]))
        cv2.imwrite(a.out, np.concatenate([np.concatenate(cells[r * cols:(r + 1) * cols], 1) for r in range(rows)], 0)); print('sheet', a.out); return
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    wav = a.out + '.wav'; mix(wav)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                           '-level', '4.0', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav); print('wrote', a.out)


if __name__ == '__main__':
    main()

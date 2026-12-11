"""POROTTA HEIST · Part 3 "പിടി", ~85 s, 1080x1920, 24 fps, Malayalam.
Usage: python3 heist_part3.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools'); sys.path.insert(0, '/home/user/Countdown-/next-series/tools')
import ep01 as E
from again_ep01 import ease, view, mixed_len, mixed_text, cap_layer, over, load, put, SR

ROOT = '/home/user/Countdown-/specials/heist'
ART, AUD, SFX = f'{ROOT}/art', f'{ROOT}/audio/p3', f'{ROOT}/audio/sfx'
SONG = '/home/user/Countdown-/specials/song/porotta-heist-v4-kerala.mp3'
BED = f'{ROOT}/audio/bed.mp3'
OUT = f'{ROOT}/out/POROTTA_HEIST_part3_ml_9x16.mp4'
W, H, FPS, DUR = 1080, 1920, 24, 88.0
XF = .3
font, mlfont = E.font, E.mlfont
CREAM, ORANGE, RED, YEL = (252, 244, 228), (255, 150, 40), (226, 44, 52), (255, 214, 90)


from scipy.signal import butter, sosfilt
SRC = {k: f'{ART}/{k}.jpg' for k in ['jojo_bag', 'lineup', 'gang_ref', 'thomas_phone', 'homes', 'pappa', 'court_handover']}
CLIPS = {'jojo_bag': f'{ART}/clip_jojo_bag.mp4', 'lineup': f'{ART}/clip_lineup.mp4'}
FALLBACK = {'jojo_bag': 'jojo_bag', 'lineup': 'lineup'}

SHOTS = [
    (0.0, 5.0, 'clip:jojo_bag', (.5, .5, 1.0), (.5, .5, 1.06), ''),
    (5.0, 8.0, 'jojo_bag', (.7, .3, 1.4), (.7, .3, 1.3), 'dark'),          # title card
    (8.0, 13.0, 'clip:lineup', (.5, .5, 1.0), (.5, .5, 1.05), ''),
    (13.0, 18.6, 'lineup', (.5, .32, 1.7), (.55, .33, 2.0), ''),          # the long pause
    (18.6, 23.0, 'gang_ref', (.5, .45, 1.1), (.5, .45, 1.25), 'joy'),      # silent celebration
    (23.0, 33.0, 'thomas_phone', (.5, .5, 1.05), (.65, .4, 1.35), ''),
    (33.0, 37.0, 'homes', (.5, .5, 1.0), (.5, .5, 1.03), 'panel0'),            # Amma
    (37.0, 41.0, 'homes', (.5, .5, 1.03), (.5, .5, 1.06), 'panel1'),              # Appa
    (41.0, 45.0, 'homes', (.5, .5, 1.06), (.5, .5, 1.09), 'panel2'),            # grandmother
    (45.0, 56.3, 'pappa', (.5, .62, 1.25), (.5, .35, 1.45), ''),
    (56.3, 60.2, 'thomas_phone', (.68, .4, 2.1), (.68, .4, 2.25), ''),      # stunned
    (60.2, 64.6, 'pappa', (.5, .5, 1.45), (.5, .5, 1.05), ''),
    (64.6, 67.0, 'court_handover', (.5, .4, 1.3), (.5, .4, 1.35), 'dark'),  # one week later
    (67.0, 72.0, 'court_handover', (.5, .55, 1.05), (.5, .6, 1.2), ''),
    (72.0, 80.0, 'gang_ref', (.5, .5, 1.15), (.5, .5, 1.05), 'dark'),     # title
    (80.0, 88.0, 'gang_ref', (.5, .5, 1.05), (.5, .5, 1.1), 'end'),
]
HITS = [5.0, 18.6, 72.0]
VO = [('j3', 0.5), ('n13', 8.6), ('j4', 17.0), ('n14', 19.8), ('n15', 23.8), ('am1', 33.6), ('ap1', 37.7),
      ('gm1', 41.5), ('th1', 46.6), ('pp1', 52.2), ('n16', 60.5), ('t6', 69.8)]
PHONE = {'th1', 'am1', 'ap1', 'gm1'}
CAPS = [
    (0.5, 2.7, 'ഇതാരുടെയാ?'),
    (8.6, 12.4, 'അൻപത്തിമൂന്ന് ക്യാമറയും ഞങ്ങൾ വെട്ടിച്ചു. പക്ഷേ, ഒരു വേസ്റ്റ് ബാഗ്…'),
    (17.0, 18.5, '…കുഴപ്പമില്ല. വിട്ടേക്കുന്നു.'),
    (19.8, 21.6, 'രക്ഷപ്പെട്ടു എന്ന് ഞങ്ങൾ വിചാരിച്ചു…'),
    (23.8, 28.3, 'പക്ഷേ, കഥ മെയിൻ വാർഡന്റെ അടുത്തെത്തി. എല്ലാവരുടെയും വീട്ടിലേക്ക് ഫോൺ.'),
    (33.6, 35.6, 'അയ്യോ! എന്റെ ദൈവമേ!'),
    (37.7, 39.2, 'അവൻ ഇങ്ങോട്ട് വരട്ടെ…'),
    (41.5, 44.4, 'പൊറോട്ടയോ? ചൂടുണ്ടായിരുന്നോ?'),
    (46.6, 51.7, 'നിങ്ങളുടെ മോൻ ഹോസ്റ്റലിലേക്ക് പൊറോട്ടയും ബീഫും കടത്തി…'),
    (52.2, 56.2, 'ഇച്ചിരി പൊറോട്ടയും ബീഫും അല്ലേ അച്ചോ… വിട്ടുകള.'),
    (60.5, 64.2, 'അന്ന് മനസ്സിലായി… എന്റെ വീട്ടുകാരും എന്റെ ടീമിലാണെന്ന്.'),
    (69.8, 71.8, 'ഇത്തവണ… ബിരിയാണി?'),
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
    if fx.startswith('panel'):
        k = int(fx[-1]); m = np.full((H, 1, 1), .28, np.float32); a, b = [(0, 640), (640, 1275), (1275, H)][k]; m[a:b] = 1.0
        fr = fr * m
    if fx == 'joy': fr = np.clip(fr * 1.12 + .04, 0, 1)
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
    if kind == 'title':
        return shadowed([((540, 760), 'POROTTA', 170, CREAM), ((540, 900), 'HEIST', 170, ORANGE),
                         ((540, 1040), 'PART 3', 56, (235, 228, 214)), ((540, 1140), 'CAUGHT', 100, YEL)],
                        lambda d: d.rectangle([400, 975, 680, 980], fill=RED + (255,)))
    if kind == 'thomas':
        return shadowed([((540, 300), 'Fr. Thomas', 84, CREAM), ((540, 385), 'MAIN WARDEN', 46, YEL)])
    if kind == 'week':
        return shadowed([((540, 860), 'ഒരാഴ്ച കഴിഞ്ഞ്…', 80, CREAM), ((540, 1000), '4:30 PM', 120, YEL)])
    if kind == 'final':
        return shadowed([((540, 830), 'POROTTA', 165, CREAM), ((540, 975), 'HEIST', 165, ORANGE)],
                        lambda d: d.rectangle([380, 1060, 700, 1066], fill=RED + (255,)))
    return shadowed([((540, 560), 'നിങ്ങളുടെ ഹോസ്റ്റൽ / സ്കൂൾ /', 52, CREAM),                      ((540, 760), 'അടുത്ത സീരീസ്', 64, YEL), ((540, 850), 'നിങ്ങളുടെ കഥയാകാം', 64, YEL),
                     ((540, 1180), 'POROTTA HEIST', 70, ORANGE), ((540, 1260), 'THE END', 44, (235, 228, 214)),
                     ((540, 1830), 'Animation & Sound: Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', 28, (215, 210, 200))], dm_line)


def dm_line(d):
    t = 'കോളേജ് കഥ DM ചെയ്യൂ'; w = mixed_len(d, t, 52); mixed_text(d, 540 - w / 2, 640, t, 52, CREAM + (255,))


@functools.lru_cache(maxsize=None)
def waste_note():
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    note = Image.new('RGBA', (640, 300)); nd = ImageDraw.Draw(note)
    nd.rounded_rectangle([0, 0, 639, 299], 18, fill=(246, 238, 214, 250))
    for y in range(70, 300, 46): nd.line([20, y, 620, y], fill=(150, 180, 220, 150), width=2)
    T(nd, (320, 110), 'WASTE PLAN', 74, (40, 50, 90, 255))
    T(nd, (290, 210), 'ബാഗ് പുറത്ത്', 50, (30, 120, 60, 255)); T(nd, (505, 210), '✓', 56, (30, 120, 60, 255))
    note = note.rotate(-6, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(note, (200, 330)); return im


def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    fr = shot(i, t); t1 = SHOTS[i][1]
    if i + 1 < len(SHOTS) and t > t1 - XF:
        k = ease((t - (t1 - XF)) / XF); fr = fr * (1 - k) + shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .3: fr = fr + (1 - fr) * .5 * (1 - (t - h) / .3)
    if 5.0 <= t < 8.0: fr = over(fr, card('title'), ease((t - 5.1) / .3) * (1 - ease((t - 7.6) / .4)))
    if 23.4 <= t < 28.0: fr = over(fr, card('thomas'), ease((t - 23.4) / .3) * (1 - ease((t - 27.6) / .4)))
    if 64.6 <= t < 67.0: fr = over(fr, card('week'), ease((t - 64.7) / .3) * (1 - ease((t - 66.7) / .3)))
    if 67.6 <= t < 72.0: fr = over(fr, waste_note(), ease((t - 67.6) / .25) * (1 - ease((t - 71.7) / .3)))
    if 72.0 <= t < 80.0: fr = over(fr, card('final'), ease((t - 72.1) / .3) * (1 - ease((t - 79.6) / .4)))
    if t >= 80.0: fr = over(fr, card('cta'), ease((t - 80.1) / .6))
    for c0, c1, s in CAPS:
        if c0 <= t < c1: fr = over(fr, cap_layer(s), ease((t - c0) / .15) * (1 - ease((t - (c1 - .15)) / .15)))
    fr = fr * E.vign()
    if t > DUR - .8: fr = fr * max(0, (DUR - t) / .8)
    return np.clip(fr, 0, 1)


def phone(x):
    return sosfilt(butter(4, [300, 3400], 'bandpass', fs=SR, output='sos'), x, axis=0).astype(np.float32) * 1.6


def mix(out):
    n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); s = lambda k: f'{SFX}/{k}.mp3'
    put(buf, load(s('dundun')), 2.9, -4)
    put(buf, load(BED, 0, 8.0), 0.0, -20, 0, .5)
    put(buf, load(s('bass')), 0.0, -6)
    for c in (5.0, 18.6, 23.0, 45.0, 56.3, 64.6, 72.0): put(buf, load(s('whoosh')), c - .15, -9)
    for c in (37.0, 41.0, 67.0, 80.0): put(buf, load(s('tok')), c, -8)
    put(buf, load(s('bass')), 72.0, -8)
    put(buf, load(SONG, 0.0, 3.4), 4.9, -2, .02, .4)                 # "Porotta! Heist!"
    put(buf, load(BED, 0, 56.0), 8.0, -19, 1.0, 1.5)
    put(buf, load(s('sniff')), 12.0, -4)
    put(buf, load('/home/user/Countdown-/love-story/trial/audio/sfx/heartbeat.mp3', 0, 3.8), 13.0, -8, .3, .5)
    put(buf, load(s('cheer')), 18.6, -8, .05, .4); put(buf, load(s('scratch')), 22.3, -6)
    put(buf, load(s('dial')), 28.6, -6, .05, .3)
    for t0 in (32.9, 36.9, 40.9): put(buf, load(s('ring'), 0, 1.0), t0, -12, 0, .3)
    put(buf, load(s('ring'), 0, 1.6), 45.0, -6, 0, .3)
    put(buf, load(s('laugh')), 57.2, -16, .2, .6)
    put(buf, load(s('bell')), 64.6, -8, 0, .4); put(buf, load(s('bounce')), 67.2, -10)
    put(buf, load(SONG, 113.6, 16.0), 71.5, -3, .2, 2.0)              # final chorus: "വീട്ടിൽ വിളിച്ചു…"
    for name, t in VO:
        x = load(f'{AUD}/{name}.mp3')
        put(buf, phone(x) if name in PHONE else x, t, 0)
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

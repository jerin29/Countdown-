"""ONE SECOND (ഒരു സെക്കൻഡ്) · Part 1 "94 കിലോ", ~70 s, 1080x1920, 24 fps, Malayalam. A true story.
Hook: a stopwatch, "+00:01" -> title -> 2021 lockdown, the Army dream -> Unni and the academy -> Chechi's rice ->
the scale: 94 -> the first 5 km, last (animated) -> zero push-ups (animated) -> night, an alarm: "നാളെ… വീണ്ടും." -> end card.
Narrator = adult Aadhi (same voice as AGAIN). Usage: python3 one_second_p1.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

ROOT = '/home/user/Countdown-/specials/onesecond'
ART, AUD = f'{ROOT}/p1/art', f'{ROOT}/p1/audio'
SONG = f'{ROOT}/song/one-second-ml-v1.mp3'
OUT = f'{ROOT}/out/ONE_SECOND_p1_ml_9x16.mp4'
W, H, FPS, DUR = 1080, 1920, 24, 70.0
XF = .35
font, mlfont = E.font, E.mlfont
GOLD, CREAM, RED = (246, 196, 92), (250, 244, 232), (214, 40, 52)

SRC = {k: f'{ART}/p1_{k}.jpg' for k in ['watch', 'phone', 'unni', 'food', 'scale', 'run', 'pushup', 'fan']}
CLIPS = {'watch': f'{ART}/clip_watch.mp4', 'run': f'{ART}/clip_run.mp4', 'pushup': f'{ART}/clip_pushup.mp4'}

SHOTS = [
    (0.0, 4.6, 'clip:watch', (.5, .45, 1.0), (.5, .42, 1.12), ''),           # hook: the stopwatch
    (4.6, 9.0, 'watch', (.5, .42, 1.3), (.5, .42, 1.45), 'dark'),            # "ഒരു സെക്കൻഡ്." + title
    (9.0, 21.0, 'phone', (.45, .5, 1.0), (.55, .5, 1.35), ''),               # 2021, the Army dream
    (21.0, 27.2, 'unni', (.5, .5, 1.0), (.45, .45, 1.15), ''),               # Unni and the academy
    (27.2, 32.6, 'food', (.5, .5, 1.12), (.5, .45, 1.0), ''),                # Chechi's rice
    (32.6, 38.0, 'scale', (.5, .45, 1.0), (.52, .42, 1.4), ''),              # the scale: 94
    (38.0, 46.0, 'clip:run', (.5, .5, 1.0), (.5, .5, 1.05), ''),             # first 5 km, last
    (46.0, 54.0, 'clip:pushup', (.5, .5, 1.0), (.5, .55, 1.1), ''),          # zero push-ups
    (54.0, 63.0, 'fan', (.5, .5, 1.0), (.45, .55, 1.25), ''),                # night, the alarm
    (63.0, 70.0, 'run', (.5, .5, 1.15), (.5, .5, 1.3), 'end'),               # end card
]
CLIP_START = {}
FREEZES = {}
HITS = [1.2, 36.0]
CAPS = [
    (9.3, 17.0, '2021. ലോകം മുഴുവൻ വീട്ടിലിരുന്ന കാലം. എനിക്ക് ഒരേയൊരു സ്വപ്നം… ആർമി.'),
    (18.2, 19.8, 'എനിക്ക് ആർമിയിൽ കയറണം.'),
    (21.6, 26.4, 'അടുത്ത ആഴ്ച ഒരു അക്കാദമിയിൽ പോകാം. താമസവും ഫുഡും അവിടെത്തന്നെ.'),
    (27.8, 30.8, 'വയറു നിറച്ച് കഴിക്ക്, നാളെ മുതൽ ഓട്ടമാ.'),
    (33.2, 36.0, 'പക്ഷേ അന്ന് എന്റെ ഭാരം… തൊണ്ണൂറ്റിനാല് കിലോ.'),
    (39.0, 42.4, 'ആദ്യ ദിവസം. അഞ്ചു കിലോമീറ്റർ. ഞാൻ ഏറ്റവും അവസാനം.'),
    (50.3, 52.9, 'ഒരു പുഷ്-അപ്പ് പോലും എനിക്ക് പറ്റിയില്ല. പൂജ്യം.'),
    (56.5, 60.4, 'അന്ന് രാത്രി ഞാൻ ഒരു അലാറം വച്ചു. നാളെ… വീണ്ടും.'),
]
VO = [('n1', 4.8), ('n2', 9.3), ('a1', 18.2), ('u1', 21.6), ('c1', 27.8), ('n3', 33.2), ('n4', 39.0), ('n5', 50.3), ('n6', 56.5)]
RNG = np.random.default_rng(1)
DUST = []


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


@functools.lru_cache(maxsize=None)
def pic(k):
    im = cv2.imread(SRC[k])
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255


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


def view(src, cx, cy, z):
    sw, sh = W / z, H / z
    x0 = np.clip(cx * W - sw / 2, 0, W - sw); y0 = np.clip(cy * H - sh / 2, 0, H - sh)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def shot(i, t):
    t0, t1, k, a, b, fx = SHOTS[i]
    e = ease((t - t0) / (t1 - t0))
    cx, cy, z = [p + (q - p) * e for p, q in zip(a, b)]
    if fx == 'beat': z *= 1 + .01 * math.exp(-((t * 72 / 60) % 1) * 9)
    if k == 'black': return np.zeros((H, W, 3), np.float32)
    if k.startswith('clip:'):
        s = t - t0 + CLIP_START.get(k[5:], 0)
        if fx == 'freeze': s = min(s, FREEZES[k] - t0)
        src = clip_frame(k[5:], s) if os.path.exists(CLIPS[k[5:]]) else pic(k[5:])
    else:
        src = pic(k)
    fr = view(src, cx, cy, z)
    if fx == 'dark': fr = fr * .45
    if fx == 'day': fr = fr * np.float32([1.0, .97, .92])           # warm evening grade for "days pass"
    if fx == 'freeze' and t >= FREEZES.get(k, 1e9):                          # freeze: desaturate a little, slow zoom
        g = fr.mean(2, keepdims=True); fr = fr * .7 + g * .3; fr = view(fr, .5, .45, 1 + .03 * (t - FREEZES[k]))
    if False:
        o = fr.copy()
        for rx, ry, l, sp in DUST:
            x = int(rx * W); y = int(((ry + t * sp * 9) % 1) * H)
            cv2.line(o, (x, y), (x - 3, y + int(l * 14)), (.85, .85, .9), 1, cv2.LINE_AA)
        fr = fr + (o - fr) * .25
    return fr


def is_ml(c): return 'ഀ' <= c <= 'ൿ' or c in '‌‍'


def runs(s):
    out = []
    for c in s:
        m = is_ml(c) or (c == ' ' and out and out[-1][0])
        if out and out[-1][0] == m: out[-1][1] += c
        else: out.append([m, c])
    return out


def mixed_len(d, s, size, weight='Bold'):
    return sum(d.textlength(r, font=(mlfont(weight, size) if m else font(weight, size))) for m, r in runs(s))


def mixed_text(d, x, y, s, size, fill, weight='Bold'):
    """Malayalam with mlfont, everything else (digits, '…', '.', '?', '!') with Inter; x is the left edge, y the middle."""
    for m, r in runs(s):
        f = mlfont(weight, size) if m else font(weight, size)
        d.text((x, y), r, font=f, fill=fill, anchor='lm'); x += d.textlength(r, font=f)


def wrap(d, s, size, maxw):
    words, lines, cur = s.split(' '), [], ''
    for w in words:
        n = (cur + ' ' + w).strip()
        if mixed_len(d, n, size) <= maxw or not cur: cur = n
        else: lines.append(cur); cur = w
    return lines + [cur]


@functools.lru_cache(maxsize=None)
def cap_layer(s):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); size = 50
    lines = wrap(d, s, size, W - 160)
    y0 = 1500 - (len(lines) - 1) * 38
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for j, ln in enumerate(lines):
        x = (W - mixed_len(d, ln, size)) / 2; mixed_text(sd, x + 3, y0 + j * 76 + 4, ln, size, (0, 0, 0, 230))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    for j, ln in enumerate(lines):
        x = (W - mixed_len(d, ln, size)) / 2; mixed_text(d, x, y0 + j * 76, ln, size, (255, 255, 255, 255))
    return im


def ctext(d, y, s, size, fill, weight='Bold'):
    w = mixed_len(d, s, size, weight); mixed_text(d, (W - w) / 2, y, s, size, fill, weight)


@functools.lru_cache(maxsize=None)
def card(kind):
    if kind == 'hook':
        items = [(250, 'ഒരു യഥാർത്ഥ കഥ', 58, GOLD)]
    elif kind == 'sec':
        items = [(1250, '+00:01', 190, RED)]
    elif kind == 'one':
        items = [(960, 'ഒരു സെക്കൻഡ്.', 96, CREAM)]
    elif kind == 'title':
        items = [(760, 'ONE SECOND', 150, CREAM), (920, 'ഒരു സെക്കൻഡ്', 80, GOLD),
                 (1090, 'ഭാഗം 1', 58, (235, 228, 214)), (1200, '94 കിലോ', 104, CREAM)]
    elif kind == 'kg':
        items = [(560, '94', 260, RED), (740, 'കിലോ', 80, CREAM)]
    elif kind == 'zero':
        items = [(520, '0', 300, RED), (700, 'പുഷ്-അപ്പ്', 64, CREAM)]
    else:   # end card
        items = [(330, 'ONE SECOND', 140, CREAM), (480, 'ഒരു സെക്കൻഡ്', 70, GOLD),
                 (860, 'ഭാഗം 2 · ഓട്ടം', 84, CREAM), (980, 'നാളെ രാത്രി 9 മണിക്ക്', 60, GOLD),
                 (1450, 'ഒരു യഥാർത്ഥ കഥ', 62, CREAM), (1550, 'Kili Poyi Productions', 56, GOLD),
                 (1830, 'Animation & Sound by Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', 28, (215, 210, 200))]
    im = Image.new('RGBA', (W, H)); sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for y, t, sz, c in items: ctext(sd, y + 6, t, sz, (0, 0, 0, 230), 'Regular' if sz == 28 else 'Bold')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for y, t, sz, c in items: ctext(d, y, t, sz, c + (255,), 'Regular' if sz == 28 else 'Bold')
    if kind == 'title': d.rectangle([400, 1010, 680, 1015], fill=RED + (255,))
    if kind == 'end': d.rectangle([400, 1390, 680, 1395], fill=RED + (255,))
    return im


def over(fr, layer, a):
    L = np.asarray(layer).astype(np.float32) / 255; al = L[..., 3:4] * a
    return fr * (1 - al) + L[..., [2, 1, 0]] * al


def win(t, a, b, fi=.3, fo=.4): return ease((t - a) / fi) * (1 - ease((t - (b - fo)) / fo)) if a <= t < b else 0


def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    fr = shot(i, t); t1 = SHOTS[i][1]
    if i + 1 < len(SHOTS) and t > t1 - XF:
        k = ease((t - (t1 - XF)) / XF); fr = fr * (1 - k) + shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .35: fr = fr + (1 - fr) * .5 * (1 - (t - h) / .35)
    if t < 4.6: fr = over(fr, card('hook'), win(t, 0, 4.6, .3, .5))
    if 1.2 <= t < 4.6: fr = over(fr, card('sec'), win(t, 1.2, 4.6, .05, .5))
    if 4.6 <= t < 9.0: fr = fr * (1 - .6 * ease((t - 4.6) / .3))
    if 4.7 <= t < 6.2: fr = over(fr, card('one'), win(t, 4.7, 6.2, .2, .3))
    if 6.2 <= t < 9.0: fr = over(fr, card('title'), win(t, 6.2, 9.0, .4, .4))
    if 35.9 <= t < 38.2: fr = over(fr, card('kg'), win(t, 35.9, 38.2, .1, .4))
    if 52.9 <= t < 54.2: fr = over(fr, card('zero'), win(t, 52.9, 54.2, .1, .3))
    if t >= 63.0: fr = over(fr * (1 - .6 * ease((t - 63.0) / .6)), card('end'), ease((t - 63.2) / .7))
    for c0, c1, s in CAPS:
        if c0 <= t < c1: fr = over(fr, cap_layer(s), ease((t - c0) / .15) * (1 - ease((t - (c1 - .15)) / .15)))
    fr = fr * E.vign()
    if t > DUR - 1.0: fr = fr * max(0, (DUR - t) / 1.0)
    return np.clip(fr, 0, 1)


# ---------------- audio ----------------
SR = 44100


def load(p, ss=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def put(buf, x, t, db=0.0, fi=0.0, fo=0.0):
    x = x * (10 ** (db / 20)); n = len(x)
    if fi: x[:int(fi * SR)] *= np.linspace(0, 1, int(fi * SR))[:, None]
    if fo: x[-int(fo * SR):] *= np.linspace(1, 0, int(fo * SR))[:, None]
    s = int(t * SR); e = min(len(buf), s + n); buf[s:e] += x[:e - s]


def tone(f, d, amp=.3, harm=(1, .4, .2), att=.01, dec=None):
    tt = np.arange(int(d * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * (h + 1) * tt) for h, a in enumerate(harm))
    env = np.minimum(1, tt / att) * (np.exp(-tt / dec) if dec else 1)
    return np.repeat((y * env * amp)[:, None], 2, 1).astype(np.float32)


def thud(amp=.6):
    tt = np.arange(int(.35 * SR)) / SR
    y = np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) + RNG.normal(0, .25, len(tt)) * np.exp(-tt * 60)
    return np.repeat((y * amp)[:, None], 2, 1).astype(np.float32)


def pad(d):
    """Soft warm chord bed (Am F C G) under the story; very low in the mix."""
    tt = np.arange(int(d * SR)) / SR; y = np.zeros_like(tt)
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (130.8, 196.0, 261.6), (196.0, 246.9, 293.7)]
    L = 4.0
    for ci in range(int(d / L) + 1):
        s = int(ci * L * SR); e = min(len(tt), int((ci + 1.25) * L * SR))
        if s >= len(tt): break
        seg = tt[s:e] - tt[s]; env = np.minimum(1, seg / 1.2) * np.minimum(1, np.maximum(0, (L * 1.25 - seg)) / 1.2)
        for f in chords[ci % 4]:
            y[s:e] += (np.sin(2 * np.pi * f * seg) + .3 * np.sin(2 * np.pi * f * 2 * seg + .5)) * env * .08
    y = np.convolve(y, np.ones(40) / 40, 'same')
    return np.repeat(y[:, None], 2, 1).astype(np.float32)


def mix(out):
    n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); a = AUD
    put(buf, load(f'{a}/beep.mp3'), 1.15, -4, .0, .3)                               # the stopwatch stops
    put(buf, load(f'{a}/heart.mp3'), 1.6, -6, .0, .5)
    put(buf, thud(.5), 4.6, -4)
    put(buf, load(SONG, 0.0, 27.0), 6.0, -10, .3, 2.5)                              # ticking intro, verse 1
    put(buf, load(f'{a}/night.mp3'), 9.0, -18, 1.0, 1.5)
    put(buf, load(f'{a}/dinner.mp3'), 27.2, -16, .4, 1.0)
    put(buf, load(f'{a}/heart.mp3'), 32.8, -7, .05, .6)                             # the scale
    put(buf, load(f'{a}/scale.mp3'), 33.0, -8, .02, .4)
    put(buf, thud(.55), 36.0, -4)
    put(buf, load(SONG, 16.0, 16.5), 38.0, -14, .8, 1.5)                            # verse under run + push-up
    put(buf, load(f'{a}/runbreath.mp3'), 38.0, -12, .3, .8)
    put(buf, load(f'{a}/pushup.mp3'), 48.6, -9, .05, .6)
    put(buf, thud(.4), 52.9, -6)
    put(buf, load(f'{a}/fan.mp3'), 54.0, -16, .8, 1.0)
    put(buf, load(SONG, 148.0, 11.0), 54.5, -8, .5, 1.5)                            # ticking outro at night
    put(buf, load(SONG, 44.0, DUR - 62.8), 62.8, -6, .3, 2.0)                       # chorus "ഒരു സെക്കൻഡ്" on the end card
    for name, t in VO: put(buf, load(f'{a}/{name}.mp3'), t, 0)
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

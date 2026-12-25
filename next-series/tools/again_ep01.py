"""AGAIN (വീണ്ടും) · Episode 1 "പന്ത്" (The Ball), ~84 s, 1080x1920, 24 fps, Malayalam.
Flash-forward on the state-match bench (animated) -> title -> 2017, new school, watching the seniors train ->
asks the sir (Rajan sir in v2) -> Amma says no (v1; v2: parents are fine with it), Pappa (from behind only) stays silent -> night, handball videos -> 6 AM, seniors laugh ->
first time holding the ball -> first jump shot (animated), freeze, "Again!".
Usage: python3 again_ep01.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

ROOT = '/home/user/Countdown-/next-series'
ART, POSTER, AUD = f'{ROOT}/ep01/art', f'{ROOT}/poster', f'{ROOT}/ep01/audio'
SONG = f'{ROOT}/song/again-ml-v1_master.mp3'
OUT = f'{ROOT}/out/AGAIN_ep01_ml_9x16.mp4'
W, H, FPS, DUR = 1080, 1920, 24, 84.0
XF = .35
font, mlfont = E.font, E.mlfont
GOLD, CREAM, RED = (246, 196, 92), (250, 244, 232), (214, 40, 52)

SRC = {'edge': f'{POSTER}/g_edge.jpg', 'A': f'{POSTER}/art_jump.jpg', 'ask': f'{ART}/e1_ask.jpg', 'amma': f'{ART}/e1_amma.jpg',
       'pappa': f'{ART}/e1_pappa.jpg', 'night': f'{ART}/e1_night.jpg', 'mist': f'{ART}/e1_mist.jpg', 'hands': f'{ART}/e1_hands.jpg',
       'jump': f'{ART}/e1_jump.jpg'}
CLIPS = {'hook': f'{ART}/clip_hook.mp4', 'cliff': f'{ART}/clip_jump.mp4', 'wide': f'{ART}/clip_wide.mp4',
         'alarm': f'{ART}/clip_alarm.mp4', 'mist': f'{ART}/clip_mist.mp4'}   # v2: wide first day, real 5:40 AM, animated mist

# (t0, t1, source, (cx, cy, z) start, (cx, cy, z) end, fx)   source 'clip:<k>' plays an animated clip (then holds its last frame)
SHOTS = [
    (0.0, 6.4, 'clip:hook', (.5, .5, 1.0), (.5, .5, 1.08), 'beat'),
    (6.4, 9.4, 'A', (.5, .35, 1.3), (.5, .4, 1.1), 'dark'),               # title card over the jump art
    (9.4, 16.5, 'clip:wide', (.5, .5, 1.0), (.5, .5, 1.03), ''),          # 2017, new school (v2: wide animated)
    (16.5, 22.5, 'edge', (.3, .3, 1.9), (.32, .3, 2.2), 'rain'),           # his face, watching
    (22.5, 24.2, 'edge', (.75, .55, 2.0), (.72, .55, 2.15), 'day'),         # days pass: the seniors
    (24.2, 25.9, 'edge', (.3, .55, 1.5), (.3, .52, 1.62), 'day'),           # bag on his shoulder
    (25.9, 27.6, 'edge', (.5, .5, 1.1), (.5, .5, 1.2), 'day'),
    (27.6, 32.6, 'ask', (.3, .4, 1.5), (.3, .38, 1.65), ''),               # "സാർ… എനിക്കും…"
    (32.6, 38.2, 'ask', (.68, .35, 1.5), (.62, .4, 1.25), ''),             # sir answers
    (38.2, 43.6, 'amma', (.62, .45, 1.25), (.55, .42, 1.1), ''),
    (43.6, 48.0, 'pappa', (.5, .5, 1.0), (.5, .55, 1.12), ''),             # silent, turns a page
    (48.0, 55.0, 'night', (.5, .55, 1.15), (.5, .55, 1.35), ''),
    (55.0, 58.6, 'clip:alarm', (.5, .5, 1.0), (.5, .5, 1.03), ''),         # 5:40 AM (v2: real shot, animated)
    (58.6, 65.0, 'clip:mist', (.5, .5, 1.0), (.5, .5, 1.04), ''),          # seniors laugh (v2: animated)
    (65.0, 73.0, 'hands', (.5, .5, 1.0), (.5, .52, 1.2), ''),
    (73.0, 79.0, 'clip:cliff', (.5, .5, 1.0), (.5, .5, 1.0), 'freeze'),     # first jump shot -> freeze
    (79.0, 84.0, 'jump', (.5, .5, 1.0), (.5, .5, 1.04), 'end'),
]
CLIP_START = {'alarm': 2.8}   # start this clip later, so the 3.6 s shot shows him waking and turning to the window
FREEZE_AT = 75.7          # the cliffhanger freezes here (top of the jump, before the clip goes odd)
HITS = [6.4, 75.7]        # white flashes
CAPS = [  # (t0, t1, text)  on-screen subtitles, from the voice lines
    (.5, 2.2, 'ഞാൻ കളിക്കാത്ത ഒരു കളിയുണ്ട്.'),
    (2.6, 5.6, 'പക്ഷേ ആ കഥ തുടങ്ങുന്നത്… ഇവിടെ നിന്നാണ്.'),
    (10.0, 15.6, '2017. പുതിയ സ്കൂൾ. പുതിയ നാട്. ആരെയും അറിയില്ല.'),
    (16.9, 21.3, 'അവർ കളിക്കുന്നത് കണ്ടപ്പോൾ… എന്തോ ഒന്ന് എന്നെ അവിടെ പിടിച്ചു നിർത്തി.'),
    (23.4, 26.2, 'എല്ലാ വൈകുന്നേരവും… ഞാൻ അവിടെ തന്നെ നിന്നു.'),
    (28.0, 31.1, 'സാർ… എനിക്കും ടീമിൽ ചേരാൻ പറ്റുമോ?'),
    (31.4, 32.8, 'മുമ്പ് കളിച്ചിട്ടുണ്ടോ?'),
    (33.0, 35.5, 'ഇല്ല സാർ… പക്ഷേ പഠിക്കാം.'),
    (35.8, 38.0, 'നാളെ രാവിലെ ആറു മണിക്ക് ഗ്രൗണ്ടിൽ വാ.'),
    (38.8, 42.9, 'ഹാൻഡ്ബോളോ? അതൊക്കെ എന്തിനാ? മര്യാദയ്ക്ക് പഠിക്ക്.'),
    (48.6, 51.7, 'അന്ന് വരെ ആ കളിയുടെ പേര് പോലും ഞാൻ ശരിക്ക് കേട്ടിട്ടില്ല.'),
    (59.0, 61.2, 'ഇവനോ? ഇവൻ എന്ത് കളിക്കാനാ!'),
    (65.3, 67.6, 'ഗോളിലേക്ക് എറിഞ്ഞോ.'),
    (68.2, 71.1, 'ആ പന്ത് കയ്യിൽ കിട്ടിയപ്പോൾ… എന്തോ ഒന്ന് തുടങ്ങി.'),
]
VO = [('n1', .5), ('n2', 2.6), ('n3', 10.0), ('n4', 16.9), ('n5', 23.4), ('a1', 28.0), ('m1', 31.4), ('a2', 33.0), ('m2', 35.8),
      ('am1', 38.8), ('n6', 48.6), ('s1', 59.0), ('m3', 65.3), ('n7', 68.2)]
RNG = np.random.default_rng(23)
DUST = [(RNG.random(), RNG.random(), 1 + RNG.random() * 2.5, .02 + RNG.random() * .05) for _ in range(90)]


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
        if fx == 'freeze': s = min(s, FREEZE_AT - t0)
        src = clip_frame(k[5:], s) if os.path.exists(CLIPS[k[5:]]) else pic({'clip:cliff': 'jump', 'clip:mist': 'mist'}.get(k, 'A'))
    else:
        src = pic(k)
    fr = view(src, cx, cy, z)
    if fx == 'dark': fr = fr * .45
    if fx == 'day': fr = fr * np.float32([1.0, .97, .92])           # warm evening grade for "days pass"
    if fx == 'freeze' and t >= FREEZE_AT:                          # freeze: desaturate a little, slow zoom
        g = fr.mean(2, keepdims=True); fr = fr * .7 + g * .3; fr = view(fr, .5, .45, 1 + .03 * (t - FREEZE_AT))
    if fx == 'rain':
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


@functools.lru_cache(maxsize=None)
def card(kind):
    im = Image.new('RGBA', (W, H)); sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    if kind == 'hook':      # first-seconds hook text at the top
        items = [((540, 250), 'ഒരു യഥാർത്ഥ കഥ', mlfont('Bold', 58), GOLD), ((540, 335), '#23', font('Bold', 52), CREAM)]
    elif kind == 'title':
        items = [((540, 820), 'AGAIN', font('Bold', 230), CREAM), ((540, 990), 'വീണ്ടും', mlfont('Bold', 74), GOLD),
                 ((540, 1120), 'എപ്പിസോഡ് 1', mlfont('Bold', 56), (235, 228, 214)), ((540, 1210), 'പന്ത്', mlfont('Bold', 96), CREAM)]
    elif kind == 'alarm':
        items = [((540, 900), '5:40 AM', font('Bold', 170), CREAM), ((540, 1060), 'നാളെ രാവിലെ', mlfont('Bold', 54), GOLD)]
    else:                   # end card
        items = [((540, 330), 'AGAIN', font('Bold', 210), CREAM), ((540, 490), 'വീണ്ടും', mlfont('Bold', 70), GOLD),
                 ((540, 1430), 'എപ്പിസോഡ് 1  ', mlfont('Bold', 54), (240, 234, 222)), ((540, 1530), 'പന്ത്', mlfont('Bold', 90), CREAM),
                 ((540, 1660), 'തുടരും…', mlfont('Bold', 56), GOLD),
                 ((540, 1830), 'Animation & Sound by Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', font('Regular', 28), (215, 210, 200))]
    for xy, t, f, c in items: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 220), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for xy, t, f, c in items:
        if t == 'തുടരും…':     # '…' is not in the Malayalam font
            w = mixed_len(d, t, 56); mixed_text(d, xy[0] - w / 2, xy[1], t, 56, c + (255,))
        else: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    if kind == 'title': d.rectangle([400, 1060, 680, 1065], fill=RED + (255,))
    if kind == 'end': d.rectangle([400, 1370, 680, 1375], fill=RED + (255,))
    return im


def over(fr, layer, a):
    L = np.asarray(layer).astype(np.float32) / 255; al = L[..., 3:4] * a
    return fr * (1 - al) + L[..., [2, 1, 0]] * al


def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    fr = shot(i, t); t1 = SHOTS[i][1]
    if i + 1 < len(SHOTS) and t > t1 - XF and SHOTS[i + 1][2] != 'black' and SHOTS[i][2] != 'black':
        k = ease((t - (t1 - XF)) / XF); fr = fr * (1 - k) + shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .35: fr = fr + (1 - fr) * .55 * (1 - (t - h) / .35)
    if t < 5.8: fr = over(fr, card('hook'), ease(t / .3) * (1 - ease((t - 5.3) / .5)))
    if 6.4 <= t < 9.4: fr = over(fr, card('title'), ease((t - 6.5) / .5) * (1 - ease((t - 9.0) / .4)))
    if t >= 79.0: fr = over(fr * (1 - .5 * ease((t - 79.0) / 1.0)), card('end'), ease((t - 79.2) / .9))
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
    n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); sfx = f'{AUD}/sfx'
    hs = '/home/user/Countdown-/horror-series/season2/audio/sfx_el'
    # hook: crowd + heartbeat, whistle on the freeze
    put(buf, load(f'{hs}/crowd_murmur.mp3', 0, 6.4), 0, -14, .3, .6)
    put(buf, load('/home/user/Countdown-/love-story/trial/audio/sfx/heartbeat.mp3', 0, 6.0), 0, -8, .2, .5)
    put(buf, load(f'{sfx}/whistle.mp3'), 5.6, -4)
    # title: the "Again, again" chorus hit of the song
    put(buf, load(SONG, 55.5, 3.4), 6.4, -3, .05, .6)
    # story bed
    put(buf, pad(63.6), 9.4, -10, 1.5, 1.5)
    put(buf, load('/home/user/Countdown-/love-story/trial/audio/sfx/rain.mp3', 0, 13.5), 9.4, -12, 1.0, 1.5)
    put(buf, load(f'{sfx}/whistle.mp3'), 17.6, -14)
    for k, t in enumerate([18.3, 19.4, 20.6, 22.9, 24.6, 26.2]): put(buf, thud(.35 if k < 3 else .25), t, -6)    # ball bouncing far away
    put(buf, load(f'{sfx}/whistle.mp3'), 25.0, -16)
    for t in [51.9, 52.8, 53.6, 54.3]: put(buf, thud(.3), t, -4)                    # the sock against the wall
    for k in range(6): put(buf, tone(1900, .12, .25, (1,), .002), 55.05 + k * .4, -6)  # alarm
    put(buf, load(f'{sfx}/birds.mp3'), 57.2, -10, .6, 1.0)
    put(buf, load(f'{sfx}/laugh.mp3'), 60.6, -7, .05, .4)
    put(buf, thud(.5), 66.9, -3)                                                    # the ball lands in his hands
    # cliffhanger: the chorus rises, whistle + hit on the freeze, song carries the end card
    put(buf, load(SONG, 40.5, 43.5 - 40.5 + DUR - 73.0), 71.5, -4, 1.5, 1.2)
    put(buf, load(f'{sfx}/whistle.mp3'), FREEZE_AT - .05, -3)
    for name, t in VO: put(buf, load(f'{AUD}/{name}.mp3'), t, 0)
    # duck the music under voices: simple, the voices are already on top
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

"""AGAIN (വീണ്ടും) · Episode 6, the finale "Again", ~92 s, 1080x1920, 24 fps, Malayalam.
Hook: a ball rolls to his feet at dawn (animated) -> title -> five boys turn up -> his own cool-down circle ("ഇതാണോ ഓട്ടം?") ->
the junior at the fence (animated; mirrors Ep1) -> the girls' team, both teams practising (animated) -> team photo ->
today: strangers on the same court -> still running -> today's mirror, "ടോണി calling" -> AGAIN card -> comment CTA -> credits.
Usage: python3 again_ep06.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

ROOT = '/home/user/Countdown-/next-series'
ART, AUD, POSTER = f'{ROOT}/ep06/art', f'{ROOT}/ep06/audio', f'{ROOT}/poster'
SONG = f'{ROOT}/song/again-ml-v1_master.mp3'
OUT = f'{ROOT}/out/AGAIN_ep06_ml_9x16.mp4'
W, H, FPS, DUR = 1080, 1920, 24, 92.0
XF = .35
font, mlfont = E.font, E.mlfont
GOLD, CREAM, RED = (246, 196, 92), (250, 244, 232), (214, 40, 52)
EP_NO, EP_NAME, NEXT_NO, NEXT_NAME = '6', 'ഫിനാലെ', '', ''

SRC = {k: f'{ART}/e6_{k}.jpg' for k in ['dawn', 'five', 'circle', 'junior', 'teams', 'photo', 'today', 'road', 'mirror']}
CLIPS = {'dawn': f'{ART}/clip_dawn.mp4', 'junior': f'{ART}/clip_junior.mp4', 'teams': f'{ART}/clip_teams.mp4'}

SHOTS = [
    (0.0, 5.0, 'clip:dawn', (.5, .5, 1.0), (.5, .55, 1.06), ''),             # hook: a ball rolls to his feet
    (5.0, 8.0, 'photo', (.5, .5, 1.3), (.5, .5, 1.15), 'dark'),              # title
    (8.0, 16.0, 'five', (.5, .5, 1.05), (.55, .45, 1.25), ''),               # five boys turned up
    (16.0, 23.0, 'circle', (.5, .45, 1.15), (.5, .4, 1.0), ''),              # his own cool-down circle
    (23.0, 34.0, 'clip:junior', (.5, .5, 1.0), (.5, .5, 1.08), ''),          # the junior at the fence
    (34.0, 37.5, 'teams', (.45, .45, 1.6), (.45, .42, 1.75), ''),            # "നാളെ നാലു മണിക്ക് ഗ്രൗണ്ടിൽ വാ."
    (37.5, 46.0, 'clip:teams', (.5, .5, 1.0), (.5, .5, 1.06), ''),           # both teams practising
    (46.0, 52.0, 'photo', (.5, .5, 1.25), (.5, .5, 1.0), ''),                # team photo, Vinod sir in the middle
    (52.0, 60.0, 'today', (.5, .5, 1.0), (.6, .45, 1.3), ''),                # today: strangers on his court
    (60.0, 65.0, 'road', (.5, .5, 1.05), (.5, .45, 1.2), ''),                # still running
    (65.0, 76.0, 'mirror', (.55, .45, 1.0), (.55, .35, 1.55), ''),           # today's mirror
    (76.0, 92.0, 'photo', (.5, .5, 1.1), (.5, .5, 1.25), 'end'),             # AGAIN card -> CTA -> credits
]
CLIP_START = {}
FREEZES = {}
HITS = [76.0]
CAPS = [
    (.6, 4.8, 'എല്ലാം തുടങ്ങിയത് ഒരു പന്തിൽ നിന്നാണ്. വീണ്ടും.'),
    (8.3, 15.2, 'ടീം ഇല്ല. കോർട്ട് ഇല്ല. പക്ഷേ നാലു മണിക്ക്… അഞ്ചു പേർ വന്നു.'),
    (17.0, 19.6, 'ഇതാണോ ഓട്ടം?'),
    (26.5, 29.5, 'ചേട്ടാ… എനിക്കും ചേരാമോ?'),
    (29.8, 31.4, 'മുമ്പ് കളിച്ചിട്ടുണ്ടോ?'),
    (31.6, 33.6, 'ഇല്ല… പക്ഷേ പഠിക്കാം.'),
    (34.2, 37.2, 'നാളെ നാലു മണിക്ക് ഗ്രൗണ്ടിൽ വാ.'),
    (52.5, 58.5, 'ഇന്നും ആ ടീം ഉണ്ട്. ഞാൻ അറിയാത്ത കുട്ടികൾ ഇപ്പോൾ അവിടെ കളിക്കുന്നു.'),
    (60.5, 63.4, 'ഞാൻ ഇപ്പോഴും ഓടുന്നു. പുതിയ ലക്ഷ്യങ്ങളിലേക്ക്.'),
    (69.0, 75.8, 'ഇത് ഒന്നിന്റെയും അവസാനമല്ല… എല്ലാത്തിനും തുടക്കമാണ്.'),
]
VO = [('n1', .6), ('n2', 8.3), ('a1', 17.0), ('j1', 26.5), ('a2', 29.8), ('j2', 31.6), ('a3', 34.2), ('n3', 52.5), ('n4', 60.5), ('n5', 69.0)]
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
        if fx == 'freeze': s = min(s, FREEZES[k] - t0)
        src = clip_frame(k[5:], s) if os.path.exists(CLIPS[k[5:]]) else pic(k[5:])
    else:
        src = pic(k)
    fr = view(src, cx, cy, z)
    if fx == 'dark': fr = fr * .45
    if fx == 'day': fr = fr * np.float32([1.0, .97, .92])           # warm evening grade for "days pass"
    if fx == 'freeze' and t >= FREEZES.get(k, 1e9):                          # freeze: desaturate a little, slow zoom
        g = fr.mean(2, keepdims=True); fr = fr * .7 + g * .3; fr = view(fr, .5, .45, 1 + .03 * (t - FREEZES[k]))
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
                 ((540, 1120), f'എപ്പിസോഡ് {EP_NO}', mlfont('Bold', 56), (235, 228, 214)), ((540, 1210), EP_NAME, mlfont('Bold', 96), CREAM)]
    elif kind == 'alarm':
        items = [((540, 900), '5:40 AM', font('Bold', 170), CREAM), ((540, 1060), 'നാളെ രാവിലെ', mlfont('Bold', 54), GOLD)]
    elif kind == 'final':
        items = [((540, 820), 'AGAIN', font('Bold', 250), CREAM), ((540, 1000), 'വീണ്ടും', mlfont('Bold', 84), GOLD),
                 ((540, 1150), '#23', font('Bold', 70), CREAM)]
    elif kind == 'cta':
        items = [((540, 820), 'നിങ്ങൾ വീണ്ടും എഴുന്നേറ്റ', mlfont('Bold', 62), CREAM), ((540, 920), 'ഒരു നിമിഷം ഉണ്ടോ?', mlfont('Bold', 62), CREAM),
                 ((540, 1060), 'കമന്റിൽ പറയൂ', mlfont('Bold', 60), GOLD)]
    else:                   # end card (finale: no next episode)
        items = [((540, 330), 'AGAIN', font('Bold', 210), CREAM), ((540, 490), 'വീണ്ടും', mlfont('Bold', 70), GOLD),
                 ((540, 1450), 'ഒരു യഥാർത്ഥ കഥ', mlfont('Bold', 62), CREAM), ((540, 1550), 'Kili Poyi Productions', font('Bold', 56), GOLD),
                 ((540, 1830), 'Animation & Sound by Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', font('Regular', 28), (215, 210, 200))]
    for xy, t, f, c in items: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 220), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for xy, t, f, c in items:
        if t == 'തുടരും…':     # '…' is not in the Malayalam font
            w = mixed_len(d, t, 56); mixed_text(d, xy[0] - w / 2, xy[1], t, 56, c + (255,))
        else: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    if kind == 'title': d.rectangle([400, 1060, 680, 1065], fill=RED + (255,))
    if kind in ('end', 'final'): d.rectangle([400, 1390, 680, 1395] if kind == 'end' else [400, 1075, 680, 1080], fill=RED + (255,))
    return im


@functools.lru_cache(maxsize=None)
def call_layer():
    """Today's phone: 'ടോണി calling' and the tag under it."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); size = 62; t1 = 'ടോണി calling'
    w = mixed_len(d, t1, size); x0 = (W - w) / 2
    d.rounded_rectangle([x0 - 46, 250, x0 + w + 46, 366], 30, fill=(8, 20, 40, 200), outline=(120, 180, 255, 255), width=3)
    mixed_text(d, x0, 308, t1, size, (190, 225, 255, 255))
    t2 = 'ടോണി · ഇന്നും ബെസ്റ്റ് ഫ്രണ്ട്'; w2 = mixed_len(d, t2, 44); mixed_text(d, (W - w2) / 2, 430, t2, 44, GOLD + (255,))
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
    if t < 4.6: fr = over(fr, card('hook'), ease(t / .3) * (1 - ease((t - 4.1) / .5)))
    if 5.0 <= t < 8.0: fr = over(fr, card('title'), ease((t - 5.1) / .5) * (1 - ease((t - 7.6) / .4)))
    if 65.3 <= t < 69.2: fr = over(fr, call_layer(), ease((t - 65.3) / .3) * (1 - ease((t - 68.8) / .4)))
    if 76.0 <= t < 82.0: fr = over(fr * (1 - .55 * ease((t - 76.0) / .5)), card('final'), ease((t - 76.1) / .5) * (1 - ease((t - 81.6) / .4)))
    if 82.0 <= t < 87.5: fr = over(fr * .4, card('cta'), ease((t - 82.0) / .5) * (1 - ease((t - 87.1) / .4)))
    if t >= 87.5: fr = over(fr * (1 - .5 * ease((t - 87.5) / .6)), card('end'), ease((t - 87.6) / .7))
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
    put(buf, load(f'{sfx}/roll.mp3'), 0, -8, .2, .6)                             # hook: the ball rolls
    put(buf, load(SONG, 55.5, 3.0), 5.0, -5, .05, .6)                             # title hit
    put(buf, load(SONG, 64.0, 15.0), 8.0, -14, 1.0, 1.5)                          # bench verse, now hopeful
    put(buf, load(f'{sfx}/laugh.mp3'), 19.4, -9, .05, .5)
    put(buf, pad(14.0), 23.0, -16, 1.5, 1.5)                                      # the junior
    put(buf, load(SONG, 140.0, 22.0), 37.5, -9, .4, 3.0)                          # final chorus: practice, photo, today
    put(buf, pad(18.0), 58.0, -14, 2.0, 2.0)                                      # today, still running, the mirror
    put(buf, load(SONG, 96.0, 12.0), 63.5, -14, 2.0, 1.5)
    put(buf, load(f'{sfx}/practice.mp3'), 37.5, -12, .3, 1.0)
    put(buf, load(f'{sfx}/shutter.mp3'), 47.2, -4, .01, .2)
    put(buf, load(f'{sfx}/ringmodern.mp3'), 65.2, -8, .05, .6)                    # today's phone
    put(buf, load(SONG, 158.8, DUR - 75.5), 75.5, -4, .3, 2.0)                    # "Again! Again!" to the end
    put(buf, thud(.6), 76.0, -3)
    for name, t in VO: put(buf, load(f'{AUD}/{name}.mp3'), t, 0)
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

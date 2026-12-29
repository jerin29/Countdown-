"""JUST ONE SMALL FEE teaser reel (1080x1920, 24 fps, 23.7 s) over the v2 hook cut (song 1:35 → end).
0–7.75 s: animated first-look clip + bridge line; 7.75 s: beat drop → still art push + chorus lyric captions
(one line per 2 bars, ~3.43 s at 140 BPM); 20 s: title card overlay."""
import subprocess, math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E
R = '/home/user/Countdown-/specials/fee'
W, H, FPS = 1080, 1920, 24
AUD = f'{R}/music/JUST_ONE_SMALL_FEE_v2_hook_cut_0135.mp3'
DUR = 23.7
DROP = 7.75
BAR2 = 60 / 140 * 8          # two bars
GREEN, CREAM = (110, 245, 150), (240, 238, 228)
LINES = [  # (start, end, main, echo)
    (0.9, DROP, 'ഇനി എന്റെ ഊഴം', None),
    (DROP, DROP + BAR2, 'ഒരു ചെറിയ ഫീസ്', 'ഫീസ്!'),
    (DROP + BAR2, DROP + 2 * BAR2, 'ഒരു വലിയ ചതി', 'ചതി!'),
    (DROP + 2 * BAR2, DROP + 3 * BAR2, 'ഫീസ് ചോദിച്ചാൽ,\nഫോൺ കട്ട് ചെയ്യ്', None),
    (DROP + 3 * BAR2, 20.3, 'ഇനി ആരും വീഴല്ലേ', None),
]
TITLE_AT = 20.0
NOLYRICS = '--nolyrics' in sys.argv
if NOLYRICS:
    LINES = []

# sources
cap = cv2.VideoCapture(f'{R}/clips/fee_firstlook_raw.mp4')
clip = []
while True:
    ok, f = cap.read()
    if not ok: break
    clip.append(f)
cfps = 24.0
art = clip[-1]  # last clip frame: scammer faces revealed
overlay = Image.open(f'{R}/art/fee_title_overlay.png').convert('RGBA')


def fit(img, scale=1.0, dx=0, dy=0):
    h, w = img.shape[:2]
    s = max(W / w, H / h) * scale
    r = cv2.resize(img, (round(w * s), round(h * s)), interpolation=cv2.INTER_LINEAR)
    x0 = (r.shape[1] - W) // 2 + int(dx); y0 = (r.shape[0] - H) // 2 + int(dy)
    x0 = max(0, min(r.shape[1] - W, x0)); y0 = max(0, min(r.shape[0] - H, y0))
    return r[y0:y0 + H, x0:x0 + W]


cache = {}
def caption(text, echo, size):
    key = (text, echo, size)
    if key in cache: return cache[key]
    im = Image.new('RGBA', (W, H)); f = E.mlfont('Bold', size)
    d = ImageDraw.Draw(im)
    y = 1420
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    gl = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(gl)
    for layer, fill in ((sd, (0, 0, 0, 240)), (gd, (60, 220, 120, 170)), (d, CREAM + (255,))):
        off = 5 if layer is sd else 0
        layer.multiline_text((W / 2 + off, y + off), text, font=f, fill=fill, anchor='mm', align='center', spacing=18)
        if echo:
            layer.text((W / 2 + off, y + 150 + off + (60 if '\n' in text else 0)), f'({echo})',
                       font=E.mlfont('Bold', int(size * .8)), fill=fill if layer is not d else GREEN + (255,), anchor='mm')
    out = Image.new('RGBA', (W, H))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(im)
    cache[key] = np.array(out)
    return cache[key]


grad = np.zeros((H, W, 1), np.float32)
grad[:, :, 0] = np.clip((np.arange(H)[:, None] - 1100) / 500, 0, 1) * 0.75


def frame(t):
    if t < DROP:
        img = fit(clip[min(len(clip) - 1, int(t * cfps))]).astype(np.float32)
    else:
        k = (t - DROP) / (DUR - DROP)
        beat = (t - DROP) / (60 / 140) % 1
        punch = 1 + 0.025 * math.exp(-beat * 6)
        sx = 9 * math.exp(-beat * 8) * math.sin((t - DROP) * 90)
        img = fit(art, (1.0 + 0.06 * k) * punch, sx, -30 * k).astype(np.float32)
        img *= 0.85 + 0.15 * math.exp(-beat * 5)                       # beat flicker
        img[:, :, 1] *= 1.0 + 0.10 * math.exp(-beat * 5)               # green pulse
        fl = math.exp(-(t - DROP) * 5)                                   # white flash on drop
        img = img * (1 - fl) + 255 * fl
    img = img * (1 - grad)
    bgr = np.clip(img, 0, 255).astype(np.uint8)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    for a, b, txt, echo in LINES:
        if a <= t < b:
            al = min(1, (t - a) / 0.15) * min(1, (b - t) / 0.2)
            pop = 1 + 0.12 * math.exp(-(t - a) * 10)
            c = caption(txt, echo, int(84 * (1 if '\n' not in txt else .82)))
            if pop > 1.005:
                ci = Image.fromarray(c); s = pop
                ci = ci.resize((int(W * s), int(H * s)))
                x0 = (ci.width - W) // 2; y0 = int(1420 * s - 1420)
                c = np.array(ci.crop((x0, y0, x0 + W, y0 + H)))
            m = c[:, :, 3:4].astype(np.float32) / 255 * al
            rgb = rgb * (1 - m) + c[:, :, :3] * m
    if t >= TITLE_AT:
        al = min(1, (t - TITLE_AT) / 0.8)
        o = np.array(overlay).astype(np.float32)
        m = o[:, :, 3:4] / 255 * al
        rgb = rgb * (1 - m) + o[:, :, :3] * m
    return np.clip(rgb, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--sheet':
        ts = [2, 7.9, 9, 12, 16, 19, 22.5]
        Image.fromarray(np.hstack([cv2.resize(frame(t), (270, 480)) for t in ts])).save(sys.argv[2]); sys.exit()
    out = f'{R}/clips/JUST_ONE_SMALL_FEE_teaser' + ('_nolyrics' if NOLYRICS else '') + '.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', AUD, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'afade=out:st=22.2:d=1.5', '-t', str(DUR),
                          '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(out)

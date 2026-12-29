"""POROTTA HEIST · Part 1 "പ്ലാൻ", ~85 s, 1080x1920, 24 fps, Malayalam.
Usage: python3 heist_part1.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools'); sys.path.insert(0, '/home/user/Countdown-/next-series/tools')
import ep01 as E
from again_ep01 import ease, view, mixed_len, mixed_text, cap_layer, over, load, put, SR

ROOT = '/home/user/Countdown-/specials/heist'
ART, AUD, SFX = f'{ROOT}/art', f'{ROOT}/audio/p1', f'{ROOT}/audio/sfx'
SONG = '/home/user/Countdown-/specials/song/porotta-heist-v4-kerala.mp3'
BED = f'{ROOT}/audio/bed.mp3'
OUT = f'{ROOT}/out/POROTTA_HEIST_part1_ml_9x16.mp4'
W, H, FPS, DUR = 1080, 1920, 24, 85.0
XF = .3
font, mlfont = E.font, E.mlfont
CREAM, ORANGE, RED, YEL = (252, 244, 228), (255, 150, 40), (226, 44, 52), (255, 214, 90)

SRC = {k: f'{ART}/{k}.jpg' for k in ['feast', 'mess_tony', 'kunjan_cams', 'room_meeting', 'gang_ref', 'court_handover', 'jojo_shadow']}
CLIPS = {'feast': f'{ART}/clip_feast.mp4', 'handover': f'{ART}/clip_handover.mp4'}

# (t0, t1, source, (cx, cy, z) start, (cx, cy, z) end, fx)
SHOTS = [
    (0.0, 5.5, 'clip:feast', (.5, .5, 1.0), (.5, .5, 1.06), ''),
    (5.5, 8.6, 'feast', (.5, .5, 1.15), (.5, .5, 1.05), 'dark'),          # title card
    (8.6, 10.0, 'feast', (.5, .5, 1.05), (.5, .5, 1.3), 'rewind'),        # "ഒരു ദിവസം മുമ്പ്…"
    (10.0, 15.8, 'mess_tony', (.5, .62, 1.25), (.5, .55, 1.05), ''),
    (15.8, 21.5, 'mess_tony', (.5, .2, 1.6), (.5, .25, 1.35), ''),          # the dream bubble
    (21.5, 29.0, 'kunjan_cams', (.5, .5, 1.05), (.45, .45, 1.3), 'grid'),
    (29.0, 33.2, 'kunjan_cams', (.35, .3, 1.7), (.3, .28, 1.85), ''),       # Appu: "hostel or jail?"
    (33.2, 36.5, 'kunjan_cams', (.5, .45, 1.4), (.5, .5, 1.15), ''),
    (36.5, 41.0, 'room_meeting', (.5, .45, 1.25), (.5, .62, 1.1), ''),
    (41.0, 42.9, 'gang_ref', (.92, .45, 1.75), (.92, .45, 1.85), 'role'),    # RINU + PINTO
    (42.9, 44.8, 'gang_ref', (.13, .4, 2.1), (.13, .4, 2.2), 'role'),      # APPU
    (44.8, 46.7, 'gang_ref', (.3, .42, 2.3), (.3, .42, 2.4), 'role'),      # KUNJAN
    (46.7, 48.6, 'gang_ref', (.66, .45, 2.2), (.66, .45, 2.3), 'role'),    # TONY
    (48.6, 50.5, 'gang_ref', (.46, .4, 2.2), (.46, .4, 2.3), 'role'),      # AADHI
    (50.5, 55.0, 'gang_ref', (.78, .4, 2.3), (.8, .38, 2.6), ''),          # Rinu whispers
    (55.0, 57.0, 'court_handover', (.5, .3, 1.3), (.5, .3, 1.4), 'dark'),  # 4:30 PM card
    (57.0, 62.0, 'clip:handover', (.5, .5, 1.0), (.5, .5, 1.04), ''),
    (62.0, 67.0, 'court_handover', (.5, .55, 1.05), (.5, .7, 1.2), ''),
    (67.0, 78.0, 'jojo_shadow', (.35, .4, 1.25), (.75, .6, 1.15), 'cliff'),
    (78.0, 85.0, 'jojo_shadow', (.5, .5, 1.05), (.5, .5, 1.1), 'end'),
]
ROLES = [(41.0, 'RINU + PINTO', 'Day scholars. The suppliers.'), (42.9, 'APPU', 'The carrier.'), (44.8, 'KUNJAN', 'Cameras.'),
         (46.7, 'TONY', 'Lookout. (Always hungry.)'), (48.6, 'AADHI', 'The plan.')]
FREEZE = 72.6
HITS = [5.5, 72.6]
VO = [('n1', 1.0), ('n2', 10.4), ('t1', 16.4), ('k1', 25.6), ('a1', 29.3), ('n3', 33.2), ('n5', 36.9), ('r1', 50.8), ('n4', 62.4), ('j1', 71.9)]
CAPS = [
    (1.0, 2.6, 'ഇതൊരു ഹീസ്റ്റ് ആയിരുന്നു.'),
    (10.4, 15.6, 'പ്ലസ് ടു. ഹോസ്റ്റൽ. മെസ്സിലെ ചോറും പരിപ്പും. മാസങ്ങളായി ഒരേ മെനു.'),
    (16.4, 19.5, 'ഇന്നും പരിപ്പ് കറി… നാളെയും പരിപ്പ് കറി…'),
    (25.6, 28.8, 'ഗേറ്റ് മുതൽ റൂം വരെ… അൻപത്തിമൂന്ന് ക്യാമറ.'),
    (29.3, 32.9, 'അൻപത്തിമൂന്നോ? ഇത് ഹോസ്റ്റലാണോ, അതോ ജയിലോ?'),
    (33.2, 36.4, 'പുറത്തുനിന്ന് ഒരു പൊറോട്ട അകത്തെത്തിക്കാൻ… ഒരു പ്ലാൻ വേണം.'),
    (36.9, 40.5, 'പന്ത്രണ്ട് ഹോസ്റ്റൽ പിള്ളേർ. രണ്ട് ഡേ സ്കോളേഴ്സ്. ഒരു ടീം.'),
    (50.8, 54.8, 'നാളെ നാലരയ്ക്ക്. ബാസ്കറ്റ്ബോൾ കോർട്ട്. ബാഗിൽ.'),
    (62.4, 64.8, 'പൊറോട്ട, ബീഫ്, കോള. എല്ലാം ബാഗിൽ.'),
    (71.9, 73.4, 'എന്താ അവിടെ?'),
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
    if fx == 'cliff' and t >= FREEZE:
        e = ease((FREEZE - t0) / (t1 - t0)); cx, cy, z = [p + (q - p) * e for p, q in zip(a, b)]; z *= 1 + .02 * (t - FREEZE)
    if k.startswith('clip:'):
        kk = k[5:]; src = clip_frame(kk, t - t0) if os.path.exists(CLIPS[kk]) else pic('feast' if kk == 'feast' else 'court_handover')
    else: src = pic(k)
    fr = view(src, cx, cy, z)
    if fx == 'dark': fr = fr * .4
    if fx == 'rewind':                       # VHS rewind: jitter, lines, desaturate
        g = fr.mean(2, keepdims=True); fr = fr * .4 + g * .5
        sh = int(18 * math.sin(t * 40)); fr = np.roll(fr, sh, 1)
        for y in range(int((t * 900) % 120), H, 120): fr[y:y + 6] = fr[y:y + 6] * .3 + .6
    if fx == 'cliff' and t >= FREEZE:
        g = fr.mean(2, keepdims=True); fr = fr * .55 + g * .45
    if fx == 'end': fr = fr * .3
    return fr


@functools.lru_cache(maxsize=None)
def card(kind):
    im = Image.new('RGBA', (W, H)); sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    if kind == 'hook':
        items = [((540, 300), '53 CAMERAS.', font('Bold', 72), CREAM), ((540, 390), '1 POROTTA.', font('Bold', 72), ORANGE)]
    elif kind == 'title':
        items = [((540, 760), 'POROTTA', font('Bold', 170), CREAM), ((540, 900), 'HEIST', font('Bold', 170), ORANGE),
                 ((540, 1040), 'PART 1', font('Bold', 56), (235, 228, 214)), ((540, 1130), 'THE PLAN', font('Bold', 96), YEL)]
    elif kind == 'before':
        items = [((540, 960), 'ഒരു ദിവസം മുമ്പ്', mlfont('Bold', 76), CREAM)]
    elif kind == 'bell':
        items = [((540, 880), '4:30 PM', font('Bold', 170), CREAM), ((540, 1040), 'ബാസ്കറ്റ്ബോൾ കോർട്ട്', mlfont('Bold', 58), YEL)]
    else:
        items = [((540, 700), 'POROTTA', font('Bold', 150), CREAM), ((540, 830), 'HEIST', font('Bold', 150), ORANGE),
                 ((540, 1100), 'PART 2', font('Bold', 60), (240, 234, 222)), ((540, 1200), 'THE MISSION', font('Bold', 96), YEL),
                 ((540, 1330), 'തുടരും…', mlfont('Bold', 56), CREAM),
                 ((540, 1830), 'Animation & Sound: Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', font('Regular', 28), (215, 210, 200))]
    for xy, t, f, c in items: sd.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 220), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for xy, t, f, c in items:
        if '…' in t: w = mixed_len(d, t, 56); mixed_text(d, xy[0] - w / 2, xy[1], t, 56, c + (255,))
        else: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    if kind in ('title', 'end'):
        y = 975 if kind == 'title' else 1000; d.rectangle([400, y, 680, y + 5], fill=RED + (255,))
    return im


@functools.lru_cache(maxsize=None)
def role_card(name, line):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1250, W, 1520], fill=(10, 8, 6, 170)); d.rectangle([0, 1250, 14, 1520], fill=ORANGE + (255,))
    d.text((70, 1330), name, font=font('Bold', 92), fill=CREAM + (255,), anchor='lm')
    d.text((72, 1440), line, font=font('SemiBold', 46), fill=YEL + (255,), anchor='lm')
    return im


@functools.lru_cache(maxsize=None)
def grid_layer(n):
    """CCTV wall: n of 53 tiles lit."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    cols, rows, x0, y0, tw, th = 7, 8, 60, 260, 136, 150
    for i in range(min(n, 53)):
        r, c = divmod(i, cols); x = x0 + c * tw; y = y0 + r * th
        d.rectangle([x, y, x + tw - 10, y + th - 10], fill=(20, 40, 30, 150), outline=(120, 255, 160, 200), width=2)
        d.text((x + 8, y + 8), f'CAM {i + 1:02d}', font=font('SemiBold', 18), fill=(150, 255, 180, 230))
        d.ellipse([x + tw - 30, y + 10, x + tw - 20, y + 20], fill=RED + (230,))
    d.text((540, 200), f'{min(n, 53)}', font=font('Bold', 90), fill=(150, 255, 180, 255), anchor='mm')
    return im


def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    fr = shot(i, t); t1 = SHOTS[i][1]
    if i + 1 < len(SHOTS) and t > t1 - XF and SHOTS[i][5] != 'role':
        k = ease((t - (t1 - XF)) / XF); fr = fr * (1 - k) + shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .3: fr = fr + (1 - fr) * .5 * (1 - (t - h) / .3)
    if t < 5.2: fr = over(fr, card('hook'), ease((t - .2) / .3) * (1 - ease((t - 4.8) / .4)))
    if 5.5 <= t < 8.6: fr = over(fr, card('title'), ease((t - 5.6) / .3) * (1 - ease((t - 8.2) / .4)))
    if 8.6 <= t < 10.0: fr = over(fr, card('before'), ease((t - 8.6) / .2) * (1 - ease((t - 9.7) / .3)))
    if 21.8 <= t < 25.8: fr = over(fr, grid_layer(int(ease((t - 21.8) / 3.0) * 53)), .9 * (1 - ease((t - 25.3) / .5)))
    for t0, name, line in ROLES:
        if t0 <= t < t0 + 1.9: fr = over(fr, role_card(name, line), ease((t - t0) / .15))
    if 55.0 <= t < 57.0: fr = over(fr, card('bell'), ease((t - 55.0) / .2) * (1 - ease((t - 56.7) / .3)))
    if t >= 78.0: fr = over(fr, card('end'), ease((t - 78.2) / .8))
    for c0, c1, s in CAPS:
        if c0 <= t < c1: fr = over(fr, cap_layer(s), ease((t - c0) / .15) * (1 - ease((t - (c1 - .15)) / .15)))
    fr = fr * E.vign()
    if t > DUR - .8: fr = fr * max(0, (DUR - t) / .8)
    return np.clip(fr, 0, 1)


def mix(out):
    n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); s = lambda k: f'{SFX}/{k}.mp3'
    put(buf, load(s('steam')), 0.0, -8, .1, .5)
    put(buf, load(s('laugh')), 1.4, -12, .3, .8)
    put(buf, load(SONG, 0.0, 3.4), 5.4, -2, .02, .5)                 # "Porotta! Heist!"
    put(buf, load(s('rewind')), 8.6, -6, .05, .2)
    put(buf, load(BED, 0, 62.0), 10.0, -17, 1.0, 1.5)                 # playful underscore to the cliff
    put(buf, load(s('mess'), 0, 8.0), 10.0, -14, .5, 1.0)
    put(buf, load(s('beep')), 21.8, -10)
    put(buf, load(s('coins')), 37.5, -8)
    for t0, *_ in ROLES: put(buf, load(s('whoosh')), t0 - .1, -10)
    put(buf, load(s('bell')), 55.0, -6, 0, .4)
    put(buf, load(s('bounce')), 57.2, -8)
    put(buf, load('/home/user/Countdown-/love-story/trial/audio/sfx/heartbeat.mp3', 0, 6.0), 67.5, -6, .3, .5)
    put(buf, load(s('scratch')), FREEZE - .05, -3)
    put(buf, load(SONG, 45.6, 7.4), 77.6, -4, .3, 1.2)               # chorus under the end card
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

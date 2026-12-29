"""ഒരു റിപ്ലൈ · Episode 10 "ഒരു റിപ്ലൈ മതി" (One Reply Is Enough) — finale, ~86 s. Built only from earlier pictures.
Months later she likes his reel; he smiles, doesn't message, opens the window. Far away she smiles at his reel.
Music: the approved v9 love theme, ending on the title-song chorus.
Usage: python3 ep10_anime.py [--sheet t,..] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep01 as E
import ep02_anime as E2
import ep04_anime as E4
import ep06_anime as E6
import ep08_anime as E8
import ep09_anime as E9

W, H, FPS, DUR = E.W, E.H, E.FPS, 86.0
R = '/home/user/Countdown-/love-story/ep10'
AN = E2.AN
SONG = '/home/user/Countdown-/love-story/song/oru-reply-ml_master.mp3'
SCORE = '/home/user/Countdown-/love-story/trial/audio/score_v9.mp3'
font, mlfont, heart, over, tap, ease, seg, still = E.font, E.mlfont, E.heart, E.over, E.tap, E.ease, E.seg, E2.still


@functools.lru_cache(maxsize=None)
def lock_ui():
    bg = cv2.imread(os.path.join(AN, 'e9_proud.jpg')); bg = cv2.resize(bg, (W, H)); bg = cv2.GaussianBlur(bg, (0, 0), 30)
    bg = (bg.astype(np.float32) * .55).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)).convert('RGBA'); d = ImageDraw.Draw(im)
    d.text((540, 300), '7:42', font=font('Bold', 190), fill=(245, 240, 232, 255), anchor='mm')
    d.text((540, 430), 'Sunday', font=font('Medium', 44), fill=(235, 228, 218, 255), anchor='mm')
    d.rounded_rectangle([50, 760, W - 50, 1000], 40, fill=(248, 246, 244, 240))
    im.alpha_composite(E.avatar('nila', 90), (80, 790)); d = ImageDraw.Draw(im)
    d.text((196, 800), 'Instagram · now', font=font('Regular', 28), fill=(90, 90, 96, 255))
    d.text((196, 842), 'manjusha.dances', font=font('Bold', 34), fill=(20, 20, 24, 255))
    d.text((196, 892), 'liked your reel.', font=font('Regular', 34), fill=(30, 30, 36, 255))
    heart(d, W - 120, 880, 22, fill=(237, 73, 86, 255), outline=(237, 73, 86, 255), w=2)
    return im


@functools.lru_cache(maxsize=None)
def activity_ui(stage):
    """stage 0: activity list; 1: her profile with his thumb near Message."""
    if stage == 1:
        im = E.profile_ui(False).copy()
        return im
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    d.text((60, 38), '7:43', font=font('SemiBold', 34), fill=(255, 255, 255, 255))
    d.line([(60, 160), (84, 136), (60, 160), (84, 184)], fill=(255, 255, 255, 255), width=6)
    d.text((120, 160), 'Notifications', font=font('Bold', 44), fill=(255, 255, 255, 255), anchor='lm')
    d.text((60, 270), 'Today', font=font('Bold', 36), fill=(255, 255, 255, 255))
    rows = [('nila', 'manjusha.dances', 'liked your reel.', '2m', True),
            (None, 'meera_k', 'and 2,431 others liked your reel.', '1h', False),
            (None, 'night.owl.kochi', 'started following you.', '3h', False)]
    y = 340
    for i, (ak, u, txt, tm, hl) in enumerate(rows):
        if hl: d.rectangle([0, y - 20, W, y + 120], fill=(30, 30, 36, 255))
        if ak: im.alpha_composite(E.avatar(ak, 100), (50, y)); d = ImageDraw.Draw(im)
        else:
            col = [(120, 90, 160), (90, 140, 120)][i % 2]
            d.ellipse([50, y, 150, y + 100], fill=col + (255,)); d.text((100, y + 50), u[0].upper(), font=font('Bold', 44), fill=(255, 255, 255, 255), anchor='mm')
        d.text((176, y + 18), u, font=font('SemiBold', 34), fill=(255, 255, 255, 255))
        d.text((176, y + 62), f'{txt}  {tm}', font=font('Regular', 30), fill=(170, 170, 176, 255))
        th = cv2.resize(cv2.imread(os.path.join(AN, 'city_night.jpg')), (80, 110)); im.paste(Image.fromarray(cv2.cvtColor(th, cv2.COLOR_BGR2RGB)), (W - 130, y - 5)); d = ImageDraw.Draw(im)
        y += 170
    return im


def hover(fr, x, y, k):
    """a thumb hovering, not pressing: a soft ring that breathes."""
    o = fr.copy(); r = int(52 + 6 * math.sin(k * 6))
    cv2.circle(o, (x, y), r, (1, 1, 1), 3, cv2.LINE_AA)
    return fr * .85 + o * .15


@functools.lru_cache(maxsize=None)
def sky_title(stage):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    items = [((540, 560), 'ചില ഇഷ്ടങ്ങൾ…', mlfont('Bold', 96))]
    if stage: items.append(((540, 700), 'ഒരു റിപ്ലൈയിൽ പൂർണമാണ്.', mlfont('Bold', 62)))
    for xy, t, f in items: sd.text((xy[0] + 3, xy[1] + 5), t, font=f, fill=(60, 20, 10, 180), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for xy, t, f in items: d.text(xy, t, font=f, fill=(255, 246, 230, 255), anchor='mm')
    return im


@functools.lru_cache(maxsize=None)
def endcard_ui(stage):
    im = Image.new('RGBA', (W, H), (10, 10, 16, 255)); d = ImageDraw.Draw(im)
    d.text((540, 780), 'ഒരു റിപ്ലൈ', font=mlfont('Bold', 150), fill=(244, 226, 196, 255), anchor='mm')
    heart(d, 540, 950, 36, fill=(237, 120, 140, 255), outline=(237, 120, 140, 255), w=2)
    d.text((540, 1060), 'ശുഭം', font=mlfont('Bold', 72), fill=(235, 205, 160, 255), anchor='mm')
    d.text((540, 1150), 'കണ്ടതിന് നന്ദി 🤍'.replace(' 🤍', ''), font=mlfont('Regular', 50), fill=(210, 200, 185, 255), anchor='mm')
    if stage:
        d.text((540, 1440), 'Animation & Sound by Claude · vidIQ · ElevenLabs', font=font('Regular', 34), fill=(220, 214, 200, 255), anchor='mm')
        d.text((540, 1500), 'A true story, names changed', font=font('Regular', 32), fill=(180, 174, 160, 255), anchor='mm')
        d.text((540, 1550), 'Kili Poyi Productions  ·  @kili_poyi_ai', font=font('Regular', 30), fill=(160, 154, 140, 255), anchor='mm')
    return im


def blank(): return np.zeros((H, W, 3), np.float32)


CLIP = os.path.join(AN, 'e10_terrace.mp4')


@functools.lru_cache(maxsize=1)
def clip_frames():
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', CLIP, '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=24',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3)


def montage_reply(t):
    return over(blank(), E4.chat_ui(int(30 * seg(t, 17.6, 21)), True, False, False))


def frame(t):
    if t < 2.5:          # HOOK: the notification
        fr = over(blank(), lock_ui()) * (1 + .2 * math.exp(-((t - .4) * 3) ** 2))
    elif t < 8.0:
        fr = still('e9_proud', t, 2.5, 8.0, 1.0, 1.1, .5, .5)
    elif t < 14.0:
        fr = still('e9_proud', t, 8.0, 14.0, 1.5, 1.75, .5, .45)
    elif t < 32.0:       # memory montage (warm, slightly faded)
        if t < 17.5: fr = still('aadhi_214am', t, 14, 17.5, 1.1, 1.2, .5, .5, rain=True)
        elif t < 21.0: fr = montage_reply(t)
        elif t < 24.5:
            F = E4.dance(); fr = F[min(len(F) - 1, int((t - 21) * 24))].astype(np.float32) / 255
        elif t < 28.0: fr = over(blank(), E8.notes_ui(len(E8.LETTER), False, t > 26.5, t > 26.5, False))
        else: fr = over(E9.city(t, 28, 32, 1.0, 1.1), E9.my_reel_ui('94K', True))
        g = fr.mean(axis=2, keepdims=True); fr = (fr * .8 + g * .2) * np.array([.92, 1.0, 1.08], np.float32)
    elif t < 42.0:       # his thumb hovers: he could message
        if t < 35.5: fr = over(blank(), activity_ui(0)); fr = tap(fr, 540, 400, seg(t, 34.6, 35.2))
        else: fr = over(blank(), activity_ui(1)); fr = hover(fr, 780, 805, t - 35.5) if t > 36.5 else fr
    elif t < 48.0:
        fr = still('e9_proud', t, 42.0, 48.0, 1.2, 1.05, .5, .55)
    elif t < 60.0:
        fr = still('e10_window', t, 48.0, 60.0, 1.15, 1.0, .5, .42)
        fr = fr * (1 + .12 * seg(t, 52, 56))
    elif t < 63.0:
        fr = still('e10_terrace', t, 60.0, 63.0, 1.2, 1.05, .5, .4)
    elif t < 70.0:      # her smile, animated (5 s clip played over 7 s)
        if os.path.exists(CLIP):
            F = clip_frames(); fr = F[min(len(F) - 1, int((t - 63.0) / 7.0 * len(F)))].astype(np.float32) / 255
        else:
            fr = still('e10_terrace', t, 63.0, 70.0, 1.05, 1.2, .5, .38)
    elif t < 78.0:
        fr = still('e10_sky', t, 70.0, 78.0, 1.12, 1.0, .5, .42)
        k = ease(seg(t, 70.6, 71.6)); fr = fr * (1 - k) + over(fr, sky_title(0)) * k
        if t > 73.6: k = ease(seg(t, 73.6, 74.6)); fr = fr * (1 - k) + over(fr, sky_title(1)) * k
        fr = fr * (1 - .7 * seg(t, 77.3, 78.0))
    else:
        lt = t - 78.0
        fr = over(blank() + np.array([16, 10, 10], np.float32) / 255, endcard_ui(1 if lt > 2.2 else 0)) * seg(lt, 0, .8) * (1 - seg(lt, 7.2, 8.0))
    for c in CUTS:
        if c - .06 <= t < c + .06: fr = fr * (.55 + .45 * abs(t - c) / .06)
    fr = fr * E.vign()
    if t < .15: fr = fr * seg(t, 0, .15)
    return np.clip(fr, 0, 1)


CUTS = [2.5, 14.0, 17.5, 21.0, 24.5, 28.0, 32.0, 42.0, 48.0, 60.0, 64.5, 70.0]
VO = [('a1', 9.0), ('a2', 43.2), ('a3', 71.0)]


def mix(out):
    load, place, db, SR = E.load, E.place, E.db, E.SR
    A = R + '/audio'; S = lambda n: load(E.A + '/sfx/' + n)
    buf = np.zeros((int(DUR * SR), 2), np.float32)
    sc = load(SCORE)[:int(78.5 * SR)]
    env = np.ones(len(sc), np.float32)
    env[:int(2.5 * SR)] = db(-12)                                  # near silence under the notification
    for k, at in VO:
        d = len(load(f'{A}/{k}.mp3')) / SR; a, b = int((at - .25) * SR), int((at + d + .2) * SR)
        env[max(0, a):min(len(env), b)] = np.minimum(env[max(0, a):min(len(env), b)], db(-6))
    env[int(35.5 * SR):int(42 * SR)] = np.minimum(env[int(35.5 * SR):int(42 * SR)], db(-8))   # music holds its breath
    env = np.convolve(env, np.ones(int(.4 * SR)) / int(.4 * SR), mode='same').astype(np.float32)
    place(buf, sc * env[:, None], 0, db(-2.5), fin=.3, fout=1.2)
    for k, at in VO: place(buf, load(f'{A}/{k}.mp3'), at, db(1))
    m1 = load(R.replace('ep10', 'ep04') + '/audio/m1.mp3'); place(buf, m1[:int(3.4 * SR)], 17.6, db(-9), fin=.2, fout=.6)   # her voice, a memory
    place(buf, S('pop.wav'), .35, db(-9))
    place(buf, S('tap.wav'), 34.65, db(-14))
    song = load(SONG)[int(45.3 * SR):int(54.0 * SR)]               # "ഒരു reply… ഒരു വരി മതി, എൻ രാവുകൾ പൂത്തു വിടരാൻ"
    place(buf, song, 77.6, db(-3), fin=.8, fout=1.2)
    wav = out.replace('.mp4', '.wav')
    sf = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', str(SR), wav], input=sf.tobytes(), check=True)
    return wav


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sheet'); ap.add_argument('--out', default=R + '/out/ONE_REPLY_ep10_anime_ml_9x16.mp4')
    a = ap.parse_args()
    if a.sheet:
        ts = [float(x) for x in a.sheet.split(',')]
        cells = [cv2.resize((frame(t) * 255).astype(np.uint8), (216, 384)) for t in ts]
        for c, t in zip(cells, ts): cv2.putText(c, f'{t:.1f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 1)
        cols = 8; rows = math.ceil(len(cells) / cols)
        while len(cells) < rows * cols: cells.append(np.zeros_like(cells[0]))
        cv2.imwrite(a.out, np.concatenate([np.concatenate(cells[r * cols:(r + 1) * cols], 1) for r in range(rows)], 0)); print('sheet', a.out); return
    wav = mix(a.out)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                           '-level', '4.0', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print('wrote', a.out)


if __name__ == '__main__':
    main()

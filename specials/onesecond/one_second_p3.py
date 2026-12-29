"""ONE SECOND (ഒരു സെക്കൻഡ്) · Part 3 "ഒരു സെക്കൻഡ്" (finale), ~69 s, 1080x1920, 24 fps, Malayalam. A true story.
Hook: the last sprint -> title -> recruitment ground, thousands -> "Ready…" -> the run -> the last bend (silence, heartbeat) ->
the official's stopwatch: "+00:01", "one second more, sorry" (fair, not a villain) -> hands on knees, Unni -> bus in the rain ->
5 AM, laces -> running into the sunrise -> end card. Reuses the Part 1 engine (one_second_p1.py) with this part's data.
Usage: python3 one_second_p3.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, functools, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one_second_p1 as P
from one_second_p1 import ease, win, over, ctext, load, put, thud, W, H, GOLD, CREAM, RED

ROOT = P.ROOT
ART, AUD = f'{ROOT}/p3/art', f'{ROOT}/p3/audio'
P.OUT = f'{ROOT}/out/ONE_SECOND_p3_ml_9x16.mp4'
P.DUR = DUR = 69.0
P.SRC = {k: f'{ART}/p3_{k}.jpg' for k in ['crowd', 'start', 'sprint', 'watch', 'knees', 'bus', 'lace', 'dawn']}
P.CLIPS = {k: f'{ART}/clip_{k}.mp4' for k in ['start', 'sprint', 'dawn']}

P.SHOTS = [
    (0.0, 4.5, 'clip:sprint', (.5, .4, 1.05), (.5, .4, 1.15), ''),          # hook: the last sprint
    (4.5, 7.5, 'sprint', (.5, .3, 1.3), (.5, .3, 1.45), 'dark'),           # title
    (7.5, 12.0, 'crowd', (.5, .5, 1.0), (.5, .35, 1.25), ''),              # thousands, one dream
    (12.0, 16.6, 'clip:start', (.4, .55, 1.0), (.4, .55, 1.1), ''),        # "Ready…" (first 4.6 s only)
    (16.6, 24.6, 'clip:sprint', (.5, .45, 1.0), (.5, .45, 1.06), ''),      # the run
    (24.6, 30.0, 'sprint', (.5, .3, 1.15), (.5, .25, 1.5), 'mono'),        # the last bend: silence, heartbeat
    (30.0, 36.0, 'watch', (.35, .55, 1.25), (.6, .45, 1.0), ''),           # the stopwatch, the official
    (36.0, 42.0, 'knees', (.5, .45, 1.15), (.5, .4, 1.0), ''),             # hands on knees, Unni
    (42.0, 48.0, 'bus', (.5, .45, 1.0), (.55, .4, 1.15), 'rain'),          # the bus home
    (48.0, 53.0, 'lace', (.5, .6, 1.0), (.45, .7, 1.25), ''),              # 5 AM, laces
    (53.0, 61.0, 'clip:dawn', (.5, .5, 1.0), (.5, .5, 1.05), ''),          # running into the sunrise
    (61.0, DUR, 'dawn', (.5, .5, 1.1), (.5, .5, 1.25), 'end'),             # end card
]
HITS = [30.3]
P.HITS = HITS
VO = [('n1', 7.9), ('o1', 12.7), ('n2', 17.0), ('n3', 24.9), ('o2', 31.8), ('u1', 36.8), ('n4', 43.2),
      ('n5', 48.4), ('n6', 54.0)]
P.VO = VO
TXT = {
    'n1': 'ആയിരക്കണക്കിന് പേർ. ഒരേ സ്വപ്നം.',
    'o1': 'റെഡി…',
    'n2': 'ഞാൻ ഓടി. തൊണ്ണൂറ്റിനാല് കിലോയുടെ ഓരോ ദിവസവും എന്റെ കാലിൽ ഉണ്ടായിരുന്നു.',
    'n3': 'അവസാന വളവ്. എല്ലാം നിശ്ശബ്ദമായി. എന്റെ ഹൃദയമിടിപ്പ് മാത്രം.',
    'o2': 'ഒരു സെക്കൻഡ് കൂടുതൽ. സോറി.',
    'u1': 'എടാ… നീ എത്ര ദൂരം വന്നു എന്ന് നോക്ക്.',
    'n4': 'ഒരു സെക്കൻഡിന്റെ വില… അന്നാണ് എനിക്ക് മനസ്സിലായത്.',
    'n5': 'പിറ്റേന്ന് രാവിലെ, അഞ്ചു മണി. ഞാൻ ഷൂ കെട്ടി.',
    'n6': 'തൊണ്ണൂറ്റിനാലിൽ നിന്ന് അറുപത്തിയൊമ്പത് ആയവന്… ഒരു സെക്കൻഡ് ഒരു അവസാനമല്ല.',
}
DURS = {'n1': 2.04, 'o1': .68, 'n2': 4.75, 'n3': 4.36, 'o2': 1.96, 'u1': 3.24, 'n4': 3.00, 'n5': 2.85, 'n6': 4.91}
P.CAPS = [(t, t + DURS[k] + .4, TXT[k]) for k, t in VO]

_shot = P.shot


def shot(i, t):
    fr = _shot(i, t); fx = P.SHOTS[i][5]
    if fx == 'mono':                                   # the last bend: colour drains, the world goes quiet
        g = fr.mean(2, keepdims=True); k = .25 + .5 * ease((t - 24.6) / 3); fr = fr * (1 - k) + g * k
    if fx == 'rain': fr = fr * np.float32([1.04, .98, .92])
    return fr


P.shot = shot


@functools.lru_cache(maxsize=None)
def card(kind):
    if kind == 'hook':
        items = [(250, 'ഒരു യഥാർത്ഥ കഥ', 58, GOLD), (330, 'ഭാഗം 3 · അവസാന ഭാഗം', 44, CREAM)]
    elif kind == 'title':
        items = [(760, 'ONE SECOND', 150, CREAM), (920, 'ഒരു സെക്കൻഡ്', 80, GOLD),
                 (1090, 'ഭാഗം 3', 58, (235, 228, 214)), (1200, 'ഒരു സെക്കൻഡ്', 100, CREAM)]
    elif kind == 'sec':
        items = [(1130, '+00:01', 180, RED)]
    else:   # end card
        items = [(300, 'ONE SECOND', 140, CREAM), (450, 'ഒരു സെക്കൻഡ്', 70, GOLD),
                 (780, 'ഓരോ സെക്കൻഡിനും വിലയുണ്ട്.', 52, CREAM),
                 (890, 'നിങ്ങളുടെ കഥ കമന്റിൽ എഴുതൂ', 46, GOLD),
                 (1450, 'ഒരു യഥാർത്ഥ കഥ', 62, CREAM), (1550, 'Kili Poyi Productions', 56, GOLD),
                 (1830, 'Animation & Sound by Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', 28, (215, 210, 200))]
    im = Image.new('RGBA', (W, H)); sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for y, t, sz, c in items: ctext(sd, y + 6, t, sz, (0, 0, 0, 230), 'Regular' if sz == 28 else 'Bold')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for y, t, sz, c in items: ctext(d, y, t, sz, c + (255,), 'Regular' if sz == 28 else 'Bold')
    if kind == 'title': d.rectangle([400, 1010, 680, 1015], fill=RED + (255,))
    if kind == 'end': d.rectangle([400, 1390, 680, 1395], fill=RED + (255,))
    return im


P.card = card


def frame(t):
    S = P.SHOTS
    i = max(j for j, s in enumerate(S) if s[0] <= t)
    fr = P.shot(i, t); t1 = S[i][1]
    if i + 1 < len(S) and t > t1 - P.XF:
        k = ease((t - (t1 - P.XF)) / P.XF); fr = fr * (1 - k) + P.shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .35: fr = fr + (1 - fr) * .5 * (1 - (t - h) / .35)
    if t < 4.5: fr = over(fr, card('hook'), win(t, 0, 4.5, .3, .5))
    if 4.5 <= t < 7.5: fr = over(fr * (1 - .5 * ease((t - 4.5) / .3)), card('title'), win(t, 4.5, 7.5, .4, .4))
    if 30.3 <= t < 34.0: fr = over(fr, card('sec'), win(t, 30.3, 34.0, .05, .5))
    if t >= 61.0: fr = over(fr * (1 - .6 * ease((t - 61.0) / .6)), card('end'), ease((t - 61.2) / .7))
    for c0, c1, s in P.CAPS:
        if c0 <= t < c1 and t < 61.0: fr = over(fr, P.cap_layer(s), ease((t - c0) / .15) * (1 - ease((t - (c1 - .15)) / .15)))
    fr = fr * P.E.vign()
    if t > DUR - 1.0: fr = fr * max(0, (DUR - t) / 1.0)
    return np.clip(fr, 0, 1)


P.frame = frame
SONG = P.SONG


def mix(out):
    SR = P.SR; n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); a = AUD; p1 = f'{ROOT}/p1/audio'
    put(buf, load(f'{a}/raceheart.mp3', 0, 4.5), 0.0, -10, .1, .8)                  # hook: the sprint
    put(buf, load(SONG, 96.0, 7.5), 0.0, -12, .2, 1.2)                              # bridge tension
    put(buf, thud(.45), 4.5, -6)
    put(buf, load(f'{a}/crowd.mp3'), 7.5, -12, .6, 1.0)                             # the recruitment ground
    put(buf, load(SONG, 16.0, 9.0), 7.5, -16, .8, 1.0)
    put(buf, load(f'{a}/whistle.mp3'), 16.1, -6, .0, .3)                            # go
    put(buf, load(f'{p1}/runbreath.mp3', 0, 8.0), 16.6, -12, .1, 1.0)
    put(buf, load(SONG, 44.0, 8.2), 16.6, -9, .2, 1.2)                              # chorus under the run
    put(buf, load(f'{a}/raceheart.mp3'), 24.4, -6, .3, 1.0)                         # the last bend: only the heartbeat
    put(buf, load(f'{p1}/heart.mp3'), 27.8, -5, .1, .6)
    put(buf, load(f'{p1}/beep.mp3'), 30.25, -4, .0, .3)                             # the stopwatch stops
    put(buf, thud(.55), 30.3, -4)
    put(buf, load(f'{a}/crowd.mp3', 0, 6.0), 31.5, -22, 1.0, 2.0)                  # the ground goes on, far away
    put(buf, load(SONG, 0.0, 13.5), 34.8, -15, 1.2, 1.5)                            # quiet intro: after
    put(buf, load(f'{a}/rainbus.mp3', 0, 6.4), 42.0, -13, .5, 1.0)
    put(buf, load(f'{a}/dawnbirds.mp3'), 48.0, -14, .6, 1.2)
    put(buf, load(SONG, 128.0, DUR - 52.6), 52.6, -7, 1.0, 2.0)                     # final chorus into the sunrise
    for name, t in VO: put(buf, load(f'{a}/{name}.mp3'), t, 0)
    wav = out + '.f32'; buf.astype(np.float32).tofile(wav)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', wav,
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-c:a', 'pcm_s16le', out], check=True)
    os.remove(wav)


P.mix = mix

if __name__ == '__main__':
    if '--out' not in sys.argv:   # Part 1's default --out would point at Part 1's file
        sys.argv += ['--out', P.OUT.replace('.mp4', '_sheet.png') if '--sheet' in sys.argv else P.OUT]
    P.main()

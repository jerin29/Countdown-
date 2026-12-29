"""ONE SECOND (ഒരു സെക്കൻഡ്) · Part 2 "ഓട്ടം", ~73 s, 1080x1920, 24 fps, Malayalam. A true story.
Hook: the noon run alone -> title -> 5 AM, run, push-ups, chin-ups -> noon, alone in the sun -> Chechi's covered plate ->
the first push-up, Unni cheers -> ten -> the scale 94 -> 69 -> first to finish -> Shaji chettan: "lead the new batch" ->
leading at dawn -> recruitment day (cliff) -> end card. Reuses the Part 1 engine (one_second_p1.py) with this part's data.
Usage: python3 one_second_p2.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one_second_p1 as P
from one_second_p1 import ease, win, over, ctext, load, put, thud, W, H, GOLD, CREAM, RED
import functools

ROOT = P.ROOT
ART, AUD = f'{ROOT}/p2/art', f'{ROOT}/p2/audio'
P.OUT = f'{ROOT}/out/ONE_SECOND_p2_ml_9x16.mp4'
P.DUR = DUR = 73.0
P.SRC = {k: f'{ART}/p2_{k}.jpg' for k in ['alarm', 'chin', 'noon', 'plate', 'first', 'win', 'shaji', 'lead', 'scale']}
P.SRC['crowd'] = f'{ROOT}/p3/art/p3_crowd.jpg'
P.CLIPS = {k: f'{ART}/clip_{k}.mp4' for k in ['noon', 'first', 'lead']}

P.SHOTS = [
    (0.0, 5.0, 'clip:noon', (.5, .45, 1.0), (.5, .45, 1.08), ''),            # hook: running alone in the noon sun
    (5.0, 8.0, 'noon', (.5, .4, 1.25), (.5, .4, 1.4), 'dark'),               # title
    (8.0, 11.5, 'alarm', (.5, .55, 1.0), (.55, .65, 1.25), ''),             # 5 AM
    (11.5, 15.0, 'chin', (.5, .35, 1.15), (.5, .3, 1.0), ''),               # chin-ups at dawn
    (15.0, 19.5, 'noon', (.5, .4, 1.0), (.5, .35, 1.2), ''),                # noon, alone in the sun
    (19.5, 27.5, 'plate', (.5, .6, 1.0), (.4, .7, 1.2), ''),                # Chechi's covered plate
    (27.5, 35.5, 'clip:first', (.5, .5, 1.0), (.5, .5, 1.06), ''),          # the first push-up
    (35.5, 39.5, 'first', (.35, .55, 1.2), (.45, .5, 1.0), 'day'),          # two months: ten
    (39.5, 46.5, 'scale', (.5, .45, 1.0), (.52, .42, 1.35), ''),            # the scale, 94 -> 69
    (46.5, 51.5, 'win', (.5, .4, 1.15), (.5, .35, 1.0), ''),                # first to finish
    (51.5, 55.5, 'shaji', (.6, .4, 1.1), (.55, .35, 1.0), ''),              # "lead the new batch"
    (55.5, 60.5, 'clip:lead', (.5, .5, 1.0), (.5, .5, 1.05), ''),           # leading at dawn
    (60.5, 66.0, 'crowd', (.5, .35, 1.0), (.5, .3, 1.3), 'dark2'),          # recruitment day (cliff)
    (66.0, DUR, 'lead', (.5, .5, 1.15), (.5, .5, 1.3), 'end'),              # end card
]
HITS = [64.4]
P.HITS = HITS

VO = [('n1', 0.5), ('n2', 8.4), ('n3', 15.4), ('n4', 19.9), ('c1', 23.6), ('n5', 28.0), ('u1', 29.6),
      ('n6', 35.8), ('n7', 40.0), ('n8', 46.9), ('s1', 51.9), ('n9', 60.8)]
P.VO = VO
TXT = {
    'n1': 'എല്ലാവരും വിശ്രമിക്കുമ്പോൾ… ഞാൻ ഓടി.',
    'n2': 'പുലർച്ചെ അഞ്ചു മണി. ഓട്ടം. പുഷ്-അപ്പ്. ചിൻ-അപ്പ്. എല്ലാ ദിവസവും.',
    'n3': 'ഉച്ചയ്ക്ക് എല്ലാവരും ഉറങ്ങുമ്പോൾ, ഞാൻ ഒറ്റയ്ക്ക് വെയിലത്ത് ഓടി.',
    'n4': 'ഞാൻ വൈകി വരുമ്പോൾ, ചേച്ചി എന്റെ പ്ലേറ്റ് മൂടി വച്ചിട്ടുണ്ടാകും.',
    'c1': 'ഇരിക്ക്, കഴിക്ക്. ചോറ് ഞാൻ മൂടി വച്ചിട്ടുണ്ട്.',
    'n5': 'ഒരു മാസം കഴിഞ്ഞപ്പോൾ…',
    'u1': 'എടാ! ഒന്ന്!',
    'n6': 'രണ്ടു മാസം കഴിഞ്ഞപ്പോൾ… പത്ത്.',
    'n7': 'മൂന്നു മാസം. തൊണ്ണൂറ്റിനാലിൽ നിന്ന്… അറുപത്തിയൊമ്പത്.',
    'n8': 'ആദ്യമായി… ഞാൻ ഒന്നാമനായി ഓടിയെത്തി.',
    's1': 'നാളെ മുതൽ പുതിയ ബാച്ചിനെ നീ ഓടിക്ക്.',
    'n9': 'പിന്നെ ആ ദിവസം വന്നു. റിക്രൂട്ട്മെന്റ്. ഇനി… ഒറ്റ ഓട്ടം.',
}
DURS = {'n1': 2.27, 'n2': 5.49, 'n3': 3.00, 'n4': 3.16, 'c1': 2.85, 'n5': 1.15, 'u1': 2.51, 'n6': 2.43,
        'n7': 4.05, 'n8': 3.08, 's1': 2.12, 'n9': 3.55}
P.CAPS = [(t, t + DURS[k] + .35, TXT[k]) for k, t in VO]
KG = [(40.0, '94', RED), (41.0, '88', RED), (41.8, '81', (236, 120, 60)), (42.6, '74', GOLD), (43.4, '69', GOLD)]

_shot = P.shot


def shot(i, t):
    fr = _shot(i, t)
    if P.SHOTS[i][5] == 'dark2': fr = fr * (.75 - .25 * ease((t - 60.5) / 5))
    return fr


P.shot = shot


@functools.lru_cache(maxsize=None)
def card(kind):
    if kind == 'hook':
        items = [(250, 'ഒരു യഥാർത്ഥ കഥ', 58, GOLD), (330, 'ഭാഗം 2', 44, CREAM)]
    elif kind == 'title':
        items = [(760, 'ONE SECOND', 150, CREAM), (920, 'ഒരു സെക്കൻഡ്', 80, GOLD),
                 (1090, 'ഭാഗം 2', 58, (235, 228, 214)), (1200, 'ഓട്ടം', 110, CREAM)]
    elif kind in ('1', '10'):
        items = [(170, kind, 240, GOLD), (440, 'പുഷ്-അപ്പ്', 64, CREAM)]
    elif kind.startswith('kg'):
        n, c = kind[2:4], tuple(int(x) for x in kind[5:].split(','))
        items = [(500, n, 260, c), (780, 'കിലോ', 80, CREAM)]
    else:   # end card
        items = [(330, 'ONE SECOND', 140, CREAM), (480, 'ഒരു സെക്കൻഡ്', 70, GOLD),
                 (860, 'ഭാഗം 3 · ഒരു സെക്കൻഡ്', 64, CREAM), (980, 'നാളെ രാത്രി 9 മണിക്ക്', 60, GOLD),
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
    if t < 5.0: fr = over(fr, card('hook'), win(t, 0, 5.0, .3, .5))
    if 5.0 <= t < 8.0: fr = over(fr * (1 - .5 * ease((t - 5.0) / .3)), card('title'), win(t, 5.0, 8.0, .4, .4))
    if 29.6 <= t < 32.2: fr = over(fr, card('1'), win(t, 29.6, 32.2, .08, .4))
    if 37.3 <= t < 39.5: fr = over(fr, card('10'), win(t, 37.3, 39.5, .08, .4))
    for j, (k0, n, c) in enumerate(KG):
        k1 = KG[j + 1][0] if j + 1 < len(KG) else 46.3
        if k0 <= t < k1: fr = over(fr, card(f'kg{n}:' + ','.join(map(str, c))), win(t, k0, k1, .06, .12 if j + 1 < len(KG) else .4))
    if t >= 66.0: fr = over(fr * (1 - .6 * ease((t - 66.0) / .6)), card('end'), ease((t - 66.2) / .7))
    for c0, c1, s in P.CAPS:
        if c0 <= t < c1 and t < 66.0: fr = over(fr, P.cap_layer(s), ease((t - c0) / .15) * (1 - ease((t - (c1 - .15)) / .15)))
    fr = fr * P.E.vign()
    if t > DUR - 1.0: fr = fr * max(0, (DUR - t) / 1.0)
    return np.clip(fr, 0, 1)


P.frame = frame
SONG = P.SONG


def mix(out):
    SR = P.SR; n = int(DUR * SR); buf = np.zeros((n, 2), np.float32); a = AUD
    put(buf, load(f'{a}/noon.mp3', 0, 8.0), 0.0, -16, .2, 1.5)                          # cicadas, heat
    put(buf, load(f'{ROOT}/p1/audio/runbreath.mp3', 0, 5.0), 0.0, -14, .1, 1.0)
    put(buf, load(SONG, 0.0, 8.0), 0.0, -14, .2, 1.0)                                    # ticking intro under the hook
    put(buf, thud(.45), 5.0, -6)
    put(buf, load(SONG, 16.0, 27.5), 8.0, -14, .8, 2.0)                                  # verse under the routine
    put(buf, load(f'{a}/dawnrun.mp3', 0, 7.0), 8.0, -14, .5, 1.0)
    put(buf, load(f'{a}/noon.mp3', 0, 4.5), 15.0, -15, .4, .8)
    put(buf, load(f'{a}/plate.mp3'), 23.3, -8, .0, .3)                                   # the lid comes off
    put(buf, load(f'{a}/cheer.mp3'), 29.6, -10, .0, .6)
    put(buf, load(SONG, 44.0, 20.0), 38.8, -9, 1.0, 2.0)                                 # chorus: the change
    put(buf, load(f'{ROOT}/p1/audio/scale.mp3'), 40.0, -12, .02, .4)
    put(buf, load(f'{a}/cheer.mp3'), 47.4, -11, .0, .8)
    put(buf, load(f'{ROOT}/p3/audio/crowd.mp3', 0, 5.5), 60.5, -15, .6, 1.0)             # recruitment day
    put(buf, load(f'{ROOT}/p1/audio/heart.mp3'), 61.5, -8, .3, .6)
    put(buf, load(SONG, 96.0, 6.0), 59.5, -13, .8, 1.2)                                  # bridge tension
    put(buf, thud(.55), 64.4, -4)
    put(buf, load(SONG, 128.0, DUR - 65.6), 65.6, -6, .3, 2.0)                           # final chorus on the end card
    for name, t in VO: put(buf, load(f'{a}/{name}.mp3'), t, 0)
    wav = out + '.f32'; buf.astype(np.float32).tofile(wav)
    import subprocess
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', wav,
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-c:a', 'pcm_s16le', out], check=True)
    os.remove(wav)


P.mix = mix

if __name__ == '__main__':
    if '--out' not in sys.argv:   # Part 1's default --out would point at Part 1's file
        sys.argv += ['--out', P.OUT.replace('.mp4', '_sheet.png') if '--sheet' in sys.argv else P.OUT]
    P.main()

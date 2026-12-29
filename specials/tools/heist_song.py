"""POROTTA HEIST · title song lyric video (v4 Kerala), 1080x1920, 24 fps, 140 s.
Reuses the series art. Lyric timings from speech-to-text on the song.
Usage: python3 heist_song.py [--sheet t,t,...] [--out f.mp4]
"""
import os, sys, math, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import heist_part3 as P
from heist_part3 import ease, over, T, shadowed, W, H, FPS, CREAM, ORANGE, RED, YEL, E, mlfont, font

ART = P.ART
SONG = '/home/user/Countdown-/specials/song/porotta-heist-v4-kerala.mp3'
OUT = '/home/user/Countdown-/specials/heist/out/POROTTA_HEIST_title_song_9x16.mp4'
DUR = 140.2
P.SRC.update({k: f'{ART}/{k}.jpg' for k in ['gang_ref', 'court_handover', 'mess_tony', 'kunjan_cams', 'room_meeting', 'feast', 'junction',
                                            'stairs', 'slide', 'freeze', 'waste_bag', 'jojo_bag', 'lineup', 'homes', 'pappa', 'tony_shot']})
P.CLIPS.update({k: f'{ART}/clip_{k}.mp4' for k in ['handover', 'feast', 'slide', 'jojo_bag', 'freeze']})
P.FALLBACK.update({'handover': 'court_handover', 'feast': 'feast', 'slide': 'slide', 'freeze': 'freeze'})

Z = lambda a, b: ((.5, .5, a), (.5, .5, b))
SHOTS = [
    (0.0, 11.2, 'gang_ref', (.5, .5, 1.3), (.5, .5, 1.05), 'dark'),
    (11.2, 15.6, 'court_handover', *Z(1.2, 1.05), ''),
    (15.6, 20.2, 'tony_shot', (.5, .35, 1.3), (.5, .4, 1.1), ''),
    (20.2, 23.6, 'mess_tony', (.5, .62, 1.2), (.5, .55, 1.05), ''),
    (23.6, 29.8, 'mess_tony', (.5, .2, 1.6), (.5, .25, 1.35), ''),
    (29.8, 34.8, 'clip:handover', *Z(1.0, 1.04), ''),
    (34.8, 38.6, 'court_handover', (.5, .6, 1.1), (.5, .7, 1.25), ''),
    (38.6, 41.8, 'kunjan_cams', *Z(1.05, 1.25), ''),
    (41.8, 46.4, 'room_meeting', (.5, .45, 1.25), (.5, .6, 1.1), ''),
    (46.4, 49.4, 'feast', *Z(1.3, 1.1), 'flash'),
    (49.4, 54.0, 'gang_ref', (.3, .45, 1.6), (.7, .45, 1.6), ''),
    (54.0, 57.1, 'gang_ref', *Z(1.05, 1.15), 'flash'),
    (57.1, 61.7, 'clip:feast', *Z(1.0, 1.06), ''),
    (61.7, 64.7, 'feast', (.5, .4, 1.5), (.5, .45, 1.3), 'flash'),
    (64.7, 69.1, 'gang_ref', *Z(1.15, 1.02), ''),
    (69.1, 73.4, 'junction', *Z(1.25, 1.05), ''),
    (73.4, 80.0, 'stairs', (.5, .7, 1.15), (.5, .35, 1.25), ''),
    (80.0, 85.0, 'clip:slide', *Z(1.0, 1.04), ''),
    (85.0, 88.7, 'freeze', *Z(1.1, 1.02), ''),
    (88.7, 92.9, 'mess_tony', *Z(1.05, 1.2), ''),
    (92.9, 97.7, 'feast', *Z(1.4, 1.25), 'dim'),
    (97.7, 101.3, 'feast', (.5, .45, 1.25), (.5, .5, 1.05), ''),
    (101.3, 107.5, 'clip:feast', *Z(1.06, 1.0), ''),
    (107.5, 109.7, 'waste_bag', (.3, .75, 1.6), (.25, .78, 1.75), 'flash'),
    (109.7, 114.0, 'clip:jojo_bag', *Z(1.0, 1.05), ''),
    (114.0, 116.3, 'lineup', (.5, .32, 1.7), (.55, .33, 1.9), 'flash'),
    (116.3, 119.0, 'homes', *Z(1.0, 1.05), ''),
    (119.0, 125.0, 'pappa', (.5, .55, 1.3), (.5, .45, 1.1), ''),
    (125.0, 127.1, 'court_handover', *Z(1.2, 1.1), 'flash'),
    (127.1, 133.7, 'gang_ref', *Z(1.02, 1.15), ''),
    (133.7, 140.2, 'gang_ref', *Z(1.15, 1.2), 'end'),
]
BIG = 'PH'   # marker: the "POROTTA HEIST!" shout lines
LYR = [
    (0.4, 3.4, BIG), (3.6, 9.0, BIG),
    (11.2, 15.5, 'നാലര മണി, ബെല്ലടിച്ചു'), (15.6, 19.8, 'ക്ലാസ്സ് കഴിഞ്ഞു, സൂര്യൻ ചിരിച്ചു'),
    (20.2, 23.5, 'മെസ്സിലെ ചോറും പരിപ്പും മടുത്തു'), (23.6, 28.6, 'പൊറോട്ടയും ബീഫും മനസ്സിൽ നിറഞ്ഞു'),
    (29.8, 33.2, 'ബാസ്കറ്റ്ബോൾ കോർട്ടിൽ വൈകുന്നേരം'), (33.3, 37.2, 'നമ്മുടെ ചങ്കുകൾ ബാഗുമായ് വന്നു'),
    (38.6, 41.7, 'അമ്പത്തിമൂന്ന് ക്യാമറ നോക്കുമ്പോ'), (41.8, 45.6, 'പതിനാല് ചങ്കുകൾ ഒന്നായി നിന്നു'),
    (46.4, 48.8, BIG), (49.4, 54.0, 'ചങ്കുകൾ കൂടെ ഉണ്ടെങ്കിൽ എന്തും നടക്കും'),
    (54.0, 56.6, BIG), (57.1, 61.3, 'ഒരു പൊറോട്ട പതിനാല് പേർക്ക് പങ്കിടും'),
    (61.7, 64.2, BIG), (64.7, 68.4, 'ഹോസ്റ്റലിന്റെ ഹീറോസ് ഞങ്ങൾ'),
    (69.1, 73.2, 'റൈറ്റ് വഴി ഷോർട്ട്, പക്ഷേ ക്യാമറ കൂടുതൽ'), (73.4, 78.4, 'ലെഫ്റ്റ് വഴി ചുറ്റി, ഞങ്ങൾ മുകളിലെത്തി'),
    (80.0, 83.3, 'ബാഗ് ഒളിപ്പിച്ചു, ചിരി അടക്കി'), (83.5, 87.6, 'എട്ടു മണി വരെ… കാത്തിരുന്നു'),
    (88.7, 92.8, 'മെസ്സിൽ ബെല്ലടിച്ചു, എല്ലാരും താഴേക്ക്'), (92.9, 96.6, 'ഞങ്ങൾ മാത്രം റൂമിൽ, ലൈറ്റ് ഓഫ്'),
    (97.7, 101.2, 'പുതപ്പിനുള്ളിൽ ഒരു ചെറിയ സദ്യ'), (101.3, 105.8, 'ആ ചൂടും മണവും… ഇന്നും ഓർമ്മയിൽ'),
    (107.5, 109.5, BIG), (109.7, 113.8, 'വേസ്റ്റ് മറന്നു, പിടിയും വീണു'),
    (114.0, 116.1, BIG), (116.3, 123.2, 'വീട്ടിൽ വിളിച്ചു, ഇച്ചിരി പൊറോട്ടയും ബീഫും അല്ലേ'),
    (125.0, 126.8, BIG), (127.1, 131.4, 'ചങ്കുകൾ ഉണ്ടെങ്കിൽ… വീണ്ടും മിഷൻ!'),
    (133.7, 137.0, 'ഹോസ്റ്റൽ ഓർമ്മകൾ… ഹേയ്!'),
]
HITS = [s[0] for s in SHOTS if s[5] == 'flash']


def shot(i, t):
    t0, t1, k, a, b, fx = SHOTS[i]
    e = ease((t - t0) / (t1 - t0)); cx, cy, z = [p + (q - p) * e for p, q in zip(a, b)]
    if k.startswith('clip:'):
        kk = k[5:]; src = P.clip_frame(kk, t - t0) if os.path.exists(P.CLIPS[kk]) else P.pic(P.FALLBACK[kk])
    else: src = P.pic(k)
    fr = P.view(src, cx, cy, z)
    if fx == 'dark': fr = fr * .35
    if fx == 'dim': fr = fr * .55
    if fx == 'end': fr = fr * .3
    return fr


def wrap(s, size, maxw=940):
    f = mlfont('Bold', size); d = ImageDraw.Draw(Image.new('RGB', (8, 8))); words = s.split(' '); lines = ['']
    for w in words:
        t = (lines[-1] + ' ' + w).strip()
        if d.textlength(t, font=f) > maxw and lines[-1]: lines.append(w)
        else: lines[-1] = t
    return lines


import functools
@functools.lru_cache(maxsize=None)
def lyric(s):
    if s == BIG:
        return shadowed([((540, 1350), 'POROTTA', 150, CREAM), ((540, 1490), 'HEIST!', 150, ORANGE)])
    ls = wrap(s, 66); y0 = 1440 - (len(ls) - 1) * 46
    return shadowed([((540, y0 + i * 92), l, 66, YEL if i % 2 else CREAM) for i, l in enumerate(ls)])


@functools.lru_cache(maxsize=None)
def card(kind):
    if kind == 'open':
        return shadowed([((540, 520), 'KILI POYI PRODUCTIONS', 40, YEL), ((540, 580), 'presents', 34, CREAM),
                         ((540, 760), 'TITLE SONG', 60, (240, 234, 222))])
    return shadowed([((540, 700), 'POROTTA', 160, CREAM), ((540, 840), 'HEIST', 160, ORANGE),
                     ((540, 1010), 'Watch Part 1 · 2 · 3 on our profile', 44, (240, 234, 222)),
                     ((540, 1830), 'Animation & Sound: Claude · vidIQ · ElevenLabs  |  @kili_poyi_ai', 28, (215, 210, 200))],
                    lambda d: d.rectangle([380, 915, 700, 921], fill=RED + (255,)))


def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    fr = shot(i, t); t1 = SHOTS[i][1]
    if i + 1 < len(SHOTS) and t > t1 - .3:
        k = ease((t - (t1 - .3)) / .3); fr = fr * (1 - k) + shot(i + 1, t) * k
    for h in HITS:
        if h - .02 <= t < h + .25: fr = fr + (1 - fr) * .45 * (1 - (t - h) / .25)
    if t < 11.0: fr = over(fr, card('open'), ease((t - .1) / .5) * (1 - ease((t - 10.6) / .4)))
    if t >= 137.0: fr = over(fr, card('end'), ease((t - 137.0) / .5))
    for c0, c1, s in LYR:
        if c0 - .1 <= t < c1: fr = over(fr, lyric(s), ease((t - c0 + .1) / .2) * (1 - ease((t - (c1 - .2)) / .2)))
    fr = fr * E.vign()
    if t > DUR - .8: fr = fr * max(0, (DUR - t) / .8)
    return np.clip(fr, 0, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sheet'); ap.add_argument('--out', default=OUT); a = ap.parse_args()
    import cv2
    if a.sheet:
        ts = [float(x) for x in a.sheet.split(',')]
        cells = [cv2.resize((frame(t) * 255).astype(np.uint8), (270, 480)) for t in ts]
        for c, t in zip(cells, ts): cv2.putText(c, f'{t:.1f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 1)
        cols = 6; rows = math.ceil(len(cells) / cols)
        while len(cells) < rows * cols: cells.append(np.zeros_like(cells[0]))
        cv2.imwrite(a.out, np.concatenate([np.concatenate(cells[r * cols:(r + 1) * cols], 1) for r in range(rows)], 0)); print('sheet', a.out); return
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', SONG, '-map', '0:v', '-map', '1:a', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'medium',
                           '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.0', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                           '-shortest', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): ff.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print('wrote', a.out)


if __name__ == '__main__':
    main()

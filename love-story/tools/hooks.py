"""ONE REPLY hook pass (5 Dec): stronger first 3 seconds for every episode.
- Hook label (top band, big Malayalam line + sub line) over the first ~3.8 s.
- Episodes that opened on a dark, static phone screen get a 1.6 s flash-forward first: a bright shot from
  later in the same episode, muted, over the title-song chorus, then the episode starts as before.
Input:  love-story/endcard_fix/ONE_REPLY_epNN_ml_9x16.mp4  ->  love-story/hooked/ONE_REPLY_epNN_ml_9x16.mp4
Usage: python3 hooks.py [01 02 ...]
"""
import os, sys, tempfile
sys.path.insert(0, '/home/user/Countdown-/schedule')
from fillers import run, ENC, OR_SONG
from gapfill import label

SRC = '/home/user/Countdown-/love-story/endcard_fix/ONE_REPLY_ep{}_ml_9x16.mp4'
OUT = '/home/user/Countdown-/love-story/hooked'
GOLD = (245, 205, 140)
FF = 1.6        # flash-forward length (s)
LAB = 3.8       # label time on screen (s)
# openings with their own text near the top (lock-screen clock, Notes): longer flash-forward, label only over it
SHORT = {'04', '08', '10'}
FF_S = 2.4

# ep: (top line, sub line, flash-forward source time or None)
HOOK = {
    '01': ('2:14 AM', 'ഒരു റീൽ, എല്ലാം മാറി', None),
    '02': ('അഞ്ചു ലക്ഷം പേർ', 'അതിൽ ഒരാൾ മാത്രം ഞാൻ', 34.0),
    '03': ('ആ മെസ്സേജ് അയച്ചു', 'ഇനി എന്ത് സംഭവിക്കും?', 58.0),
    '04': ('2:14 AM', 'അവളുടെ വോയ്സ് മെസ്സേജ്', 30.0),
    '05': ('ഒരു ഗിഫ്റ്റ്', 'പക്ഷേ എവിടേക്ക് അയക്കും?', None),
    '06': ('അവളുടെ വശം', 'ഈ ഗിഫ്റ്റ് കണ്ടപ്പോൾ', None),
    '07': ('ഒരു മുന്നറിയിപ്പ്', 'കിരൺ പറഞ്ഞത് ശരിയാണോ?', None),
    '08': ('അയക്കാത്ത കത്ത്', 'എല്ലാം എഴുതി, പക്ഷേ...', 64.0),
    '09': ('23 വ്യൂസ്', 'അതിൽ 23ഉം ഞാൻ', None),
    '10': ('ഫിനാലെ', 'മാസങ്ങൾക്ക് ശേഷം...', 64.0),
}


def build(ep, tmp):
    top, sub, ff = HOOK[ep]
    FF, LAB = (FF_S, FF_S) if ep in SHORT else (globals()['FF'], globals()['LAB'])
    src = SRC.format(ep)
    lab = label(top, sub, GOLD, os.path.join(tmp, 'lab.png'))
    out = f'{OUT}/ONE_REPLY_ep{ep}_ml_9x16.mp4'
    labf = f"[L]format=rgba,fade=t=out:st={LAB - .3}:d=0.3:alpha=1[lab]"  # used when there is no flash-forward
    if ff is None:
        fc = f"[1:v]{labf[3:]};[0:v][lab]overlay=0:0:eof_action=pass,format=yuv420p[vo]"
        run(['-i', src, '-loop', '1', '-t', str(LAB), '-i', lab, '-filter_complex', fc.replace('[1:v]format', '[1:v]format'),
             '-map', '[vo]', '-map', '0:a'] + ENC + [out])
        return out
    fc = (f"[0:v]fps=24,scale=w='1080*(1+0.05*t/{FF})':h=-2:eval=frame,crop=1080:1920,setsar=1[f];"
          f"[1:v]fps=24,scale=1080:1920,setsar=1[e];[f][e]concat=n=2:v=1:a=0[v];"
          f"[3:v]format=rgba,fade=t=out:st={LAB - .3}:d=0.3:alpha=1[lab];[v][lab]overlay=0:0:eof_action=pass,format=yuv420p[vo];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-4dB,afade=t=in:d=0.05,afade=t=out:st={FF - .25}:d=0.25[sa];"
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo[ea];[sa][ea]concat=n=2:v=0:a=1[ao]")
    run(['-ss', str(ff), '-t', str(FF), '-i', src, '-i', src, '-ss', '45.3', '-t', str(FF), '-i', OR_SONG,
         '-loop', '1', '-t', str(LAB), '-i', lab, '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]'] + ENC + [out])
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for e in (sys.argv[1:] or sorted(HOOK)):
        with tempfile.TemporaryDirectory() as tmp:
            print(build(e, tmp))

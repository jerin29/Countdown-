"""ONE REPLY recap pass (11 Dec): 2.2 s "previously" card before Ep4–10.
A moving shot from the previous episode (muted, darkened, slow push) + gold "ഇതുവരെ…" (so far) label + one-line recap,
over the title-song chorus; then the hooked episode plays unchanged.
Input: love-story/hooked/ONE_REPLY_epNN_ml_9x16.mp4 -> love-story/recap/ONE_REPLY_epNN_ml_9x16.mp4
Usage: python3 recap.py [04 05 ...] | --sheet out.jpg"""
import os, sys, tempfile, subprocess
sys.path.insert(0, '/home/user/Countdown-/schedule')
from fillers import run, ENC, OR_SONG
from gapfill import label

HK = '/home/user/Countdown-/love-story/hooked/ONE_REPLY_ep{}_ml_9x16.mp4'
OUT = '/home/user/Countdown-/love-story/recap'
GOLD = (245, 205, 140)
D = 2.2
# ep: (recap line, previous-episode source time)
RECAP = {
    '04': ('അവൻ ആ മെസ്സേജ് അയച്ചു…', 50.0),
    '05': ('അവളുടെ വോയ്സ് മെസ്സേജ് വന്നു', 45.0),
    '06': ('അവൻ ഒരു ഗിഫ്റ്റ് അയച്ചു', 39.0),
    '07': ('ഗിഫ്റ്റ് കണ്ട് അവൾ പേടിച്ചു', 55.0),
    '08': ('കിരൺ സത്യം മുഖത്ത് പറഞ്ഞു', 50.0),
    '09': ('എല്ലാം എഴുതി… പക്ഷേ അയച്ചില്ല', 55.0),
    '10': ('എല്ലാ രാത്രിയും ഒരു റീൽ', 18.5),
}


def prev(ep): return f'{int(ep) - 1:02d}'


def build(ep, tmp):
    line, t = RECAP[ep]
    lab = label('ഇതുവരെ…', line, GOLD, os.path.join(tmp, f'lab{ep}.png'))
    out = f'{OUT}/ONE_REPLY_ep{ep}_ml_9x16.mp4'
    fc = (f"[0:v]fps=24,scale=w='1080*(1+0.04*t/{D})':h=-2:eval=frame,crop=1080:1920,setsar=1,eq=brightness=-0.08:saturation=0.8[r];"
          f"[r][3:v]overlay=0:0,format=yuv420p,fade=t=out:st={D - .15}:d=0.15[rv];"
          f"[1:v]fps=24,scale=1080:1920,setsar=1[e];[rv][e]concat=n=2:v=1:a=0[vo];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-6dB,afade=t=in:d=0.05,afade=t=out:st={D - .3}:d=0.3[sa];"
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo[ea];[sa][ea]concat=n=2:v=0:a=1[ao]")
    run(['-ss', str(t), '-t', str(D), '-i', HK.format(prev(ep)), '-i', HK.format(ep), '-ss', '45.3', '-t', str(D), '-i', OR_SONG,
         '-loop', '1', '-t', str(D), '-i', lab, '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]'] + ENC + [out])
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        if sys.argv[1:2] == ['--sheet']:
            fr = []
            for ep, (line, t) in RECAP.items():
                lab = label('ഇതുവരെ…', line, GOLD, os.path.join(tmp, f'l{ep}.png'))
                f = os.path.join(tmp, f'{ep}.jpg')
                run(['-ss', str(t + 1), '-i', HK.format(prev(ep)), '-i', lab, '-filter_complex',
                     '[0:v]eq=brightness=-0.08:saturation=0.8[b];[b][1:v]overlay,scale=270:480', '-frames:v', '1', f])
                fr.append(f)
            run(sum([['-i', f] for f in fr], []) + ['-filter_complex', f'hstack={len(fr)}', sys.argv[2]])
        else:
            for ep in (sys.argv[1:] or list(RECAP)):
                print(build(ep, tmp))

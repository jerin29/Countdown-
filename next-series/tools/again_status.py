"""AGAIN title song: 25 s status video (WhatsApp / Instagram story), chorus with on-screen lyrics + end card.
Cut from out/AGAIN_title_song_v1_ml_9x16.mp4 (build that first with again_song_video.py).
Usage: python3 again_status.py
"""
import os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

ROOT = '/home/user/Countdown-/next-series'
SRC = f'{ROOT}/out/AGAIN_title_song_v1_ml_9x16.mp4'
OUT = f'{ROOT}/out/AGAIN_title_song_status_9x16.mp4'
A0, A1 = 43.9, 64.6           # chorus in the song video
END0 = 170.4                  # end card section, 4.4 s
TAIL = 4.4
GOLD, CREAM = (246, 196, 92, 255), (255, 255, 255, 255)
LINES = [  # times relative to the status video start
    (0.6, 7.3, 'വീണ്ടും… ഞാൻ വീഴും,', 'വീണ്ടും ഞാൻ ഉയരും'),
    (7.3, 11.6, 'വീണ്ടും… ഈ കോർട്ടിൽ', 'എൻ പേര് മുഴങ്ങും'),
    (11.6, 17.4, 'Again, again —', 'തോൽവി ഒരു തുടക്കം'),
    (17.4, 20.7, 'Again, again —', 'ഇത് എന്റെ മടക്കം'),
]


def runs(s):
    return [(m.group(0), bool(re.match(r'[\u0D00-\u0D7F]', m.group(0)))) for m in re.finditer(r'[\u0D00-\u0D7F\u200C\u200D]+|[^\u0D00-\u0D7F\u200C\u200D]+', s)]


def draw_line(d, y, s, size, fill):
    ml, la = E.mlfont('Bold', size), E.font('Bold', size)
    parts = [(t, ml if m else la) for t, m in runs(s)]
    w = sum(d.textlength(t, font=f) for t, f in parts)
    x = (1080 - w) / 2
    for t, f in parts:
        d.text((x, y), t, font=f, fill=fill, anchor='ls')
        x += d.textlength(t, font=f)


def lyric_png(l1, l2, path):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for layer, off, c1, c2 in ((sh, 5, (0, 0, 0, 235), (0, 0, 0, 235)), (im, 0, GOLD, CREAM)):
        d = ImageDraw.Draw(layer)
        draw_line(d, 1500 + off, l1, 70, c1)
        draw_line(d, 1600 + off, l2, 70, c2)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    Image.alpha_composite(sh, im).save(path)


def main():
    tmp = tempfile.mkdtemp()
    pngs = []
    for i, (t0, t1, l1, l2) in enumerate(LINES):
        p = f'{tmp}/l{i}.png'; lyric_png(l1, l2, p); pngs.append((p, t0, t1))
    dur = (A1 - A0) + TAIL
    inputs = ['-ss', str(A0), '-t', str(A1 - A0), '-i', SRC, '-ss', str(END0), '-t', str(TAIL), '-i', SRC,
              '-ss', str(A0), '-t', str(dur), '-i', SRC]
    for p, _, _ in pngs: inputs += ['-loop', '1', '-t', f'{(A1 - A0) + TAIL:.2f}', '-i', p]
    fc = '[0:v][1:v]concat=n=2:v=1:a=0,setpts=PTS-STARTPTS[v0];'
    last = 'v0'
    for i, (_, t0, t1) in enumerate(pngs):
        fc += f"[{last}][{3 + i}:v]overlay=0:0:enable='between(t,{t0:.2f},{t1 - .05:.2f})'[v{i + 1}];"
        last = f'v{i + 1}'
    fc += f'[{last}]fade=t=in:st=0:d=0.4,fade=t=out:st={dur - .5:.2f}:d=0.5[vout];'
    fc += f'[2:a]afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 2.5:.2f}:d=2.5[aout]'
    cmd = ['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[vout]', '-map', '[aout]',
           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '24',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT]
    subprocess.run(cmd, check=True)
    print('wrote', OUT)


if __name__ == '__main__':
    main()

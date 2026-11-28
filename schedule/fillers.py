"""Gap-filler reels (Dec 2026), all cut from existing material — no credits.
Usage: python3 fillers.py [name ...]   -> schedule/fillers/out/<name>.mp4
"""
import os, sys, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import ep01 as E

ROOT = '/home/user/Countdown-'
OUT = f'{ROOT}/schedule/fillers/out'
TEASE = f'{ROOT}/horror-series/video/teasers/COUNTDOWN_ep{{:02d}}_teaser_ml.mp4'
LS = f'{ROOT}/love-story'
OR_EP = [f'{LS}/trial/out/ONE_REPLY_ep01_anime_ml_9x16.mp4'] + [f'{LS}/ep{n:02d}/out/ONE_REPLY_ep{n:02d}_anime_ml_9x16.mp4' for n in range(2, 10)] + \
        [f'{LS}/ep10/out/ONE_REPLY_ep10_backup_noclip_ml_9x16.mp4']
OR_SONG = f'{LS}/song/oru-reply-ml_master.mp3'
OR_SONGVID = f'{LS}/trial/out/ONE_REPLY_title_song_v1_ml_9x16.mp4'
AG_SONGVID = f'{ROOT}/next-series/out/AGAIN_title_song_v1_ml_9x16.mp4'
AN = f'{LS}/anime_test'
W, H = 1080, 1920
font, mlfont = E.font, E.mlfont
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.0', '-r', '24',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart']


def run(a): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)


def card(lines, path, bg=(8, 8, 14), alpha=255):
    """lines: [(text, 'ml'|'en', size, (r,g,b), y)]"""
    im = Image.new('RGBA', (W, H), bg + (alpha,))
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for t, f, s, c, y in lines:
        F = mlfont('Bold', s) if f == 'ml' else font('Bold', s) if f == 'enb' else font('SemiBold', s)
        sd.text((W / 2 + 3, y + 5), t, font=F, fill=(0, 0, 0, 200), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    for t, f, s, c, y in lines:
        F = mlfont('Bold', s) if f == 'ml' else font('Bold', s) if f == 'enb' else font('SemiBold', s)
        d.text((W / 2, y), t, font=F, fill=c + (255,), anchor='mm')
    im.save(path); return path


def card_clip(png, dur, path, audio=None, a_ss=0.0, a_fade=True):
    a = ['-loop', '1', '-t', str(dur), '-i', png]
    if audio: a += ['-ss', str(a_ss), '-t', str(dur), '-i', audio]
    else: a += ['-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo']
    vf = f"scale={W}:{H},fade=t=in:d=0.5,fade=t=out:st={dur - .6}:d=0.6,format=yuv420p"
    af = f"afade=t=in:d=0.3,afade=t=out:st={dur - 1.2}:d=1.2" if a_fade else 'anull'
    run(a + ['-map', '0:v', '-map', '1:a', '-vf', vf, '-af', af, '-shortest'] + ENC + [path]); return path


def seg(src, ss, dur, path, fade=.25, mute=False):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fade=t=in:d={fade},fade=t=out:st={dur - fade}:d={fade},format=yuv420p"
    a = ['-ss', str(ss), '-t', str(dur), '-i', src]
    if mute:
        run(a + ['-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a', '-vf', vf, '-shortest'] + ENC + [path])
    else:
        run(a + ['-vf', vf, '-af', f"afade=t=in:d={fade},afade=t=out:st={dur - fade}:d={fade}"] + ENC + [path])
    return path


def concat(parts, out, music=None, m_ss=0.0, m_db=-2.0, keep_db=-14.0):
    lst = out + '.txt'
    with open(lst, 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    tmp = out.replace('.mp4', '_cat.mp4')
    run(['-f', 'concat', '-safe', '0', '-i', lst] + ENC + [tmp])
    if music:
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', tmp], capture_output=True, text=True).stdout)
        run(['-i', tmp, '-ss', str(m_ss), '-t', str(dur), '-i', music, '-filter_complex',
             f"[0:a]volume={10 ** (keep_db / 20)}[a0];[1:a]volume={10 ** (m_db / 20)},afade=t=in:d=0.5,afade=t=out:st={dur - 2}:d=2[a1];"
             f"[a0][a1]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]", '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
             '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out])
    else:
        run(['-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out])
    os.remove(tmp); os.remove(lst); print(out)


def kb_still(img, dur, path, z0=1.0, z1=1.08):
    """Ken Burns on a still (centre zoom), silent."""
    base = cv2.resize(cv2.imread(img), (W, H), interpolation=cv2.INTER_CUBIC); fr = int(dur * 24)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                           '-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a', '-shortest'] + ENC + [path],
                          stdin=subprocess.PIPE)
    for i in range(fr):
        k = i / max(1, fr - 1); z = z0 + (z1 - z0) * k
        M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
        f = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a = min(1, i / 12, (fr - i) / 12)
        ff.stdin.write((f.astype(np.float32) * a).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); return path


def build(name, tmp):
    T = lambda n: os.path.join(tmp, n)
    if name in ('s1_recap_dec2', 's1_recap_dec28'):
        parts = [seg(TEASE.format(n), 1.0, 5.4, T(f'c{n}.mp4')) for n in range(1, 11)]
        if name == 's1_recap_dec2':
            lines = [('COUNTDOWN', 'enb', 120, (240, 230, 220), 760), ('സീസൺ 1, മുഴുവൻ കഥ', 'ml', 62, (230, 70, 60), 900),
                     ('എപ്പിസോഡ് 1 മുതൽ കാണൂ', 'ml', 56, (235, 228, 214), 1060), ('പ്രൊഫൈലിൽ', 'ml', 56, (235, 228, 214), 1140)]
        else:
            lines = [('COUNTDOWN', 'enb', 120, (240, 230, 220), 760), ('സീസൺ 2', 'ml', 90, (230, 70, 60), 910),
                     ('ജനുവരി 1 മുതൽ', 'ml', 64, (235, 228, 214), 1050), ('എല്ലാ രാത്രിയും 9 മണിക്ക്', 'ml', 50, (210, 200, 190), 1140)]
        parts.append(card_clip(card(lines, T('card.png')), 5.0, T('card.mp4')))
        concat(parts, f'{OUT}/{name}.mp4')
    elif name == 'or_cover_reveal':
        im = Image.open(f'{LS}/covers/ONE_REPLY_cover_song.jpg').convert('RGBA'); d = ImageDraw.Draw(im)
        d.rounded_rectangle([190, 1690, 890, 1800], 55, fill=(200, 60, 90, 235))
        d.text((540, 1745), 'ഡിസംബർ 8, രാത്രി 9 മണി', font=mlfont('Bold', 50), fill=(255, 255, 255, 255), anchor='mm')
        im.convert('RGB').save(T('cov.jpg'))
        v = kb_still(T('cov.jpg'), 12.0, T('cov.mp4'), 1.0, 1.08)
        concat([v], f'{OUT}/{name}.mp4', music=OR_SONG, m_ss=45.3, m_db=0, keep_db=-60)
    elif name == 'or_real_story_intro':
        a = seg(OR_EP[0], 0.0, 16.0, T('a.mp4'))
        lines = [('ഇതൊരു', 'ml', 70, (235, 228, 214), 720), ('യഥാർത്ഥ കഥയാണ്.', 'ml', 90, (250, 236, 210), 830),
                 ('ഒരു റിപ്ലൈ', 'ml', 120, (244, 226, 196), 1060), ('ഡിസംബർ 9 മുതൽ, രാത്രി 9 മണിക്ക്', 'ml', 50, (245, 205, 140), 1200)]
        b = card_clip(card(lines, T('c.png')), 5.0, T('b.mp4'), audio=OR_SONG, a_ss=45.3)
        concat([a, b], f'{OUT}/{name}.mp4')
    elif name == 'or_chorus30':
        a = seg(OR_SONGVID, 44.8, 25.0, T('a.mp4'))
        lines = [('ഒരു റിപ്ലൈ', 'ml', 140, (244, 226, 196), 800), ('ടൈറ്റിൽ സോങ്', 'ml', 60, (235, 225, 210), 950),
                 ('December 8 · 9 PM', 'en', 56, (245, 205, 140), 1050)]
        b = card_clip(card(lines, T('c.png')), 5.0, T('b.mp4'), audio=OR_SONG, a_ss=69.8)
        concat([a, b], f'{OUT}/{name}.mp4')
    elif name == 'again_poster_reveal':
        a = seg(AG_SONGVID, 0.0, 12.0, T('a.mp4'), fade=.3)
        lines = [('AGAIN', 'enb', 220, (250, 244, 232), 700), ('വീണ്ടും', 'ml', 76, (246, 196, 92), 870),
                 ('ഒരു യഥാർത്ഥ കഥ', 'ml', 52, (235, 228, 214), 1000), ('#23', 'enb', 64, (235, 228, 214), 1090), ('ജനുവരിയിൽ', 'ml', 70, (230, 60, 60), 1200)]
        im = Image.open(f'{ROOT}/next-series/poster/AGAIN_poster_A_jump.jpg').convert('RGB'); im.save(T('pA.jpg'))
        p = kb_still(T('pA.jpg'), 6.0, T('p.mp4'), 1.08, 1.0)
        b = card_clip(card(lines, T('c.png')), 4.0, T('b.mp4'))
        concat([a, p, b], f'{OUT}/{name}.mp4', music=f'{ROOT}/next-series/song/again-ml-v1_master.mp3', m_ss=0.0, m_db=0, keep_db=-60)
    elif name in ('or_recap60', 'or_christmas'):
        picks = [(0, 40), (1, 30), (2, 62), (3, 26), (4, 12), (5, 28), (6, 31), (7, 62), (8, 56), (9, 64)] if name == 'or_recap60' else \
                [(3, 26), (3, 9), (8, 56), (9, 64)]
        L = 5.0 if name == 'or_recap60' else 4.0
        parts = [seg(OR_EP[i], s, L, T(f'r{j}.mp4'), mute=True) for j, (i, s) in enumerate(picks)]
        if name == 'or_recap60':
            lines = [('ഒരു റിപ്ലൈ', 'ml', 140, (244, 226, 196), 800), ('മുഴുവൻ കഥ', 'ml', 70, (245, 205, 140), 960),
                     ('എപ്പിസോഡ് 1 മുതൽ കാണൂ', 'ml', 52, (230, 222, 210), 1090), ('പ്രൊഫൈലിൽ', 'ml', 52, (230, 222, 210), 1170)]
        else:
            lines = [('Merry Christmas', 'enb', 110, (250, 236, 210), 780), ('ക്രിസ്മസ് ആശംസകൾ', 'ml', 70, (230, 80, 80), 920),
                     ('ഒരു റിപ്ലൈ, ആദിയും മഞ്ജുഷയും', 'ml', 46, (230, 222, 210), 1040)]
        parts.append(card_clip(card(lines, T('c.png')), 5.0, T('c.mp4')))
        concat(parts, f'{OUT}/{name}.mp4', music=OR_SONG, m_ss=45.3, m_db=0, keep_db=-60)
    elif name == 'again_chorus':
        a = seg(AG_SONGVID, 44.5, 20.0, T('a.mp4'), fade=.2)
        lines = [('AGAIN', 'enb', 220, (250, 244, 232), 760), ('വീണ്ടും', 'ml', 76, (246, 196, 92), 930), ('ജനുവരിയിൽ', 'ml', 64, (230, 60, 60), 1060)]
        b = card_clip(card(lines, T('c.png')), 4.0, T('b.mp4'), audio=f'{ROOT}/next-series/song/again-ml-v1_master.mp3', a_ss=64.5)
        concat([a, b], f'{OUT}/{name}.mp4')


ALL = ['s1_recap_dec2', 'or_cover_reveal', 'or_real_story_intro', 'or_chorus30', 'again_poster_reveal', 'or_recap60', 'or_christmas',
       's1_recap_dec28', 'again_chorus']

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[1:] or ALL):
        with tempfile.TemporaryDirectory() as tmp: build(n, tmp)

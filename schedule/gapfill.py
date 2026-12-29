"""Gap-day reels: kp_lineup (4 Dec) and heist_recap (29 Dec). Cut from existing material, no credits.
Usage: python3 gapfill.py [kp_lineup] [heist_recap]  -> schedule/fillers/out/<name>.mp4
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import fillers as F
from fillers import card, card_clip, seg, concat, run, W, H, ENC, OUT, OR_SONG, OR_SONGVID, ROOT

HEIST = f'{ROOT}/specials/heist/out/POROTTA_HEIST_part{{}}_ml_9x16.mp4'
HEIST_SONGVID = f'{ROOT}/specials/heist/out/POROTTA_HEIST_title_song_9x16.mp4'
HEIST_SONG = f'{ROOT}/specials/song/porotta-heist-title-song.mp3'
CD2 = f'{ROOT}/horror-series/season2/song/video/out/COUNTDOWN_S2_title_song_promo_ml.mp4'


def seg_lab(src, ss, dur, png, path, fade=.25):
    """Segment with its own audio and a transparent label PNG faded in on top."""
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[v];"
          f"[1:v]format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1[o];"
          f"[v][o]overlay=0:0:shortest=1,fade=t=in:d={fade},fade=t=out:st={dur - fade}:d={fade},format=yuv420p[vo]")
    run(['-ss', str(ss), '-t', str(dur), '-i', src, '-loop', '1', '-t', str(dur), '-i', png, '-filter_complex', fc,
         '-map', '[vo]', '-map', '0:a', '-af', f"afade=t=in:d={fade},afade=t=out:st={dur - fade}:d={fade}"] + ENC + [path])
    return path


def label(top, sub, col, path):
    """Top banner on a dark band, transparent elsewhere."""
    from PIL import Image, ImageDraw
    card([(top, 'ml' if not top.isascii() else 'enb', 96, (250, 240, 225), 250), (sub, 'ml', 56, col, 365)], path, alpha=0)
    im = Image.open(path).convert('RGBA'); band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, 160, W, 440], fill=(0, 0, 0, 120)); band.alpha_composite(im); band.save(path)
    return path


def build(name, tmp):
    T = lambda n: os.path.join(tmp, n)
    if name == 'kp_lineup':
        intro = card_clip(card([('KILI POYI', 'enb', 130, (250, 240, 225), 760), ('PRODUCTIONS', 'enb', 64, (245, 205, 140), 880),
                                ('3 പുതിയ കഥകൾ വരുന്നു', 'ml', 64, (235, 228, 214), 1040)], T('i.png')), 3.5, T('i.mp4'), audio=OR_SONG, a_ss=41.3)
        a = seg_lab(OR_SONGVID, 44.8, 6.0, label('ഒരു റിപ്ലൈ', 'ഡിസംബർ 8, രാത്രി 9 മണി', (245, 190, 200), T('la.png')), T('a.mp4'))
        b = seg_lab(HEIST_SONGVID, 78.0, 6.0, label('POROTTA HEIST', 'ഡിസംബർ 20, ഒരു സത്യകഥ', (250, 190, 90), T('lb.png')), T('b.mp4'))
        c = seg_lab(CD2, 6.0, 6.0, label('COUNTDOWN 2', 'ഡിസംബർ 31, നാൽപത് മണിയൊച്ച', (230, 80, 70), T('lc.png')), T('c.mp4'))
        end = card_clip(card([('ഫോളോ ചെയ്യൂ', 'ml', 110, (250, 240, 225), 760), ('ഒരു കഥയും മിസ്സാക്കരുത്', 'ml', 60, (245, 205, 140), 900),
                              ('എല്ലാ രാത്രിയും 9 മണിക്ക്', 'ml', 56, (235, 228, 214), 1010), ('@kili_poyi_ai', 'en', 54, (210, 200, 190), 1110)],
                             T('e.png')), 4.5, T('e.mp4'), audio=OR_SONG, a_ss=69.8)
        concat([intro, a, b, c, end], f'{OUT}/{name}.mp4')
    elif name == 'heist_recap':
        picks = [(1, 0.5, 3.5), (1, 12, 3.5), (2, 12, 4), (2, 26, 3.5), (2, 43, 3.5), (2, 66, 4), (3, 1, 4), (3, 24, 4), (3, 60, 4)]
        parts = [seg(HEIST.format(p), s, d, T(f'h{j}.mp4'), mute=True) for j, (p, s, d) in enumerate(picks)]
        parts.append(card_clip(card([('POROTTA', 'enb', 150, (250, 240, 225), 700), ('HEIST', 'enb', 150, (250, 160, 50), 850),
                                     ('3 ഭാഗങ്ങളും പാട്ടും പ്രൊഫൈലിൽ', 'ml', 56, (235, 228, 214), 1010),
                                     ('നിങ്ങളുടെ ഹോസ്റ്റൽ കഥ', 'ml', 56, (245, 205, 140), 1110), ('മെസ്സേജ് ചെയ്യൂ', 'ml', 56, (245, 205, 140), 1190)], T('e.png')), 5.0, T('e.mp4')))
        concat(parts, f'{OUT}/{name}.mp4', music=HEIST_SONG, m_ss=48.0, m_db=0, keep_db=-60)


if __name__ == '__main__':
    for n in (sys.argv[1:] or ['kp_lineup', 'heist_recap']):
        with tempfile.TemporaryDirectory() as tmp: build(n, tmp)

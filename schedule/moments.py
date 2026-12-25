"""ONE REPLY "moment" reels: short, stand-alone cuts from aired episodes, each with a hook label and a
'full story on the profile' end card. Cuts land between voice lines (timings from the episode builders).
Usage: python3 moments.py [m1 m2 m3 m4]  -> schedule/fillers/out/or_moment_<n>.mp4
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from fillers import card, card_clip, seg, concat, OUT, OR_SONG
from gapfill import seg_lab, label

EP = '/home/user/Countdown-/love-story/endcard_fix/ONE_REPLY_ep{:02d}_ml_9x16.mp4'

# name: (episode, [(start, end), ...], hook top line, hook sub line)
M = {
    'm1': (1, [(0.0, 7.2), (26.5, 35.0), (40.8, 48.6), (69.5, 76.0)], '2:14 AM', 'അഞ്ചു ലക്ഷം പേരിൽ ഒരാൾ'),
    'm2': (3, [(0.0, 7.2), (26.5, 35.0), (56.0, 63.5), (68.5, 75.0)], 'You treat me?! 🙈', 'ഞാൻ അയച്ച ആ മെസ്സേജ്'),
    'm3': (4, [(0.0, 24.2), (33.0, 47.0)], '2:14 AM', 'ഒമ്പത് സെക്കൻഡ്'),
    'm4': (7, [(0.0, 27.0), (44.8, 55.0)], 'ഒരു കൂട്ടുകാരൻ', 'ഇങ്ങനെ ഒരാൾ വേണം'),
}


def build(name, tmp):
    ep, cuts, top, sub = M[name]
    T = lambda n: os.path.join(tmp, n)
    src = EP.format(ep)
    parts = []
    for i, (a, b) in enumerate(cuts):
        if i == 0:   # hook label only over the first 4.5 s, then the clean picture
            lab = label(top.replace(' 🙈', ''), sub, (245, 205, 140), T('lab.png'))
            parts.append(seg_lab(src, a, 4.5, lab, T('s0a.mp4'), fade=.01))
            parts.append(seg(src, a + 4.5, b - a - 4.5, T('s0b.mp4'), fade=.01))
        else:
            parts.append(seg(src, a, b - a, T(f's{i}.mp4'), fade=.15))
    parts.append(card_clip(card([('ഒരു റിപ്ലൈ', 'ml', 140, (244, 226, 196), 760), ('മുഴുവൻ കഥ പ്രൊഫൈലിൽ', 'ml', 60, (245, 205, 140), 910),
                                 ('എല്ലാ രാത്രിയും 9 മണിക്ക്', 'ml', 52, (230, 222, 210), 1010), ('@kili_poyi_ai', 'en', 50, (210, 200, 190), 1100)],
                                T('end.png')), 3.5, T('end.mp4'), audio=OR_SONG, a_ss=45.3))
    concat(parts, f'{OUT}/or_moment_{name}.mp4')


if __name__ == '__main__':
    for n in (sys.argv[1:] or list(M)):
        with tempfile.TemporaryDirectory() as tmp: build(n, tmp)

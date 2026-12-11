"""Reel cover images for ഒരു റിപ്ലൈ (1080x1920). Text sits inside the centre 1080x1350 band so the
profile grid (3:4 crop) still shows the title. Usage: python3 covers.py [key ...]  -> love-story/covers/*.jpg
"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep01 as E

AN = '/home/user/Countdown-/love-story/anime_test'
OUT = '/home/user/Countdown-/love-story/covers'
W, H = 1080, 1920
GOLD, CREAM = (240, 205, 150), (246, 236, 220)

# key: (image, focus y 0..1, badge, title, hook)
COVERS_ML = {
    'song': ('manjusha_sunrise', .45, 'ടൈറ്റിൽ സോങ്', 'ഒരു റിപ്ലൈ', 'ഒരു റിപ്ലൈക്കായി കാത്തിരുന്ന ഒരാൾ'),
    'ep01': ('aadhi_214am', .5, 'എപ്പിസോഡ് 1', '2:14 AM', 'ഉറക്കം വരാത്ത രാത്രി… ഒരു റീൽ'),
    'ep02': ('e2_busstop', .5, 'എപ്പിസോഡ് 2', 'ചുവര്', 'അവൾക്ക് എന്റെ മെസ്സേജ് എത്തുന്നില്ല'),
    'ep03': ('e3_buzz', .55, 'എപ്പിസോഡ് 3', 'കൊളാബ് പേജ്', 'അവസാനം… ആ മെസ്സേജ് അയച്ചു'),
    'ep04': ('e4_call', .5, 'എപ്പിസോഡ് 4', 'ഒരു റിപ്ലൈ', 'അവൾ എനിക്ക് റിപ്ലൈ ചെയ്തു!'),
    'ep05': ('e5_gift', .55, 'എപ്പിസോഡ് 5', 'അടുത്തേക്ക്', 'ഗിഫ്റ്റ് അയക്കണം… പക്ഷേ എവിടേക്ക്?'),
    'ep06': ('e6_fade', .45, 'എപ്പിസോഡ് 6', 'സമ്മാനം', 'ഇവന് എന്റെ വീട് എങ്ങനെ അറിയാം?'),
    'ep07': ('e7_shock', .4, 'എപ്പിസോഡ് 7', 'മുന്നറിയിപ്പ്', 'ഞാൻ... അവളെ പേടിപ്പിച്ചു'),
    'ep08': ('e8_reading', .5, 'എപ്പിസോഡ് 8', 'അയക്കാത്ത കത്ത്', 'അയച്ചാൽ… അതും ഒരു പേടി'),
    'ep09': ('e9_filming', .45, 'എപ്പിസോഡ് 9', 'ഇഷ്ടം കൊണ്ട്', '23 വ്യൂസിൽ നിന്ന് ഒരു മില്യൺ വരെ'),
    'ep10': ('e10_terrace', .42, 'ഫിനാലെ', 'ഒരു റിപ്ലൈ മതി', 'ചില ഇഷ്ടങ്ങൾ… ഒരു റിപ്ലൈയിൽ പൂർണമാണ്'),
}

# English covers (creator's choice, 3 Dec): same pictures, English text
COVERS = {
    'song': ('manjusha_sunrise', .45, 'TITLE SONG', 'One Reply', 'Someone who waited for one reply'),
    'chorus': ('manjusha_portrait', .45, 'SONG PREVIEW', 'One Reply', 'Full title song tomorrow · 9 PM'),
    'truestory': ('aadhi_rooftop', .5, 'A TRUE STORY', 'One Reply', '2:14 AM · one reel · one in five lakh'),
    'teaser': ('aadhi_wonder', .42, 'NEW SERIES', 'One Reply', 'Song Dec 8 · Episode 1 Dec 9 · 9 PM'),
    'ep01': ('aadhi_214am', .5, 'EPISODE 1', '2:14 AM', 'A sleepless night… and one reel'),
    'ep02': ('e2_busstop', .5, 'EPISODE 2', 'The Wall', "My messages don't reach her"),
    'ep03': ('e3_buzz', .55, 'EPISODE 3', 'Collab Page', 'Finally… I sent that message'),
    'ep04': ('e4_call', .5, 'EPISODE 4', 'One Reply', 'She replied to me!'),
    'ep05': ('e5_gift', .55, 'EPISODE 5', 'Closer', 'A gift to send… but where?'),
    'ep06': ('e6_fade', .45, 'EPISODE 6', 'The Gift', 'How does he know my house?'),
    'ep07': ('e7_shock', .4, 'EPISODE 7', 'The Warning', 'I… scared her'),
    'ep08': ('e8_reading', .5, 'EPISODE 8', 'The Unsent Letter', 'If I send it… that is fear too'),
    'ep09': ('e9_filming', .45, 'EPISODE 9', 'Out of Love', 'From 23 views to a million'),
    'ep10': ('e10_terrace', .42, 'FINALE', 'One Reply Is Enough', 'Some loves are complete with one reply'),
}


LOW = {'chorus'}   # covers whose picture has the face in the top band


def is_en(t): return not any('\u0d00' <= c <= '\u0d7f' for c in t)


def tf_for(t, weight):
    return (lambda z: E.font(weight, z)) if is_en(t) else (lambda z: E.mlfont(weight, z))


def fit(d, text, f, size, maxw):
    while d.textlength(text, font=f(size)) > maxw and size > 30: size -= 4
    return f(size)


def make(key):
    img, fy, badge, title, hook = COVERS[key]
    im = cv2.imread(os.path.join(AN, img + '.jpg'))
    h, w = im.shape[:2]; s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    y0 = int(np.clip(fy * im.shape[0] - H / 2, 0, im.shape[0] - H)); x0 = (im.shape[1] - W) // 2
    im = im[y0:y0 + H, x0:x0 + W]
    base = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    # dark gradient from mid to the bottom of the safe band, light one at the top
    g = np.zeros((H, W, 4), np.uint8)
    ys = np.arange(H)[:, None]
    a = np.clip((ys - 950) / 650, 0, 1) * 225 + np.clip((420 - ys) / 420, 0, 1) * 120
    g[..., 3] = a.astype(np.uint8)
    base.alpha_composite(Image.fromarray(g, 'RGBA'))
    d = ImageDraw.Draw(base)
    ml = E.mlfont
    # badge pill (top of the safe band); LOW covers keep the face clear by putting badge + credit in the bottom block
    low = key in LOW
    by = 1130 if low else 370
    bf = tf_for(badge, 'Bold')(44); bw = d.textlength(badge, font=bf) + 70
    d.rounded_rectangle([(W - bw) / 2, by - 40, (W + bw) / 2, by + 40], 40, fill=(200, 60, 90, 235))
    d.text((W / 2, by), badge, font=bf, fill=(255, 255, 255, 255), anchor='mm')
    # presenter credit under the badge (or under the hook line for LOW covers)
    py = (1610, 1650) if low else (478, 522)
    pr = [((W / 2, py[0]), 'K I L I   P O Y I   P R O D U C T I O N S', E.font('SemiBold', 30), (246, 236, 220)),
          ((W / 2, py[1]), 'presents' if not low else '', E.font('Regular', 30), (240, 205, 150))]
    ps = Image.new('RGBA', (W, H)); pd = ImageDraw.Draw(ps)
    for xy, t, f, c in pr: pd.text((xy[0] + 2, xy[1] + 3), t, font=f, fill=(0, 0, 0, 220), anchor='mm')
    base.alpha_composite(ps.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(base)
    for xy, t, f, c in pr: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    # series name, heart, episode title, hook line — stacked above the bottom of the safe band
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    tf = fit(d, title, tf_for(title, 'Bold'), 150, W - 120)
    series = 'ONE REPLY' if is_en(title) else 'ഒരു റിപ്ലൈ'
    items = [((W / 2, 1180), series if key not in ('song', 'teaser', 'truestory', 'chorus') else '', tf_for(series, 'Bold')(64), GOLD),
             ((W / 2, 1360), title, tf, CREAM),
             ((W / 2, 1520 if key in LOW else 1530), hook, fit(d, hook, tf_for(hook, 'Regular'), 50, W - 120), (225, 220, 210))]
    for xy, t, f, c in items:
        if t: sd.text((xy[0] + 3, xy[1] + 5), t, font=f, fill=(0, 0, 0, 200), anchor='mm')
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(base)
    for xy, t, f, c in items:
        if t: d.text(xy, t, font=f, fill=c + (255,), anchor='mm')
    E.heart(d, W / 2, 1225 if key in LOW else 1260 if key not in ('song', 'teaser', 'truestory', 'chorus') else 1250, 22, fill=(237, 120, 140, 255), outline=(237, 120, 140, 255), w=2)
    os.makedirs(OUT, exist_ok=True)
    p = f'{OUT}/ONE_REPLY_cover_{key}.jpg'
    base.convert('RGB').save(p, quality=93); print(p)


if __name__ == '__main__':
    for k in (sys.argv[1:] or COVERS): make(k)

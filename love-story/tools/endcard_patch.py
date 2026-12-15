import sys, os, importlib, subprocess, numpy as np
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
LS = '/home/user/Countdown-/love-story'
# name: (module, video, start, thr, (a0,a1), (b0,b1))
EPS = {
 'ep01': ('ep01', f'{LS}/trial/out/ONE_REPLY_ep01_anime_ml_9x16.mp4', 76.6, 2.6, (0, .8), (5.8, 6.4)),
 'ep02': ('ep02_anime', f'{LS}/ep02/out/ONE_REPLY_ep02_anime_ml_9x16.mp4', 79.0, 2.4, (0, .8), (5.4, 6.0)),
 'ep03': ('ep03_anime', f'{LS}/ep03/out/ONE_REPLY_ep03_anime_ml_9x16.mp4', 76.0, 2.4, (0, .8), (5.4, 6.0)),
 'ep04': ('ep04_anime', f'{LS}/ep04/out/ONE_REPLY_ep04_anime_ml_9x16.mp4', 81.5, 1.8, (0, .6), (4.0, 4.5)),
 'ep05': ('ep05_anime', f'{LS}/ep05/out/ONE_REPLY_ep05_anime_ml_9x16.mp4', 79.0, 1.8, (0, .6), (4.4, 5.0)),
 'ep06': ('ep06_anime', f'{LS}/ep06/out/ONE_REPLY_ep06_anime_ml_9x16.mp4', 79.0, 1.8, (0, .6), (4.4, 5.0)),
 'ep07': ('ep07_anime', f'{LS}/ep07/out/ONE_REPLY_ep07_anime_ml_9x16.mp4', 77.0, 1.8, (0, .6), (4.4, 5.0)),
 'ep08': ('ep08_anime', f'{LS}/ep08/out/ONE_REPLY_ep08_anime_ml_9x16.mp4', 78.0, 1.8, (0, .6), (5.4, 6.0)),
 'ep09': ('ep09_anime', f'{LS}/ep09/out/ONE_REPLY_ep09_anime_ml_9x16.mp4', 79.0, 1.8, (.2, .8), (4.4, 5.0)),
 'ep10': ('ep10_anime', f'{LS}/ep10/out/ONE_REPLY_ep10_anime_ml_9x16.mp4', 78.0, 2.2, (0, .8), (7.2, 8.0)),
}
W, H, FPS = 1080, 1920, 24
def card(name, t):
    mod, _, st, thr, a, b = EPS[name]; M = importlib.import_module(mod)
    import ep01 as E
    lt = t - st; ui = M.endcard_ui(1 if lt > thr else 0)
    base = np.zeros((H, W, 3), np.float32) + np.array([16, 10, 10], np.float32) / 255
    return E.over(base, ui) * E.seg(lt, *a) * (1 - E.seg(lt, *b))
def grab(video, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', video, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)
def check(name, t):
    v = grab(EPS[name][1], t).astype(np.float32); c = np.clip(card(name, t) * 255, 0, 255)
    return float(np.abs(v - c).mean())
def patch(name, out):
    mod, video, st, *_ = EPS[name]
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', video, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'copy', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    i = 0; n = W * H * 3; changed = 0
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n: break
        t = i / FPS
        if t >= st:
            buf = (np.clip(card(name, t), 0, 1) * 255).astype(np.uint8).tobytes(); changed += 1
        enc.stdin.write(buf); i += 1
    enc.stdin.close(); enc.wait(); dec.wait(); print(name, 'frames', i, 'patched', changed, out)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'check':
        for nm in sys.argv[2:]:
            st = EPS[nm][2]; print(nm, [round(check(nm, st + d), 2) for d in (1.0, 4.0)], 'vs scene', round(check(nm, st - 3), 1))
    else:
        for nm in sys.argv[2:]: patch(nm, f'{LS}/endcard_fix/ONE_REPLY_{nm}_ml_9x16.mp4')

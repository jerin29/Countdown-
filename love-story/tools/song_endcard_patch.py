import sys, subprocess, numpy as np
sys.path.insert(0, '/home/user/Countdown-/love-story/tools')
import song_video as S
W, H, FPS, ST = 1080, 1920, 24, 168.4
def grab(v, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
mode, video, lyr = sys.argv[1], sys.argv[2], sys.argv[3] == '1'
S.SHOW_LYRICS = lyr
if mode == 'check':
    for t in (150.0, 166.0):
        print(t, round(float(np.abs(grab(video, t) - S.frame(t) * 255).mean()), 2))
else:
    out = sys.argv[4]
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', video, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', video, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'copy', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    i = 0; n = W * H * 3; c = 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n: break
        t = i / FPS
        if t >= ST: b = (S.frame(t) * 255).astype(np.uint8).tobytes(); c += 1
        enc.stdin.write(b); i += 1
    enc.stdin.close(); enc.wait(); print('frames', i, 'patched', c, out)

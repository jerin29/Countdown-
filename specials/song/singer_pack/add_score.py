"""Add a tanpura drone (C# Sa / G# Pa) and rain under the separated instrumental.
Usage: python add_score.py NO_VOCALS.wav RAIN.mp3 OUT.wav"""
import sys, subprocess, numpy as np, soundfile as sf
from numpy.fft import rfft, irfft
inst, sr = sf.read(sys.argv[1]); L = len(inst)
rms = lambda a: np.sqrt(np.mean(a ** 2))


def pluck(f0, dur):
    t = np.arange(int(dur * sr)) / sr; y = np.zeros_like(t)
    for h in range(1, 22):
        jaw = 1 + 1.5 * np.exp(-((t - 0.25) / 0.35) ** 2) * (h > 4)
        y += np.sin(2 * np.pi * f0 * h * t * (1 + 0.0004 * h)) / h ** 0.9 * jaw * np.exp(-t * (0.6 + 0.08 * h))
    return y * np.minimum(1, t / 0.01)


Sa, Pa = 138.59, 103.83
seq = [(Pa, 0.0), (Sa * 2, 0.62), (Sa * 2, 1.24), (Sa, 1.86)]; cyc = 2.48
P = [pluck(f, 6) for f, _ in seq]
dr = np.zeros((L + 10 * sr, 2)); t0 = 0.0
while t0 * sr < L:
    for k, (f, o) in enumerate(seq):
        s = int((t0 + o) * sr); pan = 0.35 if k % 2 else -0.35; y = P[k]
        dr[s:s + len(y), 0] += y * (1 - pan) / 2; dr[s:s + len(y), 1] += y * (1 + pan) / 2
    t0 += cyc
dr = dr[:L] / np.abs(dr[:L]).max()
fr = np.fft.rfftfreq(L, 1 / sr)
for c in range(2): dr[:, c] = irfft(rfft(dr[:, c]) / (1 + (fr / 3500) ** 4), L)
env = np.ones(L); fi = int(4 * sr); env[:fi] = np.linspace(0, 1, fi); env[-fi:] = np.linspace(1, 0, fi)
dr *= env[:, None]; dr *= rms(inst) / rms(dr) * 10 ** (-17 / 20)
w = sys.argv[3] + '.rain.wav'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', sys.argv[2], '-ar', str(sr), '-ac', '2', w])
r, _ = sf.read(w); xf = int(1.5 * sr); out = r.copy()
while len(out) < L:
    fade = np.linspace(0, 1, xf)[:, None]; out = np.concatenate([out[:-xf], out[-xf:] * (1 - fade) + r[:xf] * fade, r[xf:]])
r = out[:L]; T = np.arange(L) / sr; dur = L / sr
lvl = np.full(L, 10 ** (-26 / 20))
for a, b in [(0, 12), (115, 128), (dur - 12, dur)]: lvl[(T >= a) & (T < b)] = 10 ** (-18 / 20)
k = int(sr * 1.5); lvl = np.convolve(lvl, np.ones(k) / k, 'same')
r = r / rms(r) * rms(inst) * lvl[:, None]
mix = inst + dr + r
sf.write(sys.argv[3], mix / np.abs(mix).max() * 0.95, sr); print('ok', round(dur, 1))

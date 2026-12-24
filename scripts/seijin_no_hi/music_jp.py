# Soft festive background (koto-like pentatonic plucks, warm pad, light beat, 96 BPM), ducked under the voice.
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 21.6; N = int(DUR * SR); rng = np.random.default_rng(8)
def lp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'highpass', fs=SR, output='sos'), x)
def put(b, x, t, g):
    i = int(t * SR); n = min(len(x), len(b) - i)
    if n > 0: b[i:i + n] += x[:n] * g
def koto(f, d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * (3 + 2.5 * k)) / k for k in (1, 2, 3, 4, 5))
    return x * np.minimum(1, t / .002)
def pad(fs, d):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * (1 + dt) * t) for f in fs for dt in (-.003, 0, .003))
    return lp(x, 1800) * np.minimum(1, t / .6) * np.minimum(1, (d - t) / .6)
def kick():
    n = int(.3 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-t * 28)) / SR) * np.exp(-t * 10)
def shaker():
    n = int(.08 * SR); t = np.arange(n) / SR; return hp(rng.standard_normal(n), 6000) * np.exp(-t * 60)
B = 60 / 96; bar = 4 * B
SC = [293.7, 329.6, 392.0, 440.0, 493.9, 587.3, 659.3]          # D major pentatonic-ish (D E G A B)
CH = [(146.8, 220.0, 293.7), (123.5, 185.0, 246.9), (98.0, 146.8, 196.0), (110.0, 164.8, 220.0)]   # D Bm G A
PAT = [0, 2, 4, 3, 5, 4, 2, 1]
m = np.zeros(N)
for b in range(int(DUR / bar) + 1):
    t0 = b * bar; put(m, pad(CH[b % 4], bar + .6), t0, .05)
    for s, p in enumerate(PAT):
        if rng.random() < .85: put(m, koto(SC[(p + b) % len(SC)]), t0 + s * B / 2, .10)
    if b >= 1:
        for s in range(4): put(m, kick(), t0 + s * B, .35 if s % 2 == 0 else .22)
        for s in range(8): put(m, shaker(), t0 + s * B / 2, .12 if s % 2 else .07)
m[:int(.6 * SR)] *= np.linspace(0, 1, int(.6 * SR)); m[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
v, _ = sf.read(sys.argv[1]); v = v.mean(1); v = np.pad(v, (0, max(0, N - len(v))))[:N]
lvl = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same'))
duck = 1 - .5 * np.clip(lvl / max(lvl.max() * .15, 1e-9), 0, 1); duck = np.convolve(duck, np.ones(5760) / 5760, 'same')
music = m / np.sqrt((m ** 2).mean()) * 10 ** (-24 / 20) * duck
mix = v + music; mix /= max(1, np.abs(mix).max() / .95)
sf.write(sys.argv[2], np.stack([mix, mix], 1).astype('float32'), SR)

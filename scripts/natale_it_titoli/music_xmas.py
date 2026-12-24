# Original cheerful Christmas tune: sleigh bells, glockenspiel melody, bass, warm pad (130 BPM, C major).
import numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
SR = 48000; DUR = float(sys.argv[2]); N = int(DUR * SR); rng = np.random.default_rng(12)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
def put(b, x, t, g):
    i = int(t * SR); n = min(len(x), len(b) - i)
    if n > 0: b[i:i + n] += x[:n] * g
def glock(f, d=.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9) + .15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*20)) * np.exp(-t*4.5) * np.minimum(1, t/.001)
def bells(strong):
    n = int(.12 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(5):                                   # several jingles per shake
        o = int(rng.uniform(0, .02) * SR); m = n - o; tt = np.arange(m) / SR
        x[o:] += sum(np.sin(2*np.pi*f*tt + rng.uniform(0, 6)) for f in rng.uniform(4000, 9000, 3)) * np.exp(-tt * 40)
    return x * (1 if strong else .55)
def bass(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    return lp(np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t), 600) * np.exp(-t * 3) * np.minimum(1, t / .005)
def pad(fs, d):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(np.sin(2*np.pi*f*(1+dt)*t) for f in fs for dt in (-.003, 0, .003))
    return lp(x, 2000) * np.minimum(1, t/.3) * np.minimum(1, (d - t)/.3)
def kick():
    n = int(.25 * SR); t = np.arange(n) / SR; return np.sin(2*np.pi*np.cumsum(55+80*np.exp(-t*30))/SR) * np.exp(-t*12)
B = 60 / 130; bar = 4 * B
C, F, G, Am = (261.6, 329.6, 392.0), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6)
PROG = [C, F, G, C, Am, F, G, C]; ROOT = {C: 130.8, F: 87.3, G: 98.0, Am: 110.0}
# original melody (beats, note in Hz) over 2 bars, repeated with variations
E5, D5, C5, G5, A5, F5, B4, G4 = 659.3, 587.3, 523.3, 784.0, 880.0, 698.5, 493.9, 392.0
MEL = [[(0, E5), (1, G5), (2, E5), (2.5, D5), (3, C5)], [(0, A5), (1, G5), (2, F5), (3, E5)],
       [(0, D5), (1, E5), (1.5, F5), (2, G5), (3, D5)], [(0, C5), (1, E5), (2, G5)],
       [(0, A5), (1, G5), (2, E5), (3, C5)], [(0, F5), (1, A5), (2, G5), (3, F5)],
       [(0, E5), (1, D5), (2, B4), (3, D5)], [(0, C5), (2, G4), (3, C5)]]
m = np.zeros(N)
for b in range(int(DUR / bar) + 1):
    t0 = b * bar; ch = PROG[b % 8]
    put(m, pad(ch, bar + .3), t0, .035)
    for bt, f in MEL[b % 8]: put(m, glock(f), t0 + bt * B, .16)
    for s in range(4):
        put(m, bass(ROOT[ch], B * .95), t0 + s * B, .28 if s % 2 == 0 else .2)
        put(m, kick(), t0 + s * B, .3 if s % 2 == 0 else .15)
    for s in range(8): put(m, bells(s % 2 == 1), t0 + s * B / 2, .05)
m[:int(.15 * SR)] *= np.linspace(0, 1, int(.15 * SR)); m[-int(.9 * SR):] *= np.linspace(1, 0, int(.9 * SR))
m = m / np.sqrt((m ** 2).mean()) * 10 ** (-20 / 20)
fx, fsr = sf.read(sys.argv[1]); fx = fx if fx.ndim > 1 else np.stack([fx, fx], 1)
fx = np.pad(fx, ((0, max(0, N - len(fx))), (0, 0)))[:N]
mix = fx * 0.8 + np.stack([m, m], 1); mix /= max(1, np.abs(mix).max() / .95)
sf.write(sys.argv[3], mix.astype('float32'), SR)

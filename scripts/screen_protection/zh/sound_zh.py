# Background music (synth, 112 BPM) + sound effects for the screen-protector video, mixed under the German voice.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 22.05; N = int(DUR * SR); rng = np.random.default_rng(3)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)
def env(n, a, r):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def put(buf, x, t, g=1.0):
    i = int(t * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g

# ---------------- music ----------------
BPM = 112; B = 60 / BPM; mus = np.zeros(N)
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def snare():
    n = int(.22 * SR); return hp(rng.standard_normal(n), 1500) * env(n, .001, .05) * .5 + np.sin(2*np.pi*190*np.arange(n)/SR) * env(n, .001, .04) * .4
def hat():
    n = int(.06 * SR); return hp(rng.standard_normal(n), 7000) * env(n, .0005, .012)
def note(f, d, kind='pluck'):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == 'pluck':
        x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in (1, 2, 3, 4)); return x * env(n, .004, .18)
    if kind == 'pad':
        x = sum(np.sin(2 * np.pi * f * (1 + dt) * t) for dt in (-.004, 0, .004)); return x * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3)
    x = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t); return lp(x, 400) * env(n, .005, .25)   # bass
CH = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]   # C Am F G
ROOT = [65.4, 55.0, 43.7, 49.0]
bar = 4 * B; nb = int(DUR / bar) + 1
for b in range(nb):
    t0 = b * bar; ch = CH[b % 4]
    for f in ch: put(mus, note(f, bar), t0, .05)                      # pad
    for s in range(8):                                                 # 8th-note pluck arpeggio
        put(mus, note(ch[s % 3] * 2, .3), t0 + s * B / 2, .07)
    for s in range(4):
        put(mus, kick(), t0 + s * B, .55)
        put(mus, note(ROOT[b % 4], B * .9, 'bass'), t0 + s * B, .22)
        if s % 2: put(mus, snare(), t0 + s * B, .35)
    for s in range(8): put(mus, hat(), t0 + s * B / 2 + (B / 4 if s % 2 else 0) * 0, .18 if s % 2 else .1)
mus[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))
mus[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))

# ---------------- effects ----------------
fx = np.zeros(N)
def whoosh(d=.45):
    n = int(d * SR); t = np.arange(n) / SR; w = rng.standard_normal(n)
    sweep = np.concatenate([[0], np.cumsum(np.ones(n - 1))]) / n
    x = np.zeros(n)
    for k in range(0, n, 512):                                        # band moves up with time
        c = 400 + 3500 * sweep[k]; seg = w[k:k + 1024]
        if len(seg) < 64: break
        y = bp(seg, c * .6, min(c * 1.6, 20000)); x[k:k + len(y[:512])] += y[:512]
    return x * np.sin(np.pi * t / d) ** 2
def spray():
    n = int(.42 * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 2500, 11000) * np.minimum(1, t / .015) * np.exp(-np.maximum(0, t - .2) / .07)
def motor(d):
    n = int(d * SR); t = np.arange(n) / SR
    step = (np.sin(2 * np.pi * 180 * t) + .5 * np.sin(2 * np.pi * 360 * t)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 7 * t)))
    x = step * .5 + bp(rng.standard_normal(n), 300, 2500) * .5
    return x * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .3)
def tap():
    n = int(.08 * SR); return bp(rng.standard_normal(n), 800, 5000) * env(n, .0005, .012) + np.sin(2*np.pi*900*np.arange(n)/SR) * env(n, .0005, .02) * .4
def squeegee(d=.45):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1200, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 45 * t))
    return x * np.sin(np.pi * t / d)
def peel(d=.6):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for p in rng.choice(n - 200, size=int(d * 900), replace=False):    # crackly film release
        x[p:p + 120] += rng.uniform(.3, 1) * np.exp(-np.arange(120) / 15) * rng.choice([-1, 1])
    return bp(x, 1500, 9000) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .15) + bp(rng.standard_normal(n), 800, 4000) * .15 * np.sin(np.pi * t / d)
def wipe(d):
    n = int(d * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 400, 3000) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 2.2 * t))) * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .2)
def ding():
    n = int(1.4 * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, a, dcy in ((1568, 1, 3), (2349, .5, 4), (3136, .35, 6), (4699, .2, 8)))
    return x
def sparkle():
    out = np.zeros(int(1.0 * SR))
    for k in range(9):
        f = rng.uniform(3000, 7000); n = int(.12 * SR); t = np.arange(n) / SR
        put(out, np.sin(2 * np.pi * f * t) * np.exp(-t * 35), rng.uniform(0, .8), rng.uniform(.2, .5))
    return out
for t in (1.15, 3.0, 9.17, 19.07): put(fx, whoosh(), t, .35)        # scene changes
put(fx, motor(5.8), 3.25, .10)                                         # plotter cutting the film
put(fx, spray(), 9.45, .30); put(fx, spray(), 9.95, .25)               # cleaning spray
put(fx, wipe(2.8), 10.6, .08)                                          # cloth
put(fx, tap(), 14.3, .45)                                              # film placed on the screen
put(fx, squeegee(), 15.45, .22); put(fx, squeegee(.4), 16.05, .2)     # smoothing
put(fx, peel(), 17.05, .28)                                            # backing peeled off
put(fx, ding(), 19.25, .16); put(fx, sparkle(), 19.3, .18)            # good as new

# ---------------- mix ----------------
v, vsr = sf.read('zh/voice_zh_48k.wav'); v = v.mean(1) if v.ndim > 1 else v; v = np.pad(v, (0, max(0, N - len(v))))[:N]
lvl = np.sqrt(np.convolve(v ** 2, np.ones(int(.05 * SR)) / int(.05 * SR), 'same'))
duck = 1 - 0.55 * np.clip(lvl / (lvl.max() * .15), 0, 1)
duck = np.convolve(duck, np.ones(int(.12 * SR)) / int(.12 * SR), 'same')   # smooth sidechain
music = mus / np.sqrt((mus ** 2).mean()) * 10 ** (-25 / 20) * duck
mix = v + music
mix = mix / max(1, np.abs(mix).max() / 0.95)
sf.write('zh/music_zh.wav', music.astype('float32'), SR); sf.write('fx.wav', fx.astype('float32'), SR)
sf.write('zh/mix_zh.wav', np.stack([mix, mix], 1).astype('float32'), SR)
db = lambda a: round(10 * np.log10((a ** 2).mean() + 1e-12), 1)
print('voice', db(v), 'music', db(music), 'fx', db(fx), 'mix peak', round(np.abs(mix).max(), 2))

# Italian version of the Spanish Christmas ad: Italian subtitles + end cards re-lettered in Italian.
# Captions are composited on a transparent layer laid over the untouched source (audio copied).
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
W0, H0 = 1276, 718
W, H, FPS = 1920, 1080, 25
S = W / W0                       # scale from the source to the output
HQ = len(sys.argv) > 3 and sys.argv[3] == 'hq'
if not HQ: W, H, S = W0, H0, 1.0
U = '/tmp/claude-0/s/240825918804/scratchpad/fonts/urw/'
NHU = '/tmp/claude-0/s/240825918804/scratchpad/fonts/nhu/NHU-Regular.ttf'
SUB = None
SUBS = [(2.55, 6.2, "Mamma, come faceva la nonna le crocchette?"),
        (8.45, 11.3, "Aspetta, te lo racconta lei."),
        (12.25, 15.2, "Allora, tesoro, mi chiedi sempre la stessa cosa."),
        (15.25, 19.0, "Ti bagni un pochino le mani, due giratine e via."),
        (19.4, 22.6, "E non farmele così grandi, che sembrano polpette."),
        (27.8, 30.3, "Se ormai la sai a memoria,"),
        (30.35, 33.2, "perché ascolti sempre l'audio fino alla fine?"),
        (37.55, 39.6, "Perché alla fine..."),
        (41.15, 43.0, "mi dice che mi vuole bene."),
        (47.0, 49.4, "Va be', tesoro, mi dilungo come sempre."),
        (49.45, 51.3, "Un bacione, vita mia."),
        (51.55, 53.3, "Ti voglio tanto bene.")]
# end cards: (start, end, box rows/cols of the Spanish text, Spanish text, Italian text, font, text tone)
CARDS = [(58.10, 61.58, (318, 394, 60, 1216), "Hay cosas que no se pueden volver a grabar.", "Ci sono cose che non si possono registrare due volte.", 'Book', 'light'),
         (61.58, 65.02, (312, 400, 190, 1090), "Pero sí podemos protegerlas.", "Ma possiamo proteggerle.", 'Book', 'light'),
         (65.02, 68.26, (428, 488, 255, 1020), "Protegemos mucho más que tu móvil.", "Proteggiamo molto più del tuo telefono.", 'Book', 'dark'),
         (68.26, 74.4, (252, 370, 265, 1012), "Feliz Navidad", "Buon Natale", 'Book', 'dark')]

CARDS = [(a, b, tuple(int(round(v * S)) for v in box), es, it, k, tn) for a, b, box, es, it, k, tn in CARDS]
SUB = ImageFont.truetype(NHU.replace('Regular', 'Medium'), int(round(34 * S)))
SH = int(round(120 * S))

def sub_layer(text):
    m = Image.new('L', (W, SH)); d = ImageDraw.Draw(m)
    w = d.textlength(text, font=SUB); d.text(((W - w) / 2, 40 * S), text, font=SUB, fill=255)
    a = np.asarray(m, np.float32) / 255
    sh = np.asarray(m.filter(ImageFilter.GaussianBlur(4 * S)), np.float32) / 255
    return a, np.clip(sh * 1.5, 0, 1) * 0.6

def card_font(kind, es, box):
    r0, r1, c0, c1 = box; target = None
    return kind
cache = {}
M = int(round(30 * S))

def card_assets(ci, ref):
    """Fit the font size to the Spanish line's measured width, then lay out the Italian line."""
    s0, s1, (r0, r1, c0, c1), es, it, kind, tone = CARDS[ci]
    reg = ref[r0:r1, c0:c1].astype(np.float32)
    bgc = np.median(np.concatenate([ref[r0:r1, max(0, c0 - M):c0].reshape(-1, 3), ref[r0:r1, c1:c1 + M].reshape(-1, 3)]), 0)
    diff = np.abs(reg - bgc).sum(2); ink = diff > 90
    cols = np.where(ink.any(0))[0]; rows = np.where(ink.any(1))[0]
    ink_w = cols[-1] - cols[0]; cy = r0 + (rows[0] + rows[-1]) / 2
    txt = np.percentile(reg[ink], 5 if tone == 'dark' else 95, axis=0) if tone == 'dark' else np.percentile(reg[ink], 95, axis=0)
    if tone == 'dark':      # darkest core of the letters
        lum = reg[ink].sum(1); txt = reg[ink][lum <= np.percentile(lum, 10)].mean(0)
    else:
        lum = reg[ink].sum(1); txt = reg[ink][lum >= np.percentile(lum, 90)].mean(0)
    size = 40
    for _ in range(30):
        f = ImageFont.truetype(NHU, size)
        b = f.getbbox(es); w = b[2] - b[0]
        size = max(8, int(round(size * ink_w / w)))
    f = ImageFont.truetype(NHU, size)
    b_es = f.getbbox(es); b_it = f.getbbox(it)
    base_off = cy - (b_es[1] + b_es[3]) / 2          # keep the same baseline as the Spanish line
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    wi = b_it[2] - b_it[0]
    if wi > W - 80 * S:                                     # too long: shrink to fit
        f = ImageFont.truetype(NHU, int(size * (W - 80 * S) / wi)); b_it = f.getbbox(it); wi = b_it[2] - b_it[0]
        base_off = cy - (f.getbbox(es)[1] + f.getbbox(es)[3]) / 2
    d.text(((W - wi) / 2 - b_it[0], base_off), it, font=f, fill=255)
    a = np.asarray(m, np.float32) / 255
    print('card', ci, 'size', size, 'text col', txt.round(), 'bg', bgc.round(), flush=True)
    return dict(alpha=a, txt=txt, bg=bgc, box=(r0, r1, c0, c1))

VF = ['-vf', f'scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int'] if HQ else []
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC] + VF + [ '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '12' if HQ else '16', '-preset', 'slow' if HQ else 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
REF = {0: 59.5, 1: 63.0, 2: 66.5, 3: 69.5}
refs = {}
for ci, t in REF.items():
    buf = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC] + VF + ['-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    refs[ci] = card_assets(ci, np.frombuffer(buf, np.uint8).reshape(H, W, 3))
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS; f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    for ci, (s0, s1, box, es, it, kind, tone) in enumerate(CARDS):
        if not (s0 <= t < s1): continue
        A = refs[ci]; r0, r1, c0, c1 = A['box']
        reg = f[r0:r1, c0:c1]
        # background of this frame, interpolated between the left and right margins of the line
        L = np.median(f[r0:r1, max(0, c0 - M):c0], 1); R = np.median(f[r0:r1, c1:c1 + M], 1)
        u = np.linspace(0, 1, c1 - c0)[None, :, None]
        bg = L[:, None, :] * (1 - u) + R[:, None, :] * u
        # how visible the Spanish text is in this frame (handles fades and cross-dissolves)
        contrast = np.abs(reg - bg).sum(2)
        vis = np.clip(np.percentile(contrast, 99.5) / (np.abs(A['txt'] - A['bg']).sum() * 0.9), 0, 1)
        f[r0:r1, c0:c1] = bg
        # text colour scaled with the frame's overall fade (bg brightness vs reference)
        k = (bg.mean() + 1) / (A['bg'].mean() + 1)
        col = np.clip(A['txt'] * (k if tone == 'dark' else 1) * (1 if tone == 'dark' else 1), 0, 255)
        if tone == 'light': col = bg.mean((0, 1)) + (A['txt'] - A['bg']) * 1.0
        a = A['alpha'][r0 - M:r1 + M, :][..., None] * vis
        y0 = r0 - M; seg = f[y0:r1 + M]
        seg[:] = seg * (1 - a) + col * a
    for s0, s1, s in SUBS:
        if s0 <= t < s1:
            if s not in cache: cache[s] = sub_layer(s)
            a, sh = cache[s]; k = min(1, (t - s0) / 0.12, (s1 - t) / 0.12)
            y = H - int(round(130 * S)); reg = f[y:y + SH]
            reg *= 1 - (sh * k)[..., None]
            reg[:] = reg * (1 - (a * k)[..., None]) + 255 * (a * k)[..., None]
    if t >= 65.0:   # the source's white end cards carry thin black bars on both sides: extend the background over them
        e = int(round(6 * S)); f[:, :e] = f[:, e:e + 1]; f[:, -e - 1:] = f[:, -e - 2:-e - 1]
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

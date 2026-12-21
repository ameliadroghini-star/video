import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT, AUDIO = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
Y = 1480
FG = '/tmp/claude-0/s/240825918804/scratchpad/fg/Field Gothic TEST/OTF/FieldGothicTEST-No.45.otf'
F_WORD = ImageFont.truetype(FG, 66)
F_SMALL = ImageFont.truetype(FG, 46)
F_TYPE = ImageFont.truetype(FG, 130)
F_ARC = ImageFont.truetype(FG, 140)

TEXT = [
    (0.15, 1.0, 'il tuo schermo', 'w'),
    (1.0, 2.6, 'MAGIC FOAM', 't'),
    (2.62, 3.3, 'psst', 'w'),
    (3.4, 4.6, 'schiuma densa', 'w'),
    (4.6, 6.0, 'zero gocce', 'a'),
    (6.1, 7.35, 'via le ditate', 'w'),
    (7.35, 8.55, 'via gli aloni', 'w'),
    (9.0, 10.3, 'PULITO', 't'),
    (10.35, 11.6, 'come nuovo', 'w'),
    (11.7, 99, 'MAGIC FOAM', 't'),
    (12.4, 99, 'by JIC', 's'),
]
CUTS = [0, 2.6, 3.31, 6.06, 8.84, 10.06]


# ---------- text ----------
def shadow(img, radius=7, alpha=120):
    a = img.split()[3].filter(ImageFilter.GaussianBlur(radius)).point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh.putalpha(a)
    return sh


def centred(d, text, font, y, alpha=255):
    d.text((W / 2, y), text, font=font, fill=(255, 255, 255, alpha), anchor='mm')


def pop_scale(t):
    # small overshoot when a caption appears
    if t > 0.18: return 1.0
    p = t / 0.18
    return 0.6 + 0.4 * (1 - (1 - p) ** 3) + 0.08 * math.sin(p * math.pi)


def draw_phrase(layer, text, t, font=F_WORD, y=Y):
    s = pop_scale(t)
    tmp = Image.new('RGBA', (W, 300), (0, 0, 0, 0))
    centred(ImageDraw.Draw(tmp), text, font, 150)
    if s != 1.0:
        tmp = tmp.resize((int(W * s), int(300 * s)), Image.BICUBIC)
    layer.alpha_composite(tmp, (int(W / 2 - tmp.width / 2), int(y - tmp.height / 2)))


def sparkle(d, cx, cy, r, alpha):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(255, 255, 255, alpha))


def draw_type(layer, text, t):
    d = ImageDraw.Draw(layer)
    full = d.textlength(text, font=F_TYPE)
    x0 = W / 2 - full / 2
    step = 0.06
    n = min(len(text), int(t / step) + 1)
    shown = text[:n]
    d.text((x0, Y), shown, font=F_TYPE, fill='white', anchor='lm')
    cx = x0 + d.textlength(shown, font=F_TYPE) + 14
    typing = n < len(text)
    if typing or int(t * 2.5) % 2 == 0:
        d.rectangle([cx, Y - 70, cx + 8, Y + 70], fill='white')
    if not typing:
        k = min(1, (t - len(text) * step) / 0.25)
        sparkle(d, cx + 4, Y + 95, 26 * k, int(255 * k))


def arc_y(x):
    u = max(0.0, x / W)
    return Y + 70 - 150 * u ** 1.6


def draw_arc(layer, text, t):
    d = ImageDraw.Draw(layer)
    total = d.textlength(text, font=F_ARC)
    final_start = (W - total) / 2 - 20
    p = min(1, t / 0.55)
    ease = 1 - (1 - p) ** 3
    x = -total - 40 + (final_start + total + 40) * ease
    for ch in text:
        cw = d.textlength(ch, font=F_ARC)
        mx = x + cw / 2
        if -150 < mx < W + 150:
            slope = (arc_y(mx + 1) - arc_y(mx - 1)) / 2
            ang = math.degrees(math.atan(slope))
            g = Image.new('RGBA', (int(cw) + 80, 260), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((40 + cw / 2, 150), ch, font=F_ARC, fill='white', anchor='ms')
            g = g.rotate(-ang, resample=Image.BICUBIC, center=(40 + cw / 2, 150))
            layer.alpha_composite(g, (int(mx - 40 - cw / 2), int(arc_y(mx) - 150)))
        x += cw


# ---------- bubbles ----------
_sprites = {}


def bubble_sprite(r):
    r = max(4, int(r))
    if r in _sprites: return _sprites[r]
    s = 4  # supersample
    R = r * s
    im = Image.new('RGBA', (2 * R + 8, 2 * R + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R + 4
    d.ellipse([c - R, c - R, c + R, c + R], fill=(255, 255, 255, 28))
    wdt = max(2, int(R * 0.07))
    d.ellipse([c - R, c - R, c + R, c + R], outline=(255, 255, 255, 190), width=wdt)
    # rim tint (soft iridescence)
    d.arc([c - R + wdt, c - R + wdt, c + R - wdt, c + R - wdt], 200, 320, fill=(190, 225, 255, 120), width=wdt)
    d.arc([c - R + wdt, c - R + wdt, c + R - wdt, c + R - wdt], 20, 110, fill=(255, 205, 240, 110), width=wdt)
    # highlight
    hr = R * 0.32
    hx, hy = c - R * 0.42, c - R * 0.42
    d.ellipse([hx - hr * 0.6, hy - hr * 0.35, hx + hr * 0.6, hy + hr * 0.35], fill=(255, 255, 255, 210))
    d.ellipse([c + R * 0.35 - R * 0.07, c + R * 0.38 - R * 0.07, c + R * 0.35 + R * 0.07, c + R * 0.38 + R * 0.07],
              fill=(255, 255, 255, 150))
    im = im.resize((im.width // s, im.height // s), Image.LANCZOS)
    _sprites[r] = im
    return im


rng = random.Random(11)
BUBBLES = []  # (t0, life, x0, y0, vx, vy, r, wobble_phase, pop)
# intro: a few bubbles drifting around the can
for i in range(10):
    BUBBLES.append((rng.uniform(0, 2.0), rng.uniform(1.4, 2.2), rng.uniform(80, 1000), rng.uniform(1300, 1900),
                    rng.uniform(-20, 20), rng.uniform(-260, -160), rng.uniform(14, 34), rng.uniform(0, 6), True))
# foam phase: bubbles rising out of the foam
for i in range(70):
    BUBBLES.append((rng.uniform(3.35, 5.9), rng.uniform(0.9, 1.7), rng.gauss(470, 80), rng.gauss(900, 50),
                    rng.uniform(-60, 60), rng.uniform(-420, -200), rng.uniform(8, 30), rng.uniform(0, 6), True))
# transition burst: big bubbles flood the screen and pop
for i in range(85):
    t0 = 8.45 + rng.uniform(0, 0.22)
    BUBBLES.append((t0, 9.02 - t0 + rng.uniform(0, 0.14), rng.uniform(-60, 1140), rng.uniform(300, 2100),
                    rng.uniform(-40, 40), rng.uniform(-900, -500), rng.uniform(60, 170), rng.uniform(0, 6), True))
# finale: gentle floating bubbles
for i in range(34):
    BUBBLES.append((rng.uniform(11.6, 14.2), rng.uniform(1.6, 2.6), rng.uniform(40, 1040), rng.uniform(1750, 2050),
                    rng.uniform(-25, 25), rng.uniform(-330, -190), rng.uniform(12, 40), rng.uniform(0, 6), True))


def draw_bubbles(layer, t):
    d = ImageDraw.Draw(layer)
    for (t0, life, x0, y0, vx, vy, r, ph, pop) in BUBBLES:
        a = t - t0
        if a < 0 or a > life + 0.12: continue
        x = x0 + vx * a + math.sin(a * 5 + ph) * r * 0.5
        y = y0 + vy * a
        if a <= life:
            grow = min(1, a / 0.12)
            rr = r * (0.4 + 0.6 * grow)
            spr = bubble_sprite(rr)
            layer.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
        else:  # pop: expanding ring
            k = (a - life) / 0.12
            rr = r * (1 + 0.6 * k)
            al = int(200 * (1 - k))
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, al), width=max(1, int(r * 0.06)))
            for j in range(6):
                ang = ph + j * math.pi / 3
                d.line([(x + math.cos(ang) * rr, y + math.sin(ang) * rr),
                        (x + math.cos(ang) * rr * 1.25, y + math.sin(ang) * rr * 1.25)],
                       fill=(255, 255, 255, al), width=max(1, int(r * 0.05)))


# ---------- sparkles on the clean screen ----------
SPARK = []
for i in range(26):
    SPARK.append((rng.uniform(8.95, 11.4), rng.uniform(0.35, 0.7), rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(18, 44)))


def spark_region(t):
    if t < 10.06: return (170, 660, 720, 1100)  # phone lying on the mat
    return (240, 560, 900, 1050)  # phone held in hand


def draw_sparkles(layer, t):
    d = ImageDraw.Draw(layer)
    for (t0, life, u, v, r) in SPARK:
        a = t - t0
        if a < 0 or a > life: continue
        x0, y0, x1, y1 = spark_region(t)
        k = math.sin(a / life * math.pi)
        sparkle(d, x0 + u * (x1 - x0), y0 + v * (y1 - y0), r * k, int(255 * k))
    # light sweep across the screen right after the reveal
    if 9.0 <= t <= 9.6:
        p = (t - 9.0) / 0.6
        x0, y0, x1, y1 = spark_region(t)
        band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        cx = x0 - 200 + (x1 - x0 + 400) * p
        bd.polygon([(cx - 60, y0), (cx + 20, y0), (cx - 120, y1), (cx - 200, y1)], fill=(255, 255, 255, 70))
        band = band.filter(ImageFilter.GaussianBlur(18))
        layer.alpha_composite(band)


# ---------- compose ----------
def punch(frame, t):
    for c in CUTS:
        a = t - c
        if 0 <= a < 0.35:
            s = 1 + 0.07 * (1 - a / 0.35) ** 2
            w2, h2 = int(W * s), int(H * s)
            big = frame.resize((w2, h2), Image.BICUBIC)
            return big.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    return frame


def overlay(t):
    fx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_bubbles(fx, t)
    draw_sparkles(fx, t)
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for st, en, text, kind in TEXT:
        if st <= t < en:
            if kind == 'w': draw_phrase(txt, text, t - st)
            elif kind == 's': draw_phrase(txt, text, t - st, F_SMALL, Y + 120)
            elif kind == 't': draw_type(txt, text, t - st)
            else: draw_arc(txt, text, t - st)
    sh = shadow(txt)
    sh.alpha_composite(txt)
    fx.alpha_composite(sh)
    return fx


if __name__ == '__main__':
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                            '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        t = i / FPS
        frame = punch(Image.frombytes('RGB', (W, H), buf), t).convert('RGBA')
        frame.alpha_composite(overlay(t))
        enc.stdin.write(frame.convert('RGB').tobytes())
        i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print('frames', i)

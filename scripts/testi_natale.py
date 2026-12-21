import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
FD = '/tmp/claude-0/s/240825918804/scratchpad/fonts/package/files/'
F_WORD = ImageFont.truetype(FD + 'poppins-latin-600-normal.woff2', 44)
F_TYPE = ImageFont.truetype(FD + 'poppins-latin-700-normal.woff2', 84)
F_ARC = ImageFont.truetype(FD + 'poppins-latin-700-normal.woff2', 104)
Y = 1220  # vertical centre of captions, as in the reference

# (start, end, text, kind)  kind: w = single word, t = typewriter caps, a = arc slide
CAPS = [
    (0.00, 0.30, 'ecco', 'w'), (0.30, 0.60, 'come', 'w'), (0.60, 0.90, 'nasce', 'w'),
    (0.90, 1.10, 'la', 'w'), (1.10, 1.35, 'tua', 'w'), (1.35, 1.70, 'cover', 'w'),
    (1.70, 2.00, 'scegli', 'w'), (2.00, 2.20, 'la', 'w'), (2.20, 2.60, 'grafica', 'w'),
    (2.60, 3.70, 'NATALIZIA', 't'),
    (3.70, 3.95, 'che', 'w'), (3.95, 4.50, 'preferisci', 'w'),
    (4.50, 4.70, 'e', 'w'), (4.70, 4.90, 'in', 'w'), (4.90, 5.20, 'pochi', 'w'),
    (5.20, 5.60, 'minuti', 'w'), (5.60, 5.80, 'la', 'w'), (5.80, 6.35, 'stampiamo', 'w'),
    (6.35, 6.75, 'davanti', 'w'), (6.75, 6.95, 'ai', 'w'), (6.95, 7.20, 'tuoi', 'w'),
    (7.20, 7.70, 'occhi', 'w'),
    (8.00, 8.30, 'ecco', 'w'), (8.30, 8.50, 'il', 'w'), (8.50, 9.00, 'risultato', 'w'),
    (9.00, 10.70, 'personalizzata', 'a'),
    (10.75, 11.20, 'unica', 'w'), (11.20, 11.45, 'come', 'w'), (11.45, 11.95, 'te', 'w'),
    (12.00, 12.20, 'la', 'w'), (12.20, 12.95, 'impacchettiamo', 'w'),
    (12.95, 13.20, 'con', 'w'), (13.20, 13.50, 'tutta', 'w'), (13.50, 13.70, 'la', 'w'),
    (13.70, 14.20, 'magia', 'w'), (14.20, 14.45, 'del', 'w'), (14.45, 15.10, 'natale', 'w'),
    (15.30, 15.70, 'pronta', 'w'), (15.70, 15.90, 'da', 'w'), (15.90, 16.30, 'mettere', 'w'),
    (16.30, 16.70, 'sotto', 'w'), (16.70, 18.74, "L'ALBERO", 't'),
]


def shadow_layer(img, radius=6, alpha=110):
    a = img.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh.putalpha(a)
    return sh


def draw_word(layer, text):
    d = ImageDraw.Draw(layer)
    d.text((W / 2, Y), text, font=F_WORD, fill='white', anchor='mm')


def sparkle(d, cx, cy, r, alpha):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(255, 255, 255, alpha))


def draw_type(layer, text, t, dur):
    d = ImageDraw.Draw(layer)
    full_w = d.textlength(text, font=F_TYPE)
    x0 = W / 2 - full_w / 2
    n = min(len(text), int(t / 0.06) + 1)  # one letter every 2 frames
    shown = text[:n]
    d.text((x0, Y), shown, font=F_TYPE, fill='white', anchor='lm')
    cx = x0 + d.textlength(shown, font=F_TYPE) + 12
    typing = n < len(text)
    if typing or int(t * 2.5) % 2 == 0:  # cursor solid while typing, then blinks
        d.rectangle([cx, Y - 56, cx + 6, Y + 56], fill='white')
    if not typing:
        k = min(1, (t - len(text) * 0.06) / 0.25)
        sparkle(d, cx + 4, Y + 78, 22 * k, int(255 * k))


def arc_y(x):
    # baseline rising towards the right, like the reference "personalizzare"
    u = max(0.0, x / W)
    return Y + 70 - 150 * u ** 1.6


def draw_arc(layer, text, t):
    d = ImageDraw.Draw(layer)
    total = d.textlength(text, font=F_ARC)
    final_start = (W - total) / 2 - 20
    p = min(1, t / 0.55)
    ease = 1 - (1 - p) ** 3
    s = -total - 40 + (final_start + total + 40) * ease
    x = s
    for ch in text:
        cw = d.textlength(ch, font=F_ARC)
        mx = x + cw / 2
        if -150 < mx < W + 150:
            slope = (arc_y(mx + 1) - arc_y(mx - 1)) / 2
            ang = math.degrees(math.atan(slope))
            g = Image.new('RGBA', (int(cw) + 60, 200), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((g.width / 2, 100), ch, font=F_ARC, fill='white', anchor='ms')
            g = g.rotate(-ang, resample=Image.BICUBIC, center=(g.width / 2, 100))
            layer.alpha_composite(g, (int(mx - g.width / 2), int(arc_y(mx) - 100)))
        x += cw


def overlay_at(t):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for st, en, text, kind in CAPS:
        if st <= t < en:
            if kind == 'w':
                draw_word(layer, text)
            elif kind == 't':
                draw_type(layer, text, t - st, en - st)
            else:
                draw_arc(layer, text, t - st)
    sh = shadow_layer(layer)
    sh.alpha_composite(layer)
    return sh


dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-i', SRC, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264',
                        '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
                        '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
i = 0
cache = {}
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = i / FPS
    frame = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
    frame.alpha_composite(overlay_at(t))
    enc.stdin.write(frame.convert('RGB').tobytes())
    i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print('frames', i)

import math, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont

SRC, OUT, CAPS_PATH, AUDIO, LANG = sys.argv[1:6]
W, H, FPS = 1080, 1920, 30
Y = 1220
FG = '/tmp/claude-0/s/240825918804/scratchpad/fg/Field Gothic TEST/OTF/FieldGothicTEST-No.45.otf'
CJK = {'ja': 'JP', 'zh': 'SC'}
if LANG in CJK:
    d = '/tmp/claude-0/s/240825918804/scratchpad/cjk/NotoSans' + CJK[LANG]
    F_WORD = ImageFont.truetype(d + '-Bold.otf', 54)
    F_TYPE = ImageFont.truetype(d + '-Bold.otf', 96)
    F_ARC = ImageFont.truetype(d + '-Bold.otf', 116)
    CMAP = None
else:
    F_WORD = ImageFont.truetype(FG, 62)
    F_TYPE = ImageFont.truetype(FG, 112)
    F_ARC = ImageFont.truetype(FG, 136)
    CMAP = set(TTFont(FG).getBestCmap())
FALL = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_fall = {}
CAPS = [tuple(c) for c in json.load(open(CAPS_PATH))]

# letters the Field Gothic test font lacks: base letter + drawn accent
COMP = {'ä': 'a:dots', 'ö': 'o:dots', 'ü': 'u:dots', 'õ': 'o:tilde', 'š': 's:caron', 'ž': 'z:caron', 'č': 'c:caron',
        'Ä': 'A:dots', 'Ö': 'O:dots', 'Ü': 'U:dots', 'Õ': 'O:tilde', 'Š': 'S:caron', 'Ž': 'Z:caron', 'Č': 'C:caron'}


def fall(font):
    if font.size not in _fall:
        _fall[font.size] = ImageFont.truetype(FALL, int(font.size * 0.94))
    return _fall[font.size]


def has(ch):
    return CMAP is None or ord(ch) in CMAP


def glyph_w(d, ch, font):
    if CMAP is not None and ch in COMP:
        ch = COMP[ch][0]
    return d.textlength(ch, font=font if has(ch) else fall(font))


def text_w(d, s, font):
    return sum(glyph_w(d, c, font) for c in s)


def draw_char(d, x, base_y, ch, font, fill='white'):
    if CMAP is not None and ch in COMP:
        b, mark = COMP[ch].split(':')
        d.text((x, base_y), b, font=font, fill=fill, anchor='ls')
        w = d.textlength(b, font=font)
        top = d.textbbox((x, base_y), b, font=font, anchor='ls')[1]
        s = font.size
        cx = x + w / 2
        cy = top - s * 0.12
        if mark == 'dots':
            r = s * 0.052
            for sx in (-s * 0.115, s * 0.115):
                d.rectangle([cx + sx - r, cy - r, cx + sx + r, cy + r], fill=fill)
        elif mark == 'caron':
            hw, hh, t = s * 0.15, s * 0.11, s * 0.075
            d.polygon([(cx - hw, cy - hh), (cx - hw + t, cy - hh), (cx, cy + hh * 0.35 - t * 0.2),
                       (cx + hw - t, cy - hh), (cx + hw, cy - hh), (cx + t * 0.55, cy + hh), (cx - t * 0.55, cy + hh)],
                      fill=fill)
        else:  # tilde
            pts = []
            for k in range(25):
                u = k / 24
                pts.append((cx - s * 0.17 + u * s * 0.34, cy - math.sin(u * 2 * math.pi) * s * 0.045))
            d.line(pts, fill=fill, width=max(2, int(s * 0.07)), joint='curve')
    elif has(ch):
        d.text((x, base_y), ch, font=font, fill=fill, anchor='ls')
    else:
        d.text((x, base_y), ch, font=fall(font), fill=fill, anchor='ls')


def draw_str(d, x, base_y, s, font):
    for ch in s:
        draw_char(d, x, base_y, ch, font)
        x += glyph_w(d, ch, font)
    return x


def mid_base(d, font):
    # baseline so that the text sits vertically centred on Y
    probe = '国' if CMAP is None else 'x'
    b = d.textbbox((0, 0), probe, font=font, anchor='ls')
    return Y - (b[1] + b[3]) / 2


def shadow_layer(img, radius=6, alpha=110):
    a = img.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh.putalpha(a)
    return sh


def draw_word(layer, text):
    d = ImageDraw.Draw(layer)
    draw_str(d, W / 2 - text_w(d, text, F_WORD) / 2, mid_base(d, F_WORD), text, F_WORD)


def sparkle(d, cx, cy, r, alpha):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(255, 255, 255, alpha))


def draw_type(layer, text, t, dur):
    d = ImageDraw.Draw(layer)
    full = text_w(d, text, F_TYPE)
    x0 = W / 2 - full / 2
    step = min(0.06 if CMAP is not None else 0.09, 0.8 * dur / len(text))
    n = min(len(text), int(t / step) + 1)
    shown = text[:n]
    cx = draw_str(d, x0, mid_base(d, F_TYPE), shown, F_TYPE) + 12
    typing = n < len(text)
    if typing or int(t * 2.5) % 2 == 0:
        d.rectangle([cx, Y - 60, cx + 7, Y + 60], fill='white')
    if not typing:
        k = min(1, (t - len(text) * step) / 0.25)
        sparkle(d, cx + 4, Y + 82, 22 * k, int(255 * k))


def arc_y(x):
    u = max(0.0, x / W)
    return Y + 70 - 150 * u ** 1.6


def draw_arc(layer, text, t):
    d = ImageDraw.Draw(layer)
    total = text_w(d, text, F_ARC)
    final_start = (W - total) / 2 - 20
    p = min(1, t / 0.55)
    ease = 1 - (1 - p) ** 3
    x = -total - 40 + (final_start + total + 40) * ease
    for ch in text:
        cw = glyph_w(d, ch, F_ARC)
        mx = x + cw / 2
        if -150 < mx < W + 150:
            slope = (arc_y(mx + 1) - arc_y(mx - 1)) / 2
            ang = math.degrees(math.atan(slope))
            g = Image.new('RGBA', (int(cw) + 80, 260), (0, 0, 0, 0))
            draw_char(ImageDraw.Draw(g), 40, 150, ch, F_ARC)
            g = g.rotate(-ang, resample=Image.BICUBIC, center=(40 + cw / 2, 150))
            layer.alpha_composite(g, (int(mx - 40 - cw / 2), int(arc_y(mx) - 150)))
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
        if len(buf) < W * H * 3:
            break
        frame = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
        frame.alpha_composite(overlay_at(i / FPS))
        enc.stdin.write(frame.convert('RGB').tobytes())
        i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print('frames', i)

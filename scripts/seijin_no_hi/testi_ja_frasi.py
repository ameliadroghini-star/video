import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
FD = '/tmp/claude-0/s/240825918804/scratchpad/fg/Field Gothic TEST/OTF/FieldGothicTEST-No.'
F_WORD = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/cjk/NotoSansJP-Bold.otf', 80)
F_TYPE = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/cjk/NotoSansJP-Bold.otf', 100)
F_ARC = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/cjk/NotoSansJP-Bold.otf', 116)
Y = 1220  # vertical centre of captions, as in the reference

# (start, end, text, kind)  kind: w = single word, t = typewriter caps, a = arc slide
import json
CAPS = [tuple(c) for c in json.load(open(sys.argv[3]))]
AUDIO = sys.argv[4]


def shadow_layer(img, radius=6, alpha=110):
    a = img.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh.putalpha(a)
    return sh


from fontTools.ttLib import TTFont
CMAP = set(TTFont('/tmp/claude-0/s/240825918804/scratchpad/cjk/NotoSansJP-Bold.otf').getBestCmap())
UML = {'ä': 'a', 'ö': 'o', 'ü': 'u', 'Ä': 'A', 'Ö': 'O', 'Ü': 'U'}
F_FALL = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/cjk/NotoSansJP-Bold.otf', 80)


def glyph_w(d, ch, font):
    if ch in UML: ch = UML[ch]
    if ord(ch) in CMAP: return d.textlength(ch, font=font)
    return d.textlength(ch, font=F_FALL)


def draw_str(d, x, base_y, text, font, fill='white'):
    # draws text with baseline at base_y starting at x; composes umlauts, falls back for missing glyphs
    size = font.size
    for ch in text:
        w = glyph_w(d, ch, font)
        if ch in UML:
            b = UML[ch]
            d.text((x, base_y), b, font=font, fill=fill, anchor='ls')
            top = d.textbbox((x, base_y), b, font=font, anchor='ls')[1]
            r = size * 0.052; cy = top - size * 0.11; cx = x + w / 2; dx = size * 0.115
            for sx in (-dx, dx):
                d.rectangle([cx + sx - r, cy - r, cx + sx + r, cy + r], fill=fill)
        elif ord(ch) in CMAP:
            d.text((x, base_y), ch, font=font, fill=fill, anchor='ls')
        else:
            d.text((x, base_y), ch, font=F_FALL, fill=fill, anchor='ls')
        x += w


def draw_word(layer, text):
    """One or more centred lines ('|' breaks the line)."""
    d = ImageDraw.Draw(layer)
    lines = text.split('|'); lh = F_WORD.size * 1.3
    asc = d.textbbox((0, 0), 'x', font=F_WORD, anchor='ls')[1]
    for k, l in enumerate(lines):
        w = sum(glyph_w(d, c, F_WORD) for c in l)
        y = Y - asc / 2 + (k - (len(lines) - 1) / 2) * lh
        draw_str(d, W / 2 - w / 2, y, l, F_WORD)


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
    step = min(0.06, 0.8 * dur / len(text))
    n = min(len(text), int(t / step) + 1)
    shown = text[:n]
    d.text((x0, Y), shown, font=F_TYPE, fill='white', anchor='lm')
    cx = x0 + d.textlength(shown, font=F_TYPE) + 12
    typing = n < len(text)
    if typing or int(t * 2.5) % 2 == 0:  # cursor solid while typing, then blinks
        d.rectangle([cx, Y - 60, cx + 7, Y + 60], fill='white')
    if not typing:
        k = min(1, (t - len(text) * step) / 0.25)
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


# HDR-safe output: the captions are rendered on a transparent layer and laid over the untouched
# 10-bit HLG source, encoded back to HEVC 10-bit with the same colour tags, so the picture stays as the original.
WHITE = 1.0        # same brightness as the white "POV" text already in the clip
N_FR = int(round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                                 '-of', 'csv=p=0', SRC]).decode()) * FPS))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', SRC,
                        '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', AUDIO,
                        '-filter_complex', '[1:v]format=yuva444p[o];[0:v][o]overlay=format=yuv420:eof_action=pass[v]',
                        '-map', '[v]', '-map', '2:a', '-c:v', 'libx265', '-preset', 'medium', '-crf', '16',
                        '-pix_fmt', 'yuv420p', '-tag:v', 'hvc1',
                        '-x265-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited:log-level=error',
                        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
import numpy as np
blank = bytes(W * H * 4)
for i in range(N_FR):
    t = i / FPS
    if any(st <= t < en for st, en, _, _ in CAPS):
        a = np.asarray(overlay_at(t), np.float32)
        a[..., :3] *= WHITE
        enc.stdin.write(a.astype(np.uint8).tobytes())
    else:
        enc.stdin.write(blank)
enc.stdin.close(); enc.wait()
print('frames', N_FR)

# Small white Field Gothic No.45 subtitles, burned over the original video (audio copied untouched).
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
FONT = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/fg/Field Gothic TEST/OTF/FieldGothicTEST-No.45.otf', 50)
W, H, FPS = 1080, 1920, 30
Y = 1460                      # centre of the subtitle block, inside the safe area
SUBS = [
    (0.25, 2.10, "I didn't want just another case."),
    (2.10, 3.60, "I wanted it to be really mine."),
    (3.60, 5.15, "So I went through my camera roll."),
    (5.25, 7.00, "Thousands of photos I never looked at."),
    (7.25, 8.60, "I picked my favorite moments."),
    (8.60, 9.80, "A few minutes later,"),
    (9.80, 11.25, "they're not just photos anymore."),
    (11.25, 13.35, "Now every time I pick my phone up,"),
    (13.35, 14.30, "I smile."),
    (14.30, 15.15, "This is your sign"),
    (15.15, 17.00, "to make yours at JIC."),
]

def draw_text(d, x, y, s):
    """The test font has no apostrophe: draw a raised comma in its place."""
    for ch in s:
        if ch == "'":
            d.text((x, y - FONT.size * 0.52), ',', font=FONT, fill=255)
            x += FONT.getlength(',') + 1
        else:
            d.text((x, y), ch, font=FONT, fill=255)
            x += FONT.getlength(ch)

def width(s):
    return sum(FONT.getlength(',' if c == "'" else c) for c in s)

def layer(s):
    words, lines, cur = s.split(), [], ''
    for w in words:                       # wrap at ~820 px
        t = (cur + ' ' + w).strip()
        if width(t) > 820 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    m = Image.new('L', (W, 240)); d = ImageDraw.Draw(m)
    lh = 62; y0 = 120 - lh * len(lines) / 2
    for i, l in enumerate(lines):
        draw_text(d, (W - width(l)) / 2, y0 + i * lh, l)
    a = np.asarray(m, np.float32) / 255
    sh = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    return a, np.clip(sh * 1.6, 0, 1) * 0.55

cache = {}
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS; f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    for a0, a1, s in SUBS:
        if a0 <= t < a1:
            if s not in cache: cache[s] = layer(s)
            a, sh = cache[s]
            k = min(1, (t - a0) / 0.08, (a1 - t) / 0.08)       # quick fade in/out
            y = Y - 120; reg = f[y:y + 240]
            reg *= 1 - (sh * k)[..., None]
            reg[:] = reg * (1 - (a * k)[..., None]) + 255 * (a * k)[..., None]
    enc.stdin.write(f.astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

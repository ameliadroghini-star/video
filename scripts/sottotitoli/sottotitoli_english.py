# Small white Field Gothic No.45 subtitles, burned over the original video (audio copied untouched).
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
FONT = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/fg/Field Gothic TEST/OTF/FieldGothicTEST-No.45.otf', 54)
W, H, FPS = 1080, 1920, 30
Y = 1460                      # centre of the subtitle block, inside the safe area
# phrase end time, then each word with the moment it pops in (from the speech timing)
SUBS = [
    (2.05, [(0.25,"I"),(0.35,"didn't"),(0.55,"want"),(0.9,"just"),(1.15,"another"),(1.55,"case.")]),
    (3.50, [(2.05,"I"),(2.18,"wanted"),(2.4,"it"),(2.5,"to"),(2.6,"be"),(2.75,"really"),(2.95,"mine.")]),
    (5.15, [(3.55,"So"),(3.7,"I"),(3.8,"went"),(3.95,"through"),(4.15,"my"),(4.35,"camera"),(4.65,"roll.")]),
    (7.20, [(5.3,"Thousands"),(5.65,"of"),(5.8,"photos"),(6.1,"I"),(6.25,"never"),(6.45,"looked"),(6.6,"at.")]),
    (8.55, [(7.3,"I"),(7.45,"picked"),(7.6,"my"),(7.75,"favorite"),(8.1,"moments.")]),
    (9.80, [(8.6,"A"),(8.7,"few"),(8.85,"minutes"),(9.3,"later,")]),
    (11.25,[(9.9,"they're"),(10.1,"not"),(10.3,"just"),(10.5,"photos"),(10.8,"anymore.")]),
    (13.35,[(11.3,"Now"),(11.6,"every"),(11.9,"time"),(12.1,"I"),(12.3,"pick"),(12.55,"my"),(12.7,"phone"),(12.95,"up,")]),
    (14.30,[(13.4,"I"),(13.55,"smile.")]),
    (15.05,[(14.4,"This"),(14.5,"is"),(14.6,"your"),(14.75,"sign")]),
    (17.00,[(15.1,"to"),(15.25,"make"),(15.45,"yours"),(15.9,"at"),(16.1,"JIC.")]),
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

def layer(words):
    """One mask + soft shadow per word, laid out as the finished line(s)."""
    space = FONT.getlength(' ')
    lines, cur = [], []
    for w in words:                       # wrap at ~840 px
        if cur and width(' '.join(cur + [w])) > 840: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    lh = 66; y0 = 120 - lh * len(lines) / 2; out = []
    for i, l in enumerate(lines):
        x = (W - width(' '.join(l))) / 2
        for w in l:
            m = Image.new('L', (W, 240)); draw_text(ImageDraw.Draw(m), x, y0 + i * lh, w)
            a = np.asarray(m, np.float32) / 255
            sh = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
            out.append((a, np.clip(sh * 1.4, 0, 1) * 0.32))   # light, shallow shadow
            x += width(w) + space
    return out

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
    for end, words in SUBS:
        if words[0][0] <= t < end:
            key = end
            if key not in cache: cache[key] = layer([w for _, w in words])
            fade_out = min(1, (end - t) / 0.08)
            for (tw, _), (a, sh) in zip(words, cache[key]):
                if t < tw: continue
                p = min(1, (t - tw) / 0.12)              # pop: fade in + rise 10 px
                k = p * fade_out; dy = int(round((1 - p) ** 2 * 10))
                y = Y - 120 + dy; reg = f[y:y + 240]
                reg *= 1 - (sh * k)[..., None]
                reg[:] = reg * (1 - (a * k)[..., None]) + 255 * (a * k)[..., None]
    enc.stdin.write(f.astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)

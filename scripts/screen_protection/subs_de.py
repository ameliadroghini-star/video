# Small white Field Gothic No.45 subtitles, burned over the original video (audio copied untouched).
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
FONT = ImageFont.truetype('/tmp/claude-0/s/240825918804/scratchpad/fg/Field Gothic TEST/OTF/FieldGothicTEST-No.44.otf', 54)
W, H, FPS = 1080, 1920, 30
Y = 1460                      # centre of the subtitle block, inside the safe area
import json
# phrase timing comes from the voice track; words pop in proportionally to their length
PHR = ["Okay. Wenn deine Displayschutzfolie so aussieht, müssen wir reden.",
       "In den JIC Stores wechselst du sie in unter 5 Minuten.",
       "Verschiedene Folien, verschiedene Preise.",
       "Unser Team bringt sie direkt vor deinen Augen an.",
       "Perfekt ausgerichtet, null Blasen, wie neu.",
       "Just in case, falls dein Handy eine Rettung braucht."]
SUBS = []
for (a0, a1), txt in zip(json.load(open(sys.argv[3])), PHR):
    ws = txt.split(); L = [len(w) + 1.5 for w in ws]; c = np.cumsum([0] + L[:-1]) / sum(L)
    SUBS.append((a1 + 0.25, [(a0 + (a1 - a0) * 0.9 * ci, w) for ci, w in zip(c, ws)]))
for k in range(len(SUBS) - 1):                     # never overlap the next phrase
    SUBS[k] = (min(SUBS[k][0], SUBS[k + 1][1][0][0] - 0.02), SUBS[k][1])

UML = {'ä': 'a', 'ö': 'o', 'ü': 'u', 'Ä': 'A', 'Ö': 'O', 'Ü': 'U'}

def gw(ch):
    return FONT.getlength(UML.get(ch, ',' if ch == "'" else ch))

def draw_text(d, x, y, s):
    """Test font: no apostrophe and no umlauts, so compose them."""
    for ch in s:
        if ch == "'":
            d.text((x, y - FONT.size * 0.52), ',', font=FONT, fill=255)
        elif ch in UML:
            b = UML[ch]; d.text((x, y), b, font=FONT, fill=255)
            top = d.textbbox((x, y), b, font=FONT)[1]; w = FONT.getlength(b)
            r = FONT.size * 0.052; cy = top - FONT.size * 0.11; cx = x + w / 2; dx = FONT.size * 0.115
            for sx in (-dx, dx): d.rectangle([cx + sx - r, cy - r, cx + sx + r, cy + r], fill=255)
        else:
            d.text((x, y), ch, font=FONT, fill=255)
        x += gw(ch)

def width(s):
    return sum(gw(c) for c in s)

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
                        '-i', sys.argv[4], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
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

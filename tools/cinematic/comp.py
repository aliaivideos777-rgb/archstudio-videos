import json, math, subprocess, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
N = 14
segs = json.load(open('/home/claude/v14/segs.json'))
END = float(os.environ.get('END', 80))
IMG = {0: 'sc0.png', 1: 'still.png', 2: 'sc2.png', 3: 'sc3.png', 4: 'sc4.png', 5: 'sc5.png', 6: 'sc6.png'}
F = '/usr/share/fonts/opentype/inter/'
def font(w, s): return ImageFont.truetype(F + f'Inter-{w}.otf', s)
GOLD = (255, 196, 84); WHITE = (255, 255, 255); DARK = (28, 20, 12)

# scene spans
spans = {}
for a, b, sc, _ in segs:
    s0, s1 = spans.get(sc, (a, b)); spans[sc] = (min(s0, a), max(s1, b))
spans[6] = (spans[6][0], END)

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def rgba(size=(W, H)):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def to_np(im):  # premultiplied BGR float alpha
    a = np.asarray(im).astype(np.float32) / 255.0
    rgb = a[..., :3] * a[..., 3:4]
    return np.ascontiguousarray(rgb[..., ::-1]), a[..., 3:4]

def center(d, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)

def wrap(d, t, f, maxw):
    words = t.split(); lines = ['']
    for w in words:
        c = (lines[-1] + ' ' + w).strip()
        if d.textlength(c, font=f) <= maxw: lines[-1] = c
        else: lines.append(w)
    return lines

# ---- static layers
def top_grad():
    im, d = rgba()
    g = np.zeros((H, W, 4), np.uint8); h = 560
    g[:h, :, 3] = (np.linspace(200, 0, h) ** 1.0).astype(np.uint8)[:, None]
    g[:h, :, :3] = (22, 16, 10)
    bot = 380; g[H - bot:, :, 3] = np.linspace(0, 150, bot).astype(np.uint8)[:, None]; g[H - bot:, :, :3] = (22, 16, 10)
    return Image.fromarray(g, 'RGBA')

def header(sc):
    im, d = rgba()
    f = font('Bold', 30)
    t = f'UY QURISHDAN OLDIN · {N}/30'
    w = d.textlength(t, font=f)
    d.rounded_rectangle(((W - w) / 2 - 26, 62, (W + w) / 2 + 26, 112), 25, fill=GOLD + (255,))
    center(d, 69, t, f, DARK)
    if 1 <= sc <= 5:
        for i in range(5):
            x = W / 2 - 5 * 30 + i * 60
            d.rounded_rectangle((x, 132, x + 46, 138), 3, fill=GOLD + ((255,) if i < sc else (70,)))
    return im

TITLES = {
    0: ('Rozetka yetmadi —', 'yangi devorni teshasizmi?', None),
    1: ('Har bir xona uchun', 'rozetka rejasi', '1-QOIDA'),
    2: ('Mebel joyini', 'oldindan biling', '2-QOIDA'),
    3: ('Oshxona va hammom', 'stoyakka yaqin', '3-QOIDA'),
    4: ('Zaxira quvvat', 'qoldiring', '4-QOIDA'),
    5: ('Hammasi', "chizmada bo'lsin", '5-QOIDA · ENG MUHIMI'),
    6: ("Uy qurayotgan", "do'stingizga yuboring", None),
}
def title(sc):
    l1, l2, lab = TITLES[sc]
    im, d = rgba((W, 360))
    y = 0
    if lab:
        center(d, 0, lab, font('SemiBold', 30), (255, 230, 190)); y = 50
    f1 = font('Black', 78); f2 = font('Black', 70)
    for f in (f1, f2):
        pass
    center(d, y, l1, f1, WHITE)
    s2 = 70
    while d.textlength(l2, font=font('Black', s2)) > W - 100: s2 -= 4
    center(d, y + 92, l2, font('Black', s2), GOLD)
    return im

def subtitle(text):
    im, d = rgba((W, 260))
    f = font('ExtraBold', 48)
    lines = wrap(d, text, f, W - 170)
    lh = 62; bh = lh * len(lines) + 30
    y0 = 130 - bh / 2
    mw = max(d.textlength(l, font=f) for l in lines)
    d.rounded_rectangle(((W - mw) / 2 - 30, y0, (W + mw) / 2 + 30, y0 + bh), 22, fill=(0, 0, 0, 155))
    for i, l in enumerate(lines):
        center(d, y0 + 13 + i * lh, l, f, WHITE)
    return im

def cta():
    im, d = rgba()
    f = font('ExtraBold', 46)
    t = 'Telegram: @Archstudiouz'
    w = d.textlength(t, font=f)
    d.rounded_rectangle(((W - w) / 2 - 40, 1520, (W + w) / 2 + 40, 1610), 45, fill=(42, 171, 238, 255))
    center(d, 1535, t, f, WHITE)
    center(d, 1650, 'archstudio.uz', font('Bold', 40), GOLD)
    return im

# vignette
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
VIG = np.clip(1.0 - 0.35 * r ** 2.2, 0.55, 1.0)[..., None].astype(np.float32)

L_TOP = to_np(top_grad())
L_HEAD = {sc: to_np(header(sc)) for sc in range(7)}
L_TITLE = {sc: to_np(title(sc)) for sc in range(7)}
L_SUB = {i: to_np(subtitle(s[3])) for i, s in enumerate(segs)}
L_CTA = to_np(cta())
BG = {}
def bg(sc):
    if sc not in BG:
        im = cv2.imread('/home/claude/cine/' + IMG[sc]).astype(np.float32) / 255.0
        BG[sc] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC) if im.shape[1] != W else im
    return BG[sc]

# Ken Burns params per scene: (zoom0, zoom1, cx0, cy0, cx1, cy1) in normalized coords
KB = {0: (1.18, 1.0, 0.55, 0.45, 0.5, 0.5), 1: (1.0, 1.1, 0.5, 0.5, 0.55, 0.5), 2: (1.0, 1.1, 0.5, 0.5, 0.64, 0.52),
      3: (1.0, 1.1, 0.5, 0.5, 0.64, 0.55), 4: (1.14, 1.02, 0.38, 0.45, 0.55, 0.5), 5: (1.0, 1.1, 0.5, 0.5, 0.5, 0.55),
      6: (1.1, 1.0, 0.6, 0.5, 0.5, 0.5)}
def kb_frame(sc, u):
    z0, z1, x0, y0, x1, y1 = KB[sc]; e = 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, u)))
    z = z0 + (z1 - z0) * e; cx = (x0 + (x1 - x0) * e) * W; cy = (y0 + (y1 - y0) * e) * H
    # keep inside
    cx = min(max(cx, W / (2 * z)), W - W / (2 * z)); cy = min(max(cy, H / (2 * z)), H - H / (2 * z))
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    return cv2.warpAffine(bg(sc), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def over(base, layer, y=0, alpha=1.0):
    rgb, a = layer; h = rgb.shape[0]
    y = int(y); y0, y1 = max(0, y), min(H, y + h)
    if y1 <= y0 or alpha <= 0: return
    ry0 = y0 - y
    seg = base[y0:y1]
    seg *= (1 - a[ry0:ry0 + (y1 - y0)] * alpha)
    seg += rgb[ry0:ry0 + (y1 - y0)] * alpha

def scene_at(t):
    for sc in range(7):
        if spans[sc][0] <= t < spans[sc][1]: return sc
    return 6

def frame(t):
    sc = scene_at(t); s0, s1 = spans[sc]
    img = kb_frame(sc, (t - s0) / (s1 - s0))
    if sc > 0 and t - s0 < 0.35:  # crossfade from previous scene
        p0, p1 = spans[sc - 1]
        prev = kb_frame(sc - 1, (t - p0) / (p1 - p0))
        k = (t - s0) / 0.35; img = prev * (1 - k) + img * k
    if t < 0.4: img = img * (t / 0.4)
    img = img * VIG
    over(img, L_TOP)
    over(img, L_HEAD[sc])
    lt = t - s0; p = ease(lt / 0.6)
    ty = 190 if sc != 0 else 180
    over(img, L_TITLE[sc], ty + (1 - p) * 50, p)
    for i, (a, b, ssc, txt) in enumerate(segs):
        if a <= t < b:
            q = ease((t - a) / 0.2)
            over(img, L_SUB[i], 1230 + (1 - q) * 20, q)
    if sc == 6:
        q = ease((t - s0 - 0.3) / 0.6)
        over(img, L_CTA, (1 - q) * 40, q)
    if t > END - 0.6: img = img * max(0, (END - t) / 0.6)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for t in map(float, sys.argv[2:]):
            cv2.imwrite(f'/home/claude/v14/st_{t:05.1f}.jpg', frame(t), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        nf = int(END * FPS)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '/home/claude/v14/v.mp4'], stdin=subprocess.PIPE)
        for i in range(nf):
            p.stdin.write(frame(i / FPS).tobytes())
            if i % 300 == 0: print(i, nf, flush=True)
        p.stdin.close(); p.wait(); print('ok')

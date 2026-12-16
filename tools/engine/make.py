import math, subprocess, sys, os
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
BG = (0.043, 0.039, 0.035)
GOLD_STOPS = [(0, (0.60, 0.45, 0.20)), (0.5, (0.93, 0.80, 0.50)), (1, (0.72, 0.54, 0.24))]
GOLD = (0.84, 0.68, 0.36)
CREAM = (0.95, 0.92, 0.86)
GREY = (0.62, 0.60, 0.56)
MX = 96  # left margin

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------- text: rendered once with PIL, painted with cairo ----------
_cache = {}
def text_surface(s, size, weight='Regular', color=CREAM, tracking=0, gold=False):
    key = (s, size, weight, color, tracking, gold)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    # measure with tracking
    widths = [f.getlength(ch) for ch in s]
    total = sum(widths) + tracking * max(0, len(s) - 1)
    asc, desc = f.getmetrics()
    w, h = int(math.ceil(total)) + 8, asc + desc + 8
    mask = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mask)
    x = 4
    for ch, cw in zip(s, widths):
        d.text((x, 4), ch, font=f, fill=255)
        x += cw + tracking
    a = np.asarray(mask, dtype=np.float32) / 255.0
    if gold:
        t = np.linspace(0, 1, w)[None, :] * 0.7 + np.linspace(0, 1, h)[:, None] * 0.3
        rgb = np.zeros((h, w, 3), np.float32)
        for c in range(3):
            xs = [p for p, _ in GOLD_STOPS]; ys = [col[c] for _, col in GOLD_STOPS]
            rgb[..., c] = np.interp(t, xs, ys)
    else:
        rgb = np.ones((h, w, 3), np.float32) * np.array(color, np.float32)
    bgra = np.zeros((h, w, 4), np.uint8)
    bgra[..., 0] = (rgb[..., 2] * a * 255).astype(np.uint8)
    bgra[..., 1] = (rgb[..., 1] * a * 255).astype(np.uint8)
    bgra[..., 2] = (rgb[..., 0] * a * 255).astype(np.uint8)
    bgra[..., 3] = (a * 255).astype(np.uint8)
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = bgra
    surf = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
    _cache[key] = (surf, w - 8, asc)
    return _cache[key]

def text(ctx, s, x, y, size, weight='Regular', color=CREAM, alpha=1.0, tracking=0, gold=False, anchor='l'):
    """y = top of the text box"""
    if alpha <= 0.001: return 0
    surf, w, asc = text_surface(s, size, weight, color, tracking, gold)
    if anchor == 'c': x -= w / 2
    elif anchor == 'r': x -= w
    ctx.set_source_surface(surf, x - 4, y - 4)
    ctx.paint_with_alpha(alpha)
    return w

def rise(ctx, s, x, y, size, t, start, weight='Regular', dur=0.55, dy=46, **kw):
    p = ease((t - start) / dur)
    return text(ctx, s, x, y + (1 - p) * dy, size, weight, alpha=p * kw.pop('alpha', 1.0), **kw)

# ---------- line art ----------
def gold_source(ctx):
    g = cairo.LinearGradient(0, 300, W, 1500)
    for p, c in GOLD_STOPS: g.add_color_stop_rgb(p, *c)
    ctx.set_source(g)

def arc_pts(cx, cy, r, a0, a1, n=48):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def plen(pts): return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))

def draw_paths(ctx, paths, p, width=3.0, alpha=1.0):
    """Draw fraction p (0..1) of the combined length of polylines, in order."""
    if p <= 0: return
    total = sum(plen(q) for q in paths); left = total * clamp(p)
    gold_source(ctx); ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.push_group()
    for pts in paths:
        if left <= 0: break
        ctx.move_to(*pts[0])
        for i in range(len(pts) - 1):
            seg = math.dist(pts[i], pts[i + 1])
            if seg >= left:
                f = left / seg if seg else 0
                ctx.line_to(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
                left = 0; break
            ctx.line_to(*pts[i + 1]); left -= seg
        ctx.stroke(); gold_source(ctx); ctx.set_line_width(width)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)

def rect(x, y, w, h): return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
def line(a, b): return [a, b]
def arch(x, y, w, h):  # y = bottom, rounded top
    r = w / 2
    return [(x, y), (x, y - h + r)] + arc_pts(x + r, y - h + r, r, math.pi, 2 * math.pi)[1:] + [(x + w, y)]
def leaf(cx, cy, length, ang, wid=0.32):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for side in (1, -1):
        seg = []
        for i in range(21):
            u = i / 20 if side == 1 else 1 - i / 20
            v = side * wid * length * math.sin(math.pi * u) * 0.5
            x, y = u * length, v
            seg.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        pts += seg
    vein = [(cx, cy), (cx + length * ca, cy + length * sa)]
    return [pts, vein]

# ---------- shared chrome ----------
def chrome(ctx, t, idx, total=6):
    # thin frame + brand + progress ticks
    a = ease(t / 0.4)
    ctx.set_source_rgba(*GOLD, 0.35 * a); ctx.set_line_width(1.5)
    ctx.rectangle(40, 40, W - 80, H - 80); ctx.stroke()
    text(ctx, 'ARCH.STUDIO UZ', MX, 150, 26, 'SemiBold', alpha=a, tracking=6, gold=True)
    text(ctx, '2026', W - MX, 150, 26, 'Light', GREY, alpha=a, tracking=6, anchor='r')
    for i in range(total):
        ctx.set_source_rgba(*GOLD, (0.9 if i <= idx else 0.22) * a)
        ctx.rectangle(MX + i * 54, 210, 40, 4); ctx.fill()

def grain(ctx, t):
    # faint architectural grid in the background
    ctx.set_source_rgba(*GOLD, 0.045); ctx.set_line_width(1)
    off = (t * 12) % 120
    for x in range(0, W + 120, 120):
        ctx.move_to(x - off, 0); ctx.line_to(x - off, H)
    for y in range(0, H + 120, 120):
        ctx.move_to(0, y + off); ctx.line_to(W, y + off)
    ctx.stroke()

# ---------- scenes ----------
def s_hook(ctx, t, D):
    grain(ctx, t); chrome(ctx, t, 0)
    # skyline line drawing
    base = 1210
    paths = [line((MX, base), (W - MX, base)),
             rect(150, base - 360, 150, 360), rect(330, base - 520, 190, 520),
             arch(550, base, 170, 300), rect(750, base - 430, 140, 430)]
    for i in range(5):
        paths.append(line((350 + i * 32, base - 480), (350 + i * 32, base - 40)))
    for j in range(6):
        paths.append(line((770, base - 390 + j * 62), (870, base - 390 + j * 62)))
    draw_paths(ctx, paths, ease_io(t / 2.6), 2.5, 0.9)
    # giant year
    p = ease((t - 0.15) / 0.8)
    text(ctx, '2026', MX - 8, 290 + (1 - p) * 60, 250, 'Black', alpha=p, gold=True, tracking=-6)
    rise(ctx, 'INTERYER VA', MX, 1280, 64, t, 0.6, 'ExtraBold')
    rise(ctx, 'ARXITEKTURA', MX, 1356, 64, t, 0.75, 'ExtraBold')
    rise(ctx, 'TRENDLARI', MX, 1432, 64, t, 0.9, 'ExtraBold', gold=True)
    rise(ctx, 'Uyingiz eskirib qolmasin: 3 trend + 1 maslahat', MX, 1540, 34, t, 1.4, 'Medium', color=GREY)

def trend(num, title1, title2, points, art):
    def scene(ctx, t, D):
        grain(ctx, t); chrome(ctx, t, int(num))
        p = ease(t / 0.6)
        text(ctx, num, W - MX + 10, 250 + (1 - p) * 40, 300, 'Thin', alpha=p * 0.9, gold=True, anchor='r')
        rise(ctx, 'TREND', MX, 300, 30, t, 0.05, 'SemiBold', color=GREY, tracking=10)
        rise(ctx, title1, MX, 350, 84, t, 0.15, 'ExtraBold')
        rise(ctx, title2, MX, 446, 84, t, 0.28, 'ExtraBold', gold=True)
        art(ctx, t)
        for i, s in enumerate(points):
            st = 1.2 + i * 0.45; y = 1290 + i * 92
            q = ease((t - st) / 0.5)
            ctx.set_source_rgba(*GOLD, q); ctx.rectangle(MX, y + 22, 28 * q, 3); ctx.fill()
            rise(ctx, s, MX + 48, y, 40, t, st, 'Medium', dy=0, dur=0.5)
            text  # noqa
    return scene

def art_bio(ctx, t):
    p = ease_io((t - 0.3) / 2.4)
    paths = [arch(300, 1180, 480, 620), arch(330, 1180, 420, 580),
             line((300, 1180), (780, 1180)), line((540, 600), (540, 1180)), line((330, 900), (750, 900))]
    # potted plant
    paths += [[(470, 1180), (455, 1080), (625, 1080), (610, 1180)]]
    stem = [(540, 1080), (545, 990), (538, 900), (542, 820)]
    paths.append(stem)
    for (cx, cy, L, a) in [(542, 1040, 120, -2.5), (542, 1020, 130, -0.6), (544, 960, 115, -2.8),
                           (540, 930, 125, -0.35), (540, 880, 105, -2.2), (542, 850, 110, -0.9), (542, 822, 90, -1.57)]:
        paths += leaf(cx, cy, L, a)
    draw_paths(ctx, paths, p, 3)

def art_mat(ctx, t):
    p = ease_io((t - 0.3) / 2.4)
    x0, w, h = 200, 680, 150
    Y = [640, 870, 1100]
    paths = [rect(x0, Y[0], w, h)]
    for k in range(5):
        y = Y[0] + 25 + k * 25
        paths.append([(x0 + 20 + i * 32, y + 4 * math.sin(i * 0.9 + k)) for i in range(21)])
    paths.append(rect(x0, Y[1], w, h))
    for k in range(4):
        cy = Y[1] + h / 2; r = 26 + k * 20
        paths.append([(x0 + 340 + 2.2 * r * math.cos(a), cy + r * 0.55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)])
    for k in range(3):
        paths.append(line((x0 + 30, Y[1] + 25 + k * 50), (x0 + 150, Y[1] + 35 + k * 50)))
        paths.append(line((x0 + w - 150, Y[1] + 35 + k * 50), (x0 + w - 30, Y[1] + 25 + k * 50)))
    paths.append(rect(x0, Y[2], w, h))
    for k in range(6):
        paths.append(arc_pts(x0 + 95 + k * 100, Y[2] + 125, 70, math.pi * 1.15, math.pi * 1.85, 16))
    draw_paths(ctx, paths, p, 2.6)
    for i, lab in enumerate(['TRAVERTIN', "YOG'OCH", "OHAKLI BO'YOQ"]):
        q = ease((t - 0.8 - i * 0.35) / 0.5)
        text(ctx, lab, x0, Y[i] - 42, 24, 'SemiBold', GREY, alpha=q, tracking=5)

def art_soft(ctx, t):
    p = ease_io((t - 0.3) / 2.4)
    paths = [arch(170, 1180, 300, 560), arch(195, 1180, 250, 520), line((120, 1180), (960, 1180))]
    # round mirror
    paths.append(arc_pts(760, 760, 120, -math.pi / 2, 1.5 * math.pi, 80))
    # curvy sofa
    sofa = [(520, 1140)] + arc_pts(600, 1040, 80, math.pi, 1.5 * math.pi, 20)[1:] + \
           [(860, 960)] + arc_pts(860, 1040, 80, 1.5 * math.pi, 2 * math.pi, 20)[1:] + [(940, 1140)]
    paths.append(sofa)
    paths.append([(520, 1140), (940, 1140)])
    paths.append(arc_pts(730, 1140, 180, math.pi * 1.08, math.pi * 1.92, 30))
    # round side table
    paths.append([(420 + 55 * math.cos(a), 1060 + 16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 50)])
    paths.append(line((420, 1076), (420, 1180)))
    draw_paths(ctx, paths, p, 3)

def s_tip(ctx, t, D):
    grain(ctx, t); chrome(ctx, t, 4)
    p = ease(t / 0.5)
    ctx.set_source_rgba(*GOLD, 0.12 * p); ctx.rectangle(MX - 20, 290, 300, 64); ctx.fill()
    text(ctx, 'MASLAHAT', MX, 300, 34, 'Bold', alpha=p, tracking=10, gold=True)
    rise(ctx, 'Kichik xonani', MX, 400, 78, t, 0.15, 'ExtraBold')
    rise(ctx, 'kattaroq', MX, 490, 78, t, 0.28, 'ExtraBold', gold=True)
    rise(ctx, "ko'rsatish usuli", MX, 580, 78, t, 0.41, 'ExtraBold')
    tips = [('1', 'Och va iliq ranglar', 'devor, shift va pol bir tonda'),
            ('2', 'Katta oyna', "derazaga qarshi — yorug'lik ikki baravar"),
            ('3', 'Yashirin LED yoritish', 'shift va mebel ostida')]
    for i, (n, a1, a2) in enumerate(tips):
        st = 0.9 + i * 0.55; y = 760 + i * 230
        q = ease((t - st) / 0.5)
        ctx.set_source_rgba(*GOLD, 0.7 * q); ctx.set_line_width(2)
        ctx.arc(MX + 42, y + 50, 42, 0, 2 * math.pi); ctx.stroke()
        text(ctx, n, MX + 42, y + 22, 48, 'Light', alpha=q, gold=True, anchor='c')
        rise(ctx, a1, MX + 120, y + 6, 46, t, st, 'Bold', dy=24)
        rise(ctx, a2, MX + 120, y + 70, 32, t, st + 0.1, 'Regular', color=GREY, dy=24)

def s_cta(ctx, t, D):
    grain(ctx, t); chrome(ctx, t, 5)
    cx = W / 2
    # logo mark: arch inside square
    p = ease_io(t / 1.4)
    draw_paths(ctx, [rect(cx - 110, 360, 220, 260), arch(cx - 60, 620, 120, 190), line((cx - 110, 620), (cx + 110, 620))], p, 4)
    q = ease((t - 0.4) / 0.6)
    text(ctx, 'ARCH.STUDIO', cx, 690 + (1 - q) * 30, 92, 'ExtraBold', alpha=q, gold=True, anchor='c', tracking=4)
    text(ctx, 'UZ', cx, 800 + (1 - q) * 30, 34, 'Light', GREY, alpha=q, anchor='c', tracking=20)
    rise(ctx, 'Arxitektura va interyer dizayni', cx, 930, 40, t, 0.7, 'Medium', anchor='c')
    rise(ctx, 'Loyihangizni biz bilan boshlang', cx, 990, 40, t, 0.8, 'Medium', anchor='c')
    # phone pill
    r = ease((t - 1.1) / 0.6)
    pw, ph = 760, 130; px, py = cx - pw / 2, 1110
    ctx.save(); ctx.translate(cx, py + ph / 2); s = 0.9 + 0.1 * r; ctx.scale(s, s); ctx.translate(-cx, -(py + ph / 2))
    ctx.new_path(); rr = ph / 2
    ctx.arc(px + rr, py + rr, rr, math.pi / 2, 1.5 * math.pi); ctx.arc(px + pw - rr, py + rr, rr, -math.pi / 2, math.pi / 2); ctx.close_path()
    g = cairo.LinearGradient(px, py, px + pw, py + ph)
    for pp, c in GOLD_STOPS: g.add_color_stop_rgba(pp, *c, r)
    ctx.set_source(g); ctx.fill()
    text(ctx, '+998 99 915 33 70', cx, py + 34, 58, 'Bold', (0.06, 0.05, 0.04), alpha=r, anchor='c', tracking=2)
    ctx.restore()
    pulse = 0.55 + 0.45 * math.sin(max(0, t - 1.8) * 4)
    rise(ctx, "Saqlab qo'ying va do'stingizga yuboring", cx, 1320, 34, t, 1.5, 'Regular', color=GREY, anchor='c')
    rise(ctx, 'BEPUL KONSULTATSIYA', cx, 1390, 34, t, 1.7, 'Bold', anchor='c', tracking=6, gold=True, alpha=pulse if t > 2.2 else 1)

SCENES = [
    ('s1', 4.0, s_hook),
    ('s2', 5.5, trend('01', 'Biofil', 'dizayn', ['Uy ichida tabiat', "Jonli o'simliklar, ichki bog'", "Katta derazalar, ko'p yorug'lik"], art_bio)),
    ('s3', 5.5, trend('02', 'Tabiiy', 'materiallar', ['Travertin va tosh', "Ochiq, mat yog'och", "Ohakli bo'yoq va lyon"], art_mat)),
    ('s4', 5.5, trend('03', 'Yumshoq', 'shakllar', ['Arkali eshik va derazalar', 'Dumaloq, egri mebel', "O'tkir burchaklarsiz"], art_soft)),
    ('s5', 5.0, s_tip),
    ('s6', 4.5, s_cta),
]

def frame(fn, t, D, fade_in=True):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    # soft vignette glow
    g = cairo.RadialGradient(W * 0.3, H * 0.35, 50, W * 0.3, H * 0.35, 1300)
    g.add_color_stop_rgba(0, 0.25, 0.19, 0.08, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.paint()
    fn(ctx, t, D)
    # dip to black at scene edges
    a = 0.0
    if fade_in and t < 0.2: a = 1 - t / 0.2
    if t > D - 0.2: a = max(a, (t - (D - 0.2)) / 0.2)
    if a > 0: ctx.set_source_rgba(0, 0, 0, a); ctx.paint()
    surf.flush()
    return surf

def render(name, D, fn, idx):
    tmp = f'out/{name}.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(D * FPS))
    for i in range(n):
        s = frame(fn, i / FPS, D, fade_in=idx > 0)
        pr.stdin.write(bytes(s.get_data()))
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, f'out/{name}.mp4')
    else: sys.exit('ffmpeg failed ' + name)

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    if sys.argv[1] == 'stills':
        for idx, (name, D, fn) in enumerate(SCENES):
            frame(fn, D - 0.35, D).write_to_png(f'out/still_{name}.png')
    else:
        for idx, (name, D, fn) in enumerate(SCENES):
            render(name, D, fn, idx)

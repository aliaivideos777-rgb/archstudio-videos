"""Archstudio.uz — "Uy qurishdan oldin" 14/30: Qiyshiq uchastkaga uy qanday sig'adi?
Sxematik (animatsion) namuna. 1080x1920, 30 fps.
Ishlatish:  python3 qiyshiq_uchastka.py frames OUT.mp4   |  python3 qiyshiq_uchastka.py still T OUT.png
"""
import sys, math, subprocess
import cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
SERIES = None  # seriyadan tashqari qo'shimcha video; raqamli qism uchun masalan "17/30"
GOLD = (0.83, 0.67, 0.36); GOLD_L = (0.95, 0.82, 0.52); CREAM = (0.96, 0.93, 0.86)
GREY = (0.55, 0.53, 0.5); RED = (0.86, 0.3, 0.26); GREEN = (0.4, 0.78, 0.5)
BG0 = (0.11, 0.095, 0.07); BG1 = (0.025, 0.022, 0.018)
FONT = "Montserrat"
import os
_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
LOGO_FULL = cairo.ImageSurface.create_from_png(os.path.join(_ASSETS, 'logo_full.png'))
LOGO_ICON = cairo.ImageSurface.create_from_png(os.path.join(_ASSETS, 'logo_icon.png'))

def logo(ctx, surf, x, y, h, alpha=1.0):
    """paint logo PNG with its top-left at (x,y), scaled to height h. Returns drawn width."""
    k = h / surf.get_height()
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint_with_alpha(alpha); ctx.restore()
    return surf.get_width() * k

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def fade(t, a, b, d=0.35):
    """1 inside [a,b], fading in/out over d."""
    return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))

def text(ctx, s, x, y, size, bold=True, col=CREAM, alpha=1.0, anchor='l', tracking=0, gold=False):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    if tracking:
        widths = [ctx.text_extents(c).x_advance + tracking for c in s]; tw = sum(widths) - tracking
    else:
        tw = ctx.text_extents(s).x_advance
    if anchor == 'c': x -= tw / 2
    elif anchor == 'r': x -= tw
    if gold:
        g = cairo.LinearGradient(x, y - size, x, y)
        g.add_color_stop_rgba(0, *GOLD_L, alpha); g.add_color_stop_rgba(1, *GOLD, alpha); ctx.set_source(g)
    else:
        ctx.set_source_rgba(*col, alpha)
    if tracking:
        cx = x
        for c, w in zip(s, widths):
            ctx.move_to(cx, y); ctx.show_text(c); cx += w
    else:
        ctx.move_to(x, y); ctx.show_text(s)
    return tw

def rr(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def cross(ctx, x, y, r, a, w=14):
    ctx.set_source_rgba(*RED, a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    k = r * 0.42
    ctx.move_to(x - k, y - k); ctx.line_to(x + k, y + k); ctx.move_to(x + k, y - k); ctx.line_to(x - k, y + k); ctx.stroke()

def check(ctx, x, y, r, a, w=14):
    ctx.set_source_rgba(*GREEN, a); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - r * .45, y); ctx.line_to(x - r * .1, y + r * .35); ctx.line_to(x + r * .45, y - r * .35); ctx.stroke()

def poly_path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()

def dashed_partial(ctx, pts, prog, col, alpha, width=5):
    """draw closed polyline progressively (0..1)."""
    segs = list(zip(pts, pts[1:] + pts[:1])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L)
    rem = prog * tot
    ctx.set_source_rgba(*col, alpha); ctx.set_line_width(width); ctx.set_dash([18, 10]); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*pts[0])
    for (a, b), l in zip(segs, L):
        if rem <= 0: break
        f = min(1, rem / l); ctx.line_to(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); rem -= l
    ctx.stroke(); ctx.set_dash([])

# ---------------------------------------------------------------- Usta Arxitektor (series hero)
SKIN = (0.93, 0.76, 0.6); SKIN_D = (0.8, 0.6, 0.45); HAT = (0.96, 0.74, 0.2); HAT_D = (0.78, 0.55, 0.12)
SHIRT = (0.93, 0.9, 0.84); PANTS = (0.2, 0.3, 0.45); VEST = (0.95, 0.55, 0.15); INK = (0.12, 0.1, 0.08)

def limb(ctx, pts, w, col):
    ctx.set_source_rgb(*col); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.stroke()

def arm(ctx, sx, sy, a1, a2, L=70, thumb=False):
    ex = sx + L * math.cos(a1); ey = sy + L * math.sin(a1); hx = ex + L * math.cos(a2); hy = ey + L * math.sin(a2)
    limb(ctx, [(sx, sy), (ex, ey), (hx, hy)], 26, SHIRT)
    ctx.set_source_rgb(*SKIN); ctx.arc(hx, hy, 17, 0, 2 * math.pi); ctx.fill()
    if thumb: rr(ctx, hx - 7, hy - 39, 14, 28, 7); ctx.fill()
    return hx, hy

def hero(ctx, x, y, s, pose, t, alpha=1.0):
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    bob = 4 * math.sin(t * 3.2)
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.save(); ctx.scale(1, 0.25); ctx.arc(0, 0, 95, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    limb(ctx, [(-28, -150), (-30, -15)], 34, PANTS); limb(ctx, [(28, -150), (30, -15)], 34, PANTS)
    for sx in (-34, 34): ctx.set_source_rgb(*INK); rr(ctx, sx - 28, -24, 56, 26, 12); ctx.fill()
    ctx.translate(0, bob)
    ctx.set_source_rgb(*VEST); rr(ctx, -70, -300, 140, 165, 40); ctx.fill()
    ctx.set_source_rgb(*SHIRT); ctx.move_to(-22, -300); ctx.line_to(0, -250); ctx.line_to(22, -300); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 0.85, 0.9); ctx.rectangle(-70, -225, 140, 12); ctx.fill()
    ctx.set_source_rgb(*PANTS); rr(ctx, -70, -160, 140, 30, 10); ctx.fill()
    ctx.set_source_rgb(*GOLD); ctx.rectangle(30, -290, 8, 34); ctx.fill()
    L_sh, R_sh = (-62, -275), (62, -275); mouth = 'smile'
    if pose == 'point':
        arm(ctx, *L_sh, math.radians(110), math.radians(95))
        hx, hy = arm(ctx, *R_sh, math.radians(-10), math.radians(-15), L=78)
        ctx.set_source_rgb(*SKIN); rr(ctx, hx, hy - 7, 34, 14, 7); ctx.fill()
    elif pose == 'shock':
        arm(ctx, *L_sh, math.radians(-120), math.radians(-40), L=72); arm(ctx, *R_sh, math.radians(-60), math.radians(-140), L=72); mouth = 'o'
    elif pose == 'thumb':
        arm(ctx, *L_sh, math.radians(110), math.radians(95)); arm(ctx, *R_sh, math.radians(20), math.radians(-70), thumb=True); mouth = 'grin'
    elif pose == 'wave':
        arm(ctx, *L_sh, math.radians(110), math.radians(95)); arm(ctx, *R_sh, math.radians(-30), math.radians(-80) + math.sin(t * 9) * 0.35)
    else:
        arm(ctx, *L_sh, math.radians(110), math.radians(95)); arm(ctx, *R_sh, math.radians(70), math.radians(85))
    hx, hy = 0, -385
    ctx.set_source_rgb(*SKIN); ctx.arc(hx, hy, 82, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*SKIN_D); ctx.arc(hx - 82, hy + 8, 16, 0, 2 * math.pi); ctx.fill(); ctx.arc(hx + 82, hy + 8, 16, 0, 2 * math.pi); ctx.fill()
    blink = (t % 3.1) < 0.12
    for ex in (-30, 30):
        if blink: limb(ctx, [(hx + ex - 10, hy), (hx + ex + 10, hy)], 5, INK)
        elif mouth == 'o':
            ctx.set_source_rgb(1, 1, 1); ctx.arc(hx + ex, hy - 2, 15, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(*INK); ctx.arc(hx + ex, hy - 2, 7, 0, 2 * math.pi); ctx.fill()
        else:
            ctx.set_source_rgb(*INK); ctx.arc(hx + ex, hy, 9, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(1, 1, 1); ctx.arc(hx + ex + 3, hy - 3, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.95, 0.5, 0.45, 0.35)
    for ex in (-50, 50): ctx.arc(hx + ex, hy + 25, 13, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5)
    if mouth == 'smile': ctx.arc(hx, hy + 22, 20, math.radians(20), math.radians(160)); ctx.stroke()
    elif mouth == 'grin':
        ctx.move_to(hx - 26, hy + 24); ctx.arc_negative(hx, hy + 24, 26, math.pi, 0); ctx.close_path(); ctx.set_source_rgb(0.5, 0.15, 0.15); ctx.fill()
    else:
        ctx.set_source_rgb(0.4, 0.12, 0.12); ctx.save(); ctx.translate(hx, hy + 38); ctx.scale(1, 1.3); ctx.arc(0, 0, 13, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5); lift = -10 if mouth == 'o' else 0
    for ex in (-30, 30): ctx.move_to(hx + ex - 14, hy - 28 + lift); ctx.line_to(hx + ex + 14, hy - 30 + lift); ctx.stroke()
    ctx.set_source_rgb(*HAT); ctx.arc(hx, hy - 40, 88, math.pi, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*HAT_D); rr(ctx, hx - 112, hy - 48, 224, 22, 11); ctx.fill(); rr(ctx, hx - 12, hy - 126, 24, 80, 10); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.arc(hx - 40, hy - 90, 18, 0, 2 * math.pi); ctx.fill()
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)

# ---------------------------------------------------------------- geometry (metres, street on top)
PLOT = [(0, 0), (11, 0), (14, 32), (4.5, 31)]
def shoelace(p): return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2
PLOT_AREA = shoelace(PLOT)  # 342.75 m2
EDGES = [math.dist(PLOT[i], PLOT[(i + 1) % 4]) for i in range(4)]
RECT = (1, 4, 10, 24)  # x0,y0,x1,y1 — naive box 9 x 20 m
BLOCKS = [(2.5, 3, 10.0, 10), (3.7, 10, 10.8, 18), (4.9, 18, 11.6, 26)]
FLOOR1 = [  # name, x0,y0,x1,y1
    ("Avtoturargoh", 2.5, 3, 10.0, 10),
    ("Oshxona-zal", 3.7, 10, 10.8, 18),
    ("Mehmonxona", 4.9, 18, 11.6, 23),
    ("Zina", 4.9, 23, 8.3, 26),
    ("Sanuzel", 8.3, 23, 11.6, 26),
]
FLOOR2 = [
    ("Terrasa", 2.5, 3, 10.0, 10),
    ("Yotoqxona", 3.7, 10, 7.5, 15),
    ("Yotoqxona", 7.5, 10, 10.8, 15),
    ("Hol", 3.7, 15, 7.5, 18),
    ("Sanuzel", 7.5, 15, 10.8, 18),
    ("Yotoqxona", 4.9, 18, 11.6, 23),
    ("Zina", 4.9, 23, 8.3, 26),
    ("Garderob", 8.3, 23, 11.6, 26),
]
def area(r): return (r[3] - r[1]) * (r[4] - r[2]) if len(r) == 5 else (r[2] - r[0]) * (r[3] - r[1])

def left_x(y): return PLOT[0][0] + (PLOT[3][0] - PLOT[0][0]) * y / PLOT[3][1]
def right_x(y): return PLOT[1][0] + (PLOT[2][0] - PLOT[1][0]) * y / PLOT[2][1]
for b in BLOCKS:  # safety: every block keeps >= ~1 m from the plot edges
    for yy in (b[1], b[3]):
        assert b[0] - left_x(yy) >= 0.95 and right_x(yy) - b[2] >= 0.95, b

SC = 30.0; OX = 540 - 7 * SC; OY = 545
def P(x, y): return (OX + x * SC, OY + y * SC)

def ground(ctx, a):
    """faint satellite-like ground: neighbours + street."""
    ctx.set_source_rgba(0.16, 0.15, 0.13, a); ctx.rectangle(0, OY - 2.6 * SC, W, 1.9 * SC); ctx.fill()  # street
    ctx.set_source_rgba(1, 1, 1, 0.18 * a); ctx.set_line_width(3); ctx.set_dash([26, 20])
    ctx.move_to(0, OY - 1.65 * SC); ctx.line_to(W, OY - 1.65 * SC); ctx.stroke(); ctx.set_dash([])
    text(ctx, "KO'CHA", 90, OY - 1.0 * SC, 22, True, GREY, 0.8 * a, tracking=6)
    ctx.set_source_rgba(0.09, 0.085, 0.07, a)
    poly_path(ctx, [P(-9, 0), P(-0.4, 0), P(4.1, 31), P(-9, 31)]); ctx.fill()
    poly_path(ctx, [P(11.4, 0), P(24, 0), P(24, 32), P(14.4, 32)]); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.05 * a)
    for (x0, y0, x1, y1) in [(-7, 3, -2.5, 11), (-7, 14, -1.5, 22), (12.5, 2, 18, 9), (13, 13, 19, 23)]:
        poly_path(ctx, [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]); ctx.fill()

def plot_fill(ctx, a):
    ctx.set_source_rgba(*GOLD, 0.07 * a); poly_path(ctx, [P(*p) for p in PLOT]); ctx.fill()

def dim_label(ctx, s, x, y, a, size=24):
    ctx.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    tw = ctx.text_extents(s).x_advance
    ctx.set_source_rgba(0.08, 0.07, 0.05, 0.92 * a); rr(ctx, x - tw / 2 - 12, y - size - 4, tw + 24, size + 18, 10); ctx.fill()
    ctx.set_source_rgba(*GOLD, a); ctx.set_line_width(2); rr(ctx, x - tw / 2 - 12, y - size - 4, tw + 24, size + 18, 10); ctx.stroke()
    text(ctx, s, x, y + 2, size, True, CREAM, a, anchor='c')

def room(ctx, name, x0, y0, x1, y1, a, col=GOLD, fill=0.14):
    p0 = P(x0, y0); p1 = P(x1, y1); w = p1[0] - p0[0]; h = p1[1] - p0[1]
    ctx.set_source_rgba(*col, fill * a); ctx.rectangle(p0[0], p0[1], w, h); ctx.fill()
    ctx.set_source_rgba(*CREAM, 0.9 * a); ctx.set_line_width(5); ctx.rectangle(p0[0], p0[1], w, h); ctx.stroke()
    cx, cy = p0[0] + w / 2, p0[1] + h / 2
    sz = 24 if w >= 180 else (18 if w >= 105 else 16)
    text(ctx, name, cx, cy - 4, sz, True, CREAM, a, anchor='c')
    text(ctx, f"≈{(x1 - x0) * (y1 - y0):.1f} m²".replace('.', ','), cx, cy + 26, sz - 2, True, GOLD_L, a, anchor='c')

# ---------------------------------------------------------------- isometric massing
def iso(x, y, z, cx=719, cy=700, s=23.0):
    return (cx + (x - y) * 0.866 * s, cy + (x + y) * 0.5 * s - z * s)

def iso_box(ctx, b, z1, a, k):
    x0, y0, x1, y1 = b
    def q(pts, col, al):
        ctx.set_source_rgba(*col, al * a); poly_path(ctx, [iso(*p) for p in pts]); ctx.fill_preserve()
        ctx.set_source_rgba(*GOLD, 0.9 * a); ctx.set_line_width(2.5); ctx.stroke()
    # visible faces: +y (south, front-left) and +x (east, front-right), top
    q([(x0, y1, 0), (x1, y1, 0), (x1, y1, z1), (x0, y1, z1)], (0.78, 0.74, 0.68), 1)
    q([(x1, y0, 0), (x1, y1, 0), (x1, y1, z1), (x1, y0, z1)], (0.55, 0.52, 0.48), 1)
    q([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0.25, 0.23, 0.2), 1)
    # windows (only once walls tall enough)
    if z1 > 2.4:
        ctx.set_source_rgba(0.15, 0.2, 0.26, 0.95 * a * k)
        floors = [0.9] + ([4.1] if z1 > 5 else [])
        for zb in floors:
            wx = x0 + 1.0
            while wx + 1.6 <= x1 - 0.8:
                poly_path(ctx, [iso(wx, y1, zb), iso(wx + 1.6, y1, zb), iso(wx + 1.6, y1, zb + 1.7), iso(wx, y1, zb + 1.7)]); ctx.fill()
                wx += 2.6
            wy = y0 + 1.2
            while wy + 1.4 <= y1 - 0.8:
                poly_path(ctx, [iso(x1, wy, zb), iso(x1, wy + 1.4, zb), iso(x1, wy + 1.4, zb + 1.7), iso(x1, wy, zb + 1.7)]); ctx.fill()
                wy += 3.0

# ---------------------------------------------------------------- frame chrome
def background(ctx):
    g = cairo.RadialGradient(540, 700, 100, 540, 960, 1300)
    g.add_color_stop_rgb(0, *BG0); g.add_color_stop_rgb(1, *BG1); ctx.set_source(g); ctx.paint()

def chrome(ctx, t):
    ctx.set_source_rgba(*GOLD, 0.35); ctx.set_line_width(1.5); ctx.rectangle(40, 40, W - 80, H - 80); ctx.stroke()
    lw = logo(ctx, LOGO_ICON, 88, 70, 66)
    text(ctx, 'ARCHSTUDIO.UZ', 88 + lw + 16, 114, 26, True, tracking=6, gold=True)
    text(ctx, "UY QURISHDAN OLDIN" + (f" · {SERIES}" if SERIES else ""), W - 90, 128, 20, False, GREY, 0.9, anchor='r', tracking=3)
    # progress dashes
    for i in range(4):
        on = t > [0, 16, 30, 46][i]
        ctx.set_source_rgba(*GOLD, 0.9 if on else 0.2); ctx.rectangle(90 + i * 34, 150, 24, 4); ctx.fill()

def caption(ctx, s, a):
    if a <= 0: return
    ctx.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(38)
    words = s.split(); lines = []; cur = ''
    for w_ in words:
        tst = (cur + ' ' + w_).strip()
        if ctx.text_extents(tst).x_advance > 860 and cur: lines.append(cur); cur = w_
        else: cur = tst
    lines.append(cur)
    lh = 52; bh = len(lines) * lh + 34; by = 1640 - bh / 2
    tw = max(ctx.text_extents(l).x_advance for l in lines)
    ctx.set_source_rgba(0, 0, 0, 0.72 * a); rr(ctx, 540 - tw / 2 - 30, by, tw + 60, bh, 14); ctx.fill()
    for i, l in enumerate(lines):
        text(ctx, l, 540, by + 17 + lh * (i + 0.78), 38, True, CREAM, a, anchor='c')

def title(ctx, big, small, a, t0, t, gold_big=True, y=300):
    if a <= 0: return
    k = ease((t - t0) / 0.5); dy = (1 - k) * 30
    text(ctx, big, 540, y + dy, 64, True, CREAM, a * k, anchor='c', gold=gold_big)
    if small: text(ctx, small, 540, y + 62 + dy, 34, False, CREAM, a * k * 0.85, anchor='c')

# ---------------------------------------------------------------- timeline
CAPS = [
    (0.0, 4.6, "Uchastka qiyshiq bo'lsa, bunga uy sig'maydi deyishadi."),
    (4.6, 10.0, "Tor, uzun, ikki tomoni qiya. Bunday yer juda ko'p uchraydi."),
    (10.0, 16.0, "Oddiy to'rtburchak uy qo'yilsa, burchagi chegaradan chiqib ketadi."),
    (16.0, 23.0, "Yechim: uyni bloklarga bo'lib, chegara bo'ylab pog'onali suramiz."),
    (23.0, 30.0, "Har bir pog'ona fasadga hajm beradi, xonalarga esa ko'proq yorug'lik."),
    (30.0, 38.0, "1-qavat: avtoturargoh, oshxona-zal, mehmonxona, zina va sanuzel."),
    (38.0, 46.0, "2-qavat: 3 ta yotoqxona, hol, sanuzel, garderob va terrasa."),
    (46.0, 52.0, "Xulosa: muammo uchastkada emas, loyihasiz qurishda."),
    (52.0, 58.0, "Uchastkangiz qiyshiqmi? Izohda yozing yoki Telegramga: @Archstudiouz"),
]
DUR = 58.0

def frame(ctx, t):
    background(ctx)
    plot_px = [P(*p) for p in PLOT]
    # ---------- plan scenes 0..23 and 30..46
    plan_a = fade(t, 0, 23.3, 0.4) + fade(t, 29.7, 46.3, 0.4)
    if plan_a > 0:
        ground(ctx, plan_a)
        draw = ease((t - 0.3) / 1.6) if t < 23.3 else 1
        plot_fill(ctx, plan_a * draw)
        dashed_partial(ctx, plot_px, draw, GOLD_L, plan_a)
        for c in plot_px:
            ctx.set_source_rgba(*GOLD_L, plan_a * draw); ctx.arc(*c, 7, 0, 2 * math.pi); ctx.fill()
    # S1 hook
    a = fade(t, 0, 4.6, 0.3)
    if a:
        title(ctx, "Qiyshiq uchastka?", "\"Bunga uy sig'maydi\"", a, 0.0, t)
        hero(ctx, 850, 1440, 0.5, 'shock', t, a)
    # S2 dimensions
    a = fade(t, 4.6, 10.0)
    if a:
        title(ctx, "Qiyshiq uchastka", f"umumiy maydoni ≈ {PLOT_AREA:.0f} m² ({PLOT_AREA / 100:.1f} sotix)".replace('.', ','), a, 4.6, t)
        mids = [((plot_px[i][0] + plot_px[(i + 1) % 4][0]) / 2, (plot_px[i][1] + plot_px[(i + 1) % 4][1]) / 2) for i in range(4)]
        offs = [(0, -16), (74, 0), (0, -22), (-70, 0)]
        for i in range(4):
            k = ease((t - 5.0 - i * 0.35) / 0.4)
            dim_label(ctx, f"{EDGES[i]:.1f} m".replace('.', ',').replace(',0 m', ' m'), mids[i][0] + offs[i][0], mids[i][1] + offs[i][1], a * k)
        hero(ctx, 860, 1440, 0.42, 'point', t, a)
    # S3 naive rectangle
    a = fade(t, 10.0, 16.0)
    if a:
        title(ctx, "To'rtburchak uy", "sig'maydi", a, 10.0, t)
        k = ease((t - 10.4) / 0.6)
        x0, y0, x1, y1 = RECT; p0 = P(x0, y0); p1 = P(x1, y1)
        ctx.set_source_rgba(*RED, 0.33 * a * k); ctx.rectangle(p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]); ctx.fill()
        ctx.set_source_rgba(*RED, a * k); ctx.set_line_width(5); ctx.rectangle(p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1]); ctx.stroke()
        text(ctx, "9 × 20 m", (p0[0] + p1[0]) / 2, p0[1] + 50, 26, True, CREAM, a * k, anchor='c')
        # overflow wedge outside the left boundary (pulsing)
        pulse = 0.5 + 0.5 * math.sin(t * 7)
        k2 = ease((t - 11.6) / 0.4)
        yc = (x0 - PLOT[0][0]) * PLOT[3][1] / (PLOT[3][0] - PLOT[0][0])  # where left edge reaches x0
        ctx.set_source_rgba(1, 0.25, 0.2, (0.45 + 0.4 * pulse) * a * k2)
        poly_path(ctx, [P(x0, yc), P(left_x(y1), y1), P(x0, y1)]); ctx.fill()
        if k2 > 0:
            dim_label(ctx, "chegaradan chiqadi", P(x0, y1)[0] - 10, P(x0, y1)[1] + 70, a * k2, 24)
        cross(ctx, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 58, a * ease((t - 12.4) / 0.35))
    # S4 stepped footprint
    a = fade(t, 16.0, 23.3, 0.4)
    if a:
        title(ctx, "Yechim: pog'onali uy", "uchastka chizig'ini takrorlaydi", a, 16.0, t)
        for i, b in enumerate(BLOCKS):
            k = ease((t - 16.6 - i * 0.9) / 0.6)
            if k <= 0: continue
            sx = (1 - k) * -60
            p0 = P(b[0], b[1]); p1 = P(b[2], b[3])
            ctx.set_source_rgba(*GOLD, 0.25 * a * k); ctx.rectangle(p0[0] + sx, p0[1], p1[0] - p0[0], p1[1] - p0[1]); ctx.fill()
            ctx.set_source_rgba(*GOLD_L, a * k); ctx.set_line_width(5); ctx.rectangle(p0[0] + sx, p0[1], p1[0] - p0[0], p1[1] - p0[1]); ctx.stroke()
            text(ctx, f"{i + 1}-blok", (p0[0] + p1[0]) / 2 + sx, (p0[1] + p1[1]) / 2 + 10, 28, True, CREAM, a * k, anchor='c')
        # step arrows
        ka = ease((t - 19.6) / 0.5)
        if ka > 0:
            for yb, dx in ((10, 1.2), (18, 1.2)):
                pa = P(BLOCKS[0][0] - 0.2 if yb == 10 else BLOCKS[1][0] - 0.2, yb)
                ctx.set_source_rgba(*GOLD_L, a * ka); ctx.set_line_width(4)
                ctx.move_to(pa[0] - 6, pa[1]); ctx.line_to(pa[0] + dx * SC + 10, pa[1]); ctx.stroke()
                ex = pa[0] + dx * SC + 14
                ctx.move_to(ex, pa[1]); ctx.line_to(ex - 14, pa[1] - 9); ctx.line_to(ex - 14, pa[1] + 9); ctx.close_path(); ctx.fill()
        check(ctx, 880, 1180, 50, a * ease((t - 21.2) / 0.35))
    # S5 isometric
    a = fade(t, 23.0, 30.0, 0.45)
    if a:
        title(ctx, "Yechim: pog'onali uy", "2 qavat · 3 blok · 3 yotoqxona", a, 23.0, t, y=290)
        ctx.save()
        zoom = 1 + 0.04 * ease_io((t - 23) / 7); ctx.translate(540, 900); ctx.scale(zoom, zoom); ctx.translate(-540, -900)
        cy = 640
        ctx.set_source_rgba(*GOLD, 0.08 * a); poly_path(ctx, [iso(*p, 0) for p in PLOT]); ctx.fill_preserve()
        ctx.set_source_rgba(*GOLD_L, 0.8 * a); ctx.set_line_width(3); ctx.set_dash([14, 9]); ctx.stroke(); ctx.set_dash([])
        heights = [3.2, 6.6, 6.6]
        for i, b in enumerate(BLOCKS):
            k = ease_io((t - 23.5 - i * 0.6) / 1.2)
            if k > 0: iso_box(ctx, b[:4], heights[i] * k, a, ease((t - 25.5) / 0.8))
        ctx.restore()
    # S6 floor 1
    a = fade(t, 30.0, 38.0)
    if a:
        title(ctx, "1-QAVAT", "kunduzgi zona", a, 30.0, t)
        for i, r in enumerate(FLOOR1):
            k = ease((t - 30.5 - i * 0.55) / 0.45)
            if k > 0: room(ctx, *r, a * k, GREY if r[0] == 'Avtoturargoh' else GOLD)
        # entrance arrow from street
        ka = ease((t - 33.6) / 0.6)
        if ka > 0:
            ctx.set_source_rgba(*RED, a * ka); ctx.set_line_width(6); ctx.set_dash([14, 10])
            s0 = P(9.4, -1.2); s1 = P(9.4, 2.2 + 8 * ka)
            ctx.move_to(*s0); ctx.line_to(*s1); ctx.stroke(); ctx.set_dash([])
    # S7 floor 2
    a = fade(t, 38.0, 46.3, 0.4)
    if a:
        title(ctx, "2-QAVAT", "tungi zona", a, 38.0, t)
        for i, r in enumerate(FLOOR2):
            k = ease((t - 38.5 - i * 0.45) / 0.4)
            if k <= 0: continue
            if r[0] == 'Terrasa':
                room(ctx, *r, a * k, GREEN, 0.12)
            else:
                room(ctx, *r, a * k, (0.85, 0.55, 0.55) if r[0] == 'Yotoqxona' else GOLD, 0.2 if r[0] == 'Yotoqxona' else 0.12)
    # S8 conclusion
    a = fade(t, 46.0, 52.0)
    if a:
        k1 = ease((t - 46.2) / 0.5)
        text(ctx, "XULOSA", 540, 560, 30, True,anchor='c', tracking=8, gold=True, alpha=a * k1)
        w_ = text(ctx, "qiyshiq uchastka", 540, 700, 52, True, GREY, a * k1, anchor='c')
        ks = ease((t - 47.2) / 0.5)
        ctx.set_source_rgba(*RED, a * ks); ctx.set_line_width(6); ctx.move_to(540 - w_ / 2, 684); ctx.line_to(540 - w_ / 2 + w_ * ks, 684); ctx.stroke()
        k2 = ease((t - 47.8) / 0.6)
        text(ctx, "to'g'ri loyiha", 540, 800 + (1 - k2) * 20, 72, True,anchor='c', gold=True, alpha=a * k2)
        text(ctx, "har qanday shaklga uy sig'diradi", 540, 870 + (1 - k2) * 20, 36, True, CREAM, a * k2, anchor='c')
        hero(ctx, 540, 1390, 0.62, 'thumb', t, a * ease((t - 46.4) / 0.5))
        text(ctx, "* Sxematik namuna. Aniq loyiha uchastka o'lchovi asosida chiziladi.", 540, 1480, 22, False, GREY, a * k2, anchor='c')
    # S9 end card
    a = ease((t - 52.0) / 0.5)
    if a:
        lh = 360; lwid = LOGO_FULL.get_width() * lh / LOGO_FULL.get_height(); zz = 0.94 + 0.06 * a
        ctx.save(); ctx.translate(540, 500); ctx.scale(zz, zz); logo(ctx, LOGO_FULL, -lwid / 2, -lh / 2 - 20, lh, a); ctx.restore()
        text(ctx, "UY QURISHDAN OLDIN", 540, 735, 26, False, GREY, a, anchor='c', tracking=7)
        if SERIES:
            n = int(SERIES.split('/')[0])
            for i in range(30):
                ctx.set_source_rgba(*GOLD, a * (0.95 if i < n else 0.2)); ctx.rectangle(270 + i * 18, 780, 12, 8); ctx.fill()
            text(ctx, SERIES.replace('/', ' / '), 540, 840, 26, True, CREAM, a, anchor='c')
        text(ctx, "Uchastkangiz qiyshiqmi? Izohda yozing", 540, 925, 36, True, CREAM, a, anchor='c')
        text(ctx, "Telegram: @Archstudiouz", 540, 980, 34, True,anchor='c', gold=True, alpha=a)
        kb = ease((t - 53.2) / 0.5); pul = 1 + 0.03 * math.sin(t * 5)
        ctx.save(); ctx.translate(680, 1090); ctx.scale(pul, pul)
        g = cairo.LinearGradient(-170, -40, 170, 40); g.add_color_stop_rgba(0, *GOLD_L, a * kb); g.add_color_stop_rgba(1, *GOLD, a * kb)
        ctx.set_source(g); rr(ctx, -170, -40, 340, 80, 40); ctx.fill()
        text(ctx, "OBUNA BO'LING", 0, 12, 30, True, (0.1, 0.08, 0.05), a * kb, anchor='c', tracking=3)
        ctx.restore()
        hero(ctx, 300, 1300, 0.55, 'wave', t, a)
    chrome(ctx, t)
    for (s, e, c) in CAPS:
        caption(ctx, c, fade(t, s, e, 0.2))

# ---------------------------------------------------------------- audio: soft pad + whooshes (own, generated)
def make_audio(path, dur=DUR, sr=44100):
    n = int(dur * sr); tt = np.arange(n) / sr; out = np.zeros(n)
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    seg = 4.0
    for ci in range(int(dur / seg) + 1):
        notes = chords[ci % 4]; s0 = int(ci * seg * sr); s1 = min(n, int((ci + 1) * seg * sr + 1.0 * sr))
        if s0 >= n: break
        lt = np.arange(s1 - s0) / sr
        env = np.minimum(1, lt / 1.2) * np.clip((seg + 1.0 - lt) / 1.0, 0, 1)
        for m in notes + [notes[0] - 12]:
            f = 440 * 2 ** ((m - 69) / 12)
            out[s0:s1] += 0.05 * env * (np.sin(2 * np.pi * f * lt) + 0.3 * np.sin(2 * np.pi * 2 * f * lt + 0.3))
        # soft pluck arpeggio
        for j in range(4):
            ps = s0 + int(j * sr);
            if ps >= n: break
            pl = np.arange(min(int(0.9 * sr), n - ps)) / sr; m = notes[j % 3] + 12
            out[ps:ps + len(pl)] += 0.06 * np.exp(-pl * 5) * np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * pl)
    rng = np.random.default_rng(1)
    for st in [4.6, 10.0, 16.0, 23.0, 30.0, 38.0, 46.0, 52.0]:
        s0 = int((st - 0.25) * sr); L = int(0.5 * sr); nz = rng.standard_normal(L)
        nz = np.convolve(nz, np.ones(30) / 30, mode='same'); e = np.sin(np.linspace(0, np.pi, L)) ** 2
        out[s0:s0 + L] += 0.18 * nz * e
    out[-int(1.5 * sr):] *= np.linspace(1, 0, int(1.5 * sr))
    out = out / np.max(np.abs(out)) * 0.5
    import wave
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    mode = sys.argv[1]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if mode == 'still':
        ctx = cairo.Context(surf); frame(ctx, float(sys.argv[2])); surf.write_to_png(sys.argv[3])
    elif mode == 'frames':
        out = sys.argv[2]; wav = out + '.wav'; make_audio(wav)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            ctx = cairo.Context(surf); ctx.set_operator(cairo.OPERATOR_SOURCE); ctx.set_source_rgb(0, 0, 0); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
            frame(ctx, f / FPS); surf.flush(); p.stdin.write(surf.get_data())
        p.stdin.close(); p.wait()

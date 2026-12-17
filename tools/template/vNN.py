import os, sys, math
os.environ['SEGS'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'segs.json')
N = int(os.environ.get('NUM', '13'))  # video number
os.environ['END'] = os.environ.get('END','80')
sys.path.insert(0, '/home/claude/v1'); sys.path.insert(0, '/home/claude/reel'); sys.path.insert(0, '/home/claude/v3')
import cairo
import v1
from v1 import (W, H, MX, GOLD, GOLD_STOPS, CREAM, GREY, ease, ease_io, clamp, text, rise, draw_paths,
                arc_pts, rect, line, arch, check)
segs = v1.segs; SPANS = v1.SPANS
RED = (0.85, 0.3, 0.25); GREEN = (0.45, 0.75, 0.5)

def header(ctx, idx):
    ctx.set_source_rgba(*GOLD, 0.35); ctx.set_line_width(1.5); ctx.rectangle(40, 40, W - 80, H - 80); ctx.stroke()
    text(ctx, 'ARCHSTUDIO.UZ', MX, 130, 26, 'SemiBold', tracking=6, gold=True)
    text(ctx, f"UY QURISHDAN OLDIN · {N}/30", W - MX, 130, 24, 'Light', GREY, tracking=3, anchor='r')
    if 1 <= idx <= 4:
        for i in range(4):
            ctx.set_source_rgba(*GOLD, 0.9 if i <= idx - 1 else 0.2); ctx.rectangle(MX + i * 54, 190, 40, 4); ctx.fill()
v1.header = header

def lt(i, sc): return segs[i][0] - SPANS[sc][0]

def gold_rect(ctx, x, y, w, h, a=0.95):
    g = cairo.LinearGradient(x, y, x + w, y + h)
    for pp, c in GOLD_STOPS: g.add_color_stop_rgba(pp, *c, a)
    ctx.set_source(g); ctx.rectangle(x, y, w, h); ctx.fill()

def example(n, t1, t2, art):
    def scene(ctx, t, D, T):
        p = ease(t / 0.5)
        text(ctx, n, W - MX + 6, 215 + (1 - p) * 40, 230, 'Thin', alpha=p * 0.9, gold=True, anchor='r')
        rise(ctx, 'FOYDA', MX, 250, 28, t, 0.05, 'SemiBold', color=GREY, tracking=10)
        rise(ctx, t1, MX, 295, 66, t, 0.15, 'ExtraBold')
        rise(ctx, t2, MX, 372, 66, t, 0.28, 'ExtraBold', gold=True)
        art(ctx, t, D)
    return scene



def section(label, n, t1, t2, art):
    def scene(ctx, t, D, T):
        p = ease(t / 0.5)
        if n:
            text(ctx, n, W - MX + 6, 215 + (1 - p) * 40, 230, 'Thin', alpha=p * 0.9, gold=True, anchor='r')
        rise(ctx, label, MX, 250, 28, t, 0.05, 'SemiBold', color=GREY, tracking=10)
        rise(ctx, t1, MX, 295, 66, t, 0.15, 'ExtraBold')
        rise(ctx, t2, MX, 372, 66, t, 0.28, 'ExtraBold', gold=True)
        art(ctx, t, D)
    return scene

def person(ctx, x, y, s, a, col=CREAM):
    ctx.set_source_rgba(*col, a); ctx.arc(x, y - 60 * s, 22 * s, 0, 2*math.pi); ctx.fill()
    ctx.arc(x, y + 10 * s, 45 * s, math.pi, 2 * math.pi); ctx.fill()

LOGO_PNG = os.environ.get('LOGO_PNG', '/home/claude/archstudio-videos/tools/assets/logo_icon.png')
_LOGO = cairo.ImageSurface.create_from_png(LOGO_PNG) if os.path.exists(LOGO_PNG) else None

def logo(ctx, cx, top, sc, p):
    """New Archstudio.uz logo (gold square + arch + A). p: 0..1 reveal (wipe up + fade)."""
    if p <= 0: return
    if _LOGO is None:
        draw_paths(ctx, [rect(cx - 100*sc, top, 200*sc, 236*sc), arch(cx - 55*sc, top + 236*sc, 110*sc, 170*sc),
                         line((cx - 100*sc, top + 236*sc), (cx + 100*sc, top + 236*sc))], p, 4); return
    w = 230 * sc; s = w / _LOGO.get_width(); h = _LOGO.get_height() * s
    ctx.save(); ctx.rectangle(cx - w / 2 - 4, top + h * (1 - p) - 4, w + 8, h * p + 8); ctx.clip()
    ctx.translate(cx - w / 2, top); ctx.scale(s, s)
    ctx.set_source_surface(_LOGO, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BEST)
    ctx.paint_with_alpha(min(1.0, p * 1.4)); ctx.restore()


BLUE = (0.45, 0.65, 0.85)
DARK = (0.06, 0.05, 0.04)

def plot_outline(ctx, x, y, w, h, p):
    ctx.set_dash([14, 10]); draw_paths(ctx, [rect(x, y, w, h)], p, 3); ctx.set_dash([])

def compass(ctx, cx, cy, r, a):
    ctx.set_source_rgba(*GOLD, 0.8 * a); ctx.set_line_width(2); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.stroke()
    ctx.move_to(cx, cy - r + 8); ctx.line_to(cx - 12, cy); ctx.line_to(cx + 12, cy); ctx.close_path(); ctx.fill()
    text(ctx, 'N', cx, cy - r - 44, 30, 'Bold', alpha=a, gold=True, anchor='c')


SOIL = [((0.45, 0.36, 0.25), 'tuproq'), ((0.62, 0.52, 0.34), 'qumloq'), ((0.5, 0.38, 0.3), 'loy'), ((0.4, 0.4, 0.42), 'mustahkam qatlam')]

def soil(ctx, x, y, w, hs, a, labels=True):
    yy = y
    for (c, lab), h in zip(SOIL, hs):
        ctx.set_source_rgba(*c, 0.85 * a); ctx.rectangle(x, yy, w, h); ctx.fill()
        if labels: text(ctx, lab, x + 20, yy + h / 2 - 16, 26, 'SemiBold', CREAM, alpha=a)
        yy += h
    return yy

def house(ctx, cx, base, w, h, p):
    draw_paths(ctx, [rect(cx - w/2, base - h, w, h), [(cx - w/2 - 15, base - h), (cx, base - h - 0.45*w), (cx + w/2 + 15, base - h)]], p, 3)



def room(ctx, x, y, w, h, lab, a, col=None, fill=0.0):
    if fill > 0:
        ctx.set_source_rgba(*(col or GOLD), fill * a); ctx.rectangle(x, y, w, h); ctx.fill()
    ctx.set_source_rgba(*GOLD, a); ctx.set_line_width(3); ctx.rectangle(x, y, w, h); ctx.stroke()
    if lab: text(ctx, lab, x + w / 2, y + h / 2 - 16, 26, 'SemiBold', CREAM, alpha=a, anchor='c')

def plan(ctx, a, hl=None, hla=0.0):
    # base floor plan, origin top-left 150,560, size 780x560
    R = {
        'mehmon': (150, 960, 300, 160, 'Mehmonxona'),
        'kirish': (450, 1040, 180, 80, 'Kirish'),
        'oshxona': (630, 960, 300, 160, 'Oshxona'),
        'yotoq1': (150, 560, 260, 200, 'Yotoqxona'),
        'yotoq2': (410, 560, 260, 200, 'Yotoqxona'),
        'hammom': (670, 560, 260, 200, 'Hammom'),
        'zal': (150, 760, 780, 200, 'Oilaviy zal'),
    }
    for k, (x, y, w, h, lab) in R.items():
        f = 0.0; col = None
        if hl and k in hl:
            f = 0.22 * hla; col = hl[k]
        room(ctx, x, y, w, h, lab, a, col, f)
    return R


def wall_house(ctx, cx, base, w, h, a, shake=0.0):
    ctx.save(); ctx.translate(shake, 0)
    draw_paths(ctx, [rect(cx - w/2, base - h, w, h), [(cx - w/2 - 20, base - h), (cx, base - h - 0.42*w), (cx + w/2 + 20, base - h)]], a, 4)
    # windows
    for x in (cx - w/4, cx + w/4):
        ctx.set_source_rgba(*GOLD, 0.5 * a); ctx.set_line_width(2); ctx.rectangle(x - 45, base - h + 70, 90, 110); ctx.stroke()
    ctx.restore()

def waves(ctx, cx, y, t, a, n=4):
    for k in range(n):
        r = ((t * 120 + k * 70) % 280)
        al = a * (1 - r / 280)
        ctx.set_source_rgba(*RED, 0.7 * al); ctx.set_line_width(4)
        ctx.arc(cx, y, 40 + r, math.pi * 1.15, math.pi * 1.85); ctx.stroke()

def walls_box(ctx, a, x=220, y=700, w=640, h=380):
    ctx.set_source_rgba(*CREAM, 0.06 * a); ctx.rectangle(x, y, w, h); ctx.fill()
    ctx.set_source_rgba(*CREAM, 0.7 * a); ctx.set_line_width(3); ctx.rectangle(x, y, w, h); ctx.stroke()
    # brick lines
    ctx.set_source_rgba(*CREAM, 0.15 * a); ctx.set_line_width(1.5)
    for k in range(1, 10):
        yy = y + k * h / 10; ctx.move_to(x, yy); ctx.line_to(x + w, yy)
    ctx.stroke()



sys.path.insert(0, '/home/claude/engine')
from hero import hero

def HR(ctx, t, pose, x=935, y=1265, s=0.42, delay=0.2):
    a = ease((t - delay) / 0.5)
    if a <= 0: return
    ctx.save(); ctx.push_group()
    hero(ctx, x, y + (1 - a) * 260, s, pose, t)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

BRICK = (0.72, 0.42, 0.3); GAZ = (0.86, 0.86, 0.84); PENO = (0.62, 0.62, 0.64)

def wall(ctx, x, y, w, h, kind, a):
    if kind == 'brick':
        bw, bh = 64, 30
    elif kind == 'gaz':
        bw, bh = 150, 75
    else:
        bw, bh = 120, 60
    col = {'brick': BRICK, 'gaz': GAZ, 'peno': PENO}[kind]
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    r = 0; yy = y
    while yy < y + h:
        off = 0 if r % 2 == 0 else -bw / 2
        xx = x + off
        while xx < x + w:
            ctx.set_source_rgba(*col, 0.95 * a); ctx.rectangle(xx + 2, yy + 2, bw - 4, bh - 4); ctx.fill()
            if kind == 'peno':
                ctx.set_source_rgba(0.45, 0.45, 0.47, 0.6 * a)
                for k in range(4): ctx.arc(xx + 15 + (k * 37) % (bw - 20), yy + 12 + (k * 23) % (bh - 20), 3, 0, 2 * math.pi); ctx.fill()
            xx += bw
        yy += bh; r += 1
    ctx.restore()

def bars(ctx, x, y, items, t, st):
    for k, (lab, v, col) in enumerate(items):
        a = ease((t - st - k * 0.35) / 0.4)
        yy = y + k * 95
        text(ctx, lab, x, yy, 32, 'SemiBold', CREAM, alpha=a)
        ctx.set_source_rgba(*GREY, 0.25 * a); ctx.rectangle(x, yy + 48, 560, 18); ctx.fill()
        ctx.set_source_rgba(*col, a); ctx.rectangle(x, yy + 48, 560 * v * a, 18); ctx.fill()

GOOD = (0.45, 0.75, 0.5)

def sc_hook(ctx, t, D, T):
    p = ease(t / 0.5)
    ctx.set_source_rgba(*GOLD, 0.15 * p); ctx.rectangle(MX - 16, 250, 380, 56); ctx.fill()
    text(ctx, f'SERIYA · {N}-QISM', MX, 260, 30, 'Bold', alpha=p, tracking=6, gold=True)
    a = ease((t - 0.3) / 0.6); b = ease((t - 0.9) / 0.6)
    wall(ctx, 560, 400, 200, 260, 'brick', a); wall(ctx, 790, 400, 200, 260, 'gaz', b)
    text(ctx, "G'isht", 660, 680, 32, 'Bold', CREAM, alpha=a, anchor='c')
    text(ctx, 'Gazoblok', 890, 680, 32, 'Bold', CREAM, alpha=b, anchor='c')
    q = ease((t - lt(1, 0)) / 0.5)
    text(ctx, '?', 775, 470, 110, 'Black', alpha=q, gold=True, anchor='c')
    hero(ctx, 260, 700 + (1 - ease(t / 0.7)) * 500, 0.78, 'point' if t > 1.2 else 'wave', t)
    s3 = lt(2, 0)
    rise(ctx, "G'isht, gazoblok", MX, 800, 70, t, s3, 'ExtraBold')
    rise(ctx, 'yoki penoblok?', MX, 885, 70, t, s3 + 0.15, 'ExtraBold', gold=True)
    rise(ctx, 'qaysi biri arzonga tushadi', MX, 990, 44, t, s3 + 0.5, 'Medium', color=GREY)

def art_gisht(ctx, t, D):
    sc = 1
    wall(ctx, 200, 520, 680, 230, 'brick', ease(t / 0.6))
    bars(ctx, 200, 790, [('Mustahkamlik', 0.9, GOOD), ('Issiq saqlash', 0.35, RED), ("Og'irlik", 0.9, RED)], t, lt(4, sc))
    HR(ctx, t, 'thumb' if t < lt(5, sc) else 'shock')

def art_gaz(ctx, t, D):
    sc = 2
    wall(ctx, 200, 520, 680, 230, 'gaz', ease(t / 0.6))
    bars(ctx, 200, 790, [('Yengillik', 0.85, GOOD), ('Issiq saqlash', 0.8, GOOD), ('Namlikdan himoya', 0.4, RED)], t, lt(7, sc))
    HR(ctx, t, 'thumb' if t < lt(8, sc) else 'point')

def art_peno(ctx, t, D):
    sc = 3
    wall(ctx, 200, 520, 680, 230, 'peno', ease(t / 0.6))
    a = ease((t - lt(10, sc)) / 0.5)
    text(ctx, 'Narx: arzonroq', 200, 800, 40, 'Bold', GOOD, alpha=ease((t - 0.8) / 0.5))
    text(ctx, 'Sifat: har xil', 200, 880, 40, 'Bold', RED, alpha=a)
    for k in range(3):
        b = ease((t - lt(10, sc) - 0.4 - k * 0.3) / 0.3)
        x = 220 + k * 220
        q = [0.9, 0.45, 0.2][k]
        ctx.set_source_rgba(*PENO, b); ctx.rectangle(x, 980, 180, 90); ctx.fill()
        text(ctx, ['A', 'B', 'C'][k], x + 90, 995, 40, 'Black', (0.2, 0.2, 0.2), alpha=b, anchor='c')
        ctx.set_source_rgba(*(GOOD if q > 0.6 else RED), b); ctx.rectangle(x, 1080, 180 * q, 12); ctx.fill()
    HR(ctx, t, 'idle' if t < lt(10, sc) else 'shock')

def art_seysmik(ctx, t, D):
    sc = 4
    q = ease(t / 0.6)
    wall(ctx, 240, 600, 600, 330, 'gaz', q)
    b = ease_io((t - 0.6) / 0.8)
    gold_rect(ctx, 240, 560, 600 * b, 44, 0.95)
    text(ctx, 'kamar', 540, 500, 32, 'Bold', alpha=b, gold=True, anchor='c')
    c = ease((t - lt(12, sc)) / 0.6)
    for x in (260, 820):
        ctx.set_source_rgba(*GOLD, c); ctx.set_line_width(6); ctx.move_to(x, 604); ctx.line_to(x, 930); ctx.stroke()
    text(ctx, 'qalinlik + kamar + armatura', 540, 980, 36, 'Bold', CREAM, alpha=c, anchor='c')
    text(ctx, '= konstruktor hisobi', 540, 1040, 40, 'Bold', alpha=c, gold=True, anchor='c')
    HR(ctx, t, 'blueprint')

def sc_sum(ctx, t, D, T):
    rise(ctx, 'XULOSA', 540, 300, 32, t, 0.0, 'Bold', gold=True, tracking=8, anchor='c')
    a = ease((t - 0.8) / 0.5); b = ease((t - 2.2) / 0.5)
    text(ctx, 'arzon material', 540, 420, 56, 'Bold', GREY, alpha=a, anchor='c')
    if a > 0:
        ctx.set_source_rgba(*RED, a); ctx.set_line_width(5); ctx.move_to(340, 455); ctx.line_to(340 + 400 * a, 455); ctx.stroke()
    text(ctx, 'uyingizga MOS', 540, 540, 78, 'Black', alpha=b, gold=True, anchor='c')
    text(ctx, 'material tejaydi', 540, 640, 60, 'Black', alpha=b, anchor='c')
    hero(ctx, 540, 1250 + (1 - ease((t - 0.2) / 0.7)) * 400, 0.85, 'thumb' if t > 2.2 else 'idle', t)

def sc_cta(ctx, t, D, T):
    cx = W / 2
    logo(ctx, cx, 250, 1.0, ease_io(t / 1.4))
    q = ease((t - 0.4) / 0.6)
    text(ctx, 'ARCHSTUDIO.UZ', cx, 540 + (1 - q) * 30, 80, 'ExtraBold', alpha=q, gold=True, anchor='c', tracking=2)
    rise(ctx, 'UY QURISHDAN OLDIN', cx, 660, 30, t, 0.6, 'SemiBold', color=GREY, anchor='c', tracking=8)
    for i in range(30):
        ctx.set_source_rgba(*GOLD, (0.95 if i < N else 0.22) * q); ctx.rectangle(150 + i * 26.5, 740, 18, 18); ctx.fill()
    text(ctx, f'{N} / 30', cx, 785, 34, 'Medium', CREAM, alpha=q, anchor='c')
    r = ease((t - lt(15, 6)) / 0.5)
    text(ctx, 'Qaysi material? Izohda yozing', cx, 870, 42, 'Bold', alpha=r, anchor='c')
    r1 = ease((t - lt(16, 6)) / 0.5)
    text(ctx, 'Telegram: @Archstudiouz', cx, 945, 42, 'Bold', alpha=r1, gold=True, anchor='c')
    r2 = ease((t - lt(17, 6)) / 0.6)
    pw, ph = 560, 110; px, py = cx - pw / 2 + 120, 1040
    ctx.save(); ctx.new_path(); rr = ph / 2
    ctx.arc(px + rr, py + rr, rr, math.pi / 2, 1.5 * math.pi); ctx.arc(px + pw - rr, py + rr, rr, -math.pi / 2, math.pi / 2); ctx.close_path()
    g = cairo.LinearGradient(px, py, px + pw, py + ph)
    for pp, c in GOLD_STOPS: g.add_color_stop_rgba(pp, *c, r2)
    ctx.set_source(g); ctx.fill(); ctx.restore()
    text(ctx, "OBUNA BO'LING", px + pw / 2, py + 30, 46, 'Bold', DARK, alpha=r2, anchor='c', tracking=4)
    hero(ctx, 190, 1250, 0.5, 'wave', t)

v1.SCENES = [
    sc_hook,
    section('MATERIAL', '01', "G'isht", '', art_gisht),
    section('MATERIAL', '02', 'Gazoblok', '', art_gaz),
    section('MATERIAL', '03', 'Penoblok', '', art_peno),
    section('ENG MUHIMI', '', 'Seysmik', 'hisob', art_seysmik),
    sc_sum, sc_cta,
]

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        os.makedirs('out', exist_ok=True)
        for i, (a, b) in enumerate(SPANS):
            for k, fr in enumerate((0.4, 0.95)):
                v1.frame(i, a + (b - a) * fr).write_to_png(f'out/st_{i}_{k}.png')
    else:
        for i in map(int, sys.argv[2:]): v1.render(i)

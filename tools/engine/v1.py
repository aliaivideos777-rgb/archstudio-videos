import sys, os, math, json, subprocess
sys.path.insert(0, '/home/claude/reel')
import numpy as np, cairo
from PIL import ImageFont
from make import (W, H, FPS, FONT, BG, GOLD, GOLD_STOPS, CREAM, GREY, MX, clamp, ease, ease_io,
                  text, rise, text_surface, gold_source, draw_paths, arc_pts, rect, line, arch, grain)

segs = json.load(open(os.environ.get('SEGS','segs.json')))
END = float(os.environ.get('END','171.5'))
# scene spans from sentence scene ids
bounds = {}
for s, e, sc, t in segs:
    a, b = bounds.get(sc, (s, e)); bounds[sc] = (min(a, s), max(b, e))
SC = sorted(bounds)
starts = [bounds[k][0] for k in SC]
SPANS = [(starts[i], starts[i + 1] if i + 1 < len(SC) else END) for i in range(len(SC))]
SPANS[0] = (0.0, SPANS[0][1])

# ---------- subtitles: wrap sentences into chunks of <= 2 lines ----------
SUBF = ImageFont.truetype(FONT, 46); SUBF.set_variation_by_name('SemiBold')
def wrap(s, width=900):
    words, lines, cur = s.split(), [], ''
    for w in words:
        nx = (cur + ' ' + w).strip()
        if SUBF.getlength(nx) <= width: cur = nx
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
CHUNKS = []
for s, e, sc, t in segs:
    lines = wrap(t)
    groups = [lines[i:i + 2] for i in range(0, len(lines), 2)]
    tot = sum(len(' '.join(g)) for g in groups); c = s
    for g in groups:
        d = (e - s) * len(' '.join(g)) / tot
        CHUNKS.append((c, c + d, g)); c += d

def subtitles(ctx, T):
    for a, b, g in CHUNKS:
        if a <= T < b + (0.25 if b < END - 1 else 0):
            p = ease((T - a) / 0.18)
            lh = 62; h = lh * len(g) + 36; y0 = 1360
            wmax = max(SUBF.getlength(l) for l in g) + 64
            x0 = W / 2 - wmax / 2
            ctx.save(); ctx.new_path(); r = 22
            ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); ctx.arc(x0 + wmax - r, y0 + r, r, 1.5 * math.pi, 2 * math.pi)
            ctx.arc(x0 + wmax - r, y0 + h - r, r, 0, 0.5 * math.pi); ctx.arc(x0 + r, y0 + h - r, r, 0.5 * math.pi, math.pi); ctx.close_path()
            ctx.set_source_rgba(0, 0, 0, 0.55 * p); ctx.fill(); ctx.restore()
            for i, l in enumerate(g):
                text(ctx, l, W / 2, y0 + 18 + i * lh + (1 - p) * 10, 46, 'SemiBold', CREAM, alpha=p, anchor='c')
            break

def header(ctx, idx):
    ctx.set_source_rgba(*GOLD, 0.35); ctx.set_line_width(1.5); ctx.rectangle(40, 40, W - 80, H - 80); ctx.stroke()
    text(ctx, 'ARCHSTUDIO.UZ', MX, 130, 26, 'SemiBold', tracking=6, gold=True)
    text(ctx, "UY QURISHDAN OLDIN · 1/30", W - MX, 130, 24, 'Light', GREY, tracking=3, anchor='r')
    if 2 <= idx <= 6:
        for i in range(5):
            ctx.set_source_rgba(*GOLD, 0.9 if i <= idx - 2 else 0.2)
            ctx.rectangle(MX + i * 54, 190, 40, 4); ctx.fill()

def adv_title(ctx, t, n, l1, l2):
    p = ease(t / 0.6)
    text(ctx, n, W - MX + 6, 225 + (1 - p) * 40, 230, 'Thin', alpha=p * 0.9, gold=True, anchor='r')
    rise(ctx, 'AFZALLIK', MX, 250, 28, t, 0.05, 'SemiBold', color=GREY, tracking=10)
    rise(ctx, l1, MX, 295, 70, t, 0.15, 'ExtraBold')
    rise(ctx, l2, MX, 375, 70, t, 0.28, 'ExtraBold', gold=True)

def check(ctx, x, y, s, p, width=5):
    draw_paths(ctx, [[(x, y), (x + s * 0.35, y + s * 0.35), (x + s, y - s * 0.45)]], p, width)

def stroke_gold(ctx, w=3, a=1.0):
    ctx.save(); gold_source(ctx); ctx.set_line_width(w); ctx.push_group(); ctx.stroke(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

# ---------------- scenes (t = local time, D = duration, T = global) ----------------
def sc_hook(ctx, t, D, T):
    p = ease(t / 0.5)
    ctx.set_source_rgba(*GOLD, 0.15 * p); ctx.rectangle(MX - 16, 250, 330, 56); ctx.fill()
    text(ctx, 'SERIYA · 1-QISM', MX, 260, 30, 'Bold', alpha=p, tracking=6, gold=True)
    rise(ctx, "Birinchi g'isht emas —", MX, 340, 64, t, 0.2, 'ExtraBold')
    rise(ctx, 'birinchi chizgi', MX, 420, 82, t, 0.4, 'Black', gold=True)
    rise(ctx, "Loyiha bilan qurishning 5 afzalligi", MX, 530, 36, t, 4.0, 'Medium', color=GREY)
    base = 1250; q = ease_io((t - 0.3) / 6.5)
    paths = [line((150, base), (930, base)), rect(260, base - 380, 560, 380),
             [(220, base - 380), (540, base - 640), (860, base - 380)],
             rect(480, base - 220, 120, 220), rect(310, base - 300, 120, 110), rect(650, base - 300, 120, 110),
             line((370, base - 300), (370, base - 190)), line((710, base - 300), (710, base - 190))]
    # dimension line
    paths += [line((260, base + 50), (820, base + 50)), line((260, base + 35), (260, base + 65)), line((820, base + 35), (820, base + 65))]
    draw_paths(ctx, paths, q, 3)
    if q < 1 and q > 0:  # pencil tip glow
        pass
    if t > 6.5:
        text(ctx, '12 000', 540, base + 60, 24, 'Medium', GREY, alpha=ease((t - 6.5) / 0.5), anchor='c')

def sc_intro(ctx, t, D, T):
    s7 = segs[7][0] - SPANS[1][0]  # "Zamonaviy uy avval kompyuterda..."
    # part A: speech bubble crossed
    a = ease(t / 0.6) * (1 - ease((t - s7 + 0.4) / 0.5))
    if a > 0:
        rise(ctx, "“Usta bilan", MX, 300, 72, t, 0.1, 'ExtraBold', alpha=a)
        rise(ctx, "gaplashsak", MX, 385, 72, t, 0.2, 'ExtraBold', alpha=a)
        rise(ctx, "yetadi”", MX, 470, 72, t, 0.3, 'ExtraBold', alpha=a, gold=True)
        # bubble
        ctx.save(); ctx.new_path()
        bx, by, bw, bh = 200, 680, 680, 380
        ctx.arc(bx + 60, by + 60, 60, math.pi, 1.5 * math.pi); ctx.arc(bx + bw - 60, by + 60, 60, 1.5 * math.pi, 0)
        ctx.arc(bx + bw - 60, by + bh - 60, 60, 0, 0.5 * math.pi); ctx.line_to(bx + 260, by + bh)
        ctx.line_to(bx + 160, by + bh + 90); ctx.line_to(bx + 180, by + bh)
        ctx.arc(bx + 60, by + bh - 60, 60, 0.5 * math.pi, math.pi); ctx.close_path()
        ctx.restore()
        ctx.save(); ctx.set_source_rgba(*GOLD, 0.8 * a); ctx.set_line_width(3); ctx.stroke(); ctx.restore()
        for i, s in enumerate(["Usta", "Qo'shnining uyi", "\"Xuddi shunday qiling\""]):
            text(ctx, s, 540, 740 + i * 95, 44, 'Medium', CREAM, alpha=a * ease((t - 1 - i * 1.2) / 0.5), anchor='c')
        # cross out
        x = ease((t - 6.5) / 0.6)
        if x > 0:
            ctx.set_source_rgba(0.85, 0.25, 0.2, a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(220, 1050); ctx.line_to(220 + 640 * x, 1050 - 340 * x); ctx.stroke()
    # part B: monitor with wireframe -> real
    b = ease((t - s7) / 0.6)
    if b > 0:
        tb = t - s7
        rise(ctx, 'Avval', MX, 300, 72, tb, 0.0, 'ExtraBold')
        rise(ctx, 'kompyuterda,', MX, 385, 72, tb, 0.15, 'ExtraBold', gold=True)
        rise(ctx, 'keyin hayotda', MX, 470, 72, tb, 0.3, 'ExtraBold')
        mx, my, mw, mh = 170, 680, 740, 460
        draw_paths(ctx, [rect(mx, my, mw, mh), [(mx + mw / 2 - 80, my + mh), (mx + mw / 2 - 110, my + mh + 90), (mx + mw / 2 + 110, my + mh + 90), (mx + mw / 2 + 80, my + mh)]], ease_io(tb / 1.0), 3)
        draw_paths(ctx, house3d(tb * 0.5, 540, 950, 120), ease_io((tb - 0.6) / 2.0), 2.5)

def house3d(ang, cx, cy, s):
    Wd, Dd, Hh, R = 2.0, 1.4, 1.0, 1.7
    x0, x1, z0, z1 = -Wd/2, Wd/2, -Dd/2, Dd/2
    F = [  # faces as 3D polygons
        [(x0,0,z1),(x1,0,z1),(x1,Hh,z1),(x0,Hh,z1)],            # front
        [(x1,0,z0),(x0,0,z0),(x0,Hh,z0),(x1,Hh,z0)],            # back
        [(x0,0,z0),(x0,0,z1),(x0,Hh,z1),(x0,R,0),(x0,Hh,z0)],   # left gable
        [(x1,0,z1),(x1,0,z0),(x1,Hh,z0),(x1,R,0),(x1,Hh,z1)],   # right gable
        [(x0,Hh,z1),(x1,Hh,z1),(x1,R,0),(x0,R,0)],              # roof front
        [(x1,Hh,z0),(x0,Hh,z0),(x0,R,0),(x1,R,0)],              # roof back
    ]
    extra = [[(-0.15,0,z1),(-0.15,0.6,z1),(0.15,0.6,z1),(0.15,0,z1)],
             [(-0.75,0.4,z1),(-0.75,0.75,z1),(-0.4,0.75,z1),(-0.4,0.4,z1),(-0.75,0.4,z1)],
             [(0.4,0.4,z1),(0.4,0.75,z1),(0.75,0.75,z1),(0.75,0.4,z1),(0.4,0.4,z1)]]
    ca, sa = math.cos(ang), math.sin(ang); tilt = 0.42; ct, st = math.cos(tilt), math.sin(tilt)
    def V(v):
        x, y, z = v; y -= 0.7
        x, z = x * ca + z * sa, -x * sa + z * ca
        return (x, y * ct - z * st, y * st + z * ct)
    def P(w):
        f = 6 / (6 - w[2]); return (cx + w[0] * s * f, cy - w[1] * s * f)
    def visible(poly):
        w = [V(p) for p in poly]
        c = [sum(q[i] for q in w) / len(w) for i in range(3)]
        u = [w[1][i] - w[0][i] for i in range(3)]; v = [w[2][i] - w[0][i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        cam = (-c[0], -c[1], 6 - c[2])
        return n[0]*cam[0] + n[1]*cam[1] + n[2]*cam[2] > 0
    paths = []
    for i, poly in enumerate(F):
        if visible(poly):
            paths.append([P(V(p)) for p in poly] + [P(V(poly[0]))])
            if i == 0: paths += [[P(V(p)) for p in q] for q in extra]
    paths.append([P(V((x0,0,z0))), P(V((x1,0,z0)))])
    return paths

def sc_adv1(ctx, t, D, T):
    adv_title(ctx, t, '01', "Uyni qurishdan", "oldin ko'rasiz")
    ang = -0.6 + 1.0 * ease_io(t / D)
    draw_paths(ctx, house3d(ang, 540, 1010, 200), ease_io((t - 0.4) / 2.5), 3)
    # ground ellipse
    ctx.save(); ctx.translate(540, 1150); ctx.scale(1, 0.25); ctx.arc(0, 0, 380, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*GOLD, 0.25 * ease(t / 2)); ctx.set_line_width(2); ctx.stroke()
    # sun moving across an arc (morning -> evening)
    u = clamp((t - 1.5) / max(1, D - 3))
    ang_s = math.pi * (1.1 + 0.8 * u)
    sx, sy = 540 + 420 * math.cos(ang_s), 900 + 330 * math.sin(ang_s)
    a = ease((t - 1.2) / 0.6)
    ctx.set_source_rgba(*GOLD, a); ctx.arc(sx, sy, 26, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(3)
    for k in range(8):
        q = k * math.pi / 4 + t * 0.5
        ctx.move_to(sx + 38 * math.cos(q), sy + 38 * math.sin(q)); ctx.line_to(sx + 54 * math.cos(q), sy + 54 * math.sin(q))
    ctx.stroke()
    ctx.set_source_rgba(*GOLD, 0.18 * a); ctx.set_dash([6, 10])
    ctx.arc(540, 900, 420, math.pi * 1.1, math.pi * 1.9); ctx.stroke(); ctx.set_dash([])
    labs = [('ERTALAB', 150), ('KECHQURUN', 930)]
    text(ctx, labs[0][0], 150, 890, 22, 'SemiBold', GREY, alpha=a, anchor='c', tracking=3)
    text(ctx, labs[1][0], 930, 890, 22, 'SemiBold', GREY, alpha=a, anchor='c', tracking=3)
    # "3D" badge
    text(ctx, '3D', 540, 1215, 30, 'Bold', alpha=ease((t - 2.5) / 0.5), gold=True, anchor='c', tracking=8)

def sc_adv2(ctx, t, D, T):
    adv_title(ctx, t, '02', 'Byudjet', 'aniq bo\'ladi')
    text(ctx, 'SMETA', MX + 40, 560, 28, 'Bold', alpha=ease((t - 0.5) / 0.5), gold=True, tracking=8)
    draw_paths(ctx, [rect(MX + 10, 540, W - 2 * MX - 20, 330)], ease_io((t - 0.3) / 1.2), 2.5)
    rows = ["G'isht", 'Beton', 'Armatura']
    st0 = segs[14][0] - SPANS[3][0]
    for i, r in enumerate(rows):
        q = ease((t - st0 - i * 0.7) / 0.5)
        y = 625 + i * 75
        text(ctx, r, MX + 40, y, 40, 'Medium', CREAM, alpha=q)
        ctx.set_source_rgba(*GOLD, 0.4 * q); ctx.set_dash([3, 9]); ctx.set_line_width(2)
        ctx.move_to(MX + 280, y + 32); ctx.line_to(MX + 280 + 420 * q, y + 32); ctx.stroke(); ctx.set_dash([])
        check(ctx, W - MX - 110, y + 26, 40, ease((t - st0 - i * 0.7 - 0.3) / 0.4), 5)
    # stage bars: poydevor, devorlar, tom
    st1 = segs[15][0] - SPANS[3][0]
    bars = [('Poydevor', 0.55), ('Devorlar', 0.85), ('Tom', 0.45)]
    for i, (lab, v) in enumerate(bars):
        q = ease_io((t - st1 - 0.8 - i * 0.9) / 0.9)
        x = 220 + i * 240; base = 1260; hgt = 300 * v * q
        g = cairo.LinearGradient(0, base - 300, 0, base)
        for pp, c in GOLD_STOPS: g.add_color_stop_rgba(pp, *c, 0.9)
        ctx.set_source(g); ctx.rectangle(x - 60, base - hgt, 120, hgt); ctx.fill()
        text(ctx, lab, x, base + 14, 28, 'SemiBold', GREY, alpha=ease((t - st1 - i * 0.9) / 0.5), anchor='c')
    ctx.set_source_rgba(*GOLD, 0.5 * ease((t - st1) / 0.5)); ctx.set_line_width(2)
    ctx.move_to(100, 1260); ctx.line_to(W - 100, 1260); ctx.stroke()

def sc_adv3(ctx, t, D, T):
    adv_title(ctx, t, '03', 'Xavfsizlik', 'kafolati')
    base = 1160; x0, x1 = 250, 830
    paths = [rect(x0 - 40, base, x1 - x0 + 80, 70),  # foundation
             rect(x0, base - 420, x1 - x0, 420),
             [(x0 - 50, base - 420), (540, base - 620), (x1 + 50, base - 420)]]
    for k in range(5):
        paths.append(line((x0 + 60 + k * 115, base - 420), (x0 + 60 + k * 115, base)))
    draw_paths(ctx, paths, ease_io((t - 0.3) / 2.0), 2.5, 0.85)
    # antiseismic belts glow
    st = segs[18][0] - SPANS[4][0]
    for k, y in enumerate([base - 420, base - 210, base]):
        q = ease((t - st - 1.5 - k * 0.6) / 0.6)
        if q > 0:
            pulse = 0.75 + 0.25 * math.sin(t * 3 + k)
            g = cairo.LinearGradient(x0, 0, x1, 0)
            for pp, c in GOLD_STOPS: g.add_color_stop_rgba(pp, *c, q * pulse)
            ctx.set_source(g); ctx.rectangle(x0 - 10, y - 12, (x1 - x0 + 20) * q, 24); ctx.fill()
    text(ctx, 'ANTISEYSMIK KAMAR', 540, 492, 26, 'Bold', alpha=ease((t - st - 2.5) / 0.5), gold=True, anchor='c', tracking=5)
    # ground waves
    st2 = segs[19][0] - SPANS[4][0]
    q = ease((t - st2) / 0.8)
    ctx.set_line_width(3)
    for r in range(3):
        ctx.set_source_rgba(*GOLD, q * (0.6 - r * 0.15))
        for i in range(81):
            x = 80 + i * 11.5
            y = base + 120 + r * 34 + 10 * math.sin(i * 0.35 - t * 5 + r) * q
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        ctx.stroke()

def sc_adv4(ctx, t, D, T):
    adv_title(ctx, t, '04', 'Oilangizga', 'mos qulaylik')
    ox, oy, w, h = 140, 600, 800, 620
    walls = [rect(ox, oy, w, h), line((ox + 440, oy), (ox + 440, oy + h)), line((ox, oy + 330), (ox + 440, oy + 330)),
             line((ox + 440, oy + 300), (ox + w, oy + 300)), line((ox + 620, oy + 300), (ox + 620, oy + h))]
    draw_paths(ctx, walls, ease_io((t - 0.3) / 2.0), 6)
    # door arcs
    draw_paths(ctx, [arc_pts(ox + 440, oy + 420, 70, math.pi / 2, math.pi, 12), arc_pts(ox + 200, oy + 330, 70, 0, math.pi / 2, 12)], ease((t - 2) / 0.8), 2, 0.6)
    st = segs[22][0] - SPANS[5][0]
    zones = [(ox, oy, 440, 330, 'MEHMONXONA', 0), (ox + 440, oy, 360, 300, 'OSHXONA', 0.8), (ox, oy + 330, 440, h - 330, 'YOTOQXONA', 2.2),
             (ox + 440, oy + 300, 180, h - 300, 'YOTOQ', 2.6), (ox + 620, oy + 300, 180, h - 300, 'HAMMOM', 3.0)]
    for (x, y, ww, hh, lab, dl) in zones:
        q = ease((t - st - dl) / 0.6)
        ctx.set_source_rgba(*GOLD, 0.10 * q); ctx.rectangle(x + 6, y + 6, ww - 12, hh - 12); ctx.fill()
        text(ctx, lab, x + ww / 2, y + hh / 2 - 14, 26 if ww > 200 else 22, 'SemiBold', CREAM, alpha=q, anchor='c', tracking=3)
    # hovli outside
    q = ease((t - st - 1.4) / 0.6)
    text(ctx, 'HOVLI  →', ox + w - 10, oy - 50, 24, 'SemiBold', GREY, alpha=q, anchor='r', tracking=4)
    # sockets / lights dots
    st3 = segs[23][0] - SPANS[5][0]
    for i, (x, y) in enumerate([(ox + 30, oy + 150), (ox + 410, oy + 60), (ox + 600, oy + 270), (ox + 760, oy + 120), (ox + 220, oy + 590), (ox + 470, oy + 590)]):
        q = ease((t - st3 - i * 0.25) / 0.3)
        ctx.set_source_rgba(*GOLD, q); ctx.arc(x, y, 9, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*GOLD, 0.25 * q * (0.6 + 0.4 * math.sin(t * 4 + i))); ctx.arc(x, y, 22, 0, 2 * math.pi); ctx.fill()

def sc_adv5(ctx, t, D, T):
    adv_title(ctx, t, '05', 'Ustalar bilan', 'bir tilda')
    # blueprint sheet
    bx, by, bw, bh = 150, 580, 520, 640
    draw_paths(ctx, [rect(bx, by, bw, bh), rect(bx + 20, by + 20, bw - 40, bh - 40), rect(bx + bw - 200, by + bh - 110, 180, 90)], ease_io((t - 0.3) / 1.2), 2.5)
    draw_paths(ctx, [rect(bx + 90, by + 130, 340, 260), line((bx + 260, by + 130), (bx + 260, by + 390)), line((bx + 90, by + 260), (bx + 260, by + 260)),
                     line((bx + 90, by + 440), (bx + 430, by + 440)), line((bx + 90, by + 425), (bx + 90, by + 455)), line((bx + 430, by + 425), (bx + 430, by + 455))],
               ease_io((t - 1.0) / 1.6), 2.5)
    text(ctx, '6 400', bx + 260, by + 455, 22, 'Medium', GREY, alpha=ease((t - 2.6) / 0.4), anchor='c')
    text(ctx, 'A-01', bx + bw - 110, by + bh - 82, 26, 'Bold', alpha=ease((t - 1.5) / 0.4), gold=True, anchor='c')
    items = ['Chizma', 'Smeta', 'Nazorat']
    st = segs[26][0] - SPANS[6][0]
    for i, s in enumerate(items):
        q = ease((t - st - i * 1.0) / 0.5)
        y = 680 + i * 160
        ctx.set_source_rgba(*GOLD, 0.6 * q); ctx.set_line_width(2.5); ctx.arc(760, y + 30, 40, 0, 2 * math.pi); ctx.stroke()
        check(ctx, 742, y + 32, 36, ease((t - st - i * 1.0 - 0.3) / 0.4), 5)
        text(ctx, s, 820, y + 8, 40, 'Bold', CREAM, alpha=q)
    st2 = segs[28][0] - SPANS[6][0]
    q = ease((t - st2) / 0.6)
    ctx.set_source_rgba(0.85, 0.25, 0.2, 0.9 * q); ctx.set_line_width(5)
    text(ctx, '"Biz bunday kelishmagandik"', 540, 1260, 34, 'Medium', GREY, alpha=q, anchor='c')
    x2 = ease((t - st2 - 1.2) / 0.5)
    if x2 > 0:
        ctx.move_to(250, 1282); ctx.line_to(250 + 580 * x2, 1282); ctx.stroke()

def sc_sum(ctx, t, D, T):
    st1 = segs[30][0] - SPANS[7][0]; st2 = segs[31][0] - SPANS[7][0]; st3 = segs[32][0] - SPANS[7][0]
    # phase 0: cost comparison
    a0 = 1 - ease((t - st1 + 0.3) / 0.4)
    if a0 > 0:
        rise(ctx, "O'ylab ko'ring", MX, 280, 70, t, 0.1, 'ExtraBold', alpha=a0)
        items = ['Buzib qayta qurilgan devor', 'Ortiqcha olingan material', "Keyin qo'shilgan isitish"]
        for i, s in enumerate(items):
            q = ease((t - 1.0 - i * 1.6) / 0.5) * a0
            y = 520 + i * 130
            ctx.set_source_rgba(0.85, 0.25, 0.2, 0.9 * q); ctx.set_line_width(5)
            ctx.move_to(MX, y + 28); ctx.line_to(MX + 34, y + 28); ctx.stroke()
            text(ctx, s, MX + 60, y, 44, 'SemiBold', CREAM, alpha=q)
        q = ease((t - 6.2) / 0.6) * a0
        text(ctx, '> loyiha narxi', 540, 980, 72, 'Black', alpha=q, gold=True, anchor='c')
    # phase 1: big statement
    a1 = ease((t - st1) / 0.5) * (1 - ease((t - st3 + 0.3) / 0.4))
    if a1 > 0:
        tt = t - st1
        rise(ctx, 'Loyiha —', MX, 360, 90, tt, 0.0, 'ExtraBold', alpha=a1)
        rise(ctx, 'xarajat emas,', MX, 470, 90, tt, 0.4, 'ExtraBold', alpha=a1, color=GREY)
        rise(ctx, 'aqlli', MX, 600, 120, tt, 1.0, 'Black', alpha=a1, gold=True)
        rise(ctx, 'investitsiya', MX, 740, 120, tt, 1.2, 'Black', alpha=a1, gold=True)
        tt2 = t - st2
        for i, s in enumerate(['PUL', 'VAQT', 'ASAB']):
            q = ease((tt2 - i * 0.6) / 0.4) * a1
            x = 220 + i * 320
            ctx.set_source_rgba(*GOLD, 0.7 * q); ctx.set_line_width(2.5); ctx.arc(x, 1050, 80, 0, 2 * math.pi); ctx.stroke()
            text(ctx, s, x, 1032, 34, 'Bold', alpha=q, gold=True, anchor='c', tracking=4)
    # phase 2: motto
    a2 = ease((t - st3) / 0.5)
    if a2 > 0:
        tt = t - st3
        rise(ctx, 'YANGICHA FIKRLASHNI BOSHLANG', 540, 380, 32, tt, 0.0, 'Bold', anchor='c', gold=True, tracking=4)
        rise(ctx, 'Avval', 540, 520, 110, tt, 0.3, 'Black', anchor='c')
        rise(ctx, 'loyihalang,', 540, 650, 110, tt, 0.5, 'Black', anchor='c', gold=True)
        rise(ctx, 'keyin quring.', 540, 800, 90, tt, 1.2, 'ExtraBold', anchor='c')
        draw_paths(ctx, [line((340, 1000), (740, 1000))], ease_io((tt - 1.6) / 0.8), 3)

def sc_cta(ctx, t, D, T):
    cx = W / 2
    draw_paths(ctx, [rect(cx - 100, 250, 200, 236), arch(cx - 55, 486, 110, 170), line((cx - 100, 486), (cx + 100, 486))], ease_io(t / 1.4), 4)
    q = ease((t - 0.4) / 0.6)
    text(ctx, 'ARCHSTUDIO.UZ', cx, 540 + (1 - q) * 30, 80, 'ExtraBold', alpha=q, gold=True, anchor='c', tracking=2)
    rise(ctx, 'UY QURISHDAN OLDIN', cx, 660, 30, t, 0.6, 'SemiBold', color=GREY, anchor='c', tracking=8)
    # 1/30 progress
    st = segs[34][0] - SPANS[8][0]
    q2 = ease((t - st) / 0.6)
    for i in range(30):
        x = 150 + i * 26.5
        ctx.set_source_rgba(*GOLD, (0.95 if i == 0 else 0.22) * q2)
        ctx.rectangle(x, 740, 18, 18 if i else 18); ctx.fill()
    text(ctx, '30 kun — 30 ta foydali video', cx, 785, 34, 'Medium', CREAM, alpha=q2, anchor='c')
    st2 = segs[35][0] - SPANS[8][0]
    r = ease((t - st2) / 0.6)
    pw, ph = 620, 120; px, py = cx - pw / 2, 900
    ctx.save(); ctx.translate(cx, py + ph / 2); s = 0.9 + 0.1 * r; ctx.scale(s, s); ctx.translate(-cx, -(py + ph / 2))
    ctx.new_path(); rr = ph / 2
    ctx.arc(px + rr, py + rr, rr, math.pi / 2, 1.5 * math.pi); ctx.arc(px + pw - rr, py + rr, rr, -math.pi / 2, math.pi / 2); ctx.close_path()
    g = cairo.LinearGradient(px, py, px + pw, py + ph)
    for pp, c in GOLD_STOPS: g.add_color_stop_rgba(pp, *c, r)
    ctx.set_source(g); ctx.fill()
    text(ctx, "OBUNA BO'LING", cx, py + 34, 50, 'Bold', (0.06, 0.05, 0.04), alpha=r, anchor='c', tracking=4)
    ctx.restore()
    st3 = segs[36][0] - SPANS[8][0]
    rise(ctx, 'Savollaringizni izohda yozing', cx, 1065, 34, t, st3, 'SemiBold', anchor='c', gold=True)

SCENES = [sc_hook, sc_intro, sc_adv1, sc_adv2, sc_adv3, sc_adv4, sc_adv5, sc_sum, sc_cta]

def frame(i, T):
    a, b = SPANS[i]; t = T - a; D = b - a
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    g = cairo.RadialGradient(W * 0.3, H * 0.35, 50, W * 0.3, H * 0.35, 1300)
    g.add_color_stop_rgba(0, 0.25, 0.19, 0.08, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.paint()
    grain(ctx, T)
    header(ctx, i)
    ctx.push_group(); SCENES[i](ctx, t, D, T); ctx.pop_group_to_source()
    fade = 1.0
    if i > 0: fade = min(fade, ease(t / 0.25))
    if i < len(SCENES) - 1: fade = min(fade, 1 - ease((t - (D - 0.25)) / 0.25))
    else: fade = min(fade, 1 - ease((t - (D - 0.6)) / 0.6))
    ctx.paint_with_alpha(fade)
    subtitles(ctx, T)
    if i == len(SCENES) - 1 and t > D - 0.6:
        ctx.set_source_rgba(0, 0, 0, ease((t - (D - 0.6)) / 0.6)); ctx.paint()
    surf.flush(); return surf

def frames_of(i):
    a, b = SPANS[i]
    f0, f1 = int(round(a * FPS)), int(round(b * FPS))
    return range(f0, f1)

def render(i):
    os.makedirs('out', exist_ok=True)
    tmp = f'out/s{i}.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames_of(i):
        pr.stdin.write(bytes(frame(i, f / FPS).get_data()))
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, f'out/s{i}.mp4')
    else: sys.exit('fail ' + str(i))

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        os.makedirs('out', exist_ok=True)
        for i, (a, b) in enumerate(SPANS):
            for k, frac in enumerate([0.45, 0.92]):
                frame(i, a + (b - a) * frac).write_to_png(f'out/st_{i}_{k}.png')
    else:
        for i in map(int, sys.argv[2:]): render(i)

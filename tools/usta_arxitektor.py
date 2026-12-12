import sys, math
sys.path.insert(0, '/home/claude/v1'); sys.path.insert(0, '/home/claude/reel'); sys.path.insert(0, '/home/claude/v3')
import cairo
import v1
from v1 import W, H, GOLD, GOLD_STOPS, CREAM, GREY, text, ease, ease_io

SKIN = (0.93, 0.76, 0.6); SKIN_D = (0.8, 0.6, 0.45)
HAT = (0.96, 0.74, 0.2); HAT_D = (0.78, 0.55, 0.12)
SHIRT = (0.93, 0.9, 0.84); PANTS = (0.2, 0.3, 0.45); VEST = (0.95, 0.55, 0.15)
INK = (0.12, 0.1, 0.08); RED = (0.85, 0.3, 0.25); BLUEP = (0.35, 0.55, 0.85)

def rr(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi/2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5*math.pi); ctx.close_path()

def limb(ctx, pts, w, col):
    ctx.set_source_rgb(*col); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.stroke()

def hand(ctx, x, y, r=17, thumb=False):
    ctx.set_source_rgb(*SKIN); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()
    if thumb:
        rr(ctx, x - 7, y - r - 22, 14, 28, 7); ctx.fill()

def arm(ctx, sx, sy, ang1, ang2, L=70, thumb=False, open_hand=True):
    ex = sx + L * math.cos(ang1); ey = sy + L * math.sin(ang1)
    hx = ex + L * math.cos(ang2); hy = ey + L * math.sin(ang2)
    limb(ctx, [(sx, sy), (ex, ey), (hx, hy)], 26, SHIRT)
    hand(ctx, hx, hy, thumb=thumb)
    return hx, hy

def hero(ctx, x, y, s=1.0, pose='idle', t=0.0, look=0.0):
    """x,y = feet center. ~470px tall at s=1."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    bob = 4 * math.sin(t * 3.2)
    # shadow
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.save(); ctx.scale(1, 0.25); ctx.arc(0, 0, 95, 0, 2*math.pi); ctx.restore(); ctx.fill()
    # legs
    limb(ctx, [(-28, -150), (-30, -15)], 34, PANTS); limb(ctx, [(28, -150), (30, -15)], 34, PANTS)
    for sx in (-34, 34):
        ctx.set_source_rgb(*INK); rr(ctx, sx - 28, -24, 56, 26, 12); ctx.fill()
    ctx.translate(0, bob)
    # torso
    ctx.set_source_rgb(*SHIRT); rr(ctx, -70, -300, 140, 165, 40); ctx.fill()
    ctx.set_source_rgb(*VEST); rr(ctx, -70, -300, 140, 165, 40); ctx.fill()
    ctx.set_source_rgb(*SHIRT); ctx.move_to(-22, -300); ctx.line_to(0, -250); ctx.line_to(22, -300); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(1, 1, 0.85, 0.9); ctx.rectangle(-70, -225, 140, 12); ctx.fill()
    ctx.set_source_rgb(*PANTS); rr(ctx, -70, -160, 140, 30, 10); ctx.fill()
    # pocket pencil
    ctx.set_source_rgb(*GOLD); ctx.rectangle(30, -290, 8, 34); ctx.fill()
    # arms by pose
    L_sh = (-62, -275); R_sh = (62, -275)
    mouth = 'smile'
    if pose == 'idle':
        arm(ctx, *L_sh, math.radians(110), math.radians(95))
        arm(ctx, *R_sh, math.radians(70), math.radians(85))
    elif pose == 'wave':
        w = math.sin(t * 9) * 0.35
        arm(ctx, *L_sh, math.radians(110), math.radians(95))
        arm(ctx, *R_sh, math.radians(-30), math.radians(-80) + w)
    elif pose == 'point':
        arm(ctx, *L_sh, math.radians(110), math.radians(95))
        hx, hy = arm(ctx, *R_sh, math.radians(-10), math.radians(-15), L=78)
        ctx.set_source_rgb(*SKIN); rr(ctx, hx, hy - 7, 34, 14, 7); ctx.fill()
    elif pose == 'shock':
        arm(ctx, *L_sh, math.radians(-120), math.radians(-40), L=72)
        arm(ctx, *R_sh, math.radians(-60), math.radians(-140), L=72)
        mouth = 'o'
    elif pose == 'thumb':
        arm(ctx, *L_sh, math.radians(110), math.radians(95))
        arm(ctx, *R_sh, math.radians(20), math.radians(-70), thumb=True)
        mouth = 'grin'
    elif pose == 'blueprint':
        # holds rolled blueprint
        arm(ctx, *L_sh, math.radians(80), math.radians(10), L=60)
        arm(ctx, *R_sh, math.radians(100), math.radians(170), L=60)
        ctx.set_source_rgb(*BLUEP); rr(ctx, -90, -215, 180, 34, 17); ctx.fill()
        ctx.set_source_rgb(0.85, 0.92, 1.0); ctx.set_line_width(2)
        for k in range(5): ctx.move_to(-70 + k * 35, -210); ctx.line_to(-70 + k * 35, -186)
        ctx.stroke()
    # head
    hx, hy = look * 6, -385
    ctx.set_source_rgb(*SKIN); ctx.arc(hx, hy, 82, 0, 2*math.pi); ctx.fill()
    ctx.set_source_rgb(*SKIN_D); ctx.arc(hx - 82, hy + 8, 16, 0, 2*math.pi); ctx.fill(); ctx.arc(hx + 82, hy + 8, 16, 0, 2*math.pi); ctx.fill()
    # eyes with blink
    blink = (t % 3.1) < 0.12
    for ex in (-30, 30):
        if blink:
            limb(ctx, [(hx + ex - 10 + look * 4, hy), (hx + ex + 10 + look * 4, hy)], 5, INK)
        elif mouth == 'o':
            ctx.set_source_rgb(1, 1, 1); ctx.arc(hx + ex, hy - 2, 15, 0, 2*math.pi); ctx.fill()
            ctx.set_source_rgb(*INK); ctx.arc(hx + ex, hy - 2, 7, 0, 2*math.pi); ctx.fill()
        else:
            ctx.set_source_rgb(*INK); ctx.arc(hx + ex + look * 4, hy, 9, 0, 2*math.pi); ctx.fill()
            ctx.set_source_rgb(1, 1, 1); ctx.arc(hx + ex + 3 + look * 4, hy - 3, 3, 0, 2*math.pi); ctx.fill()
    # cheeks
    ctx.set_source_rgba(0.95, 0.5, 0.45, 0.35)
    for ex in (-50, 50): ctx.arc(hx + ex, hy + 25, 13, 0, 2*math.pi); ctx.fill()
    # mouth
    ctx.set_source_rgb(*INK); ctx.set_line_width(5)
    if mouth == 'smile':
        ctx.arc(hx, hy + 22, 20, math.radians(20), math.radians(160)); ctx.stroke()
    elif mouth == 'grin':
        ctx.move_to(hx - 26, hy + 24); ctx.arc_negative(hx, hy + 24, 26, math.pi, 0); ctx.close_path()
        ctx.set_source_rgb(0.5, 0.15, 0.15); ctx.fill()
    else:
        ctx.set_source_rgb(0.4, 0.12, 0.12); ctx.save(); ctx.translate(hx, hy + 38); ctx.scale(1, 1.3); ctx.arc(0, 0, 13, 0, 2*math.pi); ctx.restore(); ctx.fill()
    # eyebrows
    ctx.set_source_rgb(*INK); ctx.set_line_width(5)
    lift = -10 if mouth == 'o' else 0
    for ex in (-30, 30):
        ctx.move_to(hx + ex - 14, hy - 28 + lift); ctx.line_to(hx + ex + 14, hy - 30 + lift); ctx.stroke()
    # hard hat
    ctx.set_source_rgb(*HAT); ctx.arc(hx, hy - 40, 88, math.pi, 2*math.pi); ctx.fill()
    ctx.set_source_rgb(*HAT_D); rr(ctx, hx - 112, hy - 48, 224, 22, 11); ctx.fill()
    ctx.set_source_rgb(*HAT_D); rr(ctx, hx - 12, hy - 126, 24, 80, 10); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.arc(hx - 40, hy - 90, 18, 0, 2*math.pi); ctx.fill()
    ctx.restore()

def bg(ctx):
    g = cairo.RadialGradient(540, 700, 100, 540, 960, 1300)
    g.add_color_stop_rgb(0, 0.12, 0.1, 0.07); g.add_color_stop_rgb(1, 0.03, 0.03, 0.02)
    ctx.set_source(g); ctx.paint()
    ctx.set_source_rgba(*GOLD, 0.35); ctx.set_line_width(1.5); ctx.rectangle(40, 40, W - 80, H - 80); ctx.stroke()
    text(ctx, 'ARCHSTUDIO.UZ', 90, 130, 26, 'SemiBold', tracking=6, gold=True)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sheet':
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf); bg(ctx)
        text(ctx, 'Yangi qahramon: "Usta Arxitektor"', 540, 210, 44, 'Bold', CREAM, anchor='c')
        poses = [('wave', 'Salom'), ('point', "Ko'rsatadi"), ('shock', 'Xato!'), ('thumb', "To'g'ri"), ('blueprint', 'Chizma bilan'), ('idle', 'Tinch')]
        for k, (p, lab) in enumerate(poses):
            cx = 200 + (k % 3) * 340; cy = 860 + (k // 3) * 720
            hero(ctx, cx, cy, 0.62, p, 0.5)
            text(ctx, lab, cx, cy + 30, 32, 'SemiBold', alpha=1, gold=True, anchor='c')
        surf.write_to_png('sheet.png')
    elif mode == 'frames':
        import subprocess
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', 'demo_v.mp4'], stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        D = 10.0
        for f in range(int(D * 30)):
            t = f / 30; ctx = cairo.Context(surf); bg(ctx)
            if t < 2.5:
                pose, cap = 'wave', "Salom! Men — Usta Arxitektor"
            elif t < 5:
                pose, cap = 'point', "Avval chizma, keyin qurilish"
            elif t < 7.5:
                pose, cap = 'shock', "Loyihasiz qurilsa — xato!"
            else:
                pose, cap = 'thumb', "Loyiha bilan — to'g'ri!"
            ent = ease((t) / 0.6)
            hero(ctx, 330, 1450 + (1 - ent) * 600, 1.15, pose, t)
            # right-side props
            if pose == 'point' or pose == 'shock':
                a = ease((t - 2.5) / 0.4)
                ctx.set_source_rgba(0.35, 0.55, 0.85, 0.25 * a); ctx.rectangle(640, 700, 340, 420); ctx.fill()
                ctx.set_source_rgba(0.6, 0.8, 1, a); ctx.set_line_width(3); ctx.rectangle(640, 700, 340, 420); ctx.stroke()
                ctx.set_line_width(2)
                if pose == 'point':
                    for k in range(1, 6): ctx.move_to(660, 700 + k * 70); ctx.line_to(960, 700 + k * 70)
                ctx.stroke()
                text(ctx, 'CHIZMA' if pose == 'point' else "CHIZMA YO'Q", 810, 640, 34, 'Bold', alpha=a, gold=True, anchor='c', tracking=6)
                if pose == 'shock':
                    x = ease((t - 5) / 0.3)
                    ctx.set_source_rgba(0.85, 0.3, 0.25, x); ctx.set_line_width(14)
                    ctx.move_to(680, 740); ctx.line_to(940, 1080); ctx.move_to(940, 740); ctx.line_to(680, 1080); ctx.stroke()
            if pose == 'thumb':
                a = ease((t - 7.5) / 0.4)
                from v1 import check
                check(ctx, 810, 900, 90, a, 14)
            sz = 54
            text(ctx, cap, 540, 330, sz, 'ExtraBold', CREAM, anchor='c')
            p.stdin.write(surf.get_data())
        p.stdin.close(); p.wait()

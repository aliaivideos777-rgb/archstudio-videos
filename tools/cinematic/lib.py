import bpy, math, os
from mathutils import Vector

def setup(res=1080, samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res, int(res * 16 / 9)
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - High Contrast'
    sc.view_settings.exposure = -0.6
    global M
    M = {k: mat(k, *v) for k, v in PALETTE.items()}
    g = bpy.data.materials.new('glow'); g.use_nodes = True
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (1, 0.6, 0.15, 1); b.inputs['Emission Strength'].default_value = 8
    M['glow'] = g
    g2 = bpy.data.materials.new('glowred'); g2.use_nodes = True
    b = g2.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (1, 0.15, 0.1, 1); b.inputs['Emission Strength'].default_value = 10
    M['glowred'] = g2
    g3 = bpy.data.materials.new('glowgreen'); g3.use_nodes = True
    b = g3.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (0.3, 1, 0.45, 1); b.inputs['Emission Strength'].default_value = 8
    M['glowgreen'] = g3
    return sc

def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

PALETTE = dict(
    skin=((0.93, 0.74, 0.58), 0.5, 0.25), hat=((0.97, 0.74, 0.18), 0.3, 0), shirt=((0.94, 0.91, 0.85), 0.7, 0),
    vest=((0.96, 0.5, 0.12), 0.6, 0), pants=((0.2, 0.3, 0.46), 0.75, 0), shoe=((0.35, 0.2, 0.13), 0.45, 0),
    ink=((0.08, 0.07, 0.06), 0.2, 0), wall=((0.93, 0.9, 0.85), 0.9, 0), floor=((0.72, 0.55, 0.38), 0.45, 0),
    white=((0.98, 0.98, 0.97), 0.35, 0), red=((0.86, 0.28, 0.22), 0.5, 0), blue=((0.25, 0.5, 0.86), 0.5, 0),
    pot=((0.82, 0.62, 0.48), 0.6, 0), leaf=((0.3, 0.55, 0.32), 0.55, 0.2), wood=((0.55, 0.38, 0.24), 0.5, 0),
    paper=((0.88, 0.93, 1.0), 0.6, 0), grey=((0.62, 0.64, 0.66), 0.35, 0), sofa=((0.36, 0.52, 0.5), 0.85, 0),
    tile=((0.86, 0.9, 0.9), 0.25, 0), dark=((0.25, 0.27, 0.3), 0.4, 0), bp=((0.16, 0.33, 0.62), 0.7, 0),
    cream=((0.96, 0.92, 0.82), 0.7, 0), ceil=((0.78, 0.6, 0.45), 0.95, 0),
)

def mat(name, col, rough, sss):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(col), 1)
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.3, 0.15, 0.1)
        b.inputs['Subsurface Scale'].default_value = 0.05
    return m

GROUP = None
def _reg(o):
    if GROUP is not None:
        GROUP.append(o)
    return o

def add(op, m, smooth=True, bevel=0, **kw):
    op(**kw); o = bpy.context.active_object
    o.data.materials.append(M[m])
    if smooth:
        bpy.ops.object.shade_smooth()
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 4
    return _reg(o)

def sph(m, loc, r, scale=(1, 1, 1)):
    o = add(bpy.ops.mesh.primitive_uv_sphere_add, m, radius=r, location=loc, segments=40, ring_count=20)
    o.scale = scale; return o

def cyl(m, loc, r, d, rot=(0, 0, 0), smooth=True):
    return add(bpy.ops.mesh.primitive_cylinder_add, m, smooth=smooth, radius=r, depth=d, location=loc, rotation=rot, vertices=40)

def box(m, loc, size, bevel=0.0, rot=(0, 0, 0)):
    o = add(bpy.ops.mesh.primitive_cube_add, m, smooth=False, bevel=bevel, size=1, location=loc)
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    return o

def capsule(m, a, b, r):
    a, b = Vector(a), Vector(b); d = b - a
    c = cyl(m, (a + b) / 2, r, d.length)
    c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    sph(m, a, r); sph(m, b, r)
    return c

def ring(m, loc, R, r, rot=(math.pi / 2, 0, 0)):
    return add(bpy.ops.mesh.primitive_torus_add, m, major_radius=R, minor_radius=r, location=loc, rotation=rot)

# ---------------- room ----------------
def room(wall='wall', floor='floor', back_y=1.6):
    box(floor, (0, 0, -0.05), (9, 9, 0.1))
    if floor == 'floor':
        for i in range(-9, 10):
            box('wood', (i * 0.45, 0, 0.001), (0.012, 9, 0.004))
    else:
        for i in range(-12, 13):
            box('grey', (i * 0.4, 0, 0.001), (0.01, 9, 0.003)); box('grey', (0, i * 0.4, 0.001), (9, 0.01, 0.003))
    box(wall, (0, back_y, 1.8), (9, 0.2, 3.8))
    box(wall, (-2.6, -1, 1.8), (0.2, 6, 3.8))
    box('ceil', (0, -1, 3.75), (9, 6, 0.1))
    box('white', (0, back_y - 0.11, 0.06), (9, 0.03, 0.12))

def plant(x, y, s=1.0):
    cyl('pot', (x, y, 0.22 * s), 0.2 * s, 0.44 * s)
    for k in range(9):
        a = k * 2.4
        l = sph('leaf', (x + 0.16 * s * math.cos(a), y + 0.16 * s * math.sin(a), (0.62 + 0.05 * (k % 3)) * s), 0.13 * s, scale=(0.45, 1.0, 1.6))
        l.rotation_euler = (0.5 * math.sin(a), 0.6 * math.cos(a), a)

def socket(x, z, y=1.48, glow=None):
    box('white', (x, y, z), (0.16, 0.04, 0.16), bevel=0.02)
    for dx in (-0.03, 0.03):
        cyl('ink', (x + dx, y - 0.025, z), 0.011, 0.02, rot=(math.pi / 2, 0, 0))
    if glow:
        ring(glow, (x, y - 0.01, z), 0.17, 0.012)

# ---------------- character ----------------
ARMS = {
    # (elbow, hand) for left and right, relative to origin; shoulders at (+-0.27, 0, 1.18)
    'point_left': (((-0.5, 0.12, 1.3), (-0.8, 0.34, 1.4)), ((0.36, -0.08, 0.92), (0.18, -0.29, 0.86))),
    'point_right': (((-0.36, -0.08, 0.92), (-0.18, -0.29, 0.86)), ((0.5, 0.12, 1.3), (0.8, 0.34, 1.4))),
    'shock': (((-0.48, -0.05, 1.35), (-0.36, -0.12, 1.72)), ((0.48, -0.05, 1.35), (0.36, -0.12, 1.72))),
    'thumb': (((-0.34, 0.0, 0.92), (-0.33, -0.02, 0.68)), ((0.45, -0.22, 1.05), (0.42, -0.42, 1.25))),
    'blueprint': (((-0.4, -0.25, 0.9), (-0.3, -0.5, 0.95)), ((0.4, -0.25, 0.9), (0.3, -0.5, 0.95))),
    'wave': (((-0.34, 0.0, 0.92), (-0.33, -0.02, 0.68)), ((0.52, -0.05, 1.42), (0.6, -0.08, 1.8))),
}

def character(X, Y, pose='point_left', rotz=0.0, mouth='smile', look=(0.0, 0.0)):
    global GROUP
    GROUP = []
    for s in (-1, 1):
        capsule('pants', (s * 0.11, 0, 0.18), (s * 0.11, 0, 0.62), 0.085)
        sph('shoe', (s * 0.11, -0.06, 0.07), 0.1, scale=(0.9, 1.5, 0.65))
    sph('shirt', (0, 0, 0.95), 0.28, scale=(1.0, 0.75, 1.25))
    sph('vest', (0, -0.01, 0.93), 0.295, scale=(1.0, 0.76, 1.1))
    for s in (-1, 1):
        box('white', (s * 0.15, -0.215, 0.95), (0.05, 0.02, 0.32), bevel=0.01, rot=(0.25, 0, s * 0.35))
    sph('pants', (0, 0, 0.68), 0.25, scale=(1.0, 0.75, 0.45))
    (le, lh), (re_, rh) = ARMS[pose]
    for sh, el, ha, s in (((-0.27, 0, 1.18), le, lh, -1), ((0.27, 0, 1.18), re_, rh, 1)):
        capsule('shirt', sh, el, 0.075); capsule('shirt', el, ha, 0.068)
        sph('skin', ha, 0.075)
        h = Vector(ha); d = (h - Vector(el)).normalized()
        if pose.startswith('point') and ((pose == 'point_left' and s < 0) or (pose == 'point_right' and s > 0)):
            capsule('skin', h, h + d * 0.13, 0.025)
        if pose in ('thumb',) and s > 0:
            capsule('skin', h + Vector((0, 0, 0.03)), h + Vector((0, 0, 0.13)), 0.028)
    if pose in ('point_left', 'point_right'):
        hx = 0.18 if pose == 'point_left' else -0.18
        cyl('paper', (hx - 0.02 * (1 if hx > 0 else -1), -0.3, 0.86), 0.05, 0.6, rot=(0.2, 1.35, -0.3 if hx > 0 else 0.3))
    if pose == 'blueprint':
        sheet = box('bp', (0, -0.56, 0.98), (0.78, 0.012, 0.5), bevel=0.003, rot=(math.radians(-12), 0, 0))
        for k in range(4):
            box('white', (0, -0.575, 0.83 + k * 0.1), (0.6, 0.004, 0.008), rot=(math.radians(-12), 0, 0))
        box('white', (-0.15, -0.575, 0.98), (0.008, 0.004, 0.36), rot=(math.radians(-12), 0, 0))
        box('white', (0.12, -0.575, 0.98), (0.008, 0.004, 0.36), rot=(math.radians(-12), 0, 0))
    cyl('skin', (0, 0, 1.36), 0.08, 0.14)
    H = Vector((-0.02, -0.02, 1.62))
    sph('skin', H, 0.25, scale=(1, 0.95, 1.05))
    lx, lz = look
    for s in (-1, 1):
        sph('skin', H + Vector((s * 0.245, 0.02, -0.01)), 0.055, scale=(0.5, 1, 1))
        e = H + Vector((s * 0.085, -0.215, 0.03))
        sph('white', e, 0.048, scale=(1, 0.6, 1.15))
        sph('ink', e + Vector((0.008 + lx, -0.025, 0.01 + lz)), 0.024)
        sph('white', e + Vector((0.016 + lx, -0.04, 0.025 + lz)), 0.007)
        br_rot = s * -0.2 if mouth != 'o' else s * 0.25
        box('ink', H + Vector((s * 0.09, -0.2, 0.135 + (0.03 if mouth == 'o' else 0))), (0.08, 0.02, 0.018), bevel=0.008, rot=(0, br_rot, 0))
    sph('skin', H + Vector((0.0, -0.245, -0.04)), 0.045, scale=(1, 0.9, 0.9))
    if mouth == 'o':
        sph('ink', H + Vector((0, -0.215, -0.13)), 0.045, scale=(0.9, 0.5, 1.2))
    else:
        sm = ring('ink', H + Vector((0, -0.215, -0.11)), 0.07, 0.011, rot=(math.radians(80), 0, 0)); sm.scale = (1, 0.6, 1)
    sph('wood', H + Vector((-0.045, -0.23, -0.085)), 0.04, scale=(1.4, 0.6, 0.55))
    sph('wood', H + Vector((0.045, -0.23, -0.085)), 0.04, scale=(1.4, 0.6, 0.55))
    hat = sph('hat', H + Vector((0, 0.0, 0.07)), 0.275, scale=(1.03, 1.03, 0.95))
    bpy.ops.object.select_all(action='DESELECT'); hat.select_set(True)
    bpy.context.view_layer.objects.active = hat
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in hat.data.vertices:
        v.select = v.co.z < 0
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
    hat.modifiers.new('sol', 'SOLIDIFY').thickness = 0.02
    brim = cyl('hat', H + Vector((0, -0.05, 0.075)), 0.33, 0.025); brim.scale = (1, 1.12, 1)
    box('hat', H + Vector((0, 0, 0.33)), (0.07, 0.42, 0.05), bevel=0.02)
    root = bpy.data.objects.new('usta', None); bpy.context.scene.collection.objects.link(root)
    for o in GROUP:
        o.parent = root
    GROUP = None
    root.location = (X, Y, 0); root.rotation_euler = (0, 0, rotz)
    return root

# ---------------- lights & camera ----------------
def lights(sun=1100, sun_loc=(-2.3, -1.2, 2.4), warm=True):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.75, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
    bpy.ops.object.light_add(type='AREA', location=sun_loc)
    L = bpy.context.active_object; L.data.energy = sun; L.data.size = 1.6; L.visible_camera = False
    L.data.color = (1.0, 0.86, 0.68) if warm else (0.9, 0.95, 1.0)
    L.rotation_euler = (0, math.radians(-70), math.radians(-20))
    bpy.ops.object.light_add(type='AREA', location=(2.5, -3.5, 2.8))
    F = bpy.context.active_object; F.data.energy = 220; F.data.size = 3; F.visible_camera = False
    F.data.color = (0.75, 0.85, 1.0); F.rotation_euler = (math.radians(55), 0, math.radians(35))
    bpy.ops.object.light_add(type='SPOT', location=(1.4, 1.0, 3.0))
    R = bpy.context.active_object; R.data.energy = 250; R.data.spot_size = math.radians(45)
    R.rotation_euler = (math.radians(-140), math.radians(-25), 0)

def camera(loc, target, focus, lens=28, fstop=2.8):
    sc = bpy.context.scene
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object; sc.camera = cam; cam.data.lens = lens
    t = bpy.data.objects.new('tgt', None); sc.collection.objects.link(t); t.location = target
    c = cam.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    f = bpy.data.objects.new('foc', None); sc.collection.objects.link(f); f.location = focus
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_object = f

def render(out):
    sc = bpy.context.scene
    sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)

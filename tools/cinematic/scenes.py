import os, sys, math
sys.path.insert(0, '/home/claude/cine')
import lib
from lib import box, sph, cyl, capsule, ring, socket, plant, character, room, lights, camera

SC = int(os.environ['SCENE'])
sc = lib.setup(int(os.environ.get('RES', 1080)), int(os.environ.get('SAMPLES', 40)))
STD_CAM = dict(loc=(0.1, -3.9, 0.95), target=(0.35, 0.6, 1.2), focus=(0.95, -0.15, 1.3))

if SC == 0:  # hook: hole in new wall, extension-cord chaos
    room()
    box('dark', (-0.4, 1.5, 0.75), (0.42, 0.05, 0.36), rot=(0, 0.15, 0))
    ring('glowred', (-0.4, 1.47, 0.75), 0.36, 0.014)
    for k in range(7):  # plaster chunks
        box('wall', (-0.6 + k * 0.08, 1.1 - (k % 3) * 0.12, 0.03), (0.09, 0.07, 0.05), bevel=0.01, rot=(k, k * 0.7, k * 1.3))
    # drill
    box('red', (-0.95, 0.7, 0.09), (0.32, 0.1, 0.12), bevel=0.03, rot=(0, 0, 0.5))
    cyl('grey', (-1.12, 0.6, 0.09), 0.012, 0.25, rot=(0, math.pi / 2, 0.5))
    # power strip with tangled cords
    box('white', (0.0, 0.2, 0.03), (0.45, 0.1, 0.05), bevel=0.02, rot=(0, 0, 0.2))
    for k, (ex, ey) in enumerate([(-1.6, 0.9), (-1.2, -0.4), (0.4, 1.2), (-0.6, -0.6), (0.3, -0.7)]):
        capsule('ink' if k % 2 else 'red', (0.0 + k * 0.06 - 0.12, 0.2, 0.03), (ex, ey, 0.03), 0.012)
    socket(1.25, 0.35)
    plant(2.0, 0.9)
    character(0.95, -0.15, 'shock', rotz=0.15, mouth='o', look=(-0.01, 0.0))
    lights(); camera(**STD_CAM)

elif SC == 2:  # furniture hides the socket
    room()
    box('wood', (-1.05, 1.15, 1.05), (1.2, 0.62, 2.1), bevel=0.02)  # wardrobe
    box('cream', (-1.05, 0.835, 1.05), (1.12, 0.02, 2.0), bevel=0.005)
    box('ink', (-1.05, 0.82, 1.05), (0.02, 0.02, 1.9))
    for s in (-1, 1):
        cyl('gold', (-1.05 + s * 0.08, 0.81, 1.1), 0.015, 0.25) if 'gold' in lib.M else cyl('ink', (-1.05 + s * 0.08, 0.81, 1.1), 0.015, 0.25)
    socket(-0.4, 0.35); ring('glowred', (-0.4, 1.47, 0.35), 0.17, 0.012)   # half hidden behind wardrobe edge
    # sofa
    box('sofa', (0.55, 1.05, 0.25), (1.5, 0.75, 0.32), bevel=0.06)
    box('sofa', (0.55, 1.35, 0.62), (1.5, 0.2, 0.55), bevel=0.08)
    for s in (-1, 1):
        box('sofa', (0.55 + s * 0.7, 1.05, 0.48), (0.18, 0.75, 0.35), bevel=0.07)
    socket(1.5, 0.35, glow='glowgreen')
    plant(2.1, 0.9)
    character(1.15, -0.35, 'point_left', rotz=0.2)
    lights(); camera(loc=(0.2, -4.0, 1.0), target=(0.3, 0.6, 1.15), focus=(1.15, -0.35, 1.3))

elif SC == 3:  # bathroom + riser
    room(wall='tile', floor='tile')
    for i in range(-10, 11):  # wall tile grid
        box('grey', (i * 0.4, 1.49, 1.8), (0.008, 0.01, 3.8)); box('grey', (0, 1.49, i * 0.4 + 0.2), (9, 0.01, 0.008))
    cyl('grey', (-0.9, 1.3, 1.9), 0.09, 3.8)  # stoyak
    for z in (0.4, 1.6, 2.8):
        cyl('dark', (-0.9, 1.3, z), 0.105, 0.06)
    # toilet next to riser
    box('white', (-0.35, 1.25, 0.6), (0.4, 0.18, 0.45), bevel=0.05)
    sph('white', (-0.35, 0.95, 0.32), 0.22, scale=(0.85, 1.15, 0.75))
    cyl('white', (-0.35, 0.98, 0.15), 0.12, 0.3)
    capsule('blue', (-0.81, 1.3, 0.3), (-0.55, 1.3, 0.3), 0.03)
    ring('glowgreen', (-0.9, 1.25, 0.3), 0.14, 0.012, rot=(0, 0, 0))
    # sink
    box('white', (0.55, 1.25, 0.85), (0.55, 0.42, 0.14), bevel=0.04)
    cyl('white', (0.55, 1.28, 0.42), 0.08, 0.7)
    cyl('grey', (0.55, 1.4, 1.02), 0.02, 0.2)
    capsule('grey', (-0.81, 1.35, 0.75), (0.47, 1.35, 0.75), 0.025)
    box('paper', (0.55, 1.48, 1.55), (0.5, 0.02, 0.62), bevel=0.01)  # mirror
    character(1.3, -0.25, 'thumb', rotz=0.15)
    lights(warm=False, sun=1000); camera(loc=(0.3, -3.9, 1.0), target=(0.3, 0.6, 1.15), focus=(1.3, -0.25, 1.3))

elif SC == 4:  # reserve power: panel, AC, heater
    room()
    box('grey', (-0.55, 1.47, 1.45), (0.62, 0.08, 0.8), bevel=0.02)  # panel
    box('dark', (-0.55, 1.425, 1.45), (0.54, 0.01, 0.7))
    for row in range(2):
        for k in range(6):
            box('white' if (k + row) % 3 else 'red', (-0.77 + k * 0.088, 1.41, 1.62 - row * 0.32), (0.06, 0.03, 0.18), bevel=0.01)
    ring('glow', (-0.55, 1.4, 1.45), 0.55, 0.014)
    box('white', (0.75, 1.42, 2.75), (1.0, 0.22, 0.3), bevel=0.05)  # AC
    for k in range(6):
        box('grey', (0.75, 1.305, 2.65 + 0), (0.9, 0.01, 0.01 + 0.0 * k)) if k == 0 else None
    box('grey', (0.75, 1.305, 2.66), (0.85, 0.01, 0.02))
    for k in range(7):  # radiator heater
        box('white', (-1.65 + k * 0.1, 1.4, 0.45), (0.07, 0.12, 0.6), bevel=0.02)
    capsule('red', (-0.55, 1.47, 1.05), (-0.55, 1.47, 0.35), 0.012)
    capsule('red', (-0.25, 1.47, 1.7), (0.3, 1.47, 2.6), 0.012)
    plant(2.0, 0.9)
    character(1.0, -0.2, 'point_left', rotz=0.25, look=(-0.01, 0.01))
    lights(); camera(**STD_CAM)

elif SC == 5:  # everything on the drawing
    room()
    for k, x in enumerate((-1.3, -0.35, 0.6)):
        box('wood', (x, 1.47, 1.75), (0.75, 0.03, 0.55), bevel=0.01)
        box('bp', (x, 1.45, 1.75), (0.67, 0.01, 0.47))
        for j in range(3):
            box('white', (x, 1.44, 1.6 + j * 0.15), (0.5, 0.004, 0.008))
        box('white', (x - 0.1 + k * 0.05, 1.44, 1.75), (0.008, 0.004, 0.36))
    box('wood', (-1.2, 0.8, 0.75), (1.1, 0.6, 0.05), bevel=0.01)  # table
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('wood', (-1.2 + sx * 0.48, 0.8 + sy * 0.24, 0.37), 0.025, 0.74)
    for k in range(3):
        cyl('paper', (-1.4 + k * 0.18, 0.8, 0.82), 0.045, 0.7, rot=(0, math.pi / 2, 0.3 * k))
    plant(2.0, 0.9)
    character(0.55, -0.6, 'blueprint', rotz=0.0, look=(0, -0.01))
    lights(); camera(loc=(0.35, -3.6, 1.05), target=(0.45, 0.5, 1.15), focus=(0.55, -1.1, 1.2), fstop=3.5)

elif SC == 6:  # CTA: wave + house model
    room()
    box('wood', (-0.9, 0.6, 0.75), (1.0, 0.6, 0.05), bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('wood', (-0.9 + sx * 0.44, 0.6 + sy * 0.24, 0.37), 0.025, 0.74)
    box('cream', (-0.9, 0.6, 0.95), (0.5, 0.36, 0.34), bevel=0.01)  # house model
    for s in (-1, 1):
        box('red', (-0.9 + s * 0.14, 0.6, 1.2), (0.34, 0.42, 0.03), bevel=0.005, rot=(0, s * math.radians(-40), 0))
    box('bp', (-0.95, 0.415, 0.9), (0.1, 0.01, 0.18)); box('paper', (-0.75, 0.415, 1.0), (0.1, 0.01, 0.1))
    ring('glow', (-0.9, 0.6, 0.78), 0.45, 0.012, rot=(0, 0, 0))
    plant(2.0, 0.9); plant(-2.1, 1.1, 1.2)
    character(0.85, -0.2, 'wave', rotz=-0.05)
    lights(); camera(**STD_CAM)

lib.render(f"/home/claude/cine/sc{SC}.png")
print('DONE', SC)

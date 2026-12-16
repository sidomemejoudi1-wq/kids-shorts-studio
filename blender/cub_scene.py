# CuriousCub8 kid scientist in his lab, built procedurally for Blender (bpy).
# Usage: python cub_scene.py <out.png> [samples] [scale%]
import bpy, math, sys, random
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cub.png'
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 64
SCALE = int(sys.argv[3]) if len(sys.argv) > 3 else 50
rnd = random.Random(8)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection


def mat(name, color, rough=0.5, sss=0.0, emit=None, estr=0.0, metal=0.0, transm=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.05
    if transm:
        b.inputs['Transmission Weight'].default_value = transm
        b.inputs['IOR'].default_value = 1.45
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    b.inputs['Alpha'].default_value = alpha
    return m


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def obj(o, m=None, smooth=True, sub=0, parent=None):
    if m:
        o.data.materials.append(m)
    if smooth and hasattr(o.data, 'polygons'):
        for p in o.data.polygons:
            p.use_smooth = True
    if sub:
        md = o.modifiers.new('sub', 'SUBSURF')
        md.levels = md.render_levels = sub
    if parent:
        o.parent = parent
    return o


def sphere(loc, scale, m, sub=1, parent=None, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object
    o.scale = scale
    return obj(o, m, sub=sub, parent=parent)


def cyl(loc, r, depth, m, rot=(0, 0, 0), parent=None, sub=0, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    return obj(bpy.context.object, m, sub=sub, parent=parent)


def torus(loc, R, r, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=16, location=loc, rotation=rot)
    return obj(bpy.context.object, m, parent=parent)


# ---------------------------------------------------------------- materials
SKIN = mat('skin', srgb('#f1b48e'), 0.45, sss=0.35)
CHEEK = mat('cheek', srgb('#f08a7a'), 0.5, sss=0.3)
HAIR = mat('hair', srgb('#5a3420'), 0.55, coat=0.15)
WHITE = mat('eyewhite', srgb('#fbfbf8'), 0.15, coat=0.5)
IRIS = mat('iris', srgb('#7a4318'), 0.2, coat=1.0)
PUPIL = mat('pupil', (0.01, 0.006, 0.004), 0.1, coat=1.0)
SPEC = mat('spec', (1, 1, 1), 0.1, emit=(1, 1, 1), estr=6)
FRAME = mat('frame', srgb('#1d1b1a'), 0.3, coat=0.4)
LENS = mat('lens', (1, 1, 1), 0.02, transm=1.0, alpha=1.0)
COAT = mat('labcoat', srgb('#f4f2ee'), 0.7)
SHIRT = mat('shirt', srgb('#6f7a63'), 0.8)
BTN = mat('button', srgb('#d9d4c8'), 0.4)
MOUTH = mat('mouth', srgb('#5a1a1f'), 0.6)
TONGUE = mat('tongue', srgb('#d4646a'), 0.5, sss=0.2)
TEETH = mat('teeth', srgb('#fffaf0'), 0.3)
BROW = mat('brow', srgb('#4a2a18'), 0.7)

# ---------------------------------------------------------------- character rig root
bpy.ops.object.empty_add(location=(0, 0, 0))
root = bpy.context.object
root.name = 'Cub'
bpy.ops.object.empty_add(location=(0, 0, 1.55))
head = bpy.context.object
head.name = 'Head'
head.parent = root

# head: big round toddler head
H = sphere((0, 0, 1.55), (0.62, 0.58, 0.64), SKIN, sub=1)
H.parent = head
H.location = (0, 0, 0)
# chubby cheeks + chin
for s in (-1, 1):
    sphere((s * 0.3, -0.33, -0.18), (0.24, 0.2, 0.2), SKIN, parent=head)
    c = sphere((s * 0.33, -0.47, -0.08), (0.11, 0.03, 0.07), CHEEK, parent=head)
sphere((0, -0.3, -0.42), (0.25, 0.2, 0.16), SKIN, parent=head)
# ears
for s in (-1, 1):
    e = sphere((s * 0.6, 0.02, -0.04), (0.12, 0.08, 0.16), SKIN, parent=head)
# nose
sphere((0, -0.6, -0.08), (0.075, 0.07, 0.06), SKIN, parent=head)

# eyes: big, glossy, looking slightly up-right
eyes = []
for s in (-1, 1):
    ex = s * 0.24
    w = sphere((ex, -0.42, 0.12), (0.17, 0.13, 0.19), WHITE, parent=head)
    ir = sphere((ex + 0.02, -0.545, 0.14), (0.105, 0.03, 0.115), IRIS, parent=head)
    pu = sphere((ex + 0.02, -0.57, 0.14), (0.055, 0.015, 0.06), PUPIL, parent=head)
    sp = sphere((ex + 0.06, -0.585, 0.19), (0.025, 0.01, 0.025), SPEC, parent=head, sub=0, seg=16)
    sp2 = sphere((ex - 0.02, -0.585, 0.09), (0.012, 0.006, 0.012), SPEC, parent=head, sub=0, seg=12)
    # eyelid (skin) used for blinks: scaled from the top
    bpy.ops.object.empty_add(location=(ex, -0.42, 0.33))
    lidp = bpy.context.object
    lidp.parent = head
    lidp.location = (ex, -0.42, 0.33)
    lid = sphere((0, 0, -0.2), (0.18, 0.14, 0.2), SKIN, parent=lidp)
    lid.location = (0, -0.005, -0.21)
    lidp.scale = (1, 1, 0.02)
    eyes.append(lidp)
    # brow
    br = sphere((ex, -0.5, 0.42), (0.12, 0.035, 0.03), BROW, parent=head)
    br.rotation_euler = (0, s * -0.18, 0)

# glasses: big round frames in front of the eyes
for s in (-1, 1):
    torus((s * 0.25, -0.62, 0.13), 0.215, 0.025, FRAME, rot=(math.pi / 2, 0, 0), parent=head)
    cyl((s * 0.25, -0.625, 0.13), 0.205, 0.01, LENS, rot=(math.pi / 2, 0, 0), parent=head)
    # temple arm
    arm = cyl((s * 0.53, -0.3, 0.16), 0.018, 0.62, FRAME, rot=(math.pi / 2, 0, s * 0.18), parent=head)
cyl((0, -0.64, 0.15), 0.02, 0.13, FRAME, rot=(0, math.pi / 2, 0), parent=head)

# open happy mouth
bpy.ops.object.empty_add(location=(0, -0.52, -0.26))
mouthp = bpy.context.object
mouthp.parent = head
mouthp.location = (0, -0.52, -0.26)
m1 = sphere((0, 0, 0), (0.13, 0.06, 0.075), MOUTH, parent=mouthp)
m2 = sphere((0, 0.005, -0.04), (0.085, 0.045, 0.035), TONGUE, parent=mouthp)
m3 = sphere((0, -0.015, 0.05), (0.1, 0.04, 0.02), TEETH, parent=mouthp)
mouthp.scale = (1, 1, 1)

# freckles
FRECK = mat('freckle', srgb('#c98864'), 0.6)
for i in range(14):
    s = -1 if i % 2 else 1
    x = s * (0.12 + rnd.random() * 0.2)
    z = -0.08 - rnd.random() * 0.12
    y = -math.sqrt(max(0.01, 1 - (x / 0.62) ** 2 - (z / 0.64) ** 2)) * 0.58 - 0.003
    sphere((x, y, z), (0.009, 0.004, 0.009), FRECK, parent=head, sub=0, seg=10)

# hair: a soft curly mass from metaballs, plus loose curls
mb = bpy.data.metaballs.new('hairball')
mb.resolution = 0.03
mb.render_resolution = 0.018
hair = bpy.data.objects.new('Hair', mb)
col.objects.link(hair)
hair.parent = head
for i in range(150):
    th = rnd.uniform(0, 2 * math.pi)
    ph = rnd.uniform(0.0, 1.25)          # from the crown down the back and sides
    x = 0.64 * math.sin(ph) * math.cos(th)
    y = 0.6 * math.sin(ph) * math.sin(th)
    z = 0.66 * math.cos(ph)
    if y < -0.25 and z < 0.48:            # keep the face and forehead clear
        continue
    if z < 0.05 and abs(x) > 0.5 and y < 0.15:
        continue
    el = mb.elements.new()
    el.co = (x * 1.08, y * 1.08 + 0.03, z * 1.06 + 0.05)
    el.radius = rnd.uniform(0.16, 0.24)
    el.stiffness = 2.0
hair.data.materials.append(HAIR)
# a fringe swoop over the forehead
for i in range(9):
    el = mb.elements.new()
    t = i / 8
    el.co = (-0.42 + 0.84 * t, -0.42 + 0.08 * math.sin(t * math.pi), 0.55 + 0.1 * math.sin(t * math.pi * 1.5))
    el.radius = 0.17
    el.stiffness = 2.0
# loose curls on top
for i in range(16):
    th = rnd.uniform(0, 2 * math.pi)
    r = rnd.uniform(0.1, 0.5)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.035, location=(r * math.cos(th), r * math.sin(th) + 0.05, 0.62 + rnd.uniform(0, 0.12)),
                                     rotation=(rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    obj(bpy.context.object, HAIR, parent=head)

# body: lab coat with collar and lapels
bpy.ops.object.empty_add(location=(0, 0, 0))
body = bpy.context.object
body.parent = root
torso = cyl((0, 0, 0.42), 0.42, 0.95, COAT, parent=body, sub=2, verts=32)
torso.scale = (1.05, 0.8, 1)
bpy.ops.object.mode_set(mode='OBJECT')
# taper the top
import bmesh
bm = bmesh.new(); bm.from_mesh(torso.data)
for v in bm.verts:
    if v.co.z > 0:
        v.co.x *= 0.72; v.co.y *= 0.8
bm.to_mesh(torso.data); bm.free()
cyl((0, -0.05, 0.93), 0.2, 0.12, SKIN, parent=body)           # neck
shirt = sphere((0, -0.22, 0.82), (0.17, 0.1, 0.13), SHIRT, parent=body)
for s in (-1, 1):
    lap = sphere((s * 0.14, -0.27, 0.72), (0.1, 0.04, 0.22), COAT, parent=body)
    lap.rotation_euler = (0.2, 0, s * 0.35)
    collar = sphere((s * 0.13, -0.16, 0.9), (0.12, 0.05, 0.06), SHIRT, parent=body)
    collar.rotation_euler = (0, s * 0.5, s * 0.3)
for z in (0.55, 0.3):
    sphere((0.02, -0.34, z), (0.03, 0.012, 0.03), BTN, parent=body, sub=0, seg=16)
pocket = sphere((0.22, -0.3, 0.25), (0.1, 0.02, 0.07), COAT, parent=body)

# arms: left resting on the table, right raised holding the tube
def arm(side, shoulder, elbow, hand):
    a = Vector(shoulder); b = Vector(elbow); c = Vector(hand)
    for p, q in ((a, b), (b, c)):
        d = q - p
        o = cyl((p + q) / 2, 0.11, d.length + 0.06, COAT, parent=body, sub=1, verts=24)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    sphere(tuple(c), (0.1, 0.09, 0.1), SKIN, parent=body)
    for k in range(3):
        sphere((c.x + side * 0.03 * (k - 1), c.y - 0.08, c.z + 0.04 * (k - 1)), (0.035, 0.05, 0.03), SKIN, parent=body, seg=16)

arm(-1, (-0.36, -0.02, 0.78), (-0.48, -0.2, 0.42), (-0.32, -0.42, 0.22))
arm(1, (0.36, -0.02, 0.78), (0.62, -0.25, 0.7), (0.58, -0.42, 1.12))

# glowing test tube in the raised hand
TUBEGLASS = mat('tubeglass', (0.9, 0.95, 1), 0.02, transm=1.0)
LIQ = mat('liquid', srgb('#ffd34a'), 0.2, emit=srgb('#ffcc33'), estr=18)
tube = cyl((0.6, -0.48, 1.45), 0.065, 0.75, TUBEGLASS, parent=body, rot=(0, -0.12, 0))
liq = cyl((0.61, -0.48, 1.35), 0.055, 0.55, LIQ, parent=body, rot=(0, -0.12, 0))
BUB = mat('bubble', (0.95, 0.95, 1), 0.02, transm=1.0, coat=1.0)
for i in range(9):
    sphere((0.56 + rnd.uniform(-0.1, 0.12), -0.48 + rnd.uniform(-0.06, 0.06), 1.85 + rnd.uniform(0, 0.25)), (s := rnd.uniform(0.04, 0.09),) * 3, BUB, parent=body, seg=24)

# ---------------------------------------------------------------- the lab
WALL = mat('wall', srgb('#2c3d4a'), 0.8)
TABLE = mat('table', srgb('#e8dccb'), 0.35)
SHELF = mat('shelf', srgb('#c9c2b8'), 0.6)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 3), rotation=(math.pi / 2, 0, 0))
obj(bpy.context.object, WALL)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.7, -0.05))
t = bpy.context.object; t.scale = (4, 1.2, 0.08); obj(t, TABLE, sub=0)
for z in (1.6, 2.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 3.2, z))
    s_ = bpy.context.object; s_.scale = (6, 0.4, 0.05); obj(s_, SHELF, sub=0)
liquids = ['#7d3cff', '#2fd17a', '#ff5a3c', '#2fb4ff', '#ffd34a', '#ff6fb1']
for i in range(18):
    z = 1.6 if i < 9 else 2.6
    x = -2.8 + (i % 9) * 0.7 + rnd.uniform(-0.1, 0.1)
    c = srgb(liquids[i % len(liquids)])
    h = rnd.uniform(0.3, 0.6)
    cyl((x, 3.2, z + h / 2 + 0.03), rnd.uniform(0.08, 0.14), h, mat(f'bottle{i}', c, 0.1, emit=c, estr=1.5, transm=0.3))
# flasks on the table
for x, c, r in ((-1.25, '#7d3cff', 0.22), (-0.95, '#2fd17a', 0.16), (1.15, '#ff5a3c', 0.12), (1.4, '#2fb4ff', 0.12), (1.65, '#ff9a3c', 0.24)):
    cc = srgb(c)
    sphere((x, -0.9, 0.2 + r * 0.6), (r, r, r * 1.1), mat('flask' + c, cc, 0.05, emit=cc, estr=2.5, transm=0.5))
# book stack
for k, c in enumerate(('#a83a2f', '#3d6e5a', '#c9a56a', '#2f4f7a')):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.6, -0.5, 0.05 + 0.12 * k + 0.06))
    bk = bpy.context.object; bk.scale = (0.7, 0.5, 0.11); bk.rotation_euler = (0, 0, rnd.uniform(-0.15, 0.15)); obj(bk, mat('book' + c, srgb(c), 0.6))
# hanging planets
PL = [((-1.6, 2.0, 3.3), 0.55, '#3f8fd6', True), ((1.9, 2.2, 3.2), 0.6, '#ff8a2a', True), ((0.6, 2.6, 3.9), 0.3, '#c96a3a', False)]
for loc, r, c, ring in PL:
    cc = srgb(c)
    sphere(loc, (r, r, r), mat('planet' + c, cc, 0.6, emit=cc, estr=1.2))
    if ring:
        torus(loc, r * 1.6, r * 0.06, mat('ring' + c, srgb('#e8c27a'), 0.4, emit=srgb('#e8c27a'), estr=1.0), rot=(1.2, 0.2, 0.3))
    cyl((loc[0], loc[1], loc[2] + 1.5), 0.01, 3 - r, FRAME)
# sparkles in the air
SPK = mat('spark', (1, 0.8, 0.4), 0.5, emit=(1, 0.75, 0.35), estr=25)
for i in range(40):
    sphere((rnd.uniform(-2.5, 2.5), rnd.uniform(0.5, 3.5), rnd.uniform(0.5, 4)), (0.012,) * 3, SPK, sub=0, seg=8)

# ---------------------------------------------------------------- lights, camera, world
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new(kind + str(loc), kind)
    d.energy = energy; d.color = color
    if kind == 'AREA':
        d.size = size
    o = bpy.data.objects.new(d.name, d); o.location = loc; o.rotation_euler = rot
    col.objects.link(o)
    return o

key = light('AREA', (-2.2, -3.2, 3.4), 650, (1.0, 0.88, 0.75), 2.5)
key.rotation_euler = (math.radians(55), 0, math.radians(-35))
rim = light('AREA', (2.4, 1.5, 3.0), 500, (0.75, 0.6, 1.0), 2.0)
rim.rotation_euler = (math.radians(-60), math.radians(30), math.radians(140))
fill = light('AREA', (2.5, -3.0, 1.6), 140, (0.75, 0.85, 1.0), 3.0)
fill.rotation_euler = (math.radians(70), 0, math.radians(40))
glow = light('POINT', (0.62, -0.7, 1.45), 60, (1.0, 0.8, 0.35))
glow.parent = body

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#1c2a3a'), 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.6

camd = bpy.data.cameras.new('cam'); camd.lens = 50
camd.dof.use_dof = True; camd.dof.aperture_fstop = 2.2
cam = bpy.data.objects.new('cam', camd); col.objects.link(cam); sc.camera = cam
cam.location = (0.15, -5.2, 1.75)
tgt = bpy.data.objects.new('tgt', None); col.objects.link(tgt); tgt.location = (0.1, 0, 1.45)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
camd.dof.focus_object = tgt

# head pose for the still: tilted, looking up at the tube
head.rotation_euler = (math.radians(-6), math.radians(-8), math.radians(10))

r = sc.render
r.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
r.filepath = OUT
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
bpy.ops.render.render(write_still=True)
print('rendered', OUT)

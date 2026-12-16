# CuriousCub8 kid scientist, version 2: one sculpted head mesh, clear glasses,
# a real open smile, tube arms with fingers, curly textured hair, close framing.
# Usage: python cub_v2.py <out.png> [samples] [scale%]
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cub2.png'
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 64
SCALE = int(sys.argv[3]) if len(sys.argv) > 3 else 50
rnd = random.Random(8)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, hexc, rough=0.5, sss=0.0, emit=None, estr=0.0, transm=0.0, coat=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.4, 0.25)
        b.inputs['Subsurface Scale'].default_value = 0.06
    if transm:
        b.inputs['Transmission Weight'].default_value = transm
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.05
    if emit:
        b.inputs['Emission Color'].default_value = (*srgb(emit), 1)
        b.inputs['Emission Strength'].default_value = estr
    b.inputs['Alpha'].default_value = alpha
    return m


def finish(o, m=None, sub=0, parent=None, smooth=True):
    if m:
        o.data.materials.append(m)
    if smooth and hasattr(o.data, 'polygons'):
        for p in o.data.polygons:
            p.use_smooth = True
    if sub:
        md = o.modifiers.new('sub', 'SUBSURF'); md.levels = 1; md.render_levels = sub
    if parent:
        o.parent = parent
    return o


def sphere(loc, scale, m, parent=None, sub=1, seg=40, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    return finish(o, m, sub, parent)


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); col.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o


def tube(points, radius, m, parent=None, taper=None):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    if taper:
        for bp, r in zip(sp.bezier_points, taper): bp.radius = r
    o = bpy.data.objects.new('tube', cu); col.objects.link(o)
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o


# ---------------------------------------------------------------- materials
SKIN = mat('skin', '#f3b994', 0.42, sss=0.45)
BLUSH = mat('blush', '#f49a88', 0.5, sss=0.3)
HAIR = mat('hair', '#5b351f', 0.5, coat=0.2)
WHITE = mat('eyewhite', '#fbfaf6', 0.12, coat=0.6)
IRIS = mat('iris', '#8a4a1c', 0.15, coat=1.0, emit='#6a3410', estr=0.15)
PUPIL = mat('pupil', '#0a0604', 0.1, coat=1.0)
SPEC = mat('spec', '#ffffff', 0.1, emit='#ffffff', estr=8)
FRAME = mat('frame', '#1f1c1a', 0.25, coat=0.6)
LENS = mat('lens', '#ffffff', 0.0, alpha=0.08, coat=1.0, spec=1.0)
COAT = mat('labcoat', '#f3f1ec', 0.65, sss=0.05)
SHIRT = mat('shirt', '#66705c', 0.8)
MOUTH = mat('mouth', '#4c1418', 0.6)
TONGUE = mat('tongue', '#d9656b', 0.45, sss=0.3)
TEETH = mat('teeth', '#fffaf2', 0.25)
BROW = mat('brow', '#4b2b18', 0.7)
FRECK = mat('freckle', '#c88762', 0.6)

root = empty('Cub', (0, 0, 0))
head = empty('Head', (0, 0, 1.5), root)

# ---------------------------------------------------------------- one sculpted head
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1)
H = bpy.context.object
bm = bmesh.new(); bm.from_mesh(H.data)
for v in bm.verts:
    x, y, z = v.co
    front = max(0.0, -y)
    r = 1.0
    r += 0.05 * max(0, z)                                         # rounder, bigger cranium
    r += 0.13 * math.exp(-((z + 0.38) ** 2) / 0.05) * (abs(x) ** 0.8) * front * 1.6   # chubby cheeks
    r -= 0.07 * max(0, -z - 0.55) * (1 - abs(x))                  # softer chin
    r -= 0.04 * front * math.exp(-((z - 0.05) ** 2) / 0.02) * (1 - abs(x))  # slight eye-line plane
    v.co = Vector((x * 0.6 * r, y * 0.56 * r, z * 0.62 * r))
bm.to_mesh(H.data); bm.free()
finish(H, SKIN, sub=1, parent=head); H.location = (0, 0, 0)


def face_y(x, z):
    """front surface of the head at (x, z), in head space"""
    best = 0
    for v in H.data.vertices:
        pass
    return None


# sample the front surface once into a small lookup (ray cast)
deps = bpy.context.evaluated_depsgraph_get()
bpy.context.view_layer.update()


def surf(x, z):
    hit, loc, n, i = H.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
    return loc.y if hit else -0.5


for s in (-1, 1):
    sphere((s * 0.585, 0.02, -0.05), (0.1, 0.07, 0.15), SKIN, head)          # ears
    sphere((s * 0.6, -0.01, -0.05), (0.05, 0.05, 0.09), BLUSH, head)
    cx, cz = s * 0.31, -0.24
    sphere((cx, surf(cx, cz) + 0.012, cz), (0.1, 0.02, 0.06), BLUSH, head)  # rosy cheeks
sphere((0, surf(0, -0.06) - 0.035, -0.06), (0.07, 0.065, 0.055), SKIN, head)  # button nose

# eyes
lids = []
for s in (-1, 1):
    ex, ez = s * 0.205, 0.09
    ys = surf(ex, ez)
    sphere((ex, ys + 0.07, ez), (0.135, 0.1, 0.15), WHITE, head)
    look = Vector((0.018, 0, 0.03))
    sphere((ex + look.x, ys - 0.02, ez + look.z), (0.085, 0.02, 0.092), IRIS, head)
    sphere((ex + look.x, ys - 0.032, ez + look.z), (0.045, 0.01, 0.05), PUPIL, head)
    sphere((ex + look.x + 0.035, ys - 0.045, ez + look.z + 0.045), (0.022, 0.006, 0.022), SPEC, head, sub=0, seg=16)
    sphere((ex + look.x - 0.03, ys - 0.045, ez + look.z - 0.03), (0.01, 0.004, 0.01), SPEC, head, sub=0, seg=12)
    lp = empty('lid', (ex, ys + 0.07, ez + 0.155), head)
    lid = sphere((0, 0, -0.155), (0.142, 0.106, 0.157), SKIN, lp); lid.location = (0, -0.004, -0.155)
    lp.scale = (1, 1, 0.08)
    lids.append(lp)
    # brows: arched, above the frames
    pts = [Vector((ex - s * 0.11, ys + 0.03, ez + 0.25)), Vector((ex, ys + 0.0, ez + 0.3)), Vector((ex + s * 0.11, ys + 0.04, ez + 0.27))]
    tube(pts, 0.022, BROW, head, taper=(0.7, 1.0, 0.6))
    # freckles over nose and cheeks
    for k in range(7):
        fx = s * (0.07 + rnd.random() * 0.2); fz = -0.05 - rnd.random() * 0.12
        sphere((fx, surf(fx, fz) - 0.002, fz), (0.008, 0.003, 0.008), FRECK, head, sub=0, seg=10)

# glasses: round frames with clear lenses, sitting on the nose
gy = surf(0, 0.09) - 0.11
for s in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.175, minor_radius=0.019, major_segments=72, minor_segments=16, location=(s * 0.215, gy, 0.09), rotation=(math.pi / 2, 0, 0))
    finish(bpy.context.object, FRAME, parent=head)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.17, fill_type='NGON', location=(s * 0.215, gy + 0.004, 0.09), rotation=(math.pi / 2, 0, 0))
    finish(bpy.context.object, LENS, parent=head)
    tube([Vector((s * 0.39, gy + 0.01, 0.1)), Vector((s * 0.56, -0.2, 0.12)), Vector((s * 0.6, 0.05, 0.08))], 0.014, FRAME, head)
tube([Vector((-0.045, gy, 0.12)), Vector((0, gy - 0.015, 0.135)), Vector((0.045, gy, 0.12))], 0.016, FRAME, head)

# open smile: a D-shaped cavity with tongue and upper teeth
mp = empty('mouth', (0, surf(0, -0.27) + 0.03, -0.27), head)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1)
mo = bpy.context.object
bm = bmesh.new(); bm.from_mesh(mo.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.25], context='VERTS')
for v in bm.verts:
    v.co.z -= 0.25
    v.co.x *= 1.0 + 0.25 * max(0, v.co.z + 0.3)                   # wider at the top: a grin
bm.to_mesh(mo.data); bm.free()
mo.scale = (0.12, 0.06, 0.1)
finish(mo, MOUTH, parent=mp); mo.location = (0, 0, 0.012)
sphere((0, -0.012, -0.055), (0.075, 0.035, 0.03), TONGUE, mp)
sphere((0, -0.03, -0.005), (0.085, 0.02, 0.018), TEETH, mp)
tube([Vector((-0.15, -0.035, 0.03)), Vector((0, -0.045, 0.0)), Vector((0.15, -0.035, 0.03))], 0.012, SKIN, mp)  # upper lip line softener

# ---------------------------------------------------------------- hair: metaball mass + displacement + curls
mb = bpy.data.metaballs.new('hairball'); mb.resolution = 0.03; mb.render_resolution = 0.02
hm = bpy.data.objects.new('HairMass', mb); col.objects.link(hm); hm.parent = head
for i in range(260):
    th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(0.0, 1.35)
    x = 0.6 * math.sin(ph) * math.cos(th); y = 0.56 * math.sin(ph) * math.sin(th); z = 0.62 * math.cos(ph)
    if y < -0.2 and z < 0.5: continue                # face and forehead stay clear
    if z < 0.12 and abs(x) > 0.45 and y < 0.2: continue   # ears visible
    el = mb.elements.new(); el.co = (x * 1.07, y * 1.07 + 0.03, z * 1.05 + 0.04)
    el.radius = rnd.uniform(0.12, 0.2); el.stiffness = 2.2
# side-swept fringe falling onto the forehead
for i in range(14):
    t = i / 13
    el = mb.elements.new()
    el.co = (-0.45 + 0.9 * t, -0.4 + 0.05 * math.sin(t * math.pi), 0.5 + 0.12 * math.sin(t * math.pi * 1.2) - 0.08 * t)
    el.radius = 0.15 + 0.04 * math.sin(t * 7); el.stiffness = 2.2
hm.data.materials.append(HAIR)
bpy.context.view_layer.objects.active = hm
hm.select_set(True)
bpy.ops.object.convert(target='MESH')
hm = bpy.context.object
tex = bpy.data.textures.new('curls', 'VORONOI'); tex.noise_scale = 0.07; tex.distance_metric = 'DISTANCE'
d = hm.modifiers.new('curl', 'DISPLACE'); d.texture = tex; d.strength = 0.045; d.mid_level = 0.6
md = hm.modifiers.new('sub', 'SUBSURF'); md.levels = 1; md.render_levels = 1
for p in hm.data.polygons: p.use_smooth = True
# springy curls poking out of the mass
for i in range(60):
    th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(0.15, 1.3)
    base = Vector((0.66 * math.sin(ph) * math.cos(th), 0.62 * math.sin(ph) * math.sin(th) + 0.03, 0.68 * math.cos(ph) + 0.04))
    if base.y < -0.2 and base.z < 0.5: continue
    if base.z < 0.12 and abs(base.x) > 0.45 and base.y < 0.2: continue
    nrm = base.normalized(); side = nrm.cross(Vector((0, 0, 1))).normalized()
    pts = []
    for k in range(7):
        a = k * 1.3
        pts.append(base + nrm * (0.018 * k) + side * 0.035 * math.cos(a) + nrm.cross(side) * 0.035 * math.sin(a))
    tube(pts, 0.022, HAIR, head, taper=[1.0 - k * 0.11 for k in range(7)])

# ---------------------------------------------------------------- body
body = empty('Body', (0, 0, 0), root)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1, location=(0, 0.02, 0.45))
T = bpy.context.object
bm = bmesh.new(); bm.from_mesh(T.data)
for v in bm.verts:
    v.co.x *= 0.42 * (1 - 0.25 * max(0, v.co.z)); v.co.y *= 0.3; v.co.z *= 0.62
bm.to_mesh(T.data); bm.free()
finish(T, COAT, sub=1, parent=body)
sphere((0, -0.03, 1.02), (0.13, 0.11, 0.12), SKIN, body)                     # neck
sphere((0, -0.22, 0.88), (0.13, 0.07, 0.12), SHIRT, body)                    # shirt V
for s in (-1, 1):
    sphere((s * 0.11, -0.17, 0.99), (0.11, 0.05, 0.05), SHIRT, body, rot=(0, s * 0.5, s * 0.4))   # shirt collar
    sphere((s * 0.15, -0.26, 0.8), (0.09, 0.035, 0.2), COAT, body, rot=(0.15, 0, s * 0.38))      # lapels
    sphere((s * 0.2, -0.16, 0.95), (0.14, 0.06, 0.06), COAT, body, rot=(0, s * 0.35, s * 0.3))   # coat collar
for z in (0.62, 0.4):
    sphere((0.0, -0.3, z), (0.025, 0.01, 0.025), mat('btn', '#ddd6ca', 0.3), body, sub=0, seg=16)


def hand(c, side, grip=False, parent=None):
    g = empty('hand', c, parent)
    sphere((0, 0, 0), (0.085, 0.07, 0.09), SKIN, g)
    for k in range(4):
        ang = (k - 1.5) * 0.28
        p0 = Vector((math.sin(ang) * 0.06, -0.03, 0.06 + 0.01 * abs(k - 1.5)))
        p1 = p0 + Vector((math.sin(ang) * 0.02, -0.07 if grip else -0.02, 0.05 if not grip else 0.0))
        p2 = p1 + Vector((0, -0.01 if grip else -0.01, 0.04 if not grip else -0.05))
        tube([p0, p1, p2], 0.022, SKIN, g)
    tube([Vector((side * 0.06, -0.03, -0.01)), Vector((side * 0.09, -0.08, 0.02)), Vector((side * 0.07, -0.12, 0.05))], 0.024, SKIN, g)
    return g


# left arm resting forward on the table, right arm raised with the test tube
tube([Vector((-0.34, 0.0, 0.85)), Vector((-0.46, -0.12, 0.55)), Vector((-0.36, -0.38, 0.33)), Vector((-0.22, -0.5, 0.28))], 0.085, COAT, body, taper=(1.15, 1.0, 0.95, 0.85))
hand((-0.18, -0.58, 0.28), -1, False, body).rotation_euler = (1.4, 0, 0.3)
tube([Vector((0.34, 0.0, 0.85)), Vector((0.55, -0.12, 0.7)), Vector((0.62, -0.32, 0.95)), Vector((0.58, -0.4, 1.12))], 0.085, COAT, body, taper=(1.15, 1.0, 0.95, 0.85))
rh = hand((0.57, -0.46, 1.2), 1, True, body); rh.rotation_euler = (0.2, 0, -0.2)

TUBEG = mat('tubeglass', '#eaf3ff', 0.0, transm=1.0, coat=1.0)
LIQ = mat('liquid', '#ffd84d', 0.2, emit='#ffc933', estr=25)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.06, depth=0.8, location=(0.6, -0.5, 1.42), rotation=(0, -0.1, 0))
finish(bpy.context.object, TUBEG, parent=body)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.052, depth=0.55, location=(0.61, -0.5, 1.32), rotation=(0, -0.1, 0))
finish(bpy.context.object, LIQ, parent=body)
BUB = mat('bubble', '#f4f8ff', 0.0, transm=1.0, coat=1.0, emit='#fff1c8', estr=0.4)
for i in range(11):
    r = rnd.uniform(0.035, 0.085)
    sphere((0.56 + rnd.uniform(-0.1, 0.12), -0.5 + rnd.uniform(-0.05, 0.05), 1.84 + rnd.uniform(0, 0.28)), (r, r, r), BUB, body, seg=24)

# ---------------------------------------------------------------- lab set
WALL = mat('wall', '#2b3b4d', 0.85)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4.5, 3), rotation=(math.pi / 2, 0, 0)); finish(bpy.context.object, WALL)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.75, 0.12)); t = bpy.context.object; t.scale = (5, 1.3, 0.08)
finish(t, mat('table', '#ece2d2', 0.3, coat=0.3))
for z in (1.4, 2.4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 3.6, z)); s_ = bpy.context.object; s_.scale = (7, 0.45, 0.05)
    finish(s_, mat('shelf', '#bdb6ad', 0.6))
cols = ['#8a4dff', '#2fd17a', '#ff5a3c', '#2fb4ff', '#ffd34a', '#ff6fb1']
for i in range(20):
    z = 1.4 if i < 10 else 2.4; x = -3.2 + (i % 10) * 0.7 + rnd.uniform(-0.1, 0.1); h = rnd.uniform(0.3, 0.6); c = cols[i % 6]
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rnd.uniform(0.08, 0.15), depth=h, location=(x, 3.6, z + h / 2 + 0.03))
    finish(bpy.context.object, mat(f'b{i}', c, 0.1, emit=c, estr=2.0, transm=0.3))
for x, c, r in ((-1.15, '#8a4dff', 0.22), (-0.85, '#2fd17a', 0.15), (1.1, '#ff5a3c', 0.12), (1.33, '#2fb4ff', 0.12), (1.6, '#ff9a3c', 0.24)):
    sphere((x, -0.95, 0.2 + r), (r, r, r * 1.1), mat('f' + c, c, 0.05, emit=c, estr=3.0, transm=0.5))
for k, c in enumerate(('#a83a2f', '#3d6e5a', '#c9a56a', '#2f4f7a')):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.5, -0.55, 0.22 + 0.11 * k)); bk = bpy.context.object
    bk.scale = (0.7, 0.5, 0.1); bk.rotation_euler = (0, 0, rnd.uniform(-0.15, 0.15)); finish(bk, mat('bk' + c, c, 0.6))
for loc, r, c, ring in (((-1.5, 2.0, 3.0), 0.5, '#3f8fd6', True), ((1.7, 2.2, 3.0), 0.55, '#ff8a2a', True), ((0.5, 2.8, 3.6), 0.28, '#c96a3a', False)):
    sphere(loc, (r, r, r), mat('p' + c, c, 0.6, emit=c, estr=1.6))
    if ring:
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.6, minor_radius=r * 0.05, location=loc, rotation=(1.2, 0.2, 0.3))
        finish(bpy.context.object, mat('r' + c, '#e8c27a', 0.4, emit='#e8c27a', estr=1.2))
SPK = mat('spark', '#ffd08a', 0.5, emit='#ffc070', estr=30)
for i in range(40):
    sphere((rnd.uniform(-2.5, 2.5), rnd.uniform(0.5, 3.5), rnd.uniform(0.6, 3.8)), (0.01,) * 3, SPK, sub=0, seg=8)

# ---------------------------------------------------------------- light and camera
def area(loc, rot, energy, color, size):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new('a', d); o.location = loc; o.rotation_euler = rot; col.objects.link(o); return o

area((-2.0, -3.0, 3.0), (math.radians(60), 0, math.radians(-35)), 520, (1.0, 0.86, 0.72), 2.5)   # warm key
area((2.2, 1.6, 2.8), (math.radians(-65), math.radians(25), math.radians(140)), 650, (0.7, 0.58, 1.0), 2.0)  # violet rim
area((2.4, -3.0, 1.6), (math.radians(72), 0, math.radians(40)), 120, (0.75, 0.85, 1.0), 3.0)   # cool fill
pl = bpy.data.lights.new('glow', 'POINT'); pl.energy = 45; pl.color = (1.0, 0.8, 0.35)
plo = bpy.data.objects.new('glow', pl); plo.location = (0.62, -0.75, 1.45); col.objects.link(plo)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#1e2c3c'), 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.5

camd = bpy.data.cameras.new('cam'); camd.lens = 52
camd.dof.use_dof = True; camd.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new('cam', camd); col.objects.link(cam); sc.camera = cam
cam.location = (0.1, -3.9, 1.6)
tgt = empty('tgt', (0.12, 0, 1.3))
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
camd.dof.focus_object = empty('focus', (0, -0.55, 1.55))

head.rotation_euler = (math.radians(-4), math.radians(-6), math.radians(9))

r = sc.render; r.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
r.filepath = OUT
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
if __name__ == '__main__' and '--no-render' not in sys.argv:
    bpy.ops.render.render(write_still=True); print('rendered', OUT)

"""CuriousCub8 video 1: The Hedgehog's Heart Secret (45 s, 30 fps, 1350 frames).

Scenes (seconds):  1 walk to the nest 0-7 | 2 curl up and fall asleep 7-15 |
3 the heart slows down 15-27 | 4 the energy-saving trick 27-37 | 5 spring wake-up 37-45

Usage (Blender's Python or bpy module):
  python video01_hedgehog.py <out_dir> [--engine CYCLES|EEVEE] [--scale 100] [--samples 128]
                             [--frames a-b] [--step n] [--save file.blend] [--gpu]
"""
import bpy, sys, os, math, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib.mats import mat, empty, heart_mesh, sphere, tube, srgb
from lib.hedgehog import build_hedgehog
from lib import forest as F
from mathutils import Vector
from bpy_extras import anim_utils


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, 'fcurves'):
        return ad.action.fcurves
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return cb.fcurves if cb else []

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--engine', default='CYCLES'); ap.add_argument('--scale', type=int, default=100)
ap.add_argument('--samples', type=int, default=128); ap.add_argument('--frames', default='1-1350'); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--save', default=''); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--norender', action='store_true')
A = ap.parse_args(argv)

FPS = 30
S = lambda sec: int(round(sec * FPS)) + 1          # second -> frame
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, 1350


def key(obj, path, frame, value, interp='BEZIER'):
    setattr(obj, path, value) if not isinstance(value, (tuple, list)) else setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame)
    if obj.animation_data and obj.animation_data.action:
        for fc in fcurves(obj):
            for kp in fc.keyframe_points:
                if kp.co.x == frame:
                    kp.interpolation = interp


def socket_key(node_input, frame, value):
    node_input.default_value = value
    node_input.keyframe_insert('default_value', frame=frame)


# ---------------------------------------------------------------- world
F.snow_ground(col)
trees = F.forest(col, clear=2.4, n=40)
nest = F.leaf_nest(col, center=(0, 0.1, 0))
F.lantern(col, (0.85, -0.85, 0.05))
L = F.night_lighting(col, lantern_at=(0.85, -0.85, 0.22))
F.snowfall(col, count=700, area=(-6, 6, -5, 8), frames=(1, 1350))

pip = build_hedgehog(col)
root, body, head = pip['root'], pip['body'], pip['head']

def eyes(frame, awake):
    for ch in pip['awake'].children:
        ch.hide_render = not awake; ch.keyframe_insert('hide_render', frame=frame)
    for ch in pip['sleep'].children:
        ch.hide_render = awake; ch.keyframe_insert('hide_render', frame=frame)

# ---------------------------------------------------------------- scene 1: walk through the forest to the nest (0-7 s)
path = [(-2.6, -1.8), (-1.9, -1.4), (-1.2, -0.9), (-0.6, -0.45), (-0.15, -0.1), (0.0, 0.05)]
eyes(1, True)
for i, (x, y) in enumerate(path):
    f = 1 + i * 30
    root.location = (x, y, 0.06); root.keyframe_insert('location', frame=f)
    if i < len(path) - 1:
        nx, ny = path[i + 1]
        root.rotation_euler = (0, 0, math.atan2(nx - x, -(ny - y)))
        root.keyframe_insert('rotation_euler', frame=f)
# little waddle: body bob and sway while walking
for f in range(1, 152, 5):
    ph = (f - 1) / 10 * math.pi
    body.location = (0.03 * math.sin(ph), 0, 0.04 * abs(math.sin(ph))); body.keyframe_insert('location', frame=f)
    body.rotation_euler = (0, 0.06 * math.sin(ph), 0); body.keyframe_insert('rotation_euler', frame=f)
body.location = (0, 0, 0); body.keyframe_insert('location', frame=160)
body.rotation_euler = (0, 0, 0); body.keyframe_insert('rotation_euler', frame=160)
# arrives, turns to the camera, looks up curiously
root.rotation_euler = (0, 0, math.radians(-10)); root.keyframe_insert('rotation_euler', frame=175)
head.rotation_euler = (0, 0, 0); head.keyframe_insert('rotation_euler', frame=150)
head.rotation_euler = (math.radians(-14), 0, math.radians(12)); head.keyframe_insert('rotation_euler', frame=185)
head.rotation_euler = (math.radians(-8), 0, math.radians(-6)); head.keyframe_insert('rotation_euler', frame=210)

# ---------------------------------------------------------------- scene 2: curl up and fall asleep (7-15 s)
S2 = S(7)
head.rotation_euler = (math.radians(-8), 0, math.radians(-6)); head.keyframe_insert('rotation_euler', frame=S2 + 40)
head.rotation_euler = (math.radians(14), 0, math.radians(6)); head.keyframe_insert('rotation_euler', frame=S2 + 90)
body.scale = (1, 1, 1); body.keyframe_insert('scale', frame=S2 + 30)
body.scale = (1.06, 1.04, 0.88); body.keyframe_insert('scale', frame=S2 + 80)          # snuggles down
pip['mouth'].scale = (1, 1, 1); pip['mouth'].keyframe_insert('scale', frame=S2 + 60)   # a big yawn
pip['mouth'].scale = (1.3, 1, 3.5); pip['mouth'].keyframe_insert('scale', frame=S2 + 75)
pip['mouth'].scale = (1, 1, 1); pip['mouth'].keyframe_insert('scale', frame=S2 + 100)
eyes(S2 + 105, False)
# leaves rustle as he settles
for k, lf in enumerate([c for c in nest.children][:40]):
    r0 = tuple(lf.rotation_euler)
    for f, d in ((S2 + 60, 0), (S2 + 75 + k % 6, 0.25), (S2 + 95 + k % 6, 0)):
        lf.rotation_euler = (r0[0] + d, r0[1] - d * 0.5, r0[2]); lf.keyframe_insert('rotation_euler', frame=f)
# breathing from here on: slow, and slower still once hibernating
f = S2 + 100; period = 70
while f < S(37):
    for k, ph in enumerate((0, 0.5)):
        s = 1 + (0.025 if ph == 0 else 0) * (1 if f < S(15) else 0.6)
        body.scale = (1.06 * s, 1.04 * s, 0.88 * (1 + (s - 1) * 1.4)); body.keyframe_insert('scale', frame=int(f + ph * period))
    f += period
    if f > S(15): period = 120          # breathing slows down in hibernation

# ---------------------------------------------------------------- scene 3: the heart slows down (15-27 s)
HEART = mat('heart', '#e3132f', 0.3, emit='#ff1235', estr=1.5, coat=0.8)
VESSEL = mat('vessel', '#c21d3a', 0.35, emit='#ff3b5c', estr=0.8, coat=0.5)
hp = empty('HeartPivot', (0.0, -0.35, 1.5))
heart = heart_mesh('Heart', HEART); heart.parent = hp
heart.rotation_euler = (math.pi / 2, 0, 0); heart.scale = (0.24,) * 3
for s in (-1, 1):   # two simple vessels on top: simplified anatomy, still friendly
    tube([Vector((s * 0.06, 0, 0.12)), Vector((s * 0.1, 0, 0.3)), Vector((s * 0.2, 0, 0.36))], 0.035, VESSEL, hp)
RING = mat('ring', '#ff8fa3', 0.5, emit='#ff6f8a', estr=0.0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.014, rotation=(math.pi / 2, 0, 0))
ring = bpy.context.object; ring.parent = hp; ring.data.materials.append(RING)
hp.scale = (0, 0, 0); hp.keyframe_insert('scale', frame=S(15))
hp.scale = (1, 1, 1); hp.keyframe_insert('scale', frame=S(15) + 18)
heart_emis = HEART.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
ring_emis = RING.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
# beats: fast at first (awake rate), then slowing down to a sleepy few beats
t, beats = S(15) + 20, []
interval = 9.0
while t < S(37) - 10:
    beats.append(int(t))
    interval = min(interval * 1.18, 75)      # the gap between beats keeps growing
    t += interval
for b in beats:
    for df, s, e, rs, re in ((0, 1.0, 1.5, 0.7, 3.0), (3, 1.22, 5.0, 0.9, 2.5), (8, 1.0, 1.5, 1.6, 0.0)):
        hp.scale = (s,) * 3; hp.keyframe_insert('scale', frame=b + df)
        socket_key(heart_emis, b + df, e)
        ring.scale = (rs,) * 3; ring.keyframe_insert('scale', frame=b + df)
        socket_key(ring_emis, b + df, re)
hp.scale = (1,) * 3; hp.keyframe_insert('scale', frame=S(37) - 8)
hp.scale = (0,) * 3; hp.keyframe_insert('scale', frame=S(37))

# thermometer beside the nest: warm red drops to cool blue
TH_GLASS = mat('th_glass', '#eef5ff', 0.05, transm=0.9, coat=1.0)
TH_LIQ = mat('th_liq', '#ff3b30', 0.3, emit='#ff3b30', estr=1.5)
th = empty('Thermo', (-0.95, -0.55, 0.0))
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.07, depth=0.9, location=(0, 0, 0.6)); g = bpy.context.object; g.parent = th; g.data.materials.append(TH_GLASS)
sphere((0, 0, 0.13), (0.11,) * 3, TH_LIQ, th)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=1.0, location=(0, 0, 0.15)); lq = bpy.context.object; lq.parent = th; lq.data.materials.append(TH_LIQ)
lq.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.5)))     # grow from the bottom
th.scale = (0,) * 3; th.keyframe_insert('scale', frame=S(20))
th.scale = (1,) * 3; th.keyframe_insert('scale', frame=S(20) + 15)
lq.scale = (1, 1, 0.8); lq.keyframe_insert('scale', frame=S(21))
lq.scale = (1, 1, 0.15); lq.keyframe_insert('scale', frame=S(26))
liq_col = TH_LIQ.node_tree.nodes['Principled BSDF']
for fr, c in ((S(21), '#ff3b30'), (S(26), '#3aa0ff')):
    socket_key(liq_col.inputs['Base Color'], fr, (*srgb(c), 1)); socket_key(liq_col.inputs['Emission Color'], fr, (*srgb(c), 1))
th.scale = (1,) * 3; th.keyframe_insert('scale', frame=S(27) + 5)
th.scale = (0,) * 3; th.keyframe_insert('scale', frame=S(27) + 18)

# sleepy breath puffs: they come slower and slower
PUFF = mat('puff', '#ffffff', 0.9, emit='#dfe9ff', estr=0.4)
for k, fr in enumerate((S(16), S(18.5), S(22), S(26.5))):
    pf = sphere((0.05, -0.85, 0.35), (0.07, 0.07, 0.06), PUFF, None, sub=1, seg=16)
    pf.scale = (0,) * 3; pf.keyframe_insert('scale', frame=fr)
    pf.scale = (1, 1, 1); pf.location = (0.05, -0.95, 0.42); pf.keyframe_insert('scale', frame=fr + 10); pf.keyframe_insert('location', frame=fr + 10)
    pf.scale = (0,) * 3; pf.location = (0.1, -1.15, 0.6); pf.keyframe_insert('scale', frame=fr + 40); pf.keyframe_insert('location', frame=fr + 40)

# ---------------------------------------------------------------- scene 4: the energy-saving trick (27-37 s)
# a playful energy meter: a chunky battery whose level drains far more slowly than a normal day
BATT = mat('batt', '#2c3e66', 0.35, coat=0.6)
LVL = mat('lvl', '#53e06b', 0.3, emit='#53e06b', estr=2.0)
GLASSB = mat('battglass', '#e8f2ff', 0.05, transm=0.85, coat=1.0)
bt = empty('Battery', (1.15, -0.35, 0.05))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.6)); c = bpy.context.object; c.scale = (0.42, 0.3, 1.0); c.parent = bt; c.data.materials.append(GLASSB)
m = c.modifiers.new('bev', 'BEVEL'); m.width = 0.08; m.segments = 6
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.15)); c = bpy.context.object; c.scale = (0.16, 0.14, 0.1); c.parent = bt; c.data.materials.append(BATT)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.15)); lv = bpy.context.object; lv.scale = (0.34, 0.22, 0.85); lv.parent = bt; lv.data.materials.append(LVL)
lv.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.5)))
bt.scale = (0,) * 3; bt.keyframe_insert('scale', frame=S(27))
bt.scale = (1,) * 3; bt.keyframe_insert('scale', frame=S(27) + 15)
# "energy use" arrow from the battery: thick and fast at first, then a tiny trickle
lv.scale = (1, 1, 1.0); lv.keyframe_insert('scale', frame=S(28))
lv.scale = (1, 1, 0.78); lv.keyframe_insert('scale', frame=S(30))       # awake: drains fast
lv.scale = (1, 1, 0.74); lv.keyframe_insert('scale', frame=S(36))       # asleep: barely moves
lvl_bsdf = LVL.node_tree.nodes['Principled BSDF']
bt.scale = (1,) * 3; bt.keyframe_insert('scale', frame=S(36.5))
bt.scale = (0,) * 3; bt.keyframe_insert('scale', frame=S(37))
# snow quietly piles up on the nest
cap = [c for c in nest.children if c.name.startswith('Sphere') and c.scale.z > 0.3]
for c_ in cap:
    z0 = c_.scale.z
    c_.scale.z = z0; c_.keyframe_insert('scale', frame=S(27))
    c_.scale.z = z0 * 1.25; c_.keyframe_insert('scale', frame=S(36))

# ---------------------------------------------------------------- scene 5: spring wake-up (37-45 s)
S5 = S(37)
snow_m = bpy.data.materials['snow'].node_tree.nodes['Principled BSDF']
socket_key(snow_m.inputs['Base Color'], S5, (*srgb('#e9f0fb'), 1))
socket_key(snow_m.inputs['Base Color'], S5 + 45, (*srgb('#8fd16a'), 1))          # meadow returns
for t_ in trees:
    for ch in t_.children:
        if ch.active_material and ch.active_material.name == 'snow_tree':
            sx = tuple(ch.scale)
            ch.scale = sx; ch.keyframe_insert('scale', frame=S5)
            ch.scale = (sx[0] * 0.9, sx[1] * 0.9, sx[2] * 0.15); ch.keyframe_insert('scale', frame=S5 + 50)
# flowers pop up around the nest
import random
rnd = random.Random(5)
FL = ['#ff6fa8', '#ffd34a', '#ffffff', '#9a7bff', '#ff8a3d']
for i in range(26):
    a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.9, 2.2)
    fl = empty('flower', (math.cos(a) * r, math.sin(a) * r - 0.2, 0.0))
    tube([Vector((0, 0, 0)), Vector((0, 0, 0.12)), Vector((0.01, 0, 0.22))], 0.012, mat('stem', '#3f9e4a', 0.6), fl)
    pm = mat('petal' + FL[i % 5], FL[i % 5], 0.5, sss=0.2)
    for p in range(5):
        pa = p / 5 * 2 * math.pi
        sphere((math.cos(pa) * 0.045, math.sin(pa) * 0.045, 0.23), (0.04, 0.03, 0.012), pm, fl, sub=1, seg=12)
    sphere((0, 0, 0.235), (0.025,) * 3, mat('fcenter', '#ffb02e', 0.5), fl, sub=1, seg=12)
    fl.scale = (0,) * 3; fl.keyframe_insert('scale', frame=S5 + 20 + i * 2)
    fl.scale = (1.4,) * 3; fl.keyframe_insert('scale', frame=S5 + 34 + i * 2)
# daylight returns: warm sun, bright sky
sun = L['moon'].data
sun.energy = 1.1; sun.keyframe_insert('energy', frame=S5)
sun.energy = 4.5; sun.keyframe_insert('energy', frame=S5 + 45)
sun.color = srgb('#9fb8ff'); sun.keyframe_insert('color', frame=S5)
sun.color = srgb('#fff0d0'); sun.keyframe_insert('color', frame=S5 + 45)
ramp = [n for n in L['world'].node_tree.nodes if n.type == 'VALTORGB'][0]
for el, c0, c1 in ((ramp.color_ramp.elements[0], '#24365e', '#bfe3ff'), (ramp.color_ramp.elements[1], '#070b1c', '#4f9be8')):
    el.color = (*srgb(c0), 1); el.keyframe_insert('color', frame=S5)
    el.color = (*srgb(c1), 1); el.keyframe_insert('color', frame=S5 + 45)
bgs = L['world'].node_tree.nodes['Background'].inputs['Strength']
socket_key(bgs, S5, 0.55); socket_key(bgs, S5 + 45, 1.2)
# Pip wakes: stretches, opens his eyes and looks happily at us
eyes(S5 + 60, True)
body.scale = (1.06, 1.04, 0.88); body.keyframe_insert('scale', frame=S5 + 50)
body.scale = (0.96, 0.98, 1.12); body.keyframe_insert('scale', frame=S5 + 75)   # big stretch
body.scale = (1, 1, 1); body.keyframe_insert('scale', frame=S5 + 95)
head.rotation_euler = (math.radians(14), 0, math.radians(6)); head.keyframe_insert('rotation_euler', frame=S5 + 55)
head.rotation_euler = (math.radians(-12), 0, math.radians(-4)); head.keyframe_insert('rotation_euler', frame=S5 + 85)
head.rotation_euler = (math.radians(-10), 0, math.radians(8)); head.keyframe_insert('rotation_euler', frame=S5 + 150)
pip['mouth'].scale = (1.6, 1, 2.0); pip['mouth'].keyframe_insert('scale', frame=S5 + 95)       # happy open smile
root.rotation_euler = (0, 0, math.radians(-10)); root.keyframe_insert('rotation_euler', frame=S5 + 60)
root.rotation_euler = (0, 0, math.radians(0)); root.keyframe_insert('rotation_euler', frame=S5 + 90)
for f in range(S5 + 110, 1351, 12):                        # a happy little hop
    root.location.z = 0.06 + (0.08 if (f // 12) % 2 else 0); root.keyframe_insert('location', frame=f)

# ---------------------------------------------------------------- camera: one continuous move per scene
camd = bpy.data.cameras.new('cam'); camd.lens = 40
camd.dof.use_dof = True; camd.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new('cam', camd); col.objects.link(cam); sc.camera = cam
tgt = empty('camTarget', (0, 0, 0.6))
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
foc = empty('focus', (0, -0.3, 0.5)); camd.dof.focus_object = foc
shots = [  # frame, camera position, look target, focus target, lens
    (1, (-1.2, -5.5, 1.6), (-2.3, -1.6, 0.4), (-2.6, -1.8, 0.4), 40),
    (150, (0.2, -4.2, 1.2), (-0.1, -0.2, 0.5), (0, -0.3, 0.5), 40),
    (210, (0.25, -2.4, 0.85), (0.0, -0.1, 0.55), (0, -0.45, 0.55), 45),       # close on the curious face
    (S(7) + 1, (1.6, -3.0, 1.5), (0, 0.1, 0.4), (0, -0.2, 0.4), 40),
    (S(15), (0.4, -1.9, 0.9), (0, 0.0, 0.45), (0, -0.3, 0.45), 45),           # into the nest
    (S(15) + 1, (0.0, -3.4, 1.3), (0.0, -0.2, 1.0), (0, -0.35, 1.3), 40),     # heart shot
    (S(27), (0.3, -2.8, 1.25), (0.0, -0.2, 0.95), (0, -0.35, 1.2), 42),
    (S(27) + 1, (-0.8, -3.6, 1.3), (0.4, -0.1, 0.7), (0.6, -0.3, 0.6), 38),   # battery shot
    (S(37), (-0.5, -3.1, 1.15), (0.4, -0.1, 0.65), (0.6, -0.3, 0.6), 38),
    (S(37) + 1, (0.0, -4.6, 2.2), (0, 0.4, 0.8), (0, -0.2, 0.5), 35),         # spring, wide
    (1350, (0.1, -2.3, 0.85), (0, -0.1, 0.55), (0, -0.45, 0.55), 45),         # happy close-up
]
for fr, pos, look, focus, lens in shots:
    cam.location = pos; cam.keyframe_insert('location', frame=fr)
    tgt.location = look; tgt.keyframe_insert('location', frame=fr)
    foc.location = focus; foc.keyframe_insert('location', frame=fr)
    camd.lens = lens; camd.keyframe_insert('lens', frame=fr)
# hard cuts between scenes: constant interpolation on the keys right before a cut
for ob in (cam, tgt, foc):
    for fc in fcurves(ob):
        pts = fc.keyframe_points
        for i in range(len(pts) - 1):
            if pts[i + 1].co.x - pts[i].co.x <= 1.5:
                pts[i].interpolation = 'CONSTANT'
for fc in fcurves(camd):
    for i in range(len(fc.keyframe_points) - 1):
        if fc.keyframe_points[i + 1].co.x - fc.keyframe_points[i].co.x <= 1.5:
            fc.keyframe_points[i].interpolation = 'CONSTANT'

# ---------------------------------------------------------------- render settings
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.scale
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
r.use_motion_blur = True
if A.engine == 'CYCLES':
    r.engine = 'CYCLES'; sc.cycles.samples = A.samples; sc.cycles.use_denoising = True
    if A.gpu:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for t_ in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try:
                prefs.compute_device_type = t_; prefs.get_devices()
                if any(d.type == t_ for d in prefs.devices):
                    for d in prefs.devices: d.use = d.type == t_
                    sc.cycles.device = 'GPU'; print('GPU:', t_); break
            except TypeError:
                continue
else:
    r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = A.samples
r.image_settings.file_format = 'PNG'

if A.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.save))
if not A.norender:
    import time
    a, b = [int(x) for x in A.frames.split('-')]
    os.makedirs(A.out, exist_ok=True)
    for f in range(a, b + 1, A.step):
        sc.frame_set(f); r.filepath = os.path.join(A.out, f'{f:04d}.png')
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f'frame {f}: {time.time() - t0:.1f}s', flush=True)

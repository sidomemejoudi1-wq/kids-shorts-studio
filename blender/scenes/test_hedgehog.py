"""Test project: Pip the hedgehog asleep in a snowy forest, his heart beating slowly.
Usage: python test_hedgehog.py <out_prefix> [engine EEVEE|CYCLES] [scale%] [frames a-b] [--save]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib.mats import mat, empty, heart_mesh, sphere
from lib.hedgehog import build_hedgehog, breathe
from lib import forest as F

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0] if args else '/tmp/hh_'
ENGINE = args[1] if len(args) > 1 else 'EEVEE'
SCALE = int(args[2]) if len(args) > 2 else 50
FR = [int(x) for x in (args[3] if len(args) > 3 else '1-1').split('-')]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
sc.render.fps = 30
sc.frame_start, sc.frame_end = FR

F.snow_ground(col)
F.forest(col, clear=2.2)
F.leaf_nest(col, center=(0, 0.1, 0))
F.lantern(col, (0.75, -0.75, 0.05))
lights = F.night_lighting(col, lantern_at=(0.75, -0.75, 0.2))
F.snowfall(col, frames=(1, 1350))

pip = build_hedgehog(col)
pip['root'].location = (0, 0.05, 0.08)
pip['root'].rotation_euler = (0, 0, math.radians(-12))
pip['head'].rotation_euler = (math.radians(12), 0, math.radians(8))
breathe(pip, (1, 400), period=75)

# the child-friendly heart: a glowing puffy heart above Pip that beats slowly,
# sending out soft rings with each beat
HEART = mat('heart', '#e8102f', 0.35, emit='#ff1235', estr=2.0, coat=0.6)
hp = empty('HeartPivot', (0.0, -0.1, 1.45))
heart = heart_mesh('Heart', HEART)
heart.parent = hp; heart.rotation_euler = (math.pi / 2, 0, 0); heart.scale = (0.22, 0.22, 0.22)
RING = mat('ring', '#ff8fa3', 0.5, emit='#ff6f8a', estr=3.0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.012, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
ring = bpy.context.object; ring.parent = hp; ring.data.materials.append(RING)

beat_every = 50   # a slow, sleepy heartbeat
for f in range(1, 401):
    ph = ((f - 1) % beat_every) / beat_every
    pulse = math.exp(-((ph - 0.05) ** 2) / 0.002) + 0.6 * math.exp(-((ph - 0.17) ** 2) / 0.002)
    if f % 2 == 1 or ph < 0.25:
        hp.scale = (1 + 0.18 * pulse,) * 3
        hp.keyframe_insert('scale', frame=f)
        ring.scale = (0.6 + 2.2 * ph,) * 3
        ring.keyframe_insert('scale', frame=f)
        HEART.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5 + 4 * pulse
        HEART.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        RING.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4 * max(0, 1 - ph * 1.4)
        RING.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
hp.location.z = 1.45
for f in (1, 400):
    hp.location.z = 1.45 + (0.05 if f > 1 else 0)
    hp.keyframe_insert('location', frame=f)

# camera: vertical, low and close, slowly pushing in
camd = bpy.data.cameras.new('cam'); camd.lens = 45
camd.dof.use_dof = True; camd.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new('cam', camd); col.objects.link(cam); sc.camera = cam
tgt = empty('camTarget', (0, 0, 0.7))
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
camd.dof.focus_object = empty('focus', (0, -0.3, 0.5))
cam.location = (0.35, -3.6, 1.1); cam.keyframe_insert('location', frame=1)
cam.location = (0.25, -3.0, 1.0); cam.keyframe_insert('location', frame=400)

r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
if ENGINE == 'CYCLES':
    r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
else:
    r.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = 32
    for attr, val in (('use_shadows', True), ('use_raytracing', True)):
        if hasattr(ee, attr): setattr(ee, attr, val)
    if hasattr(ee, 'use_bloom'): ee.use_bloom = True

if '--save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(__file__), '..', 'assets', 'test_hedgehog.blend'))

import time
for f in range(FR[0], FR[1] + 1):
    sc.frame_set(f)
    r.filepath = f'{OUT}{f:04d}.png'
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'frame {f}: {time.time() - t:.1f}s', flush=True)

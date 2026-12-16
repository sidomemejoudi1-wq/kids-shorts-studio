"""Pip the hedgehog: a soft, toy-like cartoon hedgehog for CuriousCub8.

build_hedgehog() returns a dict of control objects for animation:
  root      move/turn the whole hedgehog
  body      scale for breathing
  head      tilt the head
  sleep     group of closed sleeping eyes
  awake     group of open shiny eyes
  mouth     small smile (scale z to open it)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from .mats import mat, finish, sphere, empty, tube

FUR = '#f1d2a4'
SPINE = '#6e4127'
SPINE_TIP = '#b98758'


def _spine_coat(name, rx, ry, rz, center, density, rnd, front_cut, col):
    """Many small rounded cones on the back half of an ellipsoid, one mesh."""
    bm = bmesh.new()
    cone_src = bmesh.new()
    bmesh.ops.create_cone(cone_src, cap_ends=True, segments=7, radius1=0.04, radius2=0.006, depth=0.15)
    n_placed = 0
    for i in range(density):
        # uniform direction on the sphere
        u, v = rnd.random(), rnd.random()
        th = 2 * math.pi * u
        ph = math.acos(2 * v - 1)
        d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        p = Vector((d.x * rx, d.y * ry, d.z * rz))
        if not front_cut(p):
            continue
        n = Vector((d.x / rx, d.y / ry, d.z / rz)).normalized()
        direction = (n + Vector((0, 0.55, -0.1))).normalized()      # spines sweep back
        rot = Vector((0, 0, 1)).rotation_difference(direction).to_matrix().to_4x4()
        s = 0.75 + rnd.random() * 0.55
        m = Matrix.Translation(Vector(center) + p + direction * 0.08 * s) @ rot @ Matrix.Diagonal((s, s, s, 1))
        geom = bmesh.ops.duplicate(bm, geom=[]) if False else None
        tmp = cone_src.copy()
        bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
        me = bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
        n_placed += 1
    cone_src.free()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def build_hedgehog(col=None, seed=3, spines=2200):
    col = col or bpy.context.scene.collection
    rnd = random.Random(seed)
    FURM = mat('hh_fur', FUR, 0.55, sss=0.25, sheen=0.4)
    SPM = mat('hh_spine', SPINE, 0.7, coat=0.05, sheen=0.6)
    SPT = mat('hh_spine_tip', SPINE_TIP, 0.5)
    NOSE = mat('hh_nose', '#2a1d1d', 0.15, coat=1.0)
    EYE = mat('hh_eye', '#160f0c', 0.08, coat=1.0)
    SPEC = mat('hh_spec', '#ffffff', 0.1, emit='#ffffff', estr=6)
    LINE = mat('hh_line', '#3b2418', 0.6)
    BLUSH = mat('hh_blush', '#f2918a', 0.6, sss=0.3)
    MOUTH = mat('hh_mouth', '#c4505a', 0.5)

    root = empty('Pip', (0, 0, 0), col=col)
    body = empty('Pip_body', (0, 0, 0), root, col=col)

    # round body, cream belly and face
    b = sphere((0, 0.05, 0.4), (0.52, 0.56, 0.42), FURM, body, sub=2, seg=48, col=col)
    # spiny coat over the back and top, leaving the face and belly soft
    coat = _spine_coat('Pip_spines', 0.53, 0.57, 0.45, (0, 0.06, 0.42), spines, rnd,
                       lambda p: p.y > -0.18 - 0.45 * max(0, p.z) and p.z > -0.18, col)
    coat.data.materials.append(SPM)
    coat.parent = body
    # a soft brown under-layer so no fur shows between the spines
    shell = sphere((0, 0.1, 0.44), (0.5, 0.52, 0.42), SPM, body, sub=1, seg=40, col=col)

    head = empty('Pip_head', (0, -0.32, 0.36), body, col=col)
    # snout with a glossy button nose
    sphere((0, -0.22, -0.03), (0.19, 0.27, 0.15), FURM, head, sub=1, col=col)
    sphere((0, -0.48, -0.01), (0.065, 0.055, 0.055), NOSE, head, sub=1, col=col)
    sphere((0.02, -0.53, 0.02), (0.012, 0.006, 0.01), SPEC, head, sub=0, seg=12, col=col)
    for s in (-1, 1):
        sphere((s * 0.3, 0.05, 0.3), (0.085, 0.05, 0.08), FURM, head, col=col)        # ears
        sphere((s * 0.3, 0.02, 0.3), (0.05, 0.03, 0.05), BLUSH, head, col=col)
        sphere((s * 0.2, -0.24, 0.02), (0.075, 0.02, 0.045), BLUSH, head, col=col)    # cheeks

    sleep = empty('Pip_sleep_eyes', (0, 0, 0), head, col=col)
    awake = empty('Pip_awake_eyes', (0, 0, 0), head, col=col)
    for s in (-1, 1):
        ex = s * 0.16
        # closed eyes: gentle downward arcs
        tube([Vector((ex - 0.055, -0.27, 0.15)), Vector((ex, -0.3, 0.125)), Vector((ex + 0.055, -0.27, 0.15))], 0.012, LINE, sleep, col=col)
        # open eyes: glossy black with two highlights
        sphere((ex, -0.27, 0.14), (0.05, 0.035, 0.06), EYE, awake, sub=1, col=col)
        sphere((ex + 0.018, -0.3, 0.165), (0.014, 0.006, 0.014), SPEC, awake, sub=0, seg=12, col=col)
        sphere((ex - 0.012, -0.3, 0.12), (0.007, 0.004, 0.007), SPEC, awake, sub=0, seg=10, col=col)
    for ch in awake.children:
        ch.hide_render = ch.hide_viewport = True

    mouth = empty('Pip_mouth', (0, -0.36, -0.1), head, col=col)
    tube([Vector((-0.05, 0, 0.012)), Vector((0, -0.01, -0.012)), Vector((0.05, 0, 0.012))], 0.01, LINE, mouth, col=col)

    # little paws tucked in front, and feet
    for s in (-1, 1):
        sphere((s * 0.14, -0.45, 0.06), (0.085, 0.1, 0.06), FURM, body, col=col)
        sphere((s * 0.28, 0.25, 0.05), (0.09, 0.12, 0.06), FURM, body, col=col)
    return {'root': root, 'body': body, 'head': head, 'sleep': sleep, 'awake': awake, 'mouth': mouth}


def breathe(ctrl, frames, period=60, amount=0.025):
    """Slow sleepy breathing: the body swells and settles."""
    b = ctrl['body']
    for f in range(frames[0], frames[1] + 1, max(1, period // 4)):
        ph = math.sin((f - frames[0]) / period * 2 * math.pi)
        b.scale = (1 + amount * ph, 1 + amount * 0.5 * ph, 1 + amount * 1.3 * ph)
        b.keyframe_insert('scale', frame=f)

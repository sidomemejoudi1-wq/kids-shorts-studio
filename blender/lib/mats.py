"""Shared materials and small mesh helpers for CuriousCub8 Blender scenes."""
import bpy, math
from mathutils import Vector


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, hexc, rough=0.5, sss=0.0, emit=None, estr=0.0, transm=0.0, coat=0.0, alpha=1.0, sheen=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.3)
        b.inputs['Subsurface Scale'].default_value = 0.05
    if transm:
        b.inputs['Transmission Weight'].default_value = transm
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.08
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = (*srgb(emit), 1)
        b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    return m


def finish(o, m=None, sub=0, parent=None, smooth=True, col=None):
    if col is not None:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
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


def sphere(loc, scale, m, parent=None, sub=1, seg=32, rot=(0, 0, 0), col=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    return finish(o, m, sub, parent, col=col)


def empty(name, loc=(0, 0, 0), parent=None, col=None):
    o = bpy.data.objects.new(name, None)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def tube(points, radius, m, parent=None, taper=None, col=None, name='tube'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 5; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    if taper:
        for bp, r in zip(sp.bezier_points, taper):
            bp.radius = r
    o = bpy.data.objects.new(name, cu)
    (col or bpy.context.scene.collection).objects.link(o)
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def heart_mesh(name, m, col=None):
    """A puffy cartoon heart: a filled heart curve, extruded and bevelled."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = 0.12; cu.bevel_depth = 0.12; cu.bevel_resolution = 6
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3); sp.use_cyclic_u = True
    pts = [((0, -0.9), (-0.5, -0.45), (0.5, -0.45)),      # bottom tip
           ((-0.9, 0.25), (-0.95, -0.25), (-0.85, 0.85)),  # left lobe
           ((0, 0.35), (-0.3, 0.75), (0.3, 0.75)),         # top dip
           ((0.9, 0.25), (0.85, 0.85), (0.95, -0.25))]     # right lobe
    for bp, (co, hl, hr) in zip(sp.bezier_points, pts):
        bp.co = (*co, 0); bp.handle_left = (*hl, 0); bp.handle_right = (*hr, 0)
        bp.handle_left_type = bp.handle_right_type = 'FREE'
    sp.bezier_points[0].handle_left = (0.5, -0.45, 0); sp.bezier_points[0].handle_right = (-0.5, -0.45, 0)
    o = bpy.data.objects.new(name, cu)
    (col or bpy.context.scene.collection).objects.link(o)
    o.data.materials.append(m)
    return o

"""Cozy snowy night forest: soft snow mounds, puffy snow-laden trees, warm
lantern light against moonlit blue, falling snow and a leaf nest."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
from .mats import mat, finish, sphere, empty, srgb

SNOW = '#e9f0fb'


def snow_ground(col, size=40, seed=1):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=size)
    g = bpy.context.object; g.name = 'Ground'
    for v in g.data.vertices:
        x, y = v.co.x, v.co.y
        h = 0.35 * noise.noise(Vector((x * 0.18, y * 0.18, seed))) + 0.12 * noise.noise(Vector((x * 0.6, y * 0.6, seed + 3)))
        h += 0.02 * (x * x + max(0, y) * y) ** 0.5            # gently rising into the distance
        if (x * x + y * y) < 1.6:                               # flat spot for the nest
            h *= (x * x + y * y) / 1.6
        v.co.z = h
    finish(g, mat('snow', SNOW, 0.55, sss=0.25, sheen=0.3), col=col)
    return g


def snow_tree(loc, height, col, rnd):
    SNOWM = mat('snow_tree', SNOW, 0.6, sss=0.2, sheen=0.3)
    BARK = mat('bark', '#3a2a24', 0.8)
    NEEDLE = mat('needle', '#2c4f57', 0.8)
    t = empty('tree', loc, col=col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.12 * height / 4, depth=height * 0.6, location=(0, 0, height * 0.3))
    finish(bpy.context.object, BARK, parent=t, col=col)
    tiers = 5
    for k in range(tiers):
        f = k / (tiers - 1)
        z = height * (0.3 + 0.62 * f)
        r = height * (0.38 - 0.28 * f)
        # dark green underside and a fat cushion of snow on top
        sphere((0, 0, z - 0.05 * height), (r, r, r * 0.35), NEEDLE, t, sub=1, seg=20, col=col)
        sphere((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), z + 0.06 * height * 0.3), (r * 1.02, r * 1.0, r * 0.42), SNOWM, t, sub=2, seg=24, col=col)
        for j in range(3):                                   # drooping snow lumps on the rim
            a = rnd.uniform(0, 2 * math.pi)
            sphere((math.cos(a) * r * 0.85, math.sin(a) * r * 0.85, z - 0.02 * height), (r * 0.28,) * 3, SNOWM, t, sub=1, seg=16, col=col)
    sphere((0, 0, height * 0.97), (height * 0.08, height * 0.08, height * 0.1), SNOWM, t, sub=1, seg=16, col=col)
    t.rotation_euler.z = rnd.uniform(0, 6.28)
    return t


def snow_bush(loc, s, col):
    SNOWM = mat('snow_tree', SNOW, 0.6, sss=0.2, sheen=0.3)
    sphere(loc, (s, s * 0.9, s * 0.7), SNOWM, None, sub=2, seg=24, col=col)


def forest(col, seed=4, clear=2.5, n=34):
    rnd = random.Random(seed)
    trees = []
    for i in range(n):
        for _ in range(20):
            x = rnd.uniform(-9, 9); y = rnd.uniform(-2, 14)
            if math.hypot(x, y) > clear and not (abs(x) < 1.5 and y < 0):
                break
        trees.append(snow_tree((x, y, 0), rnd.uniform(2.4, 4.8), col, rnd))
    for i in range(14):
        x = rnd.uniform(-6, 6); y = rnd.uniform(-3, 8)
        if math.hypot(x, y) > 1.8:
            snow_bush((x, y, 0.05), rnd.uniform(0.3, 0.7), col)
    return trees


def leaf_nest(col, center=(0, 0.1, 0), radius=0.95, seed=2):
    rnd = random.Random(seed)
    cols = ['#c8642a', '#e08a3a', '#a84b26', '#d9a347', '#8c5a2b']
    nest = empty('Nest', center, col=col)
    for i in range(110):
        a = rnd.uniform(0, 2 * math.pi); r = radius * (0.65 + rnd.random() * 0.45)
        z = 0.05 + rnd.random() * 0.35 * (r / radius) ** 2
        m = mat('leaf' + cols[i % 5], cols[i % 5], 0.6, sheen=0.2)
        lf = sphere((math.cos(a) * r, math.sin(a) * r, z * 0.6), (0.1, 0.05, 0.015), m, nest, sub=1, seg=12, col=col)
        lf.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), a + rnd.uniform(-0.5, 0.5))
    # snow cap over the back of the nest
    sphere((0, 0.35, 0.35), (radius * 1.05, radius * 0.6, 0.35), mat('snow_tree', SNOW, 0.6, sss=0.2), nest, sub=2, seg=24, col=col)
    return nest


def snowfall(col, count=500, area=(-5, 5, -3, 6), top=6, seed=9, frames=(1, 1350)):
    """Falling flakes: an emitter with small sphere instances, deterministic."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((area[0] + area[1]) / 2, (area[2] + area[3]) / 2, top))
    em = bpy.context.object; em.name = 'SnowEmitter'
    em.scale = (area[1] - area[0], area[3] - area[2], 1)
    finish(em, col=col)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.025, location=(0, 0, -50))
    flake = bpy.context.object; flake.name = 'Flake'
    finish(flake, mat('flake', '#ffffff', 0.4, emit='#ffffff', estr=0.6), col=col)
    ps = em.modifiers.new('snow', 'PARTICLE_SYSTEM').particle_system
    s = ps.settings
    s.count = count; s.frame_start = frames[0] - 300; s.frame_end = frames[1]; s.lifetime = 400
    s.emit_from = 'FACE'; s.normal_factor = 0; s.effector_weights.gravity = 0.012
    s.factor_random = 0.2; s.render_type = 'OBJECT'; s.instance_object = flake
    s.particle_size = 1.0; s.size_random = 0.6; s.brownian_factor = 0.3
    ps.seed = seed
    em.show_instancer_for_render = False
    return em


def night_lighting(col, lantern_at=(0.9, -0.6, 0.6)):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'LINEAR'
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, -math.pi / 2, 0)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*srgb('#24365e'), 1)
    ramp.color_ramp.elements[1].color = (*srgb('#070b1c'), 1)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.55

    def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0), name='L'):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = srgb(color)
        if kind in ('AREA',): d.size = size
        if kind == 'SUN': d.angle = 0.15
        if kind == 'POINT': d.shadow_soft_size = size
        o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot; col.objects.link(o)
        return o

    moon = light('SUN', (0, 0, 10), 1.1, '#9fb8ff', rot=(math.radians(55), math.radians(-25), math.radians(20)), name='Moon')
    fill = light('AREA', (0, -6, 4), 110, '#6f86d6', size=8, rot=(math.radians(60), 0, 0), name='SkyFill')
    lantern = light('POINT', lantern_at, 160, '#ffb15a', size=0.15, name='LanternLight')
    rim = light('AREA', (-2.5, 3.5, 2.5), 300, '#ffcf96', size=3, rot=(math.radians(-60), 0, math.radians(-150)), name='WarmRim')
    return {'moon': moon, 'fill': fill, 'lantern': lantern, 'rim': rim, 'world': w}


def lantern(col, loc):
    METAL = mat('lantern_metal', '#2b2522', 0.4, coat=0.3)
    GLOW = mat('lantern_glow', '#ffd28a', 0.3, emit='#ffb054', estr=18)
    l = empty('Lantern', loc, col=col)
    bpy.ops.mesh.primitive_cube_add(size=0.16, location=(0, 0, 0.12)); finish(bpy.context.object, GLOW, parent=l, col=col)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.14, depth=0.1, location=(0, 0, 0.25), rotation=(0, 0, math.pi / 4)); finish(bpy.context.object, METAL, parent=l, col=col)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.02)); b = bpy.context.object; b.scale = (0.18, 0.18, 0.04); finish(b, METAL, parent=l, col=col)
    return l

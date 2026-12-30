"""Dựng bể 3D: nước, tia nắng, cát, rong, sỏi, bọt khí, viên thức ăn. Vòng lặp 2 giây (48 khung, 24 fps).
Chạy: Blender --background --factory-startup --python blender/scripts/build_tank.py -- blender/tank.blend
Đơn vị: 1 = 100 point của widget 2x4 (338 x 158) tại mặt phẳng cá bơi (y = 0).
"""
import bpy, math, random, sys
from mathutils import noise, Vector
random.seed(4)
LOOP = 48
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.fps, sc.frame_start, sc.frame_end = 24, 0, LOOP - 1
sc.render.resolution_x, sc.render.resolution_y = 1014, 474
sc.view_settings.view_transform = "Standard"
sc.eevee.taa_render_samples = 32
sc.world = bpy.data.worlds.new("Nuoc")
sc.world.color = (0.05, 0.2, 0.3)
W_ = sc.world; W_.use_nodes = True
W_.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.62, 0.8, 1)
W_.node_tree.nodes["Background"].inputs[1].default_value = 0.55


def coll(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c


TANK, FOOD = coll("COL_Tank"), coll("COL_Food")


def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v] + [1]


def add(name, me, c=TANK, smooth=True):
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def drive(owner, path, expr, idx=-1):
    owner.driver_add(path, idx).driver.expression = expr if idx == -1 else expr


TH = f"(frame*{2 * math.pi / LOOP:.8f})"


class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n("ShaderNodeOutputMaterial")
    def n(s, kind, _in=None, **kw):
        x = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (_in or {}).items():
            if hasattr(v, "is_output"): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x
    def math(s, op, a, b=0.0, clamp=False):
        return s.n("ShaderNodeMath", {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]
    def ramp(s, f, stops):
        r = s.n("ShaderNodeValToRGB", {0: f}); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = c
        return r.outputs[0]
    def water(s):
        """Màu nước theo chiều cao màn hình; dùng cho cả phông lẫn sương xa nên không lộ đường nối."""
        y = s.n("ShaderNodeSeparateXYZ", {0: s.n("ShaderNodeTexCoord").outputs["Window"]}).outputs[1]
        return s.ramp(y, [(0.0, lin("1F7FA8")), (0.45, lin("2E9CC4")), (0.8, lin("62C6E2")), (1.0, lin("B5EEF8"))])
    def loop4(s, vec, scale, r):
        """Vector và W đi theo vòng tròn trong không gian 4 chiều, nên vân nước lặp kín sau 2 giây."""
        c, d = s.n("ShaderNodeValue"), s.n("ShaderNodeValue")
        c.outputs[0].driver_add("default_value").driver.expression = f"{r}*cos({TH})"
        d.outputs[0].driver_add("default_value").driver.expression = f"{r}*sin({TH})"
        q = s.n("ShaderNodeSeparateXYZ", {0: vec})
        v = s.n("ShaderNodeCombineXYZ", {0: s.math("MULTIPLY", q.outputs[0], scale), 1: s.math("MULTIPLY", q.outputs[1], scale), 2: c.outputs[0]})
        return v.outputs[0], d.outputs[0]
    def caustic(s, scale=2.6):
        pos = s.n("ShaderNodeNewGeometry").outputs["Position"]
        v, w = s.loop4(pos, scale, 0.42)
        warp = s.n("ShaderNodeTexNoise", {"Vector": v, "W": w, "Scale": 1.1}, noise_dimensions="4D")
        v2 = s.n("ShaderNodeVectorMath", {0: v, 1: s.n("ShaderNodeVectorMath", {0: warp.outputs["Color"], 1: (0.7, 0.7, 0)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0]
        a = s.n("ShaderNodeTexVoronoi", {"Vector": v2, "W": w, "Scale": 1.0}, voronoi_dimensions="4D", feature="F1").outputs["Distance"]
        b = s.n("ShaderNodeTexVoronoi", {"Vector": v2, "W": w, "Scale": 1.0, "Smoothness": 0.5}, voronoi_dimensions="4D", feature="SMOOTH_F1").outputs["Distance"]
        return s.math("MULTIPLY", s.math("POWER", s.math("MULTIPLY", s.math("SUBTRACT", a, b), 5.5, True), 1.6), 1.0, True)
    def finish(s, shader, near=5.2, far=10.0, top=1.0):
        z = s.n("ShaderNodeCameraData").outputs["View Z Depth"]
        f = s.n("ShaderNodeMapRange", {0: z, 1: near, 2: far, 3: 0.0, 4: top}, interpolation_type="SMOOTHSTEP").outputs[0]
        fog = s.n("ShaderNodeEmission", {0: s.water()}).outputs[0]
        s.t.links.new(s.n("ShaderNodeMixShader", {0: f, 1: shader, 2: fog}).outputs[0], s.out.inputs[0])
        return s.m


def glow(m, shader, amount, tint=(1, 0.98, 0.8, 1), scale=2.6):
    e = m.n("ShaderNodeEmission", {0: tint, 1: m.math("MULTIPLY", m.caustic(scale), amount)}).outputs[0]
    return m.n("ShaderNodeAddShader", {0: shader, 1: e}).outputs[0]


# Phông nước
m = Mat("MAT_Water"); m.t.links.new(m.n("ShaderNodeEmission", {0: m.water()}).outputs[0], m.out.inputs[0])
me = bpy.data.meshes.new("SM_Back"); me.from_pydata([(-20, 12, -12), (20, 12, -12), (20, 12, 12), (-20, 12, 12)], [], [(0, 1, 2, 3)])
me.materials.append(m.m); back = add("SM_Back", me); back.visible_shadow = False

# Cát gợn sóng
def ground(x, y):
    n = noise.noise(Vector((x * 0.7, y * 0.6, 3)))
    return -0.60 + 0.10 * n + 0.016 * math.sin(16 * (y + 0.25 * x + 0.35 * n)) + 0.012 * noise.noise(Vector((x * 5, y * 5, 0)))
nx, ny = 260, 200
vs = [(-7 + 14 * i / nx, -1.6 + 11 * (j / ny) ** 1.5, 0) for j in range(ny + 1) for i in range(nx + 1)]
vs = [(x, y, ground(x, y)) for x, y, _ in vs]
me = bpy.data.meshes.new("SM_Sand"); me.from_pydata(vs, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)])
m = Mat("MAT_Sand"); pos = m.n("ShaderNodeNewGeometry").outputs["Position"]
g = m.n("ShaderNodeTexNoise", {"Vector": pos, "Scale": 70.0, "Detail": 3.0}).outputs[0]
bump = m.n("ShaderNodeBump", {"Strength": 0.35, "Distance": 0.01, "Height": g}).outputs[0]
b = m.n("ShaderNodeBsdfPrincipled", {"Base Color": m.ramp(g, [(0.3, lin("CDA468")), (0.5, lin("EBCF94")), (0.72, lin("FBEBC0"))]), "Roughness": 0.9, "Normal": bump}).outputs[0]
me.materials.append(m.finish(glow(m, b, 0.55), 4.6, 8.6)); add("SM_Sand", me)

# Rong: dải lá uốn theo hai shape key (cos, sin) nên lặp kín và là lưới 3D thật
def kelp(name, x, y, h, width, mat, phase, lean, ruffle):
    N, M, rows = 34, 6, {"b": [], "c": [], "s": []}
    z0 = ground(x, y) - 0.03
    for i in range(N + 1):
        t = i / N; amp = 0.15 * h * t ** 1.5; k = 3.6 * t + phase
        w = width * (0.45 + 0.75 * math.sin(math.pi * min(1, t * 0.85 + 0.12))) * (1 - t ** 5)
        tw = 0.5 * math.sin(2.4 * t + phase * 1.7) + 0.35
        for j in range(M + 1):
            u = j / M * 2 - 1
            r = ruffle * width * abs(u) ** 2 * math.sin(20 * t + phase * 3 + (1.5 if u > 0 else 0))
            px, py = u * w / 2 * math.cos(tw), u * w / 2 * math.sin(tw) + r - 0.12 * width * (1 - u * u)
            q = (x + px + lean * h * t * t, y + py, z0 + h * t)
            rows["b"].append(q)
            rows["c"].append((q[0] + amp * math.cos(k), q[1] + amp * 0.4 * math.sin(k), q[2]))
            rows["s"].append((q[0] + amp * math.sin(k), q[1] - amp * 0.4 * math.cos(k), q[2]))
    me = bpy.data.meshes.new(name)
    me.from_pydata(rows["b"], [], [(i * (M + 1) + j, i * (M + 1) + j + 1, (i + 1) * (M + 1) + j + 1, (i + 1) * (M + 1) + j) for i in range(N) for j in range(M)])
    uv = me.uv_layers.new()
    for l in me.loops: uv.data[l.index].uv = ((l.vertex_index % (M + 1)) / M, (l.vertex_index // (M + 1)) / N)
    me.materials.append(mat); o = add(name, me)
    o.shape_key_add(name="Goc")
    for key, fn in (("c", "cos"), ("s", "sin")):
        kb = o.shape_key_add(name=key); kb.slider_min = -1
        for i, q in enumerate(rows[key]): kb.data[i].co = q
        kb.driver_add("value").driver.expression = f"{fn}({TH})"
    s = o.modifiers.new("Day", "SOLIDIFY"); s.thickness = 0.012
    o.modifiers.new("Min", "SUBSURF").render_levels = 1

def leafmat(name, dark, mid, tip):
    m = Mat(name); uv = m.n("ShaderNodeSeparateXYZ", {0: m.n("ShaderNodeTexCoord").outputs["UV"]})
    col = m.ramp(uv.outputs[1], [(0, lin(dark)), (0.5, lin(mid)), (1, lin(tip))])
    rib = m.math("SUBTRACT", 1.0, m.math("MULTIPLY", m.math("ABSOLUTE", m.math("SUBTRACT", uv.outputs[0], 0.5)), 9.0), True)
    col = m.n("ShaderNodeMix", {0: m.math("MULTIPLY", rib, 0.35), 6: col, 7: lin(tip)}, data_type="RGBA").outputs[2]
    b = m.n("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": 0.42, "Emission Color": col, "Emission Strength": 0.16}).outputs[0]
    return m.finish(glow(m, b, 0.22, (0.9, 1, 0.6, 1), 3.4), 4.9, 9.5)

green, lime, red = leafmat("MAT_Kelp", "0E5A3A", "2C9A4B", "A6DD5E"), leafmat("MAT_Lime", "2E7D32", "7CC242", "E2F27C"), leafmat("MAT_Red", "7A2348", "D2547A", "FFB3A8")
# (x, y, cao, rộng, chất liệu, nghiêng, nhăn). Khung 2x2 chỉ thấy x trong khoảng -0.79..0.79.
plants = [(-0.62, 0.55, 1.05, 0.13, green, -0.05, 0.3), (-0.50, 0.70, 0.80, 0.12, green, 0.12, 0.3), (-0.74, 0.45, 0.70, 0.11, lime, -0.15, 0.35),
          (0.60, 0.9, 0.95, 0.13, green, 0.05, 0.3), (0.74, 0.75, 0.70, 0.12, lime, 0.14, 0.35), (0.46, 1.1, 0.6, 0.11, lime, -0.12, 0.35),
          (-1.48, 0.25, 1.15, 0.15, green, 0.03, 0.3), (-1.32, 0.45, 0.82, 0.13, lime, 0.14, 0.35), (-1.62, 0.5, 0.9, 0.13, green, -0.08, 0.3), (-1.18, 0.3, 0.42, 0.13, red, 0.2, 0.6), (-1.30, 0.15, 0.36, 0.13, red, -0.25, 0.6),
          (1.42, 0.5, 1.10, 0.15, green, -0.04, 0.3), (1.58, 0.35, 0.80, 0.13, green, 0.10, 0.3), (1.27, 0.6, 0.62, 0.13, lime, -0.16, 0.35), (1.12, 0.45, 0.40, 0.13, red, -0.2, 0.6), (1.24, 0.3, 0.34, 0.13, red, 0.2, 0.6),
          (-0.2, 2.6, 0.9, 0.16, green, 0.05, 0.3), (0.05, 2.8, 0.7, 0.16, green, -0.1, 0.3), (-2.2, 2.4, 1.2, 0.18, green, 0.05, 0.3), (2.2, 2.4, 1.1, 0.18, green, -0.05, 0.3)]
for i, (x, y, h, w, mt, lean, ruf) in enumerate(plants): kelp(f"SM_Weed_{i:02d}", x, y, h, w, mt, i * 1.9, lean, ruf)

# Sỏi
def stone(name, x, y, r, col):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); o = bpy.context.object; o.name = name
    for c in o.users_collection: c.objects.unlink(o)
    TANK.objects.link(o); s = random.random() * 50
    for v in o.data.vertices: v.co *= 1 + 0.22 * noise.noise(v.co * 1.1 + Vector((s, 0, 0)))
    for p in o.data.polygons: p.use_smooth = True
    o.scale = (r * 1.25, r, r * 0.72); o.rotation_euler.z = s; o.location = (x, y, ground(x, y) + r * 0.25)
    m = Mat(name); g = m.n("ShaderNodeTexNoise", {"Vector": m.n("ShaderNodeTexCoord").outputs["Object"], "Scale": 3.0, "Detail": 6.0}).outputs[0]
    b = m.n("ShaderNodeBsdfPrincipled", {"Base Color": m.ramp(g, [(0.3, [c * 0.55 for c in lin(col)[:3]] + [1]), (0.7, lin(col))]), "Roughness": 0.6}).outputs[0]
    o.data.materials.append(m.finish(glow(m, b, 0.35), 4.9, 9.5))
for i, a in enumerate([(-0.40, 0.35, 0.10, "8FA3AD"), (-0.27, 0.22, 0.055, "D9B89A"), (0.36, 0.6, 0.075, "A79BB5"), (1.02, 0.2, 0.12, "93A8A6"), (0.88, 0.05, 0.06, "D8A08C"), (-1.05, 0.1, 0.07, "B8C4C0"), (-1.55, 0.0, 0.13, "8D9DAE"), (0.1, 1.5, 0.12, "9FB0B5")]): stone(f"SM_Stone_{i}", *a)

# Bọt khí: mỗi 2 giây cả chuỗi dâng đúng một khoảng cách, nên lặp kín
m = Mat("MAT_Bubble"); m.m.surface_render_method = "BLENDED"
fr = m.math("POWER", m.n("ShaderNodeLayerWeight", {0: 0.5}).outputs["Facing"], 2.6)
rim = m.n("ShaderNodeEmission", {0: (0.80, 0.97, 1, 1), 1: 1.1}).outputs[0]
mix = m.n("ShaderNodeMixShader", {0: m.math("ADD", m.math("MULTIPLY", fr, 0.85), 0.07, True), 1: m.n("ShaderNodeBsdfTransparent").outputs[0], 2: rim}).outputs[0]
nrm = m.n("ShaderNodeTexCoord").outputs["Normal"]
def spot(d, lo, power):
    dot = m.n("ShaderNodeVectorMath", {0: nrm, 1: Vector(d).normalized()}, operation="DOT_PRODUCT").outputs["Value"]
    return m.n("ShaderNodeEmission", {0: (1, 1, 1, 1), 1: m.math("MULTIPLY", m.n("ShaderNodeMapRange", {0: dot, 1: lo, 2: lo + 0.03}, interpolation_type="SMOOTHSTEP").outputs[0], power)}).outputs[0]
mix = m.n("ShaderNodeAddShader", {0: mix, 1: m.n("ShaderNodeAddShader", {0: spot((-0.5, -0.75, 0.6), 0.93, 1.6), 1: spot((0.5, -0.7, -0.55), 0.96, 0.5)}).outputs[0]}).outputs[0]
m.t.links.new(mix, m.out.inputs[0]); bmat = m.m
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1); proto = bpy.context.object
bm = proto.data; bm.name = "SM_Bubble"; bm.materials.append(bmat)
for p in bm.polygons: p.use_smooth = True
bpy.data.objects.remove(proto)
for c, (x, y, gap, base, ph) in enumerate([(-0.28, 0.3, 0.42, 0.030, 0.0), (0.66, 0.5, 0.50, 0.024, 0.45), (-1.12, 0.2, 0.46, 0.034, 0.7), (1.18, 0.3, 0.44, 0.030, 0.25)]):
    z0 = ground(x, y)
    for i in range(5):
        for twin in range(2):
            o = bpy.data.objects.new(f"SM_Bubble_{c}_{i}_{twin}", bm); TANK.objects.link(o); o.visible_shadow = False
            off = 0.11 * twin
            for f in range(LOOP + 1):
                k = (i + f / LOOP + ph + off) ; t = k * gap; r = base * (0.55 if twin else 1) * (0.75 + 0.13 * k) * min(1, t / 0.10)
                o.location = (x + 0.035 * math.sin(2 * math.pi * k + twin) + 0.05 * twin, y, z0 + t); o.scale = (r * (1 + 0.07 * math.sin(4 * math.pi * k)), r, r * (1 - 0.07 * math.sin(4 * math.pi * k)))
                o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)

# Tia nắng
m = Mat("MAT_Ray"); m.m.surface_render_method = "BLENDED"
uv = m.n("ShaderNodeSeparateXYZ", {0: m.n("ShaderNodeTexCoord").outputs["UV"]})
v, w = m.loop4(m.n("ShaderNodeCombineXYZ", {0: uv.outputs[0]}).outputs[0], 9.0, 0.35)
n = m.n("ShaderNodeTexNoise", {"Vector": v, "W": w, "Scale": 1.0, "Detail": 1.5}, noise_dimensions="4D").outputs[0]
n = m.n("ShaderNodeMapRange", {0: n, 1: 0.48, 2: 0.72}, interpolation_type="SMOOTHSTEP").outputs[0]
edge = m.math("MULTIPLY", m.math("MULTIPLY", uv.outputs[0], m.math("SUBTRACT", 1.0, uv.outputs[0])), 4.0)
a = m.math("MULTIPLY", m.math("MULTIPLY", n, edge), m.math("MULTIPLY", m.math("POWER", uv.outputs[1], 1.5), 0.34))
m.t.links.new(m.n("ShaderNodeAddShader", {0: m.n("ShaderNodeBsdfTransparent").outputs[0], 1: m.n("ShaderNodeEmission", {0: (0.9, 1, 0.95, 1), 1: a}).outputs[0]}).outputs[0], m.out.inputs[0])
me = bpy.data.meshes.new("SM_Rays"); me.from_pydata([(-3.4, 1.6, -0.9), (1.7, 1.6, -0.9), (2.4, 1.6, 1.6), (-1.6, 1.6, 1.6)], [], [(0, 1, 2, 3)])
uvl = me.uv_layers.new()
for l, q in zip(uvl.data, [(0, 0), (1, 0), (1, 1), (0, 1)]): l.uv = q
me.materials.append(m.m); add("FX_Rays", me).visible_shadow = False

# Mặt nước nhìn từ dưới lên
m = Mat("MAT_Surface"); m.m.surface_render_method = "BLENDED"
c = m.caustic(1.5); y = m.n("ShaderNodeSeparateXYZ", {0: m.n("ShaderNodeTexCoord").outputs["Window"]}).outputs[1]
k = m.math("MULTIPLY", m.math("ADD", m.math("MULTIPLY", c, 0.9), 0.12), m.n("ShaderNodeMapRange", {0: y, 1: 0.80, 2: 1.0}, interpolation_type="SMOOTHSTEP").outputs[0])
m.t.links.new(m.n("ShaderNodeAddShader", {0: m.n("ShaderNodeBsdfTransparent").outputs[0], 1: m.n("ShaderNodeEmission", {0: (0.95, 1, 1, 1), 1: k}).outputs[0]}).outputs[0], m.out.inputs[0])
me = bpy.data.meshes.new("FX_Surface"); me.from_pydata([(-12, -1, 0.86), (12, -1, 0.86), (12, 11, 0.86), (-12, 11, 0.86)], [], [(0, 1, 2, 3)])
me.materials.append(m.m); add("FX_Surface", me).visible_shadow = False

# Viên thức ăn (đặt riêng, có máy quay riêng)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1, depth=1.25); o = bpy.context.object; o.name = "SM_Pellet"
for c in o.users_collection: c.objects.unlink(o)
FOOD.objects.link(o); b = o.modifiers.new("Bo", "BEVEL"); b.width = 0.38; b.segments = 6
s = o.modifiers.new("Min", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.render_levels = s.levels = 3
t = bpy.data.textures.new("Ram", "CLOUDS"); t.noise_scale = 0.35; d = o.modifiers.new("Ram", "DISPLACE"); d.texture = t; d.strength = 0.16
for p in o.data.polygons: p.use_smooth = True
m = Mat("MAT_Pellet"); g = m.n("ShaderNodeTexNoise", {"Vector": m.n("ShaderNodeTexCoord").outputs["Object"], "Scale": 4.5, "Detail": 5.0}).outputs[0]
b = m.n("ShaderNodeBsdfPrincipled", {"Base Color": m.ramp(g, [(0.32, lin("7A3414")), (0.5, lin("C9692B")), (0.7, lin("F2AE5C"))]), "Roughness": 0.65, "Normal": m.n("ShaderNodeBump", {"Strength": 0.5, "Distance": 0.1, "Height": g}).outputs[0]}).outputs[0]
m.t.links.new(b, m.out.inputs[0]); o.data.materials.append(m.m)
o.location = (0, 0, 30); o.rotation_mode = "XYZ"
for i, e in enumerate((f"0.5+{TH}", "0.4", f"{TH}")): o.driver_add("rotation_euler", i).driver.expression = e

# Đèn, máy quay
def light(name, kind, loc, rot, energy, col, size=1):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col
    if kind == "SUN": l.angle = 0.15
    else: l.size = size
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(o)
light("LGT_Sun", "SUN", (0, 0, 5), (28, -24, 0), 2.6, (1, 0.96, 0.86))
light("LGT_Fill", "SUN", (0, -5, 1), (75, 20, 0), 0.7, (0.65, 0.9, 1))
def cam(name, loc, lens=None, ortho=None):
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o)
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    else: c.lens = lens
    return o
sc.camera = cam("CAM_Tank", (0, -5, 0), 36 * 5 / 3.38)
cam("CAM_Food", (0, -5, 30), ortho=3.2)
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(sys.argv[-1]) if sys.argv[-1].startswith("//") else __import__("os").path.abspath(sys.argv[-1]))
print("SAVED", len(sc.objects))

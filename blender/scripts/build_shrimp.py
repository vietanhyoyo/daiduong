"""Dựng tôm nhỏ. Chạy: Blender --background --factory-startup --python blender/scripts/build_shrimp.py -- blender/shrimp.blend
Đầu quay về +X, dài khoảng 1 đơn vị. Shape key: c, s = chân chèo và râu đung đưa (cos, sin); curl = búng đuôi.
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24; sc.frame_end = 47
V, F, C, T = [], [], [], []   # đỉnh, mặt, màu, (nhóm, pha, biên độ) để tạo chuyển động
def lin(h): v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
PINK, DEEP, CREAM, DARK = lin("FF9A76"), lin("E4573D"), lin("FFE3CF"), lin("1B1420")
mix = lambda a, b, t: [x + (y - x) * t for x, y in zip(a, b)]
def tube(pts, rad, col, tag, seg=12, flat=1.0):
    o = len(V); n = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); s = d.cross(Vector((0, 0, 1)));
        s = s.normalized() if s.length > 1e-4 else Vector((0, 1, 0)); u = s.cross(d)
        for j in range(seg):
            a = 2 * math.pi * j / seg; V.append(p + (s * math.cos(a) + u * math.sin(a) * flat) * rad(i / (n - 1))); C.append(col(i / (n - 1), math.sin(a))); T.append(tag(i / (n - 1)))
    for i in range(n - 1):
        for j in range(seg): a, b = o + i * seg + j, o + i * seg + (j + 1) % seg; F.append((a, b, b + seg, a + seg))
    F.append(tuple(range(o, o + seg))[::-1]); F.append(tuple(range(o + (n - 1) * seg, o + n * seg)))
still = lambda t: (0, 0, 0)
spine = lambda t: Vector((0.44 - 0.86 * t, 0, 0.07 * math.sin(math.pi * min(1, t * 1.25)) - 0.16 * max(0, t - 0.55) ** 1.4 * 2))
def rbody(t):
    r = 0.115 * (math.sin(math.pi * min(1, (t + 0.06) * 1.55)) ** 0.7 if t < 0.28 else 1 - 0.68 * ((t - 0.28) / 0.72) ** 1.15)
    return max(0.012, r * (1 + (0.07 * abs(math.sin(math.pi * 7 * (t - 0.36) / 0.64)) if t > 0.36 else 0)))
def cbody(t, up):
    c = mix(CREAM, PINK, max(0, min(1, up * 0.7 + 0.6)))
    if t > 0.36: c = mix(c, DEEP, 0.75 * max(0, 1 - abs(math.sin(math.pi * 7 * (t - 0.36) / 0.64)) * 2.2))
    return c
tube([spine(i / 60) for i in range(61)], rbody, cbody, still, 20)
tube([Vector((0.40, 0, 0.07)), Vector((0.50, 0, 0.10)), Vector((0.60, 0, 0.135))], lambda t: 0.022 * (1 - t) + 0.003, lambda t, u: DEEP, still, 8)
for s in (-1, 1):
    tube([Vector((0.37, 0.05 * s, 0.05)), Vector((0.41, 0.10 * s, 0.09))], lambda t: 0.016, lambda t, u: PINK, still, 8)
    e = Vector((0.415, 0.108 * s, 0.10)); tube([e + Vector((0, 0, 0.042 * -math.cos(math.pi * i / 10))) for i in range(11)], lambda t: 0.042 * math.sin(math.pi * t) + 1e-4, lambda t, u: (1, 1, 1) if 0.66 < t < 0.82 and u * s < -0.5 else DARK, still, 14)
    for k, (up, L) in enumerate(((0.30, 0.85), (0.05, 0.6))):
        tube([Vector((0.42 + 0.22 * math.sin(2.3 * t) - L * 0.55 * t ** 2, s * (0.04 + 0.26 * t), 0.03 + up * math.sin(1.8 * t))) for t in [i / 16 for i in range(17)]], lambda t: 0.008 * (1 - 0.75 * t), lambda t, u: mix(DEEP, PINK, t), lambda t, k=k, s=s: (2, k * 1.3 + s, 0.09 * t * t), 6)
    for i in range(5):  # chân bơi
        x = 0.10 - 0.095 * i; z = spine((0.44 - x) / 0.86).z - rbody((0.44 - x) / 0.86) * 0.8
        tube([Vector((x - 0.05 * t, s * (0.035 + 0.02 * t), z - 0.11 * t)) for t in (0, .25, .5, .75, 1)], lambda t: 0.017 * (1 - 0.5 * t), lambda t, u: mix(PINK, CREAM, t), lambda t, i=i: (1, i * 0.9, 0.055 * t), 6, 0.6)
    for i in range(3):  # chân trước
        x = 0.32 - 0.07 * i
        tube([Vector((x + 0.06 * math.sin(3 * t), s * (0.05 + 0.05 * math.sin(math.pi * t)), -0.06 - 0.15 * t)) for t in (0, .25, .5, .75, 1)], lambda t: 0.012 * (1 - 0.6 * t), lambda t, u: mix(DEEP, PINK, t), lambda t, i=i: (1, 2 + i * 1.1, 0.025 * t), 6)
end = spine(1)
for a, L in ((0, 0.16), (0.42, 0.17), (-0.42, 0.17), (0.85, 0.14), (-0.85, 0.14)):  # quạt đuôi
    d = Vector((-math.cos(a), math.sin(a), -0.10)); tube([end + d * L * i / 10 for i in range(11)], lambda t: 0.042 * math.sin(math.pi * min(0.97, 0.12 + t * 0.85)) + 0.004, lambda t, u: mix(PINK, DEEP, t ** 1.5), still, 10, 0.18)
def move(p, tag, cs, sn):
    g, ph, amp = tag; w = cs * math.cos(ph) - sn * math.sin(ph); w2 = cs * math.sin(ph) + sn * math.cos(ph); q = Vector(p); q.z += 0.010 * (cs * math.cos(5 * p.x) + sn * math.sin(5 * p.x))
    if g == 1: q.x += amp * w; q.z += abs(amp) * 0.25 * w2
    if g == 2: q.z += amp * w; q.y += amp * 0.6 * w2
    return q
def curl(p):
    """Cuộn thân xuống dưới, như tôm búng nước."""
    if p.x > 0.12: return Vector(p)
    k = 0.12 - p.x; R = 0.21; a = k / R * 0.95; up = p.z - 0.05
    return Vector((0.12 - (R + up) * math.sin(a), p.y, 0.05 - R + (R + up) * math.cos(a)))
me = bpy.data.meshes.new("SM_Shrimp"); me.from_pydata(V, [], F); o = bpy.data.objects.new("SM_Shrimp", me); sc.collection.objects.link(o)
for p in me.polygons: p.use_smooth = True
a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
for i, c in enumerate(C): a.data[i].color = (*c, 1)
o.shape_key_add(name="Goc")
for k, fn in (("c", lambda p, t: move(p, t, 1, 0)), ("s", lambda p, t: move(p, t, 0, 1)), ("curl", lambda p, t: curl(p))):
    kb = o.shape_key_add(name=k); kb.slider_min = -1; kb.value = 0
    for i, p in enumerate(V): kb.data[i].co = fn(p, T[i])
for k, fn in (("c", "cos"), ("s", "sin")): o.data.shape_keys.key_blocks[k].driver_add("value").driver.expression = f"{fn}(frame*{2 * math.pi / 12})"
m = bpy.data.materials.new("MAT_Shrimp"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
nt.links.new(at.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.35; me.materials.append(m)
def add(d, loc, rot): x = bpy.data.objects.new(d.name, d); x.location = loc; x.rotation_euler = rot; sc.collection.objects.link(x); return x
l = bpy.data.lights.new("LGT_Key", "SUN"); l.energy = 3; add(l, (0, 0, 3), (0.6, -0.5, 0)); l = bpy.data.lights.new("LGT_Fill", "SUN"); l.energy = 1; add(l, (0, -3, 0), (1.4, 0.4, 0))
c = bpy.data.cameras.new("CAM"); c.type = "ORTHO"; c.ortho_scale = 1.35; sc.camera = add(c, (1.9, -3, 0.9), (math.radians(76), 0, math.radians(32))); sc.camera.location = Vector((-0.02, 0, 0.0)) + sc.camera.rotation_euler.to_matrix() @ Vector((0, 0, 4))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.8, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 256
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[-1])); print("SAVED shrimp", len(V))

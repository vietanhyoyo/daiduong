"""Cá cơm (đi đàn) và hải quỳ. Chạy: Blender --background --factory-startup --python blender/scripts/build_sealife.py
Mỗi vật có hai shape key c, s để đung đưa: độ dời = c*cos(pha) + s*sin(pha), web vẽ hàng loạt bằng một lệnh.
"""
import bpy, math, os, random
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4)
def lin(h): v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
mix = lambda a, b, t: [x + (y - x) * max(0, min(1, t)) for x, y in zip(a, b)]
class Part:
    def __init__(s): s.V, s.F, s.C, s.T = [], [], [], []
    def tube(s, pts, rad, col, tag, seg, flat=lambda t: 1.0, up=Vector((0, 0, 1))):
        o = len(s.V); n = len(pts)
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); q = d.cross(up); q = q.normalized() if q.length > 1e-4 else Vector((0, 1, 0)); u = q.cross(d); t = i / (n - 1)
            for j in range(seg):
                a = 2 * math.pi * j / seg; s.V.append(p + (q * math.cos(a) * flat(t) + u * math.sin(a)) * rad(t)); s.C.append(col(t, math.sin(a))); s.T.append(tag(t))
        for i in range(n - 1):
            for j in range(seg): a, b = o + i * seg + j, o + i * seg + (j + 1) % seg; s.F.append((a, b, b + seg, a + seg))
        s.F.append(tuple(range(o, o + seg))[::-1]); s.F.append(tuple(range(o + (n - 1) * seg, o + n * seg)))
    def sheet(s, pts, w, col, tag, thick=0.004):
        """Tấm mỏng hai mặt: pts là lưới w cột."""
        o = len(s.V); n = len(pts); h = n // w
        for sg in (1, -1): s.V += [p + Vector((0, sg * thick, 0)) for p in pts]; s.C += [col(i) for i in range(n)]; s.T += [tag] * n
        for j in range(h - 1):
            for i in range(w - 1): a = o + j * w + i; q = (a, a + 1, a + w + 1, a + w); s.F += [q, tuple(x + n for x in q[::-1])]
    def build(s, name, move):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        for p in me.polygons: p.use_smooth = True
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(s.C): a.data[i].color = (*c, 1)
        ob.shape_key_add(name="Goc")
        for k, cs, sn in (("c", 1, 0), ("s", 0, 1)):
            kb = ob.shape_key_add(name=k); kb.slider_min = -1; kb.value = 0
            for i, p in enumerate(s.V): kb.data[i].co = move(Vector(p), s.T[i], cs, sn)
        m = bpy.data.materials.new("MAT_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; nt.links.new(at.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.35; me.materials.append(m); return ob
# --- cá cơm, dài 1 đơn vị, mũi ở +X
BACK, SIDE, BELLY, DARK, FIN = lin("2C6E9B"), lin("CFE6F2"), lin("FFFFFF"), lin("10161F"), lin("8FC0D8"); P = Part()
prof = lambda t: 0.115 * math.sin(math.pi * min(1, (t + 0.035) * 0.93)) ** 0.62 * (1 - 0.55 * max(0, t - 0.35) / 0.65)
def cbody(t, up):
    c = mix(BELLY, SIDE, (up + 0.6) / 0.5); c = mix(c, BACK, (up - 0.18) / 0.35); return mix(c, lin("7FD0E8"), 0.55 * max(0, 1 - abs(up - 0.18) / 0.14))
def anchovy(P, rings, seg, eye, cols):
    """rings, seg, eye, cols: số vòng thân, số cạnh, số cạnh mắt, số đoạn vây đuôi."""
    P.tube([Vector((0.5 - 0.86 * i / rings, 0, 0.012 * math.sin(math.pi * i / rings))) for i in range(rings + 1)], prof, cbody, lambda t: 0, seg, lambda t: 0.60)
    for s in (-1, 1):
        e = Vector((0.375, 0.050 * s, 0.022)); P.tube([e + Vector((0, s * (-0.012 + 0.030 * i / (eye // 2)), 0)) for i in range(eye // 2 + 1)], lambda t: 0.036 * math.sqrt(max(0.02, 1 - t ** 2.4)), lambda t, u: BELLY if t < 0.45 else DARK, lambda t: 0, eye, up=Vector((1, 0, 0)))
        P.sheet([Vector((-0.33 - 0.19 * u ** 0.9 * (0.55 + 0.45 * v), 0, 0.012 + s * (0.012 + 0.135 * u * (0.35 + 0.65 * v)))) for u in [i / cols for i in range(cols + 1)] for v in (0, .5, 1)], 3, lambda i: mix(FIN, BACK, (i // 3) / cols * 0.7), 0)
    P.sheet([Vector((0.06 - 0.16 * v - 0.05 * u, 0, 0.085 - 0.018 * v + 0.075 * u * (1 - 0.6 * v))) for u in (0, .5, 1) for v in (0, .5, 1)], 3, lambda i: FIN, 0)
anchovy(P, 15, 14, 10, 5); Q = Part(); anchovy(Q, 8, 7, 5, 2)
def swim(p, t, c, s): a = 0.012 + 0.085 * max(0, 0.42 - p.x) ** 1.6; p.y += a * (c * math.sin(7.0 * p.x) + s * math.cos(7.0 * p.x)); return p
P.build("SM_Anchovy", swim); Q.build("SM_Anchovy_L", swim).location = (0, 1, 0)
# --- hải quỳ, rộng khoảng 1,3 đơn vị
FOOT, STEM, MID, TIP = lin("7A3F8F"), lin("C86FA8"), lin("F7A8C4"), lin("FFF3C4"); A = Part()
A.tube([Vector((0, 0, -0.10 + 0.30 * i / 8)) for i in range(9)], lambda t: 0.40 + 0.10 * math.cos(2.6 * t) - 0.16 * t ** 4, lambda t, u: mix(FOOT, STEM, t), lambda t: (0, 0, 0, 0), 22, up=Vector((1, 0, 0)))
n = 64
for i in range(n):
    r = math.sqrt((i + 0.5) / n); a = i * 2.39996; lean = 0.95 * r; b = Vector((0.36 * r * math.cos(a), 0.36 * r * math.sin(a), 0.17 - 0.05 * r)); L = 0.50 + 0.14 * random.random() - 0.10 * r; d = Vector((math.cos(a), math.sin(a), 0)); ph = random.random() * 0.9 + 1.2 * b.x
    pts = [b + d * L * math.sin(lean * t) * (0.45 + 0.55 * t) * t ** 0.2 + Vector((0, 0, L * t * math.cos(lean * 0.72 * t))) for t in [j / 8 for j in range(9)]]
    A.tube(pts, lambda t: 0.034 * (1 - 0.35 * t) + 0.017 * math.exp(-((t - 0.93) / 0.09) ** 2), lambda t, u: mix(mix(STEM, MID, t * 1.6), TIP, (t - 0.72) / 0.2), lambda t, ph=ph, d=d: (t, ph, d.x, d.y), 7)
def sway(p, t, c, s):
    if t[0] > 0: w = 0.13 * t[0] ** 1.6; k = c * math.cos(t[1]) - s * math.sin(t[1]); q = c * math.sin(t[1]) + s * math.cos(t[1]); p.x += w * k; p.y += 0.5 * w * q; p.z += 0.22 * w * q * t[2]
    return p
A.build("SM_Anemone", sway).location = (3, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sealife.blend")); print("SEALIFE", len(Q.F), len(P.V), len(P.F), len(A.V), len(A.F))

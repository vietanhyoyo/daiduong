"""Bộ dựng vật mềm và đồ vật: màu gắn thẳng vào đỉnh, cử động bằng shape key (không cần xương, không cần nướng màu).
Mỗi vật lưu trong .blend để sửa tay được, đồng thời đóng gói thẳng cho web. Trên là +Z, mặt quay về +X.
"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webmesh import Pack, gl, get, tris
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); pi, sin, cos = math.pi, math.sin, math.cos
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def hexc(h): return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]  # màu để nguyên sRGB, trộn thẳng
def mix(a, b, t): t = max(0, min(1, t)); return [x + (y - x) * t for x, y in zip(a, b)]
def sst(a, b, x): t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def noise(p, k=1.0): p = p * k; return 0.5 + 0.25 * (sin(p.x * 1.7 + 2.1 * sin(p.y * 1.3)) + sin(p.y * 2.3 + p.z * 1.9 + 1.7 * sin(p.x * 1.1 + 4)))
CL = lambda c: c if callable(c) else (lambda *a: c)
class Part:
    def __init__(s, shine=0.4): s.V, s.F, s.C, s.S, s.T, s.shine = [], [], [], [], [], shine
    def _add(s, p, c, t): s.V.append(Vector(p)); s.C.append(list(c)); s.S.append(s.shine); s.T.append(t); return len(s.V) - 1
    def tube(s, pts, rad, col, seg=10, tag=None, flat=lambda t: 1.0, up=Z, caps=True):
        """Ống theo đường pts. rad(t), col(t, góc -1..1), flat(t) bóp bề ngang."""
        o, n, rad, col = len(s.V), len(pts), CL(rad), CL(col); u0 = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            if u0 is None: q = d.cross(up); q = q.normalized() if q.length > 1e-3 else d.cross(X).normalized(); u0 = q.cross(d)
            q = d.cross(u0).normalized(); u = q.cross(d); u0 = u; t = i / (n - 1)
            for j in range(seg): a = 2 * pi * j / seg; s._add(p + (q * cos(a) * flat(t) + u * sin(a)) * rad(t), col(t, sin(a)), tag(t) if callable(tag) else tag)
        for i in range(n - 1):
            for j in range(seg): a, b = o + i * seg + j, o + i * seg + (j + 1) % seg; s.F.append((a, b, b + seg, a + seg))
        if caps:
            for e, i, sg in ((pts[0], 0, -1), (pts[-1], n - 1, 1)):
                k = s._add(e, s.C[o + i * seg], s.T[o + i * seg]); r = [o + i * seg + j for j in range(seg)]
                for j in range(seg): f = (r[j], r[(j + 1) % seg], k); s.F.append(f if sg > 0 else f[::-1])
        return o
    def blob(s, c, r, col, tag=None, rings=10, seg=16, rot=None, warp=None):
        """Khối tròn: r là một số hoặc ba bán kính. col(hướng, điểm), warp(hướng, điểm) nắn hình."""
        o = len(s.V); c = Vector(c); r = Vector((r, r, r)) if not hasattr(r, "__len__") else Vector(r); col = CL(col)
        for i in range(rings + 1):
            th = pi * i / rings
            for j in range(seg if 0 < i < rings else 1):
                a = 2 * pi * j / seg; d = Vector((sin(th) * cos(a), sin(th) * sin(a), cos(th))); p = Vector((d.x * r.x, d.y * r.y, d.z * r.z)); p = warp(d, p) if warp else p; p = (rot @ p if rot else p) + c; s._add(p, col(d, p), tag(d, p) if callable(tag) else tag)
        at = lambda i, j: o if i == 0 else o + 1 + (rings - 1) * seg if i == rings else o + 1 + (i - 1) * seg + j % seg
        for i in range(rings):
            for j in range(seg):
                q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]; q = list(dict.fromkeys(q)); s.F.append(tuple(q))
        return o
    def lathe(s, prof, col, seg=24, tag=None, c=(0, 0, 0), wob=None):
        """Xoay quanh trục đứng. prof: [(bán kính, cao)]."""
        o = len(s.V); c = Vector(c); n = len(prof); col = CL(col)
        for i, (r, z) in enumerate(prof):
            for j in range(seg): a = 2 * pi * j / seg; k = wob(a, i / (n - 1)) if wob else 1; p = c + Vector((r * k * cos(a), r * k * sin(a), z)); s._add(p, col(i / (n - 1), a), tag)
        for i in range(n - 1):
            for j in range(seg): a, b = o + i * seg + j, o + i * seg + (j + 1) % seg; s.F.append((a, b, b + seg, a + seg))
        return o
    def sheet(s, pts, w, col, tag=None, thick=0.004, nrm=Y):
        """Tấm mỏng hai mặt: pts là lưới w cột. tag(i) cho từng đỉnh."""
        o = len(s.V); n = len(pts); h = n // w; col = CL(col)
        for sg in (1, -1):
            for i, p in enumerate(pts): s._add(p + nrm * sg * thick, col(i), tag(i) if callable(tag) else tag)
        for j in range(h - 1):
            for i in range(w - 1): a = o + j * w + i; q = (a, a + 1, a + w + 1, a + w); s.F += [q, tuple(x + n for x in q[::-1])]
        return o
    def box(s, c, size, col, bev=0.02, rot=None, tag=None, warp=None):
        """Hộp vát cạnh, mỗi mặt riêng đỉnh nên cạnh sắc nét."""
        c = Vector(c); h = [v / 2 for v in size]; col = CL(col); place = lambda p: c + (rot @ p if rot else p)
        def quad(ps): i = [s._add(place(warp(p) if warp else p), col(p), tag) for p in ps]; s.F.append(tuple(i))
        P = {}
        for ax in range(3):
            for sg in (1, -1):
                a, b = (ax + 1) % 3, (ax + 2) % 3; l = []
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = [0, 0, 0]; p[ax] = sg * h[ax]; p[a] = u * (h[a] - bev); p[b] = v * (h[b] - bev); l.append(Vector(p)); P[(ax, sg, u, v)] = Vector(p)
                quad(l if sg > 0 else l[::-1])
        for ax in range(3):
            a, b = (ax + 1) % 3, (ax + 2) % 3
            for su in (1, -1):
                for sv in (1, -1):  # cạnh song song trục ax, giữa mặt a(su) và mặt b(sv)
                    q = [P[(a, su, sv, -1)], P[(a, su, sv, 1)], P[(b, sv, 1, su)], P[(b, sv, -1, su)]]; quad(q if su * sv > 0 else q[::-1])
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1): q = [P[(0, sx, sy, sz)], P[(1, sy, sz, sx)], P[(2, sz, sx, sy)]]; quad(q if sx * sy * sz > 0 else q[::-1])
    def join(s, o, f=lambda p: p): b = len(s.V); s.V += [f(p) for p in o.V]; s.C += o.C; s.S += o.S; s.T += o.T; s.F += [tuple(i + b for i in q) for q in o.F]
    def build(s, name, keys=(), at=(0, 0, 0)):
        """keys: [(tên, hàm(p, tag) -> p mới)]"""
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.location = at
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); a = me.color_attributes.new("Col", "BYTE_COLOR", "POINT"); a.data.foreach_set("color_srgb", [v for c in s.C for v in (*[max(0, min(1, x)) for x in c], 1)]); me.attributes.new("shine", "FLOAT", "POINT").data.foreach_set("value", s.S)
        if keys:
            ob.shape_key_add(name="Goc", from_mix=False)
            for k, fn in keys: kb = ob.shape_key_add(name=k, from_mix=False); kb.slider_min = -1; kb.value = 0; kb.data.foreach_set("co", [v for i, p in enumerate(s.V) for v in fn(p.copy(), s.T[i])])
        m = bpy.data.materials.new("MAT_" + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; at_ = nt.nodes.new("ShaderNodeAttribute"); at_.attribute_name = "Col"; nt.links.new(at_.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.4; me.materials.append(m); return ob
def pack(P, ob, name):
    me = ob.data; n = len(me.vertices); keys = me.shape_keys; col = np.ones((n, 4), np.float32); col[:, :3] = get(me.color_attributes["Col"].data, "color_srgb", n, 4)[:, :3]; col[:, 3] = get(me.attributes["shine"].data, "value", n, 1); M = []
    if keys: k0 = keys.key_blocks[0]; b0 = get(k0.data, "co", n); n0 = np.array(k0.normals_vertex_get()).reshape(-1, 3); M = [(gl(get(k.data, "co", n) - b0), gl(np.array(k.normals_vertex_get()).reshape(-1, 3) - n0)) for k in keys.key_blocks[1:]]
    lv = get(me.loops, "vertex_index", len(me.loops), 1, np.int32); P.mesh(name, gl(get(me.vertices, "co", n)), gl(get(me.vertices, "normal", n)), col, lv[tris(me)], morphs=M)
def sheet_png(path, objs, cols=4, size=300, view=(1.2, -5, 1.6)):
    """Ảnh xem thử nhiều vật trên một tấm."""
    s = sc; cd = bpy.data.cameras.new("C"); cd.type = "ORTHO"; cam = bpy.data.objects.new("C", cd); s.collection.objects.link(cam); s.camera = cam
    for loc, e in (((-2, -4, 5), 3.0), ((3, -4, -1), 1.0)): l = bpy.data.lights.new("L", "SUN"); l.energy = e; o = bpy.data.objects.new("L", l); s.collection.objects.link(o); o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.65, 0.8, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    r = s.render; r.engine = "BLENDER_EEVEE"; r.resolution_x = r.resolution_y = size; s.eevee.taa_render_samples = 8; s.view_settings.view_transform = "Standard"
    for i, o in enumerate(objs):
        for q in objs: q.hide_render = q != o
        b = [o.matrix_world @ Vector(c) for c in o.bound_box]; c = sum(b, Vector()) / 8; R = max((q - c).length for q in b); cd.ortho_scale = R * 2.05; cam.location = c + Vector(view).normalized() * (R * 4 + 2); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.clip_end = 100; r.filepath = f"{path}.{i:02d}.png"; bpy.ops.render.render(write_still=True)
    for q in objs: q.hide_render = False
def save_blend(name): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", name))

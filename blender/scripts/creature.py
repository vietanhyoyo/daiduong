"""Bộ dựng sinh vật không có dáng cá: cá ngựa, sứa, bạch tuộc, cá đuối, rùa biển. Mỗi con ghép từ nhiều tấm lưới viết bằng công thức,
da vẽ thẳng vào ảnh như realfish.py, xương và động tác viết theo từng khung. Mặt quay về +X, trên là +Z.
Chạy: Blender --background --factory-startup --python blender/scripts/creature.py -- Turtle 1024 web/data
Ra: blender/<loài>.blend và web/data/<loài>.{bin,json,png} + <loài>_n.png + icon_<loài>.png, cùng khuôn với cá.
"""
import bpy, copy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from webmesh import Pack, gl
from paintkit import *
from realfish import Mesh, eye_mesh, eye_paint, hermite, image, material
KEYS = ["puff", "thin", "mouth_open", "mouth_sad"]; TAU = 2 * math.pi


# ------------------------------------------------------------------ hình
def table(x, pts):
    """Đường cong mượt qua bảng [(x, giá trị)], x tăng hoặc giảm đều được."""
    p = sorted(pts); return hermite([a for a, _ in p], [[b] for _, b in p], np.clip(np.asarray(x, float).ravel(), p[0][0], p[-1][0]))[:, 0].reshape(np.shape(x))
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def sweep(C, ra, rb, up=(0, 1, 0), shape=None, n=300):
    """Ống cuốn quanh đường C. rb: nửa bề theo hướng up, ra: nửa bề theo hướng còn lại (v = 0 nằm về phía up x hướng đi). Trả về fn(u, v) và bề dài."""
    C = np.array(C, float); C = np.insert(C, 1, 0, 1) if C.shape[1] == 2 else C; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); L = s[-1]; s /= L; t = np.linspace(0, 1, n); X = hermite(s, C, t); T = unit(np.gradient(X, axis=0)); up = np.array(up, float); B = unit(up - T * (T @ up)[:, None]); A = np.cross(B, T); R = hermite(s, np.stack([ra, rb], 1).astype(float), t)
    def fn(u, v):
        g = lambda M: np.stack([np.interp(u, t, M[:, k]) for k in range(M.shape[1])], -1); th = TAU * v; r = g(R); k = 1 if shape is None else shape(th, u); return g(X) + g(A) * (np.cos(th) * r[..., 0] * k)[..., None] + g(B) * (np.sin(th) * r[..., 1] * k)[..., None]
    fn.at = lambda u: np.array([np.interp(u, t, X[:, k]) for k in range(3)]); fn.L = L; return fn
def ang(th, c):
    """Góc lệch ngắn nhất giữa th và c (độ ra radian)."""
    return np.abs((th - math.radians(c) + math.pi) % TAU - math.pi)


class Patch:
    """fn(u, v) -> điểm. res: số ô theo u, v ở bản nét nhất. size: cỡ ảnh da theo đơn vị mô hình. w(P, u, v) -> trọng số xương."""
    def __init__(p, name, fn, res, size, paint, w, us=None, vs=None, lod=(1, .55, .30), lods=(0, 1, 2), glow=None, share=None, least=(3, 3)): p.name, p.fn, p.res, p.size, p.paint, p.w, p.us, p.vs, p.lod, p.lods, p.glow, p.share, p.least = name, fn, res, size, paint, w, us, vs, lod, lods, glow, share or name, least
    def mesh(p, l):
        u = p.us(l) if p.us else np.linspace(0, 1, max(p.least[0], round(p.res[0] * p.lod[l])) + 1); v = p.vs(l) if p.vs else np.linspace(0, 1, max(p.least[1], round(p.res[1] * p.lod[l])) + 1); U, V = np.meshgrid(u, v, indexing="ij"); P = p.fn(U, V); n, m = U.shape
        F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]; F = [f for f in F if min(np.linalg.norm(P.reshape(-1, 3)[f[a]] - P.reshape(-1, 3)[f[(a + 2) % 4]]) for a in (0, 1)) > 1e-7]
        x = Mesh(P.reshape(-1, 3), F, np.stack([U, V], 2).reshape(-1, 2)); x.cell = p.share; x.U, x.VV = U.ravel(), V.ravel(); return x
def flip(p, **k):
    """Bản đối xứng bên phải, dùng chung ảnh da và đổi xương _L thành _R."""
    q = copy.copy(p); q.name = p.name.replace("_L", "_R"); q.fn = lambda u, v: p.fn(u, v) * [1, -1, 1]; q.w = lambda P, u, v: {n.replace("_L", "_R"): x for n, x in p.w(P * [1, -1, 1], u, v).items()}; q.mir = True; [setattr(q, a, b) for a, b in k.items()]; return q
def chain(names, stops, soft=.5):
    """Trọng số nối tiếp dọc theo u: xương i giữ đoạn từ stops[i] tới stops[i + 1]."""
    def w(P, u, v):
        k = [np.ones_like(u)]
        for a, b in zip(stops[1:], stops[:-1]): d = (a - b) * soft; k.append(sstep(a - d, a + d, u))
        k.append(np.zeros_like(u)); return {n: k[i] - np.minimum(k[i], k[i + 1]) if i + 1 < len(names) else k[i] for i, n in enumerate(names)}
    return w
def solo(name): return lambda P, u, v: {name: np.ones_like(u)}
def tri(q, f, k):
    """Vân 3 chiều không lộ chỗ nối: f(x, y) vẽ theo ba hướng rồi trộn theo pháp tuyến."""
    w = np.abs(q.N) ** 4; w /= w.sum(-1, keepdims=True) + 1e-9; x, y, z = q.X * k, q.Y * k, q.Z * k; return f(y + 7.3, z) * w[..., 0] + f(x, z + 3.1) * w[..., 1] + f(x + 5.7, y) * w[..., 2]


# ------------------------------------------------------------------ dựng
def build(sp, SIZE, out):
    NAME = sp["name"]; low = NAME.lower(); parts = sp["parts"]; eyes = sp.get("eyes", []); pad = 5; cells = {}
    for p in parts: cells.setdefault(p.share, p)
    # --- ảnh da: thử độ nét lớn nhất còn xếp vừa
    ey = sp.get("eye_px", 96); D = 900.0
    while True:
        items = sorted([(n, max(20, int(p.size[0] * D)), max(20, int(p.size[1] * D))) for n, p in cells.items()] + ([("eye", ey, ey)] if eyes else []), key=lambda t: -t[2]); rects = {}; x, y, row, ok = pad + 6, pad, 0, True
        for n, w, h in items:
            if x + w + pad > SIZE: x = pad; y += row + 2 * pad; row = 0
            if w + 2 * pad > SIZE or y + h + pad > SIZE: ok = False; break
            rects[n] = (x, y, w, h); x += w + 2 * pad; row = max(row, h)
        if ok: break
        D *= .97
    print(NAME, "ảnh", SIZE, "điểm/đơn vị", round(D)); RGB = np.zeros((SIZE, SIZE, 3), np.float32); A = np.ones((SIZE, SIZE), np.float32); G = np.full((SIZE, SIZE), .4, np.float32); H = np.zeros((SIZE, SIZE), np.float32); PX = np.full((SIZE, SIZE, 2), 1 / D, np.float32)
    for n, (x, y, w, h) in rects.items():
        if n == "eye": r, g, _ = sp.get("eye_paint", eye_paint)(w, eyes[0]["vis"], **sp["iris"]); RGB[y:y + w, x:x + w], G[y:y + w, x:x + w] = r, g; edge(RGB, x, y, w, w, pad); edge(G, x, y, w, w, pad); continue
        p = cells[n]; sy, sx = np.mgrid[-pad:h + pad, -pad:w + pad].astype(np.float32); u, v = np.clip((sx + .5) / w, 0, 1), np.clip((sy + .5) / h, 0, 1); P = p.fn(u, v); e = .5 / 256; du = p.fn(np.clip(u + e, 0, 1), v) - p.fn(np.clip(u - e, 0, 1), v); dv = p.fn(u, np.clip(v + e, 0, 1)) - p.fn(u, np.clip(v - e, 0, 1)); N = unit(np.cross(du, dv)); mid = p.fn(u, np.full_like(v, .5)) if p.name[:1].islower() else P
        q = Ctx(u=u, v=v, X=P[..., 0], Y=P[..., 1], Z=P[..., 2], P=P, N=N, D=D, w=p.size[0], h=p.size[1]); col, al, g, hh = p.paint(q); t = np.s_[y - pad:y + h + pad, x - pad:x + w + pad]; RGB[t], A[t], G[t], H[t] = col, al, g, hh
    gy, gx = np.gradient(H); nx, ny = -gx * D, -gy * D; l = np.sqrt(nx * nx + ny * ny + 1); nx, ny = nx / l, ny / l; os.makedirs(out, exist_ok=True); col = image(f"{low}_color", np.dstack([RGB, A]), f"{out}/{low}.png"); dat = image(f"{low}_data", np.dstack([nx * .5 + .5, ny * .5 + .5, G, np.ones_like(G)]), f"{out}/{low}_n.png", True)
    def place(m): x, y, w, h = rects[m.cell]; return np.stack([(x + m.uv[:, 0] * w) / SIZE, (y + m.uv[:, 1] * h) / SIZE], 1)
    # --- cảnh, xương
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    for q in list(bpy.data.collections): bpy.data.collections.remove(q)
    sc = bpy.context.scene; sc.render.fps = 24; COL, STAGE = [bpy.data.collections.new(n) for n in (f"COL_{NAME}", "COL_Stage")]; [sc.collection.children.link(q) for q in (COL, STAGE)]; RIG = {"root": ((0, 0, 0), None), "body": ((0, 0, 0), "root"), **sp["rig"]}
    for i, e in enumerate(eyes): RIG[f"eye_{'LR'[i]}"] = (tuple(e["c"]), e.get("bone", "body"))
    assert len(RIG) <= 40, len(RIG); ad = bpy.data.armatures.new(f"ARM_{NAME}"); ARM = bpy.data.objects.new(f"ARM_{NAME}", ad); COL.objects.link(ARM); bpy.context.view_layer.objects.active = ARM; bpy.ops.object.mode_set(mode="EDIT")
    for n, (head, parent) in RIG.items():
        e = ad.edit_bones.new(n); e.head = head; e.tail = Vector(head) + Vector((0, .12, 0)); e.roll = 0
        if parent: e.parent = ad.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT"); names = [q.name for q in ad.bones]; heads = {n: np.array(RIG[n][0], float) for n in names}; order = list(RIG)
    for p in ARM.pose.bones: p.rotation_mode = "QUATERNION"
    for q in KEYS + ["pale"]: ARM[q] = 0.0; ARM.id_properties_ui(q).update(min=-2.0, max=2.0, default=0.0)
    # --- lưới từng bản nét
    M = sp.get("morph", {})
    def make(l):
        L = []
        for p in parts:
            if l not in p.lods: continue
            m = p.mesh(l); w = p.w(m.V, m.U, m.VV); m.em = np.broadcast_to(p.glow(m.U, m.VV) if callable(p.glow) else (p.glow or 0.0), len(m.V)); mir = [1, -1, 1] if getattr(p, "mir", False) else [1, 1, 1]; L.append((p.name, m, [M[k](m.V * mir, p, m.U, m.VV) * mir if k in M else m.V for k in KEYS], w))
        for i, e in enumerate(eyes): m = eye_mesh({**e, **{k: np.array(e[k]) * [1, 1 - 2 * i, 1] for k in "cg"}}, 1 - 2 * i, *((8, 20), (4, 12), (2, 8))[l]); m.em = np.zeros(len(m.V)); c = np.array([e["c"]], float); L.append((f"Eye_{'LR'[i]}", m, [m.V + (M[k](c * [1, 1 - 2 * i, 1], None, np.zeros(1), np.zeros(1)) * [1, 1 - 2 * i, 1] - c) if k in M else m.V for k in KEYS], {f"eye_{'LR'[i]}": np.ones(len(m.V))}))
        return L
    mat = material(NAME, col, dat); L0 = make(0)
    for n, m, mo, w in L0:
        me = bpy.data.meshes.new(f"SM_{NAME}_{n}"); me.from_pydata(m.V.tolist(), [], [tuple(int(i) for i in f) for f in m.F]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); uv = place(m); lay = me.uv_layers.new(name="UV"); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); lay.data.foreach_set("uv", uv[vi].ravel().astype(np.float32)); me.materials.append(mat); ob = bpy.data.objects.new(me.name, me); COL.objects.link(ob)
        if any(np.abs(q - m.V).max() > 1e-6 for q in mo):
            ob.shape_key_add(name="Basis", from_mix=False)
            for key, q in zip(KEYS, mo):
                kb = ob.shape_key_add(name=key, from_mix=False); kb.slider_min, kb.slider_max = -.5, 1.5; kb.data.foreach_set("co", q.ravel().astype(np.float32)); d = kb.driver_add("value").driver; d.type = "SCRIPTED"; v = d.variables.new(); v.name = "k"; v.targets[0].id = ARM; v.targets[0].data_path = f'["{key}"]'; d.expression = "k"
        for bn, ws in w.items():
            vg = ob.vertex_groups.new(name=bn); [vg.add([i], float(x), "REPLACE") for i, x in enumerate(ws) if x > .002]
        ob.parent = ARM; ob.modifiers.new("Armature", "ARMATURE").object = ARM
    # --- động tác: act(tên, t) -> ({xương: (rx, ry, rz[, dx, dy, dz])}, {thanh trượt}). Góc tính theo độ quanh trục thế giới
    ARM.animation_data_create(); clips, data = {}, []; Cm = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]); Ci = Cm.T
    for nm, (T, loop) in sp["clips"].items():
        a = bpy.data.actions.new(f"AN_{NAME}_{nm}"); a.use_fake_user = True; ARM.animation_data.action = a; a["frames"], a["loop"] = T, loop; clips[nm] = {"at": len(data), "frames": T, "loop": loop}; used = set()
        for f in range(T + 1):
            pose, sl = sp["act"](nm, f / T); used |= set(pose); W = {}
            for n in order:
                r = np.array(pose.get(n, (0, 0, 0)), float); v = Vector(np.radians(r[:3])); R = Matrix.Rotation(v.length, 4, v.normalized()) if v.length > 1e-6 else Matrix(); L = np.array(Matrix.Translation(Vector(r[3:] if len(r) > 3 else (0, 0, 0))) @ R); p = RIG[n][1]; S = np.eye(4); S[:3, 3] = heads[n] - (heads[p] if p else 0); W[n] = (W[p] if p else np.eye(4)) @ S @ L
                if n in used and (f % 2 == 0 or f == T): pb = ARM.pose.bones[n]; pb.rotation_quaternion = R.to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f); pb.location = r[3:] if len(r) > 3 else (0, 0, 0); pb.keyframe_insert("location", frame=f)
            for k in KEYS + ["pale"]:
                ARM[k] = float(sl.get(k, 0))
                if f % 2 == 0 or f == T: ARM.keyframe_insert(f'["{k}"]', frame=f)
            row = []
            for n in names: Q = np.eye(4); Q[:3, 3] = -heads[n]; row += (Cm @ W[n] @ Q @ Ci)[:3].ravel().tolist()
            data.append(row + [float(sl.get(k, 0)) for k in KEYS + ["pale"]])
        for pb in ARM.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    # --- xuất cho web
    K = Pack(out)
    for l in range(3):
        O = {k: [] for k in ("p", "n", "uv", "j", "w", "c")}; Mo = [[] for _ in KEYS]; Mn = [[] for _ in KEYS]; I = []; off = 0
        for n, m, mo, w in (L0 if l == 0 else make(l)):
            nor = m.normals(); Wt = np.zeros((len(m.V), len(names)))
            for bn, ws in w.items(): Wt[:, names.index(bn)] += ws
            jo = np.argsort(-Wt, 1)[:, :4]; ww = np.take_along_axis(Wt, jo, 1); ww /= np.maximum(ww.sum(1, keepdims=True), 1e-6); c = np.ones((len(m.V), 4)); c[:, 0] = 1 - m.em; O["p"].append(gl(m.V)); O["n"].append(gl(nor)); O["uv"].append(place(m)); O["j"].append(jo); O["w"].append(ww); O["c"].append(c)
            for i, q in enumerate(mo): same = np.abs(q - m.V).max() < 1e-6; Mo[i].append(gl(q - m.V)); Mn[i].append(gl(0 * nor if same else m.normals(q) - nor))
            I.append(m.tri + off); off += len(m.V)
        cat = np.concatenate; K.mesh(f"{low}{l}", cat(O["p"]), cat(O["n"]), cat(O["c"]), cat(I).ravel(), cat(O["uv"]), cat(O["j"]), cat(O["w"]), [(cat(a), cat(d)) for a, d in zip(Mo, Mn)])
    B = np.array(data, "<f4"); K.meta.update(anim=K.put(B), stride=B.shape[1], clips=clips, bones=names); K.meta["mouth"] = [float(x) for x in gl(np.array(sp["mouth"]))[0]]; K.save(low)
    # --- máy quay, đèn, ảnh nhỏ
    rig = bpy.data.objects.new("CTRL_View", None); rig.rotation_euler.z = math.radians(44); STAGE.objects.link(rig); cd = bpy.data.cameras.new("CAM"); cd.type, cd.ortho_scale = "ORTHO", sp.get("icon", 2.6); cam = bpy.data.objects.new("CAM", cd); cam.location = (0, -8, 1.15 + sp.get("icon_z", 0)); cam.rotation_euler = (math.radians(81.8), 0, 0); cam.parent = rig; STAGE.objects.link(cam); sc.camera = cam
    for n, kind, loc, e, color, sz in (("Key", "SUN", (-1.2, -2.6, 6.5), 3.4, "#fff6e6", 0), ("Fill", "AREA", (4, -5, .5), 90, "#bfe3ff", 4), ("Rim", "AREA", (1.5, 4.5, 3.2), 160, "#d4f0ff", 5)):
        d = bpy.data.lights.new(n, kind); d.energy, d.color = e, hexc(color)
        if sz: d.size = sz
        o = bpy.data.objects.new("LGT_" + n, d); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.parent = rig; STAGE.objects.link(o)
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.10, .30, .45, 1); bg.inputs[1].default_value = .8; rd = sc.render; rd.engine = "BLENDER_EEVEE"; rd.resolution_x = rd.resolution_y = 512; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; rd.film_transparent = True; rd.image_settings.color_mode = "RGBA"; ARM.animation_data.action = bpy.data.actions[f"AN_{NAME}_Swim"]; sc.frame_set(6); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", f"{low}.blend"))
    rd.filepath = f"{out}/icon_{low}.png"; bpy.ops.render.render(write_still=True); print("BUILD OK", NAME, len(RIG), "xương")


if __name__ == "__main__":
    import creatures
    a = sys.argv[sys.argv.index("--") + 1:]; build(creatures.make(a[0]), int(a[1]), os.path.abspath(a[2]))

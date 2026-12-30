"""Một loài cá -> dữ liệu web, ba độ nét. Chạy: Blender --background blender/puffer.blend --python blender/scripts/export_fish_web.py -- Puffer 2048 web/data"""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webmesh import Pack, gl, get, tris
NAME, SIZE, out = sys.argv[-3], int(sys.argv[-2]), os.path.abspath(sys.argv[-1]); low = NAME.lower(); sc = bpy.context.scene; P = Pack(out)
arm = bpy.data.objects[f"ARM_{NAME}"]; bones = [b.name for b in arm.data.bones]; KEYS = ["puff", "thin", "mouth_open", "mouth_sad"]
for t in arm.animation_data.nla_tracks: t.mute = True
arm.animation_data.action = None
for b in arm.pose.bones: b.matrix_basis = Matrix()
for k in list(arm.keys()):
    if isinstance(arm[k], float): arm[k] = 0.0
arm.data.pose_position = "REST"; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
src = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(f"SM_{NAME}")]
TEX = ("Body", "Eye_", "lid_"); objs = []
for o in src:
    keyed = o.data.shape_keys
    if keyed: me = o.data.copy()
    else:
        for m in o.modifiers: m.show_viewport = m.type != "ARMATURE"
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    c = bpy.data.objects.new("W_" + o.name, me); sc.collection.objects.link(c)
    vals = {}
    if keyed:
        base = keyed.key_blocks[0]; n = len(me.vertices)
        b0 = get(base.data, "co", n); n0 = np.array(base.normals_vertex_get(), np.float32).reshape(-1, 3)
        for k in keyed.key_blocks[1:]: vals[k.name] = (get(k.data, "co", n) - b0, np.array(k.normals_vertex_get(), np.float32).reshape(-1, 3) - n0)
        c.shape_key_clear()
    names = [g.name for g in o.vertex_groups]
    objs.append((o, c, vals, names, any(t in o.name for t in TEX)))
for o in src: o.hide_render = True
# --- nướng màu
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.device = "CPU"
b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True; b.margin = 12
def select(l):
    bpy.ops.object.select_all(action="DESELECT")
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active = l[0]
tex = [c for _, c, _, _, t in objs if t]; select(tex)
for c in tex:
    while c.data.uv_layers: c.data.uv_layers.remove(c.data.uv_layers[0])
    c.data.uv_layers.new(name="UV")
def own_uv(me):
    """Dùng cách trải do fishkit ghi sẵn: thân là sáu mặt khối lập phương, mắt và mí là mảng tròn."""
    A = me.attributes; kind = "cube" if "cube" in A else "polar" if "polar" in A else None
    if not kind: return False
    v = get(A[kind].data, "vector", len(me.vertices)); uv = me.uv_layers["UV"].data
    for p in me.polygons:
        ids = list(p.vertices); q = v[ids]
        if kind == "cube":
            m = q.mean(0); a = int(np.abs(m).argmax()); i, j = (a + 1) % 3, (a + 2) % 3; f = a * 2 + (m[a] < 0); w = np.stack([q[:, i], q[:, j]], 1) / np.abs(q[:, a:a + 1]); w = np.arctan(w) / (math.pi / 4) * 0.48 + np.array([f % 3, f // 3])
        else: w = q[:, :2] * 0.48
        for l, u in zip(p.loop_indices, w): uv[l].uv = u
    return True
auto = [c for c in tex if not own_uv(c.data)]
if auto: select(auto); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006); bpy.ops.object.mode_set(mode="OBJECT")
if len(auto) < len(tex): select(tex); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=0.012, rotate=False); bpy.ops.object.mode_set(mode="OBJECT")
select(tex); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.seams_from_islands(); bpy.ops.object.mode_set(mode="OBJECT")
img = bpy.data.images.new("bake", SIZE, SIZE)
for c in tex:
    for i, s in enumerate(c.material_slots):
        nt = s.material.node_tree; n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; nt.nodes.active = n
bpy.ops.object.bake(type="DIFFUSE", target="IMAGE_TEXTURES")
px = np.array(img.pixels[:], np.float32).reshape(SIZE, SIZE, 4); px[:12, :12] = 1; img.pixels = px.ravel()
img.filepath_raw = f"{out}/{low}.png"; img.file_format = "PNG"; img.save()
vc = [c for _, c, _, _, t in objs if not t]; select(vc)
for c in vc:
    a = c.data.color_attributes.new("Bake", "BYTE_COLOR", "POINT"); c.data.color_attributes.active_color = a
bpy.ops.object.bake(type="DIFFUSE", target="VERTEX_COLORS")
# --- gộp thành một lưới. Kênh alpha của màu là độ bóng.
SHINE = {"Skin": 0.35, "Fin": 0.45, "Eye": 0.95, "Glint": 1.0, "Lip": 0.6, "Mouth": 0.25, "Tooth": 0.8}
RATIO = [None, 0.30, 0.075]  # phần tam giác giữ lại ở mỗi độ nét
def decimate(c, ratio):
    n = sum(len(p.vertices) - 2 for p in c.data.polygons); m = c.modifiers.new("D", "DECIMATE"); m.ratio = min(1, max(ratio, 36 / n)); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); c.modifiers.remove(m); return me
mouth = None
for lod, ratio in enumerate(RATIO):
    V = {k: [] for k in ("pos", "nor", "col", "uv", "j", "w")}; MD = [[] for _ in KEYS]; MN = [[] for _ in KEYS]; I = []; off = 0
    for o, c, vals, names, t in objs:
        src_me = c.data; me = src_me if ratio is None else decimate(c, ratio); n0, n, nl = len(src_me.vertices), len(me.vertices), len(me.loops); pos = get(me.vertices, "co", n); nor = get(me.vertices, "normal", n)
        if ratio is None: near = np.arange(n)
        else:  # đỉnh của bản nhẹ mượn biến dạng, màu, trọng số từ đỉnh gốc gần nhất
            kd = KDTree(n0); [kd.insert(v.co, v.index) for v in src_me.vertices]; kd.balance(); near = np.array([kd.find(v.co)[1] for v in me.vertices])
        lv = get(me.loops, "vertex_index", nl, 1, np.int32); luv = get(me.uv_layers["UV"].data, "uv", nl, 2) if t else np.full((nl, 2), 0.002, np.float32)
        _, first, inv = np.unique(np.concatenate([lv[:, None], np.round(luv * 65535).astype(np.int64)], 1), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = lv[first]
        if "Lips" in o.name and lod == 0: mouth = pos.mean(0)
        col = np.ones((len(v), 4), np.float32)
        if not t: col[:, :3] = get(src_me.color_attributes["Bake"].data, "color_srgb", n0, 4)[near][v][:, :3]
        col[:, 3] = SHINE[o.material_slots[0].material.name.split("_")[-1]]; J = np.zeros((n0, 4), np.int32); Wt = np.zeros((n0, 4), np.float32)
        for q in src_me.vertices:
            g = sorted(((x.weight, bones.index(names[x.group])) for x in q.groups if names[x.group] in bones), reverse=True)[:4]; s = sum(a for a, _ in g) or 1; assert g, o.name
            for i, (a, bi) in enumerate(g): J[q.index, i] = bi; Wt[q.index, i] = a / s
        V["pos"].append(gl(pos[v])); V["nor"].append(gl(nor[v])); V["col"].append(col); V["uv"].append(luv[first]); V["j"].append(J[near][v]); V["w"].append(Wt[near][v])
        for i, k in enumerate(KEYS):
            d, dn = vals.get(k, (np.zeros((n0, 3)), np.zeros((n0, 3)))); MD[i].append(gl(d[near][v])); MN[i].append(gl(dn[near][v]))
        I.append(inv[tris(me)] + off); off += len(v)
    cat = np.concatenate
    P.mesh(f"{low}{lod}", cat(V["pos"]), cat(V["nor"]), cat(V["col"]), cat(I), cat(V["uv"]), cat(V["j"]), cat(V["w"]), [(cat(a), cat(b_)) for a, b_ in zip(MD, MN)])
# --- animation: ma trận da của từng xương ở từng khung
arm.data.pose_position = "POSE"; Cm = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); Ci = Cm.inverted()
rest = [b.matrix_local.inverted() for b in arm.data.bones]; clips = {}; data = []
for nm in ("Swim", "Turn", "Chase", "Eat", "Happy", "Hungry", "Weak", "Refuse"):
    a = bpy.data.actions[f"AN_{NAME}_{nm}"]; arm.animation_data.action = a; T = int(a["frames"]); clips[nm] = {"at": len(data), "frames": T, "loop": bool(a["loop"])}
    for f in range(T + 1):
        sc.frame_set(f); fix = Matrix()
        if nm == "Turn":  # hướng quay do game điều khiển, chỉ giữ phần uốn mình
            h = arm.pose.bones["root"].head; h = Matrix.Translation(h); fix = h @ Matrix.Rotation(-arm.pose.bones["root"].rotation_euler.z, 4, "Z") @ h.inverted()
        row = []
        for b_, r in zip(arm.pose.bones, rest):
            m = Cm @ (fix @ b_.matrix @ r) @ Ci; row += [m[i][j] for i in range(3) for j in range(4)]
        data.append(row + [arm[k] for k in KEYS] + [arm["pale"]])
A = np.array(data, "<f4"); P.meta["anim"] = P.put(A); P.meta["stride"] = A.shape[1]; P.meta["clips"] = clips; P.meta["bones"] = bones
P.meta["mouth"] = [float(x) for x in gl(mouth)[0]]; P.meta["eye"] = {s: [float(x) for x in gl(list(arm.data.bones[f"eye_base_{s}"].head_local))[0]] for s in "LR"}
print("CLIPS", clips, "mouth", P.meta["mouth"]); P.save(low)

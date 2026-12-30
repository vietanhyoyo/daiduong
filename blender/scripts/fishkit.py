"""Bộ dựng cá thân thon dùng chung: khung xương, mắt, mí, miệng, vây, 8 animation giống cá nóc.
Script của từng loài đặt SPEC rồi exec file này (xem build_clown.py). Cá quay mặt về +X, trên là +Z.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
NAME = SPEC["name"]; VIEW_YAW = 44.0
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
scene = bpy.context.scene; scene.render.fps = 24
def collection(n):
    c = bpy.data.collections.new(n); scene.collection.children.link(c); return c
COL, STAGE = collection(f"COL_{NAME}"), collection("COL_Stage")
def mesh_object(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob = bpy.data.objects.new(name, me); COL.objects.link(ob); me.materials.append(mat); return ob
def attr_float(ob, name, v): ob.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", v)
def attr_vec(ob, name, v): ob.data.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [c for p in v for c in p])
def shape_key(ob, name, coords):
    if not ob.data.shape_keys: ob.shape_key_add(name="Basis", from_mix=False)
    k = ob.shape_key_add(name=name, from_mix=False); k.slider_min, k.slider_max = -0.5, 1.5; k.data.foreach_set("co", [c for v in coords for c in v])
def weights(ob, table):
    for bone_, ws in table.items():
        vg = ob.vertex_groups.new(name=bone_)
        for i, w in enumerate(ws):
            if w > 0.0005: vg.add([i], w, "REPLACE")

# ------------------------------------------------------------------ thân
def quad_sphere(n):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n - 1, use_grid_fill=True); bm.verts.ensure_lookup_table()
    vs = [Vector([math.tan(c * math.pi / 4) for c in v.co]).normalized() for v in bm.verts]; fs = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return vs, fs
dirs, body_faces = quad_sphere(SPEC.get("body_n", 32)); body_verts = [SPEC["body"](u, sstep) for u in dirs]
BVH = BVHTree.FromPolygons(body_verts, body_faces); C = Vector((0.04, 0, 0))
def f_puff(p):
    """Căng bụng: thân cá thường chỉ tròn lên một chút, không phồng như cá nóc."""
    x, y, z = p; w = sstep(-0.9, -0.2, x) * (1 - sstep(0.45, 0.95, x)); return Vector((x, y * (1 + 0.22 * w), z * (1 + (0.14 if z < 0 else 0.05) * w)))
def f_thin(p):
    x, y, z = p; w = sstep(-0.95, -0.25, x) * (1 - sstep(0.30, 0.85, x)); return Vector((x, y * (1 - 0.20 * w), z * (1 - (0.26 if z < 0 else 0.05) * w)))
def body_weights(x):
    t1, t2 = 1 - sstep(-0.72, -0.22, x), 1 - sstep(-1.08, -0.70, x); return 1 - t1, t1 * (1 - t2), t1 * t2
def weight_table(xs):
    ws = [body_weights(x) for x in xs]; return {b: [w[i] for w in ws] for i, b in enumerate(("body", "tail_01", "tail_02"))}

# ------------------------------------------------------------------ vật liệu
def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o, b = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], o.inputs[0]); b.inputs["Roughness"].default_value = 0.42; return m, nt, b
def node(nt, kind, **p):
    n = nt.nodes.new(kind)
    for k, v in p.items(): setattr(n, k, v)
    return n
def put(nt, sock, v):
    if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, sock)
    else: sock.default_value = v
def attr_node(nt, name, out="Fac"): return node(nt, "ShaderNodeAttribute", attribute_name=name).outputs[out]
def mix(nt, f, a, b):
    n = node(nt, "ShaderNodeMix", data_type="RGBA", clamp_factor=True)
    for i, v in ((0, f), (6, a), (7, b)): put(nt, n.inputs[i], v)
    return n.outputs[2]
def ramp(nt, val, a, b, lo=0.0, hi=1.0):
    n = node(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); put(nt, n.inputs[0], val)
    for i, v in enumerate((a, b, lo, hi), 1): n.inputs[i].default_value = v
    return n.outputs[0]
def op(nt, o, *a):
    n = node(nt, "ShaderNodeMath", operation=o)
    for s, v in zip(n.inputs, a): put(nt, s, v)
    return n.outputs[0]
def rest_xyz(nt):
    s = node(nt, "ShaderNodeSeparateXYZ"); nt.links.new(attr_node(nt, "rest", "Vector"), s.inputs[0]); return s.outputs
def mat_flat(name, h, rough=0.4):
    m, nt, b = new_mat(name); b.inputs["Base Color"].default_value = lin(h); b.inputs["Roughness"].default_value = rough; return m
M_, nt, b = new_mat(f"MAT_{NAME}_Skin"); col = SPEC["skin"](nt, rest_xyz(nt), globals())
col = mix(nt, op(nt, "MULTIPLY", attr_node(nt, "blush"), 0.6), col, lin(SPEC.get("blush", "#ff7f73"))); col = mix(nt, op(nt, "MULTIPLY", attr_node(nt, "rim"), 0.85), col, lin(SPEC["rim"]))
nt.links.new(col, b.inputs["Base Color"]); SKIN = M_
M_, nt, b = new_mat(f"MAT_{NAME}_Fin"); nt.links.new(SPEC["fin"](nt, attr_node(nt, "fin_s"), attr_node(nt, "fin_ray"), globals()), b.inputs["Base Color"]); FIN = M_
M_, nt, b = new_mat(f"MAT_{NAME}_Eye"); a = attr_node(nt, "ang"); i0, i1 = SPEC["iris"]
col = mix(nt, ramp(nt, a, 31, 33.5), lin("#120c0a"), mix(nt, ramp(nt, a, 33, 46), lin(i0), lin(i1))); col = mix(nt, ramp(nt, a, 46, 49), col, lin("#2a1810")); col = mix(nt, ramp(nt, a, 49.5, 52), col, lin("#ffffff"))
nt.links.new(col, b.inputs["Base Color"]); EYE = M_
LIP, GLINT = mat_flat(f"MAT_{NAME}_Lip", SPEC["lip"]), mat_flat(f"MAT_{NAME}_Glint", "#ffffff", 0.2)
M_, nt, b = new_mat(f"MAT_{NAME}_Mouth"); nt.links.new(mix(nt, attr_node(nt, "tongue"), lin("#5a1420"), lin("#ff7d86")), b.inputs["Base Color"]); MOUTH = M_

# ------------------------------------------------------------------ khung xương, cùng tên với cá nóc
RIG = {}
def bone(n, head, parent, axis=None): RIG[n] = (Vector(head), axis, parent)
ZT = SPEC["tail_z"]; XT = SPEC["tail_x"]
bone("root", (0, 0, 0), None); bone("body", (0, 0, 0), "root"); bone("tail_01", (-0.42, 0, 0.01), "body"); bone("tail_02", (-0.80, 0, ZT * 0.8), "tail_01"); bone("tailfin_01", (XT, 0, ZT), "tail_02"); bone("tailfin_02", (XT - 0.24, 0, ZT), "tailfin_01")
EYE_R = SPEC["eye_r"]; eyes, pecs = {}, {}
for s, sy in (("L", 1), ("R", -1)):
    d = SPEC["eye_dir"]; p, n, _, _ = BVH.ray_cast(C, Vector((d[0], d[1] * sy, d[2])).normalized()); ctr = p - n * EYE_R * 0.32; gaze = Vector((0.80, 0.62 * sy, 0.06)).normalized(); eyes[s] = (ctr, gaze)
    bone(f"eye_base_{s}", ctr, "body"); bone(f"eye_{s}", ctr, f"eye_base_{s}"); bone(f"lid_tilt_{s}", ctr, f"eye_base_{s}", gaze)
    bone(f"lid_up_{s}", ctr, f"lid_tilt_{s}", Z.cross(gaze).normalized()); bone(f"lid_lo_{s}", ctr, f"eye_base_{s}", (-Z).cross(gaze).normalized())
    p, n, _, _ = BVH.ray_cast(C, Vector((0.12, sy, -0.24)).normalized()); org = p - n * 0.03; out_ = Vector((-0.72, 0.62 * sy, -0.12)).normalized(); pecs[s] = (org, out_)
    bone(f"pec_01_{s}", org, "body"); bone(f"pec_02_{s}", org + out_ * 0.2, f"pec_01_{s}")
top = lambda x: BVH.ray_cast(Vector((x, 0, 0)), Z)[0]
bot = lambda x: BVH.ray_cast(Vector((x, 0, 0)), -Z)[0]
bone("dorsal_01", top(-0.3), "body"); bone("dorsal_02", top(-0.3) + Z * 0.05, "dorsal_01"); bone("anal_01", bot(-0.55), "tail_01"); bone("anal_02", bot(-0.55) - Z * 0.05, "anal_01")
ad = bpy.data.armatures.new(f"ARM_{NAME}"); ARM = bpy.data.objects.new(f"ARM_{NAME}", ad); COL.objects.link(ARM); bpy.context.view_layer.objects.active = ARM; bpy.ops.object.mode_set(mode="EDIT")
for n, (head, axis, parent) in RIG.items():
    eb = ad.edit_bones.new(n); eb.head = head; eb.tail = head + (axis if axis else Y) * 0.12; eb.roll = 0
    if parent: eb.parent = ad.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
for pb in ARM.pose.bones: pb.rotation_mode = "XYZ"
SLIDERS = ["puff", "thin", "mouth_open", "mouth_sad", "lid_up", "lid_lo", "lid_tilt", "look_yaw", "look_pitch", "pale"]
for k in SLIDERS: ARM[k] = 0.0; ARM.id_properties_ui(k).update(min=-40.0, max=40.0, default=0.0)
def drive(owner, path, expr, names, index=-1):
    d = owner.driver_add(path, index).driver; d.type = "SCRIPTED"
    for n in names: v = d.variables.new(); v.name = n; v.targets[0].id = ARM; v.targets[0].data_path = f'["{n}"]'
    d.expression = expr
def drive_keys(ob):
    for kb in ob.data.shape_keys.key_blocks[1:]: drive(kb, "value", kb.name, [kb.name])
def bind(ob, solid=0.0):
    ob.parent = ARM; md = ob.modifiers.new("Armature", "ARMATURE"); md.object = ARM
    if solid: s = ob.modifiers.new("Solidify", "SOLIDIFY"); s.thickness, s.offset = solid, 0
def follow_skin(bn, p):
    inv = ARM.data.bones[bn].matrix_local.to_3x3().inverted(); dp, dt = inv @ (f_puff(p) - Vector(p)), inv @ (f_thin(p) - Vector(p))
    for i in range(3): drive(ARM.pose.bones[bn], "location", f"puff*{dp[i]:.5f}+thin*{dt[i]:.5f}", ["puff", "thin"], i)
body = mesh_object(f"SM_{NAME}_Body", body_verts, body_faces, SKIN); c_ = SPEC["cheek"]; cheeks = [BVH.ray_cast(C, Vector((c_[0], c_[1] * s, c_[2])).normalized())[0] for s in (1, -1)]
attr_vec(body, "rest", body_verts); attr_vec(body, "cube", dirs); attr_float(body, "rim", [0.0] * len(body_verts)); attr_float(body, "blush", [max(1 - sstep(0.02, 0.13, (v - c).length) for c in cheeks) for v in body_verts])
shape_key(body, "puff", [f_puff(v) for v in body_verts]); shape_key(body, "thin", [f_thin(v) for v in body_verts]); weights(body, weight_table([v.x for v in body_verts])); bind(body); drive_keys(body)

# ------------------------------------------------------------------ mắt và mí
def polar(ang, cap, seg):
    """Trải mắt và mí thành một mảng tròn liền, không có đường nối cắt ngang tròng mắt."""
    return [(0, 0, 0)] + [(a / cap * math.cos(2 * math.pi * (i % seg) / seg), a / cap * math.sin(2 * math.pi * (i % seg) / seg), 0) for i, a in enumerate(ang[1:])]
def dome(center, pole, radius, cap, rings, seg):
    q = pole.to_track_quat("Z", "Y").to_matrix(); vs, ang = [center + pole * radius], [0.0]
    for r in range(1, rings + 1):
        th = math.radians(cap) * r / rings
        for s in range(seg):
            ph = 2 * math.pi * s / seg; vs.append(center + q @ (Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * radius)); ang.append(math.degrees(th))
    fs = [(0, 1 + s, 1 + (s + 1) % seg) for s in range(seg)] + [(1 + r * seg + s, 1 + (r + 1) * seg + s, 1 + (r + 1) * seg + (s + 1) % seg, 1 + r * seg + (s + 1) % seg) for r in range(rings - 1) for s in range(seg)]
    return vs, fs, ang
for side, (ctr, gaze) in eyes.items():
    vs, fs, ang = dome(ctr, gaze, EYE_R, 172, 26, 28); eb = mesh_object(f"SM_{NAME}_Eye_{side}", vs, fs, EYE); attr_float(eb, "ang", ang); attr_vec(eb, "polar", polar(ang, 172, 28)); weights(eb, {f"eye_{side}": [1.0] * len(vs)}); bind(eb)
    up = (Z - gaze * gaze.dot(Z)).normalized(); sv = up.cross(gaze); vs, fs = [], []; k = EYE_R / 0.275
    for dy, dz, rad in ((0.42, 0.42, 0.115 * k), (-0.30, -0.30, 0.062 * k)):
        d = (gaze - sv * dy * 0.62 + up * dz * 0.72).normalized(); v2, f2, _ = dome(ctr + d * (EYE_R + 0.008 - rad), d, rad, 60, 5, 14); fs += [tuple(i + len(vs) for i in f) for f in f2]; vs += v2
    g = mesh_object(f"SM_{NAME}_Glint_{side}", vs, fs, GLINT); weights(g, {f"eye_{side}": [1.0] * len(vs)}); bind(g)
    for lid, bd, od in (("lid_up", Z, 142.0), ("lid_lo", -Z, 160.0)):
        axis = bd.cross(gaze).normalized(); pole = Matrix.Rotation(math.radians(-od), 3, axis) @ gaze; vs, fs, ang = dome(ctr, pole, EYE_R * (1.055 if lid == "lid_up" else 1.085), 90, 10, 24)
        lo = mesh_object(f"SM_{NAME}_{lid}_{side}", vs, fs, SKIN); attr_vec(lo, "rest", [Vector(SPEC["lid_rest"])] * len(vs)); attr_float(lo, "blush", [0.0] * len(vs)); attr_vec(lo, "polar", polar(ang, 90, 24)); attr_float(lo, "rim", [sstep(78, 84, a) for a in ang])
        weights(lo, {f"{lid}_{side}": [1.0] * len(vs)}); bind(lo, solid=0.014); drive(ARM.pose.bones[f"{lid}_{side}"], "rotation_euler", f"{lid}*{math.radians(od):.5f}", [lid], 1)
    drive(ARM.pose.bones[f"lid_tilt_{side}"], "rotation_euler", f"lid_tilt*{-0.42 if side == 'L' else 0.42}", ["lid_tilt"], 1); follow_skin(f"eye_base_{side}", ctr)
    drive(ARM.pose.bones[f"eye_{side}"], "rotation_euler", "look_yaw*0.0174533", ["look_yaw"], 2); drive(ARM.pose.bones[f"eye_{side}"], "rotation_euler", "-look_pitch*0.0174533", ["look_pitch"], 1)

# ------------------------------------------------------------------ miệng
MZ, MOUTHS, M, K = SPEC["mouth_z"], SPEC["mouths"], 32, 8
def front(y, z, off=0.0):
    h = BVH.ray_cast(Vector((3, y, z)), -X); return Vector(((h[0].x if h[0] else 0.85) + off, y, z))
def ring(shape, th, sc=1.0, off=0.0):
    a, b_, c, dz = MOUTHS[shape]; return front(a * math.cos(th) * sc, MZ + dz + b_ * math.sin(th) * sc + c * math.cos(th) ** 2 * sc * sc, off)
def lips(shape):
    vs = []
    for i in range(M):
        th = 2 * math.pi * i / M; p = ring(shape, th, off=0.006); t = (ring(shape, th + 0.05, off=0.006) - ring(shape, th - 0.05, off=0.006)).normalized(); rad = t.cross(X).normalized(); rr = SPEC.get("lip_r", 0.020)
        vs += [p + (rad * math.cos(2 * math.pi * k / K) + X * math.sin(2 * math.pi * k / K)) * rr for k in range(K)]
    return vs
def cavity(shape): return [ring(shape, 0, 0.0, 0.008)] + [ring(shape, 2 * math.pi * i / M, r / 5, 0.008) for r in range(1, 6) for i in range(M)]
lip_f = [(i * K + k, ((i + 1) % M) * K + k, ((i + 1) % M) * K + (k + 1) % K, i * K + (k + 1) % K) for i in range(M) for k in range(K)]
cav_f = [(0, 1 + i, 1 + (i + 1) % M) for i in range(M)] + [(1 + r * M + i, 1 + (r + 1) * M + i, 1 + (r + 1) * M + (i + 1) % M, 1 + r * M + (i + 1) % M) for r in range(4) for i in range(M)]
for n, fn, faces, mat in (("Lips", lips, lip_f, LIP), ("Mouth", cavity, cav_f, MOUTH)):
    vs = fn("Basis"); ob = mesh_object(f"SM_{NAME}_{n}", vs, faces, mat)
    if n == "Mouth": attr_float(ob, "tongue", [0.0] + [sstep(0.25, 0.65, -math.sin(2 * math.pi * i / M) * r / 5) for r in range(1, 6) for i in range(M)])
    for key in ("mouth_open", "mouth_sad"): shape_key(ob, key, fn(key))
    weights(ob, {"body": [1.0] * len(vs)}); bind(ob); drive_keys(ob)

# ------------------------------------------------------------------ vây
def grid(w, h): return [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)]
def fin_mesh(name, vs, na, ns, ss, rr, table):
    ob = mesh_object(name, vs, grid(na, ns), FIN); attr_float(ob, "fin_s", ss); attr_float(ob, "fin_ray", rr); weights(ob, table); bind(ob, solid=0.018); return ob
def fan(name, org, out, spread, length, angle, base_w, rays, bones, curl=0.0, notch=0.0):
    out = out.normalized(); spread = (spread - out * spread.dot(out)).normalized(); nrm = out.cross(spread); na, ns = rays * 4 + 1, 10; vs, ss, rr = [], [], []
    for j in range(ns):
        s = j / (ns - 1)
        for i in range(na):
            a = i / (na - 1); th = math.radians(angle) * (a - 0.5); ray = 0.5 + 0.5 * math.cos(2 * math.pi * rays * a); ln = length * (0.80 + 0.20 * math.sin(math.pi * a) - notch * math.sin(math.pi * a)) * (0.94 + 0.06 * ray)
            vs.append(org + spread * (a - 0.5) * base_w + (out * math.cos(th) + spread * math.sin(th)) * ln * s + nrm * (curl * s * s * length + 0.008 * (ray - 0.5) * min(1, 3 * s))); ss.append(s); rr.append(ray * (1 - sstep(0.8, 1.0, s)))
    w2 = [sstep(0.22, 0.85, s) for s in ss]; return fin_mesh(name, vs, na, ns, ss, rr, {bones[0]: [1 - w for w in w2], bones[1]: w2} if bones[0] != bones[1] else {bones[0]: [1.0] * len(vs)})
def ridge(name, x0, x1, height, up, tip_bone, rays):
    """Vây dài chạy dọc sống lưng hoặc bụng, chân vây bám sát mặt da."""
    na, ns = rays * 4 + 1, 8; vs, ss, rr, xs = [], [], [], []; surf = top if up else bot; sg = 1 if up else -1
    for j in range(ns):
        s = j / (ns - 1)
        for i in range(na):
            a = i / (na - 1); x = x0 + (x1 - x0) * a; ray = 0.5 + 0.5 * math.cos(2 * math.pi * rays * a); h = height(a) * (0.94 + 0.06 * ray); b0 = surf(x) - Z * sg * 0.03
            vs.append(b0 + Vector((-0.38, 0, sg)) * h * s + Y * 0.008 * (ray - 0.5) * min(1, 3 * s)); ss.append(s); rr.append(ray * (1 - sstep(0.8, 1.0, s))); xs.append(x)
    w2 = [0.45 * s for s in ss]; t = {k: [w * (1 - q) for w, q in zip(v, w2)] for k, v in weight_table(xs).items()}; t[tip_bone] = w2; return fin_mesh(name, vs, na, ns, ss, rr, t)
SPEC["fins"](globals())
for s, (org, _) in pecs.items(): follow_skin(f"pec_01_{s}", org)

# ------------------------------------------------------------------ animation: dùng lại bộ của cá nóc, thay động tác vui
src = open(os.path.join(HERE, "puffer_actions.py")).read().replace("AN_Puffer_", f"AN_{NAME}_"); a, r = src.split("# 5. VUI"); r = r.split("# 6. ĐÓI")[1]
for part in (a, SPEC["happy"], "# 6. ĐÓI" + r): exec(compile(part.replace("AN_Puffer_", f"AN_{NAME}_"), "actions", "exec"))

# ------------------------------------------------------------------ camera, đèn để xem thử
rig = bpy.data.objects.new("CTRL_View", None); rig.rotation_euler.z = math.radians(VIEW_YAW); STAGE.objects.link(rig)
cd = bpy.data.cameras.new("CAM"); cd.type, cd.ortho_scale = "ORTHO", 2.9; cam = bpy.data.objects.new("CAM", cd); cam.location = (0, -8, 1.15); cam.rotation_euler = (math.radians(81.8), 0, 0); cam.parent = rig; STAGE.objects.link(cam); scene.camera = cam
for n, kind, loc, e, color, sz in (("Key", "SUN", (-2.2, -4, 5.5), 2.5, "#fff4e0", 0), ("Fill", "AREA", (4, -5, 0.5), 130, "#cfeaff", 4), ("Rim", "AREA", (1.5, 4.5, 3.2), 150, "#d4f0ff", 5)):
    d = bpy.data.lights.new(n, kind); d.energy, d.color = e, lin(color)[:3]
    if sz: d.size = sz
    o = bpy.data.objects.new("LGT_" + n, d); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.parent = rig; STAGE.objects.link(o)
w = bpy.data.worlds.new("W"); scene.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = lin("#9fd8ec"); bg.inputs[1].default_value = 0.6
rd = scene.render; rd.engine = "BLENDER_EEVEE"; rd.resolution_x = rd.resolution_y = 560; scene.eevee.taa_render_samples = 16; scene.view_settings.view_transform = "Standard"
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", SPEC["file"]))
print("BUILD OK", NAME, "tam giác", sum(len(p.vertices) - 2 for o in COL.objects if o.type == "MESH" for p in o.data.polygons), "xương", len(ad.bones))

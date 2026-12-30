"""Dựng cá nóc mít: mô hình, vật liệu, rig, 8 animation, rồi lưu blender/puffer.blend.

Chạy: Blender --background --factory-startup --python blender/scripts/build_puffer.py
Quy ước: cá quay mặt về +X, trên là +Z. Camera và đèn nằm trên một giá xoay 44 độ
để thấy cá ở góc 3/4, nên bản thân con cá luôn thẳng trục.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "blender", "puffer.blend")
FPS = 24
VIEW_YAW = 44.0
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


# ------------------------------------------------------------------ tiện ích
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lin(hexa):
    """#rrggbb (sRGB) -> màu tuyến tính cho node."""
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def mesh_object(name, verts, faces, col, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def attr_float(ob, name, values):
    a = ob.data.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", values)


def attr_vec(ob, name, values):
    a = ob.data.attributes.new(name, "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for v in values for c in v])


def shape_key(ob, name, coords):
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis", from_mix=False)
    k = ob.shape_key_add(name=name, from_mix=False)
    k.slider_min, k.slider_max = -0.5, 1.5
    k.data.foreach_set("co", [c for v in coords for c in v])


def weights(ob, table):
    """table: {bone: [trọng số theo từng đỉnh]}"""
    for bone, ws in table.items():
        vg = ob.vertex_groups.new(name=bone)
        for i, w in enumerate(ws):
            if w > 0.0005:
                vg.add([i], w, "REPLACE")


# ------------------------------------------------------------------ cảnh trống
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
scene = bpy.context.scene
scene.render.fps = FPS
COL = collection("COL_Puffer")
STAGE = collection("COL_Stage")


# ------------------------------------------------------------------ hình khối
def body_map(u):
    """Điểm trên mặt cầu đơn vị -> điểm trên thân cá: tròn mập, thon về đuôi."""
    ux, uy, uz = u
    x = ux * (0.92 if ux >= 0 else 1.22)
    k = 1 - 0.60 * sstep(0.12, 1.0, -ux)
    y = uy * 0.80 * k
    z = uz * (0.79 if uz >= 0 else 0.84) * k
    z += 0.07 * sstep(0.25, 1.0, -ux)
    x += 0.06 * sstep(0.90, 1.0, ux)
    return Vector((x, y, z))


def quad_sphere(n):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n - 1, use_grid_fill=True)
    bm.verts.ensure_lookup_table()
    vs = []
    for v in bm.verts:
        p = Vector([math.tan(c * math.pi / 4) for c in v.co])
        vs.append(p.normalized())
    fs = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return vs, fs


dirs, body_faces = quad_sphere(44)
body_verts = [body_map(u) for u in dirs]
BVH = BVHTree.FromPolygons(body_verts, body_faces)
C = Vector((0.04, 0, -0.02))
PUFF_R = 1.14


def surf_dist(u):
    hit = BVH.ray_cast(C, u)
    return hit[3] if hit[3] is not None else 1.0


def f_puff(p):
    """Phồng thành quả bóng, giữ nguyên khoảng cách của chi tiết so với mặt da."""
    v = Vector(p) - C
    d = v.length
    if d < 1e-6:
        return Vector(p)
    u = v / d
    w = sstep(-0.98, -0.62, u.x) * (1 - 0.42 * sstep(0.78, 1.0, u.x))
    return C + u * (d + (PUFF_R - surf_dist(u)) * w)


def f_thin(p):
    """Bụng hóp khi đói."""
    x, y, z = p
    w = sstep(-0.95, -0.25, x) * (1 - sstep(0.30, 0.85, x))
    return Vector((x, y * (1 - 0.20 * w), z * (1 - (0.34 if z < 0 else 0.07) * w)))


def body_weights(x):
    t1 = 1 - sstep(-0.72, -0.22, x)
    t2 = 1 - sstep(-1.08, -0.70, x)
    return 1 - t1, t1 * (1 - t2), t1 * t2


def weight_table(xs):
    ws = [body_weights(x) for x in xs]
    return {"body": [w[0] for w in ws], "tail_01": [w[1] for w in ws], "tail_02": [w[2] for w in ws]}


# ------------------------------------------------------------------ vật liệu
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, nt, bsdf


def node(nt, kind, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    return n


def attr_node(nt, name, out="Fac"):
    return node(nt, "ShaderNodeAttribute", attribute_name=name).outputs[out]


def mix(nt, fac, a, b, blend="MIX"):
    n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_factor=True)
    for sock, val in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, sock)
        else:
            sock.default_value = val
    return n.outputs[2]


def ramp(nt, val, a, b, lo=0.0, hi=1.0):
    n = node(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nt.links.new(val, n.inputs[0])
    for i, v in enumerate((a, b, lo, hi), 1):
        n.inputs[i].default_value = v
    return n.outputs[0]


def math_node(nt, op, a, b):
    n = node(nt, "ShaderNodeMath", operation=op)
    for sock, val in zip(n.inputs, (a, b)):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, sock)
        else:
            sock.default_value = val
    return n.outputs[0]


PALE_NODES = []


def pale(nt, color):
    """Nhợt màu khi cá lả, điều khiển bằng thanh trượt 'pale' trên rig."""
    v = node(nt, "ShaderNodeValue", name="PALE", label="pale")
    PALE_NODES.append(nt)
    hsv = node(nt, "ShaderNodeHueSaturation")
    nt.links.new(ramp(nt, v.outputs[0], 0, 1, 1.0, 0.42), hsv.inputs["Saturation"])
    nt.links.new(color, hsv.inputs["Color"])
    return mix(nt, math_node(nt, "MULTIPLY", v.outputs[0], 0.28), hsv.outputs[0], lin("#c9d3d6"))


def mat_skin():
    m, nt, b = new_mat("MAT_Puffer_Skin")
    rest = attr_node(nt, "rest", "Vector")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(rest, sep.inputs[0])
    noise = node(nt, "ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    nt.links.new(rest, noise.inputs["Vector"])
    zz = math_node(nt, "ADD", sep.outputs[2], math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", noise.outputs[0], 0.5), 0.30))
    back = mix(nt, ramp(nt, sep.outputs[2], 0.05, 0.75), lin("#f2c62e"), lin("#a3b02a"))
    # đốm nâu trên lưng
    vor = node(nt, "ShaderNodeTexVoronoi", feature="F1")
    vor.inputs["Scale"].default_value = 3.7
    vor.inputs["Randomness"].default_value = 0.62
    nt.links.new(rest, vor.inputs["Vector"])
    spot = ramp(nt, vor.outputs["Distance"], 0.37, 0.31)
    spot = math_node(nt, "MULTIPLY", spot, ramp(nt, zz, 0.06, 0.20))
    spot = math_node(nt, "MULTIPLY", spot, attr_node(nt, "spot"))
    back = mix(nt, spot, back, lin("#6b4a1c"))
    col = mix(nt, ramp(nt, zz, -0.20, 0.06), lin("#fff6e2"), back)
    col = mix(nt, math_node(nt, "MULTIPLY", attr_node(nt, "blush"), 0.75), col, lin("#ff8f7d"))
    col = mix(nt, math_node(nt, "MULTIPLY", attr_node(nt, "tip"), 0.70), col, lin("#fff0b0"))
    col = mix(nt, math_node(nt, "MULTIPLY", attr_node(nt, "rim"), 0.85), col, lin("#5a3a14"))
    nt.links.new(pale(nt, col), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.18
    b.inputs["Coat Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.12
    b.inputs["Subsurface Radius"].default_value = (0.25, 0.12, 0.05)
    return m


def mat_fin():
    m, nt, b = new_mat("MAT_Puffer_Fin")
    s = attr_node(nt, "fin_s")
    ray = attr_node(nt, "fin_ray")
    col = mix(nt, ramp(nt, s, 0.0, 0.85), lin("#f0a92a"), lin("#ffd257"))
    col = mix(nt, math_node(nt, "MULTIPLY", ray, 0.55), col, lin("#d9791a"))
    col = mix(nt, ramp(nt, s, 0.86, 0.98, 0, 0.8), col, lin("#fff1b8"))
    nt.links.new(pale(nt, col), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.2, 0.1, 0.04)
    return m


def mat_eye():
    m, nt, b = new_mat("MAT_Puffer_Eye")
    a = attr_node(nt, "ang")  # góc tính từ tâm con ngươi, độ
    col = mix(nt, ramp(nt, a, 25, 27.5), lin("#120c0a"), mix(nt, ramp(nt, a, 27, 43), lin("#8a4a12"), lin("#ffb52e")))
    col = mix(nt, ramp(nt, a, 42, 45), col, lin("#4a2a10"))
    col = mix(nt, ramp(nt, a, 45.5, 48), col, lin("#ffffff"))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.10
    b.inputs["Coat Weight"].default_value = 0.6
    return m


def mat_flat(name, hexa, rough=0.4, emit=0.0):
    m, nt, b = new_mat(name)
    b.inputs["Base Color"].default_value = lin(hexa)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = lin(hexa)
        b.inputs["Emission Strength"].default_value = emit
    return m


def mat_mouth():
    m, nt, b = new_mat("MAT_Puffer_Mouth")
    col = mix(nt, attr_node(nt, "tongue"), lin("#5a1420"), lin("#ff7d86"))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    return m


SKIN, FIN, EYE = mat_skin(), mat_fin(), mat_eye()
LIP = mat_flat("MAT_Puffer_Lip", "#f2a08a", 0.35)
TOOTH = mat_flat("MAT_Puffer_Tooth", "#fffdf4", 0.2)
GLINT = mat_flat("MAT_Puffer_Glint", "#ffffff", 0.2, 1.0)
MOUTH = mat_mouth()


# ------------------------------------------------------------------ rig
RIG_BONES = {}  # tên: (đầu xương, trục dọc hoặc None, xương cha)


def bone(name, head, parent, axis=None):
    RIG_BONES[name] = (Vector(head), axis, parent)


ZT = 0.07
bone("root", (0, 0, 0), None)
bone("body", (0, 0, 0), "root")
bone("tail_01", (-0.42, 0, 0.02), "body")
bone("tail_02", (-0.84, 0, ZT * 0.8), "tail_01")
bone("tailfin_01", (-1.10, 0, ZT), "tail_02")
bone("tailfin_02", (-1.36, 0, ZT), "tailfin_01")

EYE_R = 0.275
eyes = {}
for side, sy in (("L", 1), ("R", -1)):
    p, n, _, _ = BVH.ray_cast(C, Vector((0.64, 0.62 * sy, 0.40)).normalized())
    ctr = p - n * 0.085
    gaze = Vector((0.88, 0.46 * sy, 0.06)).normalized()
    eyes[side] = (ctr, gaze)
    bone(f"eye_base_{side}", ctr, "body")
    bone(f"eye_{side}", ctr, f"eye_base_{side}")
    bone(f"lid_tilt_{side}", ctr, f"eye_base_{side}", gaze)
    bone(f"lid_up_{side}", ctr, f"lid_tilt_{side}", Z.cross(gaze).normalized())
    bone(f"lid_lo_{side}", ctr, f"eye_base_{side}", (-Z).cross(gaze).normalized())

pecs = {}
for side, sy in (("L", 1), ("R", -1)):
    p, n, _, _ = BVH.ray_cast(C, Vector((0.10, sy, -0.20)).normalized())
    org = p - n * 0.03
    out = Vector((-0.72, 0.62 * sy, -0.12)).normalized()
    pecs[side] = (org, out)
    bone(f"pec_01_{side}", org, "body")
    bone(f"pec_02_{side}", org + out * 0.22, f"pec_01_{side}")

dors = BVH.ray_cast(Vector((-0.60, 0, 0)), Z)[0] - Z * 0.03
anal = BVH.ray_cast(Vector((-0.64, 0, 0)), -Z)[0] + Z * 0.03
bone("dorsal_01", dors, "tail_01")
bone("dorsal_02", dors + Vector((-0.10, 0, 0.16)), "dorsal_01")
bone("anal_01", anal, "tail_01")
bone("anal_02", anal + Vector((-0.09, 0, -0.13)), "anal_01")

arm_data = bpy.data.armatures.new("ARM_Puffer")
ARM = bpy.data.objects.new("ARM_Puffer", arm_data)
COL.objects.link(ARM)
arm_data.display_type = "STICK"
bpy.context.view_layer.objects.active = ARM
bpy.ops.object.mode_set(mode="EDIT")
for name, (head, axis, parent) in RIG_BONES.items():
    eb = arm_data.edit_bones.new(name)
    eb.head = head
    # Trục xương trùng trục cá (dọc +Y, roll 0): xoay X = nghiêng, Y = chúi, Z = lắc ngang.
    eb.tail = head + (axis if axis else Y) * 0.12
    eb.roll = 0
    if parent:
        eb.parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
for pb in ARM.pose.bones:
    pb.rotation_mode = "XYZ"

SLIDERS = {
    "puff": "Phồng tròn, gai dựng", "thin": "Hóp bụng", "mouth_open": "Há miệng", "mouth_sad": "Miệng mếu",
    "lid_up": "Mí trên khép", "lid_lo": "Mí dưới nâng (cười)", "lid_tilt": "Nghiêng mí: + buồn, - quyết tâm", "look_yaw": "Liếc ngang (độ)",
    "look_pitch": "Liếc dọc (độ)", "pale": "Nhợt màu",
}
for k, d in SLIDERS.items():
    ARM[k] = 0.0
    big = k.startswith("look")
    ARM.id_properties_ui(k).update(min=-40.0 if big else (-1.0 if k == "lid_tilt" else -0.3), max=40.0 if big else 1.3, description=d, default=0.0)


def drive(owner, path, expr, names, index=-1):
    fc = owner.driver_add(path, index)
    d = fc.driver
    d.type = "SCRIPTED"
    for n in names:
        v = d.variables.new()
        v.name = n
        v.targets[0].id = ARM
        v.targets[0].data_path = f'["{n}"]'
    d.expression = expr


def drive_keys(ob):
    for kb in ob.data.shape_keys.key_blocks[1:]:
        drive(kb, "value", kb.name, [kb.name])


def bind(ob, solid=0.0):
    ob.parent = ARM
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = ARM
    if solid:
        s = ob.modifiers.new("Solidify", "SOLIDIFY")
        s.thickness, s.offset = solid, 0


def follow_skin(bone_name, p):
    """Xương bám theo mặt da khi cá phồng hoặc hóp."""
    dp, dt = f_puff(p) - Vector(p), f_thin(p) - Vector(p)
    inv = ARM.data.bones[bone_name].matrix_local.to_3x3().inverted()
    dp, dt = inv @ dp, inv @ dt
    for i in range(3):
        drive(ARM.pose.bones[bone_name], "location", f"puff*{dp[i]:.5f}+thin*{dt[i]:.5f}", ["puff", "thin"], i)


# ------------------------------------------------------------------ thân
body = mesh_object("SM_Puffer_Body", body_verts, body_faces, COL, SKIN)
cheeks = [BVH.ray_cast(C, Vector((0.80, 0.56 * s, -0.16)).normalized())[0] for s in (1, -1)]
attr_vec(body, "rest", body_verts)
attr_float(body, "spot", [1.0] * len(body_verts))
attr_float(body, "tip", [0.0] * len(body_verts))
attr_float(body, "blush", [max(1 - sstep(0.03, 0.17, (v - c).length) for c in cheeks) for v in body_verts])
shape_key(body, "puff", [f_puff(v) for v in body_verts])
shape_key(body, "thin", [f_thin(v) for v in body_verts])
weights(body, weight_table([v.x for v in body_verts]))
bind(body)
drive_keys(body)

# ------------------------------------------------------------------ gai mềm như vỏ mít
MOUTH_C = Vector((0.98, 0, -0.10))
sv, sf, rest_, tip_, vp, vt, bx = [], [], [], [], [], [], []
N, SEG = 520, 8
for i in range(N):
    uz = 1 - 2 * (i + 0.5) / N
    a = i * math.pi * (3 - math.sqrt(5))
    r = math.sqrt(1 - uz * uz)
    u = Vector((uz, r * math.cos(a), r * math.sin(a)))  # trục xoắn dọc theo thân
    p = body_map(u)
    if u.x < -0.80 or (p - MOUTH_C).length < 0.30:
        continue
    if any((p - c).length < EYE_R + 0.09 for c, _ in eyes.values()):
        continue
    if any((p - o).length < 0.15 for o, _ in pecs.values()) or (p - dors).length < 0.12 or (p - anal).length < 0.12:
        continue
    if any((p - c).length < 0.12 for c in cheeks):
        continue
    n = BVH.find_nearest(p)[1]
    if n.dot(p - C) < 0:
        n = -n
    size = 1.0 if p.z > 0 else 0.78
    d0 = (n - X * 0.75).normalized()
    pp = f_puff(p)
    d1 = (pp - C).normalized()
    pt = f_thin(p)
    base = len(sv)
    for lv, (rr, hh) in enumerate(((1.0, -0.15), (0.72, 0.35), (0.36, 0.75), (0.0, 1.0))):
        for s in range(SEG if rr else 1):
            t = 2 * math.pi * s / SEG
            for dst, org, d, rad, ln in ((sv, p, d0, 0.040 * size, 0.085 * size), (vp, pp, d1, 0.050 * size, 0.215 * size), (vt, pt, d0, 0.038 * size, 0.080 * size)):
                q = d.to_track_quat("Z", "Y").to_matrix()
                dst.append(org + q @ Vector((math.cos(t) * rad * rr, math.sin(t) * rad * rr, ln * hh)))
            rest_.append(p)
            tip_.append(max(0.0, hh) ** 1.3)
            bx.append(p.x)
    for lv in range(2):
        for s in range(SEG):
            a0, a1 = base + lv * SEG + s, base + lv * SEG + (s + 1) % SEG
            sf.append((a0, a1, a1 + SEG, a0 + SEG))
    for s in range(SEG):
        sf.append((base + 2 * SEG + s, base + 2 * SEG + (s + 1) % SEG, base + 3 * SEG))
spines = mesh_object("SM_Puffer_Spines", sv, sf, COL, SKIN)
attr_vec(spines, "rest", rest_)
attr_float(spines, "tip", tip_)
attr_float(spines, "spot", [1.0] * len(sv))
attr_float(spines, "blush", [0.0] * len(sv))
shape_key(spines, "puff", vp)
shape_key(spines, "thin", vt)
weights(spines, weight_table(bx))
bind(spines)
drive_keys(spines)


# ------------------------------------------------------------------ mắt và mí
def dome(center, pole, radius, cap_deg, rings, seg):
    q = pole.to_track_quat("Z", "Y").to_matrix()
    vs, fs, ang = [center + pole * radius], [], [0.0]
    for r in range(1, rings + 1):
        th = math.radians(cap_deg) * r / rings
        for s in range(seg):
            ph = 2 * math.pi * s / seg
            vs.append(center + q @ (Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))) * radius))
            ang.append(math.degrees(th))
    for s in range(seg):
        fs.append((0, 1 + s, 1 + (s + 1) % seg))
    for r in range(rings - 1):
        for s in range(seg):
            a, b = 1 + r * seg + s, 1 + r * seg + (s + 1) % seg
            fs.append((a, a + seg, b + seg, b))
    return vs, fs, ang


LID_OPEN_UP, LID_OPEN_LO = 142.0, 160.0
cam_dir = Matrix.Rotation(math.radians(VIEW_YAW), 3, "Z") @ Vector((-0.35, -1, 0.62)).normalized()
for side, (ctr, gaze) in eyes.items():
    vs, fs, ang = dome(ctr, gaze, EYE_R, 172, 40, 40)
    eb = mesh_object(f"SM_Puffer_Eye_{side}", vs, fs, COL, EYE)
    attr_float(eb, "ang", ang)
    weights(eb, {f"eye_{side}": [1.0] * len(vs)})
    bind(eb)
    # đốm sáng trong mắt, bám theo con ngươi
    up = (Z - gaze * gaze.dot(Z)).normalized()
    sidev = up.cross(gaze)
    vs, fs = [], []
    for dy, dz, rad in ((0.42, 0.42, 0.115), (-0.30, -0.30, 0.062)):
        d = (gaze + sidev * dy * (-0.62) + up * dz * 0.72).normalized()
        v2, f2, _ = dome(ctr + d * (EYE_R + 0.009 - rad), d, rad, 60, 8, 20)
        fs += [tuple(i + len(vs) for i in f) for f in f2]
        vs += v2
    g = mesh_object(f"SM_Puffer_Glint_{side}", vs, fs, COL, GLINT)
    weights(g, {f"eye_{side}": [1.0] * len(vs)})
    bind(g)
    for lid, base_dir, open_deg in (("lid_up", Z, LID_OPEN_UP), ("lid_lo", -Z, LID_OPEN_LO)):
        axis = base_dir.cross(gaze).normalized()
        pole = Matrix.Rotation(math.radians(-open_deg), 3, axis) @ gaze
        vs, fs, ang = dome(ctr, pole, EYE_R * (1.055 if lid == "lid_up" else 1.085), 90, 20, 40)
        lo = mesh_object(f"SM_Puffer_{lid}_{side}", vs, fs, COL, SKIN)
        ref = Vector((0.3, 0.3, 0.30)) if lid == "lid_up" else Vector((0.3, 0.3, 0.12))
        attr_vec(lo, "rest", [ref] * len(vs))
        for nm in ("spot", "blush"):
            attr_float(lo, nm, [0.0] * len(vs))
        attr_float(lo, "tip", [0.0] * len(vs))
        attr_float(lo, "rim", [sstep(80, 84, a) for a in ang])
        weights(lo, {f"{lid}_{side}": [1.0] * len(vs)})
        bind(lo, solid=0.018)
        drive(ARM.pose.bones[f"{lid}_{side}"], "rotation_euler", f"{lid}*{math.radians(open_deg):.5f}", [lid], 1)
    tilt = -0.42 if side == "L" else 0.42
    drive(ARM.pose.bones[f"lid_tilt_{side}"], "rotation_euler", f"lid_tilt*{tilt}", ["lid_tilt"], 1)
    follow_skin(f"eye_base_{side}", ctr)
    drive(ARM.pose.bones[f"eye_{side}"], "rotation_euler", "look_yaw*0.0174533", ["look_yaw"], 2)
    drive(ARM.pose.bones[f"eye_{side}"], "rotation_euler", "-look_pitch*0.0174533", ["look_pitch"], 1)


# ------------------------------------------------------------------ miệng, răng thỏ
def front(y, z, off=0.0):
    hit = BVH.ray_cast(Vector((3, y, z)), -X)
    return Vector(((hit[0].x if hit[0] else 0.9) + off, y, z))


MZ = -0.13
MOUTHS = {  # rộng, cao, cong (dương = cười), lệch dọc
    "Basis": (0.185, 0.018, 0.080, -0.030), "mouth_open": (0.145, 0.150, 0.0, -0.030), "mouth_sad": (0.145, 0.016, -0.070, 0.030),
}


def ring_point(shape, th, scale=1.0, off=0.0):
    a, b, c, dz = MOUTHS[shape]
    y = a * math.cos(th) * scale
    return front(y, MZ + dz + b * math.sin(th) * scale + c * math.cos(th) ** 2 * scale * scale, off)


M, K = 48, 10


def lips(shape):
    vs = []
    for i in range(M):
        th = 2 * math.pi * i / M
        p = ring_point(shape, th, off=0.008)
        t = (ring_point(shape, th + 0.05, off=0.008) - ring_point(shape, th - 0.05, off=0.008)).normalized()
        rad = t.cross(X).normalized()
        rr = 0.027 + 0.006 * abs(math.sin(th))
        for k in range(K):
            f = 2 * math.pi * k / K
            vs.append(p + (rad * math.cos(f) + X * math.sin(f)) * rr)
    return vs


def cavity(shape):
    vs = [ring_point(shape, 0, 0.0, 0.010)]
    for r in range(1, 7):
        vs += [ring_point(shape, 2 * math.pi * i / M, r / 6, 0.010) for i in range(M)]
    return vs


def teeth(shape):
    top = ring_point(shape, math.pi / 2, off=0.026)
    vs = []
    for sy in (-1, 1):
        for ix in range(2):
            for iz in range(7):
                for iy in range(7):
                    fy, fz = iy / 6 * 2 - 1, iz / 6 * 2 - 1
                    k = 1 - 0.10 * abs(fy) ** 3 - 0.10 * abs(fz) ** 3
                    vs.append(top + Vector((0.020 * (ix * 2 - 1) * (1.0 if ix == 0 else k), sy * 0.030 + fy * 0.027 * (1 - 0.18 * max(0, -fz) ** 3), -0.022 + fz * 0.044 * (1 - 0.16 * abs(fy) ** 3))))
    return vs


def grid_faces(o, w, h, flip=False):
    fs = []
    for j in range(h - 1):
        for i in range(w - 1):
            f = (o + j * w + i, o + j * w + i + 1, o + (j + 1) * w + i + 1, o + (j + 1) * w + i)
            fs.append(f[::-1] if flip else f)
    return fs


lip_f = [(i * K + k, ((i + 1) % M) * K + k, ((i + 1) % M) * K + (k + 1) % K, i * K + (k + 1) % K) for i in range(M) for k in range(K)]
cav_f = [(0, 1 + i, 1 + (i + 1) % M) for i in range(M)] + [
    (1 + r * M + i, 1 + (r + 1) * M + i, 1 + (r + 1) * M + (i + 1) % M, 1 + r * M + (i + 1) % M) for r in range(5) for i in range(M)]
tooth_f = []
for t in range(2):
    o0, o1 = t * 98, t * 98 + 49
    tooth_f += grid_faces(o0, 7, 7, True) + grid_faces(o1, 7, 7)
    edge = [i for i in range(7)] + [7 * j + 6 for j in range(1, 7)] + [42 + i for i in range(5, -1, -1)] + [7 * j for j in range(5, 0, -1)]
    tooth_f += [(o0 + edge[i], o0 + edge[(i + 1) % 24], o1 + edge[(i + 1) % 24], o1 + edge[i]) for i in range(24)]

for name, fn, faces, mat in (("Lips", lips, lip_f, LIP), ("Mouth", cavity, cav_f, MOUTH), ("Teeth", teeth, tooth_f, TOOTH)):
    vs = fn("Basis")
    ob = mesh_object(f"SM_Puffer_{name}", vs, faces, COL, mat)
    if name == "Mouth":
        attr_float(ob, "tongue", [0.0] + [sstep(0.25, 0.65, -math.sin(2 * math.pi * i / M) * r / 6) for r in range(1, 7) for i in range(M)])
    shape_key(ob, "puff", [f_puff(v) for v in vs])
    shape_key(ob, "mouth_open", fn("mouth_open"))
    shape_key(ob, "mouth_sad", fn("mouth_sad"))
    weights(ob, {"body": [1.0] * len(vs)})
    bind(ob)
    drive_keys(ob)


# ------------------------------------------------------------------ vây
def fan(name, org, out, spread, length, angle, base_w, rays, bones, curl=0.0, taper=0.0):
    out, spread = out.normalized(), (spread - out.normalized() * spread.dot(out.normalized())).normalized()
    nrm = out.cross(spread)
    na, ns = rays * 6 + 1, 14
    vs, fs, ss, rr = [], [], [], []
    for j in range(ns):
        s = j / (ns - 1)
        for i in range(na):
            a = i / (na - 1)
            th = math.radians(angle) * (a - 0.5)
            ray = 0.5 + 0.5 * math.cos(2 * math.pi * rays * a)
            ln = length * (0.80 + 0.20 * math.sin(math.pi * a)) * (1 - taper * a) * (0.93 + 0.07 * ray)
            p = org + spread * (a - 0.5) * base_w + (out * math.cos(th) + spread * math.sin(th)) * ln * s
            p += nrm * (curl * s * s * length + 0.010 * (ray - 0.5) * min(1, 3 * s))
            vs.append(p)
            ss.append(s)
            rr.append(ray * (1 - sstep(0.8, 1.0, s)))
    fs = grid_faces(0, na, ns)
    ob = mesh_object(name, vs, fs, COL, FIN)
    attr_float(ob, "fin_s", ss)
    attr_float(ob, "fin_ray", rr)
    w2 = [sstep(0.22, 0.85, s) for s in ss]
    weights(ob, {bones[0]: [1 - w for w in w2], bones[1]: w2})
    bind(ob, solid=0.024)
    return ob


fan("SM_Puffer_TailFin", Vector((-1.10, 0, ZT)), -X, Z, 0.56, 82, 0.20, 7, ("tailfin_01", "tailfin_02"))
fan("SM_Puffer_Dorsal", dors, Vector((-0.62, 0, 0.80)), X, 0.34, 62, 0.22, 5, ("dorsal_01", "dorsal_02"))
fan("SM_Puffer_Anal", anal, Vector((-0.66, 0, -0.76)), X, 0.28, 60, 0.18, 4, ("anal_01", "anal_02"))
for side, (org, out) in pecs.items():
    fan(f"SM_Puffer_Pec_{side}", org, out, Vector((-0.10, 0, 1)), 0.46, 104, 0.17, 6, (f"pec_01_{side}", f"pec_02_{side}"), curl=0.10 if side == "L" else -0.10)
    follow_skin(f"pec_01_{side}", org)
follow_skin("dorsal_01", dors)
follow_skin("anal_01", anal)

for nt in {id(n): n for n in PALE_NODES}.values():
    for n in nt.nodes:
        if n.name.startswith("PALE"):
            drive(n.outputs[0], "default_value", "pale", ["pale"])

# ------------------------------------------------------------------ animation
exec(compile(open(os.path.join(os.path.dirname(__file__), "puffer_actions.py")).read(), "puffer_actions.py", "exec"))

# ------------------------------------------------------------------ camera, đèn
rig = bpy.data.objects.new("CTRL_View", None)
rig.rotation_euler.z = math.radians(VIEW_YAW)
STAGE.objects.link(rig)
cam_d = bpy.data.cameras.new("CAM_Sprite")
cam_d.type, cam_d.ortho_scale = "ORTHO", 3.3
cam = bpy.data.objects.new("CAM_Sprite", cam_d)
cam.location = (0, -8, 1.15)
cam.rotation_euler = (math.radians(90 - 8.2), 0, 0)
cam.parent = rig
STAGE.objects.link(cam)
scene.camera = cam


def light(name, kind, loc, energy, color, size=2.0, target=(0, 0, 0)):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, lin(color)[:3]
    if kind == "AREA":
        d.size = size
    else:
        d.angle = math.radians(18)
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.parent = rig
    STAGE.objects.link(o)


light("LGT_Key", "SUN", (-2.2, -4, 5.5), 2.5, "#fff4e0")
light("LGT_Fill", "AREA", (4, -5, 0.5), 130, "#cfeaff", 4)
light("LGT_Rim", "AREA", (1.5, 4.5, 3.2), 150, "#d4f0ff", 5)
light("LGT_Bounce", "AREA", (0, -2, -4), 60, "#ffe6b8", 4)
world = bpy.data.worlds.new("WORLD_Water")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = lin("#bfe6f5")
bg.inputs[1].default_value = 0.50

r = scene.render
r.engine = "BLENDER_EEVEE"
r.film_transparent = True
r.resolution_x = r.resolution_y = 720
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = "Standard"

# Mở file là thấy ngay cá có màu, nhìn từ camera
bpy.context.view_layer.objects.active = ARM
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.shading.type = "RENDERED"
            sp.overlay.show_overlays = False
            sp.region_3d.view_perspective = "CAMERA"

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT)
tris = sum(len(p.vertices) - 2 for o in COL.objects if o.type == "MESH" for p in o.data.polygons)
print("BUILD OK", OUT, "tris", tris, "spines", len(sv) // 25, "bones", len(ARM.data.bones), "actions", [a.name for a in bpy.data.actions])

"""Rong, sỏi, cát, viên thức ăn, tôm -> dữ liệu web. Chạy: Blender --background blender/tank.blend --python blender/scripts/export_scene_web.py -- blender/shrimp.blend web/data"""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webmesh import Pack, gl, get, tris
shrimp, out = os.path.abspath(sys.argv[-2]), os.path.abspath(sys.argv[-1]); sc = bpy.context.scene; P = Pack(out)
with bpy.data.libraries.load(shrimp) as (a, b): b.objects = ["SM_Shrimp"]
sh = bpy.data.objects["SM_Shrimp"]; sc.collection.objects.link(sh); sh.location = (0, 0, 60)
# Màu gốc của chất liệu, bỏ sương và vân sáng (web tự tính theo thời gian thực)
for m in bpy.data.materials:
    if m.node_tree:
        nt = m.node_tree; bs = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]; o = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        if bs and o: nt.links.new(bs[0].outputs[0], o[0].inputs[0])
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True
def flat(o):
    keys = o.data.shape_keys
    if keys: me = o.data.copy()
    else: me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    c = bpy.data.objects.new("W_" + o.name, me); c.matrix_world = o.matrix_world.copy(); sc.collection.objects.link(c)
    n = len(me.vertices); M = []
    if keys:
        k0 = keys.key_blocks[0]; b0 = get(k0.data, "co", n); n0 = np.array(k0.normals_vertex_get()).reshape(-1, 3)
        M = [(gl(get(k.data, "co", n) - b0), gl(np.array(k.normals_vertex_get()).reshape(-1, 3) - n0)) for k in keys.key_blocks[1:]]; c.shape_key_clear()
    a = me.color_attributes.new("Bake", "BYTE_COLOR", "POINT"); me.color_attributes.active_color = a; o.hide_render = True; return c, M
def bake(cs):
    bpy.ops.object.select_all(action="DESELECT")
    for c in cs: c.select_set(True)
    bpy.context.view_layer.objects.active = cs[0]; bpy.ops.object.bake(type="DIFFUSE", target="VERTEX_COLORS")
def group(name, objs, shine, world=True, joints=False):
    fl = [flat(o) for o in objs]; bake([c for c, _ in fl]); pos, nor, col, idx, mo, off = [], [], [], [], [], 0
    for q, (c, M) in enumerate(fl):
        me = c.data; n = len(me.vertices); R = np.array(c.matrix_world) if world else np.eye(4)
        p = get(me.vertices, "co", n) @ R[:3, :3].T + R[:3, 3]; nn = get(me.vertices, "normal", n) @ np.linalg.inv(R[:3, :3]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        k = get(me.color_attributes["Bake"].data, "color_srgb", n, 4).copy(); k[:, 3] = shine
        pos.append(gl(p)); nor.append(gl(nn)); col.append(k); mo.append(M); lv = get(me.loops, "vertex_index", len(me.loops), 1, np.int32); idx.append(lv[tris(me)] + off); off += n
    c = np.concatenate; P.mesh(name, c(pos), c(nor), c(col), c(idx), morphs=[(c([m[i][0] for m in mo]), c([m[i][1] for m in mo])) for i in range(len(mo[0]))])
O = bpy.data.objects
group("weed", [o for o in O if o.name.startswith("SM_Weed")], 0.4)
group("stone", [o for o in O if o.name.startswith("SM_Stone")], 0.25)
group("shrimp", [sh], 0.7, world=False)
pel = O["SM_Pellet"]; [setattr(m, "levels", 1) for m in pel.modifiers if m.type == "SUBSURF"]; pel.location = (0, 0, 0); [pel.driver_remove("rotation_euler", i) for i in range(3)]; bpy.context.view_layer.update(); group("pellet", [pel], 0.15, world=False)
s = O["SM_Sand"].data; n = len(s.vertices); p = get(s.vertices, "co", n).reshape(201, 261, 3)[::2, ::2]; nn = get(s.vertices, "normal", n).reshape(201, 261, 3)[::2, ::2]; h, w = p.shape[:2]
i = np.arange(h * w).reshape(h, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).ravel()
P.mesh("sand", gl(p), gl(nn), np.full((h * w, 4), 1.0), q); P.save("scene")

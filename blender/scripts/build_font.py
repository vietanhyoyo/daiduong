"""Chữ nổi: lấy nét chữ Inter (giấy phép OFL, có sẵn trong Blender), đủ dấu tiếng Việt. Game tự dựng khối từ nét này.
Chạy: Blender --background --factory-startup --python blender/scripts/build_font.py -- web/data"""
import bpy, os, sys, glob, json, unicodedata
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webmesh import Pack
out = os.path.abspath(sys.argv[-1]); f = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2")); cu = bpy.data.curves.new("T", "FONT"); cu.font = f; cu.fill_mode = "FRONT"; cu.resolution_u = 3; cu.dimensions = "2D"; ob = bpy.data.objects.new("T", cu); bpy.context.scene.collection.objects.link(ob)
def mesh(s, off):
    cu.body = s; cu.offset = off; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = ob.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); e.to_mesh_clear(); return v.reshape(-1, 3)[:, :2], t.reshape(-1, 3)
vn = "aàáảãạăằắẳẵặâầấẩẫậeèéẻẽẹêềếểễệiìíỉĩịoòóỏõọôồốổỗộơờớởỡợuùúủũụưừứửữựyỳýỷỹỵđ"; chars = sorted(set([chr(c) for c in range(33, 127)] + list(vn) + list(vn.upper()) + list("…–·")))
width = lambda s: (lambda v: v[:, 0].max() - v[:, 0].min())(mesh(s, 0)[0]); P = Pack(out); G = {}; xy, dr, tri, edg = [], [], [], []
for ch in chars:
    a, t = mesh(ch, 0.012); adv = width(ch + ch) - width(ch)
    e = {}  # cạnh viền: cạnh chỉ thuộc một tam giác, giữ chiều đi
    for q in t:
        x, y = a[q[1]] - a[q[0]], a[q[2]] - a[q[0]]
        if x[0] * y[1] - x[1] * y[0] < 0: q[1], q[2] = q[2], q[1]
        for i in range(3): e[(int(q[i]), int(q[(i + 1) % 3]))] = 1
    E = [k for k in e if (k[1], k[0]) not in e]; nr = np.zeros_like(a)
    for i, j in E: d = a[j] - a[i]; n = np.array([d[1], -d[0]]); n /= max(1e-6, np.hypot(*n)); nr[i] += n; nr[j] += n
    nr /= np.maximum(1e-6, np.hypot(nr[:, 0], nr[:, 1]))[:, None]; G[ch] = [sum(map(len, xy)), len(a), sum(map(len, tri)), len(t), sum(map(len, edg)), len(E), round(float(adv), 4)]; xy.append(a); dr.append(nr); tri.append(t); edg.append(np.array(E, np.int32).reshape(-1, 2))
G[" "] = [0, 0, 0, 0, 0, 0, round(float(width("n n") - width("nn")), 4)]; XY = np.concatenate(xy); S = float(np.abs(XY).max())
P.meta = {"glyphs": G, "scale": S, "xy": P.put(np.round(XY / S * 32767).astype("<i2")), "dir": P.put(np.round(np.concatenate(dr) * 127).astype("i1")), "tri": P.put(np.concatenate(tri).astype("<u2")), "edge": P.put(np.concatenate(edg).astype("<u2"))}
print("CHỮ", len(G), "đỉnh", len(XY), "tam giác", sum(map(len, tri)), "NFC", all(unicodedata.is_normalized("NFC", c) for c in G)); P.save("font")

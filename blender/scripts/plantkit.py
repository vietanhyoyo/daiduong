"""Đồ nghề chung cho cây cỏ, san hô, tàu đắm: ghép mảnh, tính pháp tuyến, morph đung đưa, đóng gói cho web."""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, noise as mn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from webmesh import Pack, gl
from paintkit import *
from realfish import Mesh, image, material
SIZE = 1024; TAU = 2 * math.pi; UP = np.array([0, 0, 1.0]); CELL = {}
def uv(name, a, s): x, y, w, h = CELL.get(name, (0, 0, 0, 0)); return np.stack([(x + np.clip(a, 0, 1) * w) / SIZE, (y + np.clip(s, 0, 1) * h) / SIZE], -1)

# ------------------------------------------------------------------ ghép mảnh. Mỗi đỉnh mang (biên độ, pha, hướng dời)
class Plant:
    def __init__(s): s.V, s.F, s.U, s.C, s.W = [], [], [], [], []; s.n = 0
    def add(s, V, F, U, W, C=None): V = np.asarray(V, float).reshape(-1, 3); s.V.append(V); s.F += [tuple(int(i) + s.n for i in f) for f in F]; s.U.append(np.asarray(U).reshape(-1, 2)); s.W.append(np.asarray(W, float).reshape(-1, 5)); s.C.append(np.ones((len(V), 3)) if C is None else np.asarray(C, float).reshape(-1, 3)); s.n += len(V)
    def ribbon(s, P, D, wid, name, W, across=3, cup=0.0, ruffle=0.0, tone=1.0, rng=None, v0=0.0, v1=1.0):
        """P: tâm dọc lá (n,3); D: hướng ngang (n,3); wid: nửa bề rộng (n,). W(t, e) -> (biên độ, pha, hx, hy, hz)."""
        n = len(P); T = np.gradient(P, axis=0); N = np.cross(T, D); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; V, U, w = [], [], []; k = 0 if rng is None else rng.random() * 9
        for j in range(n):
            t = j / (n - 1)
            for i in range(across): e = i / (across - 1) * 2 - 1; V.append(P[j] + D[j] * wid[j] * e + N[j] * (cup * wid[j] * e * e + ruffle * wid[j] * abs(e) * math.sin(t * 17 + e * 1.9 + k))); U.append(uv(name, (e + 1) / 2, v0 + (v1 - v0) * t)); w.append(W(t, e))
        s.add(V, [(j * across + i, j * across + i + 1, (j + 1) * across + i + 1, (j + 1) * across + i) for j in range(n - 1) for i in range(across - 1)], U, w, np.ones((len(V), 3)) * tone)
    def tube(s, P, R, name, W, seg=6, C=None, tone=1.0):
        n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); ref = np.array([1.0, .13, 0]); V, U, w, c = [], [], [], []
        for j in range(n):
            q = np.cross(T[j], ref); q /= np.linalg.norm(q); u = np.cross(q, T[j]); t = j / (n - 1)
            for i in range(seg): a = TAU * i / seg; V.append(P[j] + (q * math.cos(a) + u * math.sin(a)) * R[j]); U.append(uv(name, abs(2 * i / seg - 1), t)); w.append(W(t, 0)); c.append(np.ones(3) * tone if C is None else C(t, a))
        s.add(V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)] + [tuple((n - 1) * seg + i for i in (0, k, k + 1)) for k in range(1, seg - 1)], U, w, c)
    def data(s):
        V, W = np.concatenate(s.V), np.concatenate(s.W); m = Mesh(V, s.F, np.concatenate(s.U)); N = m.normals(); a, ph, d = W[:, :1], W[:, 1:2], W[:, 2:]; mo = [a * d * f(ph) for f in (np.cos, lambda q: -np.sin(q))]
        return m, N, np.concatenate(s.C), [(q, m.normals(V + q) - N) for q in mo]
G = {}; row = [0]
def setup(out, mat=None): G.update(K=Pack(out), mat=mat, sc=bpy.context.scene); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; return G["K"]
def finish(name): G["K"].save(name); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "..", name + ".blend")); print(name.upper(), "OK")
def ship(name, m, N, C, mo, shine=1.0):
    if G["mat"] is None: G["mat"] = vcol()
    G["K"].mesh(name, gl(m.V), gl(N), np.concatenate([C, np.full((len(C), 1), shine)], 1), m.tri.ravel(), m.uv, morphs=[(gl(a), gl(b)) for a, b in mo]); me = bpy.data.meshes.new("SM_" + name); me.from_pydata(m.V.tolist(), [], m.tri.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); lay = me.uv_layers.new(name="UV"); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); lay.data.foreach_set("uv", m.uv[vi].ravel().astype(np.float32)); at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).ravel().astype(np.float32)); me.materials.append(G["mat"]); ob = bpy.data.objects.new(me.name, me); G["sc"].collection.objects.link(ob); ob.location = (row[0], 0, 0); row[0] += 2.2
    if mo: ob.shape_key_add(name="Goc"); [ob.shape_key_add(name=k).data.foreach_set("co", (m.V + d).ravel().astype(np.float32)) for k, (d, _) in zip("cs", mo)]
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

def vcol(): m = bpy.data.materials.new("VCol"); m.use_nodes = True; n = m.node_tree; q = n.nodes.new("ShaderNodeVertexColor"); q.layer_name = "Col"; n.links.new(q.outputs[0], n.nodes["Principled BSDF"].inputs["Base Color"]); return m
# --- đá: khối nứt vỡ, trên phủ rêu và tảo vôi
def rock(seed, sub, flat, crag=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = np.random.default_rng(seed); o = Vector(r.random(3) * 50); st = np.array([1 + .5 * r.random(), .8 + .4 * r.random(), flat]); V = []
    planes = [(unit(r.normal(size=3) * [1, 1, .8]), .62 + .30 * r.random()) for _ in range(9)]
    for v in bm.verts:
        d = np.array(v.co); k = 1.0
        for n_, h in planes: k = min(k, h / max(1e-3, d.dot(n_)) if d.dot(n_) > .05 else 9)  # cắt phẳng từng mặt cho ra khối đá vỡ
        q = Vector(d * k); k *= 1 + crag * (.16 * mn.fractal(q * 1.6 + o, 1, 2, 4) + .10 * mn.ridged_multi_fractal(q * 2.3 + o, 1, 2, 4, 1, 2) - .10); V.append(d * k * st)
    V = np.array(V); V[:, 2] = np.maximum(V[:, 2], -.45 * flat); V *= .15; m = Mesh(V, [[v.index for v in f.verts] for f in bm.faces], np.zeros((len(V), 2))); bm.free(); N = m.normals(); z = (V[:, 2] / .15 / flat + .45) / 1.4; f = np.array([mn.fractal(Vector(v * 14) + o, 1, 2, 4) for v in V]); base = mix(hexc("#6f675c"), hexc("#9a8d78"), .5 + .8 * f) * (.62 + .5 * np.clip(z, 0, 1))[:, None]; top = sstep(.25, .85, N[:, 2] + .5 * f); moss = mix(hexc("#4f5230"), hexc("#7a7048"), .5 + f); pink = hexc("#8c6470"); g = np.array([mn.fractal(Vector(v * 7) + o * 2, 1, 2, 3) for v in V]); c = mix(base, moss, top * .70 * sstep(-.25, .20, f)); c = mix(c, pink, sstep(.14, .36, g) * .42); return m, N, np.clip(c, 0, 1), []

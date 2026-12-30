"""Các loài cá thân thon dựng bằng fishkit. Chạy: Blender --background --factory-startup --python blender/scripts/build_fish.py -- Grouper"""
import os, sys
from mathutils import Vector
WHO = sys.argv[-1]

HAPPY = '''
A = Act("AN_Puffer_Happy", 48, False, "Vui: lắc mình")
A.swim(amp=1.4, cycles=3, fins=1.0, fin_cycles=6, env=lambda f: 0.4 + 0.6 * sstep(3, 9, f) * (1 - sstep(38, 47, f)))
A.rot("root", "x", {0: 0, 8: 13, 16: -15, 24: 15, 32: -13, 40: 4, 48: 0})
A.rot("root", "z", {0: 0, 8: -8, 16: 10, 24: -10, 32: 8, 40: 0, 48: 0})
A.loc("root", "z", {0: 0, 5: -0.05, 14: 0.10, 23: 0.02, 32: 0.10, 42: 0.0, 48: 0})
A.prop("mouth_open", {0: 0, 5: 0.50, 12: 0.28, 20: 0.55, 30: 0.32, 38: 0, 48: 0})
A.prop("lid_lo", {0: 0, 7: 0.50, 38: 0.50, 46: 0})
A.prop("lid_up", {0: 0, 7: 0.18, 38: 0.18, 46: 0})
'''

def spots(nt, g, scale, lo, hi, stretch=(1, 1, 1)):
    """Đốm tròn rải đều trên da, 1 ở giữa đốm."""
    m = g["node"](nt, "ShaderNodeMapping"); nt.links.new(g["attr_node"](nt, "rest", "Vector"), m.inputs[0]); m.inputs["Scale"].default_value = stretch
    v = g["node"](nt, "ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = scale; v.inputs["Randomness"].default_value = 0.75; nt.links.new(m.outputs[0], v.inputs["Vector"]); return g["ramp"](nt, v.outputs["Distance"], hi, lo)

# ---------------------------------------------------------------- cá mú đỏ chấm xanh: đầu to, môi dày, mặt cau có
def grouper():
    def body(u, sstep):
        x = u.x * (0.94 if u.x >= 0 else 1.10); t = sstep(0.05, 1.0, -u.x); k = 1 - 0.62 * t; jaw = 1 + 0.10 * sstep(0.45, 0.9, u.x) * (u.z < 0)
        return Vector((x + 0.05 * sstep(0.5, 1, u.x) * sstep(0, 0.4, -u.z), u.y * 0.45 * (1 - 0.70 * t), u.z * (0.52 if u.z >= 0 else 0.54) * k * jaw + 0.02 * t))
    def skin(nt, r, g):
        mix, lin, ramp, op = g["mix"], g["lin"], g["ramp"], g["op"]; x, z = r[0], r[2]
        col = mix(nt, ramp(nt, z, -0.42, 0.40), lin("#f0a27a"), lin("#a8382c")); col = mix(nt, ramp(nt, op(nt, "ADD", op(nt, "MULTIPLY", op(nt, "SINE", op(nt, "MULTIPLY", x, 7.5)), 0.5), 0.5), 0.55, 0.95), col, mix(nt, ramp(nt, z, -0.4, 0.4), lin("#d97a55"), lin("#7d2424")))
        return mix(nt, op(nt, "MULTIPLY", spots(nt, g, 7.0, 0.20, 0.27), ramp(nt, z, -0.40, -0.18)), col, lin("#6fd6f5"))
    def fin(nt, s, ray, g):
        mix, lin, ramp, op = g["mix"], g["lin"], g["ramp"], g["op"]; col = mix(nt, op(nt, "MULTIPLY", ray, 0.5), mix(nt, ramp(nt, s, 0, 0.8), lin("#b04433"), lin("#8c2f2c")), lin("#e07a50")); return mix(nt, ramp(nt, s, 0.90, 0.96), col, lin("#7fdcf4"))
    def fins(g):
        fan, ridge, math, X, Z = g["fan"], g["ridge"], g["math"], g["X"], g["Z"]
        fan("SM_Grouper_TailFin", Vector((g["XT"], 0, g["ZT"])), -X, Z, 0.42, 74, 0.26, 6, ("tailfin_01", "tailfin_02"))
        ridge("SM_Grouper_Dorsal", 0.28, -0.82, lambda a: 0.06 + 0.19 * math.sin(math.pi * min(1, a * 1.9)) ** 0.6 * (a < 0.526) + (0.10 + 0.17 * math.sin(math.pi * (a - 0.526) / 0.54) if a >= 0.526 else 0.05 * a), True, "dorsal_02", 13)
        ridge("SM_Grouper_Anal", -0.34, -0.80, lambda a: 0.06 + 0.20 * math.sin(math.pi * (0.15 + 0.75 * a)), False, "anal_02", 5)
        for s, (org, out) in g["pecs"].items():
            sy = 1 if s == "L" else -1; fan(f"SM_Grouper_Pec_{s}", org, out, Vector((-0.10, 0, 1)), 0.40, 112, 0.15, 6, (f"pec_01_{s}", f"pec_02_{s}"), curl=0.10 * sy); fan(f"SM_Grouper_Pelvic_{s}", g["bot"](0.12) + Vector((0.06, 0.07 * sy, 0.16)), Vector((-0.6, 0.30 * sy, -0.8)), Vector((1, 0, -0.3)), 0.40, 54, 0.08, 4, ("body", "body"))
    return dict(name="Grouper", file="grouper.blend", body=body, body_n=32, skin=skin, fin=fin, fins=fins, happy=HAPPY, tail_x=-1.03, tail_z=0.03, eye_r=0.165, eye_dir=(0.60, 0.44, 0.33), cheek=(0.74, 0.46, -0.05), rim="#5a1a18",
        lid_rest=(0.5, 0.3, 0.3), iris=("#5a2a08", "#ffc545"), lip="#e98b72", mouth_z=-0.12, lip_r=0.034, mouths={"Basis": (0.215, 0.016, -0.045, -0.02), "mouth_open": (0.165, 0.170, 0.0, -0.02), "mouth_sad": (0.17, 0.014, -0.10, 0.02)})

# ---------------------------------------------------------------- cá mập: thon dài, lưng xanh xám, bụng trắng, hàm răng nhỏ tròn
def shark():
    def body(u, sstep):
        x = u.x * (1.04 if u.x >= 0 else 1.16); t = sstep(0.0, 1.0, -u.x); nose = 1 - 0.30 * sstep(0.35, 1.0, u.x); k = (1 - 0.70 * t) * nose
        return Vector((x, u.y * 0.37 * (1 - 0.74 * t) * nose, u.z * (0.37 if u.z >= 0 else 0.35) * k + 0.04 * sstep(0.5, 1, u.x) + 0.03 * t))
    def skin(nt, r, g):
        mix, lin, ramp, op = g["mix"], g["lin"], g["ramp"], g["op"]; x, y, z = r[0], r[1], r[2]
        edge = op(nt, "ADD", z, op(nt, "MULTIPLY", op(nt, "SINE", op(nt, "MULTIPLY", x, 5.0)), 0.025)); col = mix(nt, ramp(nt, z, 0.0, 0.34), lin("#7fb0cb"), lin("#3d6f93")); col = mix(nt, ramp(nt, edge, -0.02, -0.075), col, lin("#f7fbfd"))
        for x0 in (0.20, 0.275, 0.35): d = op(nt, "ABSOLUTE", op(nt, "SUBTRACT", op(nt, "ADD", x, op(nt, "MULTIPLY", z, 0.25)), x0)); col = mix(nt, op(nt, "MULTIPLY", op(nt, "MULTIPLY", ramp(nt, d, 0.013, 0.006), ramp(nt, z, -0.15, -0.12)), ramp(nt, z, 0.12, 0.08)), col, lin("#27465e"))
        return col
    def fin(nt, s, ray, g):
        mix, lin, ramp, op = g["mix"], g["lin"], g["ramp"], g["op"]; return mix(nt, ramp(nt, s, 0.72, 1.0), mix(nt, op(nt, "MULTIPLY", ray, 0.12), lin("#4a7d9f"), lin("#6fa3c0")), lin("#2c5674"))
    def fins(g):
        fan, math, X, Z, ring = g["fan"], g["math"], g["X"], g["Z"], g["ring"]; T = Vector((g["XT"] + 0.03, 0, g["ZT"]))
        def blade(name, org, chord, out, w, L, sweep, bones):
            """Vây nhọn hình lưỡi: gốc rộng, thon dần, vuốt cong về sau."""
            na, ns = 9, 12; vs, ss, rr = [], [], []; chord = chord.normalized(); out = out.normalized()
            for j in range(ns):
                q = j / (ns - 1); c = w * (1 - q) ** 0.75 * (1 - 0.25 * q) + 0.02
                for i in range(na): e = i / (na - 1) - 0.5; vs.append(org + out * L * (q - 0.10 * q * abs(e)) + chord * (e * c - sweep * q ** 1.6)); ss.append(q); rr.append(0.5)
            w2 = [g["sstep"](0.15, 0.9, q) for q in ss]; g["fin_mesh"](name, vs, na, ns, ss, rr, {bones[0]: [1 - v for v in w2], bones[1]: w2} if bones[0] != bones[1] else {bones[0]: [1.0] * len(vs)})
        blade("SM_Shark_TailUp", T, Vector((0.75, 0, 0.66)), Vector((-0.52, 0, 0.90)), 0.26, 0.70, 0.12, ("tailfin_01", "tailfin_02")); blade("SM_Shark_TailLo", T, Vector((0.75, 0, -0.66)), Vector((-0.40, 0, -0.92)), 0.24, 0.42, 0.08, ("tailfin_01", "tailfin_02"))
        blade("SM_Shark_Dorsal", g["top"](-0.04) - Z * 0.06, X, Vector((-0.12, 0, 1)), 0.50, 0.50, 0.26, ("body", "dorsal_02")); blade("SM_Shark_Dorsal2", g["top"](-0.76) - Z * 0.03, X, Z, 0.17, 0.18, 0.09, ("tail_02", "tail_02")); blade("SM_Shark_Anal", g["bot"](-0.70) + Z * 0.03, X, -Z, 0.17, 0.17, 0.09, ("tail_02", "anal_02"))
        for s, (org, out) in g["pecs"].items(): sy = 1 if s == "L" else -1; blade(f"SM_Shark_Pec_{s}", org + Vector((0.02, 0, 0)), Vector((1, 0.15 * sy, 0)), Vector((-0.16, 0.93 * sy, -0.46)), 0.34, 0.66, 0.28, (f"pec_01_{s}", f"pec_02_{s}"))
        def teeth(shape):  # răng ẩn sau môi khi ngậm miệng, ló ra khi há
            vs = []; L = 0.075 if shape == "mouth_open" else 0.004
            for up, n, a0 in ((1, 7, 22), (-1, 5, 34)):
                for i in range(n):
                    th = math.radians(up * (a0 + (180 - 2 * a0) * i / (n - 1))); a, b = ring(shape, th - 0.13, 0.98, 0.012), ring(shape, th + 0.13, 0.98, 0.012); m = (a + b) / 2; vs += [a, b, m - X * 0.02, m + Vector((0.006, 0, -up * L * (1 if up > 0 else 0.7)))]
            return vs
        vs = teeth("Basis"); fs = [f for i in range(0, len(vs), 4) for f in ((i, i + 1, i + 3), (i + 1, i + 2, i + 3), (i + 2, i, i + 3))]; ob = g["mesh_object"]("SM_Shark_Teeth", vs, fs, g["mat_flat"]("MAT_Shark_Tooth", "#ffffff", 0.2))
        for k in ("mouth_open", "mouth_sad"): g["shape_key"](ob, k, teeth(k))
        g["weights"](ob, {"body": [1.0] * len(vs)}); g["bind"](ob); g["drive_keys"](ob)
    return dict(name="Shark", file="shark.blend", body=body, body_n=32, skin=skin, fin=fin, fins=fins, happy=HAPPY, tail_x=-1.10, tail_z=0.03, eye_r=0.125, eye_dir=(0.70, 0.40, 0.13), cheek=(0.80, 0.36, -0.06), rim="#1f3f57", blush="#ff9f95",
        lid_rest=(0.5, 0.3, 0.2), iris=("#0d2c44", "#3f8fc0"), lip="#dfeaf0", mouth_z=-0.105, lip_r=0.013, mouths={"Basis": (0.185, 0.012, 0.055, -0.03), "mouth_open": (0.150, 0.120, 0.02, -0.03), "mouth_sad": (0.14, 0.012, -0.05, 0.0)})

SPEC = {"Grouper": grouper, "Shark": shark}[WHO]()
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fishkit.py")).read(), "fishkit.py", "exec"))

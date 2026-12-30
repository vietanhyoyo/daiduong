"""Dựng cá hề. Chạy: Blender --background --factory-startup --python blender/scripts/build_clown.py"""
import os
from mathutils import Vector


def body(u, sstep):
    """Thân bầu, dẹt hai bên, thon về đuôi."""
    x = u.x * (0.90 if u.x >= 0 else 1.10); k = 1 - 0.68 * sstep(0.10, 1.0, -u.x)
    return Vector((x, u.y * 0.47 * (1 - 0.72 * sstep(0.10, 1.0, -u.x)), u.z * (0.62 if u.z >= 0 else 0.60) * k + 0.03 * sstep(0.3, 1.0, -u.x)))


def skin(nt, r, g):
    op, ramp, mix, lin = g["op"], g["ramp"], g["mix"], g["lin"]; x, z = r[0], r[2]
    col = mix(nt, ramp(nt, z, -0.45, 0.45), lin("#ff9d3b"), lin("#ef5a14")); z2 = op(nt, "MULTIPLY", z, z)
    for x0, w, bend, edge in ((0.30, 0.095, 0.30, 0.040), (-0.22, 0.125, 0.55, 0.045), (-0.83, 0.060, 0.40, 0.035)):  # ba sọc trắng viền đen
        d = op(nt, "ABSOLUTE", op(nt, "SUBTRACT", op(nt, "ADD", x, op(nt, "MULTIPLY", z2, bend)), x0))
        col = mix(nt, ramp(nt, d, w + edge + 0.012, w + edge - 0.006), col, lin("#1d1720")); col = mix(nt, ramp(nt, d, w + 0.010, w - 0.006), col, lin("#fffaf0"))
    return col


def fin(nt, s, ray, g):
    op, ramp, mix, lin = g["op"], g["ramp"], g["mix"], g["lin"]
    col = mix(nt, op(nt, "MULTIPLY", ray, 0.45), mix(nt, ramp(nt, s, 0.0, 0.7), lin("#f06a18"), lin("#ff9a35")), lin("#d94e0c"))
    return mix(nt, ramp(nt, s, 0.93, 0.965), mix(nt, ramp(nt, s, 0.70, 0.76), col, lin("#1d1720")), lin("#fff6e6"))


def fins(g):
    fan, ridge, math, X, Z = g["fan"], g["ridge"], g["math"], g["X"], g["Z"]
    fan("SM_Clown_TailFin", Vector((g["XT"], 0, g["ZT"])), -X, Z, 0.50, 78, 0.24, 6, ("tailfin_01", "tailfin_02"))
    ridge("SM_Clown_Dorsal", 0.30, -0.80, lambda a: 0.05 + 0.20 * math.sin(math.pi * min(1, a * 2.1)) ** 0.7 * (a < 0.476) + (0.13 + 0.17 * math.sin(math.pi * (a - 0.476) / 0.56) if a >= 0.476 else 0.08 * a), True, "dorsal_02", 11)
    ridge("SM_Clown_Anal", -0.28, -0.80, lambda a: 0.06 + 0.22 * math.sin(math.pi * (0.15 + 0.75 * a)), False, "anal_02", 6)
    for s, (org, out) in g["pecs"].items():
        fan(f"SM_Clown_Pec_{s}", org, out, Vector((-0.10, 0, 1)), 0.42, 108, 0.14, 6, (f"pec_01_{s}", f"pec_02_{s}"), curl=0.10 if s == "L" else -0.10)
        sy = 1 if s == "L" else -1; fan(f"SM_Clown_Pelvic_{s}", g["bot"](0.10) + Vector((0.08, 0.05 * sy, 0.18)), Vector((-0.55, 0.30 * sy, -0.8)), Vector((1, 0, -0.3)), 0.47, 56, 0.08, 4, ("body", "body"))


HAPPY = '''
A = Act("AN_Puffer_Happy", 48, False, "Vui: lắc mình")
A.swim(amp=1.5, cycles=4, fins=1.0, fin_cycles=8, env=lambda f: 0.4 + 0.6 * sstep(3, 9, f) * (1 - sstep(38, 47, f)))
A.rot("root", "x", {0: 0, 6: 16, 12: -18, 18: 18, 24: -18, 30: 16, 36: -10, 42: 0, 48: 0})
A.rot("root", "z", {0: 0, 6: -10, 12: 12, 18: -12, 24: 12, 30: -10, 36: 6, 42: 0, 48: 0})
A.loc("root", "z", {0: 0, 5: -0.06, 13: 0.12, 21: 0.02, 29: 0.12, 40: 0.0, 48: 0})
A.prop("mouth_open", {0: 0, 5: 0.55, 12: 0.30, 20: 0.60, 30: 0.35, 38: 0, 48: 0})
A.prop("lid_lo", {0: 0, 7: 0.55, 38: 0.55, 46: 0})
A.prop("lid_up", {0: 0, 7: 0.20, 38: 0.20, 46: 0})
'''
SPEC = dict(name="Clown", file="clown.blend", body=body, body_n=30, skin=skin, fin=fin, fins=fins, happy=HAPPY, tail_x=-1.03, tail_z=0.03, eye_r=0.205, eye_dir=(0.66, 0.44, 0.20), cheek=(0.74, 0.44, -0.20), rim="#8a2f08",
            lid_rest=(0.62, 0.3, 0.12), iris=("#6b2a0c", "#ff8a24"), lip="#ffb27a", mouth_z=-0.13, lip_r=0.019, mouths={"Basis": (0.125, 0.014, 0.060, -0.02), "mouth_open": (0.095, 0.105, 0.0, -0.02), "mouth_sad": (0.10, 0.012, -0.05, 0.02)})
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fishkit.py")).read(), "fishkit.py", "exec"))

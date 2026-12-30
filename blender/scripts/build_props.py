"""Vật nhỏ trong biển: trứng cá. Chạy: Blender --background --factory-startup --python blender/scripts/build_props.py -- web/data"""
import os, sys
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "softkit.py")).read(), "softkit.py", "exec"))
out = os.path.abspath(sys.argv[-1]); P = Pack(out)
random.seed(3); e = Part(0.75); dots = [Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized() for _ in range(15)]
def shell(d, p): k = max(d.dot(q) - (0.952 + 0.02 * (i % 3)) for i, q in enumerate(dots)); return mix(mix(hexc("FFF7E8"), hexc("FFE0C4"), 0.5 - d.z * 0.5), hexc("F59A6E"), sst(-0.006, 0.006, k))
e.blob((0, 0, 0), (0.80, 0.80, 1.0), shell, rings=26, seg=34, warp=lambda d, p: Vector((p.x * (1 - 0.13 * d.z), p.y * (1 - 0.13 * d.z), p.z)))
egg = e.build("SM_Egg"); pack(P, egg, "egg"); P.save("props"); save_blend("props.blend")

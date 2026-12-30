"""Render từng animation ra PNG nền trong suốt.
Chạy: Blender --background blender/puffer.blend --python blender/scripts/render_puffer.py -- <thư mục ra> <cỡ px> [bước khung] [tên animation,...]
"""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:]
out, size = argv[0], int(argv[1])
step = int(argv[2]) if len(argv) > 2 else 1
only = argv[3].split(",") if len(argv) > 3 else None
sc, arm = bpy.context.scene, bpy.data.objects["ARM_Puffer"]
sc.render.resolution_x = sc.render.resolution_y = size
for t in arm.animation_data.nla_tracks:
    t.mute = True
for act in [a for a in bpy.data.actions if a.name.startswith("AN_Puffer_")]:
    nm = act.name.split("_")[-1]
    if only and nm not in only:
        continue
    arm.animation_data.action = act
    if arm.animation_data.action_slot is None:
        arm.animation_data.action_slot = act.slots[0]
    d = os.path.join(out, nm)
    os.makedirs(d, exist_ok=True)
    T = act["frames"]
    for f in range(0, T if act["loop"] else T + 1, step):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(d, f"{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    print("RENDERED", nm)

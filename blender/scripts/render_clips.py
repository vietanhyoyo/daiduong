"""Render khung hình cho widget ở 30 khung/giây (có nội suy giữa khung).
Chạy: Blender --background blender/puffer.blend --python blender/scripts/render_clips.py -- <thư mục ra> <cỡ px> <Clip,...>
"""
import bpy, os, sys
out, size, names = sys.argv[-3], int(sys.argv[-2]), sys.argv[-1].split(",")
# "Swim:20" = xuất clip Swim với 20 khung thay vì mặc định
# clip: (số khung, tổng số khung 24fps được trải đều)
CLIPS = {"Swim": (30, 24), "Chase": (15, 12), "Turn": (30, 18), "Eat": (50, 40), "Happy": (60, 60)}
sc, arm = bpy.context.scene, bpy.data.objects["ARM_Puffer"]
sc.render.resolution_x = sc.render.resolution_y = size
for t in arm.animation_data.nla_tracks:
    t.mute = True
for nm in names:
    nm, _, count = nm.partition(":")
    n, span = CLIPS[nm]
    n = int(count or n)
    arm.animation_data.action = bpy.data.actions[f"AN_Puffer_{nm}"]
    os.makedirs(f"{out}/{nm}", exist_ok=True)
    for i in range(n):
        f = i * span / n
        sc.frame_set(int(f), subframe=f % 1)
        sc.render.filepath = f"{out}/{nm}/{i:02d}.png"
        bpy.ops.render.render(write_still=True)
    print("RENDERED", nm, n)

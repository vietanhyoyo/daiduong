"""Render bể (40 khung, 20 khung/giây, @3x) hoặc viên thức ăn (30 khung xoay).
Chạy: Blender --background blender/tank.blend --python blender/scripts/render_tank.py -- <thư mục ra> <tank|food> <khung đầu> <khung cuối> [bước]
"""
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
out, what, lo, hi = a[0], a[1], int(a[2]), int(a[3]); step = int(a[4]) if len(a) > 4 else 1
sc = bpy.context.scene; n = 40
if what == "food":
    n = 30; sc.camera = bpy.data.objects["CAM_Food"]; sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 96; sc.render.image_settings.color_mode = "RGBA"
    bpy.data.collections["COL_Tank"].hide_render = True
os.makedirs(f"{out}/{what}", exist_ok=True)
for i in range(lo, hi, step):
    f = i * 48 / n; sc.frame_set(int(f), subframe=f % 1)
    sc.render.filepath = f"{out}/{what}/{i:02d}.png"; bpy.ops.render.render(write_still=True)
print("RENDERED", what, lo, hi)

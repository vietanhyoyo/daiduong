"""Ảnh xem thử một con cá: bơi, há miệng, đói, từ trước mặt. Chạy: Blender --background blender/shark.blend --python blender/scripts/render_look.py -- Shark ra.png"""
import bpy, sys, os
name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); s = bpy.context.scene; a = bpy.data.objects[f"ARM_{name}"]
for t in a.animation_data.nla_tracks: t.mute = True
s.render.resolution_x = s.render.resolution_y = 420; s.eevee.taa_render_samples = 8; rig = bpy.data.objects["CTRL_View"]; yaw = rig.rotation_euler.z
for i, (clip, f, turn) in enumerate((("Swim", 6, 0), ("Chase", 4, 0.35), ("Eat", 8, 0), ("Hungry", 10, 0))):
    a.animation_data.action = bpy.data.actions[f"AN_{name}_{clip}"]; s.frame_set(f); rig.rotation_euler.z = yaw + turn; s.render.filepath = f"{out}.{i}.png"; bpy.ops.render.render(write_still=True)

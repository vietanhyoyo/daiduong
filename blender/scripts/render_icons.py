"""Hình nhỏ của từng loài cho khay thả cá. Chạy: Blender --background blender/puffer.blend --python blender/scripts/render_icons.py -- Puffer web/data/icon_puffer.png"""
import bpy, sys, os, math
from mathutils import Vector
name, out = sys.argv[-2], os.path.abspath(sys.argv[-1]); s = bpy.context.scene
if name == "Anchovy":  # ba con cá cơm bơi cùng nhau
    src = bpy.data.objects["SM_Anchovy"]
    for o in list(s.objects):
        if o != src: o.hide_render = True
    for loc, k in (((-0.10, 0.25, 0.27), 0.9), ((-0.16, -0.1, -0.27), 0.85)): d = src.copy(); s.collection.objects.link(d); d.location = loc; d.scale = (k, k, k)
    src.location = (0.10, 0, 0); cd = bpy.data.cameras.new("C"); cd.type, cd.ortho_scale = "ORTHO", 1.42; cam = bpy.data.objects.new("C", cd); s.collection.objects.link(cam); cam.location = (1.6, -5, 0.6); cam.rotation_euler = (Vector((-0.02, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler(); s.camera = cam
    for loc, e in (((-2, -4, 5), 3.0), ((3, -4, -1), 1.2)): l = bpy.data.lights.new("L", "SUN"); l.energy = e; o = bpy.data.objects.new("L", l); s.collection.objects.link(o); o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.75, 0.9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
else:
    a = bpy.data.objects[f"ARM_{name}"]
    for t in a.animation_data.nla_tracks: t.mute = True
    a.animation_data.action = bpy.data.actions[f"AN_{name}_Swim"]; s.frame_set(6); s.camera.data.ortho_scale = 2.95 if name == "Puffer" else 2.6
r = s.render; r.engine = "BLENDER_EEVEE"; r.resolution_x = r.resolution_y = 256; r.film_transparent = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; s.view_settings.view_transform = "Standard"; r.filepath = out; bpy.ops.render.render(write_still=True)

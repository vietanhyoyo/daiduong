"""Khung bể và viên thức ăn -> asset catalog. App dùng 40 khung nét đủ (@3x); widget dùng 20 khung @1.5x để nhẹ bộ nhớ.
Chạy: uv run --no-project --with pillow python tools/make_tank_assets.py <thư mục render> ios
"""
import glob, json, os, shutil, sys
from PIL import Image
src, ios = sys.argv[1:3]
INFO = {"info": {"author": "xcode", "version": 1}}
def save(cat, name, im, ext):
    d = f"{cat}/{name}.imageset"; os.makedirs(d)
    im.save(f"{d}/{name}.{ext}", quality=92) if ext == "jpg" else im.save(f"{d}/{name}.{ext}", optimize=True)
    json.dump({"images": [{"filename": f"{name}.{ext}", "idiom": "universal"}], **INFO}, open(f"{d}/Contents.json", "w"))
app, both = f"{ios}/App/Tank.xcassets", f"{ios}/Shared/TankWidget.xcassets"
for c in (app, both):
    shutil.rmtree(c, ignore_errors=True); os.makedirs(c); json.dump(INFO, open(f"{c}/Contents.json", "w"))
tank = sorted(glob.glob(f"{src}/tank/*.png")); food = sorted(glob.glob(f"{src}/food/*.png"))
assert (len(tank), len(food)) == (40, 30), (len(tank), len(food))
for i, f in enumerate(tank):
    im = Image.open(f).convert("RGB"); save(app, f"Tank_{i:02d}", im, "jpg")
    if i % 2 == 0: save(both, f"TankW_{i // 2:02d}", im.resize((507, 237), Image.LANCZOS), "jpg")
for i, f in enumerate(food): save(both, f"Food_{i:02d}", Image.open(f).convert("RGBA"), "png")
print("tank assets OK")

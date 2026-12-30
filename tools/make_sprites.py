"""Cắt sát viền khung hình đã render -> asset catalog @3x + Clips.swift (kích thước, độ lệch tâm).
Chạy: uv run --no-project --with pillow python tools/make_sprites.py <thư mục khung> ios
"""
import glob, json, os, shutil, sys
from PIL import Image
src, ios = sys.argv[1:3]
SCALE = 0.68  # cá rộng khoảng 90 point, vừa widget 2x2
cat = f"{ios}/Shared/Fish.xcassets"
shutil.rmtree(cat, ignore_errors=True)
os.makedirs(cat)
INFO = {"info": {"author": "xcode", "version": 1}}
json.dump(INFO, open(f"{cat}/Contents.json", "w"))
LOOP = {"Swim": True, "Chase": True, "Turn": False, "Eat": False, "Happy": False}
rows, total = [], 0
for nm, loop in LOOP.items():
    ims = [Image.open(f).convert("RGBA") for f in sorted(glob.glob(f"{src}/{nm}/*.png"))]
    n = round(ims[0].width * SCALE)
    ims = [im.resize((n, n), Image.LANCZOS) for im in ims]
    W = ims[0].width
    bs = [im.getchannel("A").getbbox() for im in ims]
    b = [min(x[0] for x in bs) - 3, min(x[1] for x in bs) - 3, max(x[2] for x in bs) + 3, max(x[3] for x in bs) + 3]
    b[2] += -(b[2] - b[0]) % 3
    b[3] += -(b[3] - b[1]) % 3
    w, h = b[2] - b[0], b[3] - b[1]
    total += w * h * 4 * len(ims)
    for i, im in enumerate(ims):
        d = f"{cat}/{nm}_{i:02d}.imageset"
        os.makedirs(d)
        im.crop(b).save(f"{d}/{nm}_{i:02d}@3x.png", optimize=True)
        json.dump({"images": [{"filename": f"{nm}_{i:02d}@3x.png", "idiom": "universal", "scale": "3x"}], **INFO}, open(f"{d}/Contents.json", "w"))
    dx, dy = ((b[0] + b[2]) / 2 - W / 2) / 3, ((b[1] + b[3]) / 2 - W / 2) / 3
    rows.append(f'    static let {nm.lower()} = Clip(name: "{nm}", frames: {len(ims)}, loops: {str(loop).lower()}, size: CGSize(width: {w / 3:g}, height: {h / 3:g}), offset: CGSize(width: {dx:.2f}, height: {dy:.2f}))')
open(f"{ios}/Shared/Clips.swift", "w").write('''// Sinh tự động bởi tools/make_sprites.py, đừng sửa tay.
import CoreGraphics

struct Clip: Hashable, Sendable {
    let name: String
    let frames: Int
    let loops: Bool
    /// Kích thước khung đã cắt và độ lệch so với tâm cá, tính bằng point.
    let size: CGSize
    let offset: CGSize

    /// Tốc độ của bộ ảnh. 30 chia hết 60 Hz nên mỗi khung hiện đều nhau.
    static let fps = 30
    func image(_ index: Int) -> String { name + (index < 10 ? "_0" : "_") + String(index) }

''' + "\n".join(rows) + "\n}\n")
print("decoded MB", round(total / 1e6, 1), "| files MB", round(sum(os.path.getsize(f) for f in glob.glob(cat + "/*/*.png")) / 1e6, 1))
print("\n".join(rows))
# icon tạm
g = Image.new("RGB", (1, 1024))
for y in range(1024):
    t = y / 1023
    g.putpixel((0, y), tuple(round(a + (c - a) * t) for a, c in zip((139, 219, 240), (28, 118, 160))))
icon = g.resize((1024, 1024)).convert("RGBA")
im = Image.open(sorted(glob.glob(f"{src}/Swim/*.png"))[12]).convert("RGBA")
im = im.crop(im.getchannel("A").getbbox())
s = 860 / im.width
im = im.resize((860, round(im.height * s)), Image.LANCZOS)
icon.alpha_composite(im, (82, (1024 - im.height) // 2))
d = f"{ios}/App/Assets.xcassets/AppIcon.appiconset"
os.makedirs(d, exist_ok=True)
icon.convert("RGB").save(f"{d}/icon.png")
json.dump(INFO, open(f"{ios}/App/Assets.xcassets/Contents.json", "w"))
json.dump({"images": [{"filename": "icon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}], **INFO}, open(f"{d}/Contents.json", "w"))

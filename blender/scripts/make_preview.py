"""Ghép khung hình đã render thành video xem thử và ảnh tổng hợp.
Chạy: uv run --no-project --with pillow python blender/scripts/make_preview.py <thư mục khung> <thư mục ra>
"""
import glob, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
S, FPS = 900, 24
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
CLIPS = [  # thư mục, tên, ghi chú, số lần lặp, khung tiêu biểu
    ("Swim", "Bơi", "lặp 1 giây", 4, 10), ("Turn", "Quay đầu", "0,75 giây", 2, 9), ("Chase", "Đuổi mồi", "lặp 0,5 giây", 6, 4),
    ("Eat", "Ăn", "lấy đà, đớp, nhai, nuốt", 2, 8), ("Happy", "Vui", "phồng tròn, gai dựng lên", 2, 28),
    ("Hungry", "Đói", "bụng hóp, mắt buồn, lặp 2 giây", 2, 26), ("Weak", "Lả", "nhợt màu, thở chậm, lặp 2,5 giây", 2, 5),
    ("Refuse", "Từ chối ăn", "no rồi, nhắm mắt lắc đầu", 2, 14)]


def water(w, h):
    a, b, g = (139, 219, 240), (28, 118, 160), Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        g.putpixel((0, y), tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    im = g.resize((w, h)).convert("RGBA")
    ImageDraw.Draw(im).ellipse((-w * 0.3, h * 0.93, w * 1.3, h * 1.25), fill=(238, 214, 160, 255))
    return im


big, small, tiny = (ImageFont.truetype(FONT, s) for s in (50, 26, 18))
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S}x{S}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{out}/puffer_preview.mp4"], stdin=subprocess.PIPE)
for n, (d, name, note, rep, _) in enumerate(CLIPS, 1):
    bg = water(S, S)
    dr = ImageDraw.Draw(bg)
    dr.text((40, 32), f"{n}. {name}", font=big, fill="white")
    dr.text((42, 94), note, font=small, fill=(235, 250, 255))
    dr.rounded_rectangle((S - 168, S - 168, S - 28, S - 28), 32, fill=(66, 160, 196), outline="white", width=3)
    dr.text((S - 98, S - 186), "cỡ nhỏ", font=tiny, fill="white", anchor="mm")
    frames = []
    for f in sorted(glob.glob(f"{src}/{d}/*.png")):
        im, c = Image.open(f).convert("RGBA"), bg.copy()
        c.alpha_composite(im.resize((780, 780), Image.LANCZOS), (60, 90))
        c.alpha_composite(im.resize((132, 132), Image.LANCZOS), (S - 164, S - 164))
        frames.append(c.convert("RGB").tobytes())
    for _ in range(rep):
        for b in frames:
            ff.stdin.write(b)
ff.stdin.close()
assert ff.wait() == 0

W = 440
sheet = water(W * 4, W * 2)
dr = ImageDraw.Draw(sheet)
for i, (d, name, _, _, k) in enumerate(CLIPS):
    x, y = i % 4 * W, i // 4 * W
    sheet.alpha_composite(Image.open(f"{src}/{d}/{k:03d}.png").convert("RGBA").resize((W, W), Image.LANCZOS), (x, y + 14))
    dr.text((x + 20, y + 14), name, font=small, fill="white")
sheet.convert("RGB").save(f"{out}/puffer_poses.png")

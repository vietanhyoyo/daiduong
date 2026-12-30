"""Vân lặp không thấy mối nối cho web: gợn cát, hạt cát, đá. Đỏ, lục: hướng mặt; lam: sáng tối.
Chạy: uv run --no-project --with pillow --with numpy python tools/make_textures.py web/data
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender", "scripts"))
from paintkit import cells, fbm, noise, sstep, _rand
out = sys.argv[1]; N = 512; y, x = np.mgrid[0:N, 0:N] / N
def save(name, h, tone, size):
    """h: độ cao theo đơn vị thế giới; size: một ô vân rộng bao nhiêu đơn vị."""
    p = size / N; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * p); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * p); l = np.sqrt(gx * gx + gy * gy + 1); a = np.dstack([-gx / l * .5 + .5, -gy / l * .5 + .5, np.clip(tone, 0, 1)]); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/{name}.png"); print(name, "độ dốc lớn nhất", round(float(np.sqrt(gx * gx + gy * gy).max()), 2))
# --- gợn cát: sống gợn chạy ngang hướng nhìn, uốn lượn, chỗ rõ chỗ mờ
w = (fbm(x * 3, y * 3, 4, 3, 3) - .5) * 3.4 + .35 * (fbm(x * 12, y * 12, 3, 5, 12) - .5); ph = 17 * x + 3 * y + w; f = np.mod(ph, 1); crest = np.where(f < .64, f / .64, (1 - f) / .36); crest = sstep(0, 1, crest) ** 1.15; k = .35 + .65 * sstep(.32, .62, fbm(x * 4, y * 4, 3, 21, 4)); big = fbm(x * 2, y * 2, 4, 31, 2)
save("ripple", .030 * crest * k + .10 * big, .42 + .30 * crest * k + .34 * (big - .5) + .12 * (fbm(x * 32, y * 32, 3, 9, 32) - .5), 5.0)
# --- hạt cát, vụn vỏ sò, sỏi li ti
r = _rand((x * N).astype(int), (y * N).astype(int), 5); r = (r * 2 + np.roll(r, 1, 0) + np.roll(r, 1, 1) + np.roll(np.roll(r, 1, 0), 1, 1)) / 5; d, d2, who = cells(x * 42, y * 42, 3, .9, 42); peb = (1 - sstep(.20, .34, d)) * (who > .90); d3, _, w3 = cells(x * 16, y * 16, 9, .9, 16); ang = np.sin(np.arctan2(np.mod(y * 16, 1) - .5, np.mod(x * 16, 1) - .5) * 2 + w3 * 9); shell = (1 - sstep(.13, .19, d3 * (1 + .35 * ang))) * (w3 > .86); f = fbm(x * 24, y * 24, 4, 4, 24)
save("grain", .0045 * r + .010 * peb * np.sqrt(np.clip(1 - (d / .34) ** 2, 0, 1)) + .012 * shell + .010 * f, .50 + .42 * (r - .5) + .20 * (f - .5) - .24 * peb * (who < .92) + .22 * peb * (who >= .92) + .38 * shell, 1.6)
# --- đá: khía, nứt, rỗ
u, v = [q * 4 + 1.1 * (fbm(x * 4, y * 4, 5, k, 4) - .5) + .30 * (fbm(x * 16, y * 16, 3, k + 1, 16) - .5) for q, k in ((x, 51), (y, 61))]; a, b, wh = cells(u, v, 45, .95, 4); crack = 1 - sstep(.0, .10, b - a); vein = sstep(.42, .60, fbm(x * 3, y * 3, 3, 71, 3)); crack = crack * vein
rid = 1 - np.abs(2 * fbm(x * 4, y * 4, 6, 41, 4) - 1); rid2 = 1 - np.abs(2 * fbm(x * 9, y * 9, 5, 43, 9) - 1); pit, _, wp = cells(x * 34, y * 34, 47, .95, 34); pits = (1 - sstep(.10, .30, pit)) * (wp > .70) * sstep(.45, .6, fbm(x * 6, y * 6, 3, 73, 6))
save("rock", .085 * rid ** 2 + .045 * rid2 ** 2 - .035 * crack - .012 * pits + .02 * sstep(0, .3, b - a) * wh, .30 + .40 * rid ** 1.5 + .16 * (rid2 - .6) + .10 * (wh - .5) - .24 * crack - .16 * pits + .20 * (fbm(x * 40, y * 40, 3, 49, 40) - .5), 2.0)

# --- thịt san hô: nụ tròn san sát, có lỗ ở giữa
a, b, wh = cells(x * 22, y * 22, 81, .8, 22); cup = np.exp(-((a - .24) / .13) ** 2); pore = 1 - sstep(.05, .20, a); a2, _, w2 = cells(x * 60, y * 60, 83, .9, 60); fine = 1 - sstep(0, .5, a2)
save("polyp", .013 * cup - .008 * pore + .0035 * fine + .02 * fbm(x * 4, y * 4, 3, 85, 4), .50 + .24 * cup - .30 * pore + .14 * (fine - .5) + .30 * (fbm(x * 6, y * 6, 4, 87, 6) - .5) + .10 * (wh - .5), 1.0)
# --- gỗ ngâm nước lâu năm: thớ dọc theo x, nứt, mắt gỗ, hà bám
kn = np.exp(-(((np.mod(x + .5, 1) - .5 - .12) * 9) ** 2 + ((y - .62) * 22) ** 2)); f = fbm(x * 3, y * 44 + 3 * (fbm(x * 3, y * 3, 3, 91, 3) - .5) + 5 * kn, 4, 93, 0); g = fbm(x * 5, y * 110, 3, 95, 0); w = np.minimum(1, 6 * np.minimum(np.minimum(y, 1 - y), np.minimum(x, 1 - x) * 1.5)); f, g = [q * w + np.roll(np.roll(q, N // 2, 0), N // 2, 1) * (1 - w) for q in (f, g)]; crack = sstep(.60, .74, 1 - np.abs(2 * f - 1)) * sstep(.45, .6, fbm(x * 4, y * 8, 3, 97, 0) * w + .5 * (1 - w)); a, _, wb = cells(x * 20, y * 20, 99, .9, 20); barn = np.exp(-((a - .15) / .07) ** 2) * (wb > .86)
save("wood", .022 * f + .010 * g - .020 * crack + .014 * barn, .46 + .55 * (f - .5) + .35 * (g - .5) - .30 * crack + .35 * barn, 1.4)

"""Đồ vật làm giao diện: con trai, xô, lọ tôm, biển gỗ, la bàn, ốc, ống nước, ngọc trai...
Mặt quay về người xem là -Y. Chạy: Blender --background --factory-startup --python blender/scripts/build_ui.py -- web/data [ảnh xem thử]"""
import os, sys
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "softkit.py")).read(), "softkit.py", "exec"))
A = sys.argv[sys.argv.index("--") + 1:]; P = Pack(os.path.abspath(A[0])); OBS = []; random.seed(5)
def done(part, name): ob = part.build("SM_" + name, at=(len(OBS) * 3.2, 0, 0)); pack(P, ob, name); OBS.append(ob)
W0, W1, W2 = hexc("C98A4B"), hexc("9A5F2E"), hexc("6E3F1C"); BR0, BR1 = hexc("F2C661"), hexc("A86F22")
def grain(x, z, s):
    a = z * 9 + 0.9 * sin(x * 1.3 + s) + 0.35 * sin(x * 3.7 + s * 2); k = 0.5 + 0.5 * sin(a * 2.3 + 1.3 * sin(a * 0.9 + s)); kn = math.exp(-(((x - 0.9 * sin(s * 7)) * 2.2) ** 2 + ((z - 0.15 * sin(s * 5)) * 7) ** 2)); return min(1, 0.75 * k * k + 0.8 * kn)
def pillow(s, w, h, d, edge=lambda v: (-1, 1), nx=44, ny=18, seed=1.0, bev=0.10, tone=0.0, cx=0, cz=0, cy=0):
    """Tấm ván vát tròn: edge(v) cho mép trái và phải theo chiều cao v (-1..1)."""
    o = len(s.V); R = lambda t: 1 - math.sqrt(max(0, 1 - t * t))
    for j in range(ny + 3):
        jj = max(0, min(ny, j - 1)); v = -1 + 2 * jj / ny; v = math.copysign(1 - (1 - abs(v)) ** 1.5, v)
        for i in range(nx + 3):
            ii = max(0, min(nx, i - 1)); u = -1 + 2 * ii / nx; u = math.copysign(1 - (1 - abs(u)) ** 1.9, u); l, r = edge(v); x = (l + (r - l) * (u + 1) / 2) * w / 2; z = v * h / 2 * (1 + 0.035 * sin(x * 2.1 + seed * 3) * (1 if h < 1 else 0.3)); ex = max(0, 1 - (1 - abs(u)) * w / 2 / bev); ez = max(0, 1 - (1 - abs(v)) * h / 2 / bev)
            g = grain(x, z, seed); y = -d / 2 + bev * R(min(1, math.hypot(ex, ez))) + 0.010 * g; back = j in (0, ny + 2) or i in (0, nx + 2)
            c = mix(mix(W0, W1, 0.15 + 0.75 * g + tone), W2, 0.55 * max(ex, ez) ** 2 + 0.12 * noise(Vector((x * 2, z * 6, seed)))); s._add((x + cx, d / 2 if back else y + cy, z + cz), mix(c, W2, 0.6) if back else c, None)
    n = nx + 3
    for j in range(ny + 2):
        for i in range(nx + 2): a = o + j * n + i; s.F.append((a, a + 1, a + n + 1, a + n))
def nail(s, x, z, y, r=0.045): s.shine = 0.8; s.blob((x, y, z), (r, r * 0.7, r), lambda d, p: mix(hexc("8A8F96"), hexc("3D4249"), 0.5 - 0.5 * d.z), rings=6, seg=10); s.shine = 0.3
# ván dài, biển lớn ba tấm, biển mũi tên
s = Part(0.3); pillow(s, 4.0, 0.80, 0.22, nx=60, seed=1.4); [nail(s, x, 0, -0.12) for x in (-1.82, 1.82)]; done(s, "plank")
s = Part(0.3)
for k, (z, sd, t) in enumerate(((0.68, 2.1, 0.0), (0.0, 3.7, 0.10), (-0.68, 5.2, -0.06))): pillow(s, 3.0 + 0.05 * sin(sd * 9), 0.70, 0.20, nx=50, seed=sd, bev=0.09, tone=t, cx=0.02 * sin(sd * 5), cz=z)
for x in (-1.36, 1.36): [nail(s, x, z, -0.11) for z in (0.68, 0.0, -0.68)]
done(s, "board")
s = Part(0.3); pillow(s, 3.0, 0.80, 0.22, edge=lambda v: (-1 + 0.10 * (1 - abs(v)), 1 - 0.24 * abs(v)), nx=50, seed=2.6); nail(s, -1.16, 0, -0.12); done(s, "arrow")
s = Part(0.25)
for q in (0, pi): s.tube([Vector((0.030 * cos(q + i * 0.55), 0.030 * sin(q + i * 0.55), -i / 44)) for i in range(45)], 0.032, lambda t, a: mix(hexc("F0D9A8"), hexc("B08E55"), 0.5 - 0.5 * a), seg=7)
done(s, "rope")
# con trai: hai mảnh vỏ khớp mép lượn sóng, bản lề ở phía sau
RIBS = 5
def shell(up):
    s = Part(0.55); nr, nt = 20, 66; T = 1.92
    def pt(r, th, inn):
        k = 1 + 0.07 * cos(th * RIBS * 1.0); R = 1.0 * k * (1 - 0.10 * abs(th / T) ** 3); x, y = r * R * sin(th) * 1.08, 0.72 - r * R * cos(th) * 1.12 - 0.72 * (1 - r) * 0.0; bowl = (0.58 if up else 0.50) * (max(0.0, 1 - (1.72 * r - 0.72) ** 2 if r > 0.42 else 1 - ((0.42 - r) / 0.42) ** 2)) ** 0.62; rib = 0.055 * cos(th * RIBS * 2.0 + pi) * sst(0.15, 0.8, r); wave = 0.085 * cos(th * RIBS * 2.0) * sst(0.55, 1.0, r) * (1 - abs(th / T) ** 4)
        z = (bowl + rib * (1 - sst(0.85, 1, r)) - (0.075 if inn else 0)) * (1 if up else -1); return Vector((x * (0.965 if inn else 1), y + (0.03 if inn else 0), z + wave))
    for inn in (False, True):
        o = len(s.V); s.shine = 0.9 if inn else 0.55
        for i in range(nr + 1):
            for j in range(nt + 1):
                r = (i / nr) ** 0.85; th = -T + 2 * T * j / nt; p = pt(r, th, inn); st = 0.5 + 0.5 * sin(r * 30 + 0.6 * sin(th * 7)); c = mix(mix(hexc("EFE6DC"), hexc("FBF8F0"), r), hexc("D9C2C6"), 0.55 * (1 - r) ** 1.5) if inn else mix(mix(hexc("8A7A62"), hexc("CDBFA2"), sst(0.10, 0.9, r)), hexc("F1E8D4"), 0.60 * sst(0.5, 0.95, st) * sst(0.1, 0.4, r)); c = mix(c, hexc("6E7A4C"), 0.55 * sst(0.52, 0.72, noise(p * 3.1)) * (0 if inn else 1)); c = mix(c, hexc("5D4B3A"), 0.45 * (0.5 - 0.5 * cos(th * RIBS * 2 + pi)) * (0 if inn else 1)); s._add(p, c, None)
        for i in range(nr):
            for j in range(nt): a = o + i * (nt + 1) + j; q = (a, a + 1, a + nt + 2, a + nt + 1); s.F.append(q if inn != up else q[::-1])
    n = (nr + 1) * (nt + 1); e = nr * (nt + 1)
    for j in range(nt): a, b = e + j, e + j + n; s.F.append((a, a + 1, b + 1, b))
    if not up:  # viền áo mềm óng xanh tím như trai tai tượng thật
        s.shine = 0.85; m0 = lambda t, a: mix(mix(hexc("1F86B0"), hexc("4A33A8"), 0.5 + 0.5 * sin(t * 47)), hexc("63E6D2"), 0.8 * sst(0.45, 0.9, 0.5 + 0.5 * sin(t * 151) * cos(a * 5)))
        for rr, up_, th_ in ((0.93, 0.07, 0.085), (0.80, 0.04, 0.095), (0.66, -0.02, 0.085)): L = [pt(rr, -T * 0.97 + 2 * T * 0.97 * j / 90, True) + Vector((0, -0.02, up_ + 0.022 * sin(j * 0.9 + rr * 9))) for j in range(91)]; s.tube(L, lambda t, th_=th_: th_ * min(1, 6 * min(t, 1 - t) + 0.3) * (1 + 0.14 * sin(t * 71)), m0, seg=9)
        s.shine = 0.8; s.blob((0, 0.46, 0.0), (0.66, 0.30, 0.30), lambda d, p: mix(mix(hexc("2A5F94"), hexc("4A33A8"), noise(d * 3)), hexc("63D6CE"), 0.7 * sst(0.55, 0.75, noise(d * 9))), rings=12, seg=26, warp=lambda d, p: p * (0.92 + 0.20 * noise(d * 5)))
        s.blob((0, 0.02, -0.26), (0.70, 0.62, 0.13), lambda d, p: mix(hexc("B98A86"), hexc("E7C9BC"), 0.5 + 0.5 * d.z), rings=10, seg=24)
    return s
done(shell(False), "clamL"); done(shell(True), "clamU")
s = Part(0.97); s.blob((0, 0, 0), 1, lambda d, p: mix(mix(hexc("FFF9F2"), hexc("F3D6EA"), sst(-0.2, 0.9, d.x)), hexc("BFE3F2"), 0.6 * sst(0.1, 1, -d.z)), rings=14, seg=22); done(s, "pearl")
# xô gỗ đầy viên thức ăn
s = Part(0.35); N = 14
def stave(t, a): k = int((a / (2 * pi) * N)) ; e = abs((a / (2 * pi) * N) % 1 - 0.5) * 2; return mix(mix(W0, W1, 0.25 + 0.45 * (0.5 + 0.5 * sin(k * 5.1)) + 0.25 * sin(t * 40 + k)), W2, 0.75 * sst(0.80, 1, e))
s.lathe([(0.0, -0.62), (0.50, -0.62), (0.56, -0.58), (0.62, -0.30), (0.68, 0.0), (0.74, 0.30), (0.79, 0.54), (0.80, 0.58), (0.76, 0.60), (0.70, 0.58), (0.67, 0.40), (0.64, 0.20)], stave, seg=84, wob=lambda a, t: 1 - 0.022 * sst(0.80, 1, abs((a / (2 * pi) * N) % 1 - 0.5) * 2))
for z, r in ((-0.38, 0.625), (0.34, 0.765)):
    s.shine = 0.85; s.lathe([(r, z - 0.065), (r + 0.028, z - 0.05), (r + 0.034, z), (r + 0.036, z + 0.05), (r + 0.016, z + 0.065)], lambda t, a: mix(hexc("C9D2D8"), hexc("6D7883"), t), seg=48)
s.shine = 0.15; s.blob((0, 0, 0.36), (0.68, 0.68, 0.20), hexc("5B2E17"), rings=8, seg=24)
for i in range(46):
    a = i * 2.39996; r = 0.62 * math.sqrt((i + 0.5) / 46); z = 0.46 + 0.20 * (1 - (r / 0.66) ** 2) + random.uniform(-0.02, 0.03); q = random.uniform(0, 1); s.shine = 0.25; s.blob((r * cos(a), r * sin(a), z), random.uniform(0.10, 0.135), lambda d, p, q=q: mix(mix(hexc("A5632F"), hexc("7B3F1B"), q), hexc("D89352"), 0.5 * sst(0.2, 1, d.z) + 0.25 * noise(d * 7)), rings=7, seg=10, warp=lambda d, p, q=q: p * (0.92 + 0.16 * noise(d * 4 + Vector((q * 9, 0, 0)))))
s.shine = 0.3; s.tube([Vector((0.80 * cos(t), 0.10 + 0.10 * sin(t), 0.44 + 0.62 * sin(t))) for t in [pi * i / 26 for i in range(27)]], 0.035, lambda t, a: mix(hexc("F0D9A8"), hexc("B08E55"), 0.5 + 0.5 * sin(t * 110)), seg=8)
for x in (-0.80, 0.80): s.shine = 0.85; s.blob((x, 0.08, 0.44), 0.075, hexc("8D99A5"), rings=7, seg=10)
done(s, "bucket")
# lọ thủy tinh: thân kính vẽ mờ riêng, nắp bần và dây riêng
s = Part(0.95); s.lathe([(0.0, -0.70), (0.44, -0.70), (0.56, -0.64), (0.60, -0.50), (0.60, 0.22), (0.56, 0.38), (0.44, 0.48), (0.42, 0.54), (0.46, 0.60), (0.46, 0.64), (0.42, 0.66)], lambda t, a: mix(hexc("DDF6FA"), hexc("A9DCE8"), 0.5 + 0.5 * cos(a * 2)), seg=44); done(s, "jar")
s = Part(0.2); s.lathe([(0.0, 0.55), (0.39, 0.55), (0.41, 0.62), (0.44, 0.86), (0.42, 0.91), (0.36, 0.93), (0.0, 0.94)], lambda t, a: mix(hexc("D9A56C"), hexc("9C6A38"), 0.35 + 0.65 * sst(0.55, 0.8, noise(Vector((cos(a) * 6, sin(a) * 6, t * 22))))), seg=36)
s.shine = 0.25; [s.tube([Vector((0.475 * cos(a), 0.475 * sin(a), z + 0.012 * sin(3 * a))) for a in [2 * pi * i / 40 for i in range(41)]], 0.022, lambda t, a: mix(hexc("F4DEB0"), hexc("B08E55"), 0.5 + 0.5 * sin(t * 150)), seg=6, caps=False) for z in (0.50, 0.535, 0.57)]
s.lathe([(0.0, -0.66), (0.42, -0.66), (0.54, -0.60), (0.55, -0.55), (0.30, -0.52), (0.0, -0.50)], lambda t, a: mix(hexc("F3D9A0"), hexc("D9B46E"), noise(Vector((cos(a) * 9, sin(a) * 9, t * 9)))), seg=30); done(s, "jarlid")
# la bàn đồng quay mặt về người xem
T_ = lambda p: Vector((p.x, -p.z, p.y))
s = Part(0.92); q = Part(0.92); brass = lambda t, a: mix(BR0, BR1, 0.5 + 0.5 * sin(a * 2 + 0.7) * 0.7 + 0.2 * (t - 0.5))
q.lathe([(0.55, -0.18), (0.92, -0.16), (1.0, -0.06), (1.0, 0.08), (0.95, 0.17), (0.86, 0.19), (0.82, 0.13), (0.81, 0.04)], brass, seg=72); q.shine = 0.25
def dial(t, a): r = 0.81 * (1 - t); k = abs((a * 12 / pi) % 1 - 0.5) * 2; c = mix(hexc("FFF6DE"), hexc("F1DDB0"), r); return mix(c, hexc("9A6B2F"), 0.8 * (sst(0.80, 0.92, k) if 0.66 < r < 0.76 else 0))
q.lathe([(0.81 * (1 - i / 22), 0.03) for i in range(23)], dial, seg=144); q.shine = 0.95
for i, c in enumerate(("FFB23E", "4FBF5B", "3E8FD8", "7B4BD6")): a = pi / 2 + math.radians(105 - 70 * i); q.blob((0.50 * cos(a), 0.50 * sin(a), 0.05), (0.145, 0.145, 0.10), lambda d, p, c=c: mix(hexc(c), hexc("FFFFFF"), 0.35 * sst(0.3, 1, d.y)), rings=9, seg=16)
q.shine = 0.92; q.lathe([(0.10, -0.05), (0.13, 0.0), (0.10, 0.06)], brass, seg=20, c=(0, 1.10, 0)); q.tube([Vector((0.15 * cos(a), 1.16 + 0.15 * sin(a), 0)) for a in [2 * pi * i / 24 for i in range(25)]], 0.035, brass, seg=8, caps=False); s.join(q, T_); done(s, "compass")
s = Part(0.9); q = Part(0.9); red, wh = hexc("E8523A"), hexc("F4F6F8")
o = len(q.V)
for p, c in (((0, 0.70, 0.02), red), ((0.10, 0, 0.0), red), ((-0.10, 0, 0.0), red), ((0, 0, 0.09), red), ((0, -0.46, 0.02), wh), ((0.10, 0, 0.0), wh), ((-0.10, 0, 0.0), wh), ((0, 0, 0.09), wh)): q._add(p, c, None)
q.F += [(o, o + 3, o + 1), (o, o + 2, o + 3), (o + 4, o + 5, o + 7), (o + 4, o + 7, o + 6)]; q.blob((0, 0, 0.08), (0.085, 0.085, 0.05), BR0, rings=8, seg=14); s.join(q, T_); done(s, "needle")
# ốc xà cừ
s = Part(0.7); n = 150; pts, rad = [], []
for i in range(n): t = i / (n - 1); g = math.exp(-3.0 * (1 - t)); a = 2 * pi * 3.35 * t; pts.append(Vector((0.44 * g * cos(a) - 1.02 * (1 - g) + 0.45, 0.44 * g * sin(a), 0.0)) if False else Vector((-1.05 * (1 - g) + 0.42, 0.46 * g * sin(a), 0.46 * g * cos(a)))); rad.append(0.50 * g + 0.012)
s.tube(pts, lambda t: rad[min(n - 1, int(t * (n - 1) + 0.5))] * (1 + 0.10 * sst(0.94, 1, t)), lambda t, a: mix(mix(hexc("FFE9CF"), hexc("F2A26B"), 0.5 + 0.5 * sin(t * 95)), hexc("FFF8EE"), 0.35 * sst(0.2, 1, a)), seg=26, up=X)
for i in range(9): t = 0.62 + 0.38 * i / 9; k = int(t * (n - 1)); d = Vector((0.25, pts[k].y, pts[k].z)).normalized(); c = pts[k] + d * rad[k] * 0.95; s.blob(c, 0.085 * rad[k] / 0.5 + 0.02, hexc("FFF4E4"), rings=6, seg=9)
e = pts[-1]; d = (pts[-1] - pts[-3]).normalized(); q = d.to_track_quat("Z", "X").to_matrix(); lip = Part(0.9); lip.lathe([(0.50, -0.05), (0.60, 0.03), (0.66, 0.10), (0.62, 0.13), (0.50, 0.06), (0.34, -0.10), (0.0, -0.22)], lambda t, a: mix(hexc("FFE3D2"), hexc("F27E8E"), sst(0.25, 0.8, t)), seg=36, wob=lambda a, t: 1 + 0.06 * sin(a * 3)); s.join(lip, lambda p: q @ p + e); done(s, "conch")
# trái tim, dấu nhân, huy hiệu
s = Part(0.8); H = lambda t: (0.0625 * 16 * sin(t) ** 3, 0.0625 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) + 0.10)
for sg in (-1, 1):
    o = len(s.V); m, k = 12, 48
    for i in range(m + 1):
        for j in range(k): r = i / m; x, z = H(2 * pi * j / k); s._add((x * r, sg * 0.42 * math.sqrt(max(0, 1 - r ** 2.4)), z * r), mix(hexc("FF6B5E"), hexc("D93B45"), 0.5 - 0.5 * z * r), None)
    for i in range(m):
        for j in range(k): a, b = o + i * k + j, o + i * k + (j + 1) % k; q = (a, b, b + k, a + k); s.F.append(q if sg > 0 else q[::-1])
done(s, "heart")
s = Part(0.5); [s.tube([Vector((sg * u, -0.02 * sg, u)) for u in (-0.72, -0.66, 0, 0.66, 0.72)], lambda t: 0.10 + 0.10 * sst(0, 0.12, min(t, 1 - t)), lambda t, a: mix(hexc("FF8A6B"), hexc("C9402E"), 0.5 - 0.5 * a), seg=12) for sg in (1, -1)]; done(s, "cross")
s = Part(0.75); q = Part(0.75); q.lathe([(0.0, -0.10), (0.92, -0.10), (1.0, 0.0), (0.97, 0.12), (0.84, 0.20), (0.80, 0.17), (0.4, 0.17), (0.0, 0.17)], lambda t, a: mix(hexc("F2684C"), hexc("C23B27"), sst(0.2, 0.55, t) * 0.6), seg=40); s.join(q, T_); done(s, "badge")
# ống nước đo độ no: kính, hai nắp đồng, cột nước dài 1 (kéo theo trục X)
XX = lambda p: Vector((p.z, p.x, p.y)); q = Part(0.95); q.lathe([(0.11, z) for z in (0.0, 0.25, 0.5, 0.75, 1.0)], hexc("D8F2F8"), seg=22); s = Part(0.95); s.join(q, XX); done(s, "vial")
q = Part(0.92); q.lathe([(0.0, -0.05), (0.10, -0.05), (0.13, -0.03), (0.14, 0.02), (0.135, 0.07), (0.115, 0.09)], brass, seg=26); s = Part(0.92); s.join(q, XX); done(s, "cap")
q = Part(0.8); q.lathe([(0.0, 0.0), (0.05, 0.0), (0.092, 0.0), (0.092, 0.5), (0.092, 1.0), (0.05, 1.0), (0.0, 1.0)], hexc("FFFFFF"), seg=22); s = Part(0.8); s.join(q, XX); done(s, "fluid")
q = Part(0.92); q.tube([Vector((0.125 * cos(a), 0.125 * sin(a), 0)) for a in [2 * pi * i / 28 for i in range(29)]], 0.014, brass, seg=7, caps=False); s = Part(0.92); s.join(q, XX); done(s, "ring")
P.save("ui"); save_blend("ui.blend")
if len(A) > 1:
    for i, o in enumerate(OBS): o.location.x = i * 3.2
    sheet_png(A[1], OBS, view=(0.35, -5, 1.1), size=260)

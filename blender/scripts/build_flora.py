"""Rong bẹ, cỏ biển, tảo, đá, hải quỳ kiểu thật -> blender/flora.blend và web/data/flora.{bin,json,png}, flora_n.png
Chạy: Blender --background --factory-startup --python blender/scripts/build_flora.py -- web/data
Cây nào cũng có hai morph c, s: độ dời = c*cos(pha) + s*sin(pha), nhờ vậy sóng chạy dọc thân từ gốc lên ngọn.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantkit import *
out = os.path.abspath(sys.argv[-1]); 

# ------------------------------------------------------------------ ảnh lá. Mỗi ô: x ngang lá, y từ gốc lên ngọn
RGB = np.ones((SIZE, SIZE, 3), np.float32); A = np.ones((SIZE, SIZE), np.float32); H = np.zeros((SIZE, SIZE), np.float32); G = np.full((SIZE, SIZE), .3, np.float32);
def cell(name, x, y, w, h, fn):
    p = 4; sy, sx = np.mgrid[-p:h + p, -p:w + p].astype(np.float32); a, s = np.clip((sx + .5) / w, 0, 1), np.clip((sy + .5) / h, 0, 1); c, g, hh = fn(a, s); t = np.s_[y - p:y + h + p, x - p:x + w + p]; RGB[t], G[t], H[t] = np.clip(c, 0, 1), g, hh; CELL[name] = (x, y, w, h)
def kelp(a, s):  # lá rong bẹ: nhăn dọc, vàng ô liu, đốm già
    m = np.abs(a - .5) * 2; n = fbm(a * 5, s * 16, 4, 1); wr = fbm(a * 9 + 2 * fbm(a * 3, s * 8, 2, 5), s * 5, 3, 2); c = grad(s + .25 * (n - .5), [(0, "#6b5a1a"), (.35, "#8a7624"), (.75, "#a28a2c"), (1, "#8d6a24")]) * (1 + .55 * (wr - .5) + .25 * (n - .5))[..., None]; d, _, r = cells(a * 6, s * 26, 7, .9); c = mix(c, hexc("#4e3a14"), (1 - sstep(.08, .26, d)) * (r > .72) * .6); c = mix(c, hexc("#d8c98c"), (1 - sstep(.05, .16, d)) * (r < .10) * .7); return mix(c, hexc("#c2a848"), sstep(.86, 1, m) * .35), .42 + .2 * wr, .9 * wr * (1 - .5 * m)
def grass(a, s): v = .5 + .5 * np.cos(a * TAU * 7); n = fbm(a * 3, s * 30, 4, 11); c = grad(s + .2 * (n - .5), [(0, "#8b8a52"), (.12, "#5c7a2c"), (.6, "#6f9434"), (.86, "#8a9440"), (1, "#7a6136")]) * (.88 + .20 * v + .30 * (n - .5))[..., None]; d, _, r = cells(a * 3, s * 40, 13, .9); c = mix(c, hexc("#b9ab7c"), (1 - sstep(.10, .24, d)) * (r > .78) * sstep(.45, .9, s) * .7); return c, .38 + .1 * v, .35 * v
def leaf(a, s):  # tảo bẹ lá rộng: giữa phồng rộp, mép mỏng
    m = np.abs(a - .5) * 2; n = fbm(a * 4, s * 9, 4, 21); d, d2, r = cells(a * 5, s * 17, 23, .8); puck = (1 - sstep(0, .55, d)) * (1 - sstep(.45, .75, m)); c = grad(m + .2 * (n - .5), [(0, "#4b3d14"), (.45, "#6f5c1f"), (.85, "#8d7a30"), (1, "#a08c3e")]) * (1 + .30 * (n - .5) + .22 * puck)[..., None]; return c, .5 + .15 * puck, 1.2 * puck + .5 * n
def lettuce(a, s): n = fbm(a * 6, s * 6, 5, 31); v = 1 - np.abs(2 * fbm(a * 9, s * 9, 4, 33) - 1); c = grad(n, [(.25, "#4d7d1f"), (.5, "#74a52e"), (.75, "#a3c94c")]) * (.85 + .3 * v)[..., None]; return c, .5 + 0 * a, .8 * v
def red(a, s): m = np.abs(a - .5) * 2; n = fbm(a * 4, s * 14, 4, 41); rib = bell(m, 0, .16); c = grad(s + .25 * (n - .5), [(0, "#4b1522"), (.4, "#7d2437"), (.8, "#a94257"), (1, "#c9707c")]) * (1 + .3 * (n - .5) - .18 * rib)[..., None]; return c, .4 + 0 * a, .5 * rib
def stem(a, s): n = fbm(a * 4, s * 20, 4, 51); c = grad(n, [(.2, "#5a4718"), (.6, "#7c6524"), (.9, "#9a8234")]); return c, .4 + 0 * a, .4 * n
def flesh(a, s): n = fbm(a * 8, s * 8, 4, 61); return (np.ones(a.shape + (3,), np.float32) * (.90 + .2 * (n - .5))[..., None]), .45 + 0 * a, .25 * n
cell("kelp", 6, 6, 170, 1000, kelp); cell("grass", 190, 6, 60, 1000, grass); cell("leaf", 264, 6, 240, 780, leaf); cell("red", 518, 6, 90, 780, red); cell("stem", 622, 6, 50, 780, stem); cell("lettuce", 686, 6, 330, 330, lettuce); cell("flesh", 686, 350, 200, 200, flesh)
gy, gx = np.gradient(H * 1.6); l = np.sqrt(gx * gx + gy * gy + 1); os.makedirs(out, exist_ok=True); MAT = material("Flora", image("flora_color", np.dstack([RGB, A]), f"{out}/flora.png"), image("flora_data", np.dstack([-gx / l * .5 + .5, -gy / l * .5 + .5, G, A]), f"{out}/flora_n.png", True))
setup(out, MAT)
# --- rong bẹ khổng lồ: thân dài, mỗi mắt có một phao khí và một lá dài
def giant(seed, Ht, stalks, lite=False):
    r = np.random.default_rng(seed); p = Plant()
    for k in range(stalks):
        a0 = r.random() * TAU; H_ = Ht * (1 - .22 * k * r.random()); lean = np.array([math.cos(a0), math.sin(a0), 0]) * (.10 + .22 * k); ph0 = r.random() * 1.5; n = 14; z = np.linspace(-.05, H_, n); q = z / H_; sp = lambda q: lean * np.power(np.maximum(q, 0), 1.3) * (1 + .5 * k) + np.array([.10 * math.sin(q * 7 + ph0), .08 * math.sin(q * 5 + ph0 * 2), 0]); P = np.array([sp(t) + UP * h for t, h in zip(q, z)]); sway = lambda h: (.085 * Ht * (max(h, 0) / Ht) ** 1.5, ph0 * .3 + .62 * h, 1, .35, 0)
        p.tube(P, np.interp(q, [0, .05, 1], [.032, .019, .009]), "stem", lambda t, e: sway(t * H_), 3 if lite else 5); h = .35 + .3 * r.random(); i = 0
        while h < H_ - .1:
            t = h / H_; ang = i * 2.4 + r.normal() * .4; d = unit([math.cos(ang), .8 * math.sin(ang), .55 + .5 * t]); L = (.80 + .60 * r.random()) * (1 - .35 * max(0, t - .8) / .2); c0 = sp(t) + UP * h; m = 4 if lite else 7; s = np.linspace(0, 1, m); B = c0 + d * (.05 + s[:, None] * L * .80) + UP * (.30 * L * s ** 2)[:, None] + np.cross(d, UP) * (.10 * L * np.sin(s * 5 + i))[:, None]; D = unit(np.cross(d, UP) * .8 + UP * .45 * r.choice([-1, 1])); base = sway(h); fl = r.random() * 6
            p.ribbon(B, np.repeat(D[None], m, 0), (.074 * L ** .5 * np.interp(s, [0, .10, .3, .65, .9, 1], [.14, .62, 1, .94, .55, .06])) * (1.1 if lite else 1), "kelp", lambda t, e, b=base, fl=fl, L=L: (b[0] + .055 * L * t ** 1.4, b[1] + 1.9 * t + .15 * math.sin(fl) * t, 1, .5, .45 * t), 2 if lite else 3, .22, .30, .80 + .30 * r.random(), r); bl = np.array([c0 + d * x for x in (.0, .022, .056, .084)])
            if not lite: p.tube(bl, [.005, .022, .019, .005], "stem", lambda t, e, b=base: b, 5, tone=1.35)
            h += (.125 + .10 * r.random()) * (1 + .3 * (t < .15)); i += 1
    return p
for i, (h, k) in enumerate(((7.4, 2), (6.2, 2), (8.4, 1), (5.0, 2))): ship(f"kelp{i}", *giant(10 + i, h, k).data()); ship(f"far{i}", *giant(10 + i, h, k, True).data())
# --- cỏ biển: khóm lá dải mảnh
def meadow(seed, n, h0, h1):
    r = np.random.default_rng(seed); p = Plant()
    for k in range(n): a = r.random() * TAU; q = .24 * math.sqrt(r.random()); o = np.array([q * math.cos(a), q * math.sin(a), -.03]); L = h0 + (h1 - h0) * r.random(); b = r.random() * TAU; d = np.array([math.cos(b), math.sin(b), 0]); m = 7; s = np.linspace(0, 1, m); cv = .10 + .45 * r.random() ** 2; P = o + UP * (L * s * (1 - .25 * cv * s))[:, None] + d * (L * cv * s ** 2.2)[:, None]; D = unit(np.cross(d, UP) + .4 * d * r.normal()); ph = 1.3 * o[0] + .5 * r.random(); p.ribbon(P, np.repeat(D[None], m, 0), (.017 + .008 * r.random()) * np.interp(s, [0, .1, .8, 1], [.7, 1, .9, .25]), "grass", lambda t, e, ph=ph, L=L: (.14 * L * t ** 1.6, ph + 1.7 * t, 1, .4, -.12 * t), 3, .5, 0, .75 + .5 * r.random())
    return p
for i, (n, a, b) in enumerate(((22, .45, .95), (18, .35, .75), (26, .6, 1.25), (14, .3, .6))): ship(f"grass{i}", *meadow(30 + i, n, a, b).data())
# --- tảo bẹ lá rộng
def broad(seed, n, L0):
    r = np.random.default_rng(seed); p = Plant()
    for k in range(n): a = TAU * k / n + r.normal() * .3; d = np.array([math.cos(a), math.sin(a), 0]); L = L0 * (.65 + .5 * r.random()); m = 15; s = np.linspace(0, 1, m) ** .92; open_ = .35 + .45 * r.random(); P = d * (.02 + L * open_ * (s ** 1.6 * .75 + .10 * np.sin(s * 4 + k)))[:, None] + UP * (L * (s - .30 * s ** 2.6))[:, None] - UP * .03; D = unit(np.cross(d, UP) + .16 * d * r.normal() + UP * .12 * r.normal()); ph = r.random(); p.ribbon(P, np.repeat(D[None], m, 0), .125 * L0 * (.8 + .4 * r.random()) * np.interp(s, [0, .10, .2, .35, .55, .75, .88, .95, 1], [.08, .13, .55, .90, 1, .88, .62, .38, .06]), "leaf", lambda t, e, ph=ph, L=L: (.13 * L * t ** 1.7, ph + 2.2 * t + .3 * e, 1, .5, .25 * t), 7, .26, .15, .78 + .45 * r.random(), r)
    return p
for i, (n, L) in enumerate(((7, 1.05), (6, 1.35), (8, .8))): ship(f"leaf{i}", *broad(50 + i, n, L).data())
# --- tảo đỏ: nhánh mảnh như lông chim, mỗi nhánh lại mọc nhánh con
def feather(seed, n, L0):
    r = np.random.default_rng(seed); p = Plant()
    for k in range(n):
        a = r.random() * TAU; tilt = .10 + .62 * r.random(); d = unit([math.cos(a) * tilt, math.sin(a) * tilt, 1]); L = L0 * (.6 + .5 * r.random()); D = unit(np.cross(d, [math.sin(a), -math.cos(a) * .3, .2])); ph = r.random() * .8; s = np.linspace(0, 1, 6); bend = np.cross(D, d); arc = .10 + .30 * r.random(); at = lambda t: d * (L * t) + bend * (arc * L * t * t) + D * (.05 * L * math.sin(t * 5 + ph * 8)) - UP * .02; W = lambda t, ph=ph, L=L: (.11 * L * t ** 1.5, ph + 1.6 * t); tn = .65 + .6 * r.random()
        p.ribbon(np.array([at(t) for t in s]), np.repeat(D[None], 6, 0), .0085 * np.interp(s, [0, 1], [1, .35]), "red", lambda t, e, W=W: (*W(t), 1, .5, 0), 2, 0, 0, tn); nb = 24
        for j in range(2, nb):
            t = j / nb; sg = -1 if j % 2 else 1; l = L * .27 * math.sin(math.pi * min(1, .14 + t * .84)) ** .7 * (.75 + .5 * r.random()); e = unit(D * sg + d * (.62 + .3 * r.random()) + bend * .5 * r.normal()); c = at(t); tip = c + e * l + d * .30 * l; mid = c + e * l * .52 + d * .06 * l; nrm = unit(np.cross(e, d) + 1e-3); w2 = unit(np.cross(nrm, e)); V = [c - w2 * .003, c + w2 * .003, mid + w2 * .0075, mid - w2 * .0075, tip]; w = [W(t)] * 2 + [(W(t)[0] + .03 * l, W(t)[1] + .5)] * 2 + [(W(t)[0] + .09 * l, W(t)[1] + 1.1)]; F = [(0, 1, 2, 3), (3, 2, 4)]; U = [uv("red", x, y) for x, y in ((.2, .4), (.8, .4), (.9, .7), (.1, .7), (.5, 1))]
            for q, side in ((.38, 1), (.62, -1), (.80, 1)): b = c + (tip - c) * q; f = b + unit(e + w2 * side * .9) * l * .30 * (1.15 - q); o = len(V); V += [b - e * .0035, b + e * .0035, f]; w += [w[2], w[2], w[4]]; F.append((o, o + 1, o + 2)); U += [uv("red", x, y) for x, y in ((.3, .6), (.7, .6), (.5, 1))]
            p.add(V, F, U, [(*q, 1, .5, 0) for q in w], np.ones((len(V), 3)) * tn * (.85 + .4 * r.random()))
    return p
for i, (n, L) in enumerate(((8, .62), (6, .85), (10, .46))): ship(f"red{i}", *feather(70 + i, n, L).data())
# --- rau diếp biển: phiến mỏng nhàu
def ulva(seed, n, R):
    r = np.random.default_rng(seed); p = Plant()
    for k in range(n):
        a = TAU * k / n + r.normal() * .4; m = 7; tl = .35 + .5 * r.random(); d = np.array([math.cos(a), math.sin(a), 0]); sd = np.cross(UP, d); V, U, W = [], [], []; f = r.random() * 9; ph = r.random()
        for j in range(m):
            for i in range(m): e, t = i / (m - 1) * 2 - 1, j / (m - 1); rr = R * t * (1 - .18 * e * e) * (1 + .10 * math.sin(e * 9 + f)); x = d * rr * tl * (1 - .4 * abs(e)) + sd * e * R * .62 * math.sin(min(1, t * 1.25) * math.pi / 2) + UP * rr * (1 - .35 * tl) + (d * math.sin(e * 7 + f + t * 3) + UP * .5 * math.cos(e * 6 + f)) * .085 * R * t; V.append(x - UP * .02); U.append(uv("lettuce", (e + 1) / 2, t)); W.append((.10 * R * t ** 1.5, ph + 1.4 * t + .5 * e, 1, .5, .2))
        p.add(V, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)], U, W, np.ones((m * m, 3)) * (.75 + .5 * r.random()))
    return p
for i, (n, R) in enumerate(((7, .42), (9, .30))): ship(f"ulva{i}", *ulva(90 + i, n, R).data())
# --- hải quỳ lớn: chân cột, hàng trăm xúc tu mềm
def anemone():
    r = np.random.default_rng(5); p = Plant(); still = lambda t, e: (0, 0, 0, 0, 0); s = np.linspace(0, 1, 9); foot = lambda t, a: (hexc("#5b2f3f") * (1 - t) + hexc("#8a5a5c") * t) * (1 + .16 * math.sin(a * 13) + .10 * math.sin(a * 29 + 9 * t)); p.tube(np.array([[0, 0, -.16 + .36 * q] for q in s]), .27 + .05 * np.cos(5 * s) + .10 * s ** 2 - .08 * s ** 6, "flesh", still, 28, foot); n = 150; t = np.array([0, .22, .44, .64, .80, .90, .96, 1.0]); prof = np.array([1.0, .95, .88, .80, .76, .92, .78, .16])
    for i in range(n):
        q = math.sqrt((i + .5) / n); a = i * 2.399963 + r.normal() * .12; d = np.array([math.cos(a), math.sin(a), 0]); b = d * .41 * q + UP * (.20 - .06 * q); L = .36 + .24 * r.random(); lean = .10 + 1.15 * q + r.normal() * .16; curl = r.normal() * .9; P = b + (d * math.sin(lean) + UP * math.cos(lean))[None] * (L * t)[:, None] + UP * (.20 * L * q * t ** 2)[:, None] + np.cross(d, UP) * (curl * .16 * L * np.sin(t * 3.4))[:, None] + d * (.05 * L * np.sin(t * 6 + i))[:, None]; hue = r.random(); lo, hi = hexc("#6a5636"), hexc("#a98f63") * (.80 + .35 * hue); tip = mix(hexc("#b79ac9"), hexc("#d8c9a0"), sstep(.45, .75, hue)); ph = 1.3 * b[0] + r.random() * .9
        C = lambda q_, a_, lo=lo, hi=hi, tip=tip: mix(mix(lo, hi, min(1, q_ * 1.4)), tip, float(sstep(.62, .95, q_)) * .85); p.tube(P, .0205 * prof, "flesh", lambda q_, e, ph=ph, d=d, L=L: (.24 * L * q_ ** 1.5, ph + 1.2 * q_, 1, .5, .25 * d[0]), 6, C)
    return p
ship("anemone", *anemone().data(), .9)
for i in range(8): ship(f"stone{i}", *rock(100 + i, 4, .72 + .25 * math.sin(i * 2.1)), .25)
for i in range(4): ship(f"crag{i}", *rock(130 + i, 5, 1.0 + .35 * (i % 2), 1.3), .25)
finish("flora")

"""Bốn sinh vật thêm sau: mực lá, tôm, cua, sao biển. Dùng với creature.py như creatures.py. Đơn vị: thân dài khoảng 2.
Tên lưới là squid, prawn, crab, seastar: 'shrimp' và 'starfish' đã là tên của thức ăn cũ và đồ trang trí."""
import math
import numpy as np
from paintkit import *
from creature import Patch, TAU, ang, chain, flip, solo, sweep, table, tri, unit
from creatures import EAT, STD, STDL, both, key, tint, tri3
sin, cos, pi = math.sin, math.cos, math.pi
lift = lambda d: np.array([d[1], -d[0], 0.0]) / max(1e-9, math.hypot(d[0], d[1]))  # trục quay để một nhánh chỉ theo hướng d ngẩng lên


# ================================================================ mực lá
def squid():
    man = sweep([(.135, 0), (.128, 0), (.115, 0), (.02, .004), (-.18, .008), (-.42, .008), (-.66, .006), (-.85, .004), (-.97, .002), (-1.02, 0), (-1.03, 0)], [.095, .150, .168, .186, .205, .200, .165, .108, .055, .020, .003], [.100, .158, .178, .196, .214, .208, .170, .110, .055, .020, .003])
    head = sweep([(.445, -.004), (.440, -.004), (.40, -.002), (.33, 0), (.25, 0), (.17, 0), (.08, 0)], [.010, .070, .092, .110, .118, .112, .100], [.010, .078, .104, .128, .134, .120, .100])
    def headf(u, v): P = head(u, v); d = np.exp(-((P[..., 0] - .262) ** 2 + (np.abs(P[..., 1]) - .13) ** 2 + (P[..., 2] - .006) ** 2) / .070 ** 2); return P + np.stack([0 * d, .030 * d * np.sign(P[..., 1]), .006 * d], -1)
    def skin(q, k=1.0):
        """Da ngọc trai có ánh xanh, rắc đầy hạt sắc tố nâu đỏ; lưng sẫm hơn bụng."""
        n = tri(q, lambda x, y: fbm(x, y, 4, 4), 4.2); f = tri(q, lambda x, y: fbm(x, y, 3, 7), 21); up = sstep(-.10, .15, q.Z); base = mix(hexc("#efe3dc"), hexc("#d9a48c"), np.clip(up * .75 + .5 * (n - .5), 0, 1)); base = mix(base, mix(hexc("#8fd6cf"), hexc("#c5a6e6"), sstep(.4, .6, f)), sstep(.55, .78, n) * .42)
        for s, a, b, c in ((36, "#8c2f22", .34, 3), (62, "#b0583c", .30, 11)): d, _, r = tri3(q, s, c); rad = (.10 + .16 * r) * (.55 + .6 * up); base = mix(base, hexc(a), (1 - sstep(rad, rad + .16, d)) * (r > .30) * (b + .30 * up) * k)
        return base, n, f, up
    def paint_mantle(q):
        col, n, f, up = skin(q); x = q.X; band = sstep(.60, .86, .5 + .5 * np.sin(x * 25 + 2.2 * n)) * up; col = mix(col, hexc("#8a3a2a"), band * .40); d, _, r = cells(x * 9, q.Y * 5.2, 33, .55); dash = (1 - sstep(.10, .17, np.abs(np.mod(x * 9, 1) - .5))) * (r > .42) * sstep(.05, .13, q.Z); col = mix(col, hexc("#fdf5ec"), dash * .55); lip = sstep(.10, .122, x); col = mix(col, hexc("#c9b3a8"), lip * .5); col = mix(col, hexc("#3a1a17"), sstep(.126, .131, x)); return np.clip(col, 0, 1), np.ones_like(n), .80 - .1 * f, .003 * f
    def paint_head(q):
        col, n, f, up = skin(q); e = np.hypot(q.X - .262, q.Z - .004); col = mix(col, hexc("#7fd0c4"), bell(e, .082, .016) * .75); col = mix(col, hexc("#7a2f25"), sstep(.075, .062, e) * .7); return np.clip(col, 0, 1), np.ones_like(n), .78 + 0 * n, .003 * f + .006 * bell(e, .076, .010)
    FX = [.02, -.28, -.58, -.86]
    def fin(u, v): x = .06 - 1.05 * u; r = table(x, [(.10, .182), (-.18, .212), (-.42, .206), (-.66, .168), (-.85, .108), (-.99, .040)]); w = .315 * np.maximum(np.sin(pi * np.clip(u, 0, 1) ** .86), 0) ** .62; return np.stack([x - .10 * v * sstep(0, .6, u), r - .018 + (w + .018) * v, .004 + .018 * np.sin(u * 17) * v ** 2], -1)
    def paint_fin(q):
        n = fbm(q.X * 9, q.Y * 9, 4, 6); d, _, r = cells(q.X * 26, q.Y * 26, 5, .8); col = mix(hexc("#e9cdbf"), hexc("#bfe3df"), sstep(.45, .7, n) * .6); col = mix(col, hexc("#9a3a28"), (1 - sstep(.16, .30, d)) * (r > .35) * .7); col = mix(col, hexc("#c58270"), (1 - sstep(0, .35, q.v)) * .5); rim = sstep(.93, .985, q.v); col = mix(col, hexc("#f7f1ea"), rim * .8); fib = .5 + .5 * np.sin(q.u * 300); return np.clip(col, 0, 1), np.clip(.93 - .30 * sstep(.1, .8, q.v) + .18 * rim - .05 * fib, 0, 1), .72 + 0 * n, .0015 * fib
    def finw(P, u, v):
        x = P[..., 0]; o = np.array([[np.interp(a, sorted(FX), [1.0 if FX[3 - j] == FX[i] else 0.0 for j in range(4)]) for a in np.ravel(x)] for i in range(4)]); k = sstep(.02, .55, v); w = {f"f{i}_L": o[i] * k for i in range(4)}; t = sstep(-.30, -.60, x); w["body"] = (1 - k) * (1 - t); w["m1"] = (1 - k) * t; return w
    PH = [22.5 + 45 * k for k in range(8)]
    def armc(k):
        a = math.radians(PH[k]); y, z = cos(a), sin(a); L = 1 + .10 * (abs(z) < .5) - .10 * (z > .5); return sweep([(.385, .062 * y, .056 * z), (.50, .080 * y, .072 * z), (.63, .078 * y, .070 * z), (.63 + .16 * L, .060 * y, .052 * z), (.63 + .31 * L, .040 * y, .030 * z - .01), (.63 + .38 * L, .032 * y, .020 * z - .015)], [.040, .038, .031, .021, .010, .002], [.036, .034, .028, .019, .009, .002], up=(0, -z, y))
    def paint_arm(q):
        n = fbm(q.u * 16, q.v * 6, 3, 5, 0); d, _, r = cells(q.u * 22, q.v * 6, 9, .8); col = mix(hexc("#eedcd2"), hexc("#cf9684"), .35 + .5 * n); col = mix(col, hexc("#8c2f22"), (1 - sstep(.18, .32, d)) * (r > .3) * .75); inn = 1 - sstep(.10, .17, np.minimum(np.abs(q.v - .5), 1)); k = np.abs(np.mod(q.u * 26, 1) - .5); cup = bell(k, .22, .10) * inn; col = mix(col, hexc("#fbf1ea"), inn * .7); col = mix(col, hexc("#a9766c"), cup * .6); return np.clip(col, 0, 1), np.ones_like(n), .70 + 0 * n, .004 * cup
    aw = lambda k: chain(["head", f"a{k}_0", f"a{k}_1"], [0, .10, .48], .9)
    ten = sweep([(.39, .030, -.018), (.60, .034, -.020), (.85, .030, -.018), (1.05, .026, -.020), (1.15, .024, -.026), (1.23, .022, -.036), (1.26, .021, -.041)], [.014, .012, .011, .013, .026, .016, .002], [.014, .012, .011, .012, .021, .013, .002])
    def paint_ten(q): n = fbm(q.u * 30, q.v * 5, 3, 8); club = sstep(.76, .84, q.u); col = mix(hexc("#ecd3c8"), hexc("#b8604c"), .25 + .4 * n); col = mix(col, hexc("#fbeee6"), club * .6); return col, np.ones_like(n), .7 + 0 * n, .004 * club * np.sin(q.u * 200) * np.cos(q.v * TAU * 4)
    sip = sweep([(.04, 0, -.120), (.14, 0, -.140), (.24, 0, -.150), (.30, 0, -.146), (.295, 0, -.144)], [.055, .055, .042, .034, .016], [.060, .062, .046, .036, .016]); tp = Patch("Ten_L", ten, (26, 6), (.95, .10), paint_ten, chain(["head", "te0_L", "te1_L"], [0, .12, .55], .8), least=(8, 4), lod=(1, .5, .35)); fp = Patch("Fin_L", fin, (30, 7), (1.15, .30), paint_fin, finw, least=(8, 3))
    parts = [Patch("Mantle", man, (36, 28), (1.25, 1.25), paint_mantle, chain(["body", "m1"], [0, .48], .9), least=(8, 8)), Patch("Head", headf, (18, 26), (.45, .82), paint_head, solo("head"), least=(5, 8)), Patch("Siphon", sip, (8, 10), (.28, .28), lambda q: (lambda c: (mix(c[0], hexc("#f3e4db"), .5), np.ones_like(q.u), .7 + 0 * q.u, .002 * c[2]))(skin(q, .5)), solo("head")), fp, flip(fp), tp, flip(tp)] + [Patch(f"arm{k}", armc(k), (18, 8), (.72, .22), paint_arm, aw(k), share="arm", least=(5, 4), lod=(1, .55, .32)) for k in range(8)]
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; A, c, sp_ = {"Swim": (24, 2, 1), "Turn": (22, 1, 1), "Chase": (13, 2, -1), "Eat": (18, 2, 0), "Happy": (30, 3, 2), "Hungry": (15, 2, 1), "Weak": (8, 1, 2), "Refuse": (20, 2, 1), "Jet": (5, 1, -2)}[nm]; q = w * c
        for i in range(4): both(p, f"f{i}", ({"Jet": 34, "Chase": 14}.get(nm, 0) + A * [.6, 1, 1, .8][i] * sin(q - 1.15 * i), 0, 0))
        br = .5 - .5 * cos(w * (2 if nm == "Chase" else 1))
        for k in range(8):
            a = math.radians(PH[k]); o = np.array([0, -sin(a), cos(a)]) * -1.0  # quay quanh trục này: nhánh xòe ra ngoài khi góc dương
            o = np.array([0, -math.sin(a), math.cos(a)]); f = {1: 5, 2: 16, 0: 8, -1: -3, -2: -5}[sp_]; wav = 5 * sin(w * (2 if nm == "Happy" else 1) - k * 1.3); p[f"a{k}_0"] = tuple(o * (f + (wav if sp_ > -1 else wav * .25))); p[f"a{k}_1"] = tuple(o * ({1: -9, 2: 6, 0: 4, -1: 2, -2: 2}[sp_] + 1.5 * (wav if sp_ > -1 else wav * .2)) + np.array([0, 4, 0]) * (sp_ == 1))
        both(p, "te0", (0, 0, 1.5 * sin(w))); both(p, "te1", (0, 3 + 2 * sin(w - .6), 0, -.12 if nm not in ("Chase", "Eat") else 0, 0, 0)); p["root"] = (1.5 * sin(w), 2 * sin(w + .7) + {"Hungry": 5, "Weak": 12, "Chase": -1}.get(nm, 0), 0, 0, 0, .022 * sin(w)); p["m1"] = (0, 2 * sin(w - .5), 0); p["head"] = (0, -1.5 * sin(w - .3), 2 * sin(w)); s["puff"] = .30 * br if nm in ("Jet", "Chase") else .14 * br
        if nm == "Jet": p["root"] = (0, 0, 0, .06 * sin(w), 0, 0); s["puff"] = -.35 + .75 * br
        if nm == "Eat":
            g = key(t, [(0, 0), (.10, -.10), (.17, .46), (.26, .34), (.40, -.10), (1, -.02)]); both(p, "te1", (0, 0, 0, g, 0, 0)); both(p, "te0", (0, 0, 0)); h = key(t, [(0, 0), (.12, 1), (.24, 1.2), (.42, -.4), (.8, -.2), (1, 0)]); [p.__setitem__(f"a{k}_0", tuple(np.array([0, -sin(math.radians(PH[k])), cos(math.radians(PH[k]))]) * (6 + 20 * h + 3 * sin(w * 4 + k)))) for k in range(8)]; p["root"] = (0, key(t, [(0, 0), (.12, -4), (.2, 5), (.5, 0), (1, 0)]), 0, key(t, [(0, 0), (.12, -.07), (.2, .10), (.5, .02), (1, 0)]), 0, 0)
        if nm == "Happy": p["root"] = (16 * sin(w * 2) * sin(pi * t), -10 * sin(pi * t), 0, 0, 0, key(t, [(0, 0), (.3, .12), (.6, .04), (.8, .10), (1, 0)]))
        if nm == "Refuse": p["root"] = (0, 0, 16 * sin(w * 2.5) * sin(pi * t) ** .7, -.06 * sin(pi * t), 0, 0)
        if nm == "Turn": p["root"] = (-12 * sin(pi * t), 0, 0)
        if nm in ("Hungry", "Weak"): s.update(thin=.9 if nm == "Hungry" else 1, pale=.25 if nm == "Hungry" else .6)
        return p, s
    rig = dict(m1=((-.42, 0, 0), "body"), head=((.13, 0, 0), "body"))
    for k in range(8): f = armc(k); rig[f"a{k}_0"] = (tuple(f.at(.10)), "head"); rig[f"a{k}_1"] = (tuple(f.at(.48)), f"a{k}_0")
    for s, k in (("L", 1), ("R", -1)):
        for i, x in enumerate(FX): rig[f"f{i}_{s}"] = ((x, float(table(np.array([x]), [(.10, .182), (-.18, .212), (-.42, .206), (-.66, .168), (-.85, .108), (-.99, .040)])[0]) * k, .004), "body" if i < 2 else "m1")
        rig[f"te0_{s}"] = ((.42, .03 * k, -.018), "head"); rig[f"te1_{s}"] = ((.80, .031 * k, -.018), f"te0_{s}")
    def swell(f):
        def m(P, p, u, v):
            if p is None or p.name[:3] not in ("Man", "Fin"): return P
            w = sstep(.13, -.05, P[:, 0]) * sstep(-1.0, -.6, P[:, 0]); q = P.copy(); r = np.hypot(P[:, 1], P[:, 2]) + 1e-6; k = f * w * np.minimum(r, .21); q[:, 1] += P[:, 1] / r * k; q[:, 2] += P[:, 2] / r * k; return q
        return m
    ey = [dict(c=np.array([.262, s * .122, .004]), n=np.array([.1, s, .05]), g=unit(np.array([.16, s, .05])), r=.066, vis=60, bone="head") for s in (1, -1)]
    return dict(name="Squid", parts=parts, rig=rig, eyes=ey, iris=dict(pupil=.50, iris=[(0, "#040506"), (.50, "#0b1518"), (.56, "#e9e4c8"), (.70, "#8fc9bd"), (.86, "#3f8c8a"), (1, "#1c3f45")], rim="#14262a", metal=.35), mouth=(.72, 0, -.02), clips={**STD, "Swim": (48, True), "Chase": (24, True), "Hungry": (60, True), "Weak": (72, True), "Jet": (18, True)}, act=act, morph=dict(puff=swell(.30), thin=swell(-.22)), icon=2.5)


# ================================================================ tôm sú
def prawn():
    C = [(.715, .045), (.705, .045), (.66, .048), (.54, .058), (.34, .072), (.12, .082), (-.02, .085), (-.20, .085), (-.40, .055), (-.58, -.010), (-.74, -.100), (-.87, -.195), (-.96, -.270), (-.965, -.275)]
    ra = [.006, .040, .075, .115, .150, .166, .166, .163, .150, .130, .106, .078, .048, .004]; rb = [.006, .040, .068, .092, .112, .124, .124, .120, .110, .096, .078, .058, .038, .004]; raw = sweep(C, ra, rb); uu = np.linspace(0, 1, 600); X = raw(uu, 0 * uu)[:, 0]; at = lambda x: float(np.interp(-x, -raw(uu, 0 * uu + .25)[:, 0], uu)); SEG = [at(x) for x in (-.02, -.19, -.36, -.52, -.66, -.78, -.90)]
    def step(u):
        """Đốt bụng lợp lên nhau: mép sau của đốt trước nhô ra ngoài đốt sau."""
        k = np.zeros_like(u); a = SEG[0] - .22
        for b in SEG: f = (u - a) / (b - a); k = np.where((f >= 0) & (f < 1), sstep(.35, 1, f), k); a = b
        return k
    body = sweep(C, ra, rb, shape=lambda th, u: 1 + .10 * step(u) * (1 - .4 * sstep(.8, 1, u)) + .10 * sstep(SEG[0], SEG[0] + .05, u) * (1 - sstep(SEG[4], SEG[6], u)) * np.exp(-(np.minimum(ang(th, 140), ang(th, 220)) / .38) ** 2)); e = .0035
    us = lambda l: np.unique(np.concatenate([np.linspace(0, SEG[0] - .03, (15, 8, 5)[l]), [x for b in SEG for x in ([b - e, b + e, b - .02] if l < 2 else [b])], np.concatenate([np.linspace(a + .012, b - .03, (3, 1, 0)[l]) if l < 2 else [] for a, b in zip(SEG, SEG[1:])]), [.985, 1]]))
    def skin(q, stripe=None):
        n = tri(q, lambda x, y: fbm(x, y, 4, 3), 6); f = tri(q, lambda x, y: fbm(x, y, 3, 8), 30); col = grad(n * .7 + f * .3, [(.30, "#b06a3c"), (.48, "#d69660"), (.62, "#e9bd8a"), (.8, "#f5dcb8")]); d, _, r = tri3(q, 34, 5); return mix(col, hexc("#7c2f1c"), (1 - sstep(.12, .24, d)) * (r > .5) * .6), n, f
    def paint_body(q):
        col, n, f = skin(q); k = step(q.u); th = TAU * q.v; low = sstep(95, 150, np.degrees(ang(th, 0))); x = q.X; b = np.zeros_like(x)
        for c, w in ((.50, .040), (.27, .050), (.06, .045), (-.13, .034), (-.30, .034), (-.465, .032), (-.61, .030), (-.74, .028), (-.86, .024)): b = np.maximum(b, bell(x + .10 * (q.Z - .1), c, w))
        col = mix(col, hexc("#5a2418"), sstep(.35, .75, b + .25 * (n - .5)) * (1 - .55 * low) * .86); col = mix(col, hexc("#f7e7c8"), bell(b, .28, .10) * .45); col = mix(col, hexc("#f3dcc0"), low * .35); col = mix(col, hexc("#e2602f"), sstep(.7, 1, k) * .45); gr = bell(x - .42 + .5 * (q.Z - .05) ** 2 * 4, 0, .008) * sstep(.16, .10, q.Z) * (x > .2); col = mix(col, hexc("#6b3420"), gr * .6); return np.clip(tint(col, .16 * (f - .5)), 0, 1), np.ones_like(n), .74 - .08 * f, .002 * f + .004 * k - .006 * gr
    def plain(c0, c1, tip="#f3d9b4", al=1.0, bands=0):
        def f(q): n = fbm(q.u * 14, q.v * 4, 3, 6); col = mix(hexc(c0), hexc(c1), np.clip(q.u + .5 * (n - .5), 0, 1)); col = mix(col, hexc("#fbeedb"), (sstep(.55, .8, .5 + .5 * np.sin(q.u * bands * TAU)) * .75 if bands else 0 * n)); return mix(col, hexc(tip), sstep(.88, 1, q.u) * .6), np.full_like(n, al), .62 + 0 * n, .002 * n
        return f
    ros = sweep([(.50, 0, .160), (.62, 0, .182), (.80, 0, .222), (.96, 0, .272), (1.06, 0, .310), (1.07, 0, .314)], [.030, .030, .024, .014, .004, .001], [.020, .016, .010, .006, .003, .001], shape=lambda th, u: 1 + 1.1 * np.exp(-(ang(th, 180) / .5) ** 2) * np.maximum(0, 1 - np.mod(u * 7.5, 1) * 1.6) * sstep(.05, .15, u))
    def leaf(a, d, L, w, th=.006, droop=0.0):
        d = np.array(d, float) / np.linalg.norm(d); a = np.array(a, float); P = [a + d * L * k + np.array([0, 0, -droop * k * k]) for k in (0, .12, .35, .65, .9, 1, 1.01)]; return sweep([tuple(p) for p in P], [w * k for k in (.35, .60, .92, 1, .62, .22, .02)], [th * k for k in (1.6, 1.4, 1.1, 1, .7, .4, .1)], up=(0, 0, 1))
    def fringe(q): n = fbm(q.u * 9, q.v * 5, 3, 4); col = grad(q.u + .1 * (n - .5), [(0, "#c97a48"), (.35, "#6d2a1c"), (.62, "#b8472a"), (.80, "#2f6fae"), (.93, "#e8a24a"), (1, "#f6d9a8")]); mid = bell(np.minimum(np.abs(q.v - .25), np.abs(q.v - .75)), 0, .03); return mix(col, hexc("#f4d3a0"), mid * .6), np.clip(1 - .25 * sstep(.8, 1, q.u), 0, 1), .68 + 0 * n, .003 * mid
    tel = leaf((-.94, 0, -.235), (-.90, 0, -.46), .36, .042, .014); parts = [Patch("Body", body, (0, 26), (2.05, .95), paint_body, chain(["body", "ab0", "ab1", "ab2"], [0, SEG[0], SEG[2], SEG[4]], .5), us=us, lod=(1, .62, .38), least=(4, 8)), Patch("Rostrum", ros, (22, 8), (.60, .14), plain("#c97a48", "#7c2f1c", "#e9b98a"), solo("body"), lod=(1, .6, .3), least=(4, 4)), Patch("Telson", tel, (6, 6), (.36, .14), fringe, solo("tf"))]
    for i, (dy, L, w) in enumerate(((.36, .36, .066), (.80, .35, .074))): u_ = Patch(f"Uro{i}_L", leaf((-.93, .022, -.245), (-.86, dy, -.42), L, w, .008), (7, 6), (.36, .22), fringe, solo("tf"), share="uro"); parts += [u_, flip(u_)]
    sc = Patch("Scale_L", leaf((.60, .062, .030), (1, .22, .06), .34, .042, .008), (6, 6), (.3, .12), plain("#d08a58", "#a9502f"), solo("body")); st = Patch("Stalk_L", sweep([(.58, .050, .095), (.635, .085, .112), (.690, .122, .122), (.705, .132, .124)], [.020, .019, .026, .010], [.020, .019, .026, .010], up=(0, 0, 1)), (6, 8), (.12, .12), plain("#d08a58", "#8a4630"), solo("body")); parts += [sc, flip(sc), st, flip(st)]
    an = sweep([(.64, .055, .020), (.80, .105, .050), (.93, .19, .190), (.90, .30, .400), (.62, .43, .580), (.10, .55, .640), (-.50, .64, .530), (-.95, .68, .330)], [.017, .015, .011, .0095, .0085, .007, .005, .002], [.017, .015, .011, .0095, .0085, .007, .005, .002], up=(0, 0, 1)); ap = Patch("Ant_L", an, (34, 5), (2.2, .06), plain("#a63a22", "#d9572f", bands=9), chain(["an0_L", "an1_L"], [0, .40], .9), least=(12, 3), lod=(1, .6, .45)); parts += [ap, flip(ap)]
    for i, (dz, dy) in enumerate(((.24, .10), (.02, .17))): q_ = Patch(f"Anl{i}_L", sweep([(.66, .030, .062), (.80, .045, .075 + dz * .25), (.98, .06 + dy * .4, .080 + dz * .75), (1.16, .06 + dy, .075 + dz), (1.24, .07 + dy, .065 + dz)], [.011, .009, .007, .005, .002], [.011, .009, .007, .005, .002], up=(0, 0, 1)), (12, 4), (.62, .05), plain("#a63a22", "#e0703f", bands=5), solo("an0_L"), share="anl", lods=(0, 1), least=(4, 3)); parts += [q_, flip(q_)]
    LX = [.47, .37, .27, .17, .07]; FW = [.30, .16, .04, -.08, -.20]; legs = []
    for i in range(5):
        x, f = LX[i], FW[i]; legs.append(sweep([(x, .055, -.055), (x + f * .35, .150, -.095), (x + f * .70, .225, -.150), (x + f * .92, .255, -.285), (x + f * 1.06, .268, -.400), (x + f * 1.09, .270, -.425)], [.024, .022, .018, .013, .008, .002], [.026, .024, .020, .014, .009, .002], up=(0, 0, 1))); g = Patch(f"Leg{i}_L", legs[i], (13, 6), (.55, .10), plain("#c9683a", "#e79a63", "#7c2f1c", bands=3), chain([f"l{i}a_L", f"l{i}b_L"], [0, .52], .5), share="leg", least=(4, 3), lod=(1, .6, .4)); parts += [g, flip(g)]
    PX = [(-.11, -.095), (-.27, -.090), (-.43, -.075), (-.57, -.115), (-.69, -.180)]
    for i, (x, z) in enumerate(PX): g = Patch(f"Pad{i}_L", leaf((x, .050, z), (-.22, .20, -1), .19 - .012 * i, .040, .008), (6, 6), (.22, .12), plain("#d9572f", "#a63a22", "#f1b27c"), solo(f"s{i}"), share="pad", least=(3, 4)); parts += [g, flip(g)]
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; n, A = {"Swim": (4, 1), "Walk": (2, .5), "Turn": (2, .8), "Chase": (4, 1.2), "Eat": (2, .4), "Happy": (5, 1), "Hungry": (2, .6), "Weak": (1, .35), "Refuse": (3, .6), "Jet": (1, .4), "Rest": (1, .25)}[nm]
        for i in range(5): p[f"s{i}"] = (0, 26 * A * sin(w * n + i * 1.0) - 4, 0)  # chân bơi quạt nối nhau từ đuôi lên đầu
        gait = {"Walk": 2, "Chase": 0, "Swim": 0, "Turn": 1, "Rest": 0}.get(nm, 0)
        for i in range(5):
            for sd, k in (("L", 1), ("R", -1)):
                ph = w * gait + pi * ((i + (k < 0)) % 2) + i * .5; tuck = {"Swim": -26, "Chase": -30, "Jet": -40, "Happy": -18}.get(nm, 0)
                if gait: a, b = 17 * cos(ph), 13 * max(0, sin(ph)); p[f"l{i}a_{sd}"] = (b * k, 0, a * k); p[f"l{i}b_{sd}"] = (-b * .8 * k, 0, 0)
                else: v = 3 * sin(w - i * .8 + k); p[f"l{i}a_{sd}"] = (tuck * .25 * k + v * k, -tuck * .9 if tuck else 0, 0); p[f"l{i}b_{sd}"] = (tuck * .5 * k, -tuck * .7 if tuck else 0, 0)
        both(p, "an0", (6 * sin(w + .5), 5 * sin(w), 5 * sin(w * 2) + {"Jet": -20, "Chase": 10}.get(nm, 0))); both(p, "an1", (0, 8 * sin(w - .9), 8 * sin(w * 2 - .8))); b = 2.2 * sin(w); p["root"] = (1.5 * sin(w), {"Swim": -3, "Chase": -5, "Weak": 6, "Hungry": 3}.get(nm, 0) + b * .5, 0, 0, 0, .018 * sin(w) * (nm not in ("Walk", "Rest"))); p["ab0"] = (0, b, 0); p["ab1"] = (0, b * 1.3, 0); p["ab2"] = (0, {"Swim": 14, "Chase": 16}.get(nm, 4) + b * 1.5, 0); p["tf"] = (0, {"Swim": 12, "Chase": 14}.get(nm, 0) + 3 * sin(w - .5), 0)
        if nm == "Jet": g = key(t, [(0, 0), (.22, 1), (.42, .85), (.8, .1), (1, 0)]); p["ab0"] = (0, -34 * g, 0); p["ab1"] = (0, -52 * g, 0); p["ab2"] = (0, -58 * g, 0); p["tf"] = (0, -30 * g + 10, 0); p["root"] = (0, 14 * g, 0, 0, 0, .06 * g)
        if nm == "Eat":
            g = sin(pi * t) ** .5; p["root"] = (0, key(t, [(0, 0), (.14, -5), (.24, 9), (.8, 6), (1, 0)]), 0, key(t, [(0, 0), (.14, -.05), (.24, .09), (.5, .02), (1, 0)]), 0, 0)
            for i in (0, 1):
                for sd, k in (("L", 1), ("R", -1)): v = max(0, sin(w * 3 + i * 1.6 + (k > 0) * pi)); p[f"l{i}a_{sd}"] = (6 * k, -34 * v * g, -8 * k); p[f"l{i}b_{sd}"] = (-18 * v * g * k, -46 * v * g, 0)
        if nm == "Happy": p["root"] = (18 * sin(w * 2) * sin(pi * t), -16 * sin(pi * t), 0, 0, 0, key(t, [(0, 0), (.3, .16), (.55, .06), (.8, .14), (1, 0)]))
        if nm == "Refuse": p["root"] = (0, 0, 17 * sin(w * 2.5) * sin(pi * t) ** .7); both(p, "an0", (0, 0, 14 * sin(w * 2.5)))
        if nm == "Turn": p["root"] = (-9 * sin(pi * t), 0, 0); p["ab0"] = (0, 0, 14 * sin(pi * t)); p["ab1"] = (0, 0, 14 * sin(pi * t))
        if nm in ("Hungry", "Weak"): s.update(thin=.9 if nm == "Hungry" else 1, pale=.22 if nm == "Hungry" else .6); p["ab0"] = (0, -8, 0); p["ab1"] = (0, -12, 0); p["ab2"] = (0, -10, 0)
        return p, s
    rig = dict(ab0=((-.02, 0, .10), "body"), ab1=((-.36, 0, .08), "ab0"), ab2=((-.66, 0, -.03), "ab1"), tf=((-.92, 0, -.235), "ab2"))
    for i, (x, z) in enumerate(PX): rig[f"s{i}"] = ((x, 0, z + .01), "ab0" if i < 2 else "ab1" if i < 4 else "ab2")
    for s, k in (("L", 1), ("R", -1)):
        m = np.array([1, k, 1]); rig[f"an0_{s}"] = ((.64, .055 * k, .02), "body"); rig[f"an1_{s}"] = (tuple(an.at(.40) * m), f"an0_{s}")
        for i in range(5): rig[f"l{i}a_{s}"] = ((LX[i], .055 * k, -.055), "body"); rig[f"l{i}b_{s}"] = (tuple(legs[i].at(.52) * m), f"l{i}a_{s}")
    def girth(f):
        def m(P, p, u, v):
            if p is None or p.name != "Body": return P
            q = P.copy(); w = sstep(-.95, -.5, P[:, 0]) * (1 - sstep(.45, .68, P[:, 0])); q[:, 1] *= 1 + f * w; q[:, 2] += (P[:, 2] - .08) * f * .7 * w; return q
        return m
    ey = [dict(c=np.array([.706, s * .133, .126]), n=np.array([.5, s, .2]), g=unit(np.array([.55, s, .25])), r=.036, vis=78) for s in (1, -1)]
    return dict(name="Prawn", parts=parts, rig=rig, eyes=ey, eye_px=64, iris=dict(pupil=.30, iris=[(0, "#050505"), (.5, "#1a1310"), (.8, "#3a261a"), (1, "#5a3a24")], rim="#1c120c", metal=.2), mouth=(.60, 0, -.05), clips={**STD, "Swim": (48, True), "Walk": (32, True), "Rest": (72, True), "Jet": (14, True), "Hungry": (60, True), "Weak": (72, True)}, act=act, morph=dict(puff=girth(.22), thin=girth(-.20)), icon=2.35, icon_z=.05)


# ================================================================ cua
def crab():
    Wt = [(.42, 0), (.412, .14), (.385, .30), (.31, .48), (.18, .625), (.05, .685), (-.07, .61), (-.22, .435), (-.34, .285), (-.41, .165), (-.43, 0)]; T0, TP = .055, .066
    def base(u, v): x = -.005 + .425 * np.cos(pi * u); s = np.sin((v - .5) * pi); f = (x - T0) / TP; g = np.where((f > 0) & (f < 5), 1 - np.abs((f % 1) - .35) / np.where(f % 1 > .35, .65, .35), 0); y = s * table(x, Wt) + np.sign(s) * np.abs(s) ** 10 * .034 * g; return x, y, s
    ux = lambda x: math.acos(np.clip((x + .005) / .425, -1, 1)) / pi
    def us(l): return np.unique(np.concatenate([np.linspace(0, 1, (25, 15, 9)[l])] + ([[ux(T0 + TP * (i + k)) for i in range(5) for k in (0, .35)], [ux(T0 + TP * 5)]] if l == 0 else [])))
    def top(u, v):
        x, y, s = base(u, v); a = np.abs(y); h = table(x, [(.42, .004), (.37, .070), (.24, .150), (.02, .190), (-.18, .160), (-.35, .075), (-.43, .004)]); b = lambda cx, cy, r, k: k * np.exp(-((x - cx) ** 2 + (a - cy) ** 2) / r ** 2)
        return np.stack([x, y, .015 + h * np.maximum(1 - np.abs(s) ** 2.5, 0) ** .55 + (b(.13, .09, .11, .020) + b(-.02, .37, .16, .022) + b(-.20, 0, .09, .016) - b(.02, .19, .055, .016) - b(-.09, .07, .05, .014)) * (1 - np.abs(s) ** 4)], -1)
    def under(u, v): x, y, s = base(u, v); h = table(x, [(.42, .004), (.36, .085), (.20, .150), (-.05, .170), (-.28, .120), (-.43, .004)]); return np.stack([x, y, .015 - h * np.maximum(1 - np.abs(s) ** 3.2, 0) ** .6], -1)
    def shell(q, k=1.0):
        n = tri(q, lambda x, y: fbm(x, y, 4, 5), 4.6); f = tri(q, lambda x, y: fbm(x, y, 3, 9), 27); col = grad(n * .78 + f * .22, [(.28, "#64180e"), (.42, "#9c2f18"), (.54, "#cc5324"), (.67, "#e78643"), (.82, "#f5bf80")]); d, _, r = tri3(q, 31, 4); g = (1 - sstep(.08, .30, d)) * (r > .35); return mix(tint(col, .22 * (f - .5)), hexc("#f8cf98"), g * .38 * k), n, f, g
    def paint_top(q):
        col, n, f, g = shell(q); a = np.abs(q.Y); gr = np.maximum(bell(np.hypot((q.X - .13) * 1.05, a) - .175, 0, .012) * (q.X > -.02), bell(a - .115 - .4 * (q.X + .1) ** 2, 0, .011) * bell(q.X, -.16, .13)); col = mix(col, hexc("#4a110b"), gr * .5); d, _, r = cells(q.X * 4.4 + 2, a * 4.4 + 6, 14, .6); sp = (1 - sstep(.18, .30, d)) * (r > .52); col = mix(col, hexc("#571009"), sp * .55); e = 1 - np.sqrt(np.clip(((q.X + .005) / .43) ** 2 + (q.Y / .70) ** 2, 0, 1)); col = mix(col, hexc("#f3b26b"), sstep(.10, .0, e) * .5); return np.clip(col, 0, 1), np.ones_like(n), .60 - .1 * f, .0055 * g + .003 * f - .008 * gr
    def paint_under(q):
        n = tri(q, lambda x, y: fbm(x, y, 4, 15), 6); col = grad(n, [(.3, "#d9a779"), (.55, "#f0d3ac"), (.8, "#faecd6")]); a = np.abs(q.Y); seam = np.maximum(bell(a, .0, .006) * (q.X < .22), bell((q.X * 7.5 + 1.2 * a) % 1, .5, .05) * sstep(.40, .30, a) * (q.X < .24)); flap = bell(a - .13 * np.sqrt(np.clip(1 - ((q.X + .16) / .27) ** 2, 0, 1)), 0, .008) * (q.X < .11); col = mix(col, hexc("#9c6440"), np.maximum(seam * .5, flap * .85)); col = mix(col, hexc("#cc5324"), sstep(.52, .68, a + .1 * n) * .6); return col, np.ones_like(n), .52 + 0 * n, -.006 * np.maximum(seam, flap)
    def paint_limb(q):
        col, n, f, g = shell(q); low = bell(np.abs(q.v - .75), 0, .16); col = mix(col, hexc("#f3d2a2"), low * .55); b = sstep(.55, .85, .5 + .5 * np.sin(q.u * 21 + 2 * n)); col = mix(col, hexc("#5e150c"), b * .35); return mix(col, hexc("#2a0d08"), sstep(.94, 1, q.u) * .8), np.ones_like(n), .56 + 0 * n, .005 * g + .003 * f
    J = [0, .36, .58, .78]
    def pinch(u): return 1 - .30 * sum(np.exp(-((u - j) / .020) ** 2) for j in J[1:]) + .07 * sum(np.exp(-((u - j + .055) / .03) ** 2) for j in J[1:])
    AX = [(.21, 30, .98), (.055, 8, 1.04), (-.10, -14, 1.02), (-.235, -42, .90)]; legs = []
    for x, a, L in AX:
        d = np.array([sin(math.radians(a)), cos(math.radians(a))]); y0 = float(table(np.array([x]), Wt)[0]) * .74; P = lambda r, z: (x + d[0] * r * L, y0 + d[1] * r * L, z); legs.append((sweep([P(0, -.055), P(.17, .035), P(.355, .135), P(.47, .115), P(.575, .040), P(.70, -.120), P(.79, -.300), P(.822, -.390), P(.825, -.400)], [.040, .046, .046, .038, .036, .029, .017, .005, .001], [.062, .076, .070, .054, .050, .040, .022, .006, .001], up=(0, 0, 1), shape=lambda th, u: pinch(u)), d))
    CP = [(.23, .40, -.035), (.33, .56, -.020), (.45, .715, .000), (.56, .765, .010), (.665, .735, .010), (.79, .635, .005), (.895, .515, -.010), (.965, .420, -.040), (1.020, .325, -.050), (1.045, .255, -.030), (1.047, .248, -.027)]; arm = sweep(CP, [.050, .070, .080, .078, .092, .118, .108, .060, .040, .016, .002], [.060, .082, .092, .088, .112, .158, .148, .070, .044, .018, .002], up=(0, 0, 1), shape=lambda th, u: 1 - .26 * np.exp(-((u - .30) / .018) ** 2) - .24 * np.exp(-((u - .455) / .016) ** 2)); DP = [(.885, .500, .070), (.920, .465, .100), (.985, .385, .108), (1.045, .295, .066), (1.062, .245, .008), (1.063, .240, .002)]; dac = sweep(DP, [.040, .050, .042, .028, .010, .002], [.045, .056, .046, .030, .011, .002], up=(0, 0, 1))
    def paint_claw(q):
        col, n, f, g = shell(q); low = bell(np.abs(q.v - .75), 0, .16); col = mix(col, hexc("#f6d9ad"), low * .6); tip = sstep(.835, .885, q.u + .03 * (n - .5)); d, _, r = tri3(q, 15, 21); col = mix(col, hexc("#fbdca8"), (1 - sstep(.10, .24, d)) * .5 * (1 - tip)); return mix(col, hexc("#1d0f0c"), tip * .93), np.ones_like(n), .60 + .12 * tip, .007 * (1 - sstep(.05, .28, d)) * (1 - tip) + .003 * f
    def paint_dac(q): col, n, f, g = shell(q); tip = sstep(.30, .46, q.u + .1 * (n - .5)); return mix(col, hexc("#1d0f0c"), tip * .93), np.ones_like(n), .62 + .1 * tip, .003 * f + .004 * tip * np.maximum(0, np.sin(q.u * 60)) * bell(q.v, .75, .1)
    lw = lambda i: chain([f"l{i}_0_L", f"l{i}_1_L", f"l{i}_2_L"], [0, J[1], J[2]], .22); parts = [Patch("Top", top, (0, 34), (1.0, 1.5), paint_top, solo("body"), us=us, least=(6, 8)), Patch("Under", under, (0, 22), (.7, 1.05), paint_under, solo("body"), us=us, least=(6, 8))]
    for i, (f, d) in enumerate(legs): g = Patch(f"Leg{i}_L", f, (24, 9), (1.15, .30), paint_limb, lw(i), share="leg", least=(8, 4), lod=(1, .6, .38)); parts += [g, flip(g)]
    a_ = Patch("Claw_L", arm, (34, 14), (1.25, .72), paint_claw, chain(["c1_L", "c2_L"], [0, .30], .16), least=(11, 6), lod=(1, .6, .36)); d_ = Patch("Dactyl_L", dac, (12, 9), (.38, .26), paint_dac, solo("c3_L"), least=(4, 5), lod=(1, .6, .4)); k_ = Patch("Stalk_L", sweep([(.375, .125, .055), (.405, .140, .100), (.420, .148, .150), (.424, .150, .172)], [.026, .024, .032, .020], [.026, .024, .032, .020]), (6, 9), (.14, .16), paint_limb, solo("body"), least=(3, 5)); m_ = Patch("Max_L", sweep([(.392, .052, .012), (.396, .051, -.012), (.384, .049, -.050), (.352, .046, -.088), (.335, .045, -.098)], [.030, .046, .046, .032, .004], [.006, .014, .016, .012, .002], up=(1, 0, 0)), (7, 8), (.18, .20), lambda q: (lambda c: (mix(c[0], hexc("#e39a5c"), .55), *c[1:]))(paint_under(q)), solo("body"), least=(3, 5)); parts += [q for p in (a_, d_, k_, m_) for q in (p, flip(p))]
    def step(p, i, k, out, up, sw=0.0):
        """Đặt một chân: bàn chân ra ngoài out, nhấc lên up, vung tới trước sw (độ)."""
        s = "L" if k > 0 else "R"; d = legs[i][1] * [1, k]; ax = lift(d); e = math.degrees(-1.35 * out + 1.6 * up); g = math.degrees(2.5 * out - .9 * up); p[f"l{i}_0_{s}"] = tuple(ax * e + np.array([0, 0, sw * k])); p[f"l{i}_1_{s}"] = tuple(ax * g * .75); p[f"l{i}_2_{s}"] = tuple(ax * g * .35)
    e_ = np.array([.60, -.80]); op = lift(e_)
    def claws(p, up=0.0, out=0.0, bend=0.0, open_=6.0, k=0):
        """Càng: nhấc, dang ra, gập khuỷu, há kìm. k: 1 chỉ bên trái, -1 chỉ bên phải, 0 cả hai."""
        for s, m in (("L", 1), ("R", -1)):
            if k in (0, m): f = lambda r: tuple(np.array(r) * [m, 1, m]); a1 = lift((.45, .80)); p[f"c1_{s}"] = f((a1[0] * up, a1[1] * up, out)); p[f"c2_{s}"] = f((op[0] * up * .3, op[1] * up * .3, bend)); p[f"c3_{s}"] = f((op[0] * open_, op[1] * open_, 0))
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; br = .008 * sin(w); hop = {"Walk": (.115, .10, 1), "Turn": (.06, .08, 1), "Swim": (0, 0, 0)}.get(nm, (0, 0, 0))
        for i in range(4):
            for k in (1, -1):
                ph = w * hop[2] + pi * ((i + (k > 0)) % 2) + .35 * i
                if hop[2]: step(p, i, k, hop[0] * cos(ph) * k, hop[1] * max(0, sin(ph)))  # bước ngang về bên trái (+Y); chạy ngược thời gian là bước về bên phải
                else: step(p, i, k, -br * .4, -br)
        p["root"] = (0, 0, 0, 0, 0, br); claws(p, 3 * sin(w), 2 * sin(w), 2 * sin(w + 1), 8 + 5 * sin(w))
        if nm == "Walk": p["root"] = (2.0 * sin(w), 0, 0, 0, 0, .012 * cos(2 * w)); claws(p, 5 + 3 * sin(w), 4, 0, 10)
        if nm == "Chase":
            for i in range(4): [step(p, i, k, .115 * cos(w + pi * ((i + (k > 0)) % 2) + .35 * i) * k, .10 * max(0, sin(w + pi * ((i + (k > 0)) % 2) + .35 * i))) for k in (1, -1)]
            p["root"] = (2 * sin(w), -7, 0, 0, 0, .03 + .012 * cos(2 * w)); claws(p, 24 + 4 * sin(w), 14, 10, 30 + 8 * sin(w))
        if nm == "Eat":
            g = min(1, 5 * t, 5 * (1 - t)); a, b = max(0, sin(w * 2)), max(0, -sin(w * 2)); claws(p, 6 - 4 * a * g, -16 * a * g, -46 * a * g, 6 + 20 * (1 - a), 1); claws(p, 6 - 4 * b * g, -16 * b * g, -46 * b * g, 6 + 20 * (1 - b), -1); s["mouth_open"] = (.5 + .5 * sin(w * 5)) * g; p["root"] = (0, 5 * g, 0, 0, 0, -.02 * g)
        if nm == "Happy":
            g = sin(pi * t) ** .6; claws(p, (34 + 12 * sin(w * 3)) * g, 22 * g, 24 * g, 8 + 22 * g * (.5 + .5 * sin(w * 6)), 1); claws(p, (34 - 12 * sin(w * 3)) * g, 22 * g, 24 * g, 8 + 22 * g * (.5 - .5 * sin(w * 6)), -1); y = .10 * sin(w * 2) * g; z = .05 * abs(sin(w * 4)) * g; p["root"] = (6 * sin(w * 2) * g, -6 * g, 0, 0, y, z)
            for i in range(4): [step(p, i, k, -y * k, -z) for k in (1, -1)]
        if nm == "Refuse": g = sin(pi * t) ** .6; claws(p, 16 * g, 10 * sin(w * 2.5) * g, -18 * g, 8 + 16 * g); p["root"] = (0, -4 * g, 12 * sin(w * 2.5) * g)
        if nm == "Turn": claws(p, 6, 4, 0, 12)
        if nm in ("Hungry", "Weak"):
            z = -.05 if nm == "Hungry" else -.10; p["root"] = (0, 3 if nm == "Hungry" else 7, 0, 0, 0, z + br); [step(p, i, k, .02, -z - br) for i in range(4) for k in (1, -1)]; claws(p, -8 if nm == "Hungry" else -13, 0, -6, 3); s.update(thin=.9 if nm == "Hungry" else 1, pale=.22 if nm == "Hungry" else .6)
        if nm == "Rest": p["root"] = (0, 0, 0, 0, 0, -.045 + br * .6); [step(p, i, k, .015, .045 - br * .6) for i in range(4) for k in (1, -1)]; claws(p, -4 + 1.5 * sin(w), -4, -8, 4)
        return p, s
    rig = {}
    for s, k in (("L", 1), ("R", -1)):
        m = np.array([1, k, 1])
        for i, (f, d) in enumerate(legs):
            for j in range(3): rig[f"l{i}_{j}_{s}"] = (tuple(f.at(J[j]) * m), f"l{i}_{j - 1}_{s}" if j else "body")
        rig[f"c1_{s}"] = (tuple(np.array(CP[0]) * m), "body"); rig[f"c2_{s}"] = (tuple(arm.at(.30) * m), f"c1_{s}"); rig[f"c3_{s}"] = ((.885, .505 * k, .060), f"c2_{s}")
    def thin(P, p, u, v):
        if p is None or p.name not in ("Top", "Under"): return P
        q = P.copy(); q[:, 2] = .015 + (P[:, 2] - .015) * .80; return q
    def puff(P, p, u, v):
        if p is None or p.name not in ("Top", "Under"): return P
        q = P.copy(); q[:, 2] = .015 + (P[:, 2] - .015) * 1.22; return q
    def jaw(P, p, u, v):
        if p is None or p.name[:3] != "Max": return P
        k = sstep(.0, -.08, P[:, 2]); q = P.copy(); q[:, 1] += np.sign(P[:, 1]) * .040 * k; q[:, 0] += .045 * k; return q
    ey = [dict(c=np.array([.426, s * .151, .176]), n=np.array([.6, s * .4, .3]), g=unit(np.array([.70, s * .42, .34])), r=.037, vis=80) for s in (1, -1)]
    return dict(name="Crab", parts=parts, rig=rig, eyes=ey, eye_px=64, iris=dict(pupil=.55, iris=[(0, "#050505"), (.6, "#1b0f0a"), (.85, "#4a2414"), (1, "#7a3a1c")], rim="#2a120a", metal=.15), mouth=(.42, 0, -.06), clips={**STD, "Swim": (60, True), "Walk": (16, True), "Chase": (12, True), "Rest": (72, True), "Hungry": (60, True), "Weak": (72, True)}, act=act, morph=dict(thin=thin, puff=puff, mouth_open=jaw), icon=2.5, icon_z=-.02)


# ================================================================ sao biển sừng
class Star(Patch):
    """Năm cánh liền một tấm để không lộ đường ghép; ảnh da chỉ vẽ nửa cánh rồi soi gương cho cả con."""
    def mesh(p, l):
        n, m = (26, 7, 0)[0:2] if l == 0 else ((15, 5) if l == 1 else (8, 3)); u = np.linspace(0, 1, n + 1) ** .92; h = np.sin(np.linspace(0, pi / 2, m + 1)); s = np.concatenate([-h[::-1], h[1:]]); S = np.concatenate([s] * 5); K = np.repeat(np.arange(5), len(s)); U, Sg = np.meshgrid(u, S, indexing="ij"); Kg = np.broadcast_to(K, U.shape); P = p.fn(U, np.abs(Sg)); a = TAU * Kg / 5; y = P[..., 1] * np.sign(Sg); P = np.stack([P[..., 0] * np.cos(a) - y * np.sin(a), P[..., 0] * np.sin(a) + y * np.cos(a), P[..., 2]], -1); c = len(S); from_ = lambda i, j: i * c + j % c
        F = [(from_(i, j), from_(i + 1, j), from_(i + 1, j + 1), from_(i, j + 1)) for i in range(n) for j in range(c) if (j + 1) % len(s)]; Q = P.reshape(-1, 3); F = [f for f in F if min(np.linalg.norm(Q[f[a]] - Q[f[(a + 2) % 4]]) for a in (0, 1)) > 1e-7]
        from realfish import Mesh
        x = Mesh(Q, F, np.stack([U, np.abs(Sg)], 2).reshape(-1, 2)); x.cell = p.share; x.U, x.VV = U.ravel(), Kg.ravel().astype(float); return x
def seastar():
    L = 1.08; W = [(0, 0), (.08, .0581), (.17, .1235), (.26, .1889), (.32, .2325), (.38, .250), (.47, .226), (.62, .170), (.80, .116), (.95, .078), (1.03, .050), (1.07, .018), (1.08, 0)]; half = lambda x: table(x, W); ridge = lambda x: table(x, [(0, .250), (.12, .245), (.28, .205), (.50, .150), (.75, .105), (.95, .070), (1.04, .040), (1.08, .004)]); seam = lambda x: .250 * sstep(.335, .06, x)
    def top(u, s): x = u * L; e = seam(x); return np.stack([x, half(x) * s, e + (ridge(x) - e) * np.maximum(1 - s ** 2.3, 0) ** .62], -1)
    def under(u, s): x = u * L; return np.stack([x, half(x) * s, -.035 * np.maximum(1 - s ** 4, 0) ** .7 * sstep(1.08, .9, x) + .022 * np.exp(-(s * half(x) / .022) ** 2) * sstep(.02, .10, x)], -1)
    def paint_top(q):
        n = fbm(q.X * 6, q.Y * 6 + 3, 4, 3); f = fbm(q.X * 28, q.Y * 28, 3, 5); d, d2, r = cells(q.X * 17, q.Y * 17, 7, .8); net = sstep(.02, .22, d2 - d); col = grad(n * .6 + f * .2 + .28 * q.u, [(.22, "#f0c79a"), (.42, "#e99a5c"), (.60, "#d9602f"), (.80, "#b8321f")]); col = mix(col, hexc("#7d1a14"), (1 - net) * .42); g = 1 - sstep(.10, .30, d); col = mix(col, hexc("#fde6c4"), g * .55); rim = bell(q.v, .90, .09) * sstep(.24, .32, q.X); b = np.abs(np.mod(q.X * 15, 1) - .5); col = mix(col, hexc("#fbe0b6"), rim * (1 - sstep(.26, .40, b)) * .75); return np.clip(col, 0, 1), np.ones_like(n), .46 - .08 * f, .007 * g + .004 * f + .010 * rim * (1 - sstep(.2, .42, b))
    def paint_under(q):
        n = fbm(q.X * 9, q.Y * 9, 4, 13); col = grad(n, [(.3, "#e3b184"), (.6, "#f2d6ae"), (.8, "#fbecd2")]); gr = bell(q.Y, 0, .024); col = mix(col, hexc("#a9563a"), gr * .8); ft = bell(q.Y, .040, .012) * (np.abs(np.mod(q.X * 30, 1) - .5) < .28); col = mix(col, hexc("#fff3dc"), ft * .85); return col, np.ones_like(n), .5 + 0 * n, .010 * ft - .012 * gr
    U4 = [0, .30, .52, .75]; aw = lambda P, u, k: {**{f"a{j}_{i}": np.where(k == j, w, 0.0) for j in range(5) for i, w in enumerate(list(chain(["body", "x", "y", "z"], [0, .24, .48, .72], .8)(P, u, u).values())[1:])}, "body": chain(["body", "x", "y", "z"], [0, .24, .48, .72], .8)(P, u, u)["body"]}
    parts = [Star("Top", top, (26, 7), (1.3, .34), paint_top, aw), Star("Under", under, (26, 7), (.9, .22), paint_under, aw)]
    def horn_paint(q): n = fbm(q.v * 6, q.u * 4, 3, 4, 6); return mix(mix(hexc("#e07a40"), hexc("#a02418"), sstep(.08, .50, q.u + .1 * (n - .5))), hexc("#4a100d"), sstep(.62, 1, q.u)), np.ones_like(n), .5 + 0 * n, .003 * n
    H = [(.165, .062, .115), (.33, .058, .105), (.47, .050, .085), (.61, .042, .068), (.74, .034, .052), (.86, .026, .038)]
    for j in range(5):
        a = TAU * j / 5; c, s_ = cos(a), sin(a)
        for i, (x, r, h) in enumerate(H):
            z = float(ridge(np.array([x]))[0]) - .014; o = np.array([x * c, x * s_, z]); w = aw(np.zeros((1, 3)), np.array([x / L]), np.array([float(j)])); w = {k: float(v[0]) for k, v in w.items() if v[0] > .001}; parts.append(Patch(f"Horn{j}{i}", sweep([tuple(o), tuple(o + [0, 0, h * .35]), tuple(o + [0, 0, h * .8]), tuple(o + [0, 0, h]), tuple(o + [0, 0, h * 1.01])], [r, r * .72, r * .36, r * .14, .001], [r, r * .72, r * .36, r * .14, .001]), (4, 8), (.16, .24), horn_paint, (lambda w: lambda P, u, v: {k: np.full_like(u, x) for k, x in w.items()})(w), share="horn", lods=(0, 1) if i < 4 else (0,), least=(3, 5)))
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; n, A = {"Swim": (1, 1), "Turn": (1, .6), "Chase": (1, 1.5), "Eat": (1, .4), "Happy": (1, 1), "Hungry": (1, .5), "Weak": (1, .2), "Refuse": (1, .6), "Rest": (1, .25)}[nm]
        for j in range(5):
            a = TAU * j / 5; ax = lift((cos(a), sin(a))); z = np.array([0, 0, 1.0]); ph = w * n - j * TAU / 5 * 2; b = [0, 0, 0]
            for i in range(3): p[f"a{j}_{i}"] = tuple(ax * A * (2, 4, 6)[i] * sin(ph - .8 * i) + z * A * (2.5, 4, 6)[i] * sin(ph * 1 + 1.1 - .7 * i))
            if nm == "Eat": g = sin(pi * t) ** .5; [p.__setitem__(f"a{j}_{i}", tuple(ax * g * ((-13, -15, -14)[i] + 3 * sin(w * 3 + j)))) for i in range(3)]
            if nm == "Happy": g = sin(pi * t) ** .6; [p.__setitem__(f"a{j}_{i}", tuple(ax * g * ((9, 15, 19)[i] + 9 * sin(w * 3 - j * 1.26 - .5 * i)) + z * g * 6 * sin(w * 2 - .6 * i))) for i in range(3)]
            if nm == "Refuse": g = sin(pi * t) ** .6; [p.__setitem__(f"a{j}_{i}", tuple(z * g * 10 * sin(w * 2.5 - .5 * i) + ax * 5 * g)) for i in range(3)]
            if nm in ("Hungry", "Weak"): [p.__setitem__(f"a{j}_{i}", tuple(ax * ((2, 6, 12)[i] * (1 if nm == "Hungry" else 1.6) + 2 * sin(ph)))) for i in range(3)]
        if nm == "Eat": p["root"] = (0, 0, 0, 0, 0, .07 * sin(pi * t) ** .5)
        if nm in ("Hungry", "Weak"): s.update(thin=.9 if nm == "Hungry" else 1, pale=.22 if nm == "Hungry" else .6)
        return p, s
    rig = {f"a{j}_{i}": ((L * (.24, .48, .72)[i] * cos(TAU * j / 5), L * (.24, .48, .72)[i] * sin(TAU * j / 5), .03), f"a{j}_{i - 1}" if i else "body") for j in range(5) for i in range(3)}
    def flat(k): return lambda P, p, u, v: P if p is None else np.stack([P[:, 0], P[:, 1], P[:, 2] * k], 1)
    return dict(name="Seastar", parts=parts, rig=rig, mouth=(.0, 0, -.02), clips={**STD, "Swim": (72, True), "Chase": (36, True), "Rest": (96, True), "Hungry": (60, True), "Weak": (72, True), "Happy": (60, False)}, act=act, morph=dict(thin=flat(.72), puff=flat(1.2)), icon=2.3, icon_z=0)


def make(n): return dict(Squid=squid, Prawn=prawn, Crab=crab, Seastar=seastar)[n]()

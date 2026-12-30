"""Số đo, hoa văn, xương và động tác của năm sinh vật không có dáng cá, dùng với creature.py. Đơn vị: thân dài khoảng 2."""
import math
import numpy as np
from paintkit import *
from creature import Patch, TAU, ang, chain, flip, solo, sweep, table, tri, unit
sin, cos, pi = math.sin, math.cos, math.pi
def key(t, pts):
    """Giá trị tại t của bảng khung hình [(t, giá trị)], đi êm giữa các mốc."""
    return float(table(np.array([t]), pts)[0])
def both(pose, bone, r):
    """Đặt cùng một động tác cho hai bên trái phải, đối xứng nhau."""
    pose[bone + "_L"] = tuple(r); pose[bone + "_R"] = (-r[0], r[1], -r[2]) + ((r[3], -r[4], r[5]) if len(r) > 3 else ())
def tint(col, k): return col * (1 + k)[..., None]
EAT = [(0, 0), (.12, .25), (.20, 1.1), (.27, .9), (.32, 0), (.40, .4), (.47, 0), (.55, .36), (.62, 0), (.7, .25), (.76, 0), (1, 0)]
STD = dict(Swim=(48, True), Turn=(18, False), Chase=(24, True), Eat=(40, False), Happy=(48, False), Hungry=(48, True), Weak=(60, True), Refuse=(40, False))


# ================================================================ rùa biển
def turtle():
    Wt = [(.52, 0), (.49, .13), (.42, .26), (.28, .39), (.08, .465), (-.12, .47), (-.32, .39), (-.48, .26), (-.60, .12), (-.66, 0)]
    def base(u, v, inset=1.0):
        x = -.07 + .59 * np.cos(pi * u); s = np.sin((v - .5) * pi); w = table(x, Wt); back = sstep(-.25, -.55, x); y = s * w * inset * (1 + .02 * back * np.abs(np.sin(x * 34))); return x, y, s, w
    def shell(u, v): x, y, s, w = base(u, v); h = table(x, [(.52, 0), (.44, .085), (.28, .165), (.05, .215), (-.2, .195), (-.42, .115), (-.58, .035), (-.66, 0)]); keel = .012 * np.exp(-(y / .035) ** 2) * sstep(0, .1, h); return np.stack([x, y, -.035 - .03 * np.abs(s) ** 3 + h * np.maximum(1 - np.abs(s) ** 2.3, 0) ** .72 + keel], -1)
    def belly(u, v): x, y, s, w = base(u, v); d = table(x, [(.52, 0), (.42, .07), (.2, .115), (-.1, .12), (-.4, .09), (-.58, .03), (-.66, 0)]); return np.stack([x, y, -.035 - .03 * np.abs(s) ** 3 - d * np.maximum(1 - np.abs(s) ** 5, 0) ** .8], -1)
    SEED = np.array([(.385, 0), (.205, 0), (.0, 0), (-.205, 0), (-.405, 0)] + [(x, y * s) for x, y in ((.30, .265), (.10, .30), (-.11, .30), (-.31, .245)) for s in (1, -1)])
    def scutes(q):
        """Mảng mai gần nhất: khoảng cách tới đường ghép, tâm mảng, có phải mảng viền không."""
        d = np.stack([np.hypot((q.X - a) * 1.02, (q.Y - b) * (.92 if b == 0 else 1.0)) - (0 if b else .012) for a, b in SEED]); i = d.argsort(0); d1 = np.take_along_axis(d, i[:1], 0)[0]; d2 = np.take_along_axis(d, i[1:2], 0)[0]; c = SEED[i[0]]; rho = np.sqrt(((q.X + .07) / .59) ** 2 + (q.Y / .475) ** 2); an = np.arctan2(q.Y / .475, (q.X + .07) / .59); m = sstep(.845, .853, rho); seam = np.minimum((d2 - d1) * .5, np.abs(rho - .85) * .5); f = (an / TAU * 26) % 1; seam = seam * (1 - m) + m * np.minimum(np.minimum(f, 1 - f) * .115, np.abs(rho - .85) * .5); return seam, c, i[0] + (m > .5) * (20 + np.floor(an / TAU * 26)), m, an, rho
    def paint_shell(q):
        seam, c, who, m, an, rho = scutes(q); n = fbm(q.X * 9, q.Y * 9, 4, 3); dx, dy = q.X - c[..., 0] + .055, q.Y - c[..., 1] * .93; a, r = np.arctan2(dy, dx), np.hypot(dx, dy); ray = fbm(a * 5.2 + who * 3.7, r * 5 + who, 4, 7) * (1 - m) + m * fbm(an * 34, rho * 9, 3, 9); tone = (np.sin(who * 12.9) * .5 + .5)
        col = grad(ray + .10 * (n - .5) + .05 * (tone - .5), [(.24, "#1c1109"), (.40, "#3f260f"), (.50, "#74481a"), (.60, "#a87530"), (.74, "#d6ab5a")]); g = sstep(.012, .003, seam); col = mix(col, hexc("#c9b27c"), g * .62); col = mix(col, hexc("#1b140c"), sstep(.004, .0012, seam) * .7); alg = sstep(.55, .75, fbm(q.X * 5 + 3, q.Y * 5, 4, 21)); col = mix(col, hexc("#4c5a2c"), alg * .30); ring = .5 + .5 * np.sin(np.minimum(seam, .09) * 420); h = -.010 * sstep(.012, .0, seam) + .0012 * ring * sstep(.07, .02, seam) + .0025 * (fbm(q.X * 40, q.Y * 40, 3, 5) - .5); return np.clip(tint(col, .22 * (n - .5)), 0, 1), np.ones_like(n), .60 - .22 * alg - .12 * g, h
    def paint_belly(q):
        n = fbm(q.X * 8, q.Y * 8, 4, 31); seam = np.minimum(np.abs(q.Y), np.abs((q.X * 6.2 + .3) % 1 - .5) / 6.2 + (np.abs(q.Y) > .30) * .1); edge_ = np.abs(np.abs(q.Y) - .30 * np.sqrt(np.maximum(1 - ((q.X + .07) / .6) ** 2, 0))); seam = np.minimum(seam, edge_); col = grad(n, [(.3, "#cbb46c"), (.55, "#e7d797"), (.75, "#f3e9bd")]); col = mix(col, hexc("#8d7a43"), sstep(.010, .002, seam) * .75); return col, np.ones_like(n), .42 + 0 * n, -.006 * sstep(.010, 0, seam)
    def scaled(q, k, dark=("#2a2015", "#4b3a22"), line="#cdbb8a", under="#dccb96", seed=3, top=None):
        """Da vảy to viền nhạt trên nền sẫm, mặt dưới vàng nhạt."""
        d, d2, r = cells(q.u * q.w * k, q.v * q.h * k, seed, .72); e = d2 - d; n = fbm(q.u * q.w * 9, q.v * q.h * 9, 3, seed); t = sstep(-.35, .25, q.N[..., 2]) if top is None else top; col = mix(hexc(dark[0]), hexc(dark[1]), np.clip(r * .7 + .6 * (n - .3), 0, 1)); col = mix(hexc(line), col, sstep(.05, .20, e)); low = mix(hexc(under), hexc("#a98f58"), (1 - sstep(.05, .16, e)) * .7); low = mix(low, col, sstep(.72, .9, r) * .55); return tint(mix(low, col, t), .25 * (n - .5)), .46 + .1 * sstep(.05, .2, e), .0055 * sstep(.03, .22, e) + .001 * n
    head = sweep([(.28, -.02), (.40, .0), (.52, .025), (.62, .048), (.71, .060), (.80, .052), (.875, .028), (.925, .002), (.940, -.012)], [.06, .098, .100, .116, .124, .110, .078, .040, .006], [.10, .125, .108, .112, .110, .088, .056, .026, .004]); SLIT = 76 / 360
    def headf(u, v):
        P = head(u, v); th = np.minimum(v, 1 - v); g = np.exp(-((th - SLIT) / .012) ** 2) * sstep(.70, .80, P[..., 0]); a = head.at; return np.stack([P[..., 0] - .055 * g, P[..., 1] * (1 - .35 * g), P[..., 2] + .012 * g], -1)
    vs = lambda l: np.unique(np.concatenate([a if s else 1 - a for a in ([np.linspace(0, SLIT - .016, (8, 5, 3)[l]), np.linspace(SLIT + .016, .5, (11, 6, 4)[l]), [SLIT]] if l < 2 else [np.linspace(0, .5, 6)]) for s in (0, 1) for a in [np.asarray(a)]]))
    def paint_head(q):
        th = np.minimum(q.v, 1 - q.v); col, g, h = scaled(q, 13, seed=11, top=sstep(.17, .25, th)); beak = sstep(.80, .86, q.X + .06 * (th - .2)); n = fbm(q.u * 30, q.v * 30, 3, 2); col = mix(col, grad(th + .1 * (n - .5), [(.1, "#d8c48a"), (.25, "#a98a50"), (.42, "#54401f")]), beak); h = h * (1 - beak) - .008 * np.exp(-((th - SLIT) / .012) ** 2) * sstep(.70, .76, q.X); lip = np.exp(-((th - SLIT) / .011) ** 2) * sstep(.71, .79, q.X); col = mix(col, hexc("#3a1512"), lip * .95); nos = np.hypot((q.X - .905) * 1.0, (np.abs(q.Y) - .018)) * (th > .3) + (th <= .3); col = mix(col, hexc("#140c06"), 1 - sstep(.006, .011, nos)); e = np.hypot(q.X - .765, q.Z - .078); col = mix(col, hexc("#1a120a"), sstep(.052, .040, e) * .9); h = h + .010 * np.exp(-((e - .050) / .010) ** 2); nk = 1 - sstep(.42, .56, q.X); wr = np.sin(q.X * 130 + 6 * n) * nk; col = mix(col, mix(hexc("#8c7a50"), hexc("#d3c290"), 1 - sstep(.1, .3, th)), nk * .75); return np.clip(tint(col, .06 * wr), 0, 1), np.ones_like(n), g + .15 * beak, h * (1 - nk) + .004 * wr
    F = [(.30, .27, -.045), (.36, .40, -.045), (.35, .57, -.045), (.27, .76, -.05), (.13, .93, -.055), (-.05, 1.07, -.06), (-.20, 1.15, -.065), (-.235, 1.165, -.065)]; flp = sweep(F, [.06, .100, .125, .118, .092, .060, .024, .004], [.050, .044, .036, .027, .019, .012, .006, .003], up=(0, 0, 1)); G = [(-.44, .17, -.05), (-.49, .26, -.05), (-.57, .35, -.055), (-.68, .435, -.06), (-.78, .49, -.065), (-.845, .515, -.065), (-.855, .52, -.065)]; rear = sweep(G, [.04, .068, .090, .100, .082, .036, .006], [.038, .032, .024, .017, .011, .006, .003], up=(0, 0, 1))
    def paint_flip(q):
        lead = bell(np.minimum(np.abs(q.v - .5), 1), 0, .10); col, g, h = scaled(q, 11, seed=5, top=sstep(-.2, .2, q.N[..., 2])); rim = 1 - sstep(.0, .07, np.minimum(np.abs(q.v - .5), np.minimum(q.v, 1 - q.v))); return mix(col, hexc("#d5c594"), rim * .35 * (q.u > .1)), np.ones_like(q.u), g, h
    tail = sweep([(-.58, -.045), (-.68, -.055), (-.80, -.075), (-.81, -.076)], [.045, .032, .008, .002], [.05, .035, .008, .002])
    fw = chain(["flip1_L", "flip2_L", "flip3_L"], [0, .30, .62], .8); rw = chain(["rear1_L", "rear2_L"], [0, .5], .8)
    f1 = Patch("Flip_L", flp, (22, 14), (1.35, .62), paint_flip, fw); r1 = Patch("Rear_L", rear, (12, 12), (.55, .5), paint_flip, rw)
    parts = [Patch("Shell", shell, (40, 30), (1.35, 1.12), paint_shell, solo("body")), Patch("Belly", belly, (24, 18), (.9, .7), paint_belly, solo("body")), Patch("Head", headf, (30, 0), (.95, .85), paint_head, chain(["body", "neck", "head"], [0, .22, .48], .7), vs=vs), f1, flip(f1), r1, flip(r1), Patch("Tail", tail, (5, 8), (.2, .2), paint_flip, solo("body"))]
    def jaw(P, p, u, v):
        if p is None or p.name != "Head": return P
        th = np.minimum(v, 1 - v); x, z = P[:, 0] - .70, P[:, 2] - .02; k = math.radians(27) * sstep(SLIT + .004, SLIT - .006, th) * sstep(-.02, .06, x); up = math.radians(7) * sstep(SLIT - .004, SLIT + .006, th) * sstep(-.02, .10, x); a = k - up; q = P.copy(); q[:, 0] += x * np.cos(a) + z * np.sin(a) - x; q[:, 2] += z * np.cos(a) - x * np.sin(a) - z; return q
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; amp, rate, tilt = {"Swim": (1, 1, 0), "Glide": (.18, 1, 0), "Chase": (1.15, 1, -2), "Hungry": (.6, 1, 4), "Weak": (.35, 1, 7), "Turn": (.7, 1, 0), "Eat": (.35, 2, 0), "Happy": (1.0, 2, 0), "Refuse": (.4, 1, 0)}[nm]; q = w * rate
        env = 1 if STDL(nm) else sin(pi * min(1, t * 6, (1 - t) * 6) / 2); f = sin(q); d = lambda ph: sin(q - ph); lift = 6 + 38 * amp * f * (env if not STDL(nm) else 1)
        both(p, "flip1", (lift, 20 * amp * cos(q), -8 + 14 * amp * d(.5))); both(p, "flip2", (22 * amp * d(.75), 9 * amp * cos(q - .6), 6 * amp * d(.8))); both(p, "flip3", (20 * amp * d(1.35), 0, 5 * amp * d(1.2))); r = 14 * amp * sin(q * 1 + .8); both(p, "rear1", (r * .5, 0, 8 + r)); both(p, "rear2", (r * .4, 0, r * .6)); p["root"] = (0, tilt - 2.2 * amp * cos(q), 0, .02 * amp * sin(q - .6), 0, -.035 * amp * sin(q - .3)); p["neck"] = (0, -tilt * .5 + 2 * amp * cos(q), 3 * sin(q * .5) if nm in ("Turn",) else 0); p["head"] = (0, 1.5 * amp * cos(q - .5), 0)
        if nm == "Chase": s["mouth_open"] = .35 + .1 * sin(w); p["neck"] = (0, -4, 0, .03, 0, 0)
        if nm == "Eat": s["mouth_open"] = key(t, EAT); p["neck"] = (0, key(t, [(0, 0), (.12, -9), (.22, 10), (.35, 0), (1, 0)]), 0, key(t, [(0, 0), (.12, -.05), (.22, .10), (.4, 0), (1, 0)]), 0, 0); p["head"] = (0, 0, 7 * sin(w * 4) * sin(pi * t))
        if nm == "Happy": p["root"] = (key(t, [(0, 0), (.2, 16), (.45, -18), (.7, 14), (1, 0)]), key(t, [(0, 0), (.25, -14), (.6, 8), (1, 0)]), 0, 0, 0, key(t, [(0, 0), (.3, .12), (.7, .05), (1, 0)])); p["head"] = (0, -8 * sin(pi * t), 8 * sin(w * 2)); s["mouth_open"] = .35 * max(0, sin(w * 2)) * sin(pi * t)
        if nm in ("Hungry", "Weak"): p["neck"] = (0, 10 if nm == "Hungry" else 18, 4 * sin(w)); s.update(thin=.9 if nm == "Hungry" else 1.0, pale=.22 if nm == "Hungry" else .6, mouth_open=.12 + .1 * sin(w) if nm == "Weak" else 0)
        if nm == "Refuse": p["neck"] = (0, -4 * sin(pi * t), 24 * sin(w * 2.5) * sin(pi * t) ** .6); p["head"] = (0, 0, 14 * sin(w * 2.5 - .4) * sin(pi * t) ** .6)
        if nm == "Turn": p["root"] = (-14 * sin(pi * t), 0, 0); p["neck"] = (0, 0, -16 * sin(pi * t))
        return p, s
    rig = dict(neck=((.40, 0, 0), "body"), head=((.60, 0, .04), "neck"), tail=((-.6, 0, -.05), "body"))
    for s, k in (("L", 1), ("R", -1)): rig.update({f"flip1_{s}": ((.32, .30 * k, -.045), "body"), f"flip2_{s}": ((.33, .62 * k, -.045), f"flip1_{s}"), f"flip3_{s}": ((.10, .95 * k, -.055), f"flip2_{s}"), f"rear1_{s}": ((-.46, .20 * k, -.05), "body"), f"rear2_{s}": ((-.62, .39 * k, -.058), f"rear1_{s}")})
    ey = [dict(c=np.array([.765, s * .081, .078]), n=np.array([.25, s, .15]), g=unit(np.array([.35, s, .12])), r=.036, vis=62, bone="head") for s in (1, -1)]
    return dict(name="Turtle", parts=parts, rig=rig, eyes=ey, iris=dict(pupil=.62, iris=[(0, "#060606"), (.62, "#17110a"), (.8, "#5a4524"), (1, "#2a1f10")], rim="#120c06", metal=.1), mouth=(.92, 0, -.02), clips={**STD, "Swim": (56, True), "Glide": (72, True), "Chase": (34, True), "Hungry": (66, True), "Weak": (84, True), "Happy": (60, False)}, act=act, morph=dict(mouth_open=jaw), icon=2.35, icon_z=-.1)
def STDL(nm): return nm in ("Swim", "Chase", "Hungry", "Weak", "Glide", "Hold", "Rest", "Jet")


# ================================================================ cá đuối chấm xanh
def ray():
    Wt = [(.80, 0), (.785, .10), (.74, .215), (.64, .36), (.48, .49), (.26, .60), (.02, .655), (-.20, .625), (-.38, .51), (-.50, .33), (-.565, .15), (-.585, 0)]; Bt = [(.80, 0), (.70, .030), (.56, .075), (.40, .125), (.20, .160), (-.05, .150), (-.30, .105), (-.50, .065), (-.585, .05)]
    def base(u, v): x = .1075 + .6925 * np.cos(pi * u); s = np.sin((v - .5) * pi); return x, s * table(x, Wt), s
    def top(u, v): x, y, s = base(u, v); e = np.maximum(1 - s ** 2, 0) ** .6; eye = .050 * np.exp(-((x - .365) ** 2 * .7 + (np.abs(y) - .128) ** 2) / .060 ** 2); return np.stack([x, y, e * (.028 + table(x, Bt) * (np.exp(-(y / .21) ** 2) * .85 + .15 * np.exp(-(y / .42) ** 2))) + eye], -1)
    def under(u, v): x, y, s = base(u, v); e = np.maximum(1 - s ** 2, 0) ** .6; return np.stack([x, y, -e * (.012 + .34 * table(x, Bt) * np.exp(-(y / .24) ** 2))], -1)
    def paint_top(q):
        n = fbm(q.X * 7, q.Y * 7, 5, 4); f = fbm(q.X * 30, q.Y * 30, 3, 6); col = grad(n + .25 * np.hypot(q.X - .05, q.Y) - .10, [(.25, "#6b5128"), (.45, "#94733a"), (.62, "#b3924e"), (.85, "#c9ac68")]); col = tint(col, .28 * (f - .5)); R = np.hypot((q.X - .08) / .68, q.Y / .64); d, _, r = cells(q.X * 7.6 + .2 * n, q.Y * 7.6, 12, .70); rad = (.17 + .20 * r) * (1 - .35 * sstep(.6, 1, R)); spot = 1 - sstep(rad - .05, rad + .04, d); clear = sstep(.050, .085, np.hypot(q.X - .37, np.abs(q.Y) - .135)); spot = spot * clear; col = mix(col, hexc("#3f3015"), (1 - sstep(rad + .03, rad + .16, d)) * .6 * clear); col = mix(col, mix(hexc("#1f6fd6"), hexc("#58b4ff"), sstep(rad, 0, d)), spot); sp = np.hypot(q.X - .285, (np.abs(q.Y) - .150) * 1.3); col = mix(col, hexc("#1c140a"), 1 - sstep(.020, .036, sp)); col = mix(col, hexc("#cdb887"), sstep(.94, 1.0, R) * .5); return np.clip(col, 0, 1), np.ones_like(n), .56 + .1 * spot, .004 * f + .003 * spot - .012 * (1 - sstep(.020, .036, sp)) + .004 * bell(q.Y, 0, .02) * np.abs(np.sin(q.X * 70))
    def paint_under(q):
        n = fbm(q.X * 7, q.Y * 7, 4, 14); y = np.abs(q.Y); col = grad(n, [(.3, "#d8cfc0"), (.6, "#efe9dd"), (.8, "#f7f3ea")]); R = np.hypot((q.X - .08) / .68, q.Y / .64); col = mix(col, hexc("#9c8452"), sstep(.86, .98, R + .06 * (n - .5)) * .8); h = 0 * n; mouth = bell(q.X - .52 + .5 * q.Y ** 2 * 4, 0, .010) * sstep(.10, .085, y); col = mix(col, hexc("#7a4a44"), mouth * .9); h -= .01 * mouth; nos = bell(np.hypot(q.X - .585, y - .062), 0, .015); col = mix(col, hexc("#8a5f56"), nos * .8)
        for i in range(5): g = bell(q.X - (.34 - .062 * i) - .25 * (y - .17 + .010 * i), 0, .0065) * bell(y, .175 - .010 * i, .035); col = mix(col, hexc("#8a6a60"), g * .85); h -= .008 * g
        return col, np.ones_like(n), .5 + 0 * n, h
    tail = sweep([(-.50, .035), (-.70, .030), (-.95, .022), (-1.25, .012), (-1.55, .004), (-1.80, .0)], [.052, .036, .026, .018, .011, .003], [.066, .044, .030, .020, .010, .002]); fold = sweep([(-1.28, .0), (-1.45, -.012), (-1.65, -.010), (-1.82, 0)], [.006, .034, .028, .002], [.003, .003, .003, .001])
    def paint_tail(q): n = fbm(q.X * 12, q.v * 9, 3, 5); side = bell(np.abs(np.abs(q.v - .5) - .25), 0, .055); col = grad(n, [(.3, "#6e5530"), (.7, "#a98a4c")]); col = mix(col, hexc("#2d86e6"), side * sstep(-.55, -.62, q.X) * .9); return col, np.ones_like(n), .55 + 0 * n, .004 * n
    def paint_fold(q): n = fbm(q.X * 12, q.v * 4, 3, 6); return mix(hexc("#4a3a22"), hexc("#2f80d8"), sstep(.45, .6, n)), np.full_like(n, .92), .5 + 0 * n, 0 * n
    pel = sweep([(-.40, .10, .0), (-.52, .155, .0), (-.64, .19, .0), (-.74, .20, .0), (-.76, .20, 0)], [.05, .075, .070, .035, .005], [.030, .018, .011, .006, .002], up=(0, 0, 1)); XS = [.58, .32, .06, -.20, -.44]
    def wing(P, u, v):
        x, y = P[..., 0], np.abs(P[..., 1]); s = np.where(P[..., 1] >= 0, 1, 0); hat = np.stack([np.interp(x, sorted(XS), np.eye(5)[::-1][:, i] if False else [1.0 if XS[4 - j] == XS[i] else 0.0 for j in range(5)]) for i in range(5)]); hat = hat ** 2 * (3 - 2 * hat); hat /= hat.sum(0); a = sstep(.10, .36, y); b = sstep(.33, .62, y); w = {"body": 1 - a}
        for i in range(5):
            for j, k in (("L", s), ("R", 1 - s)): w[f"w{i}_{j}"] = hat[i] * (a - b * a) * k; w[f"v{i}_{j}"] = hat[i] * a * b * k
        return w
    tn = [f"t{i}" for i in range(6)]; tw = chain(["body", *tn], [0, .06, .22, .38, .54, .70, .85], .8); pv = Patch("Pelvic_L", pel, (8, 10), (.36, .3), paint_tail_like(paint_top), solo("body"))
    parts = [Patch("Under", under, (26, 26), (.95, .9), paint_under, wing), Patch("Top", top, (40, 40), (1.5, 1.42), paint_top, wing), Patch("Tail", tail, (26, 8), (1.2, .24), paint_tail, tw), Patch("Fold", fold, (8, 4), (.4, .1), paint_fold, lambda P, u, v: {"t4": 1 - u, "t5": u}), pv, flip(pv)]
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; A, c, B = {"Swim": (17, 1, 2), "Turn": (15, 1, 0), "Chase": (24, 1, 0), "Eat": (9, 2, 0), "Happy": (24, 2, 3), "Hungry": (11, 1, 0), "Weak": (6, 1, -6), "Refuse": (8, 2, 0), "Rest": (1.3, 1, -1)}[nm]; q = w * c; e = 1 if STDL(nm) else min(1, 6 * t, 6 * (1 - t))
        for i in range(5): f = [.55, .85, 1.0, 1.0, .8][i]; both(p, f"w{i}", (B + A * f * e * sin(q - i * .95), 0, 0)); both(p, f"v{i}", (A * 1.15 * f * e * sin(q - .85 - i * .95), 0, 0))
        k = {"Rest": .2, "Weak": .5}.get(nm, 1)
        for i in range(6): p[f"t{i}"] = (0, 1.5 * sin(q - i * .5) * k, 5 * k * (1 + .25 * i) * sin(w - i * .75))
        p["root"] = (0, 2.0 * cos(q) * min(1, A / 17), 0, 0, 0, .025 * sin(q - .4) * min(1, A / 17))
        if nm == "Eat": p["root"] = (0, key(t, [(0, 0), (.15, -6), (.24, 14), (.4, 7), (.75, 7), (1, 0)]), 0, key(t, [(0, 0), (.15, -.06), (.24, .12), (.5, .03), (1, 0)]), 0, .02 * sin(w * 5) * sin(pi * t))
        if nm == "Happy": p["root"] = (key(t, [(0, 0), (.2, 20), (.5, -22), (.8, 14), (1, 0)]), key(t, [(0, 0), (.3, -12), (.7, 8), (1, 0)]), 0, 0, 0, key(t, [(0, 0), (.35, .16), (1, 0)]))
        if nm == "Refuse": p["root"] = (0, 0, 14 * sin(w * 2.5) * sin(pi * t))
        if nm == "Turn": p["root"] = (-24 * sin(pi * t), 0, 0)
        if nm in ("Hungry", "Weak"): s.update(thin=.9 if nm == "Hungry" else 1, pale=.22 if nm == "Hungry" else .6); p["root"] = (6 * sin(w) if nm == "Weak" else 0, 4, 0, 0, 0, -.03 + .02 * sin(q))
        return p, s
    rig = {}
    for s, k in (("L", 1), ("R", -1)):
        for i, x in enumerate(XS): rig[f"w{i}_{s}"] = ((x, .17 * k, .01), "body"); rig[f"v{i}_{s}"] = ((x, .43 * k, .0), f"w{i}_{s}")
    for i in range(6): rig[f"t{i}"] = ((-.52 - .21 * i, 0, .03 - .005 * i), f"t{i - 1}" if i else "body")
    ey = [dict(c=np.array([.372, s * .150, .152]), n=np.array([.2, s, .4]), g=unit(np.array([.28, s, .30])), r=.036, vis=58) for s in (1, -1)]
    def thin(P, p, u, v): q = P.copy(); w = np.exp(-(P[:, 1] / .2) ** 2) * sstep(-.5, -.2, P[:, 0]) * (1 - sstep(.15, .45, P[:, 0])); q[:, 2] *= 1 - .30 * w; return q
    def puff(P, p, u, v): q = P.copy(); w = np.exp(-(P[:, 1] / .25) ** 2) * sstep(-.5, -.2, P[:, 0]) * (1 - sstep(.3, .6, P[:, 0])); q[:, 2] *= 1 + .30 * w; return q
    return dict(name="Ray", parts=parts, rig=rig, eyes=ey, iris=dict(pupil=.45, iris=[(0, "#060606"), (.45, "#e8c14a"), (.7, "#a77c26"), (1, "#3a2a10")], rim="#1a1208", metal=.3), mouth=(.70, 0, -.02), clips={**STD, "Swim": (36, True), "Chase": (18, True), "Hungry": (52, True), "Weak": (72, True), "Rest": (72, True)}, act=act, morph=dict(thin=thin, puff=puff), icon=2.9)
def paint_tail_like(f): return f


# ================================================================ cá ngựa
def seahorse():
    C = [(-.030, .80), (-.045, .66), (-.080, .53), (-.075, .37), (-.020, .20), (.010, .02), (-.030, -.15), (-.105, -.30), (-.165, -.45), (-.185, -.60), (-.150, -.75), (-.050, -.85), (.075, -.855), (.160, -.775), (.150, -.670), (.070, -.630), (.015, -.680), (.040, -.735), (.062, -.735)]
    ra = [.085, .098, .108, .150, .205, .220, .170, .112, .084, .070, .059, .050, .042, .035, .029, .023, .017, .010, .004]; rb = [.070, .078, .086, .108, .138, .146, .118, .088, .070, .060, .052, .044, .037, .031, .026, .020, .015, .009, .003]
    raw = sweep(C, ra, rb); s = np.linspace(0, 1, 400); z = raw(s, 0 * s); UT = .41; N1, N2 = 11, 44
    phase = lambda u: np.interp(u, [0, .075, UT, 1], [-2, 0, N1, N2 + 1]); inv = lambda k: np.interp(k, [-2, 0, N1, N2 + 1], [0, .075, UT, 1])
    def ridge(th, u):
        t = sstep(UT - .06, UT + .05, u); a = np.max([np.exp(-(ang(th, c) / math.radians(13)) ** 2) for c in (28, -28, 88, -88, 138, -138, 180)], 0); b = np.max([np.exp(-(ang(th, c) / math.radians(20)) ** 2) for c in (45, -45, 135, -135)], 0); return a * (1 - t) + b * t
    def ring(u): f = phase(u) % 1; return np.exp(-((f - .5) / .17) ** 2) * sstep(.05, .10, u) * (1 - sstep(.90, .97, u))
    body = sweep(C, ra, rb, shape=lambda th, u: .93 + .10 * ridge(th, u) + ring(u) * (.045 + .19 * ridge(th, u) ** 2))
    def skin(q, extra=0):
        n = tri(q, lambda x, y: fbm(x, y, 4, 5), 7); f = tri(q, lambda x, y: fbm(x, y, 3, 8), 30); col = grad(n + extra, [(.25, "#7a3f12"), (.42, "#bf7a1f"), (.56, "#e3a62f"), (.75, "#f4cf66")]); return tint(col, .3 * (f - .5)), n, f
    def paint_body(q):
        th = TAU * q.v; k, r = ridge(th, q.u), ring(q.u); col, n, f = skin(q, .02); col = mix(col, hexc("#fbe39a"), np.clip(k * .35 + r * .30, 0, 1) * .8); col = mix(col, hexc("#5a2c0d"), (1 - r) * (1 - k) * .38); front = sstep(110, 180, np.degrees(ang(th, 0))) * (1 - sstep(UT - .1, UT, q.u)); col = mix(col, hexc("#f2d798"), front * .45); d, _, w = tri3(q, 16, 9); col = mix(col, hexc("#fff3cf"), (1 - sstep(.12, .22, d)) * (w > .62) * .75); saddle = sstep(.60, .72, tri(q, lambda x, y: fbm(x, y, 3, 19), 3.2)); col = mix(col, hexc("#6b3410"), saddle * .5); return np.clip(col, 0, 1), np.ones_like(n), .46 + .12 * k, .010 * r * (.4 + k) + .0035 * f + .004 * k
    head = sweep([(-.135, .815), (-.115, .82), (-.055, .822), (.030, .808), (.110, .782), (.185, .752), (.270, .725), (.370, .698), (.450, .678), (.490, .668), (.497, .666), (.470, .672)], [.010, .072, .118, .124, .098, .062, .044, .038, .043, .047, .034, .012], [.008, .050, .083, .090, .074, .050, .037, .033, .037, .040, .026, .008])
    def paint_head(q):
        th = np.degrees(ang(TAU * q.v, 180)); col, n, f = skin(q, .04); lines = sstep(.35, .75, np.sin(q.X * 48 + 9 * q.Z + 5 * n)) * (np.abs(q.X - .3) < .24) * .45; col = mix(col, hexc("#7d3f12"), lines); g = bell(np.hypot(q.X + .015, q.Z - .765), .070, .012) * (q.X < .03); col = mix(col, hexc("#7d3f12"), g * .6); e = np.hypot(q.X - .070, q.Z - .822); star = np.exp(-((np.abs(np.sin(np.arctan2(q.Z - .822, q.X - .070) * 4))) / .4) ** 2) * bell(e, .075, .024); col = mix(col, hexc("#8c4a16"), star * .7); col = mix(col, hexc("#4a240c"), sstep(.058, .046, e) * .8); lip = sstep(.478, .490, q.X); col = mix(col, hexc("#8a3f1c"), lip * .8); return np.clip(col, 0, 1), np.ones_like(n), .48 + 0 * n, .004 * f + .008 * bell(e, .056, .010) - .006 * g
    crown = sweep([(-.052, .905), (-.062, .940), (-.074, .968), (-.086, .992), (-.084, .972)], [.052, .040, .036, .046, .010], [.044, .032, .030, .040, .008], shape=lambda th, u: 1 + .42 * sstep(.45, .85, u) * np.cos(5 * th)); spike = lambda a, b, r: sweep([a, tuple((np.array(a) * .4 + np.array(b) * .6)), b], [r, r * .55, .001], [r, r * .55, .001], up=(.3, .9, .2))
    def paint_plain(q): col, n, f = skin(q, .06); return mix(col, hexc("#fbe39a"), q.u * .5), np.ones_like(n), .45 + 0 * n, .003 * f
    B = np.array([raw(np.array([x]), np.array([0.0]))[0] for x in np.linspace(.300, .405, 30)])
    def dors(u, v): o = np.stack([np.interp(u, np.linspace(0, 1, 30), B[:, k]) for k in range(3)], -1); L = .175 * np.sin(np.clip(u * .86 + .09, 0, 1) * pi) ** .55; a = math.radians(14) * (1 - 2 * u); return o + np.stack([.02 - np.cos(a) * L * v, .012 * np.sin(u * 15) * v, np.sin(a) * L * v], -1)
    def finp(n): return lambda q: (lambda r: (mix(mix(hexc("#d99a35"), hexc("#ffe4a0"), r), hexc("#8a4a14"), bell(q.v, .80, .05) * .7), np.clip(.42 + .5 * r + .4 * (1 - sstep(0, .25, q.v)), 0, .96) * (1 - sstep(.95, .995, q.v + .04 * np.abs(np.mod(q.u * n, 1) - .5))), .5 + 0 * q.u, .003 * r))(rays(q.u, q.v, n, .5, .2))
    def pec(u, v): a = np.radians(-58 + 116 * u); L = .115 * v; o = np.array([-.062, .072, .690]); return o + np.stack([-np.cos(a) * L, .55 * L, np.sin(a) * L], -1) + np.stack([0 * u, 0 * u, (u - .5) * .05], -1)
    tb = [inv(k) for k in (N1 + 1.5, 17, 23, 29, 34, 39)]; tn = [f"t{i}" for i in range(6)]; bw = chain(["neck", "chest", "body", *tn], [0, .14, .27, *tb], .7); pc = Patch("Pec_L", pec, (8, 4), (.22, .13), finp(9), solo("pec_L"), least=(4, 2))
    us = lambda l: np.unique(np.clip(inv(np.concatenate([[-2, -1.3, -.6], np.arange(0, N2 + 1.01, (1 / 3, .5, 1.5)[l])])), 0, 1)); sp = [Patch(n, spike(a, b, r), (4, 6), (.1, .08), paint_plain, solo("head"), lods=(0, 1), share="spike") for n, a, b, r in (("SpikeA_L", (.055, .070, .872), (.050, .105, .925), .016), ("SpikeB_L", (-.045, .070, .745), (-.060, .115, .715), .016), ("SpikeC", (.115, 0, .865), (.118, .001, .915), .014))]; sp += [flip(p) for p in sp[:2]]
    parts = [Patch("Body", body, (120, 22), (2.6, .75), paint_body, bw, us=us, lod=(1, .62, .38)), Patch("Head", head, (26, 18), (.75, .55), paint_head, solo("head")), Patch("Crown", crown, (7, 15), (.16, .3), paint_plain, solo("head"), lod=(1, .7, .5)), *sp, Patch("Dorsal", dors, (16, 5), (.36, .2), finp(17), lambda P, u, v: {"body": (1 - sstep(0, .5, v)), "d1": sstep(0, .5, v) * (1 - u), "d2": sstep(0, .5, v) * u}), pc, flip(pc)]
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; A = {"Swim": 1, "Chase": .8, "Hungry": .6, "Weak": .35, "Hold": .5}.get(nm, .7); fl = {"Swim": 9, "Chase": 7, "Turn": 4, "Eat": 8, "Happy": 14, "Hungry": 6, "Weak": 5, "Refuse": 8, "Hold": 10}[nm]; lean = {"Chase": 24, "Hungry": 7, "Weak": 14, "Hold": -4}.get(nm, 5); fa = {"Weak": 12, "Hold": 12}.get(nm, 24)
        p["d1"] = (0, 0, fa * sin(w * fl)); p["d2"] = (0, 0, fa * sin(w * fl - 1.6)); both(p, "pec", (0, 0, 20 * sin(w * fl + 1) * (fa / 24)))
        p["root"] = (2.5 * A * sin(w), lean + 2.5 * A * sin(w + .6), 0, 0, 0, .030 * A * sin(w)); p["chest"] = (0, -lean * .30 + 2 * A * sin(w - .4), 0); p["neck"] = (0, -lean * .35 + 2 * A * sin(w - .9), 0); p["head"] = (0, -lean * .30 + 2.5 * A * sin(w - 1.3), 0)
        for i in range(6): p[f"t{i}"] = (3 * A * sin(w - .5 * i), {"Chase": -9}.get(nm, 0) + 5 * A * sin(w - .55 * i - .6), 0)
        if nm == "Hold":
            p["root"] = (5 * sin(w), 7 * sin(w + .5), 0, .04 * sin(w + .5), 0, .012 * sin(2 * w)); p["chest"] = (0, 4 * sin(w - .5), 0)
            for i in range(6): p[f"t{i}"] = (-3 * sin(w) if i < 2 else 0, (-5 if i < 3 else 10) - (4 * sin(w) if i < 2 else 0), 0)
        if nm == "Eat": s["mouth_open"] = key(t, EAT); p["head"] = (0, key(t, [(0, 0), (.13, 13), (.21, -15), (.34, 0), (1, 0)]), 0, key(t, [(0, 0), (.13, -.03), (.21, .07), (.4, 0), (1, 0)]), 0, 0); p["root"] = (0, lean + key(t, [(0, 0), (.13, -5), (.22, 10), (.5, 0), (1, 0)]), 0)
        if nm == "Happy": p["root"] = (key(t, [(0, 0), (.2, 13), (.45, -14), (.7, 12), (1, 0)]), 5 - 9 * sin(pi * t), 22 * sin(w * 2) * sin(pi * t), 0, 0, key(t, [(0, 0), (.3, .14), (.6, .06), (.8, .12), (1, 0)])); [p.__setitem__(f"t{i}", (0, -10 * sin(pi * t) + 7 * sin(w * 2 - .5 * i) * sin(pi * t), 0)) for i in range(6)]
        if nm == "Hungry": p["head"] = (0, 14 + 2 * sin(w), 5 * sin(w)); p["neck"] = (0, 6, 0); s.update(thin=.9, pale=.22)
        if nm == "Weak": p["head"] = (0, 20 + 2 * sin(w), 0); p["neck"] = (0, 9, 0); p["root"] = (8 + 3 * sin(w), lean, 0, 0, 0, .02 * sin(w)); s.update(thin=1, pale=.6)
        if nm == "Refuse": p["head"] = (0, -4 * sin(pi * t), 26 * sin(w * 2.5) * sin(pi * t) ** .6); p["neck"] = (0, 0, 9 * sin(w * 2.5 - .5) * sin(pi * t))
        if nm == "Turn": p["root"] = (-7 * sin(pi * t), lean + 5 * sin(pi * t), 0)
        return p, s
    def thin(P, p, u, v):
        if p is None or p.name not in ("Body", "Dorsal"): return P
        q = P.copy(); w = bell(P[:, 2], .06, .22) * (P[:, 0] > -.3); q[:, 0] = np.where(P[:, 0] > -.03, -.03 + (P[:, 0] + .03) * (1 - .30 * w), P[:, 0]); q[:, 1] *= 1 - .26 * w; return q
    def puff(P, p, u, v):
        if p is None or p.name != "Body": return P
        q = P.copy(); w = bell(P[:, 2], .04, .20); q[:, 0] = np.where(P[:, 0] > -.03, -.03 + (P[:, 0] + .03) * (1 + .34 * w), P[:, 0]); q[:, 1] *= 1 + .24 * w; return q
    def jaw(P, p, u, v):
        if p is None or p.name != "Head": return P
        q = P.copy(); w = sstep(.42, .49, P[:, 0]); q[:, 1] *= 1 + .45 * w; q[:, 2] += (P[:, 2] - .668) * .55 * w; return q
    rig = dict(chest=((-.02, 0, .20), "body"), neck=((-.075, 0, .50), "chest"), head=((-.05, 0, .74), "neck"), d1=((-.19, 0, .02), "body"), d2=((-.18, 0, -.10), "body"), pec_L=((-.062, .072, .69), "head"), pec_R=((-.062, -.072, .69), "head"))
    for i in range(6): rig[f"t{i}"] = (tuple(raw.at(tb[i])), f"t{i - 1}" if i else "body")
    ey = [dict(c=np.array([.070, s * .068, .822]), n=np.array([.1, s, .05]), g=unit(np.array([.22, s, .06])), r=.044, vis=64, bone="head") for s in (1, -1)]
    return dict(name="Seahorse", parts=parts, rig=rig, eyes=ey, iris=dict(pupil=.36, iris=[(0, "#060606"), (.36, "#f3d06a"), (.6, "#c88424"), (1, "#5a2c0c")], rim="#2a1406", metal=.3), mouth=(.50, 0, .666), clips={**STD, "Hold": (72, True)}, act=act, morph=dict(thin=thin, puff=puff, mouth_open=jaw), icon=2.35, icon_z=.08)
def tri3(q, k, seed):
    """Đốm rải đều quanh khối: lấy hướng nào vuông góc với mặt nhất."""
    a = np.abs(q.N); i = a.argmax(-1); x = np.where(i == 0, q.Y, q.X) * k; y = np.where(i == 2, q.Y, q.Z) * k; return cells(x + 5, y + 9, seed, .8)


# ================================================================ sứa tím
def jelly():
    K8 = [22.5 + 45 * k for k in range(8)]
    def dome(scale, dz, lap):
        def fn(u, v): a = u * math.radians(104); th = TAU * v; r = .62 * np.maximum(np.sin(a), 0) ** .92 * scale; m = sstep(.86, 1, u); return np.stack([r * np.cos(th), r * np.sin(th), .42 * np.cos(a) * scale + .02 + dz - m * lap * np.abs(np.cos(8 * th)) ** .7], -1)
        return fn
    outer, inner = dome(1, 0, .055), dome(.88, -.015, 0)
    def paint_out(q):
        th = TAU * q.v; r = q.u; n = tri(q, lambda x, y: fbm(x, y, 4, 3), 6); d, _, w = tri3(q, 15, 6); wart = (1 - sstep(.10, .26, d)) * (w > .30) * sstep(.05, .2, r); ray = np.abs(np.cos(8 * th)) ** 6 * sstep(.45, .95, r); col = grad(r + .15 * (n - .5), [(0, "#c9a4e6"), (.45, "#b183de"), (.80, "#9a5fd0"), (1, "#d77fc6")]); col = mix(col, hexc("#ffd3f0"), wart * .8); col = mix(col, hexc("#7a3fb8"), ray * .45); rim = sstep(.93, .985, r); al = .16 + .14 * n + .42 * wart + .16 * sstep(.45, 1, r) + .22 * ray + .28 * rim; return np.clip(col, 0, 1), np.clip(al, 0, .9), .92 + 0 * n, .007 * wart + .003 * ray
    def paint_in(q):
        th = TAU * q.v; r = q.u; n = fbm(q.X * 9, q.Y * 9, 3, 8); musc = .5 + .5 * np.sin(r * 120); lobe = np.abs(np.cos(2 * th)); hs = bell(r, .30 + .13 * lobe, .045 + .02 * lobe) * sstep(.18, .5, lobe); fr = fbm(th * 9, r * 40, 3, 4); col = mix(hexc("#a874dc"), hexc("#f07fb4"), hs); return col, np.clip(.16 + .10 * musc * sstep(.5, .7, r) + hs * (.45 + .4 * fr), 0, .92), .7 + 0 * n, .003 * musc
    def arm(k):
        a0 = math.radians(45 + 90 * k)
        def fn(u, v):
            s = 2 * v - 1; w = (.050 + .085 * np.sin(np.clip(u * 1.15 + .12, 0, 1) * pi) ** .8) * (1 - .55 * u); wav = np.abs(s) ** 1.7; f = u * 1.18; tw = .9 * u + .3 * np.sin(5 * u); r = .055 + .10 * np.sin(u * 2.2); lat = s * w + .030 * wav * np.cos(TAU * 7.3 * u + 2 * np.sign(s)); nor = .060 * wav * np.sin(TAU * 6.1 * u + 1.7 * np.sign(s)) * (1 - .4 * u); c, d = np.cos(a0 + tw), np.sin(a0 + tw); return np.stack([r * math.cos(a0) + nor * c - lat * d, r * math.sin(a0) + nor * d + lat * c, .16 - f * (1 - .03 * np.sin(TAU * 7 * u) * wav)], -1)
        return fn
    def paint_arm(q): s = np.abs(2 * q.v - 1); n = fbm(q.u * 40, q.v * 6, 4, 5); fr = 1 - sstep(.90, .985, s + .10 * (fbm(q.u * 90, q.v * 0 + (q.v > .5) * 3, 3, 9) - .5)); col = mix(hexc("#e58fc4"), hexc("#fbd9ee"), sstep(.3, 1, s + .4 * (n - .5))); return col, np.clip((.50 + .35 * n + .22 * (1 - s)) * fr * (1 - .45 * sstep(.6, 1, q.u)), 0, .95), .7 + 0 * n, .004 * n
    def tent(k):
        a = math.radians(K8[k]); x, y = .592 * math.cos(a), .592 * math.sin(a); L = 1.42 + .10 * math.sin(k * 2.4); c, d = math.cos(a), math.sin(a); return sweep([(x, y, -.085), (x + .02 * c, y + .02 * d, -.085 - .3 * L), (x - .02 * c, y - .02 * d, -.085 - .65 * L), (x + .01 * c, y + .01 * d, -.085 - L)], [.0125, .010, .0075, .0025], [.0125, .010, .0075, .0025], up=(-d, c, 0))
    def paint_tent(q): b = sstep(.55, .9, .5 + .5 * np.sin(q.u * 210)); return mix(hexc("#b36fd0"), hexc("#ffc6ea"), b), np.full_like(q.u, .82), .6 + 0 * q.u, 0 * q.u
    parts = []
    for k in range(4): parts.append(Patch(f"arm{k}", arm(k), (46, 6), (1.3, .34), paint_arm, chain([f"a{k}_0", f"a{k}_1", f"a{k}_2"], [0, .33, .66], .9), glow=.35, share="arm", lod=(1, .6, .34), least=(8, 2)))
    for k in range(8): parts.append(Patch(f"tent{k}", tent(k), (22, 5), (1.2, .05), paint_tent, chain([f"t{k}_0", f"t{k}_1", f"t{k}_2"], [0, .33, .66], .9), glow=.40, share="tent", lod=(1, .6, .4), least=(6, 3)))
    parts += [Patch("Sub", inner, (18, 40), (.75, 1.3), paint_in, solo("body"), glow=.34, lod=(1, .6, .4)), Patch("Bell", outer, (24, 64), (.95, 1.7), paint_out, solo("body"), glow=lambda u, v: .20 + .30 * sstep(.8, 1, u), lod=(1, .6, .5))]
    def squeeze(P, k=1.0):
        r = np.hypot(P[:, 0], P[:, 1]); g = sstep(.44, -.02, P[:, 2]); q = P.copy(); f = 1 - .29 * k * g; q[:, 0] *= f; q[:, 1] *= f; q[:, 2] += k * (.075 - .17 * g); return q
    def pulse(P, p, u, v):
        if p is None or p.name in ("Bell", "Sub"): return squeeze(P)
        if p.name[0] == "t": a = math.radians(K8[int(p.name[4:])]); o = np.array([[.592 * math.cos(a), .592 * math.sin(a), -.085]]); return P + (squeeze(o) - o)
        return P + np.array([0, 0, .03])
    def beat(t): return key(t % 1, [(0, 0), (.10, .35), (.24, 1), (.34, .92), (.60, .30), (.80, .02), (1, 0)])
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; n, A = {"Swim": (1, 1), "Chase": (1, 1.1), "Turn": (0, .5), "Eat": (1, .8), "Happy": (2, 1), "Hungry": (1, .6), "Weak": (1, .35), "Refuse": (2, .5)}[nm]; b = beat(t * n) if n else 0; s["mouth_open"] = b * A; lag = [beat(t * n - .10 * (i + 1)) if n else 0 for i in range(3)]
        for k in range(8):
            a = math.radians(K8[k]); T = np.array([-sin(a), cos(a), 0])
            for i in range(3): p[f"t{k}_{i}"] = tuple(T * (-(9 - 3 * i) * A * (lag[i] - .35)) + np.array([cos(a), sin(a), 0]) * 5 * sin(w - 1.1 * i + k * .8))
        for k in range(4):
            a = math.radians(45 + 90 * k); T = np.array([-sin(a), cos(a), 0])
            for i in range(3): p[f"a{k}_{i}"] = tuple(T * (-5 * A * (lag[i] - .4) - 1) + np.array([cos(a), sin(a), 0]) * 4 * sin(w - .9 * i + k * 1.6))
        p["root"] = (3 * sin(w), 3 * cos(w), 0, 0, 0, .05 * A * (lag[0] - .4))
        if nm == "Happy": p["root"] = (12 * sin(w) * sin(pi * t), 9 * sin(w * 2) * sin(pi * t), 0, 0, 0, .12 * sin(pi * t))
        if nm in ("Hungry", "Weak"): s.update(thin=.9 if nm == "Hungry" else 1, pale=.22 if nm == "Hungry" else .6)
        if nm == "Weak": p["root"] = (14 + 3 * sin(w), 0, 0)
        return p, s
    rig = {}
    for k in range(4): a = math.radians(45 + 90 * k); o = (.055 * cos(a), .055 * sin(a)); [rig.__setitem__(f"a{k}_{i}", ((*o, .16 - .39 * i), f"a{k}_{i - 1}" if i else "body")) for i in range(3)]
    for k in range(8): a = math.radians(K8[k]); o = (.592 * cos(a), .592 * sin(a)); [rig.__setitem__(f"t{k}_{i}", ((*o, -.085 - .47 * i), f"t{k}_{i - 1}" if i else "body")) for i in range(3)]
    def thin(P, p, u, v): q = P.copy(); q[:, 2] = np.where(P[:, 2] > 0, P[:, 2] * .80, P[:, 2]); return q
    return dict(name="Jelly", parts=parts, rig=rig, mouth=(.0, 0, -.25), clips={**STD, "Swim": (44, True), "Chase": (30, True), "Happy": (52, False), "Hungry": (60, True), "Weak": (80, True)}, act=act, morph=dict(mouth_open=pulse, thin=thin), icon=2.6, icon_z=-.45)


# ================================================================ bạch tuộc
def octopus():
    C = [(.110, -.215), (.110, -.200), (.112, -.150), (.115, -.050), (.110, .055), (.080, .150), (.015, .235), (-.085, .325), (-.215, .430), (-.345, .545), (-.455, .655), (-.520, .725), (-.535, .742)]; ra = [.010, .110, .170, .192, .188, .168, .165, .215, .268, .270, .205, .090, .006]; rb = [.010, .115, .185, .210, .205, .178, .175, .230, .288, .290, .220, .095, .006]
    core = sweep(C, ra, rb)
    def body(u, v): P = core(u, v); d = np.exp(-((P[..., 0] - .150) ** 2 + (np.abs(P[..., 1]) - .175) ** 2 + (P[..., 2] - .085) ** 2) / .085 ** 2); return P + np.stack([.012 * d, .062 * d * np.sign(P[..., 1]), .030 * d], -1)
    def tone(q, k=1.0):
        n = tri(q, lambda x, y: fbm(x, y, 5, 4), 3.4); f = tri(q, lambda x, y: fbm(x, y, 4, 7), 17); col = grad(n * .75 + f * .25, [(.28, "#5c1f14"), (.42, "#8f3a22"), (.54, "#b9583a"), (.66, "#d98c66"), (.80, "#f0c8a4")]); d, _, r = tri3(q, 13, 8); pap = (1 - sstep(.05, .30, d)) * (r > .35); return mix(col, hexc("#f7d9b8"), pap * .5), n, f, pap
    def paint_body(q):
        col, n, f, pap = tone(q); low = sstep(.02, -.18, q.Z); col = mix(col, hexc("#e9c0a8"), low * .55); e = np.sqrt((q.X - .165) ** 2 + (q.Z - .105) ** 2) + (np.abs(q.Y) < .1) * 1; col = mix(col, hexc("#4a170f"), sstep(.115, .07, e) * .55); net = tri(q, lambda x, y: fbm(x, y, 3, 12), 9); col = mix(col, hexc("#6b2616"), sstep(.52, .66, net) * .5 * (1 - low)); return np.clip(col, 0, 1), np.ones_like(n), .58 + 0 * n, .013 * pap + .006 * f
    RR = [(.0, .10), (.12, .20), (.30, .40), (.52, .66), (.72, .86), (.86, .985), (1, 1.03)]; ZZ = [(.0, -.13), (.12, -.215), (.30, -.36), (.52, -.475), (.72, -.490), (.86, -.415), (1, -.300)]; cx, cz = .110, 0
    def center(s, phi): r, z = table(s, RR), table(s, ZZ); return np.stack([cx + r * np.cos(phi), r * np.sin(phi), z], -1)
    s0 = np.linspace(0, 1, 9); rad = np.array([.088, .086, .076, .062, .048, .035, .023, .013, .003])
    PH = [math.radians(22.5 + 45 * k) for k in range(8)]
    def arm(k): a = PH[k]; return sweep(center(s0, np.full(9, a)), rad, rad * 1.04, up=(-sin(a), cos(a), 0))
    A0 = arm(0); uu = np.linspace(0, 1, 500); cum = np.concatenate([[0], np.cumsum(np.diff(uu) * A0.L / (np.interp((uu[1:] + uu[:-1]) / 2, s0, rad) * .62 + .004))])
    def paint_arm(q):
        col, n, f, pap = tone(q); v = np.minimum(q.v, 1 - q.v); under = 1 - sstep(.13, .22, v); col = mix(col, hexc("#edc4b0"), under * .85); k = np.interp(q.u, uu, cum); h = .010 * pap * (1 - under) + .004 * f; R = np.interp(q.u, s0, rad)
        for row, off in ((.062, 0.0), (-.062, .5)):
            c = np.floor(k + off) + .5 - off; du = (k - c) * (R * .62 + .004); dv = (np.where(q.v > .5, q.v - 1, q.v) - row) * TAU * R; d = np.hypot(du, dv) / (R * .27 + .001); cup = np.exp(-((d - .78) / .20) ** 2); hole = 1 - sstep(.35, .65, d); on = sstep(.03, .08, q.u); col = mix(col, hexc("#fbeadb"), cup * .85 * on); col = mix(col, hexc("#a45a4a"), hole * .8 * on); h = h + (.016 * cup - .010 * hole) * on * np.clip(R / .06, .3, 1)
        band = sstep(.55, .8, .5 + .5 * np.sin(q.u * 46 + 2 * n)) * (1 - under); col = mix(col, hexc("#6b2616"), band * .30); return np.clip(col, 0, 1), np.ones_like(n), .56 + 0 * n, h
    def web(k):
        def fn(u, v): sag = np.sin(pi * v); s = .02 + u * (.42 - .20 * sag); P = center(s, PH[k] + v * TAU / 8); P[..., 2] += .02 * (1 - u); return P
        return fn
    def paint_web(q): col, n, f, pap = tone(q); return mix(col, hexc("#c26a4c"), .35), np.clip(.97 - .25 * sstep(.5, 1, q.u) * np.sin(pi * q.v), 0, 1), .6 + 0 * n, .006 * pap + .004 * f
    W4 = [0, .20, .44, .70]; aw = lambda k: chain([f"a{k}_{i}" for i in range(4)], W4, .85)
    def ww(k):
        def w(P, u, v):
            s = .02 + u * (.42 - .20 * np.sin(pi * v)); o = {}
            for j, m in ((k, 1 - sstep(.05, .95, v)), ((k + 1) % 8, sstep(.05, .95, v))):
                for n, x in aw(j)(P, s, v).items(): o[n] = o.get(n, 0) + x * m
            return o
        return w
    parts = [Patch("Body", body, (34, 30), (1.6, 1.3), paint_body, chain(["body", "head", "mantle1", "mantle2"], [0, .16, .42, .66], .7))] + [Patch(f"arm{k}", arm(k), (40, 12), (1.75, .50), paint_arm, aw(k), share="arm", lod=(1, .55, .32), least=(8, 5)) for k in range(8)] + [Patch(f"web{k}", web(k), (8, 8), (.45, .42), paint_web, ww(k), share="web", least=(3, 3)) for k in range(8)]
    sip = sweep([(-.02, -.10, .10), (.05, -.20, .06), (.12, -.275, .035), (.16, -.31, .03), (.15, -.30, .032)], [.05, .045, .036, .038, .02], [.05, .045, .036, .038, .02], up=(0, 0, 1)); parts.append(Patch("Siphon", sip, (8, 10), (.3, .25), lambda q: (lambda c: (mix(c[0], hexc("#e9c0a8"), .5), np.ones_like(q.u), .6 + 0 * q.u, .004 * c[2]))(tone(q)), solo("head")))
    def act(nm, t):
        p, s, w = {}, {}, TAU * t; n, A = {"Swim": (1, 1), "Walk": (1, .7), "Turn": (1, .7), "Chase": (1, 1.1), "Eat": (1, .6), "Happy": (2, 1), "Hungry": (1, .6), "Weak": (1, .3), "Refuse": (1, .5), "Jet": (1, 1), "Rest": (1, .25)}[nm]; q = w * n
        # lift: nâng cánh tay lên (dương) hay khép xuống (âm); sweep: đẩy cả bó tay về trước hoặc ra sau
        for k in range(8):
            a = PH[k]; T = np.array([sin(a), -cos(a), 0]); Rr = np.array([cos(a), sin(a), 0]); fr = cos(a); ph = k * 2.1
            wave = [A * m * sin(q - .85 * i + ph * .6) for i, m in enumerate((7, 13, 18, 24))]; side = [A * m * sin(q - .9 * i + ph) for i, m in enumerate((5, 9, 13, 18))]
            if nm in ("Swim", "Turn", "Hungry", "Weak", "Refuse", "Happy"): pul = .5 - .5 * cos(q); base = [(-24 + 30 * pul) * A + 26 * -fr * .45, -10 + 12 * pul * A, -8, -16]; swp = 16
            elif nm == "Jet": pul = .5 - .5 * cos(q); base = [-48 + 12 * pul, -16, 4, 8]; swp = -8; wave = [x * .4 for x in wave]; side = [x * .5 for x in side]
            elif nm == "Chase": base = [30 * fr + 4, 12 * fr, -12, -28]; swp = -14
            elif nm == "Eat": g = key(t, [(0, 0), (.14, .4), (.25, 1), (.8, .8), (1, 0)]); base = [30 * fr * (1 - g) - 34 * g, 10 - 34 * g, -30 * g, -46 * g]; swp = -14 * (1 - g)
            else: base = [2, 4, 4, 0]; swp = 0
            for i in range(4): v = T * (base[i] + wave[i] * (.45 if i == 0 else 1)) + np.array([0, 0, 1]) * side[i] * .6 + Rr * side[i] * .35; v = v + (np.array([0, swp, 0]) if i == 0 else 0); p[f"a{k}_{i}"] = tuple(v)
        br = sin(q - .6); lean = {"Swim": -4, "Chase": -26, "Jet": -52, "Eat": -20, "Hungry": 4, "Weak": 8}.get(nm, 0); p["root"] = (2 * A * sin(w), lean + 4 * A * sin(q), 0, 0, 0, .05 * A * sin(q - .8)); p["mantle1"] = (0, -5 * A * sin(q - .5), 2.5 * sin(w)); p["mantle2"] = (0, -7 * A * sin(q - 1.0), 3 * sin(w - .5)); p["head"] = (0, 0, 3 * sin(w - .8)); s["puff"] = .28 * br if nm in ("Jet", "Swim", "Chase") else .16 * br
        if nm == "Happy": p["root"] = (10 * sin(w * 2) * sin(pi * t), -8 * sin(pi * t), 0, 0, 0, key(t, [(0, 0), (.3, .14), (.6, .04), (.8, .10), (1, 0)]))
        if nm == "Refuse": p["root"] = (0, 0, 17 * sin(w * 2.5) * sin(pi * t) ** .7)
        if nm == "Eat": p["root"] = (0, key(t, [(0, -10), (.14, -26), (.26, 6), (.5, -4), (1, -4)]), 0, key(t, [(0, 0), (.14, -.05), (.26, .16), (.6, .03), (1, 0)]), 0, 0)
        if nm in ("Hungry", "Weak"): s.update(thin=.9 if nm == "Hungry" else 1, pale=.22 if nm == "Hungry" else .6); p["mantle1"] = (0, -12 - 4 * sin(w), 0); p["mantle2"] = (0, -14, 0)
        return p, s
    rig = dict(head=((.10, 0, .02), "body"), mantle1=((.03, 0, .22), "head"), mantle2=((-.20, 0, .42), "mantle1"))
    for k in range(8):
        pts = center(np.array(W4), np.full(4, PH[k]))
        for i in range(4): rig[f"a{k}_{i}"] = (tuple(pts[i]), f"a{k}_{i - 1}" if i else "body")
    def swell(f):
        def m(P, p, u, v):
            if p is None or p.name != "Body": return P
            c = np.array([-.24, 0, .45]); w = sstep(.16, .42, P[:, 2] - P[:, 0] * .4)[:, None]; return P + (P - c) * f * w
        return m
    def eyep(n, vis, **k):
        rgb, g, h = eye_iris(n, vis, **k); y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(x / .74, y / .24) * 84 / vis; return mix(rgb, hexc("#040404"), 1 - sstep(.86, 1.0, r)), g, h
    ey = [dict(c=np.array([.168, s * .192, .112]), n=np.array([.25, s, .2]), g=unit(np.array([.30, s, .16])), r=.062, vis=60, bone="head") for s in (1, -1)]
    return dict(name="Octopus", parts=parts, rig=rig, eyes=ey, eye_paint=eyep, iris=dict(pupil=.02, iris=[(0, "#d8a13a"), (.4, "#e6b850"), (.75, "#a8641f"), (1, "#4a1c0e")], rim="#2a0d08", metal=.3), mouth=(.62, 0, -.30), clips={**STD, "Swim": (52, True), "Chase": (28, True), "Hungry": (64, True), "Weak": (84, True), "Jet": (22, True), "Rest": (84, True)}, act=act, morph=dict(puff=swell(.42), thin=swell(-.20)), icon=2.5)
from realfish import eye_paint as eye_iris


def make(n):
    own = dict(Turtle=turtle, Ray=ray, Seahorse=seahorse, Jelly=jelly, Octopus=octopus)
    if n in own: return own[n]()
    import creatures2; return creatures2.make(n)

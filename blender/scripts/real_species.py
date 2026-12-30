"""Số đo, hoa văn và vây của từng loài cá, dùng với realfish.py. Đơn vị: thân dài khoảng 2, mũi ở x = 0,9."""
import math
import numpy as np
from paintkit import *
from realfish import Body, Fin, Foil, Mesh, Rod, S, curve, fan, mirror, ridge

HAPPY = '''
A = Act("AN_Puffer_Happy", 48, False, "Vui: lượn lắc mình")
A.swim(amp=1.5, cycles=4, fins=1.0, fin_cycles=8, env=lambda f: 0.4 + 0.6 * sstep(3, 9, f) * (1 - sstep(38, 47, f)))
A.rot("root", "x", {0: 0, 6: 14, 12: -16, 18: 16, 24: -16, 30: 14, 36: -8, 42: 0, 48: 0})
A.rot("root", "z", {0: 0, 6: -10, 12: 12, 18: -12, 24: 12, 30: -10, 36: 6, 42: 0, 48: 0})
A.loc("root", "z", {0: 0, 5: -0.06, 13: 0.12, 21: 0.02, 29: 0.12, 40: 0.0, 48: 0})
A.prop("mouth_open", {0: 0, 5: 0.35, 12: 0.15, 20: 0.35, 30: 0.15, 38: 0, 48: 0})
'''
HAPPY_BIG = HAPPY.replace("cycles=4", "cycles=3").replace("amp=1.5", "amp=1.35")
MOUTH = hexc("#4a1c1c")


def gill(c, edge, depth, wide=0.12):
    """Nắp mang: edge = [(z, x mép sau)]. Trả về độ gồ, vạch tối ở mép."""
    e = np.array(edge, float); x = np.interp(c.Z, e[:, 0], e[:, 1]); g = c.X - x; on = sstep(e[0, 0] - 0.02, e[0, 0] + 0.05, c.Z) * (1 - sstep(e[-1, 0] - 0.05, e[-1, 0] + 0.02, c.Z)) * (c.U > 0.05)
    return depth * sstep(-0.012, 0.006, g) * np.exp(-np.maximum(g, 0) / wide) * on, bell(g, -0.010, 0.010) * on
def fin_base(q, n, split=0.45, width=0.15, ray_h=0.004):
    r = rays(q.a, q.s, n, split, width) * sstep(1.02, 0.85, q.s) if False else rays(q.a, q.s, n, split, width); seg = 0.5 + 0.5 * np.cos(q.s * q.L * 2 * math.pi / 0.022); return r, ray_h * r * (0.8 + 0.2 * seg * sstep(0.3, 0.6, q.s))
def ragged(q, n, notch=0.05, rough=0.03, seed=3):
    """Mép vây: hơi khuyết giữa các tia, sờn nhẹ. Trả về độ trong 0..1."""
    f = np.abs(np.mod(q.a * n, 1) - 0.5) * 2; e = 1 - notch * f ** 2 - rough * fbm(q.a * n * 2.2, q.a * 0 + seed, 3, seed); k = 1.5 / (q.L * q.D); return 1 - sstep(e - 2 * k, e, q.s)
def pelvic(b, x, y, length, paint, name, out=(-0.62, 0.22, -0.72), width=0.09, ang=24):
    o = b.edge(x, False) + [0, y, 0.035]; return fan(name + "_L", o, out, (1, 0, -0.35), width, ang, [(0, length), (0.35, length * 0.96), (1, length * 0.62)], paint, ("body", "body"), res=(9, 6))
def pec(b, x, z, out, width, ang, length, paint, name, bend=0.12, spread=(-0.22, 0.1, 1), res=(16, 8), mid=0.2):
    p, n = b.side(x, z); o = p - n * 0.018; f = fan(name + "_L", o, out, spread, width, ang, length, paint, ("pec_01_L", "pec_02_L"), np.array([0, 1, 0]) * bend, res); return f, dict(org=o, out=out, mid=mid)


# ================================================================ cá hề
def clown():
    b = Body([S(.55, -.01, -.05, .02), S(.70, .03, -.09, .06), S(.850, -.027, -.033, .070, back=.050), S(.898, -.022, -.038, .076, back=.055), S(.902, .014, -.074, .094, back=.050), S(.880, .066, -.122, .120, back=.03), S(.81, .160, -.200, .156, back=.01), S(.67, .268, -.294, .188), S(.48, .358, -.362, .212), S(.25, .424, -.412, .220), S(.0, .440, -.420, .210), S(-.25, .404, -.386, .180), S(-.50, .312, -.298, .138), S(-.74, .222, -.208, .094), S(-.93, .162, -.150, .058), S(-1.04, .150, -.138, .036), S(-1.09, .135, -.124, .010)],
             3, (1.10, 1.12), eye=(.650, .108, .092, (.14, 0, .05), .42))
    def bars(x, z):
        """Ba khoang trắng: khoảng cách vào trong khoang (dương là trong)."""
        w = 0.012 * np.sin(z * 23 + 1) + 0.008 * np.sin(z * 41); f1, b1 = 0.535 - 0.62 * (z - 0.10) ** 2 + w * 0.6, 0.352 - 0.30 * (z + 0.02) ** 2 + w; f2, b2 = -0.045 + 0.125 * bell(z, -0.03, 0.13) + w, -0.275 + 0.18 * z * z - w; f3, b3 = -0.845 + 0.03 * bell(z, 0, 0.07) + w * 0.5, -0.975 + w * 0.4
        return np.maximum(np.maximum(np.minimum(f1 - x, x - b1), np.minimum(f2 - x, x - b2)), np.minimum(f3 - x, x - b3))
    def skin(X, Z, n):
        col = grad(Z + 0.05 * (n - 0.5), [(-.40, "#f39a3e"), (-.18, "#ec7a1c"), (.10, "#dd5a0d"), (.30, "#c4460a"), (.42, "#9a3208")]); d = bars(X, Z) + 0.016 * (n - 0.5); col = mix(col, hexc("#14100f"), sstep(-.040, -.030, d)); return mix(col, grad(Z, [(-.4, "#dfe3e2"), (0, "#f3f3ee"), (.4, "#d3dadd")]), sstep(-.007, .004, d))
    def paint(c):
        n = fbm(c.U * 9, c.V * 9, 4, 2); sh, rim, rnd = scales(c.C, c.R, 3); head = sstep(.40, .56, c.X + 0.25 * np.abs(c.Z)); sk = (1 - head) * sstep(.02, .14, c.half); col = skin(c.X, c.Z, n); col = col * (1 + (0.12 * (rnd - .5) - 0.16 * rim + 0.05 * sh) * sk + 0.10 * (fbm(c.U * 40, c.V * 40, 3, 5) - .5))[..., None]
        gh, gl_ = gill(c, [(-.27, .47), (-.15, .395), (0, .372), (.12, .39), (.22, .44)], .012); col = mix(col, col * .42, gl_ * .75); pre = bell(c.X - .50 - .3 * (c.Z + .05) ** 2, 0, .006) * bell(c.Z, -.10, .10); col = mix(col, col * .6, pre * .6)
        lip = bell(c.U, .035, .030); col = mix(col, hexc("#d8763a"), lip * .7); col = mix(col, MOUTH, 1 - sstep(-.02, .004, c.U)); nos = np.hypot(c.X - .795, (c.Z - .055) * 1.2); col = mix(col, hexc("#2a0d06"), 1 - sstep(.006, .012, nos)); col = mix(col, hexc("#20100a"), (1 - sstep(1.0, 1.16, c.eye)) * .85)
        lat = bell(c.V - .115 + .10 * sstep(-.2, -.9, c.X), 0, .008) * sk * sstep(-.2, .4, np.sin(c.C * 2 * math.pi)); h = .0052 * sh * sk + gh - .006 * pre - .004 * lat + .0022 * fbm(c.U * 60, c.V * 60, 3, 8) - .006 * (1 - sstep(.006, .012, nos)); return np.clip(col * (1 - .15 * lat[..., None]), 0, 1), .58 + .14 * sh * sk - .1 * rim * sk, h
    def finp(n, band=(.70, .95), split=.45, alpha=.90, notch=.05):
        def f(q):
            r, h = fin_base(q, n, split); e = ragged(q, n, notch); col = grad(q.s, [(0, "#d9560c"), (.5, "#ea7517"), (1, "#f0912f")]); col = mix(col, hexc("#b83f07"), r * .55); near = 1 - sstep(.18, .42, q.s); d = bars(q.base[..., 0] - .25 * q.s * q.L, q.base[..., 2]); m = near * (np.abs(q.base[..., 1]) < .01); col = mix(col, hexc("#14100f"), sstep(-.045, -.03, d) * m); col = mix(col, hexc("#eceeea"), sstep(-.006, .006, d) * m)
            w = .018 * (fbm(q.a * n, q.s * 3, 2, 4) - .5); k = sstep(band[0] - .04, band[0] + .03, q.s + w); col = mix(col, hexc("#100c0c"), k); col = mix(col, hexc("#cfd6d6"), sstep(band[1] - .008, band[1] + .012, q.s + w * .5) * .8); return col, e * np.where(k > .5, .96, alpha + (.98 - alpha) * np.maximum(r, 1 - sstep(.0, .3, q.s))), .42 + 0 * q.s, h
        return f
    P, pc = pec(b, .27, -.10, (-.80, .60, -.10), .12, 52, [(0, .27), (.3, .37), (.55, .38), (.8, .33), (1, .24)], finp(14, (.80, .97), .5, .82), "Pec"); V = pelvic(b, .20, .05, .30, finp(6, (.52, .97)), "Pelvic")
    F = [fan("Tail", (-1.05, 0, .006), (-1, 0, 0), (0, 0, 1), .27, 30, [(0, .35), (.22, .43), (.5, .455), (.78, .43), (1, .35)], finp(13, (.62, .93)), ("tailfin_01", "tailfin_02"), res=(20, 10)),
         ridge(b, "Dorsal", .40, -.76, True, [(0, .03), (.07, .10), (.18, .145), (.33, .145), (.48, .108), (.56, .115), (.68, .20), (.80, .235), (.91, .19), (1, .07)], [(0, 30), (.4, 42), (.7, 46), (1, 62)], finp(23, (.72, .95), .6, .9, .10), "dorsal_02"),
         ridge(b, "Anal", -.24, -.78, False, [(0, .03), (.13, .13), (.45, .20), (.78, .19), (1, .06)], [(0, 42), (1, 62)], finp(13, (.66, .95)), "anal_02", res=(20, 7)), P, mirror(P), V, mirror(V)]
    return dict(name="Clown", body=b, fins=F, pec=pc, paint=paint, tail=(-1.05, .006), rows=36, happy=HAPPY, jaw=dict(x=.70, z=-.06, open=30, lift=8), iris=dict(pupil=.50, iris=[(0, "#0a0a0a"), (.50, "#7a2c06"), (.62, "#c65a10"), (.80, "#a03c08"), (1, "#3a1406")], rim="#140a06"), icon=2.55)


# ================================================================ cá mú đỏ chấm xanh
def grouper():
    b = Body([S(.48, -.03, -.09, .03), S(.68, .02, -.15, .10), S(.845, -.054, -.062, .118, back=.13), S(.915, -.052, -.074, .126, back=.14, xb=.932), S(.915, -.014, -.118, .142, back=.13, xb=.925), S(.885, .030, -.160, .160, back=.09), S(.80, .098, -.222, .186, back=.04), S(.66, .185, -.290, .212), S(.47, .282, -.345, .232), S(.24, .352, -.378, .238), S(.0, .368, -.378, .224), S(-.25, .338, -.342, .192), S(-.50, .275, -.275, .150), S(-.72, .208, -.196, .108), S(-.90, .168, -.150, .072), S(-1.02, .160, -.140, .044), S(-1.07, .145, -.125, .012)],
             3, (1.06, 1.10), eye=(.600, .150, .078, (.16, 0, .10), .46))
    def tone(X, Z, U, V):
        n = fbm(U * 5, V * 5, 4, 11); col = grad(Z + .10 * (n - .5), [(-.36, "#e59a78"), (-.22, "#d2603e"), (-.02, "#b23521"), (.18, "#8c2016"), (.36, "#5d1410")]); saddle = sstep(.52, .78, .5 + .5 * np.sin(X * 11.5 + 2.4 * Z + 1.5 * (n - .5))) * sstep(-.28, .05, Z); return mix(col, col * .62, saddle * .75) * (1 + .22 * (n - .5))[..., None]
    def dots(col, u, v, k, amount, size=.165):
        d, _, r = cells(u * k, v * k, 21, .78); rad = size * (.55 + .8 * r); col = mix(col, hexc("#2e080c"), (1 - sstep(rad + .04, rad + .17, d)) * .70 * amount); return mix(col, mix(hexc("#2f78b4"), hexc("#69b4dc"), r), (1 - sstep(rad - .07, rad + .04, d)) * amount * .92)
    def paint(c):
        col = tone(c.X, c.Z, c.U, c.V); sh, rim, rnd = scales(c.C, c.R, 5); sk = 1 - sstep(.42, .60, c.X + .1 * np.abs(c.Z)); col = col * (1 + sk * (.10 * (rnd - .5) - .17 * rim) + .14 * (fbm(c.U * 38, c.V * 38, 3, 6) - .5))[..., None]; col = dots(col, c.U, c.V, 14.5, sstep(-.32, -.20, c.Z) * sstep(.07, .13, c.U) * sstep(1.25, 1.45, c.eye))
        gh, ge = gill(c, [(-.27, .46), (-.16, .335), (-.02, .285), (.07, .27), (.16, .33), (.22, .42)], .017, .14); col = mix(col, col * .35, ge * .8); xj = np.interp(c.Z, [-.20, -.14, -.05], [.60, .575, .66]); mx = bell(c.X - xj, 0, .010) * sstep(-.215, -.19, c.Z) * (1 - sstep(-.09, -.05, c.Z)); col = mix(col, col * .45, mx * .8)
        lip = bell(c.U, .04, .045); col = mix(col, hexc("#c9644a"), lip * .55); col = mix(col, hexc("#6b2420"), 1 - sstep(-.02, .004, c.U)); nos = np.hypot(c.X - .765, (c.Z - .065) * 1.1); hole = 1 - sstep(.007, .014, nos); col = mix(col, hexc("#1c0606"), hole); col = mix(col, hexc("#2a0a08"), (1 - sstep(1.0, 1.15, c.eye)) * .8)
        lat = bell(c.V - .13 + .10 * sstep(-.1, -.9, c.X), 0, .007) * sk; h = .0040 * sh * sk + gh - .010 * mx - .006 * hole + .0042 * (fbm(c.U * 34, c.V * 34, 4, 9) - .5) * (1 - .5 * sk) - .003 * lat; return np.clip(col, 0, 1), .50 + .12 * sh * sk, h
    def finp(n, split=.45, alpha=.86, notch=.05, spiny=0, edgec="#2f6f9e"):
        def f(q):
            r, h = fin_base(q, n, split); nt = notch + (.30 * (1 - sstep(spiny - .03, spiny + .03, q.a)) if spiny else 0); e = 1 - sstep(.97 - .02, .99, q.s + nt * (np.abs(np.mod(q.a * n, 1) - .5) * 2) ** 2 + .03 * fbm(q.a * n * 2, q.a * 0, 3, 2)); col = grad(q.s, [(0, "#8a2316"), (.55, "#a5301d"), (1, "#7a1a18")]); col = mix(col, hexc("#cf6844"), r * .5); col = dots(col, q.a * q.w, q.s * q.L, 15, (1 - sstep(.72, .86, q.s)) * .8, .14); col = mix(col, hexc("#3b0d14"), sstep(.82, .88, q.s)); col = mix(col, hexc(edgec), sstep(.945, .965, q.s) * .85); return col, e * (alpha + (.98 - alpha) * np.maximum(r, 1 - sstep(0, .3, q.s))), .42 + 0 * q.s, h
        return f
    P, pc = pec(b, .22, -.12, (-.84, .54, -.06), .14, 54, [(0, .26), (.3, .37), (.55, .38), (.8, .32), (1, .22)], finp(15, .5, .74), "Pec"); V = pelvic(b, .20, .06, .33, finp(6), "Pelvic", width=.10)
    F = [fan("Tail", (-1.03, 0, .010), (-1, 0, 0), (0, 0, 1), .29, 34, [(0, .33), (.2, .41), (.5, .44), (.8, .41), (1, .33)], finp(14), ("tailfin_01", "tailfin_02"), res=(20, 10)),
         ridge(b, "Dorsal", .32, -.80, True, [(0, .04), (.06, .11), (.18, .155), (.40, .150), (.54, .13), (.66, .19), (.80, .235), (.92, .20), (1, .08)], [(0, 26), (.45, 40), (.7, 44), (1, 64)], finp(21, .6, .86, .05, .54), "dorsal_02"),
         ridge(b, "Anal", -.38, -.80, False, [(0, .05), (.15, .12), (.5, .225), (.8, .20), (1, .07)], [(0, 40), (1, 66)], finp(11), "anal_02", res=(18, 7)), P, mirror(P), V, mirror(V)]
    return dict(name="Grouper", body=b, fins=F, pec=pc, paint=paint, tail=(-1.03, .010), rows=52, happy=HAPPY_BIG, jaw=dict(x=.60, z=-.13, open=36, lift=9, lip=.24, push=.05, soft=.20), iris=dict(pupil=.46, iris=[(0, "#0a0a0a"), (.46, "#e0a23c"), (.56, "#c2601c"), (.78, "#8f2a14"), (1, "#3a0d0a")], rim="#1a0605"), icon=2.55)


# ================================================================ cá mập trắng
def wing(org, span, L, table, chord=(-1, 0, 0)):
    """Vây dày: bảng (cao, mép trước lùi, mép sau lùi)."""
    o, sp, ch = [np.array(v, float) for v in (org, span, chord)]; sp /= np.linalg.norm(sp); ch /= np.linalg.norm(ch); T = np.array(table, float)
    def fn(q): return [o + sp * (L * q)[:, None] + ch * curve(T[:, [0, k]], q)[:, None] for k in (1, 2)]
    return fn, (max(abs(t - l) for _, l, t in table) + .02, L), np.cross(sp, ch)
def shark():
    st = [(.50, -.07, .50, -.11, .48, .03, -.09), (.68, -.050, .66, -.165, .56, .10, -.11), (.840, -.112, .818, -.122, .640, .122, -.122), (.872, -.113, .842, -.132, .640, .136, -.122), (.908, -.096, .815, -.158, .644, .150, -.112), (.985, -.060, .770, -.184, .650, .162, -.090), (1.060, -.016, .728, -.202, .652, .172, -.062), (1.080, .030, .690, -.214, .648, .180, -.036), (1.040, .084, .645, -.226, .634, .188, -.014), (.930, .136, .580, -.240, .600, .198, .002), (.760, .188, .470, -.260, .520, .214, .010), (.520, .240, .325, -.278, .380, .238, .008), (.250, .276, .130, -.288, .160, .250, .004), (-.02, .278, -.08, -.276, -.06, .240, .008), (-.30, .240, -.30, -.230, -.30, .204, .012), (-.60, .166, -.60, -.146, -.60, .138, .015), (-.85, .102, -.85, -.074, -.85, .084, .018), (-1.02, .068, -1.02, -.036, -1.02, .068, .018), (-1.12, .052, -1.12, -.018, -1.12, .038, .018), (-1.18, .03, -1.18, .004, -1.18, .008, .016)]
    b = Body(st, 3, (1.0, 1.0), eye=(.842, .042, .032, (.10, 0, .02), .40)); G5 = [.445, .400, .355, .310, .265]
    def tone(X, Z, U, V, y=0):
        n = fbm(U * 4, V * 7, 5, 31); m = fbm(U * 16, V * 22, 3, 33); line = -.055 + .055 * sstep(.45, .85, X) - .02 * sstep(.35, .1, X) + .045 * sstep(-.3, -1.0, X) + .075 * (n - .5) + .022 * (m - .5); top = grad(Z + .06 * (n - .5), [(-.05, "#6d7a82"), (.08, "#58656e"), (.20, "#414d56"), (.26, "#333e47")]) * (1 + .22 * (n - .5) + .10 * (m - .5))[..., None]; low = grad(Z, [(-.25, "#dfe2df"), (-.10, "#e9ebe8"), (0, "#cfd6d7")]) * (1 + .06 * (m - .5))[..., None]; return mix(low, top, sstep(-.014, .012, Z - line))
    def paint(c):
        col = tone(c.X, c.Z, c.U, c.V); h = .0016 * fbm(c.U * 90, c.V * 90, 2, 3) + .0010 * fbm(c.U * 12, c.V * 12, 3, 4); s = np.zeros(c.X.shape, np.float32)
        for i, x0 in enumerate(G5): L = .125 - .012 * i; zc = -.055 + .004 * i; z = (c.Z - zc) / L; on = 1 - sstep(.82, 1.0, np.abs(z)); d = c.X - x0 - .030 * z * z + .012 * z; s = np.maximum(s, bell(d, 0, .0062) * on); h = h + .010 * sstep(-.002, .004, d) * np.exp(-np.maximum(d, 0) / .022) * on - .008 * bell(d, -.003, .006) * on
        col = mix(col, hexc("#1c2226"), s * .88); nos = np.hypot((c.X - .955) * 1.0, (c.Z + .028) * 2.0); hole = 1 - sstep(.010, .022, nos); col = mix(col, hexc("#15191c"), hole * .9); h = h - .008 * hole
        d, _, r = cells(c.U * 46, c.V * 46, 7, .9); pore = (1 - sstep(.10, .18, d)) * (r > .45) * sstep(.80, .90, c.X) * (c.Z < .07); col = mix(col, col * .55, pore * .6); h = h - .0025 * pore
        scar = bell(c.V - .10 - .35 * (c.X + .1), 0, .0035) * bell(c.X, -.08, .10) + bell(c.V - .02 + .5 * (c.X - .62), 0, .003) * bell(c.X, .62, .05); col = mix(col, hexc("#9aa6ab"), np.clip(scar, 0, 1) * .45); gum = bell(c.U, .004, .020); col = mix(col, hexc("#a86a66"), gum * .55); col = mix(col, hexc("#70302f"), 1 - sstep(-.03, .0, c.U)); fold = bell(np.hypot(c.X - .640, (c.Z + .112) * .8), 0, .02); col = mix(col, col * .55, fold * .6); lat = bell(c.V - .065, 0, .004) * sstep(.2, 0, c.X); col = mix(col, col * .8, lat * .5); col = mix(col, hexc("#1a1f23"), (1 - sstep(1.0, 1.25, c.eye)) * .7); return np.clip(col, 0, 1), .40 + .1 * fbm(c.U * 6, c.V * 6, 2, 9), h
    def finp(white=None, tip="#262e35"):
        def f(q):
            n = fbm(q.a * q.w * 9, q.s * q.L * 9, 4, 12); a = q.a; under = None
            col = grad(q.s, [(0, "#4d5a63"), (.6, "#434f58"), (1, "#323c44")]) * (1 + .25 * (n - .5))[..., None]
            if white: under = sstep(.495, .505, a); a = 1 - np.abs(2 * a - 1); w = grad(q.s, [(0, "#e4e6e3"), (.75, "#d9dddb"), (.9, "#59646b"), (1, "#2a3238")]) * (1 + .1 * (n - .5))[..., None]; col = mix(col, w, under)
            col = mix(col, hexc(tip), sstep(.86, 1.0, a + .08 * (n - .5)) * .55); h = .0022 * np.sin(a * 60 + 8 * q.s) * sstep(.45, .9, a) + .002 * fbm(q.a * 70, q.s * 70, 2, 5); return np.clip(col, 0, 1), np.ones(q.s.shape, np.float32), .38 + 0 * q.s, h
        return f
    def W(name, org, span, L, table, bones, white=None, **k): fn, size, side = wing(org, span, L, table, k.pop("chord", (-1, 0, 0))); return Foil(name, fn, size, finp(white), bones, side=side, two=bool(white), **k)
    p, n = b.side(.235, -.150); Pc = W("Pec_L", p - n * .03 + [.05, 0, 0], (-.10, .80, -.60), .62, [(0, 0, .29), (.08, .010, .280), (.3, .075, .285), (.6, .20, .355), (.85, .345, .450), (.96, .43, .505), (1, .475, .515)], ("pec_01_L", "pec_02_L"), white=True, thick=.10, chord=(-1, .10, .02)); o = b.edge(-.42, False); Pv = W("Pelvic_L", o + [0, .05, .03], (-.25, .55, -.75), .15, [(0, 0, .15), (.5, .06, .16), (1, .16, .19)], ("tail_01", "tail_01"), white=True, res=(6, 5), thick=.12); T = np.array([-1.10, 0, .016])
    F = [W("TailUp", T, (0, 0, 1), .50, [(0, -.08, .16), (.06, -.04, .165), (.2, .05, .205), (.45, .175, .295), (.75, .325, .410), (.94, .425, .478), (1, .465, .490)], ("tailfin_01", "tailfin_02"), res=(14, 6), thick=.13), W("TailLo", T, (0, 0, -1), .42, [(0, -.08, .16), (.06, -.04, .165), (.2, .045, .195), (.5, .165, .265), (.8, .285, .352), (1, .375, .395)], ("tailfin_01", "tailfin_02"), res=(12, 6), thick=.13),
         W("Dorsal", b.edge(.03, True) + [.075, 0, -.040], (0, 0, 1), .365, [(0, -.06, .44), (.09, -.01, .42), (.16, .02, .395), (.4, .115, .355), (.7, .230, .375), (.92, .315, .412), (1, .365, .418)], ("spine", "dorsal_02"), res=(14, 7), thick=.10, tip=.35), W("Dorsal2", b.edge(-.72, True) + [.03, 0, -.016], (0, 0, 1), .080, [(0, 0, .11), (.4, .035, .085), (1, .09, .12)], ("tail_02", "tail_02"), res=(5, 4)), W("Anal", b.edge(-.78, False) + [.03, 0, .016], (0, 0, -1), .080, [(0, 0, .11), (.4, .035, .085), (1, .09, .12)], ("tail_02", "tail_02"), res=(5, 4)), Pc, mirror(Pc), Pv, mirror(Pv)]
    def teeth(b, l):
        if l == 2: return []
        V, Fc, sg, jl = [], [], [], np.searchsorted(b.dense, b.Tl) - 4; G = b.G[jl]
        for up, n, L in ((1, 11, .040), (0, 10, .032)):
            for i in range(-n, n + 1):
                f = abs(i) / n * .86; t = f * .5 if up else 1 - f * .5; w = .020 / 64 * 26; P = lambda t: np.array([np.interp(t * 64, np.arange(65), G[:, k]) for k in range(3)]); a, c = P(np.clip(t - w * .5, 0, 1)), P(np.clip(t + w * .5, 0, 1)); m = (a + c) / 2; s = -1 if i < 0 else 1
                if i == 0: a, c = m + [0, .010, 0], m - [0, .010, 0]
                q = [a, c, m - [.012, 0, 0], m + [-.004, 0, (-L if up else L) * (1 - .45 * f)]]; o = len(V); V += [v * [1, s, 1] for v in q]; k = (1 if up else -1) * .55; sg += [k * (1 - f)] * 4 if False else [k] * 4; Fc += [(o, o + 1, o + 3), (o + 1, o + 2, o + 3), (o + 2, o, o + 3)]
        m = Mesh(np.array(V), Fc, np.zeros((len(V), 2)), np.array(sg)); m.cell, m.name, m.kind = "ivory", "Teeth", "teeth"; return [m]
    return dict(name="Shark", body=b, fins=F, pec=dict(org=p, out=(-.30, .75, -.55), mid=.26), paint=paint, tail=(-1.10, .016), tail_len=.4, rows=60, happy=HAPPY_BIG, extra=teeth, dorsal_x=-.1, anal_x=-.7, jaw=dict(x=.655, z=-.115, open=27, lift=6, lip=.25, push=.0, soft=.10, sad=.0), iris=dict(pupil=.80, iris=[(0, "#060606"), (.80, "#15181a"), (1, "#23292d")], rim="#0c0e10", metal=.05), icon=2.75, eye_px=2.4)


# ================================================================ cá nóc (Mít)
def puffer():
    b = Body([S(.52, .02, -.06, .02), S(.70, .05, -.09, .07), S(.86, -.010, -.030, .056, back=.03), S(.945, -.004, -.036, .055, back=.045), S(.930, .026, -.066, .068, back=.035), S(.900, .040, -.080, .074, back=.03), S(.922, .060, -.102, .092, back=.040), S(.892, .092, -.138, .122, back=.03), S(.83, .140, -.190, .168, back=.01), S(.72, .212, -.264, .240), S(.56, .296, -.338, .318), S(.36, .362, -.396, .374), S(.12, .392, -.424, .392), S(-.12, .378, -.412, .372), S(-.36, .318, -.342, .302), S(-.58, .232, -.238, .204), S(-.76, .165, -.155, .122), S(-.90, .130, -.115, .072), S(-.99, .120, -.105, .046), S(-1.03, .10, -.09, .012)],
             3, (1.0, 1.0), eye=(.520, .205, .112, (.10, 0, .06), .50))
    def puff(p):
        w = sstep(-.98, -.42, p[:, 0]) * (1 - sstep(.50, .90, p[:, 0])); q = p.copy(); q[:, 1] *= 1 + .72 * w; q[:, 2] = np.where(p[:, 2] < 0, p[:, 2] * (1 + .88 * w), p[:, 2] * (1 + .42 * w)); q[:, 0] += .05 * w * p[:, 0]; return q
    def thin(p): w = sstep(-.95, -.25, p[:, 0]) * (1 - sstep(.30, .80, p[:, 0])); q = p.copy(); q[:, 1] *= 1 - .24 * w; q[:, 2] *= 1 - np.where(p[:, 2] < 0, .30, .04) * w; return q
    def paint(c):
        n = fbm(c.U * 6, c.V * 6, 5, 41); f = fbm(c.U * 26, c.V * 26, 4, 43); line = -.085 - .05 * sstep(.5, .85, c.X) + .06 * sstep(-.4, -.9, c.X) + .10 * (n - .5); back = grad(c.Z + .12 * (n - .5), [(-.10, "#d8b24e"), (.05, "#c29a35"), (.20, "#94762a"), (.38, "#5f521f")]) * (1 + .35 * (f - .5))[..., None]; belly = grad(c.Z, [(-.42, "#f1ede2"), (-.12, "#efe6cc")]) * (1 + .07 * (f - .5))[..., None]; up = sstep(-.05, .05, c.Z - line); col = mix(belly, back, up)
        d, d2, r = cells(c.U * 7.2 + .25 * n, c.V * 7.2 + .25 * f, 45, .62); rad = .25 + .14 * r; spot = (1 - sstep(rad - .05, rad + .06, d)) * sstep(-.02, .08, c.Z - line) * sstep(.09, .16, c.U) * sstep(1.12, 1.3, c.eye); col = mix(col, grad(d, [(0, "#2b1d0c"), (.35, "#46301a")]), spot * .88); d, _, r = cells(c.U * 19, c.V * 19, 47, .9); fine = (1 - sstep(.16, .28, d)) * (r > .35) * sstep(.02, .10, c.Z - line) * (1 - spot); col = mix(col, hexc("#e9d98f"), fine * .40)
        d, _, r = cells(c.U * 30, c.V * 30, 49, .75); bump = 1 - sstep(.0, .34, d); body = sstep(.12, .24, c.U); col = mix(col, col * 1.12, bump * .5 * body); h = .0050 * bump * body + .0045 * (f - .5) + .0015 * fbm(c.U * 80, c.V * 80, 2, 3); gs = np.interp(c.Z, [-.16, -.05, .06], [.255, .235, .275]); sl = bell(c.X - gs, 0, .010) * sstep(-.17, -.13, c.Z) * (1 - sstep(.04, .08, c.Z)); col = mix(col, hexc("#33240f"), sl * .8); h = h - .010 * sl
        beak = 1 - sstep(.030, .048, c.U); lip = bell(c.U, .115, .035); col = mix(col, hexc("#c79a72"), lip * .75); col = mix(col, hexc("#e9e2cf") * (1 - .10 * fbm(c.U * 50, c.V * 30, 3, 2))[..., None], beak); mid = bell(c.Y, 0, .004) * beak; col = mix(col, hexc("#7a6a52"), mid * .8); gum = bell(c.U, .058, .012); col = mix(col, hexc("#7c4038"), gum * .7); col = mix(col, hexc("#3f1614"), 1 - sstep(-.016, -.004, c.U)); nos = np.hypot(c.X - .775, c.Z - .118); hole = 1 - sstep(.010, .018, nos); col = mix(col, hexc("#241807"), hole * .85); h = h + .010 * bell(nos, .020, .009) - .008 * hole; wr = (1 - sstep(1.0, 1.14, c.eye)); col = mix(col, hexc("#3a2c12"), wr * .7); h = h + .004 * np.sin(c.eye * 40) * bell(c.eye, 1.2, .16)
        return np.clip(col, 0, 1), .52 + .10 * bump + .3 * beak, h
    def finp(n, tip="#a5741c", alpha=.66):
        def f(q):
            r, h = fin_base(q, n, .42, .15, .005); col = grad(q.s, [(0, "#a88a35"), (.35, "#d6a838"), (.8, "#dba032"), (1, tip)]); col = mix(col, hexc("#7d5a1c"), r * .5); d, _, k = cells(q.a * q.w * 15, q.s * q.L * 15, 5, .8); col = mix(col, hexc("#5a4218"), (1 - sstep(.18, .30, d)) * (k > .5) * .5 * (1 - sstep(.55, .8, q.s))); return col, ragged(q, n, .06, .05) * (alpha + (.98 - alpha) * np.maximum(r * .9, 1 - sstep(0, .30, q.s))), .45 + 0 * q.s, h
        return f
    P, pc = pec(b, .185, -.045, (-.72, .68, -.02), .20, 40, [(0, .23), (.25, .285), (.5, .29), (.8, .275), (1, .22)], finp(15), "Pec", bend=.10, spread=(-.05, .05, 1), res=(18, 8), mid=.15)
    med = lambda name, x, up, L, w: fan(name, b.edge(x, up) - [0, 0, .025 if up else -.025], (-.62, 0, 1 if up else -1), (1, 0, 0) if up else (1, 0, 0), w, 26, [(0, L * .72), (.3, L), (.65, L * .92), (1, L * .55)], finp(10), ("dorsal_01", "dorsal_02") if up else ("anal_01", "anal_02"), res=(12, 7))
    F = [fan("Tail", (-1.0, 0, .008), (-1, 0, 0), (0, 0, 1), .215, 25, [(0, .37), (.2, .42), (.5, .43), (.8, .42), (1, .37)], finp(11), ("tailfin_01", "tailfin_02"), res=(18, 9)), med("Dorsal", -.56, True, .27, .15), med("Anal", -.60, False, .24, .13), P, mirror(P)]
    def spines(b, l):
        """Gai nhỏ nằm rạp sát da, dựng lên khi phồng."""
        n = (760, 330, 0)[l]
        if not n: return []
        V, Fc, uv, Mp, Mt = [], [], [], [], []; side = (4, 3)[min(l, 1)]; g = 2.399963; back = np.array([-1.0, 0, 0]); used = 0; U0, U1 = np.interp(.66, -b.G[:, 32, 0][b.U > b.Ul], b.U[b.U > b.Ul]) if False else b.Ul + .30, b.U[-1] - .30
        for i in range(n):
            s = (i + .5) / n; U = U0 + (U1 - U0) * s; t = (i * .6180339887) % 1.0; P, N = [v[0] for v in b.at(np.array([U]), np.array([t]))]; sg = -1 if i % 2 else 1; m = np.array([1, sg, 1.0]); a0 = np.interp(U, b.U, b.arc[:, 0]); a1 = np.interp(U, b.U, b.arc[:, 1]); 
            if np.linalg.norm(P - b.eye["c"]) < b.eye["r"] * 1.35 or a0 + a1 < .35: continue
            N = N / np.linalg.norm(N); u = back - N * back.dot(N); u /= np.linalg.norm(u); w = np.cross(N, u); r = .0105; base = [P - N * .006 + (u * math.cos(2 * math.pi * k / side) + w * math.sin(2 * math.pi * k / side)) * r for k in range(side)]; L = .052 + .02 * ((i * .7548777) % 1)
            pts = np.array([*base, P + N * .010 + u * L * .62]); q = puff(P[None])[0]; nq = puff((P + N * .02)[None])[0] - q; nq /= np.linalg.norm(nq); k = np.array([(v - P) for v in base]); pq = np.array([*(q + k * 1.25), q + nq * L * 1.45 + u * .012]); dt = thin(P[None])[0] - P; o = len(V)
            V += list(pts * m); Mp += list(pq * m); Mt += list((pts + dt) * m); Fc += [(o + j, o + (j + 1) % side, o + side)[::sg] for j in range(side)]; uv += [(U, a0 - t * (a0 + a1))] * (side + 1); used += 1
        x = Mesh(np.array(V), Fc, np.array(uv)); x.name, x.kind, x.morph = "Spines", "own", [np.array(Mp), np.array(Mt), x.V, x.V]; return [x]
    return dict(name="Puffer", body=b, fins=F, pec=pc, paint=paint, tail=(-1.0, .008), rows=40, puff=puff, thin=thin, extra=spines, dorsal_x=-.56, anal_x=-.60, jaw=dict(x=.74, z=-.03, open=26, lift=9, lip=.12, push=.0, soft=.14, sad=.0), iris=dict(pupil=.42, iris=[(0, "#0a0c0c"), (.42, "#f1c44a"), (.55, "#d08a22"), (.72, "#7f7a2e"), (.88, "#3f6b58"), (1, "#22261a")], rim="#1a1408", metal=.35), icon=2.65, eye_px=1.2)


# ================================================================ cá cơm, dài 1 đơn vị
def anchovy():
    b = Body([S(.30, .0, -.02, .008), S(.38, .008, -.030, .022), S(.455, -.0125, -.0165, .026, back=.10, xb=.445), S(.482, -.012, -.018, .028, back=.11, xb=.466), S(.492, .002, -.028, .030, back=.10, xb=.458), S(.478, .020, -.040, .034, back=.06, xb=.425), S(.42, .042, -.058, .040, back=.02), S(.32, .064, -.075, .046), S(.18, .080, -.088, .050), S(.02, .083, -.088, .049), S(-.12, .074, -.076, .042), S(-.24, .056, -.054, .031), S(-.33, .038, -.034, .020), S(-.38, .033, -.028, .013), S(-.40, .028, -.022, .004)], 3, (1.05, 1.15), eye=(.415, .004, .036, (.06, 0, 0), .34))
    def paint(c):
        n = fbm(c.U * 30, c.V * 30, 3, 2); sh, rim, rnd = scales(c.C, c.R, 3); sk = 1 - sstep(.27, .33, c.X); z = c.Z + .008 * (n - .5); col = grad(z, [(-.085, "#dfe7ea"), (-.030, "#aebfc7"), (.004, "#c3d1d8"), (.020, "#a9c3cd"), (.034, "#46758a"), (.052, "#244f63"), (.085, "#16333f")]); col = col * (1 + sk * (.16 * (rnd - .5) - .10 * rim))[..., None]; band = bell(c.Z, .016, .007) * (c.X < .34); col = mix(col, hexc("#f6fbfc"), band * .7)
        g = bell(c.X - .335 + .5 * np.abs(c.Z + .02), 0, .005) * (c.X > .25); col = mix(col, col * .55, g * .6); col = mix(col, hexc("#6d8792"), (1 - sstep(.0, .012, c.U)) * .5); col = mix(col, hexc("#1a262b"), (1 - sstep(1.0, 1.2, c.eye)) * .5); return np.clip(col, 0, 1), .80 - .25 * sstep(.02, .05, c.Z), .0012 * sh * sk + .003 * g
    def finp(q): r, h = fin_base(q, 9, .5, .2, .0008); col = mix(hexc("#8fb0ba"), hexc("#3f6673"), r); return col, np.clip(.45 + .5 * np.maximum(r, 1 - sstep(0, .35, q.s)), 0, 1) * ragged(q, 9), .5 + 0 * q.s, h
    fork = [(0, .20), (.2, .175), (.42, .085), (.5, .07), (.58, .085), (.8, .175), (1, .20)]; p, n = b.side(.255, -.045)
    F = [fan("Tail", (-.385, 0, .003), (-1, 0, 0), (0, 0, 1), .060, 38, fork, finp, ("a", "a"), res=(17, 7)), ridge(b, "Dorsal", .02, -.10, True, [(0, .05), (.15, .078), (.5, .055), (1, .025)], [(0, 30), (1, 55)], finp, "a", .006, res=(8, 4)), ridge(b, "Anal", -.14, -.28, False, [(0, .045), (.3, .038), (1, .018)], [(0, 40), (1, 60)], finp, "a", .006, res=(8, 4)), fan("Pec_L", p - n * .004, (-.9, .25, -.35), (0, 0, 1), .018, 20, [(0, .07), (1, .05)], finp, ("a", "a"), res=(5, 4))]; F.append(mirror(F[3]))
    def sway(P, c, s): a = .012 + .085 * np.maximum(0, .42 - P[:, 0]) ** 1.6; q = P.copy(); q[:, 1] += a * (c * np.sin(7 * P[:, 0]) + s * np.cos(7 * P[:, 0])); return q
    return dict(name="Anchovy", body=b, fins=F, paint=paint, rows=26, unit=.2, sway=sway, lods=((3, 26, 9, .8, (4, 10)), (2, 10, 4, .42, (2, 6))), iris=dict(pupil=.44, iris=[(0, "#050607"), (.44, "#e8eef0"), (.75, "#c2ced3"), (1, "#5d6f77")], rim="#22343c", metal=.12), eye_px=1.3)


# ================================================================ cá đuôi gai xanh
def tang():
    b = Body([S(.58, .0, -.05, .02), S(.72, .02, -.08, .05), S(.850, -.052, -.058, .052, back=.040), S(.888, -.048, -.062, .054, back=.045), S(.888, -.020, -.090, .064, back=.040), S(.868, .025, -.130, .078, back=.025), S(.80, .135, -.215, .100, back=.01), S(.69, .262, -.310, .122), S(.52, .388, -.402, .142), S(.30, .462, -.462, .152), S(.05, .478, -.474, .148), S(-.20, .428, -.426, .128), S(-.44, .318, -.316, .096), S(-.64, .190, -.188, .062), S(-.78, .108, -.106, .040), S(-.90, .082, -.080, .028), S(-.98, .088, -.086, .020), S(-1.02, .080, -.078, .006)],
             3, (1.18, 1.18), eye=(.640, .148, .066, (.12, 0, .04), .42))
    def black(X, Z):
        """Mảng đen hình bảng màu: chạy từ mắt dọc lưng tới đuôi, vòng xuống ôm một khoang xanh sau vây ngực. Dương là trong mảng đen."""
        top = np.interp(X, [-1.0, -.7, -.4, -.1, .2, .45, .62, .75], [.02, .085, .215, .318, .345, .285, .205, .10]); low = np.interp(X, [-1.0, -.8, -.62, -.40, -.15, .10, .25, .36], [-.02, -.045, -.105, -.165, -.165, -.090, .0, .10]); band = np.minimum(top - Z, Z - low) * sstep(.74, .60, X); hole = 1 - np.sqrt(((X - .045) / .235) ** 2 + ((Z - .105 + .16 * X) / .098) ** 2); tail = np.minimum(np.minimum(X + .985, -.52 - X), .10 - np.abs(Z)); return np.maximum(np.minimum(band, -hole * .10), 0 * X - 1) if False else np.minimum(band, -hole * .10)
    def paint(c):
        n = fbm(c.U * 8, c.V * 8, 4, 2); sh, rim, rnd = scales(c.C, c.R, 3); sk = sstep(.03, .16, c.U) * sstep(.02, .10, c.half); col = grad(c.Z + .06 * (n - .5), [(-.46, "#2f7de8"), (-.20, "#1765e0"), (.10, "#0f52d2"), (.32, "#0a3fb4"), (.46, "#082c86")]); col = col * (1 + sk * (.10 * (rnd - .5) - .12 * rim) + .12 * (fbm(c.U * 46, c.V * 46, 3, 5) - .5))[..., None]; d = black(c.X, c.Z) + .010 * (n - .5); col = mix(col, hexc("#07091a") * (1 + .5 * sh * sk)[..., None], sstep(-.006, .010, d)); col = mix(col, hexc("#3f97ff"), bell(d, -.012, .010) * .30)
        y = np.minimum(-.80 - c.X, .070 - np.abs(c.Z) * 1.0 + .25 * (-.80 - c.X)); col = mix(col, hexc("#f6c71c"), sstep(-.010, .012, y)); sp = bell(c.Z, .0, .010) * sstep(-.70, -.72, c.X) * (1 - sstep(-.815, -.835, c.X) * 1) * (c.X > -.84); col = mix(col, hexc("#e9d78a"), sp * .85); gh, ge = gill(c, [(-.24, .56), (-.12, .485), (.02, .455), (.14, .47), (.22, .52)], .010); col = mix(col, col * .45, ge * .7)
        lip = bell(c.U, .020, .024); col = mix(col, hexc("#22365f"), lip * .7); col = mix(col, MOUTH, 1 - sstep(-.018, .003, c.U)); nos = np.hypot(c.X - .735, c.Z - .098); col = mix(col, hexc("#050a1c"), 1 - sstep(.006, .012, nos)); col = mix(col, hexc("#060a1c"), (1 - sstep(1.0, 1.16, c.eye)) * .85); return np.clip(col, 0, 1), .60 + .10 * sh * sk, .0030 * sh * sk + gh + .008 * sp + .0018 * fbm(c.U * 60, c.V * 60, 3, 8)
    def finp(n, kind="edge", alpha=.92, notch=.03):
        def f(q):
            r, h = fin_base(q, n, .5); e = ragged(q, n, notch); col = grad(q.s, [(0, "#0c45be"), (.6, "#1259da"), (1, "#1b66e4")])
            if kind == "edge": col = mix(col, hexc("#082a80"), r * .4); col = mix(col, hexc("#05070f"), sstep(.80, .90, q.s))
            if kind == "tail": side = sstep(.27, .37, np.abs(q.a - .5) + .03 * q.s); col = mix(grad(q.s, [(0, "#f3bd12"), (1, "#ffd93a")]), hexc("#d99a08"), r * .45); col = mix(col, hexc("#07091a"), side); col = mix(col, hexc("#1a5fe0"), sstep(.462, .485, np.abs(q.a - .5)) * .8)
            if kind == "pec": col = mix(col, hexc("#07091a"), sstep(.86, .97, q.a) * .7); y = sstep(.42, .62, q.s + .25 * (q.a - .5)); col = mix(col, mix(hexc("#f6c71c"), hexc("#c98f0a"), r * .5), y)
            return col, e * (alpha + (.98 - alpha) * np.maximum(r, 1 - sstep(0, .3, q.s))), .5 + 0 * q.s, h
        return f
    P, pc = pec(b, .43, -.075, (-.78, .60, -.08), .13, 40, [(0, .33), (.25, .36), (.55, .32), (.8, .25), (1, .17)], finp(15, "pec", .72), "Pec"); V = pelvic(b, .34, .035, .17, finp(5), "Pelvic", width=.06, ang=15)
    F = [fan("Tail", (-1.0, 0, .0), (-1, 0, 0), (0, 0, 1), .17, 33, [(0, .43), (.14, .385), (.35, .31), (.5, .295), (.65, .31), (.86, .385), (1, .43)], finp(16, "tail", .95), ("tailfin_01", "tailfin_02"), res=(22, 9)),
         ridge(b, "Dorsal", .50, -.80, True, [(0, .03), (.06, .085), (.2, .115), (.5, .130), (.78, .150), (.92, .125), (1, .05)], [(0, 34), (.5, 44), (1, 66)], finp(29, "edge", .94), "dorsal_02", res=(40, 7)), ridge(b, "Anal", .10, -.80, False, [(0, .03), (.10, .085), (.4, .115), (.75, .135), (.92, .115), (1, .05)], [(0, 40), (1, 66)], finp(23, "edge", .94), "anal_02", res=(30, 7)), P, mirror(P), V, mirror(V)]
    return dict(name="Tang", body=b, fins=F, pec=pc, paint=paint, tail=(-1.0, .0), rows=60, happy=HAPPY, dorsal_x=-.1, anal_x=-.35, jaw=dict(x=.76, z=-.055, open=26, lift=8, lip=.10, soft=.12, chin=.16), iris=dict(pupil=.52, iris=[(0, "#07080c"), (.52, "#c98a2a"), (.60, "#5a3a16"), (.78, "#14204a"), (1, "#0a1230")], rim="#05070f"), icon=2.45)


# ================================================================ cá lồng đèn (cá cần câu vực sâu)
def lantern():
    st = [(.10, .12, .16, -.16, .10, .10, -.02), (.32, .22, .42, -.06, .16, .24, -.03), (.560, .335, .800, .150, .235, .345, -.045), (.592, .350, .850, .165, .225, .362, -.050), (.592, .392, .872, .120, .205, .384, -.050), (.545, .440, .870, .020, .170, .408, -.045), (.430, .498, .800, -.140, .110, .440, -.030), (.260, .548, .640, -.320, .020, .462, -.010), (.050, .562, .400, -.460, -.100, .452, .005), (-.180, .520, .100, -.505, -.240, .402, .010), (-.390, .425, -.220, -.450, -.390, .314, .010), (-.560, .310, -.480, -.325, -.540, .218, .010), (-.710, .215, -.680, -.205, -.700, .138, .010), (-.840, .160, -.830, -.140, -.835, .082, .010), (-.930, .145, -.930, -.125, -.930, .044, .010), (-.975, .130, -.975, -.110, -.975, .012, .010)]
    b = Body(st, 3, (1.0, 1.0), eye=(.470, .300, .058, (.35, 0, .12), .52))
    def bump(q): return cells(q.U * 8.5, q.V * 8.5, 17, .85)
    def paint(c):
        n = fbm(c.U * 4.5, c.V * 4.5, 5, 21); f = fbm(c.U * 26, c.V * 26, 4, 23); col = grad(n * .7 + f * .3 + .12 * c.Z, [(.28, "#1a100d"), (.42, "#38221a"), (.55, "#5a3a2a"), (.70, "#7d5642"), (.85, "#9a735a")]); d, _, r = bump(c); wart = (1 - sstep(.06, .30, d)) * (r > .55) * sstep(.05, .16, c.U); col = mix(col, hexc("#a9826a"), wart * .55); wr = np.sin(c.U * 62 + 9 * n) * sstep(.04, .10, c.U) * (1 - sstep(.30, .60, c.U)); col = mix(col, hexc("#1a0e0b"), np.clip(-wr, 0, 1) * .28)
        lip = bell(c.U, .030, .030); col = mix(col, hexc("#6d2f2a"), lip * .75); col = mix(col, hexc("#1c0808"), 1 - sstep(-.05, .002, c.U)); col = mix(col, hexc("#0c0605"), (1 - sstep(1.0, 1.35, c.eye)) * .8); lat = np.zeros(c.X.shape)
        for i in range(9): x0 = .10 - .115 * i; z0 = .16 - .012 * i; e = np.hypot(c.X - x0, c.Z - z0); lat = np.maximum(lat, 1 - sstep(.008, .020, e))
        col = mix(col, hexc("#a8d8d2"), lat * .7); return np.clip(col, 0, 1), .62 - .15 * wart, .015 * wart + .009 * (f - .5) + .004 * wr - .006 * bell(c.eye, 1.25, .14)
    def finp(n, alpha=.72):
        def f(q): r, h = fin_base(q, n, .55, .20, .006); col = mix(grad(q.s, [(0, "#3a241b"), (.6, "#2a1a16"), (1, "#1c1210")]), hexc("#93705a"), r * .75); return col, ragged(q, n, .18, .07) * (alpha + (.98 - alpha) * np.maximum(r, 1 - sstep(0, .3, q.s))), .5 + 0 * q.s, h
        return f
    P, pc = pec(b, -.10, -.09, (-.80, .60, .05), .14, 40, [(0, .20), (.3, .25), (.6, .25), (1, .18)], finp(11), "Pec", bend=.08, res=(14, 6), mid=.13)
    def pr(q): col = mix(hexc("#4a2f24"), hexc("#7d5642"), .5 + .5 * np.sin(q.s * 90)); g = sstep(.80, .87, q.s); k = np.cos(q.a * 2 * math.pi * 4) * .5 + .5; col = mix(col, mix(hexc("#7ff5e6"), hexc("#eafff8"), sstep(.90, .98, q.s)), g); return col, np.ones(q.s.shape, np.float32), .6 + .3 * g, .003 * k * (1 - g)
    LURE = (1.115, 0, .640); rod = Rod("Rod", [(.330, 0, .505), (.350, 0, .640), (.440, 0, .800), (.620, 0, .905), (.840, 0, .905), (1.010, 0, .820), (1.080, 0, .730), (1.104, 0, .690), (1.114, 0, .640), (1.118, 0, .592), (1.117, 0, .556), (1.116, 0, .545)], [.030, .021, .016, .014, .012, .012, .016, .044, .066, .058, .030, .004], (.30, .85), pr, ("dorsal_01", "dorsal_02"), glow=lambda s: sstep(.80, .87, s) * .95)
    def fil(q): return mix(hexc("#4a2f24"), hexc("#bff8ee"), sstep(.6, 1, q.s)), np.clip(.92 - .3 * q.s, 0, 1), .5 + 0 * q.s, 0 * q.s
    F = [fan("Tail", (-.95, 0, .010), (-1, 0, 0), (0, 0, 1), .25, 36, [(0, .32), (.2, .42), (.5, .46), (.8, .42), (1, .32)], finp(9), ("tailfin_01", "tailfin_02"), res=(19, 8)), ridge(b, "Dorsal", -.42, -.84, True, [(0, .05), (.25, .20), (.6, .235), (1, .10)], [(0, 35), (1, 62)], finp(7), "tailfin_01", res=(15, 6)), ridge(b, "Anal", -.46, -.84, False, [(0, .05), (.3, .18), (.6, .20), (1, .08)], [(0, 38), (1, 62)], finp(6), "anal_02", res=(13, 6)), rod, P, mirror(P)]
    def teeth(b, l):
        """Răng kim dài ngắn xen kẽ, hơi cong vào trong họng."""
        V, Fc, sg, jl = [], [], [], np.searchsorted(b.dense, b.Tl) - 3; G = b.G[jl]; J = lambda i, k: (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1; m = (4, 3, 3)[l]; at = lambda t: np.array([np.interp(t * 64, np.arange(65), G[:, k]) for k in range(3)]); mid = at(.5)
        for up, n, L in ((1, 8, .125), (0, 9, .165)):
            for i in range(-n, n + 1):
                if l == 2 and i % 2: continue
                f = abs(i) / n * .84; t = f * .5 if up else 1 - f * .5; k = J(i, up); ln = L * (.50 + .75 * k) * (1 - .50 * f); r = .0115 + .006 * k; p = at(np.clip(t, 0, 1)) + np.array([-.010, 0, 0]); sd = -1 if i < 0 else 1; tan = at(min(1, t + .02)) - at(max(0, t - .02)); tan /= np.linalg.norm(tan) + 1e-9; opp = np.array([mid[0] + .30, 0 if abs(i) < 2 else p[1] * .85, (p[2] - ln) if up else (p[2] + ln)]); ax = opp - p; ax[0] = np.clip(ax[0], -.25 * ln, .1 * ln); ax /= np.linalg.norm(ax); u = np.cross(ax, tan); u /= np.linalg.norm(u) + 1e-9; w = np.cross(ax, u); bend = np.array([-.18 * ln, 0, 0]); o = len(V)
                for s, q in ((0, 1), (.55, .62)): V += [(p - ax * .012 + ax * ln * s + bend * s * s + (u * math.cos(2 * math.pi * j / m) + w * math.sin(2 * math.pi * j / m)) * r * q) * [1, sd, 1] for j in range(m)]
                V.append((p + ax * ln + bend) * [1, sd, 1]); sg += [(1 if up else -1) * .55] * (2 * m + 1); Fc += [(o + j, o + (j + 1) % m, o + m + (j + 1) % m, o + m + j) for j in range(m)] + [(o + m + j, o + m + (j + 1) % m, o + 2 * m) for j in range(m)]
        x = Mesh(np.array(V), Fc, np.zeros((len(V), 2)), np.array(sg)); x.cell, x.name, x.kind = "ivory", "Teeth", "teeth"; return [x]
    return dict(name="Lantern", body=b, fins=F, pec=pc, paint=paint, tail=(-.95, .010), rows=40, happy=HAPPY_BIG, extra=teeth, dorsal_x=.33, anal_x=-.62, points=dict(lure=LURE), jaw=dict(x=.235, z=-.045, open=20, lift=9, lip=.30, push=.0, soft=.20, chin=.75, sad=.0), iris=dict(pupil=.50, iris=[(0, "#030404"), (.50, "#8fe0d6"), (.70, "#3f8f92"), (1, "#0f2a30")], rim="#0a0605", metal=.2), icon=2.75, eye_px=1.8)


# ================================================================ cá mập đầu búa
def hammer():
    st = [(.42, -.07, .42, -.11, .42, .03, -.09), (.58, -.060, .56, -.150, .50, .078, -.105), (.712, -.107, .690, -.115, .575, .094, -.114), (.742, -.108, .710, -.125, .575, .105, -.114), (.790, -.099, .688, -.144, .592, .120, -.105), (.880, -.082, .650, -.166, .660, .140, -.080), (.955, -.060, .610, -.180, .770, .150, -.052), (.992, -.032, .565, -.190, .848, .152, -.026), (.990, .006, .520, -.200, .852, .150, -.002), (.940, .042, .470, -.210, .790, .148, .016), (.850, .078, .420, -.220, .700, .146, .022), (.720, .122, .350, -.232, .600, .154, .018), (.550, .172, .260, -.242, .470, .174, .012), (.340, .222, .13, -.248, .260, .198, .008), (.10, .248, -.03, -.242, .03, .206, .006), (-.15, .236, -.24, -.218, -.20, .188, .010), (-.42, .188, -.48, -.168, -.45, .150, .014), (-.70, .122, -.72, -.104, -.71, .100, .016), (-.92, .078, -.92, -.054, -.92, .064, .018), (-1.06, .056, -1.06, -.024, -1.06, .044, .018), (-1.13, .046, -1.13, -.010, -1.13, .028, .018), (-1.18, .028, -1.18, .006, -1.18, .006, .016)]
    def warp(P):
        """Kéo đầu ra hai bên thành cánh búa: rộng nhất ở mép trước, mỏng dần ra đầu cánh, mép sau cắt gần vuông với thân; mép trước lượn nhẹ, có bốn khía."""
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = sstep(.655, .775, x); a = np.clip(np.abs(y) / .150, 0, 1); out = a * k; q = P.copy(); q[..., 1] = y * (1 + 2.75 * k * sstep(.0, .55, a)); q[..., 2] = -.020 + (z + .020) * (1 - .30 * out) + .030 * out ** 2; q[..., 0] = x - .055 * out ** 2 - .016 * k * sstep(.86, .97, x) * (np.exp(-(a / .10) ** 2) + np.exp(-((a - .55) / .10) ** 2)); return q
    b = Body(st, 3, (1.0, 1.0), eye=(.800, .010, .036, (.06, 0, .02), .46), warp=warp); G5 = [.440, .398, .356, .314, .272]
    def tone(X, Y, Z, U, V):
        n = fbm(U * 4, V * 7, 5, 51); m = fbm(U * 16, V * 22, 3, 53); hd = sstep(.62, .74, X); line = (-.045 + .045 * sstep(-.3, -1.0, X)) * (1 - hd) + (-.030 + .040 * np.clip(np.abs(Y) / .5, 0, 1)) * hd + .070 * (n - .5) * (1 - .6 * hd) + .02 * (m - .5); top = grad(Z + .06 * (n - .5), [(-.05, "#9a9077"), (.06, "#857b63"), (.16, "#6a624f"), (.25, "#544e41")]) * (1 + .20 * (n - .5) + .10 * (m - .5))[..., None]; low = grad(Z, [(-.24, "#ebe9e0"), (-.10, "#f1efe7"), (0, "#ddd9cc")]) * (1 + .06 * (m - .5))[..., None]; return mix(low, top, sstep(-.016, .014, Z - line))
    def paint(c):
        col = tone(c.X, c.Y, c.Z, c.U, c.V); h = .0016 * fbm(c.U * 90, c.V * 90, 2, 3) + .0010 * fbm(c.U * 12, c.V * 12, 3, 4); s = np.zeros(c.X.shape, np.float32)
        for i, x0 in enumerate(G5): L = .100 - .008 * i; z = (c.Z + .035 - .003 * i) / L; on = 1 - sstep(.82, 1.0, np.abs(z)); d = c.X - x0 - .022 * z * z + .010 * z; s = np.maximum(s, bell(d, 0, .0058) * on); h = h + .009 * sstep(-.002, .004, d) * np.exp(-np.maximum(d, 0) / .020) * on - .008 * bell(d, -.003, .006) * on
        col = mix(col, hexc("#29251c"), s * .85); a = np.abs(c.Y); nos = np.hypot((c.X - .885 + .06 * a) * 1.2, (a - .400) * .55); hole = (1 - sstep(.012, .024, nos)) * (c.Z < .03); col = mix(col, hexc("#1c1913"), hole * .9); h = h - .008 * hole; d, _, r = cells(c.X * 48, c.Y * 48, 7, .9); pore = (1 - sstep(.10, .18, d)) * (r > .45) * sstep(.74, .80, c.X) * (c.Z < -.01); col = mix(col, col * .62, pore * .6); h = h - .0022 * pore
        gum = bell(c.U, .004, .020); col = mix(col, hexc("#b07a70"), gum * .55); col = mix(col, hexc("#74332f"), 1 - sstep(-.03, .0, c.U)); lat = bell(c.V - .060, 0, .004) * sstep(.2, 0, c.X); col = mix(col, col * .82, lat * .5); col = mix(col, hexc("#221f18"), (1 - sstep(1.0, 1.25, c.eye)) * .75); return np.clip(col, 0, 1), .42 + .1 * fbm(c.U * 6, c.V * 6, 2, 9), h
    def finp(white=False, tip="#3a352b"):
        def f(q):
            n = fbm(q.a * q.w * 9, q.s * q.L * 9, 4, 12); a = q.a; col = grad(q.s, [(0, "#756c56"), (.6, "#665e4b"), (1, "#4a4437")]) * (1 + .25 * (n - .5))[..., None]
            if white: under = sstep(.495, .505, a); a = 1 - np.abs(2 * a - 1); w = grad(q.s, [(0, "#efede4"), (.72, "#e3e0d4"), (.9, "#7a7566"), (1, "#2f2b23")]) * (1 + .1 * (n - .5))[..., None]; col = mix(col, w, under)
            col = mix(col, hexc(tip), sstep(.86, 1.0, a + .08 * (n - .5)) * .5); return np.clip(col, 0, 1), np.ones(q.s.shape, np.float32), .40 + 0 * q.s, .0022 * np.sin(a * 60 + 8 * q.s) * sstep(.45, .9, a) + .002 * fbm(q.a * 70, q.s * 70, 2, 5)
        return f
    def W(name, org, span, L, table, bones, white=False, **k): fn, size, side = wing(org, span, L, table, k.pop("chord", (-1, 0, 0))); return Foil(name, fn, size, finp(white), bones, side=side, two=white, **k)
    p, n = b.side(.215, -.140); Pc = W("Pec_L", p - n * .03 + [.05, 0, 0], (-.14, .80, -.58), .47, [(0, 0, .25), (.08, .008, .242), (.3, .058, .240), (.6, .150, .285), (.85, .262, .355), (.96, .330, .398), (1, .365, .405)], ("pec_01_L", "pec_02_L"), white=True, thick=.10, chord=(-1, .10, .02)); o = b.edge(-.44, False); Pv = W("Pelvic_L", o + [0, .045, .03], (-.25, .55, -.75), .16, [(0, 0, .16), (.5, .06, .16), (1, .17, .20)], ("tail_01", "tail_01"), white=True, res=(6, 5), thick=.12); T = np.array([-1.10, 0, .016])
    F = [W("TailUp", T, (-.42, 0, 1), .66, [(0, -.08, .15), (.06, -.04, .150), (.2, .02, .155), (.45, .070, .180), (.72, .125, .205), (.82, .150, .250), (.94, .190, .245), (1, .215, .235)], ("tailfin_01", "tailfin_02"), res=(16, 6), thick=.13), W("TailLo", T, (-.10, 0, -1), .33, [(0, -.08, .15), (.06, -.04, .155), (.2, .035, .170), (.5, .120, .215), (.8, .215, .275), (1, .290, .308)], ("tailfin_01", "tailfin_02"), res=(11, 6), thick=.13),
         W("Dorsal", b.edge(.13, True) + [.075, 0, -.040], (0, 0, 1), .520, [(0, -.06, .36), (.07, -.01, .345), (.14, .020, .318), (.35, .095, .285), (.6, .200, .320), (.82, .310, .385), (.95, .395, .440), (1, .440, .452)], ("spine", "dorsal_02"), res=(16, 7), thick=.10, tip=.35), W("Dorsal2", b.edge(-.74, True) + [.03, 0, -.016], (0, 0, 1), .105, [(0, 0, .12), (.4, .035, .100), (1, .10, .17)], ("tail_02", "tail_02"), res=(5, 4)), W("Anal", b.edge(-.72, False) + [.03, 0, .016], (0, 0, -1), .115, [(0, 0, .13), (.4, .040, .105), (1, .11, .17)], ("tail_02", "tail_02"), res=(5, 4)), Pc, mirror(Pc), Pv, mirror(Pv)]
    def teeth(b, l):
        if l == 2: return []
        V, Fc, sg, jl = [], [], [], np.searchsorted(b.dense, b.Tl) - 4; G = b.G[jl]
        for up, n, L in ((1, 9, .026), (0, 8, .022)):
            for i in range(-n, n + 1):
                f = abs(i) / n * .84; t = f * .5 if up else 1 - f * .5; w = .0075; P = lambda t: np.array([np.interp(t * 64, np.arange(65), G[:, k]) for k in range(3)]); a, c = P(np.clip(t - w * .5, 0, 1)), P(np.clip(t + w * .5, 0, 1)); m = (a + c) / 2; s = -1 if i < 0 else 1
                if i == 0: a, c = m + [0, .008, 0], m - [0, .008, 0]
                q = [a, c, m - [.010, 0, 0], m + [-.004, 0, (-L if up else L) * (1 - .45 * f)]]; o = len(V); V += [v * [1, s, 1] for v in q]; sg += [(1 if up else -1) * .55] * 4; Fc += [(o, o + 1, o + 3), (o + 1, o + 2, o + 3), (o + 2, o, o + 3)]
        m = Mesh(np.array(V), Fc, np.zeros((len(V), 2)), np.array(sg)); m.cell, m.name, m.kind = "ivory", "Teeth", "teeth"; return [m]
    return dict(name="Hammer", body=b, fins=F, pec=dict(org=p, out=(-.30, .75, -.55), mid=.22), paint=paint, tail=(-1.10, .016), tail_len=.4, rows=60, happy=HAPPY_BIG, extra=teeth, dorsal_x=0, anal_x=-.7, jaw=dict(x=.575, z=-.116, open=30, lift=2, lip=.20, push=.0, soft=.08, sad=.0), iris=dict(pupil=.55, iris=[(0, "#060606"), (.55, "#14140f"), (.62, "#a99a5a"), (.85, "#6d6238"), (1, "#23211a")], rim="#0f0e0a", metal=.1), icon=2.75, eye_px=2.4)


def make(n): return dict(Clown=clown, Grouper=grouper, Shark=shark, Puffer=puffer, Anchovy=anchovy, Tang=tang, Lantern=lantern, Hammer=hammer)[n]()

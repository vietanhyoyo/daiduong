"""San hô, sinh vật đáy, tàu đắm, rương, bình cổ, cột đền, đồ phát sáng dưới vực -> blender/reef.blend và web/data/reef.{bin,json}
Màu nằm ở từng đỉnh, vân thịt san hô, gỗ, đá do bộ vẽ phủ thêm. Chạy: Blender --background --factory-startup --python blender/scripts/build_reef.py -- web/data
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantkit import *
setup(os.path.abspath(sys.argv[-1])); H = hexc; still = lambda t, e: (0, 0, 0, 0, 0); fr = lambda v, s=1.0, o=0.0: mn.fractal(Vector(np.asarray(v) * s) + Vector((o, o * 1.7, o * .3)), 1, 2, 4)
def basis(n, spin=0.0): n = unit(n); a = np.array([1.0, 0, 0]) if abs(n[0]) < .8 else np.array([0, 1.0, 0]); x = unit(a - n * a.dot(n)); y = np.cross(n, x); c, s = math.cos(spin), math.sin(spin); return np.stack([x * c + y * s, y * c - x * s, n], 1)
def merge(p, q, at=(0, 0, 0), n=UP, s=1.0, spin=0.0):
    """Gắn cụm q vào p tại điểm at, mọc theo hướng n."""
    B = basis(n, spin); k = 0
    for V, U, C, W in zip(q.V, q.U, q.C, q.W): W = W.copy(); W[:, 0] *= s; p.V.append(V @ B.T * s + np.asarray(at)); p.U.append(U); p.C.append(C); p.W.append(W)
    p.F += [tuple(i + p.n for i in f) for f in q.F]; p.n += q.n; return p
def turned(p, prof, seg, col, at=(0, 0, 0), n=UP, warp=None, W=None):
    """Khối tròn xoay: prof là [(bán kính, cao)], warp(a, t) nhân bán kính."""
    m = len(prof); V, w, c = [], [], []; B = basis(n)
    for j, (r, z) in enumerate(prof):
        for i in range(seg): a = TAU * i / seg; t = j / (m - 1); k = r * (warp(a, t) if warp else 1); V.append(B @ np.array([k * math.cos(a), k * math.sin(a), z]) + np.asarray(at)); w.append(W(t) if W else (0,) * 5); c.append(col(t, a))
    p.add(V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(m - 1) for i in range(seg)], np.zeros((len(V), 2)), w, c)
def send(name, p, shine=.35, sway=False): m, N, C, mo = p.data(); ship(name, m, N, np.clip(C, 0, 1), mo if sway else [], shine)

# ------------------------------------------------------------------ san hô
def stag(seed, stems, lv, base, tip, L=.34, r0=.036):
    r = np.random.default_rng(seed); p = Plant()
    def grow(P0, d, rad, l, k):
        side = unit(np.cross(d, r.normal(size=3))); s = np.array([0, .4, .8, 1.0]); P = P0 + d * (l * s)[:, None] + side * (.10 * l * np.sin(s * 2.4))[:, None] + UP * (.10 * l * s ** 2)[:, None]; end = k == 0; R = rad * (np.array([1, .86, .62, .22]) if end else np.array([1, .92, .84, .78])); f = 1 - k / lv
        p.tube(P, R, "", still, 6 if k > 0 else 5, lambda t, a: mix(base * (.72 + .3 * f), tip, float(sstep(.45, 1, t)) if end else 0) * (1 + .10 * math.sin(a * 3 + t * 9)))
        if k:
            for j in range(3 if r.random() < .75 else 2): a = TAU * (j / 3 + r.random() * .22); e = basis(d) @ np.array([math.cos(a), math.sin(a), 0]); q = .50 + .5 * (j == 0) if j < 2 else .75; grow(P[0] + (P[-1] - P[0]) * q, unit(d * (.75 + .3 * r.random()) + e * (.62 + .3 * r.random()) + UP * .28), rad * .76, l * (.62 + .22 * r.random()), k - 1)
    for i in range(stems): a = TAU * i / stems + r.normal() * .3; grow(np.array([.06 * math.cos(a), .06 * math.sin(a), -.03]), unit([math.cos(a) * .75, math.sin(a) * .75, .9 + .4 * r.random()]), r0, L * (.8 + .4 * r.random()), lv)
    return p
def dome(seed, kind, lo, hi, R=.42, flat=.72, n=44, k=3.4):
    """San hô khối: não (rãnh ngoằn ngoèo) hoặc sao (nụ tròn)."""
    r = np.random.default_rng(seed); o = r.random() * 40; p = Plant(); V, C, F = [], [], []; m = n // 2 + 6
    for j in range(m + 1):
        ph = (j / m) * 1.95
        for i in range(n * 2):
            a = TAU * i / (n * 2); d = np.array([math.sin(ph) * math.cos(a), math.sin(ph) * math.sin(a), math.cos(ph)]); lump = 1 + .16 * fr(d, 1.3, o); w = fr(d, 1.5, o + 9) * 2.6 + fr(d, 4.0, o + 3) * .5
            if kind == "brain": g = abs(math.sin(math.pi * (k * w))); g = g ** .7
            else: g = mn.voronoi(Vector(d * 7) + Vector((o, 0, 0)))[0]; g = float(1 - sstep(.10, .42, g[0]))
            q = d * R * lump * (1 + .055 * g); q[2] *= flat; V.append(q); C.append(mix(lo, hi, g) * (.55 + .45 * float(sstep(-.10, .22, q[2]))) * (1 + .22 * fr(d, 3, o)))
    N = n * 2; F = [(j * N + i, (j + 1) * N + i, (j + 1) * N + (i + 1) % N, j * N + (i + 1) % N) for j in range(m) for i in range(N)]; p.add(V, F, np.zeros((len(V), 2)), np.zeros((len(V), 5)), C); return p
def table(seed, tiers, lo, hi, R=.52):
    r = np.random.default_rng(seed); p = Plant()
    for t in range(tiers):
        o = r.random() * 30; at = np.array([.10 * r.normal() * t, .08 * r.normal() * t, .20 * t]); q = R * (1 - .22 * t); h = .26 + .02 * t; wav = lambda a, k: 1 + (.13 * fr([math.cos(a), math.sin(a), 0], 2.2, o) + .05 * math.sin(a * 13 + o)) * k; prof = [(.05, -.05), (.055, h * .5), (.10, h * .86), (q * .55, h), (q * .92, h + .045), (q, h + .062), (q * .98, h + .082), (q * .8, h + .080), (q * .5, h + .060), (q * .2, h + .045), (.001, h + .04)]
        seg = 60; V, C = [], []
        for j, (rr, z) in enumerate(prof):
            for i in range(seg): a = TAU * i / seg; k = min(1, rr / q); x = np.array([rr * wav(a, k) * math.cos(a), rr * wav(a, k) * math.sin(a), z + .05 * k * fr([math.cos(a) * k, math.sin(a) * k, 0], 1.7, o + 5) + (.012 * abs(math.sin(a * 21 + j * 2.1)) if j > 5 else 0)]); V.append(x + at); C.append((mix(lo * .55, lo, k) if j < 4 else mix(lo, hi, float(sstep(.72, 1, k)))) * (1 + .25 * fr(x, 9, o)))
        p.add(V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)], np.zeros((len(V), 2)), np.zeros((len(V), 5)), C)
    return p
def fan(seed, S, lo, hi, depth=3):
    r = np.random.default_rng(seed); p = Plant(); W0 = lambda P: (.11 * S * max(0, P[2] / S) ** 1.5, 1.4 * P[2] / S + .5 * P[0], .35, 1, .1); tw = r.random() * 9
    def chain(Q, rad, c):
        n = len(Q); V = []
        for i in range(n): d = unit(Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]); x = unit(np.cross(d, [0, 1, .01])); y = np.array([0, .7, 0]); V += [Q[i] + x * rad[i], Q[i] - x * rad[i] * .6 + y * rad[i], Q[i] - x * rad[i] * .6 - y * rad[i]]
        p.add(V, [(3 * j + i, 3 * j + (i + 1) % 3, 3 * j + 3 + (i + 1) % 3, 3 * j + 3 + i) for j in range(n - 1) for i in range(3)], np.zeros((3 * n, 2)), [W0(v) for v in V], [x for x in c for _ in range(3)])
    def grow(P0, a, l, k, rad):
        n = 4 if k else 2; side = 1 if r.random() < .5 else -1; Q = [P0]; sub = []
        for i in range(n):
            a2 = a + r.normal() * .13; q = Q[-1] + np.array([math.sin(a2), .10 * math.sin(Q[-1][2] * 6 + tw), math.cos(a2)]) * l / n
            if q[2] < .02: break
            Q.append(q)
            if k and not (k == 1 and i % 2):
                for s in (-1, 1) if k > 1 else (side,): sub.append((q, a + s * (.62 + .25 * r.random()), l * (.62 - .05 * i), k - 1, rad * .62))
                side = -side
        if len(Q) > 1: chain(Q, [rad * (1 - .15 * i) for i in range(len(Q))], [mix(lo, hi, min(1, .25 * (4 - k) + .15 * i)) for i in range(len(Q))])
        for q in sub: grow(*q)
    for a in (-.62, -.12, .42): grow(np.array([0, 0, -.03]), a, S * .62, depth, .019 * S)
    return p
def sponge(seed, n, lo, hi):
    r = np.random.default_rng(seed); p = Plant()
    for i in range(n): a = i * 2.4; q = .15 * math.sqrt(i); h = (.62 - .30 * q / .4) * (.75 + .5 * r.random()); R = .055 + .03 * r.random(); lean = np.array([math.cos(a) * q * 1.3, math.sin(a) * q * 1.3, 1]); o = r.random() * 20; prof = [(R * .7, -.05), (R * .85, h * .15), (R, h * .4), (R * 1.08, h * .7), (R * 1.15, h * .93), (R * 1.06, h), (R * .86, h * .985), (R * .74, h * .9), (R * .62, h * .6)]; turned(p, prof, 14, lambda t, a, o=o: mix(lo, hi, t if t < .66 else 1) * (1 if t < .75 else .30) * (1 + .14 * math.sin(a * 7 + t * 20 + o)), (q * math.cos(a), q * math.sin(a), 0), lean, lambda a, t, o=o: 1 + .09 * math.sin(a * 7 + t * 5 + o) + .06 * math.sin(t * 34 + o))
    return p
def leather(seed, n, lo, hi):
    r = np.random.default_rng(seed); p = Plant(); turned(p, [(.13, -.05), (.12, .06), (.115, .14), (.17, .22), (.27, .28), (.24, .32), (.10, .345), (.001, .35)], 26, lambda t, a: lo * (.7 + .4 * t), warp=lambda a, t: 1 + .12 * math.sin(a * 5 + 2) * t)
    for i in range(n): q = math.sqrt((i + .5) / n); a = i * 2.39996; d = unit([math.cos(a) * q * 1.25, math.sin(a) * q * 1.25, 1]); L = .15 + .15 * r.random() * (1.2 - .5 * q); P0 = np.array([.25 * q * math.cos(a), .25 * q * math.sin(a), .325 - .05 * q * q]); t = np.array([0, .35, .7, .9, 1.0]); sd = np.cross(d, UP + .01) * r.normal() * .35; P = P0 + d * (L * t)[:, None] + sd * (L * t ** 2)[:, None] + UP * (.10 * L * t ** 2)[:, None]; ph = P0[0] * 3 + r.random() * .6; p.tube(P, .026 * np.array([1, .95, .9, .66, .16]), "", lambda q_, e, ph=ph, L=L: (.17 * L * q_ ** 1.4, ph + q_, 1, .5, 0), 6, lambda q_, a_: mix(lo, hi, float(sstep(.2, 1, q_))))
    return p
CO = dict(tan=(H("#7d6238"), H("#e8d9b0")), violet=(H("#574a72"), H("#c6b8dc")), teal=(H("#3d5c52"), H("#a9cbb0")), rose=(H("#8a4a52"), H("#f0c0b4")), ochre=(H("#8f6a22"), H("#e6c25a")), green=(H("#3f5a2a"), H("#a9b765")), plum=(H("#4d2450"), H("#a65a9a")), brown=(H("#4c3a22"), H("#b89a62")), coral=(H("#a8492f"), H("#f2a06e")))
send("stag0", stag(1, 6, 3, *CO["tan"])); send("stag1", stag(2, 5, 3, *CO["violet"], L=.30)); send("brain0", dome(3, "brain", H("#33401f"), H("#a99a58"))); send("star0", dome(4, "star", H("#6b4a2c"), H("#7fae7a"), .36, .85)); send("table0", table(5, 2, *CO["brown"])); send("table1", table(6, 1, *CO["teal"], R=.60))
send("fan0", fan(7, .95, *CO["plum"]), .25, True); send("fan1", fan(8, .80, *CO["ochre"]), .25, True); send("sponge0", sponge(9, 8, *CO["plum"])); send("sponge1", sponge(10, 6, *CO["ochre"])); send("leather0", leather(11, 60, H("#8a7440"), H("#d8c98a")), .35, True); send("leather1", leather(12, 46, *CO["rose"]), .35, True)
# mảng rạn: tảng đá phủ kín san hô, gom thành một khối để vẽ nhanh
def bommie(seed, wide):
    r = np.random.default_rng(seed); m, N, c, _ = rock(200 + seed, 4, .55 + .2 * r.random()); k = 1 / np.abs(m.V[:, :2]).max(); V = m.V * k * [wide, .8 * wide, .9]; V[:, 2] -= V[:, 2].min() + .10; m2 = Mesh(V, m.tri.tolist(), np.zeros((len(V), 2))); N = m2.normals(); p = Plant(); p.add(V, m.tri.tolist(), np.zeros((len(V), 2)), np.zeros((len(V), 5)), mix(c * .8, H("#7a5a5e"), .3)); used = []
    order = r.permutation(len(V)); names = list(CO); made = 0
    for i in order:
        if made >= 17 * wide or N[i, 2] < .15 or V[i, 2] < .10 or V[i, 1] > .45 * wide: continue
        s = .55 + .45 * r.random(); q = r.random(); size = {0: .36, 1: .30, 2: .40, 3: .26, 4: .28}[int(q * 5)] * s * 1.05
        if any(np.linalg.norm(V[i] - u) < (size + w) * .74 for u, w in used): continue
        cc = CO[names[r.integers(len(names))]]; z = int(q * 5); sd = int(r.integers(1000)); g = stag(sd, 4, 2, *cc, L=.36, r0=.040) if z == 0 else dome(sd, "brain" if r.random() < .5 else "star", cc[0] * .8, mix(cc[0], cc[1], .6), .34, .8, 20) if z == 1 else table(sd, 1, *cc, R=.46) if z == 2 else sponge(sd, 5, *cc) if z == 3 else leather(sd, 22, *cc); merge(p, g, V[i] - N[i] * .03, unit(N[i] + UP * .9), s, r.random() * 6); used.append((V[i], size)); made += 1
    return p
for i, w in enumerate((1.15, .85, 1.4)): send(f"reef{i}", bommie(i + 1, w))
# ------------------------------------------------------------------ sinh vật đáy
def starfish(lo, hi, seed=0):
    p = Plant(); r = np.random.default_rng(seed); nr, na = 16, 100; bend = r.normal(size=5) * .16; V, C, F = [], [], []; tilt = math.radians(52); ct, st_ = math.cos(tilt), math.sin(tilt)
    for up in (1, 0):
        for i in range(nr + 1):
            for j in range(na): a = TAU * j / na; k = 5 * a / TAU; c = abs((k + .5) % 1 - .5) * 2; arm = int(k + .5) % 5; e = .30 + .70 * (1 - c) ** 1.55; q = i / nr; rr = .30 * q * e; a2 = a + bend[arm] * (q * e) ** 2 * 1.4; ridge = math.sqrt(max(0, 1 - q ** 2.2)); h = (.052 * ridge * (1.15 - .75 * q * e) if up else -.004); bump = (.007 * max(0, math.sin(q * 34) * math.sin(a * 40)) + .006 * float(1 - sstep(.0, .16, c)) * max(0, math.sin(q * 46))) * ridge * up; x, y, z = rr * math.cos(a2 + .3), rr * math.sin(a2 + .3), h + bump; V.append([x, y * ct - z * st_ - .02, y * st_ + z * ct + .245]); C.append(mix(mix(lo, hi, min(1, bump * 150)), lo * .6, float(sstep(.75, 1, q)) * .5) * (1 + .2 * fr([x, y, 0], 12, seed)) if up else lo * .7)
    n = na
    for u in (0, 1):
        o = u * (nr + 1) * n
        for i in range(nr):
            for j in range(n): f = (o + i * n + j, o + (i + 1) * n + j, o + (i + 1) * n + (j + 1) % n, o + i * n + (j + 1) % n); F.append(f if u == 0 else f[::-1])
    p.add(V, F, np.zeros((len(V), 2)), np.zeros((len(V), 5)), C); return p
def perch(seed, q):  # sao biển bám trên hòn đá nghiêng về phía người xem
    m, N, c, _ = rock(300 + seed, 4, .8); V = m.V * 1.5; V[:, 1] += .20; V[:, 2] -= .02; q.add(V, m.tri.tolist(), np.zeros((len(V), 2)), np.zeros((len(V), 5)), c * .85); return q
send("starfish0", perch(1, starfish(H("#b8431f"), H("#f0a24c"), 1)), .3); send("starfish1", perch(2, starfish(H("#2f4f9c"), H("#7f9be0"), 2)), .3); send("starfish2", starfish(H("#a86a2a"), H("#f1d7a0"), 3), .3)
def urchin(seed):
    r = np.random.default_rng(seed); p = Plant(); turned(p, [(.001, -.02), (.09, 0), (.13, .05), (.135, .09), (.11, .14), (.06, .172), (.001, .18)], 20, lambda t, a: mix(H("#1d1420"), H("#4a2f55"), t))
    for i in range(210):
        z = 1 - 1.55 * (i + .5) / 210; a = i * 2.39996; q = math.sqrt(1 - z * z); d = unit([q * math.cos(a), q * math.sin(a), z] + r.normal(size=3) * .07); B = np.array([0, 0, .08]) + d * [.128, .128, .095]; L = .13 + .13 * r.random(); x = unit(np.cross(d, [.3, .2, 1])); y = np.cross(d, x); V = [B + (x * math.cos(k) + y * math.sin(k)) * .0052 for k in (0, 2.1, 4.2)] + [B + d * L]; p.add(V, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], np.zeros((4, 2)), np.zeros((4, 5)), [H("#2a1a30")] * 3 + [H("#7a5a8c")])
    return p
send("urchin", urchin(1), .75)
# ------------------------------------------------------------------ đồ vật cổ
RUST, MOSS = H("#5a3a26"), H("#5d6638")
def aged(c, V, s=3.0, o=0.0, moss=.6): f = fr(V, s, o); g = fr(V, s * 2.3, o + 7); return mix(mix(c * (1 + .35 * g), MOSS, moss * float(sstep(.05, .35, f))), H("#cfc4a8"), .5 * float(sstep(.30, .42, g)))
def bar(p, P, R, c, seg=8, moss=.5): P = np.asarray(P, float); T = lambda t, a: aged(c, [t * 3 + P[0][0], a * .3, P[0][2]], 3, 1, moss); p.tube(P, np.asarray(R, float), "", still, seg, T); return p
def arcp(c, r, a0, a1, n): return [np.array(c) + np.array([r * math.sin(a), 0, -r * math.cos(a)]) for a in np.linspace(a0, a1, n)]
q = Plant(); bar(q, [(0, 0, -.55), (0, 0, 0), (0, 0, .62)], [.055, .05, .042], RUST); bar(q, arcp((0, 0, .02), .57, -1.25, 1.25, 17), .03 + .035 * np.cos(np.linspace(-1.3, 1.3, 17)), RUST); bar(q, [(-.34, 0, .50), (0, 0, .50), (.34, 0, .50)], [.028, .04, .028], RUST); [bar(q, [(s * .54, 0, -.16), (s * .62, 0, -.02), (s * .43, 0, .02), (s * .54, 0, -.16)], [.02, .03, .03, .02], RUST, 6) for s in (-1, 1)]; bar(q, [(.10 * math.cos(a), .03, .70 + .10 * math.sin(a)) for a in np.linspace(0, TAU, 13)], [.02] * 13, RUST, 6)
for i in range(9): c = np.array([.10 + .085 * i, -.06, .60 - .09 * i - .012 * i * i]); f = np.array([.06, .0, -.05]) if i % 2 else np.array([.045, .045, -.05]); u = unit([1, 0, -1]); v = np.array([0, 1.0, 0]) if i % 2 else unit([1, 0, 1]); bar(q, [c + u * .062 * math.cos(a) + v * .036 * math.sin(a) for a in np.linspace(0, TAU, 9)], [.011] * 9, RUST, 5)
B = basis(unit([.42, -.30, 1])); q.V = [V @ B.T + [0, 0, .60] for V in q.V]; send("anchor", q, .4)
def amphora(): 
    p = Plant(); clay = H("#a8663e"); prof = [(.02, .0), (.05, .02), (.10, .10), (.17, .24), (.215, .40), (.215, .52), (.17, .64), (.085, .72), (.065, .80), (.07, .87), (.10, .91), (.105, .93), (.085, .935), (.055, .90), (.05, .78), (.04, .70)]; turned(p, prof, 30, lambda t, a: aged(mix(clay, H("#d79a6a"), .5 + .5 * math.sin(t * 60)) if t < .8 else H("#1c1210"), [math.cos(a) * .5, math.sin(a) * .5, t], 2.4, 3, .55))
    [bar(p, [(s * .06, 0, .86), (s * .125, 0, .875), (s * .165, 0, .81), (s * .175, 0, .70), (s * .150, 0, .61)], [.030, .028, .027, .028, .034], clay, 8, .12) for s in (-1, 1)]; B = basis(unit([.75, -.25, .55])); p.V = [V @ B.T + [-.25, 0, .10] for V in p.V]; return p
send("amphora", amphora(), .3)
def column(h, broken=True):
    p = Plant(); st = H("#b7ad98"); fl = lambda a, t: 1 - .055 * abs(math.sin(a * 9)) if .16 < t < .86 else 1; n = 18; prof = [(.30, -.1), (.30, .06), (.27, .07), (.26, .12), (.205, .15)] + [(.20 - .018 * k / n, .16 + (h - .16) * k / n) for k in range(n + 1)] + [(.10, h + .01), (.001, h)]; o = h * 9
    turned(p, prof, 54, lambda t, a: aged(st, [math.cos(a) * .4, math.sin(a) * .4, t * h], 2.2, o, .7), warp=fl); k = len(prof) * 54; V = p.V[0]; top = V[:, 2] > h - .35; V[top, 2] -= np.array([max(0, .16 + .30 * fr([v[0] * 3, v[1] * 3, 0], 1, o)) for v in V[top]]) if broken else 0; return p
send("column0", column(1.7), .25); q = merge(Plant(), column(1.15), (0, 0, 0)); d = column(1.0); merge(q, d, (.48, -.30, .17), unit([1, -.22, .06])); send("column1", q, .25)
def arch():
    p = Plant(); n, seg = 40, 26; V, C = [], []
    for i in range(n + 1):
        a = math.pi * (i / n) * 1.10 - .05 * math.pi; c = np.array([-1.25 * math.cos(a), 0, 1.35 * math.sin(a) - .15]); T = unit([1.25 * math.sin(a), 0, 1.35 * math.cos(a)]); x = np.cross(T, [0, 1.0, 0]); R = .30 + .20 * abs(math.cos(a)) ** 1.5
        for j in range(seg): b = TAU * j / seg; d = x * math.cos(b) + np.array([0, 1.15, 0]) * math.sin(b); q = c + d * R; k = 1 + .34 * fr(q, 1.7, 2) + .16 * fr(q, 5, 4); v = c + d * R * k; V.append(v); C.append(mix(mix(H("#5f574c"), H("#9a8d78"), .5 + fr(q, 3, 6)), H("#5b6236"), .6 * float(sstep(.1, .8, d[2]))))
    p.add(V, [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(n) for j in range(seg)], np.zeros((len(V), 2)), np.zeros((len(V), 5)), C); r = np.random.default_rng(8)
    for i in range(16): k = int(r.integers(len(V))); d = unit(V[k] - [0, 0, .4]); cc = list(CO.values())[int(r.integers(9))]; V[k][2] > .5 and merge(p, [fan(i, .5, *cc, 2), sponge(i, 4, *cc), stag(i, 4, 2, *cc), leather(i, 16, *cc)][i % 4], V[k] - d * .04, unit(d + UP * .6), .55)
    return p
send("arch", arch(), .25)
WOOD, IRON, GOLD = H("#6a4a2c"), H("#4a3d36"), H("#d9a93a")
def box(p, lo, hi, col, n=(6, 3, 4), warp=None):
    lo, hi = np.array(lo, float), np.array(hi, float)
    for ax in range(3):
        for s in (0, 1):
            u, v = [i for i in range(3) if i != ax]; nu, nv = n[u], n[v]; V = []
            for i in range(nu + 1):
                for j in range(nv + 1): x = np.zeros(3); x[ax] = (lo, hi)[s][ax]; x[u] = lo[u] + (hi[u] - lo[u]) * i / nu; x[v] = lo[v] + (hi[v] - lo[v]) * j / nv; V.append(warp(x) if warp else x)
            F = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]; e = np.cross(np.eye(3)[u], np.eye(3)[v])[ax] * (1 if s else -1); p.add(V, F if e > 0 else [f[::-1] for f in F], np.zeros((len(V), 2)), np.zeros((len(V), 5)), [col(np.asarray(x)) for x in V])
def plankc(c, k=7, o=0): return lambda x: aged(c * (.62 if abs((x[2] * k) % 1 - .5) > .42 else 1.0 + .16 * math.sin(math.floor(x[2] * k) * 2.3)), x, 2.6, o, .45)
def chest(lid):
    p = Plant(); W, D, Hh = .40, .25, .30
    if not lid:
        box(p, (-W, -D, 0), (W, D, Hh), plankc(WOOD, 10), (16, 6, 12)); box(p, (-W + .035, -D + .035, Hh - .05), (W - .035, D - .035, Hh + .004), lambda x: H("#2a1a10"), (2, 2, 1)); r = np.random.default_rng(4)
        for x in (-.27, .27): box(p, (x - .028, -D - .012, -.004), (x + .028, D + .012, Hh + .006), lambda v: aged(IRON, v, 5, 2, .25), (1, 4, 6))
        for i in range(74): a, b = r.uniform(-W + .06, W - .06), r.uniform(-D + .06, D - .06); z = Hh + .012 + .075 * (1 - (a / W) ** 2) * (1 - (b / D) ** 2) + r.random() * .012; turned(p, [(.001, -.006), (.036, -.006), (.039, 0), (.036, .006), (.001, .007)], 12, lambda t, q: mix(GOLD, H("#fff0b0"), .5 * t), (a, b, z), unit(UP + r.normal(size=3) * .5))
    else:
        n, m = 18, 20; V, C = [], []
        for i in range(n + 1):
            for j in range(m + 1): a = math.pi * j / m; x = -W + 2 * W * i / n; band = abs(abs(x) - .27) < .035; R = 1.05 if band else 1; q = np.array([x, -D - D * math.cos(a) * R, .17 * math.sin(a) * R]); V.append(q); C.append(aged(IRON, q, 5, 2, .25) if band else plankc(WOOD, 10, 3)(np.array([x, 0, j / m * 1.0])))
        w = m + 1; F = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n) for j in range(m)]; e = len(V); V += [[-W, -D, 0], [W, -D, 0]]; C += [WOOD * .5] * 2; F += [(e, j + 1, j) for j in range(m)] + [(e + 1, n * w + j, n * w + j + 1) for j in range(m)] + [(0, w * n, w * n + m, m)]; p.add(V, [f[::-1] for f in F], np.zeros((len(V), 2)), np.zeros((len(V), 5)), C)
        box(p, (-.05, -2 * D - .035, -.055), (.05, -2 * D + .01, .05), lambda v: mix(GOLD * .8, IRON, .3), (2, 1, 2))
    return p
send("chestB", chest(False), .45); send("chestL", chest(True), .4)
# ------------------------------------------------------------------ tàu gỗ đắm, dài chừng 10 đơn vị, mũi hướng -X, nghiêng về phía người xem
def wreck():
    p = Plant(); r = np.random.default_rng(6); L, nx, nz = 10.0, 84, 16; beam = lambda u: 1.45 * max(0, 1 - abs(2 * u - 1.08) ** 2.6) ** .62 + .06; keel = lambda u: .10 + 1.05 * max(0, .22 - u) ** 1.6 * 9 + .35 * max(0, u - .8) * 2; sheer = lambda u: 2.15 + 1.3 * (u - .52) ** 2 * 3 + (.75 if u > .74 else 0)
    def hull(u, v, side, inn=0): b, k, s = beam(u), keel(u), sheer(u); a = v ** .78; y = b * math.sin(min(1, a * 1.12) * math.pi / 2) ** .72 * (1 - .10 * max(0, v - .8) * 5 * .5); z = k + (s - k) * (.12 * a + .88 * a ** 1.7); return np.array([(u - .5) * L - 1.1 * max(0, .18 - u) * v * 2.4, side * (y - inn), z])
    hole = lambda u, v, side: (((u - .36) / .075) ** 2 + ((v - .52) / .20) ** 2 < 1 + .5 * math.sin(u * 160) or ((u - .66) / .050) ** 2 + ((v - .40) / .16) ** 2 < 1 + .4 * math.sin(u * 200 + 1) or ((u - .17) / .03) ** 2 + ((v - .72) / .10) ** 2 < 1) if side < 0 else ((u - .5) / .12) ** 2 + ((v - .7) / .25) ** 2 < 1
    miss = {(int(r.integers(nz)), int(r.integers(nx // 6))) for _ in range(26)}
    for side in (-1, 1):
        for inn in (0, .07):
            V, C, idx = [], [], {}; F = []
            for i in range(nx + 1):
                for j in range(nz):  # mỗi tấm ván có hai mép riêng, hơi chồng lên nhau
                    for e in (0, 1): u = i / nx; v = (j + (.04 if e == 0 else 1.0)) / nz; q = hull(u, v, side, inn); q[1] += side * (.045 if e == 0 else 0) * (inn == 0); idx[i, j, e] = len(V); V.append(q); g = fr(q * [.35, 1, 1], 2.2, j * 3.3); C.append(aged(mix(H("#4a3523"), H("#8a6a45"), .5 + g) * (.80 + .24 * math.sin(j * 2.7)) * (.62 if e == 0 else 1), q, .9, 5, .62) * (1 if inn == 0 else .55))
            for i in range(nx):
                for j in range(nz):
                    u, v = (i + .5) / nx, (j + .5) / nz
                    if hole(u, v, side) or (j, i // 6) in miss and v > .3 or (v > .86 and math.sin(i * .9 + side) > .72): continue
                    f = (idx[i, j, 0], idx[i + 1, j, 0], idx[i + 1, j, 1], idx[i, j, 1]); F.append(f if (side < 0) == (inn == 0) else f[::-1])
            p.add(V, F, np.zeros((len(V), 2)), np.zeros((len(V), 5)), C)
        for u in np.linspace(.08, .95, 19): bar(p, [hull(u, v, side, .12) for v in np.linspace(.03, 1.0 + .06 * r.random(), 9)], [.065] * 9, H("#5a422b"), 6)
        bar(p, [hull(u, 1.0, side, .03) + [0, 0, .05] for u in np.linspace(.02, .98, 26) if True], [.07] * 26, H("#6b5033"), 6)
    for u in np.linspace(.14, .93, 13):
        if r.random() < .82: a, b = hull(u, .80, -1, .1), hull(u, .80, 1, .1); bar(p, [a, (a + b) / 2 + [0, 0, .08], b], [.07] * 3, H("#5a422b"), 6)
    for k in range(-7, 8):  # ván boong còn sót
        y = k * .165; us = np.linspace(.16, .93, 24)
        for a, b in zip(us[:-1], us[1:]):
            if abs(y) < beam((a + b) / 2) * .86 and mn.noise(Vector((a * 7, y * 2, 3))) > -.12: z = lambda u: hull(u, .80, 1)[2] + .10; X = lambda u: (u - .5) * L; box(p, (X(a), y - .075, z(a)), (X(b) - .01, y + .075, z(a) + .05), lambda x: aged(H("#7a5d3c"), x * [.4, 1, 1], 1.5, k, .55), (1, 1, 1))
    bar(p, [(-.6, 0, .4), (-.62, .02, 2.2), (-.70, .06, 3.6), (-.86, .10, 4.7)], [.17, .16, .14, .11], H("#6b5033"), 10); bar(p, [(2.0, 0, .5), (2.05, 0, 2.4), (2.02, -.05, 3.1)], [.15, .14, .08], H("#6b5033"), 10); bar(p, [(-4.5, 0, 2.6), (-5.6, 0, 3.15), (-6.5, .02, 3.55)], [.12, .09, .05], H("#6b5033"), 8); bar(p, [(-2.3, -.05, 3.75), (-.75, .02, 3.95), (.7, .10, 3.80)], [.05, .08, .05], H("#6b5033"), 7)
    for a, b, s in (((-.84, .1, 4.6), (-4.6, 0, 2.7), .5), ((-.7, .06, 3.9), (1.9, -.9, 2.3), .7), ((-2.2, -.05, 3.75), (-2.5, -1.2, 2.3), .35), ((.65, .1, 3.8), (2.0, 0, 3.0), .5)): t = np.linspace(0, 1, 12); a, b = np.array(a), np.array(b); bar(p, [a + (b - a) * k - UP * s * 4 * k * (1 - k) for k in t], [.018] * 12, H("#6d5f45"), 4, .8)
    B = basis(unit([.10, -.34, 1])); X = np.array([1.0, 0, 0]); p.V = [V @ B.T + [0, 0, -.42] for V in p.V]; V0 = np.concatenate(p.V)
    for i in range(26): k = int(r.integers(len(V0))); v = V0[k]; cc = list(CO.values())[int(r.integers(9))]; v[2] > .5 and merge(p, [sponge(i, 4, *cc), stag(i, 4, 2, *cc), dome(i, "brain", *cc, .3, .8, 16), leather(i, 16, *cc)][i % 4], v, unit([0, -.4, 1]), .55 + .4 * r.random())
    return p
send("wreck", wreck(), .22)
# ------------------------------------------------------------------ vực sâu: miệng phun, giun ống, sinh vật phát sáng (alpha của màu là phần tự sáng)
def vent(seed, h):
    r = np.random.default_rng(seed); p = Plant()
    for k, (x, y, s) in enumerate(((0, 0, 1), (.34, -.12, .62), (-.30, .10, .74), (.10, .30, .5))): n = 22; o = seed * 9 + k * 5; prof = [((.34 * (1 - t) ** 1.6 + .115) * s, h * s * t - .08) for t in np.linspace(0, 1, n)] + [(.07 * s, h * s - .09), (.05 * s, h * s - .30)]; turned(p, prof, 26, lambda t, a, o=o: mix(mix(H("#2a2624"), H("#6a5a48"), .5 + fr([math.cos(a), math.sin(a), t * 5], 1.6, o)), H("#c9a24a"), .55 * float(sstep(.12, .4, fr([math.cos(a), math.sin(a), t * 6], 2.6, o + 3)))) * (1 if t < .93 else .25), (x, y, 0), unit([x * .5, y * .4, 1]), lambda a, t, o=o: 1 + .42 * fr([math.cos(a), math.sin(a), t * 4], 1.8, o))
    return p
send("vent0", vent(1, 1.7), .3); send("vent1", vent(2, 1.15), .3)
def glow(name, p, em): m, N, C, mo = p.data(); G["K"].mesh(name, gl(m.V), gl(N), np.concatenate([np.clip(C, 0, 1), np.concatenate(em)[:, None]], 1), m.tri.ravel(), m.uv, morphs=[(gl(a), gl(b)) for a, b in mo]); print("SÁNG", name, len(m.tri))
def worms(seed, n):
    r = np.random.default_rng(seed); p = Plant(); em = []
    for i in range(n):
        a = i * 2.4; q = .085 * math.sqrt(i); b = np.array([q * math.cos(a), q * math.sin(a), -.03]); h = .35 + .42 * r.random(); d = unit([math.cos(a) * q * 1.6, math.sin(a) * q * 1.6, 1]); t = np.linspace(0, 1, 5); P = b + d * (h * t)[:, None] + np.cross(d, r.normal(size=3)) * (.10 * h * t ** 2)[:, None]; p.tube(P, [.020] * 5, "", still, 7, lambda t, a: mix(H("#8f8a7c"), H("#e8e2d0"), t)); em.append(np.zeros(35)); T = P[-1]
        for j in range(9): f = TAU * j / 9; s = unit([math.cos(f) * .55, math.sin(f) * .55, 1]); x = unit(np.cross(s, UP)); L = .10 + .03 * r.random(); V = [T - x * .006, T + x * .006, T + s * L * .6 + x * .010, T + s * L * .6 - x * .010, T + s * L]; w = [(.0, i, 1, .5, 0)] * 2 + [(.012, i + .8, 1, .5, 0)] * 2 + [(.03, i + 1.4, 1, .5, 0)]; p.add(V, [(0, 1, 2, 3), (3, 2, 4)], np.zeros((5, 2)), w, [H("#7a1420")] * 2 + [H("#c42a30")] * 2 + [H("#f0605a")]); em.append(np.array([.1, .1, .35, .35, .6]))
    return p, em
glow("worms", *worms(3, 18))
def lamps(seed, n, c0, c1):  # san hô mềm phát sáng: cuống mờ, đầu nụ rực lên
    r = np.random.default_rng(seed); p = Plant(); em = []
    for i in range(n):
        a = i * 2.4; q = .10 * math.sqrt(i); b = np.array([q * math.cos(a), q * math.sin(a), -.03]); h = .22 + .50 * r.random(); d = unit([math.cos(a) * q * 1.8, math.sin(a) * q * 1.8, 1]); t = np.array([0, .3, .6, .80, .845, .89, .935, .975, 1.0]); P = b + d * (h * t)[:, None] + np.cross(d, r.normal(size=3)) * (.16 * h * t ** 2)[:, None]; R = np.array([.016, .012, .010, .011, .025, .032, .032, .022, .003]) * (.8 + .7 * r.random()); ph = r.random() * 2; p.tube(P, R, "", lambda t_, e, ph=ph, h=h: (.12 * h * t_ ** 1.5, ph + 1.5 * t_, 1, .5, 0), 12, lambda t_, a_: mix(c0, c1, float(sstep(.35, .9, t_)))); em.append(np.repeat(np.interp(t, [0, .5, .8, .9, 1], [.05, .15, .5, 1, 1]), 12))
    return p, em
glow("lamp0", *lamps(1, 16, H("#123a4c"), H("#5cf0e8"))); glow("lamp1", *lamps(2, 13, H("#2a1450"), H("#b06cff"))); glow("lamp2", *lamps(3, 15, H("#123c2a"), H("#8cffa0")))
def ribs():  # xương cá voi nằm dưới đáy vực
    p = Plant(); bone = H("#b9b09a"); n = 10; bar(p, [(-2.2 + 4.6 * t, 0, 1.05 + .16 * math.sin(t * 3)) for t in np.linspace(0, 1, 24)], .10 + .035 * np.abs(np.sin(np.linspace(0, 23 * math.pi / 2, 24))), bone, 8, .25)
    for i in range(n):
        x = -1.9 + 3.4 * i / (n - 1); s = .55 + .55 * math.sin(math.pi * (i + 1.2) / (n + 1.4))
        for sd in (-1, 1): bar(p, [(x + .22 * t, sd * s * 1.05 * math.sin(math.pi * .86 * t), 1.10 + .10 * math.sin(math.pi * t) - s * 1.25 * t ** 1.5) for t in np.linspace(0, 1, 9)], [.05, .055, .052, .048, .045, .04, .036, .03, .018], bone, 6, .3)
    skull = lambda t, a: aged(bone, [t * 2, a, 1], 2, 4, .25); turned(p, [(.02, 0), (.20, .12), (.36, .40), (.40, .70), (.34, .95), (.22, 1.4), (.12, 2.0), (.05, 2.5), (.01, 2.6)], 18, skull, (-2.25, 0, .82), unit([-1, 0, -.18]), lambda a, t: 1 + .22 * math.cos(2 * a)); return p
send("bones", ribs(), .3)
finish("reef")

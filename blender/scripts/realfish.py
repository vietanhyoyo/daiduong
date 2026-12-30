"""Bộ dựng cá tả thật. Thân cuốn theo các mặt cắt dọc trục, miệng là lỗ thật có hàm, vây là màng mỏng có tia,
da vẽ thẳng vào ảnh: màu + độ trong, và ảnh thứ hai giữ độ gồ + độ bóng. Cá quay mặt về +X, trên là +Z.
Chạy: Blender --background --factory-startup --python blender/scripts/realfish.py -- Clown 1024 web/data
Ra: blender/<loài>.blend (có xương, 8 động tác, ảnh da đóng gói sẵn) và web/data/<loài>.{bin,json,png} + <loài>_n.png + icon_<loài>.png
"""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from webmesh import Pack, gl
from paintkit import *

VIEW_YAW = 44.0


# ------------------------------------------------------------------ mặt thân
def hermite(T, Y, t):
    """Đường cong mượt qua các điểm (T, Y), có hãm để không vọt quá."""
    T = np.asarray(T, float); Y = np.asarray(Y, float); h = np.diff(T); d = np.diff(Y, axis=0) / h[:, None]; m = np.zeros_like(Y); m[0], m[-1] = d[0], d[-1]
    m[1:-1] = (d[:-1] * h[1:, None] + d[1:] * h[:-1, None]) / (h[1:] + h[:-1])[:, None]; flat = d[:-1] * d[1:] <= 0; m[1:-1][flat] = 0
    lim = 3 * np.minimum(np.abs(d[:-1]), np.abs(d[1:])); m[1:-1] = np.clip(m[1:-1], -lim, lim)
    i = np.clip(np.searchsorted(T, t, side="right") - 1, 0, len(T) - 2); s = ((t - T[i]) / h[i])[:, None]; H = h[i][:, None]
    return (1 + 2 * s) * (1 - s) ** 2 * Y[i] + s * (1 - s) ** 2 * H * m[i] + s * s * (3 - 2 * s) * Y[i + 1] + s * s * (s - 1) * H * m[i + 1]


def S(x, top, bot, w, zs=None, back=0.0, xb=None):
    """Một mặt cắt thường: x, mép trên, mép dưới, nửa bề ngang, độ cao chỗ rộng nhất, hai bên lùi lại bao nhiêu."""
    return (x, top, x if xb is None else xb, bot, x - back, w, (top + bot) / 2 if zs is None else zs)


class Body:
    """st: danh sách mặt cắt (xt, zt, xb, zb, xs, ys, zs) từ trong họng ra môi (chỉ số lip) rồi tới cuống đuôi."""
    def __init__(b, st, lip, ey=(1.0, 1.0), eye=None, bump=None, warp=None):
        b.st = np.array(st, float); b.lip = lip; b.ey = ey; b.bump = bump; b.warp = warp; b.eye = None
        q = b.st; d = np.linalg.norm(np.diff(q, axis=0) * np.array([1, 1, 1, 1, 1, 1, 1]) ** 0.5, axis=1) / 1.7; b.T = np.concatenate([[0], np.cumsum(np.maximum(d, 1e-4))]); b.Tl = b.T[lip]
        b.dense = np.unique(np.concatenate([np.linspace(0, b.Tl, 26), np.linspace(b.Tl, b.Tl + 0.25 * (b.T[-1] - b.Tl), 90), np.linspace(b.Tl + 0.25 * (b.T[-1] - b.Tl), b.T[-1], 150)])); b._uv()
        if eye:
            x, z, r = eye[:3]; p, n = b.side(x, z); g = np.array(eye[3] if len(eye) > 3 else (0.16, 0, 0.05)) + n; g /= np.linalg.norm(g); out = eye[4] if len(eye) > 4 else 0.45
            b.eye = dict(c=p - n * r * (1 - out), n=n, g=g, r=r, vis=math.degrees(math.acos(max(-1, min(1, 1 - out))))); b._uv()
    def grid(b, par, nv, raw=False):
        """Điểm trên nửa thân bên trái (+Y), hàng = mặt cắt, cột từ sống lưng xuống bụng, cách đều theo chiều dài cung."""
        q = hermite(b.T, b.st, par); ph = np.linspace(math.pi / 2, -math.pi / 2, 97); s, c = np.sin(ph), np.cos(ph); up = s >= 0; P = np.empty((len(par), 97, 3))
        for j, (xt, zt, xb, zb, xs, ys, zs) in enumerate(q):
            f = np.where(up, s * s, s * s); P[j, :, 0] = xs + np.where(up, xt - xs, xb - xs) * f; P[j, :, 1] = ys * np.where(up, np.abs(c) ** b.ey[0], np.abs(c) ** b.ey[1]); P[j, :, 2] = zs + np.where(up, zt - zs, zs - zb) * s
        if b.warp: P = b.warp(P)  # nắn cả khối sau khi cuốn (đầu búa)
        L = np.concatenate([np.zeros((len(par), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); out = np.empty((len(par), nv + 1, 3)); arc = np.empty((len(par), 2))
        for j in range(len(par)):
            t = np.linspace(0, L[j, -1], nv + 1)
            for k in range(3): out[j, :, k] = np.interp(t, L[j], P[j, :, k])
            arc[j] = L[j, 48], L[j, -1] - L[j, 48]
        out[:, 0, 1] = out[:, -1, 1] = 0
        if raw: return out, arc
        N = b.normals(out); D = np.zeros(out.shape[:2])
        if b.eye:
            e = b.eye; d = np.linalg.norm(out - e["c"], axis=2) / e["r"]; v = math.sin(math.radians(e["vis"])); D += e["r"] * (0.10 * np.exp(-((d - v * 1.25 - 0.15) / 0.28) ** 2) - 0.45 * (1 - sstep(v * 0.55, v * 1.0, d)))
        if b.bump: D += b.bump(out[..., 0], out[..., 1], out[..., 2])
        return out + N * D[..., None], arc
    @staticmethod
    def normals(P):
        a = np.gradient(P, axis=0); c = np.gradient(P, axis=1); n = np.cross(c, a); n[:, 0, 1] = n[:, -1, 1] = 0; l = np.linalg.norm(n, axis=2, keepdims=True); return n / np.maximum(l, 1e-9)
    def _uv(b):
        G, arc = b.grid(b.dense, 64); b.G = G; b.N = b.normals(G); d = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1); d[b.dense[1:] <= b.Tl] *= 0.35; b.U = np.concatenate([[0], np.cumsum(d)]); b.arc = arc; b.Ul = float(np.interp(b.Tl, b.dense, b.U))
    def at(b, U, tau):
        """Vị trí, pháp tuyến ở (U dọc thân, tau 0 = sống lưng, 1 = bụng). Nội suy từ lưới dày."""
        j = np.interp(U, b.U, np.arange(len(b.U))); k = np.clip(tau, 0, 1) * 64; j0 = np.clip(j.astype(int), 0, len(b.U) - 2); k0 = np.clip(k.astype(int), 0, 63); fj, fk = (j - j0)[..., None], (k - k0)[..., None]
        f = lambda A: (A[j0, k0] * (1 - fj) + A[j0 + 1, k0] * fj) * (1 - fk) + (A[j0, k0 + 1] * (1 - fj) + A[j0 + 1, k0 + 1] * fj) * fk
        return f(b.G), f(b.N)
    def side(b, x, z):
        """Điểm bên hông trái có x, z cho trước (bỏ phần trong miệng)."""
        ok = b.dense > b.Tl; G, N = b.G[ok], b.N[ok]; d = (G[..., 0] - x) ** 2 + (G[..., 2] - z) ** 2; i, j = np.unravel_index(d.argmin(), d.shape); return G[i, j].copy(), N[i, j].copy()
    def edge(b, x, up):
        """Điểm trên sống lưng (up) hoặc bụng tại x."""
        ok = b.dense > b.Tl + (0.12 if up else 0.12) * (b.T[-1] - b.Tl) * 0.3; g = b.G[ok][:, 0 if up else -1]; o = np.argsort(g[:, 0]); return np.array([x, 0, np.interp(x, g[o, 0], g[o, 2])])
    def rings(b, n_in, n):
        """Vị trí các vòng: dày ở đầu, thưa dần về đuôi, luôn có đúng vòng môi và hai vòng kề."""
        t = np.linspace(0, 1, n); w = 0.55 * t + 0.45 * t ** 2.2; return np.unique(np.concatenate([np.linspace(0, b.Tl, n_in), b.Tl + (b.T[-1] - b.Tl) * w]))
    def mesh(b, n_in, n, nv):
        par = b.rings(n_in, n); H, _ = b.grid(par, nv); U = np.interp(par, b.dense, b.U); at = np.stack([np.interp(par, b.dense, b.arc[:, i]) for i in (0, 1)], 1); m = 2 * nv; V, uv, sg = [], [], []
        tau = np.arange(nv + 1) / nv
        for j in range(len(par)):
            v = at[j, 0] - tau * at[j].sum(); L = H[j]; R = L[1:-1][::-1] * [1, -1, 1]; V += [*L, *R]; vv = np.concatenate([v, v[1:-1][::-1]]); uv += [(U[j], q) for q in vv]; k = np.concatenate([tau, tau[1:-1][::-1]]); sg += [np.clip(np.where(q >= 0, q / at[j, 0], q / at[j, 1]), -1, 1) for q in vv]
        F = [(j * m + k, (j + 1) * m + k, (j + 1) * m + (k + 1) % m, j * m + (k + 1) % m) for j in range(len(par) - 1) for k in range(m)]; e = len(V)
        for j, s in ((0, 1), (len(par) - 1, -1)):
            c = H[j].mean(0) * [1, 0, 1]; V.append(c); uv.append((U[j], 0)); sg.append(0); i = len(V) - 1; F += [(i, j * m + k, j * m + (k + 1) % m)[::s] for k in range(m)]
        return Mesh(np.array(V), F, np.array(uv), sg=np.array(sg, float))


class Mesh:
    def __init__(m, V, F, uv, sg=None, base=None): m.V, m.F, m.uv, m.sg, m.base = np.asarray(V, float), F, np.asarray(uv, float), sg, base; m.cell = None
    @property
    def tri(m):
        if not hasattr(m, "_t"): m._t = np.array([t for f in m.F for t in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])], np.int32)
        return m._t
    def normals(m, V=None):
        V = m.V if V is None else V; t = m.tri; n = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); N = np.zeros_like(V)
        if not hasattr(m, "_w"): m._w = np.unique(np.round(m.V, 6), axis=0, return_inverse=True)[1].ravel()
        for k in range(3): np.add.at(N, m._w[t[:, k]], n)
        N = N[m._w]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


# ------------------------------------------------------------------ vây
def curve(t, x):
    t = np.asarray(t, float); return hermite(t[:, 0], t[:, 1:], np.atleast_1d(np.asarray(x, float)))[:, 0]
def sheet(P, na, ns, uv):
    """P: (ns, na, 3). Màng mỏng một lớp."""
    F = [(j * na + i, j * na + i + 1, (j + 1) * na + i + 1, (j + 1) * na + i) for j in range(ns - 1) for i in range(na - 1)]; return Mesh(P.reshape(-1, 3), F, uv.reshape(-1, 2))


class Fin:
    """Vây màng. base(a), ray(a) -> điểm chân, hướng tia, chiều dài tại a trong 0..1. bend: uốn ngọn ra ngoài mặt phẳng."""
    def __init__(f, name, fn, size, paint, bones, res=(24, 9), bend=None, skin=True, tip=0.45): f.name, f.fn, f.size, f.paint, f.bones, f.res, f.bend, f.skin, f.tip = name, fn, size, paint, bones, res, bend, skin, tip
    def pos(f, a, s):
        """a, s cùng cỡ bất kỳ."""
        o, d, L = f.fn(a.ravel()); s1 = s.ravel()[:, None]; P = o + d * L[:, None] * s1
        if f.bend is not None: P = P + np.asarray(f.bend) * (s1 ** 2) * L[:, None]
        return P.reshape(*a.shape, 3), o.reshape(*a.shape, 3)
    def mesh(f, k):
        na, ns = max(4, round(f.res[0] * k)), max(3, round(f.res[1] * k)); a, s = np.meshgrid(np.linspace(0, 1, na), np.linspace(0, 1, ns)); P, o = f.pos(a, s); m = sheet(P, na, ns, np.stack([a, s], 2)); m.base = o.reshape(-1, 3); m.s = s.ravel(); m.cell = f.name; return m
class Foil(Fin):
    """Vây dày kiểu cá mập. fn(q) -> mép trước, mép sau của lát cắt ở độ cao q; thick: độ dày so với bề ngang."""
    def __init__(f, name, fn, size, paint, bones, res=(12, 7), thick=0.11, side=(0, 1, 0), skin=True, tip=1.0, two=False): super().__init__(name, fn, (size[0] * (2 if two else 1), size[1]), paint, bones, res, None, skin, tip); f.thick, f.side, f.two = thick, np.array(side, float), two
    def pos(f, a, s):
        A, B = f.fn(s.ravel()); a1 = a.ravel()[:, None]; a1 = 1 - np.abs(2 * a1 - 1) if f.two else a1; P = A + (B - A) * a1; A0, B0 = f.fn(np.zeros(1)); return P.reshape(*a.shape, 3), (A0 + (B0 - A0) * a1).reshape(*a.shape, 3)
    def mesh(f, k):
        nq, na = max(4, round(f.res[0] * k)), max(3, round(f.res[1] * k)); q = np.linspace(0, 1, nq); A, B = f.fn(q); a = np.linspace(0, 1, na) ** 1.35; V, uv, S_, O = [], [], [], []; A0, B0 = f.fn(np.zeros(1)); sd = f.side / np.linalg.norm(f.side)
        for j in range(nq):
            c = np.linalg.norm(B[j] - A[j]); t = f.thick * c * (2.6 * (np.sqrt(a) - a) * (1 - 0.35 * a)); mid = A[j] + (B[j] - A[j]) * a[:, None]; o = A0[0] + (B0[0] - A0[0]) * a[:, None]
            for sg, r in ((1, range(na)), (-1, range(na - 2, -1, -1))): V += [mid[i] + sd * sg * t[i] for i in r]; uv += [((a[i] / 2 if sg > 0 else 1 - a[i] / 2) if f.two else a[i], q[j]) for i in r]; S_ += [q[j]] * len(r); O += [o[i] for i in r]
        m = 2 * na - 1; F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(nq - 1) for i in range(m - 1)]
        me = Mesh(np.array(V), F, np.array(uv)); me.base = np.array(O); me.s = np.array(S_); me.cell = f.name; return me


class Rod(Fin):
    """Cần hoặc ống mảnh thuôn dần, đầu có thể phình (cần câu của cá lồng đèn). C: đường đi, r: bán kính. glow(s): phần tự sáng 0..1."""
    def __init__(f, name, C, r, size, paint, bones, res=(17, 30), glow=None): super().__init__(name, None, size, paint, bones, res, None, False, 1.0); C = np.array(C, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); f.S = np.linspace(0, 1, 200); q = hermite(L / L[-1], np.column_stack([C, r]), f.S); f.X, f.R = q[:, :3], q[:, 3]; f.T = np.gradient(f.X, axis=0); f.T /= np.linalg.norm(f.T, axis=1, keepdims=True); f.glow = glow
    def pos(f, a, s):
        g = lambda M: np.stack([np.interp(s, f.S, M[:, k]) for k in range(3)], -1); T = g(f.T); B = np.zeros_like(T); B[..., 1] = 1; N = np.cross(B, T); r = np.interp(s, f.S, f.R)[..., None]; X = g(f.X); return X + (N * np.cos(a * 2 * math.pi)[..., None] + B * np.sin(a * 2 * math.pi)[..., None]) * r, X
    def mesh(f, k):
        """Vòng dày hơn ở chóp để bóng đèn tròn, không lộ góc cạnh."""
        na = max(5, round(f.res[0] * k)); sv = np.concatenate([np.linspace(0, .78, max(5, round(f.res[1] * .6 * k))), np.linspace(.81, 1, max(5, round(f.res[1] * .45 * k)))]); a, s = np.meshgrid(np.linspace(0, 1, na), sv); P, o = f.pos(a, s); m = sheet(P, na, len(sv), np.stack([a, s], 2)); m.base = o.reshape(-1, 3); m.s = s.ravel(); m.cell = f.name; m.em = f.glow(m.s) if f.glow else None; return m


def ridge(b, name, x0, x1, up, h, tilt, paint, bone, embed=0.02, res=(40, 7), lean=None):
    """Vây dọc sống lưng hoặc bụng. h, tilt: bảng (a, chiều cao), (a, độ ngả về sau)."""
    sg = 1 if up else -1; xs = np.linspace(min(x0, x1), max(x0, x1), 60); e = np.array([b.edge(x, up) for x in xs])
    def fn(a):
        x = x0 + (x1 - x0) * a; o = np.stack([x, 0 * x, np.interp(x, xs, e[:, 2]) - sg * embed], 1); t = np.radians(curve(tilt, a)); return o, np.stack([-np.sin(t), 0 * t, sg * np.cos(t)], 1), curve(h, a) + embed
    return Fin(name, fn, (abs(x1 - x0), max(v for _, v in h) + embed), paint, ("spine", bone), res)
def fan(name, org, out, spread, width, ang, length, paint, bones, bend=None, res=(18, 8), skew=0.0):
    """Vây xòe: chân rộng width dọc hướng spread, tia mở từ -ang tới +ang độ quanh hướng out."""
    out, spread, org = [np.array(v, float) for v in (out, spread, org)]; out /= np.linalg.norm(out); spread -= out * spread.dot(out); spread /= np.linalg.norm(spread)
    def fn(a): t = np.radians((1 - 2 * a) * ang + skew); return org + spread * ((0.5 - a) * width)[:, None], out * np.cos(t)[:, None] + spread * np.sin(t)[:, None], curve(length, a)
    L = max(v for _, v in length); return Fin(name, fn, (width + 1.1 * L * math.radians(ang), L), paint, bones, res, bend)
def mirror(f):
    """Bản đối xứng bên phải, dùng chung ảnh với bên trái."""
    import copy; g = copy.copy(f); g.name = f.name.replace("_L", "_R"); g.share = f.name; g.bones = tuple(x.replace("_L", "_R") for x in f.bones); fn = f.fn; M = np.array([1, -1, 1.0])
    if isinstance(f, Foil): g.fn = lambda q: tuple(v * M for v in fn(q)); g.side = f.side * M
    else: g.fn = lambda a: (lambda r: (r[0] * M, r[1] * M, r[2]))(fn(a)); g.bend = None if f.bend is None else np.asarray(f.bend) * M
    return g


# ------------------------------------------------------------------ mắt
def eye_mesh(e, side, rings, seg, cap=84):
    g = e["g"] * [1, side, 1]; c = e["c"] * [1, side, 1]; up = np.array([0, 0, 1.0]); u = up - g * up.dot(g); u /= np.linalg.norm(u); w = np.array([1.0, 0, 0]); w = w - g * w.dot(g) - u * w.dot(u); w /= np.linalg.norm(w); V, uv = [c + g * e["r"]], [(0.5, 0.5)]
    for r in range(1, rings + 1):
        t = math.radians(cap) * r / rings
        for k in range(seg): p = 2 * math.pi * k / seg; V.append(c + (g * math.cos(t) + (w * math.cos(p) + u * math.sin(p)) * math.sin(t)) * e["r"]); uv.append((0.5 + 0.5 * r / rings * math.cos(p), 0.5 + 0.5 * r / rings * math.sin(p)))
    F = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)] + [(1 + r * seg + k, 1 + (r + 1) * seg + k, 1 + (r + 1) * seg + (k + 1) % seg, 1 + r * seg + (k + 1) % seg) for r in range(rings - 1) for k in range(seg)]
    if side < 0: F = [f[::-1] for f in F]
    m = Mesh(np.array(V), F, np.array(uv)); m.cell = "eye"; return m
def eye_paint(n, vis, pupil, iris, rim, cap=84, oval=1.0, metal=0.25):
    """iris: danh sách (bán kính 0..1 của phần nhìn thấy, màu)."""
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(x * oval, y) * cap / vis; an = np.arctan2(y, x); col = np.array([hexc(c) for _, c in iris]); k = [p for p, _ in iris]; rgb = np.stack([np.interp(r, k, col[:, i]) for i in range(3)], 2)
    f = fbm(an / math.pi * 6 + 9, r * 2.2, 3, 5); rgb = rgb * (1 + metal * (f - 0.5) * 2)[..., None] + metal * 0.35 * np.clip(f - 0.62, 0, 1)[..., None]
    rgb = mix(rgb, hexc("#050607"), 1 - sstep(pupil - 0.035, pupil + 0.03, r)); rgb = mix(rgb, hexc(rim), sstep(0.84, 1.0, r)); return np.clip(rgb, 0, 1), np.full((n, n), 0.98), np.zeros((n, n))


# ------------------------------------------------------------------ dựng tất cả
def atlas(sp, SIZE, out):
    """Vẽ ảnh da của cả con: thân, vây, mắt. Trả về hàm đổi toạ độ lưới sang toạ độ ảnh, và hai ảnh."""
    NAME = sp["name"]; low = NAME.lower(); b = sp["body"]; fins = sp["fins"]; eye = b.eye
    # --- xếp ảnh: thân một dải, các vây và mắt lên kệ bên dưới
    Ut = b.U[-1]; hi, lo = b.arc[:, 0].max(), b.arc[:, 1].max(); pad = 5; cells = {f.name: f for f in fins if not hasattr(f, "share")}; share = {f.name: getattr(f, "share", f.name) for f in fins}
    D = (SIZE - 2 * pad) / Ut; bh = int(math.ceil((hi + lo) * D)) + 2 * pad; k = sp.get("fin_px", 1.0)
    while True:
        rects = {}; x = y = pad; rowh = 0; ok = True; y0 = bh + pad
        items = sorted([(n, max(24, int(f.size[0] * D * k)), max(24, int(f.size[1] * D * k))) for n, f in cells.items()] + [("eye", *(2 * [max(56, int(eye["r"] * 3.2 * D * min(1.6, sp.get("eye_px", 1.3))))]))], key=lambda t: -t[2])
        for n, w, h in items:
            if x + w + pad > SIZE: x = pad; y += rowh + 2 * pad; rowh = 0
            if w + 2 * pad > SIZE or y0 + y + h + pad > SIZE: ok = False; break
            rects[n] = (x, y0 + y, w, h); x += w + 2 * pad; rowh = max(rowh, h)
        if ok: break
        k *= 0.96
        if k < 0.3: D *= 0.97; bh = int(math.ceil((hi + lo) * D)) + 2 * pad; k = 0.6
    print(NAME, "ảnh", SIZE, "điểm/đơn vị", round(D), "vây x", round(k, 2))
    RGB = np.zeros((SIZE, SIZE, 3), np.float32); A = np.ones((SIZE, SIZE), np.float32); H = np.zeros((SIZE, SIZE), np.float32); G = np.full((SIZE, SIZE), 0.4, np.float32); PX = np.full((SIZE, SIZE), 1 / D, np.float32)
    # thân
    vv, uu = np.mgrid[0:bh, 0:SIZE].astype(np.float32); U = np.clip((uu + 0.5 - pad) / D, 0, Ut); V = (vv + 0.5 - pad) / D - lo; at0, at1 = np.interp(U, b.U, b.arc[:, 0]), np.interp(U, b.U, b.arc[:, 1]); half = at0 + at1; tau = np.clip((at0 - V) / half, 0, 1); Vc = np.clip(V, -at1, at0); P, N = b.at(U, tau)
    c = Ctx(X=P[..., 0], Y=P[..., 1], Z=P[..., 2], N=N, U=U - b.Ul, V=Vc, tau=tau, half=half, q=np.where(Vc >= 0, Vc / at0, Vc / at1), eye=np.linalg.norm(P - eye["c"], axis=2) / eye["r"] / math.sin(math.radians(eye["vis"])), D=D, body=b)
    rows = sp.get("rows", 44); us = np.linspace(b.Ul, Ut, 500); hp = np.interp(us, b.U, b.arc.sum(1)); cs = np.concatenate([[0], np.cumsum(np.diff(us) / (np.maximum(hp[1:], 0.12 * sp.get("unit", 1)) / rows * 1.05))]); c.C = np.interp(U, us, cs); c.R = tau * rows
    rgb, gloss, h = sp["paint"](c); RGB[:bh], G[:bh], H[:bh] = rgb, gloss, h
    for n, (x, y, w, hh) in rects.items():
        if n == "eye": r, g, h = eye_paint(w, eye["vis"], **sp["iris"]); RGB[y:y + w, x:x + w], G[y:y + w, x:x + w] = r, g; edge(RGB, x, y, w, w, pad); edge(G, x, y, w, w, pad); continue
        f = cells[n]; sy, sx = np.mgrid[-pad:hh + pad, -pad:w + pad].astype(np.float32); a, s = np.clip((sx + 0.5) / w, 0, 1), np.clip((sy + 0.5) / hh, 0, 1); P, o = f.pos(a, s); q = Ctx(a=a, s=s, X=P[..., 0], Y=P[..., 1], Z=P[..., 2], D=D * k, w=f.size[0], L=f.size[1], base=o)
        r, al, g, h = f.paint(q); t = np.s_[y - pad:y + hh + pad, x - pad:x + w + pad]; RGB[t], A[t], G[t], H[t] = r, al, g, h; PX[t] = 1 / (D * k)
    RGB[:4, :4] = hexc("#f4efe2"); G[:4, :4] = 0.8; gy, gx = np.gradient(H); nx, ny = -gx / PX, -gy / PX; l = np.sqrt(nx * nx + ny * ny + 1); nx, ny = nx / l, ny / l
    os.makedirs(out, exist_ok=True); col = image(f"{low}_color", np.dstack([RGB, A]), f"{out}/{low}.png"); dat = image(f"{low}_data", np.dstack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, G, np.ones_like(G)]), f"{out}/{low}_n.png", True)
    def place(m):  # toạ độ ảnh cuối cùng, 0..1
        if m.cell is None: return np.stack([(m.uv[:, 0] * D + pad) / SIZE, ((m.uv[:, 1] + lo) * D + pad) / SIZE], 1)
        if m.cell == "ivory": return np.full((len(m.V), 2), 2 / SIZE)
        x, y, w, h = rects[share.get(m.cell, m.cell)]; return np.stack([(x + m.uv[:, 0] * w) / SIZE, (y + m.uv[:, 1] * h) / SIZE], 1)
    return place, col, dat


def build(sp, SIZE, out):
    NAME = sp["name"]; low = NAME.lower(); b = sp["body"]; fins = sp["fins"]; eye = b.eye; LODS = sp.get("lods", ((6, 62, 22, 1.0, (9, 20)), (4, 30, 12, 0.6, (5, 12)), (2, 15, 6, 0.36, (3, 8))))
    place, col, dat = atlas(sp, SIZE, out)
    # --- cảnh, xương
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    for q in list(bpy.data.collections): bpy.data.collections.remove(q)
    sc = bpy.context.scene; sc.render.fps = 24; COL, STAGE = [bpy.data.collections.new(n) for n in (f"COL_{NAME}", "COL_Stage")]; [sc.collection.children.link(q) for q in (COL, STAGE)]
    XT, ZT = sp["tail"]; RIG = {}; bone = lambda n, h, p: RIG.__setitem__(n, (Vector(h), p))
    bone("root", (0, 0, 0), None); bone("body", (0, 0, 0), "root"); bone("tail_01", (-0.42, 0, 0.01), "body"); bone("tail_02", (-0.80, 0, ZT * 0.8), "tail_01"); bone("tailfin_01", (XT, 0, ZT), "tail_02"); bone("tailfin_02", (XT - sp.get("tail_len", 0.44) * 0.5, 0, ZT), "tailfin_01")
    pec = sp["pec"]; follow = {}
    for s, sy in (("L", 1), ("R", -1)):
        m = np.array([1, sy, 1.0]); bone(f"eye_base_{s}", eye["c"] * m, "body"); bone(f"eye_{s}", eye["c"] * m, f"eye_base_{s}"); o = np.array(pec["org"]) * m; d = np.array(pec["out"], float) * m; bone(f"pec_01_{s}", o, "body"); bone(f"pec_02_{s}", o + d / np.linalg.norm(d) * pec.get("mid", 0.2), f"pec_01_{s}"); follow[f"eye_base_{s}"] = (eye["c"] + eye["n"] * eye["r"] * 0.4) * m; follow[f"pec_01_{s}"] = o
    xd, xa = sp.get("dorsal_x", -0.2), sp.get("anal_x", -0.55); bone("dorsal_01", b.edge(xd, True), "body"); bone("dorsal_02", b.edge(xd, True) + [0, 0, 0.05], "dorsal_01"); bone("anal_01", b.edge(xa, False), "tail_01"); bone("anal_02", b.edge(xa, False) - [0, 0, 0.05], "anal_01")
    ad = bpy.data.armatures.new(f"ARM_{NAME}"); ARM = bpy.data.objects.new(f"ARM_{NAME}", ad); COL.objects.link(ARM); bpy.context.view_layer.objects.active = ARM; bpy.ops.object.mode_set(mode="EDIT")
    for n, (head, parent) in RIG.items():
        e = ad.edit_bones.new(n); e.head = head; e.tail = head + Vector((0, 0.12, 0)); e.roll = 0
        if parent: e.parent = ad.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT"); [setattr(p, "rotation_mode", "XYZ") for p in ARM.pose.bones]; names = [q.name for q in ad.bones]
    SLIDERS = ["puff", "thin", "mouth_open", "mouth_sad", "lid_up", "lid_lo", "lid_tilt", "look_yaw", "look_pitch", "pale"]; KEYS = SLIDERS[:4]
    for q in SLIDERS: ARM[q] = 0.0; ARM.id_properties_ui(q).update(min=-40.0, max=40.0, default=0.0)
    def drive(owner, path, expr, nm, i=-1):
        d = owner.driver_add(path, i).driver; d.type = "SCRIPTED"
        for n in nm: v = d.variables.new(); v.name = n; v.targets[0].id = ARM; v.targets[0].data_path = f'["{n}"]'
        d.expression = expr
    puff, thin = sp.get("puff", soft_puff), sp.get("thin", soft_thin)
    for n, p in follow.items():
        d = [f(np.array([p]))[0] - p for f in (puff, thin)]
        for i in range(3): drive(ARM.pose.bones[n], "location", f"puff*{d[0][i]:.5f}+thin*{d[1][i]:.5f}", ["puff", "thin"], i)
    for s in "LR": drive(ARM.pose.bones[f"eye_{s}"], "rotation_euler", "look_yaw*0.0174533*0.6", ["look_yaw"], 2); drive(ARM.pose.bones[f"eye_{s}"], "rotation_euler", "-look_pitch*0.0174533*0.6", ["look_pitch"], 1)

    # --- biến dạng và trọng số cho từng đỉnh
    J = sp["jaw"]
    def jaw(V, sg, k):
        """Hàm dưới xoay quanh khớp, hàm trên nhô nhẹ. sg: -1 bụng, +1 lưng, 0 khóe miệng."""
        x, z = V[:, 0] - J["x"], V[:, 2] - J["z"]; t = math.radians(J["open"]) * k * sstep(0.0, 0.40, -sg) * sstep(-J.get("soft", 0.26), 0.05, x) * (1 - 0.80 * sstep(0.05, J.get("chin", 0.22), -z)); w = sstep(0.0, 0.40, sg) * sstep(0.0, J.get("lip", 0.2), x); u = math.radians(J.get("lift", 7)) * k * w; W = V.copy()
        W[:, 0] += x * np.cos(t) + z * np.sin(t) - x + x * np.cos(u) - z * np.sin(u) - x + J.get("push", 0.02) * w * k; W[:, 2] += z * np.cos(t) - x * np.sin(t) - z + z * np.cos(u) + x * np.sin(u) - z; return W
    def morphs(m, kind):
        z = np.zeros_like(m.V)
        if kind == "body":
            lipd = np.exp(-((m.uv[:, 0] - b.Ul) / 0.07) ** 2) * (1 - np.abs(m.sg)) ** 0.5; sad = m.V.copy(); sad[:, 2] -= J.get("sad", 0.02) * lipd; return [puff(m.V), thin(m.V), jaw(m.V, m.sg, 1), sad]
        if kind == "teeth": return [m.V, m.V, jaw(m.V, m.sg, 1), m.V]
        if kind == "fin": return [m.V + puff(m.base) - m.base, m.V + thin(m.base) - m.base, m.V, m.V]
        return [m.V] * 4
    def spine_w(x): t1, t2 = 1 - sstep(-0.80, -0.06, x), 1 - sstep(-1.10, -0.64, x); return {"body": 1 - t1, "tail_01": t1 * (1 - t2), "tail_02": t1 * t2}
    def fin_w(f, m):
        s2 = sstep(0.1, 0.95, m.s) * f.tip
        if f.bones[0] == "spine": w = {q: v * (1 - s2) for q, v in spine_w(m.base[:, 0]).items()}; w[f.bones[1]] = s2; return w
        if f.bones[0] == f.bones[1]: return {f.bones[0]: np.ones(len(m.V))}
        s2 = sstep(0.12, 0.85, m.s); return {f.bones[0]: 1 - s2, f.bones[1]: s2}
    def parts(l):
        n_in, n, nv, kf, er = LODS[l]; m = b.mesh(n_in, n, nv); out = [("Body", m, morphs(m, "body"), spine_w(m.V[:, 0]))]
        for x in sp.get("extra", lambda *a: [])(b, l): out.append((x.name, x, morphs(x, x.kind) if x.kind != "own" else x.morph, spine_w(x.V[:, 0]) if x.kind != "teeth" else {"body": np.ones(len(x.V))}))
        for s, sy in (("L", 1), ("R", -1)): m = eye_mesh(eye, sy, *er); out.append((f"Eye_{s}", m, morphs(m, "none"), {f"eye_{s}": np.ones(len(m.V))}))
        for f in fins: m = f.mesh(kf); out.append((f.name, m, morphs(m, "fin" if f.skin and f.bones[0] == "spine" else "none"), fin_w(f, m)))
        return out
    mat = material(NAME, col, dat); L0 = parts(0)
    for n, m, mo, w in L0:
        me = bpy.data.meshes.new(f"SM_{NAME}_{n}"); me.from_pydata(m.V.tolist(), [], [tuple(int(i) for i in f) for f in m.F]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); uv = place(m); lay = me.uv_layers.new(name="UV"); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); lay.data.foreach_set("uv", uv[vi].ravel().astype(np.float32)); me.materials.append(mat); ob = bpy.data.objects.new(me.name, me); COL.objects.link(ob)
        if any(np.abs(q - m.V).max() > 1e-6 for q in mo):
            ob.shape_key_add(name="Basis", from_mix=False)
            for key, q in zip(KEYS, mo): kb = ob.shape_key_add(name=key, from_mix=False); kb.slider_min, kb.slider_max = -0.5, 1.5; kb.data.foreach_set("co", q.ravel().astype(np.float32)); drive(kb, "value", key, [key])
        for bn, ws in w.items():
            vg = ob.vertex_groups.new(name=bn); [vg.add([i], float(x), "REPLACE") for i, x in enumerate(ws) if x > 0.002]
        ob.parent = ARM; ob.modifiers.new("Armature", "ARMATURE").object = ARM

    # --- động tác: dùng lại bộ có sẵn
    src = open(os.path.join(HERE, "puffer_actions.py")).read().replace("AN_Puffer_", f"AN_{NAME}_"); a_, r_ = src.split("# 5. VUI"); happy, r_ = r_.split("# 6. ĐÓI"); env = dict(ARM=ARM, bpy=bpy, math=math, SLIDERS=SLIDERS, VIEW_YAW=VIEW_YAW, sstep=lambda a, b, x: float(sstep(a, b, x)))
    for part in (a_, sp["happy"].replace("AN_Puffer_", f"AN_{NAME}_") if "happy" in sp else "#" + happy, "# 6. ĐÓI" + r_): exec(compile(part, "actions", "exec"), env)

    # --- máy quay và đèn xem thử
    rig = bpy.data.objects.new("CTRL_View", None); rig.rotation_euler.z = math.radians(VIEW_YAW); STAGE.objects.link(rig); cd = bpy.data.cameras.new("CAM"); cd.type, cd.ortho_scale = "ORTHO", 2.9; cam = bpy.data.objects.new("CAM", cd); cam.location = (0, -8, 1.15); cam.rotation_euler = (math.radians(81.8), 0, 0); cam.parent = rig; STAGE.objects.link(cam); sc.camera = cam
    for n, kind, loc, e, color, sz in (("Key", "SUN", (-1.2, -2.6, 6.5), 3.4, "#fff6e6", 0), ("Fill", "AREA", (4, -5, 0.5), 90, "#bfe3ff", 4), ("Rim", "AREA", (1.5, 4.5, 3.2), 160, "#d4f0ff", 5)):
        d = bpy.data.lights.new(n, kind); d.energy, d.color = e, hexc(color)
        if sz: d.size = sz
        o = bpy.data.objects.new("LGT_" + n, d); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.parent = rig; STAGE.objects.link(o)
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (0.10, 0.30, 0.45, 1); bg.inputs[1].default_value = 0.8
    rd = sc.render; rd.engine = "BLENDER_EEVEE"; rd.resolution_x = rd.resolution_y = 560; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", f"{low}.blend"))

    # --- xuất cho web: ba độ nét, dựng thẳng từ công thức nên bản nhẹ vẫn đúng hình
    K = Pack(out)
    for l in range(3):
        O = {k: [] for k in ("p", "n", "uv", "j", "w", "c")}; M = [[] for _ in KEYS]; MN = [[] for _ in KEYS]; I = []; off = 0
        for n, m, mo, w in (L0 if l == 0 else parts(l)):
            nor = m.normals(); W = np.zeros((len(m.V), len(names)))
            for bn, ws in w.items(): W[:, names.index(bn)] = ws
            jo = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, jo, 1); ww /= ww.sum(1, keepdims=True); O["p"].append(gl(m.V)); O["n"].append(gl(nor)); O["uv"].append(place(m)); O["j"].append(jo); O["w"].append(ww); c = np.ones((len(m.V), 4)); c[:, 0] -= 0 if getattr(m, "em", None) is None else m.em; O["c"].append(c)
            for i, q in enumerate(mo): same = np.abs(q - m.V).max() < 1e-6; M[i].append(gl(q - m.V)); MN[i].append(gl(0 * nor if same else m.normals(q) - nor))
            I.append(m.tri + off); off += len(m.V)
        cat = np.concatenate; K.mesh(f"{low}{l}", cat(O["p"]), cat(O["n"]), cat(O["c"]), cat(I).ravel(), cat(O["uv"]), cat(O["j"]), cat(O["w"]), [(cat(a), cat(d)) for a, d in zip(M, MN)])
    for t in ARM.animation_data.nla_tracks: t.mute = True
    Cm = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); Ci = Cm.inverted(); rest = [q.matrix_local.inverted() for q in ad.bones]; clips = {}; data = []
    for nm in ("Swim", "Turn", "Chase", "Eat", "Happy", "Hungry", "Weak", "Refuse"):
        a = bpy.data.actions[f"AN_{NAME}_{nm}"]; ARM.animation_data.action = a; T = int(a["frames"]); clips[nm] = {"at": len(data), "frames": T, "loop": bool(a["loop"])}
        for f in range(T + 1):
            sc.frame_set(f); fix = Matrix()
            if nm == "Turn": h = Matrix.Translation(ARM.pose.bones["root"].head); fix = h @ Matrix.Rotation(-ARM.pose.bones["root"].rotation_euler.z, 4, "Z") @ h.inverted()  # hướng quay do game điều khiển
            row = []
            for q, r in zip(ARM.pose.bones, rest): m = Cm @ (fix @ q.matrix @ r) @ Ci; row += [m[i][j] for i in range(3) for j in range(4)]
            data.append(row + [ARM[k] for k in KEYS] + [ARM["pale"]])
    B = np.array(data, "<f4"); K.meta.update(anim=K.put(B), stride=B.shape[1], clips=clips, bones=names); lp = b.G[np.searchsorted(b.dense, b.Tl)]; K.meta["mouth"] = [float(x) for x in gl(lp.mean(0) * [1, 0, 1])[0]]; K.meta["eye"] = {s: [float(x) for x in gl(eye["c"] * [1, y, 1])[0]] for s, y in (("L", 1), ("R", -1))}; K.meta.update({k: [float(x) for x in gl(np.array(v))[0]] for k, v in sp.get("points", {}).items()}); K.save(low)
    # --- ảnh nhỏ cho khay thả cá
    ARM.animation_data.action = bpy.data.actions[f"AN_{NAME}_Swim"]; sc.frame_set(6); cd.ortho_scale = sp.get("icon", 2.6); rd.resolution_x = rd.resolution_y = 256; rd.film_transparent = True; rd.image_settings.color_mode = "RGBA"; rd.filepath = f"{out}/icon_{low}.png"; bpy.ops.render.render(write_still=True)
    print("BUILD OK", NAME, "mouth", K.meta["mouth"])


def soft_puff(p):
    w = sstep(-0.9, -0.2, p[:, 0]) * (1 - sstep(0.40, 0.85, p[:, 0])); q = p.copy(); q[:, 1] *= 1 + 0.18 * w; q[:, 2] *= 1 + np.where(p[:, 2] < 0, 0.12, 0.03) * w; return q
def soft_thin(p):
    w = sstep(-0.95, -0.25, p[:, 0]) * (1 - sstep(0.25, 0.75, p[:, 0])); q = p.copy(); q[:, 1] *= 1 - 0.22 * w; q[:, 2] *= 1 - np.where(p[:, 2] < 0, 0.20, 0.04) * w; return q


def image(name, px, path, data=False):
    h, w = px.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True, is_data=data); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.clip(px, 0, 1).astype(np.float32).ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); im.pack(); return im


def material(NAME, col, dat):
    m = bpy.data.materials.new(f"MAT_{NAME}_Skin"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new; N = nt.nodes.new
    c = N("ShaderNodeTexImage"); c.image = col; L(c.outputs[0], b.inputs["Base Color"]); L(c.outputs[1], b.inputs["Alpha"]); d = N("ShaderNodeTexImage"); d.image = dat; s = N("ShaderNodeSeparateColor"); L(d.outputs[0], s.inputs[0])
    j = N("ShaderNodeCombineColor"); L(s.outputs[0], j.inputs[0]); L(s.outputs[1], j.inputs[1]); j.inputs[2].default_value = 0.97; n = N("ShaderNodeNormalMap"); L(j.outputs[0], n.inputs["Color"]); L(n.outputs[0], b.inputs["Normal"]); r = N("ShaderNodeMath"); r.operation = "MULTIPLY_ADD"; r.inputs[1].default_value = -0.62; r.inputs[2].default_value = 0.68; L(s.outputs[2], r.inputs[0]); L(r.outputs[0], b.inputs["Roughness"]); return m


def static(sp, SIZE, out, sway):
    """Cá nhỏ đi đàn: không xương, một ảnh nhỏ, hai morph c, s để uốn mình; web vẽ hàng loạt."""
    low = sp["name"].lower(); b = sp["body"]; place, col, dat = atlas(sp, SIZE, out); K = Pack(out); mat = material(sp["name"], col, dat)
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    for l, (n_in, n, nv, kf, er) in enumerate(sp["lods"]):
        P, N, UV, I = [], [], [], []; off = 0
        for m in [b.mesh(n_in, n, nv), eye_mesh(b.eye, 1, *er), eye_mesh(b.eye, -1, *er), *(f.mesh(kf) for f in sp["fins"])]: P.append(m.V); N.append(m.normals()); UV.append(place(m)); I.append(m.tri + off); off += len(m.V)
        P, N, UV, I = [np.concatenate(q) for q in (P, N, UV, I)]; M = [(sway(P, c, s_) - P, 0 * N) for c, s_ in ((1, 0), (0, 1))]; n_ = low + (str(l) if l else ""); K.mesh(n_, gl(P), gl(N), np.ones((len(P), 4)), I.ravel(), UV, morphs=[(gl(a), gl(d)) for a, d in M])
        me = bpy.data.meshes.new("SM_" + sp["name"] + ("_L" if l else "")); me.from_pydata(P.tolist(), [], I.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); lay = me.uv_layers.new(name="UV"); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); lay.data.foreach_set("uv", UV[vi].ravel().astype(np.float32)); me.materials.append(mat); ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob); ob.location = (0, l, 0); ob.shape_key_add(name="Basis")
        for k, (d, _) in zip("cs", M): ob.shape_key_add(name=k).data.foreach_set("co", (P + d).ravel().astype(np.float32))
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", f"{low}.blend")); K.save(low); print("BUILD OK", sp["name"])


if __name__ == "__main__":
    import real_species
    a = sys.argv[sys.argv.index("--") + 1:]; sp = real_species.make(a[0]); static(sp, int(a[1]), os.path.abspath(a[2]), sp["sway"]) if "sway" in sp else build(sp, int(a[1]), os.path.abspath(a[2]))

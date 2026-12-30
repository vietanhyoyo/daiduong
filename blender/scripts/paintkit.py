"""Vẽ da, vảy, tia vây, vân nhiễu thẳng vào mảng số (numpy). Màu ở sRGB 0..1, độ gồ tính theo đơn vị của mô hình."""
import numpy as np


class Ctx:
    def __init__(self, **k): self.__dict__.update(k)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bell(x, c, w): return np.exp(-((x - c) / w) ** 2)
def mix(a, b, t):
    t = np.clip(np.asarray(t, np.float32), 0, 1)
    if t.ndim and max(np.ndim(a), np.ndim(b)) >= 1: t = t[..., None]
    return a * (1 - t) + b * t
def grad(x, stops):
    """Dải màu: [(vị trí, '#hex')]."""
    c = np.array([hexc(h) for _, h in stops]); p = [q for q, _ in stops]; return np.stack([np.interp(x, p, c[:, i]) for i in range(3)], -1).astype(np.float32)
def _rand(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1274126177) & 0x7fffffff; h = ((h ^ (h >> 13)) * 1103515245) & 0x7fffffff; h = (h ^ (h >> 16)) & 0xffffff; return h.astype(np.float32) / 0xffffff
def noise(x, y, seed=0, wrap=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy; fx, fy = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10); w = (lambda a: np.mod(a, wrap)) if wrap else (lambda a: a)
    r = lambda dx, dy: _rand(w(ix + dx), w(iy + dy), seed); return (r(0, 0) * (1 - fx) + r(1, 0) * fx) * (1 - fy) + (r(0, 1) * (1 - fx) + r(1, 1) * fx) * fy
def fbm(x, y, oct=4, seed=0, wrap=0):
    s = 0; a = 0.5; t = 0
    for i in range(oct): s = s + a * noise(x, y, seed + i * 17, wrap); t += a; x, y, a, wrap = x * 2, y * 2, a / 2, wrap * 2
    return s / t
def cells(x, y, seed=0, jitter=0.8, wrap=0):
    """Khoảng cách tới tâm gần nhất, gần nhì, và số ngẫu nhiên của ô gần nhất."""
    ix, iy = np.floor(x), np.floor(y); d1 = np.full(x.shape, 9.0, np.float32); d2 = d1.copy(); who = np.zeros(x.shape, np.float32); w = (lambda a: np.mod(a, wrap)) if wrap else (lambda a: a)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy; px = cx + 0.5 + jitter * (_rand(w(cx), w(cy), seed) - 0.5); py = cy + 0.5 + jitter * (_rand(w(cx), w(cy), seed + 7) - 0.5); d = np.hypot(x - px, y - py); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); who = np.where(n, _rand(w(cx), w(cy), seed + 13), who); d1 = np.where(n, d, d1)
    return d1, d2, who
def scales(C, R, seed=0, r=0.80):
    """Vảy lợp mái ngói: C tăng về phía đuôi, R là số hàng. Vảy phía đầu đè lên vảy phía sau.
    Trả về độ gồ 0..1, độ gần mép vảy 0..1, số ngẫu nhiên của từng vảy."""
    row = np.floor(R); best = np.full(C.shape, 1e9, np.float32); h = np.zeros(C.shape, np.float32); rim = h.copy(); rnd = h.copy()
    for dr in (-1, 0, 1):
        rr = row + dr; off = np.mod(rr, 2) * 0.5; k = np.floor(C - off)
        for dc in (-1, 0, 1):
            cx = k + dc + off + 0.5; d = np.hypot(C - cx, (R - rr - 0.5) / 1.18) / r; hit = (d < 1) & (cx < best); best = np.where(hit, cx, best)
            h = np.where(hit, 0.35 + 0.65 * np.clip((C - cx) / r * 0.5 + 0.5, 0, 1) - 0.55 * sstep(0.80, 1.0, d), h); rim = np.where(hit, sstep(0.66, 0.98, d), rim); rnd = np.where(hit, _rand(cx * 2, rr, seed), rnd)
    return h, rim, rnd
def edge(A, x, y, w, h, pad):
    """Kéo mép ô ảnh ra ngoài để thu nhỏ không lem."""
    A[y - pad:y, x:x + w] = A[y:y + 1, x:x + w]; A[y + h:y + h + pad, x:x + w] = A[y + h - 1:y + h, x:x + w]; A[y - pad:y + h + pad, x - pad:x] = A[y - pad:y + h + pad, x:x + 1]; A[y - pad:y + h + pad, x + w:x + w + pad] = A[y - pad:y + h + pad, x + w - 1:x + w]
def rays(a, s, n, split=0.45, width=0.16):
    """Tia vây: n tia, từ split trở ra mỗi tia tách đôi. Trả về độ đậm tia 0..1."""
    f = np.abs(np.mod(a * n, 1) - 0.5); t = sstep(split, 1.0, s); return np.exp(-((f - 0.25 * t) / (width * (1 - 0.35 * t))) ** 2)

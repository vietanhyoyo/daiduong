"""Đóng gói lưới cho game web: số nguyên nhỏ gọn, trục đổi từ Blender (Z lên) sang WebGL (Y lên)."""
import json, os
import numpy as np


def gl(a):
    a = np.asarray(a, np.float32).reshape(-1, 3)
    return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)


class Pack:
    def __init__(self, out):
        self.out, self.buf, self.meta = out, bytearray(), {"meshes": {}}

    def put(self, arr):
        while len(self.buf) % 4: self.buf.append(0)
        at = len(self.buf); self.buf += arr.tobytes(); return at

    def mesh(self, name, pos, nor, col, idx, uv=None, joints=None, weights=None, morphs=()):
        """pos/nor/morph đã ở trục WebGL. morphs: [(độ dời, đổi pháp tuyến)]"""
        n = len(pos); S = float(np.abs(pos).max())
        D = max([float(np.abs(d).max()) for d, _ in morphs] + [1e-6])
        def i16(a, s): return np.round(np.concatenate([a / s, np.zeros((n, 1))], 1) * 32767).astype("<i2")
        def i8(a): return np.round(np.clip(np.concatenate([a, np.zeros((n, 1))], 1), -1, 1) * 127).astype("i1")
        m = {"n": n, "count": int(len(idx)), "scale": S, "mscale": D, "morphs": len(morphs)}
        m["pos"] = self.put(i16(pos, S)); m["nor"] = self.put(i8(nor)); m["col"] = self.put(np.round(np.clip(col, 0, 1) * 255).astype("u1"))
        if uv is not None: m["uv"] = self.put(np.round(np.clip(uv, 0, 1) * 65535).astype("<u2"))
        if joints is not None: m["joints"] = self.put(joints.astype("u1")); m["weights"] = self.put(np.round(weights * 255).astype("u1"))
        for k, (d, dn) in enumerate(morphs): m[f"m{k}"] = self.put(i16(d, D)); m[f"mn{k}"] = self.put(i8(dn / 2))
        m["idx"] = self.put(np.asarray(idx, "<u4" if n > 65535 else "<u2")); m["i32"] = n > 65535
        self.meta["meshes"][name] = m
        print(f"MESH {name}: {n} đỉnh, {len(idx) // 3} tam giác, {len(morphs)} morph")

    def save(self, name):
        os.makedirs(self.out, exist_ok=True)
        open(f"{self.out}/{name}.bin", "wb").write(self.buf)
        json.dump(self.meta, open(f"{self.out}/{name}.json", "w"), separators=(",", ":"))
        print("SAVED", name, round(len(self.buf) / 1e6, 2), "MB")


def tris(me):
    me.calc_loop_triangles()
    a = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", a); return a


def get(coll, attr, n, k=3, t=np.float32):
    a = np.empty(n * k, t); coll.foreach_get(attr, a); return a.reshape(n, k) if k > 1 else a

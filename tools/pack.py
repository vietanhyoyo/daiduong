"""Xếp lại byte của lưới cho gzip nén tốt hơn: hiệu số với đỉnh trước, tách riêng từng hàng byte. Trình duyệt gỡ lại bằng unmix() trong web/src/gl.js."""
import numpy as np
def spans(meta):
    for m in meta["meshes"].values():
        n = m["n"]
        for k, w, c in [("pos", 2, 4), ("nor", 1, 4), ("col", 1, 4), ("uv", 2, 2), ("joints", 1, 4), ("weights", 1, 4)] + [(f"m{i}", 2, 4) for i in range(m["morphs"])] + [(f"mn{i}", 1, 4) for i in range(m["morphs"])]:
            if k in m: yield m[k], w, c, n
        yield m["idx"], 4 if m["i32"] else 2, 1, m["count"]
    if "anim" in meta: rows = max(c["at"] + c["frames"] for c in meta["clips"].values()) + 1; yield meta["anim"], 4, meta["stride"], rows
def mix(meta, raw):
    b = np.frombuffer(raw, np.uint8).copy(); T = {1: np.uint8, 2: np.uint16, 4: np.uint32}
    for at, w, c, n in spans(meta): a = b[at:at + w * c * n].copy().view(T[w]).reshape(n, c); d = a.copy(); d[1:] = a[1:] - a[:-1]; b[at:at + w * c * n] = d.view(np.uint8).reshape(n, c, w).transpose(1, 2, 0).ravel()
    return b.tobytes()

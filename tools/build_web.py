"""Gói game thành một file web/index.html, mở trực tiếp hay đưa lên đâu cũng chạy.
Chạy: uv run --no-project --with pillow --with numpy python tools/build_web.py
"""
import base64, gzip, io, json, os, re, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import mix
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web"); D, S = f"{R}/data", f"{R}/src"
b64 = lambda b: base64.b64encode(b).decode()
js = "".join(re.sub(r"^import .*?;\n|^export ", "", open(f"{S}/{n}.js").read(), flags=re.M) for n in ("util", "gl", "sound", "rules", "sync", "decor", "world", "fx", "life", "ui", "game"))
if subprocess.run(["node", "--check", "--input-type=module"], input=js, text=True).returncode: sys.exit("Mã game sai cú pháp, giữ nguyên bản cũ")
KINDS = ("puffer", "clown", "grouper", "shark", "anchovy", "tang", "seahorse", "jelly", "octopus", "ray", "turtle", "lantern", "squid", "prawn", "crab", "seastar", "hammer")
DROP = {"pellet", "shrimp", "bucket", "jar", "jarlid"}  # đồ cho ăn của các bản trước, game không dùng nữa: xoá trắng để không tốn dung lượng
def load(n):
    b, m = bytearray(open(f"{D}/{n}.bin", "rb").read()), json.load(open(f"{D}/{n}.json")); M = m.get("meshes", {}); at = sorted(v["pos"] for v in M.values()) + [m.get("anim") or len(b)]
    for k in DROP & M.keys(): p = M.pop(k)["pos"]; e = min(x for x in at if x > p); b[p:e] = bytes(e - p)
    return (mix(m, bytes(b)) if M else bytes(b)), json.dumps(m, separators=(",", ":"))
data = "".join(f'<script type="text/plain" id="d-{n}">{b64(gzip.compress(b, 9, mtime=0))}</script>\n<script type="application/json" id="m-{n}">{m}</script>\n' for n in (*KINDS, "flora", "reef", "sea", "props", "ui", "font") for b, m in [load(n)])
def skin(n):  # ảnh màu: WebP có độ trong; ảnh độ gồ: JPEG giữ đủ màu
    f, g = io.BytesIO(), io.BytesIO(); Image.open(f"{D}/{n}.png").convert("RGBA").save(f, "WEBP", quality=89, alpha_quality=86, method=6, exact=True); Image.open(f"{D}/{n}_n.png").convert("RGB").save(g, "JPEG", quality=78, subsampling=0, optimize=True); return ((n, "webp", f.getvalue()), (f"{n}_n", "jpeg", g.getvalue()))
def tile(n): f = io.BytesIO(); Image.open(f"{D}/{n}.png").convert("RGB").save(f, "JPEG", quality=86, subsampling=0, optimize=True); return (n, "jpeg", f.getvalue())
pics = [p for n in (*KINDS, "flora") for p in skin(n)] + [tile(n) for n in ("ripple", "grain", "rock", "polyp", "wood")]; print("ảnh:", {n: f"{len(b) // 1024}K" for n, _, b in pics})
data += "\n".join(f'<script type="text/plain" id="t-{n}">data:image/{t};base64,{b64(b)}</script>' for n, t, b in pics)
h = open(f"{S}/index.html").read()
for k, v in (("/*CSS*/", open(f"{S}/style.css").read()), ("<!--DATA-->", data), ("/*JS*/", js)): h = h.replace(k, v)
open(f"{R}/index.html", "w").write(h); print("web/index.html", round(len(h) / 1e6, 2), "MB")

"""Font màu "cá bơi": 40 font, font thứ s vẽ cá ở giây thứ s/20 của mỗi 2 giây.
Chữ số cuối của đồng hồ (0, 2, 4, 6, 8) chọn 1 trong 5 hình, mỗi hình đã nằm sẵn đúng chỗ trong bể; số lẻ để trống.
Nhờ vậy một cảnh widget chứa trọn vòng bơi 10 giây.
"""
import io, os, sys
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.sbixGlyph import Glyph
from fontTools.ttLib.tables.sbixStrike import Strike
from PIL import Image, ImageOps
path, src, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
SCALE, H = 0.68, 158
DIG = [f"d{i}" for i in range(10)]; SEP = {"colon": ":", "period": ".", "comma": ",", "minus": "-", "space": " "}
FEA = "@A=[%s]; lookup H { sub @A by nil; } H; feature ccmp { lookup C { sub @A' lookup H @A; } C; } ccmp;" % " ".join(DIG + list(SEP))
rows = {}
for l in open(path):
    n, k, clip, f, flip, x, y, sc = l.split(); rows[n, int(k)] = (clip, int(f), flip == "1", float(x), float(y), float(sc))
total = 0
for fam, W in (("M", 338), ("S", 158)):
    for s in range(40):
        fb = FontBuilder(1000, isTTF=True); order = [".notdef", "nil"] + DIG + list(SEP); fb.setupGlyphOrder(order)
        fb.setupCharacterMap({**{ord(str(i)): DIG[i] for i in range(10)}, **{ord(c): g for g, c in SEP.items()}})
        pen = TTGlyphPen(None); pen.moveTo((0, 0)); pen.lineTo((0, 1000)); pen.lineTo((1000, 1000)); pen.lineTo((1000, 0)); pen.closePath(); box = pen.glyph()
        empty = TTGlyphPen(None).glyph()
        fb.setupGlyf({g: box if g in DIG and int(g[1]) % 2 == 0 else empty for g in order})
        fb.setupHorizontalMetrics({g: (1000 if g in DIG else 0, 0) for g in order}); fb.setupHorizontalHeader(ascent=1000, descent=0)
        name = f"Swim{fam}{s:02d}"
        fb.setupNameTable({"familyName": name, "styleName": "Regular", "psName": name, "fullName": name, "uniqueFontIdentifier": name})
        fb.setupOS2(sTypoAscender=1000, sTypoDescender=0, sTypoLineGap=0, usWinAscent=1000, usWinDescent=0); fb.setupPost()
        addOpenTypeFeaturesFromString(fb.font, FEA)
        st = Strike(ppem=W * 3, resolution=72)
        for d in range(0, 10, 2):
            clip, f, flip, x, y, sc = rows[fam, d * 20 + s]
            im = Image.open(f"{src}/{clip}/{f:02d}.png").convert("RGBA"); n = round(im.width * SCALE * sc); im = im.resize((n, n), Image.LANCZOS)
            if flip: im = ImageOps.mirror(im)
            b = im.getchannel("A").getbbox(); im = im.crop(b)
            left = x * 3 - n / 2 + b[0]; bottom = (y + (W - H) / 2) * 3 - n / 2 + b[3]
            im = im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)  # nhẹ còn khoảng một phần ba
            buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
            st.glyphs[f"d{d}"] = Glyph(glyphName=f"d{d}", graphicType="png ", originOffsetX=round(left), originOffsetY=round(W * 3 - bottom), imageData=buf.getvalue())
        for g in order: st.glyphs.setdefault(g, Glyph(glyphName=g))
        t = newTable("sbix"); t.version = 1; t.flags = 1; t.strikes = {W * 3: st}; fb.font["sbix"] = t
        fb.save(f"{out}/{name}.ttf"); total += os.path.getsize(f"{out}/{name}.ttf")
print("80 fonts,", round(total / 1e6, 1), "MB")

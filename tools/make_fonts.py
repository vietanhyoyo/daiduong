"""Tạo font đồng hồ cho widget: chỉ CHỮ SỐ CUỐI được vẽ, là một ô vuông đặc hoặc để trống.

FishBlink   : số cuối chẵn -> ô đặc, lẻ -> trống. Dùng với chữ đếm giây: 1 giây hiện, 1 giây ẩn.
Chạy: uv run --no-project --with fonttools python tools/make_fonts.py ios/Shared/Fonts
"""
import os, sys
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
DIG = [f"d{i}" for i in range(10)]
SEP = {"colon": ":", "period": ".", "comma": ",", "minus": "-", "space": " ", "arabicdecimal": "\u066b"}
FEA = """
@DIG = [%s];
@ANY = [%s];
lookup HIDE { sub @ANY by nil; } HIDE;
feature ccmp {
  lookup CHAIN { sub @ANY' lookup HIDE @ANY; } CHAIN;
} ccmp;
""" % (" ".join(DIG), " ".join(DIG + list(SEP)))


def box():
    p = TTGlyphPen(None)
    p.moveTo((0, -200)); p.lineTo((0, 800)); p.lineTo((1000, 800)); p.lineTo((1000, -200)); p.closePath()
    return p.glyph()


def build(name, on):
    fb = FontBuilder(1000, isTTF=True)
    order = [".notdef", "nil"] + DIG + list(SEP)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({**{ord(str(i)): DIG[i] for i in range(10)}, **{ord(c): g for g, c in SEP.items()}, 0x202F: "space", 0xA0: "space"})
    empty = TTGlyphPen(None).glyph()
    fb.setupGlyf({g: box() if g in DIG and int(g[1]) in on else empty for g in order})
    fb.setupHorizontalMetrics({g: (1000 if g in DIG else 0, 0) for g in order})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({"familyName": name, "styleName": "Regular", "psName": f"{name}-Regular", "fullName": name, "uniqueFontIdentifier": name})
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, sTypoLineGap=0, usWinAscent=800, usWinDescent=200)
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, FEA)
    fb.save(f"{out}/{name}.ttf")


build("FishBlink", {0, 2, 4, 6, 8})
print("fonts:", sorted(os.listdir(out)))

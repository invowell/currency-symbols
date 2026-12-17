#!/usr/bin/env python3
"""
Build the unified Invowell Currencies webfont (WOFF2 + TTF) from system/custom fonts.

Usage:
  /usr/bin/python3 scripts/build-currency-font.py
  /usr/bin/python3 scripts/build-currency-font.py --extra-font path/to/new-symbol.ttf

To add a new Unicode currency symbol in the future:
  1. Add its Unicode code point to CURRENCY_CODEPOINTS below (e.g. 0x20C4).
  2. If the glyph is not in your system Noto fonts, pass --extra-font path/to/font.ttf
     or --svg 20C4=path/to/symbol.svg.
  3. Run this script to regenerate invowell-currency-symbols.{woff2,ttf}.
  4. Update `unicode-range` in css file, checkout the demo file
"""

import argparse
import os
import shutil
import tempfile
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import SVGPath
from fontTools.ttLib import TTFont

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = ROOT_DIR
DEMO_FONTS_DIR = os.path.join(ROOT_DIR, "demo", "fonts")
EXISTING_TTF = os.path.join(OUT_DIR, "invowell-currency-symbols.ttf")

TARGET_UPM = 1000

# Dedicated Unicode currency symbol code points
CURRENCY_CODEPOINTS = sorted({
    0x0024,  # $ Dollar
    0x00A2,  # ¢ Cent
    0x00A3,  # £ Pound
    0x00A4,  # ¤ Generic Currency
    0x00A5,  # ¥ Yen / Yuan
    0x0192,  # ƒ Florin / Guilder
    0x058F,  # ֏ Armenian Dram
    0x060B,  # ؋ Afghani
    0x09F3,  # ৳ Bengali Taka
    0x0E3F,  # ฿ Thai Baht
    0x17DB,  # ៛ Khmer Riel
    0x20A1,  # ₡ Colon
    0x20A3,  # ₣ French / CFP Franc
    0x20A6,  # ₦ Naira
    0x20A8,  # ₨ Rupee
    0x20A9,  # ₩ Won
    0x20AA,  # ₪ New Shekel
    0x20AB,  # ₫ Dong
    0x20AC,  # € Euro
    0x20AD,  # ₭ Kip
    0x20AE,  # ₮ Tugrik
    0x20B1,  # ₱ Peso
    0x20B2,  # ₲ Guarani
    0x20B4,  # ₴ Hryvnia
    0x20B5,  # ₵ Cedi
    0x20B8,  # ₸ Tenge
    0x20B9,  # ₹ Indian Rupee
    0x20BA,  # ₺ Turkish Lira
    0x20BC,  # ₼ Manat
    0x20BD,  # ₽ Ruble
    0x20BE,  # ₾ Lari
    0x20BF,  # ₿ Bitcoin
    0x20C0,  # ⃀ Kyrgyzstani Som
    0x20C1,  # ⃁ Saudi Riyal
    0x20C4,  # ⃄ Omani Rial
    0xFDFC,  # ﷼ Rial
})

DEFAULT_SOURCE_FONTS = [
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansSymbols-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansKhmer-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArmenian-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansLao-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansHebrew-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansGeorgian-Regular.ttf",
    "/usr/share/fonts/truetype/andika/Andika-Regular.ttf",
]


def copy_scaled_glyph(glyph_set, src_glyph_name, scale):
    rec = DecomposingRecordingPen(glyph_set)
    glyph_set[src_glyph_name].draw(rec)
    tt_pen = TTGlyphPen(None)
    target_pen = tt_pen if abs(scale - 1.0) < 1e-6 else TransformPen(tt_pen, (scale, 0, 0, scale, 0, 0))
    rec.replay(target_pen)
    return tt_pen.glyph()


def build_glyph_from_svg(svg_path, target_height=630.0, side_bearing=30):
    svg = SVGPath(svg_path)
    bp = BoundsPen(None)
    svg.draw(bp)
    x_min, y_min, x_max, y_max = bp.bounds
    width, height = x_max - x_min, y_max - y_min
    scale = target_height / float(height)
    tx = -x_min * scale + side_bearing
    ty = y_max * scale
    tt_pen = TTGlyphPen(None)
    cu2qu_pen = Cu2QuPen(tt_pen, max_err=1.0, reverse_direction=False)
    transform_pen = TransformPen(cu2qu_pen, (scale, 0, 0, -scale, tx, ty))
    svg.draw(transform_pen)
    glyph = tt_pen.glyph()
    glyph.recalcBounds(None)
    advance = int(round(width * scale + 2 * side_bearing))
    return glyph, (advance, int(round(glyph.xMin)))


def main():
    parser = argparse.ArgumentParser(description="Build invowell-currency-symbols.{woff2,ttf}")
    parser.add_argument(
        "--extra-font",
        action="append",
        default=[],
        help="Additional TTF/OTF/WOFF2 font file(s) to search first for new/custom glyphs",
    )
    parser.add_argument(
        "--svg",
        action="append",
        default=[],
        help="Import a glyph from an SVG file as HEX=PATH[:HEIGHT] (e.g. 20C4=omr.svg:630)",
    )
    args = parser.parse_args()

    svg_overrides = {}
    for item in args.svg:
        cp_hex, rest = item.split("=", 1)
        if ":" in rest and rest.rsplit(":", 1)[1].replace(".", "", 1).isdigit():
            svg_path, height_str = rest.rsplit(":", 1)
            target_h = float(height_str)
        else:
            svg_path, target_h = rest, 630.0
        svg_overrides[int(cp_hex, 16)] = (svg_path, target_h)

    os.makedirs(OUT_DIR, exist_ok=True)

    # Snapshot existing invowell-currency-symbols.ttf to a temp file so we can preserve
    # previously imported custom glyphs (like U+20C1 Saudi Riyal) while overwriting output
    tmp_existing = None
    if os.path.exists(EXISTING_TTF):
        fd, tmp_existing = tempfile.mkstemp(suffix=".ttf")
        os.close(fd)
        shutil.copy2(EXISTING_TTF, tmp_existing)

    source_paths = [*args.extra_font, *DEFAULT_SOURCE_FONTS]
    if tmp_existing:
        source_paths.append(tmp_existing)

    loaded_fonts = []
    for path in source_paths:
        if os.path.exists(path):
            tt = TTFont(path)
            loaded_fonts.append((path, tt, tt.getBestCmap(), tt["head"].unitsPerEm, tt.getGlyphSet()))

    glyph_order = [".notdef"]
    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (500, 0)}
    cmap = {}
    missing = []

    try:
        for cp in CURRENCY_CODEPOINTS:
            dst_gname = f"uni{cp:04X}"
            if cp in svg_overrides:
                svg_path, target_h = svg_overrides[cp]
                glyph, metric = build_glyph_from_svg(svg_path, target_height=target_h)
                glyphs[dst_gname] = glyph
                metrics[dst_gname] = metric
                glyph_order.append(dst_gname)
                cmap[cp] = dst_gname
                continue

            matched = None
            for path, tt, f_cmap, upm, gset in loaded_fonts:
                if cp in f_cmap:
                    gname = f_cmap[cp]
                    # Skip empty placeholder glyphs if another source has a real outline
                    if "glyf" in tt and tt["glyf"][gname].numberOfContours == 0:
                        continue
                    matched = (path, tt, gname, upm, gset)
                    break

            if not matched:
                missing.append(f"U+{cp:04X}")
                continue

            _, tt, src_gname, upm, gset = matched
            scale = TARGET_UPM / float(upm)
            glyphs[dst_gname] = copy_scaled_glyph(gset, src_gname, scale)
            adv, lsb = tt["hmtx"][src_gname]
            metrics[dst_gname] = (int(round(adv * scale)), int(round(lsb * scale)))
            glyph_order.append(dst_gname)
            cmap[cp] = dst_gname

        if missing:
            raise RuntimeError(f"Missing glyphs: {', '.join(missing)}")

        fb = FontBuilder(TARGET_UPM, isTTF=True)
        fb.setupGlyphOrder(glyph_order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=1069, descent=-293)
        fb.setupNameTable({
            "familyName": "Invowell Currencies",
            "styleName": "Regular",
            "uniqueFontIdentifier": "InvowellCurrencies-Regular-1.0",
            "fullName": "Invowell Currencies Regular",
            "version": "Version 1.000",
            "psName": "InvowellCurrencies-Regular",
        })
        fb.setupOS2(
            sTypoAscender=1069,
            sTypoDescender=-293,
            usWinAscent=1069,
            usWinDescent=293,
            sxHeight=536,
            sCapHeight=714,
        )
        fb.setupPost()

        ttf_path = os.path.join(OUT_DIR, "invowell-currency-symbols.ttf")
        woff2_path = os.path.join(OUT_DIR, "invowell-currency-symbols.woff2")

        fb.font.save(ttf_path)
        fb.font.flavor = "woff2"
        fb.font.save(woff2_path)

        if os.path.isdir(DEMO_FONTS_DIR):
            shutil.copy2(ttf_path, os.path.join(DEMO_FONTS_DIR, "invowell-currency-symbols.ttf"))
            shutil.copy2(woff2_path, os.path.join(DEMO_FONTS_DIR, "invowell-currency-symbols.woff2"))

        print(f"Built {len(cmap)} currency glyphs successfully!")
        print(f"  TTF:   {os.path.getsize(ttf_path):,} bytes -> {ttf_path}")
        print(f"  WOFF2: {os.path.getsize(woff2_path):,} bytes -> {woff2_path}")
    finally:
        if tmp_existing and os.path.exists(tmp_existing):
            os.remove(tmp_existing)


if __name__ == "__main__":
    main()

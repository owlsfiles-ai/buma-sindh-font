#!/usr/bin/env python3
"""Build free OFL Arabic display/text typefaces from OFL-licensed bases.

Independent alternatives in function only: no glyph, file, metric or name is
taken from King Fahd Complex (KFGQPC) fonts, and no affiliation is claimed.
Every output is a renamed derivative of an SIL OFL 1.1 base listed in
FONTLOG.md / licenses/, with the base copyright retained in the name table.

Usage:  python3 src/build.py <kufi|dar|screen|sindh|decor>
Deps:   fonttools, brotli, shapely, pillow (with libraqm for specimens)
Code licence: MIT. Font licence: SIL OFL 1.1 (see OFL.txt).
"""
import copy, hashlib, io, json, os, sys, urllib.request
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("OFL_BASE_CACHE", "/tmp/ofbases"))
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"

# base key -> (path under google/fonts/ofl, local cache name)
BASES = {
    "notokufi":  ("notokufiarabic/NotoKufiArabic%5Bwght%5D.ttf", "NotoKufi.ttf"),
    "reemkufi":  ("reemkufi/ReemKufi%5Bwght%5D.ttf", "ReemKufi.ttf"),
    "cairo":     ("cairo/Cairo%5Bslnt%2Cwght%5D.ttf", "Cairo.ttf"),
    "changa":    ("changa/Changa%5Bwght%5D.ttf", "Changa.ttf"),
    "plex":      ("ibmplexsansarabic/IBMPlexSansArabic-{w}.ttf", "Plex-{w}.ttf"),
    "readex":    ("readexpro/ReadexPro%5BHEXP%2Cwght%5D.ttf", "ReadexPro.ttf"),
    "scheh":     ("scheherazadenew/ScheherazadeNew-{w}.ttf", "Scheh-{w}.ttf"),
    "amiri":     ("amiri/Amiri-{w}.ttf", "Amiri-{w}.ttf"),
    "aref":      ("arefruqaa/ArefRuqaa-{w}.ttf", "Aref-{w}.ttf"),
    "rakkas":    ("rakkas/Rakkas-Regular.ttf", "Rakkas.ttf"),
}

# Each family: two visibly different editions, each with all requested styles.
# style tuple: (style name, weight class, source weight/axes, transform, arg)
FAMILIES = {
    "kufi": dict(
        repo="buma-kufi-font", sample="الخط الكوفي عنوانٌ يليق بالمخطوط",
        editions=[
            dict(family="Buma Kufi", ar="بومة كوفي", base="notokufi", styles=[
                ("Regular", 400, {"wght": 400}, None, None),
                ("Extended", 400, {"wght": 400}, "scale_x", 1.28)]),
            dict(family="Sahra Kufi", ar="صحراء كوفي", base="reemkufi", styles=[
                ("Regular", 400, {"wght": 400}, None, None),
                ("Extended", 400, {"wght": 400}, "scale_x", 1.22)]),
        ]),
    "dar": dict(
        repo="buma-dar-font", sample="عناوين عربية حديثة بخمسة أنماط",
        editions=[
            dict(family="Buma Dar", ar="بومة دار", base="cairo", styles=[
                (s, w, {"wght": w, "slnt": 0}, None, None) for s, w in
                [("Light", 300), ("Regular", 400), ("Medium", 500),
                 ("Bold", 700), ("ExtraBold", 800)]]),
            dict(family="Sahra Dar", ar="صحراء دار", base="changa", styles=[
                (s, w, {"wght": w}, "scale_x", 1.04) for s, w in
                [("Light", 300), ("Regular", 400), ("Medium", 500),
                 ("Bold", 700), ("ExtraBold", 800)]]),
        ]),
    "screen": dict(
        repo="buma-screen-font", sample="نصٌّ واضح على الهاتف والشاشة",
        editions=[
            dict(family="Buma Screen", ar="بومة شاشة", base="plex", styles=[
                (s, w, s, None, None) for s, w in
                [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)]]),
            dict(family="Sahra Screen", ar="صحراء شاشة", base="readex", styles=[
                (s, w, {"wght": w, "HEXP": 40}, None, None) for s, w in
                [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)]]),
        ]),
    "sindh": dict(
        repo="buma-sindh-font", sample="سنڌي ٻوليءَ جا اکر: ٻ ڀ ڄ ڃ ڍ ڙ ڪ ڳ ڻ",
        editions=[
            dict(family="Buma Sindh", ar="بومة سند", base="scheh", styles=[
                ("Regular", 400, "Regular", None, None),
                ("Bold", 700, "Bold", None, None)]),
            dict(family="Sahra Sindh", ar="صحراء سند", base="amiri", styles=[
                ("Regular", 400, "Regular", "scale_x", 1.02),
                ("Bold", 700, "Bold", "scale_x", 1.02)]),
        ]),
    "decor": dict(
        repo="buma-decor-font", sample="زخرفة عربية للعناوين الكبيرة",
        editions=[
            dict(family="Buma Decor", ar="بومة مزخرف", base="aref", styles=[
                ("Regular", 400, "Regular", None, None),
                ("Hollow", 400, "Bold", "hollow", 30),
                ("Filled", 700, "Bold", "filled", 13)]),
            dict(family="Sahra Decor", ar="صحراء مزخرف", base="rakkas", styles=[
                ("Regular", 400, "Regular", None, None),
                ("Hollow", 400, "Regular", "hollow", 27),
                ("Filled", 700, "Regular", "filled", 14)]),
        ]),
}

VERSION = "1.0.0"


def fetch(base_key, weight_name="Regular"):
    rel, local = BASES[base_key]
    rel, local = rel.format(w=weight_name), local.format(w=weight_name)
    path = CACHE / local
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(GF + rel, path)
    return path


def load(base_key, src):
    """src: dict of variation axes, or static weight name."""
    if isinstance(src, dict):
        font = TTFont(fetch(base_key))
        instantiateVariableFont(font, src, inplace=True)
        return font
    return TTFont(fetch(base_key, src))


def _walk_scale(obj, factor, seen):
    if id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj, (list, tuple)):
        for v in obj:
            _walk_scale(v, factor, seen)
        return
    if not hasattr(obj, "__dict__"):
        return
    for attr in ("XCoordinate", "XAdvance", "XPlacement"):
        if hasattr(obj, attr) and isinstance(getattr(obj, attr), (int, float)):
            setattr(obj, attr, round(getattr(obj, attr) * factor))
    for v in vars(obj).values():
        _walk_scale(v, factor, seen)


def scale_x(font, factor):
    """Horizontal scale: outlines, advances and GPOS anchors together,
    so Arabic joins and mark placement stay aligned."""
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours == 0:
            continue
        if g.isComposite():
            g.expand(glyf)
        coords, end_pts, flags = g.getCoordinates(glyf)
        coords = [(round(x * factor), y) for x, y in coords]
        from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
        g.coordinates=GlyphCoordinates(coords); g.endPtsOfContours=list(end_pts); g.flags=bytearray(flags); g.numberOfContours=len(end_pts)
        from fontTools.ttLib.tables.ttProgram import Program as _Prog
        g.program=_Prog()
        g.recalcBounds(glyf)
    hmtx = font["hmtx"]
    for name in font.getGlyphOrder():
        adv, lsb = hmtx[name]
        hmtx[name] = (round(adv * factor), round(lsb * factor))
    if "GPOS" in font:
        _walk_scale(font["GPOS"].table, factor, set())
    if "GDEF" in font and getattr(font["GDEF"].table, "LigCaretList", None):
        _walk_scale(font["GDEF"].table.LigCaretList, factor, set())
    if "kern" in font:
        for sub in font["kern"].kernTables:
            sub.kernTable = {k: round(v * factor) for k, v in sub.kernTable.items()}
    head, hhea, os2 = font["head"], font["hhea"], font["OS/2"]
    head.xMin, head.xMax = round(head.xMin * factor), round(head.xMax * factor)
    hhea.advanceWidthMax = round(hhea.advanceWidthMax * factor)
    hhea.minLeftSideBearing = round(hhea.minLeftSideBearing * factor)
    hhea.minRightSideBearing = round(hhea.minRightSideBearing * factor)
    hhea.xMaxExtent = round(hhea.xMaxExtent * factor)
    os2.xAvgCharWidth = round(os2.xAvgCharWidth * factor)


def _flatten_contours(font, glyph):
    """Glyph -> list of polygons (quadratic curves subdivided)."""
    glyf = font["glyf"]
    coords, end_pts, flags = glyph.getCoordinates(glyf)
    polys, start = [], 0
    for end in end_pts:
        pts = [(coords[i], bool(flags[i] & 1)) for i in range(start, end + 1)]
        start = end + 1
        # insert implied on-curve midpoints between consecutive off-curve pts
        exp = []
        for i, (p, on) in enumerate(pts):
            exp.append((p, on))
            q, q_on = pts[(i + 1) % len(pts)]
            if not on and not q_on:
                exp.append((((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), True))
        # rotate to start on-curve
        if not exp[0][1]:
            exp = exp[1:] + exp[:1] if exp[-1][1] else exp
        poly, i = [], 0
        while i < len(exp):
            p, on = exp[i]
            if on:
                poly.append(p); i += 1
            else:
                p0 = poly[-1] if poly else exp[-1][0]
                p2 = exp[(i + 1) % len(exp)][0]
                for t in (0.25, 0.5, 0.75, 1.0):
                    poly.append(((1-t)**2*p0[0] + 2*(1-t)*t*p[0] + t*t*p2[0],
                                 (1-t)**2*p0[1] + 2*(1-t)*t*p[1] + t*t*p2[1]))
                i += 2
        if len(poly) >= 3:
            polys.append(poly)
    return polys


def _signed_area(poly):
    return sum(poly[i][0]*poly[(i+1) % len(poly)][1] -
               poly[(i+1) % len(poly)][0]*poly[i][1] for i in range(len(poly))) / 2


def outline_transform(font, mode, amount):
    """hollow: keep an inner ring of `amount` units. filled: expand by
    `amount` and close small counters. Display use; see LIMITS.md."""
    from shapely.geometry import Polygon, MultiPolygon
    from shapely.ops import unary_union
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    upem = font["head"].unitsPerEm
    scale = upem / 1000.0
    amount *= scale
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours == 0:
            continue
        if g.isComposite():
            g.expand(glyf)
        # Classify by containment depth, not winding: bases differ.
        cand = []
        for poly in _flatten_contours(font, g):
            p = Polygon(poly)
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty and p.area > 0:
                cand.append(p)
        outers, holes = [], []
        for i, p in enumerate(cand):
            depth = sum(1 for j, q in enumerate(cand)
                        if j != i and q.area > p.area and
                        q.contains(p.representative_point()))
            (outers if depth % 2 == 0 else holes).append(p)
        if not outers:
            continue
        shape = unary_union(outers)
        if holes:
            shape = shape.difference(unary_union(holes))
        if shape.is_empty:
            continue
        if mode == "filled":
            # close small counters, then embolden
            parts = shape.geoms if isinstance(shape, MultiPolygon) else [shape]
            rebuilt = []
            for part in parts:
                keep = [r for r in part.interiors
                        if Polygon(r).area > 9000 * scale * scale]
                rebuilt.append(Polygon(part.exterior, keep))
            shape = unary_union(rebuilt).buffer(amount, join_style=1)
        else:  # hollow: slight pre-expansion so thin strokes survive
            shape = shape.buffer(amount * 0.35, join_style=1)
            inner = shape.buffer(-amount, join_style=1)
            ring = shape.difference(inner) if not inner.is_empty else shape
            if inner.is_empty or ring.area > 0.93 * shape.area:
                ring = shape.buffer(amount/2, join_style=1).difference(
                    shape.buffer(-amount/2, join_style=1))
            shape = ring
        shape = shape.simplify(1.2 * scale, preserve_topology=True)
        if shape.is_empty:
            continue
        parts = shape.geoms if isinstance(shape, MultiPolygon) else [shape]
        coords, end_pts, flags = [], [], []
        for part in parts:
            rings = [(list(part.exterior.coords), True)] + \
                    [(list(r.coords), False) for r in part.interiors]
            for ring, is_outer in rings:
                ring = ring[:-1]  # drop closing duplicate
                if len(ring) < 3:
                    continue
                if (_signed_area(ring) < 0) != is_outer:
                    ring = ring[::-1]
                coords.extend((round(x), round(y)) for x, y in ring)
                flags.extend([1] * len(ring))
                end_pts.append(len(coords) - 1)
        if not coords:
            continue
        g.coordinates=GlyphCoordinates(coords); g.endPtsOfContours=list(end_pts); g.flags=bytearray(flags); g.numberOfContours=len(end_pts)
        from fontTools.ttLib.tables.ttProgram import Program as _Prog
        g.program=_Prog()
        g.recalcBounds(glyf)


def rename(font, family, ar_family, style, weight):
    ps_family = family.replace(" ", "")
    ps = f"{ps_family}-{style}"
    full = f"{family} {style}"
    name = font["name"]
    orig_copyright = name.getDebugName(0) or ""
    for nid in list({n.nameID for n in name.names}):
        if nid in (7, 18, 20, 21, 22, 25):
            name.removeNames(nameID=nid)
    def setn(nid, text, lang=0x409):
        name.setName(text, nid, 3, 1, lang)
        name.setName(text, nid, 1, 0, 0)
    setn(0, orig_copyright.rstrip() +
         f" Derivative '{family}' {VERSION} by owlsfiles-ai, SIL OFL 1.1.")
    setn(1, family); setn(2, style); setn(3, f"{VERSION};owls;{ps}")
    setn(4, full); setn(5, f"Version {VERSION}"); setn(6, ps)
    setn(8, "owlsfiles-ai"); setn(11, "https://github.com/owlsfiles-ai")
    setn(13, "Licensed under the SIL Open Font License, Version 1.1. "
             "See OFL.txt in the source repository.")
    setn(14, "https://openfontlicense.org")
    setn(16, family); setn(17, style)
    # Arabic family/style names (Windows, ar-SA)
    name.setName(ar_family, 1, 3, 1, 0x401)
    name.setName(ar_family, 16, 3, 1, 0x401)
    name.setName(style, 2, 3, 1, 0x401)
    name.setName(style, 17, 3, 1, 0x401)
    os2, head = font["OS/2"], font["head"]
    os2.usWeightClass = weight
    bold = weight >= 700
    os2.fsSelection = (os2.fsSelection & ~0x61) | (0x20 if bold else 0x40)
    head.macStyle = (head.macStyle & ~1) | (1 if bold else 0)
    head.fontRevision = float(VERSION.rsplit(".", 1)[0])
    for tag in ("fvar", "gvar", "avar", "HVAR", "VVAR", "MVAR", "STAT"):
        if tag in font:
            del font[tag]
    return ps


def build(family_key):
    fam = FAMILIES[family_key]
    ttf_dir, woff_dir = ROOT / "fonts/ttf", ROOT / "fonts/woff2"
    ttf_dir.mkdir(parents=True, exist_ok=True)
    woff_dir.mkdir(parents=True, exist_ok=True)
    built = []
    for ed in fam["editions"]:
        for style, weight, src, transform, arg in ed["styles"]:
            font = load(ed["base"], src)
            if transform == "scale_x":
                scale_x(font, arg)
            elif transform in ("hollow", "filled"):
                outline_transform(font, transform, arg)
            ps = rename(font, ed["family"], ed["ar"], style, weight)
            ttf_path = ttf_dir / f"{ps}.ttf"
            font.save(ttf_path)
            font.flavor = "woff2"
            woff_path = woff_dir / f"{ps}.woff2"
            font.save(woff_path)
            # QA: reopen both, verify identity + Arabic cmap + shaping tables
            for p in (ttf_path, woff_path):
                chk = TTFont(p)
                assert chk["name"].getDebugName(6) == ps, p
                cmap = chk.getBestCmap()
                arabic = sum(1 for c in cmap if 0x600 <= c <= 0x6FF)
                assert arabic >= 60, (p, arabic)
                assert "GSUB" in chk and "GPOS" in chk, p
            built.append(dict(ps=ps, family=ed["family"], ar=ed["ar"],
                              style=style, weight=weight, base=ed["base"],
                              transform=transform, arg=arg,
                              arabic=arabic, glyphs=len(font.getGlyphOrder()),
                              ttf=ttf_path.name, woff2=woff_path.name,
                              ttf_bytes=ttf_path.stat().st_size,
                              woff2_bytes=woff_path.stat().st_size))
            print(f"{ps}: {arabic} Arabic cmap, {built[-1]['glyphs']} glyphs, "
                  f"ttf {built[-1]['ttf_bytes']}B woff2 {built[-1]['woff2_bytes']}B")
    (ROOT / "fonts/manifest.json").write_text(
        json.dumps(built, ensure_ascii=False, indent=1), encoding="utf-8")
    sums = []
    for b in built:
        for d, key in ((ttf_dir, "ttf"), (woff_dir, "woff2")):
            h = hashlib.sha256((d / b[key]).read_bytes()).hexdigest()
            sums.append(f"{h}  fonts/{d.name}/{b[key]}")
    (ROOT / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    specimen(fam, built)
    return built


def specimen(fam, built):
    from PIL import Image, ImageDraw, ImageFont
    W, row_h = 1600, 190
    img = Image.new("RGB", (W, row_h * len(built) + 30), (250, 248, 243))
    dr = ImageDraw.Draw(img)
    try:
        label_font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    except OSError:
        label_font = ImageFont.load_default()
    y = 20
    for b in built:
        dr.text((30, y), f"{b['family']} {b['style']}  ({b['ar']})",
                fill=(90, 70, 40), font=label_font)
        size = 84
        while size > 30:
            f = ImageFont.truetype(str(ROOT / "fonts/ttf" / b["ttf"]), size,
                                   layout_engine=ImageFont.Layout.RAQM)
            if dr.textlength(fam["sample"], font=f, direction="rtl",
                             language="ar") <= W - 70:
                break
            size -= 6
        dr.text((W - 30, y + 45), fam["sample"], fill=(25, 25, 25), font=f,
                anchor="ra", direction="rtl", language="ar")
        y += row_h
    out = ROOT / "specimen"; out.mkdir(exist_ok=True)
    img.save(out / "specimen.png")
    faces = "\n".join(
        f"@font-face{{font-family:'{b['ps']}';src:url('../fonts/woff2/{b['woff2']}') "
        f"format('woff2');}}" for b in built)
    rows = "\n".join(
        f"<section><h2>{b['family']} {b['style']} — {b['ar']}</h2>"
        f"<p dir=rtl lang=ar style=\"font-family:'{b['ps']}'\">{fam['sample']}</p>"
        f"<p dir=rtl lang=ar style=\"font-family:'{b['ps']}'\">"
        f"ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن هـ و ي ٠١٢٣٤٥٦٧٨٩</p></section>"
        for b in built)
    (out / "index.html").write_text(
        f"<!doctype html><html lang=ar><meta charset=utf-8>"
        f"<title>Specimen</title><style>{faces}"
        f"body{{font-family:sans-serif;margin:2rem;background:#faf8f3}}"
        f"p{{font-size:3rem;line-height:1.9}}</style>{rows}</html>",
        encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1])

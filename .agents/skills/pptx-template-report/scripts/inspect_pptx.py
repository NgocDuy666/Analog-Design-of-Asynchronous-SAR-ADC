#!/usr/bin/env python3
"""Inspect a reference .pptx file: slide size, themes, layouts, shapes, fonts, colors, and table styles."""

import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
EMU = 914400.0


def inspect_pptx(path):
    print("=" * 80)
    print("FILE:", os.path.basename(path))
    with zipfile.ZipFile(path, "r") as z:
        names = z.namelist()
        ct = ET.fromstring(z.read("[Content_Types].xml"))
        defaults = sorted(
            f"{el.attrib['Extension']}={el.attrib['ContentType']}"
            for el in ct
            if el.tag.endswith("Default")
        )
        print("Content-Types defaults:", ", ".join(defaults))

        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        sld_sz = pres.find("p:sldSz", NS)
        if sld_sz is not None:
            cx, cy = int(sld_sz.attrib["cx"]), int(sld_sz.attrib["cy"])
            print(f"Slide size: {cx} x {cy} EMU ({cx / EMU:.2f} x {cy / EMU:.2f} in)")

        for t in sorted(n for n in names if re.match(r"ppt/theme/theme\d+\.xml$", n)):
            tr = ET.fromstring(z.read(t))
            fs = tr.find(".//a:fontScheme", NS)
            if fs is not None:
                maj = fs.find("a:majorFont/a:latin", NS)
                minf = fs.find("a:minorFont/a:latin", NS)
                print(
                    f"Theme {t}: major={maj.attrib.get('typeface') if maj is not None else None}, "
                    f"minor={minf.attrib.get('typeface') if minf is not None else None}"
                )
            cs = tr.find(".//a:clrScheme", NS)
            if cs is not None:
                colors = {
                    child.tag.split("}")[-1]: (child[0].attrib.get("val") or child[0].attrib.get("lastClr"))
                    for child in cs
                    if len(child)
                }
                print(f"Theme colors: {colors}")

        layouts = sorted(n for n in names if re.match(r"ppt/slideLayouts/slideLayout\d+\.xml$", n))
        print(f"Layouts ({len(layouts)}):")
        for l in layouts:
            lr = ET.fromstring(z.read(l))
            csld = lr.find("p:cSld", NS)
            lname = csld.attrib.get("name", "") if csld is not None else ""
            print(f"  {l}: '{lname}'")

        rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        rmap = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
        sld_ids = pres.findall(".//p:sldIdLst/p:sldId", NS)
        print(f"Total slides: {len(sld_ids)}")

        for idx, sid in enumerate(sld_ids, 1):
            rid = sid.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target = "ppt/" + rmap[rid].lstrip("/")
            srel_path = target.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
            layout_used = ""
            if srel_path in names:
                sr = ET.fromstring(z.read(srel_path))
                for rel in sr:
                    if "slideLayout" in rel.attrib.get("Type", ""):
                        layout_used = rel.attrib.get("Target", "")
            print(f"\n--- Slide {idx} ({target}, layout={layout_used}) ---")
            sxml = ET.fromstring(z.read(target))
            for sp in sxml.findall(".//p:spTree/*", NS):
                tag = sp.tag.split("}")[-1]
                nv = sp.find(".//p:cNvPr", NS)
                sname = nv.attrib.get("name", "") if nv is not None else ""
                xfrm = sp.find("./p:spPr/a:xfrm", NS) or sp.find("./p:xfrm", NS)
                pos = ""
                if xfrm is not None:
                    off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
                    if off is not None and ext is not None:
                        pos = (
                            f"pos=({int(off.attrib['x']) / EMU:.2f},{int(off.attrib['y']) / EMU:.2f}) "
                            f"sz=({int(ext.attrib['cx']) / EMU:.2f}x{int(ext.attrib['cy']) / EMU:.2f})"
                        )
                if tag == "pic":
                    print(f"  [PIC] {sname} {pos}")
                elif tag == "cxnSp":
                    ln = sp.find("./p:spPr/a:ln", NS)
                    lw = ln.attrib.get("w") if ln is not None else None
                    print(f"  [LINE] {sname} {pos} w={lw}")
                elif tag == "graphicFrame":
                    tbl = sp.find(".//a:tbl", NS)
                    if tbl is not None:
                        cols = [round(int(c.attrib["w"]) / EMU, 2) for c in tbl.findall("./a:tblGrid/a:gridCol", NS)]
                        rows = tbl.findall("./a:tr", NS)
                        tsid = tbl.find("./a:tblPr/a:tableStyleId", NS)
                        print(f"  [TABLE] {sname} {pos} rows={len(rows)} cols={cols} style={tsid.text if tsid is not None else None}")
                        for ri, tr in enumerate(rows[:3]):
                            cells = ["".join(t.text or "" for t in tc.findall(".//a:t", NS)).strip() for tc in tr.findall("./a:tc", NS)]
                            c0 = tr.find("./a:tc", NS)
                            tcpr = c0.find("a:tcPr", NS) if c0 is not None else None
                            r0 = c0.find(".//a:r/a:rPr", NS) if c0 is not None else None
                            sz = int(r0.attrib["sz"]) / 100 if (r0 is not None and "sz" in r0.attrib) else None
                            fill_el = tcpr.find("./a:solidFill", NS) if tcpr is not None else None
                            fill_s = ET.tostring(fill_el, encoding="unicode") if fill_el is not None else "noFill"
                            print(f"    R{ri} (sz={sz}pt, fill={fill_s[:90]}): {cells}")
                elif tag == "sp":
                    tx = sp.find("p:txBody", NS)
                    if tx is None:
                        continue
                    paras = []
                    for p_el in tx.findall("a:p", NS):
                        txt = "".join(t.text or "" for t in p_el.findall(".//a:t", NS)).strip()
                        if not txt:
                            continue
                        r_infos = set()
                        for r_el in p_el.findall("a:r", NS):
                            rpr = r_el.find("a:rPr", NS)
                            sz = int(rpr.attrib["sz"]) / 100 if (rpr is not None and "sz" in rpr.attrib) else None
                            b = rpr.attrib.get("b") if rpr is not None else None
                            lat = rpr.find("a:latin", NS) if rpr is not None else None
                            fn = lat.attrib.get("typeface") if lat is not None else None
                            sf = rpr.find("a:solidFill", NS) if rpr is not None else None
                            clr = sf[0].attrib.get("val") if (sf is not None and len(sf)) else None
                            r_infos.add(f"({fn},{sz}pt,b={b},c={clr})")
                        paras.append(f"'{txt[:100]}' [{','.join(sorted(r_infos))}]")
                    if paras:
                        print(f"  [SP] {sname} {pos}")
                        for pl in paras:
                            print(f"    {pl}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 inspect_pptx.py <file1.pptx> [file2.pptx ...]")
        sys.exit(1)
    for p in sys.argv[1:]:
        inspect_pptx(p)

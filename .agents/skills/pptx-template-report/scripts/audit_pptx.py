#!/usr/bin/env python3
"""Audit a generated .pptx for OOXML validity, Content_Types, rels, bounds, overlaps, text fit, and forbidden terms."""

import argparse
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}
EMU = 914400.0


def est_lines(text, width_in, font_pt, bold=False):
    if not text:
        return 1
    char_w_in = (font_pt * (0.54 if bold else 0.50)) / 72.0
    max_chars = max(1, int(width_in / char_w_in))
    lines = 0
    for seg in text.split("\n"):
        words = seg.split(" ")
        cur, seg_lines = 0, 1
        for w in words:
            add = len(w) + (1 if cur > 0 else 0)
            if cur + add > max_chars:
                seg_lines += 1
                cur = len(w)
            else:
                cur += add
        lines += seg_lines
    return lines


def audit(pptx_path, forbid_terms):
    errors = []
    warnings = []

    with zipfile.ZipFile(pptx_path, "r") as z:
        names = set(z.namelist())

        # 1. XML parsing
        xml_count = 0
        for n in sorted(names):
            if n.endswith(".xml") or n.endswith(".rels"):
                try:
                    ET.fromstring(z.read(n))
                    xml_count += 1
                except ET.ParseError as e:
                    errors.append(f"XML parse error in {n}: {e}")

        # 2. Content_Types coverage
        ct = ET.fromstring(z.read("[Content_Types].xml"))
        exts = {el.attrib["Extension"].lower() for el in ct if el.tag.endswith("Default")}
        for n in sorted(names):
            if n.startswith("ppt/media/"):
                ext = os.path.splitext(n)[1].lstrip(".").lower()
                if ext not in exts:
                    errors.append(f"Media extension '.{ext}' ({n}) missing from [Content_Types].xml Default entries")

        # 3. Relationship target resolution
        for n in sorted(names):
            if not n.endswith(".rels"):
                continue
            root = ET.fromstring(z.read(n))
            base = os.path.dirname(os.path.dirname(n)) if "_rels" in n else ""
            for rel in root:
                if rel.attrib.get("TargetMode") == "External":
                    continue
                tgt = rel.attrib["Target"]
                full = tgt.lstrip("/") if tgt.startswith("/") else os.path.normpath(os.path.join(base, tgt))
                if full not in names:
                    errors.append(f"Broken relationship in {n}: {tgt} -> {full}")

        # 4. Per-slide geometry, overlap, text-fit, and forbidden terms
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        sld_sz = pres.find("p:sldSz", NS)
        slide_w = int(sld_sz.attrib["cx"]) / EMU if sld_sz is not None else 13.333
        slide_h = int(sld_sz.attrib["cy"]) / EMU if sld_sz is not None else 7.50

        prels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        rmap = {r.attrib["Id"]: r.attrib["Target"] for r in prels}
        sld_ids = pres.findall(".//p:sldIdLst/p:sldId", NS)

        for idx, sid in enumerate(sld_ids, 1):
            rid = sid.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target = "ppt/" + rmap[rid].lstrip("/")
            raw = z.read(target).decode("utf-8")
            for term in forbid_terms:
                if term in raw:
                    errors.append(f"Slide {idx}: forbidden term found: {term!r}")

            root = ET.fromstring(raw)
            boxes = []
            for sp in root.findall(".//p:spTree/*", NS):
                tag = sp.tag.split("}")[-1]
                if tag == "cxnSp":
                    continue
                nv = sp.find(".//p:cNvPr", NS)
                name = nv.attrib.get("name", tag) if nv is not None else tag
                xfrm = sp.find("./p:spPr/a:xfrm", NS) or sp.find("./p:xfrm", NS)
                if xfrm is None:
                    continue
                off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
                if off is None or ext is None:
                    continue
                x, y = int(off.attrib["x"]) / EMU, int(off.attrib["y"]) / EMU
                w, h = int(ext.attrib["cx"]) / EMU, int(ext.attrib["cy"]) / EMU
                if x < -0.01 or y < -0.01 or x + w > slide_w + 0.02 or y + h > slide_h + 0.02:
                    errors.append(f"Slide {idx}: OUT OF BOUNDS {name} ({x:.2f},{y:.2f},{w:.2f}x{h:.2f})")

                if tag == "sp":
                    tx = sp.find("p:txBody", NS)
                    if tx is not None:
                        tot_h = 0.0
                        for p in tx.findall("a:p", NS):
                            txt = "".join(t.text or "" for t in p.findall(".//a:t", NS))
                            brs = len(p.findall(".//a:br", NS))
                            r0 = p.find(".//a:r/a:rPr", NS)
                            sz = int(r0.attrib["sz"]) / 100 if (r0 is not None and "sz" in r0.attrib) else 20
                            b = r0.attrib.get("b") == "1" if r0 is not None else False
                            sa = p.find("./a:pPr/a:spcAft/a:spcPts", NS)
                            spc_aft = int(sa.attrib["val"]) / 100 if sa is not None else 0
                            lines = est_lines(txt, max(0.5, w - 0.08), sz, b) + brs
                            tot_h += (lines * sz * 1.18 + spc_aft) / 72.0
                        if tot_h > h + 0.15:
                            warnings.append(
                                f"Slide {idx}: POSSIBLE TEXT OVERFLOW {name} est_h={tot_h:.2f}in > box_h={h:.2f}in"
                            )
                boxes.append((name, x, y, x + w, y + h))

            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    n1, x1a, y1a, x1b, y1b = boxes[i]
                    n2, x2a, y2a, x2b, y2b = boxes[j]
                    if x1a < x2b - 0.03 and x2a < x1b - 0.03 and y1a < y2b - 0.03 and y2a < y1b - 0.03:
                        errors.append(f"Slide {idx}: OVERLAP {n1} & {n2}")

    print(f"Audited {os.path.basename(pptx_path)}: {len(sld_ids)} slides, {xml_count} XML/rels files, {os.path.getsize(pptx_path):,} bytes")
    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for w in warnings:
            print("  -", w)
    if errors:
        print(f"ERRORS ({len(errors)}):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("PASS: Zero structural, overlap, bounds, or content-type errors.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx", help="Path to .pptx file")
    ap.add_argument("--forbid", action="append", default=[], help="Forbidden/stale substring to fail on")
    args = ap.parse_args()
    audit(args.pptx, args.forbid)

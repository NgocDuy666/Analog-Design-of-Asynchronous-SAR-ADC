#!/usr/bin/env python3
"""Zero-dependency lossless PDF embedded image extractor and page mapper."""

import os
import re
import struct
import sys
import zlib


def write_png(path, width, height, color_type, bit_depth, raw_rows):
    def chunk(ctype, cdata):
        c = ctype + cdata
        return struct.pack(">I", len(cdata)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, 0)
    idat = zlib.compress(raw_rows, 6)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", idat))
        f.write(chunk(b"IEND", b""))


def extract_pdf_images(pdf_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    data = open(pdf_path, "rb").read()
    obj_pat = re.compile(rb"(\d+)\s+(\d+)\s+obj\b(.*?)endobj", re.S)
    objs = {int(m.group(1)): m.group(3) for m in obj_pat.finditer(data)}

    # Identify SMask targets so we don't duplicate standalone alpha masks unless needed
    smask_ids = set()
    for body in objs.values():
        if b"/Subtype /Image" in body or b"/Subtype/Image" in body:
            m = re.search(rb"/SMask\s+(\d+)\s+0\s+R", body)
            if m:
                smask_ids.add(int(m.group(1)))

    extracted = {}
    for obj_id, body in sorted(objs.items()):
        if b"/Subtype /Image" not in body and b"/Subtype/Image" not in body:
            continue
        if obj_id in smask_ids:
            continue
        sm = re.search(rb"stream\r?\n(.*?)\r?\nendstream", body, re.S)
        if not sm:
            continue
        header = body[: sm.start()]
        stream = sm.group(1)
        w_m = re.search(rb"/Width\s+(\d+)", header)
        h_m = re.search(rb"/Height\s+(\d+)", header)
        bpc_m = re.search(rb"/BitsPerComponent\s+(\d+)", header)
        flt_m = re.search(rb"/Filter\s+(\[.*?\]|/[^\s/\[\]]+)", header, re.S)
        smask_m = re.search(rb"/SMask\s+(\d+)\s+0\s+R", header)
        w = int(w_m.group(1)) if w_m else 0
        h = int(h_m.group(1)) if h_m else 0
        bpc = int(bpc_m.group(1)) if bpc_m else 8
        flt = flt_m.group(1).decode("latin1") if flt_m else ""
        smask = int(smask_m.group(1)) if smask_m else None

        if "DCTDecode" in flt:
            fname = f"img_{obj_id:03d}_{w}x{h}.jpeg"
            out = os.path.join(out_dir, fname)
            with open(out, "wb") as f:
                f.write(stream)
            extracted[obj_id] = fname
        elif "FlateDecode" in flt and bpc == 8 and w > 0 and h > 0:
            try:
                raw = zlib.decompress(stream)
            except Exception as e:
                print(f"Obj {obj_id}: decompress failed ({e})")
                continue
            bpp = len(raw) // (w * h)
            if bpp not in (1, 3):
                print(f"Obj {obj_id}: skipped unsupported bpp={bpp} ({w}x{h})")
                continue
            alpha = None
            if smask and smask in objs:
                ssm = re.search(rb"stream\r?\n(.*?)\r?\nendstream", objs[smask], re.S)
                if ssm:
                    try:
                        a = zlib.decompress(ssm.group(1))
                        if len(a) == w * h:
                            alpha = a
                    except Exception:
                        pass
            fname = f"img_{obj_id:03d}_{w}x{h}.png"
            out = os.path.join(out_dir, fname)
            if bpp == 3 and alpha is not None:
                rows = bytearray()
                for y in range(h):
                    rows.append(0)
                    b3, b1 = y * w * 3, y * w
                    for x in range(w):
                        rows.extend(raw[b3 + x * 3 : b3 + x * 3 + 3])
                        rows.append(alpha[b1 + x])
                write_png(out, w, h, 6, 8, bytes(rows))
            elif bpp == 3:
                rows = bytearray()
                stride = w * 3
                for y in range(h):
                    rows.append(0)
                    rows.extend(raw[y * stride : (y + 1) * stride])
                write_png(out, w, h, 2, 8, bytes(rows))
            else:
                rows = bytearray()
                for y in range(h):
                    rows.append(0)
                    rows.extend(raw[y * w : (y + 1) * w])
                write_png(out, w, h, 0, 8, bytes(rows))
            extracted[obj_id] = fname

    print(f"Extracted {len(extracted)} images to {out_dir}")
    pages = [
        oid
        for oid, body in sorted(objs.items())
        if re.search(rb"/Type\s*/Page\b(?!s)", body)
    ]
    print("\nPage -> Image mapping:")
    for pi, poid in enumerate(pages, 1):
        body = objs[poid]
        refs = [int(x) for x in re.findall(rb"/\w+\s+(\d+)\s+0\s+R", body)]
        res_m = re.search(rb"/Resources\s+(\d+)\s+0\s+R", body)
        if res_m:
            rbody = objs.get(int(res_m.group(1)), b"")
            refs += [int(x) for x in re.findall(rb"/\w+\s+(\d+)\s+0\s+R", rbody)]
        seen, imgs = set(), []
        for oid in refs:
            if oid in extracted and oid not in seen:
                seen.add(oid)
                imgs.append(extracted[oid])
        if imgs:
            print(f"  Page {pi:2d}: {', '.join(imgs)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 extract_pdf_images.py <file.pdf> <out_dir>")
        sys.exit(1)
    extract_pdf_images(sys.argv[1], sys.argv[2])

---
name: pptx-template-report
description: >-
  Generate polished PowerPoint (.pptx) technical and academic report decks by
  cloning a reference .pptx template's exact theme, fonts, font sizes, colors,
  and table styles using zero-dependency Python OOXML manipulation, with lossless
  PDF figure extraction and automated layout/visual verification. Use when the
  user asks to build or update a .pptx presentation matching an existing template
  or summarizing PDF notes, schematics, waveforms, and specs.
---

# Template-Faithful PPTX Report Builder

Build `.pptx` decks that match a user's reference `.pptx` template down to the
font family, point sizes, colors, table fills/borders, logos, and slide patterns —
using only Python's standard library (`zipfile`, `xml.etree.ElementTree`, `zlib`,
`struct`) so it works even when `python-pptx`, `Pillow`, `PyMuPDF`, or LibreOffice
are not installed.

If the user does not provide a reference `.pptx` file and requests the standard
academic report style, refer to [references/dut_report_style.md](./references/dut_report_style.md).

## Workflow

### Step 1 — Inspect Reference Template & Source Material
1. Run [inspect_pptx.py](./scripts/inspect_pptx.py) on the reference template `.pptx`
   (and any secondary `.pptx` source) to extract:
   ```bash
   python3 <skill_dir>/scripts/inspect_pptx.py /abs/path/template.pptx
   ```
   Capture:
   - Slide dimensions (`cx × cy` EMU), Blank layout target (e.g. `slideLayout7.xml`),
     and theme colors/fonts.
   - Exact typography hierarchy per slide role (Cover title/subtitle/metadata,
     `AGENDA` header & active/muted items, Content title, Intro/Conclusion big bullets,
     2-column sub-headers, body bullets, table header/body sizes, Thank You slide).
   - Table cell XML (`tableStyleId`, header fill `schemeClr`/`srgbClr`, alternating
     row tints, border width/color, margins) and corner logos in `ppt/media/`.
2. Read all source PDFs/notes thoroughly.
   - **Conflict Check:** If multiple source files contain different specification tables
     (e.g., an older draft deck vs. current lab notes), **stop and confirm with the user
     which spec table is authoritative** before generating the full deck.
   - Verify all derived metrics (e.g., ENOB, Walden FoM, unit conversions) in Python.

### Step 2 — Extract Lossless Figures from Source PDFs
1. Run [extract_pdf_images.py](./scripts/extract_pdf_images.py) on source PDFs to
   extract original `/Subtype /Image` XObjects (handling `DCTDecode`, `FlateDecode`,
   and `/SMask` alpha channels) and print their exact page mapping and pixel sizes:
   ```bash
   python3 <skill_dir>/scripts/extract_pdf_images.py /abs/path/notes.pdf /abs/path/out_dir
   ```
2. Spot-check key extracted PNGs via `read_file` to verify colors and clarity.
3. Extract any needed logos/diagrams from reference `.pptx` archives (`ppt/media/`).

### Step 3 — Build the `.pptx` by Cloning the Reference OOXML Package
Write a Python build script (in scratch space) that clones the reference `.pptx` ZIP
(preserving `slideMaster`, `slideLayout`, `theme`, `tableStyles`, `presProps`,
`viewProps`) while replacing only `ppt/slides/*`, `ppt/media/*`,
`ppt/presentation.xml`, `ppt/_rels/presentation.xml.rels`, and `[Content_Types].xml`:

- **Aspect Ratio Preservation:** Read image pixel dimensions directly from PNG/JPEG
  headers (`struct.unpack`) and fit every figure into its target bounding box
  without stretching (`noChangeAspect="1"`).
- **Content Types Safety:** Inspect `[Content_Types].xml` `<Default>` extensions first
  (e.g., normalize `.jpg` → `.jpeg` in `ppt/media/` if only `jpeg` is declared) so
  PowerPoint opens the deck with zero repair dialogs.
- **Bullet Spacing:** Prefer explicit `"•  "` in runs (or set `marL`/`indent` on
  `<a:pPr>`) — never use bare `<a:buChar char="•"/>` without indent, which collapses
  the gap between bullet and text.
- **Template Patterns to Preserve:**
  - Progressive `AGENDA` section-divider slides (active section Bold accent color;
    inactive sections muted gray).
  - Exact title font size & alignment, 2-column vertical divider line (`p:cxnSp`),
    and exact table header fill + `1pt` grid borders.

### Step 4 — Automated Audit & Visual Inspection
1. Run [audit_pptx.py](./scripts/audit_pptx.py) on the generated `.pptx`:
   ```bash
   python3 <skill_dir>/scripts/audit_pptx.py /abs/path/output.pptx [--forbid TERM ...]
   ```
   Verify:
   - All `.xml` and `.rels` files parse cleanly.
   - Every relationship target exists in the ZIP and every media extension is declared
     in `[Content_Types].xml`.
   - Zero out-of-bounds shapes, zero pairwise bounding-box overlaps, no estimated
     text overflows, and zero forbidden/stale spec terms.
2. **Visual Verification (macOS with Microsoft PowerPoint installed):**
   Export a temporary PDF preview inside the workspace (to avoid macOS sandbox write
   errors) using an HFS path:
   ```applescript
   set inFile to POSIX file "/abs/path/output.pptx"
   set outFile to (POSIX file "/abs/path/_preview_tmp.pdf") as text
   tell application "Microsoft PowerPoint"
       open inFile
       delay 2
       save active presentation in outFile as save as PDF
       close active presentation saving no
   end tell
   ```
   Inspect rendered slides via `read_file`, fix any spacing/wrapping/clipping issues,
   re-run [audit_pptx.py](./scripts/audit_pptx.py), and delete `_preview_tmp.pdf`.

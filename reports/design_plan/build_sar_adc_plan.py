from pathlib import Path
import re

import pymupdf
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "SAR_ADC_Design_Plan_100nm_CMOS.pptx"
FIGURE = ROOT / "sar_adc_mit_fig_3_1.png"

SLIDE_W = 10.0
SLIDE_H = 7.5

FONT_DISPLAY = "Aptos Display"
FONT_BODY = "Aptos"

WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x20, 0x24, 0x2A)
MUTED = RGBColor(0x65, 0x6B, 0x73)
LIGHT_MUTED = RGBColor(0x8A, 0x90, 0x97)
RED = RGBColor(0xC9, 0x4C, 0x4C)
RED_DARK = RGBColor(0xA7, 0x38, 0x3D)
RED_PALE = RGBColor(0xF7, 0xE8, 0xE6)
SLATE = RGBColor(0x55, 0x6C, 0x78)
SLATE_PALE = RGBColor(0xE9, 0xEE, 0xF0)
WARM_PALE = RGBColor(0xF4, 0xF2, 0xEE)
GRID = RGBColor(0xDC, 0xD9, 0xD4)
GRID_LIGHT = RGBColor(0xEF, 0xED, 0xE9)


def inch(value):
    return Inches(value)


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size=12,
    color=INK,
    bold=False,
    font=FONT_BODY,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin=0.0,
    uppercase=False,
    line_spacing=1.0,
):
    box = slide.shapes.add_textbox(inch(x), inch(y), inch(w), inch(h))
    frame = box.text_frame
    frame.clear()
    frame.margin_left = inch(margin)
    frame.margin_right = inch(margin)
    frame.margin_top = inch(margin)
    frame.margin_bottom = inch(margin)
    frame.vertical_anchor = valign
    frame.word_wrap = True
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.line_spacing = line_spacing
    run = paragraph.add_run()
    run.text = text.upper() if uppercase else text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_rich_text(slide, runs, x, y, w, h, size=10, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(inch(x), inch(y), inch(w), inch(h))
    frame = box.text_frame
    frame.clear()
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    frame.word_wrap = True
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.line_spacing = 1.0
    for spec in runs:
        run = paragraph.add_run()
        run.text = spec[0]
        run.font.name = spec[4] if len(spec) > 4 else FONT_BODY
        run.font.size = Pt(spec[3] if len(spec) > 3 else size)
        run.font.bold = spec[1]
        run.font.color.rgb = spec[2]
    return box


def add_shape(slide, shape_type, x, y, w, h, fill, line=None, line_width=1.0):
    shape = slide.shapes.add_shape(shape_type, inch(x), inch(y), inch(w), inch(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    return shape


def add_rule(slide, x, y, w, h=0.035, color=RED):
    return add_shape(slide, MSO_SHAPE.RECTANGLE, x, y, w, h, color)


def add_header(slide, title, section, number, subtitle=None):
    add_text(
        slide,
        f"SAR ADC PROJECT PLAN  /  {section}",
        0.56,
        0.20,
        7.7,
        0.24,
        size=9,
        color=RED,
        bold=True,
        uppercase=True,
    )
    add_text(
        slide,
        title,
        0.56,
        0.49,
        8.55,
        0.54,
        size=25,
        color=INK,
        bold=True,
        font=FONT_DISPLAY,
    )
    add_text(
        slide,
        f"0{number}",
        9.05,
        0.54,
        0.4,
        0.30,
        size=10,
        color=LIGHT_MUTED,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )
    add_rule(slide, 0.56, 1.09, 0.82)
    if subtitle:
        add_text(slide, subtitle, 1.55, 1.015, 7.0, 0.28, size=10.5, color=MUTED)


def add_footer(slide, number, text="100 nm CMOS  |  September 2026 - June 2027"):
    add_rule(slide, 0.56, 6.97, 8.88, h=0.012, color=GRID)
    add_text(slide, text, 0.56, 7.07, 7.5, 0.19, size=8.2, color=LIGHT_MUTED)
    add_text(
        slide,
        str(number),
        9.03,
        7.07,
        0.4,
        0.19,
        size=8.2,
        color=LIGHT_MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_badge(slide, label, x, y, diameter=0.33, fill=RED, color=WHITE, size=9):
    add_shape(slide, MSO_SHAPE.OVAL, x, y, diameter, diameter, fill)
    add_text(
        slide,
        label,
        x,
        y + 0.005,
        diameter,
        diameter - 0.01,
        size=size,
        color=color,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def add_chip(slide, text, x, y, w):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 0.34, WHITE, line=GRID, line_width=0.8)
    add_text(
        slide,
        text,
        x + 0.08,
        y + 0.01,
        w - 0.16,
        0.27,
        size=9.1,
        color=SLATE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def extract_mit_figure():
    source = pymupdf.open(ROOT / "SAR-MIT.pdf")
    page = source[41]
    # Keep the complete diagram while excluding its caption and surrounding body text.
    clip = pymupdf.Rect(72, 48, 540, 280)
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=clip, alpha=False)
    pixmap.save(FIGURE)
    source.close()


def make_title_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background.fill
    background.solid()
    background.fore_color.rgb = WHITE

    add_rule(slide, 0.66, 0.68, 1.15, h=0.055)
    add_text(
        slide,
        "PROJECT PLAN  /  SEPTEMBER 2026 - JUNE 2027",
        0.66,
        0.85,
        7.8,
        0.28,
        size=9.5,
        color=RED,
        bold=True,
        uppercase=True,
    )

    add_text(
        slide,
        "SAR ADC DESIGN",
        0.66,
        1.56,
        8.7,
        0.70,
        size=34,
        color=INK,
        bold=True,
        font=FONT_DISPLAY,
    )
    add_text(
        slide,
        "for Biomedical Signal Processing",
        0.66,
        2.28,
        8.7,
        0.55,
        size=24,
        color=INK,
        bold=True,
        font=FONT_DISPLAY,
    )
    add_text(
        slide,
        "100 nm CMOS",
        0.67,
        3.14,
        3.0,
        0.40,
        size=15,
        color=SLATE,
        bold=True,
    )

    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.66, 4.24, 8.72, 1.52, WARM_PALE)
    add_rule(slide, 0.66, 4.24, 0.11, h=1.52)
    add_text(
        slide,
        "WORKING ADC PROTOTYPE",
        1.02,
        4.52,
        4.6,
        0.28,
        size=10,
        color=RED,
        bold=True,
        uppercase=True,
    )
    add_text(
        slide,
        "Complete ADC layout with DRC/LVS, parasitic extraction, and verified post-layout simulation.",
        1.02,
        4.89,
        7.85,
        0.55,
        size=16.5,
        color=INK,
        bold=True,
    )

    # A quiet bit-trial motif reinforces the SAR topic without adding a logo.
    motif_x = 7.82
    motif_y = 1.33
    for index, width in enumerate((1.10, 0.82, 0.60, 0.42)):
        add_rule(slide, motif_x + (1.10 - width), motif_y + index * 0.20, width, h=0.035, color=RED)

    add_rule(slide, 0.66, 6.85, 8.72, h=0.012, color=GRID)
    add_text(slide, "Design  |  Layout  |  Post-layout verification", 0.66, 6.98, 6.0, 0.20, size=8.6, color=LIGHT_MUTED)
    add_text(slide, "01", 8.98, 6.98, 0.4, 0.20, size=8.6, color=LIGHT_MUTED, align=PP_ALIGN.RIGHT)


def add_scope_row(slide, number, title, body, y, fill):
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 3.55, y, 5.89, 0.91, fill)
    add_badge(slide, number, 3.78, y + 0.28, diameter=0.34, fill=RED if number != "02" else SLATE)
    add_text(slide, title, 4.28, y + 0.14, 4.80, 0.25, size=12, color=INK, bold=True)
    add_text(slide, body, 4.28, y + 0.43, 4.82, 0.34, size=9.5, color=MUTED)


def make_scope_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_header(slide, "Project Objectives & Design Scope", "Scope", 2)

    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.56, 1.43, 2.72, 4.92, RED_PALE)
    add_text(slide, "PROJECT GOAL", 0.86, 1.75, 2.08, 0.28, size=10, color=RED, bold=True, uppercase=True)
    add_text(
        slide,
        "Implement a low-power SAR ADC for biomedical signal acquisition in 100 nm CMOS.",
        0.86,
        2.16,
        2.05,
        1.48,
        size=17.5,
        color=INK,
        bold=True,
        font=FONT_DISPLAY,
    )
    add_rule(slide, 0.86, 3.72, 0.62, h=0.035)
    add_text(slide, "EXIT CRITERION", 0.86, 4.04, 2.05, 0.28, size=9.4, color=RED_DARK, bold=True, uppercase=True)
    add_text(
        slide,
        "DRC/LVS-clean integrated layout; extracted simulations demonstrate conversion and report the final performance metrics.",
        0.86,
        4.43,
        2.05,
        1.16,
        size=11.2,
        color=INK,
        bold=True,
    )

    add_text(slide, "DESIGN SCOPE", 3.55, 1.39, 2.0, 0.25, size=9.5, color=SLATE, bold=True, uppercase=True)
    add_scope_row(
        slide,
        "01",
        "Architecture & modeling",
        "Survey ADC options, select SAR, then create the block-level reference model.",
        1.72,
        WARM_PALE,
    )
    add_scope_row(
        slide,
        "02",
        "Complete circuit implementation",
        "Design the sampling network, capacitive DAC, comparator, SAR logic, and integrated layout.",
        2.74,
        SLATE_PALE,
    )
    add_scope_row(
        slide,
        "03",
        "Verification closure",
        "Run pre-layout checks, DRC/LVS, parasitic extraction, and post-layout static/dynamic simulations.",
        3.76,
        WARM_PALE,
    )

    add_text(slide, "SPECIFICATION SET", 3.55, 4.88, 2.1, 0.24, size=9.5, color=SLATE, bold=True, uppercase=True)
    chips = [
        ("Resolution", 3.55, 5.23, 1.14),
        ("Sampling rate", 4.80, 5.23, 1.34),
        ("Input range", 6.25, 5.23, 1.23),
        ("VDD", 7.59, 5.23, 0.72),
        ("Power", 8.42, 5.23, 1.02),
        ("ENOB / SNDR", 3.55, 5.70, 1.45),
        ("INL / DNL", 5.11, 5.70, 1.23),
        ("PVT / Monte Carlo", 6.45, 5.70, 1.78),
        ("Test conditions", 8.34, 5.70, 1.10),
    ]
    for label, x, y, w in chips:
        add_chip(slide, label, x, y, w)

    add_footer(slide, 2)


def add_arch_item(slide, number, title, body, y):
    add_badge(slide, number, 6.86, y + 0.03, diameter=0.34, fill=RED if number in ("01", "03") else SLATE)
    add_text(slide, title, 7.34, y, 2.03, 0.24, size=11.3, color=INK, bold=True)
    add_text(slide, body, 7.34, y + 0.29, 2.01, 0.51, size=9.2, color=MUTED)


def make_architecture_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_header(slide, "SAR ADC Structure", "Architecture", 3)

    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.56, 1.43, 6.02, 4.97, WARM_PALE)
    add_text(
        slide,
        "BASIC CHARGE-REDISTRIBUTION SAR ADC",
        0.83,
        1.69,
        5.46,
        0.27,
        size=9.4,
        color=SLATE,
        bold=True,
        uppercase=True,
    )
    slide.shapes.add_picture(str(FIGURE), inch(0.81), inch(2.06), width=inch(5.53))
    add_rule(slide, 0.83, 5.20, 0.63, h=0.035)
    add_text(
        slide,
        "The held input is resolved one bit per clock by comparing it with successive DAC trial voltages.",
        0.83,
        5.43,
        5.28,
        0.57,
        size=11.2,
        color=INK,
        bold=True,
    )

    add_arch_item(slide, "01", "Sample & Hold", "Acquires and holds VIN throughout one conversion.", 1.49)
    add_arch_item(slide, "02", "Capacitive DAC", "Creates each trial voltage by charge redistribution.", 2.52)
    add_arch_item(slide, "03", "Comparator", "Returns the one-bit decision for each trial.", 3.55)
    add_arch_item(slide, "04", "SAR Control Logic", "Runs the MSB-to-LSB binary search and stores the code.", 4.58)

    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 6.83, 5.63, 2.61, 0.77, RED_PALE)
    add_text(
        slide,
        "4-bit figure illustrates operation only; project resolution is set during specification closure.",
        7.02,
        5.78,
        2.22,
        0.46,
        size=8.8,
        color=RED_DARK,
        bold=True,
    )

    add_footer(slide, 3, text="Source: Marcus Yip, MIT, 2009, Fig. 3-1, p. 42")


def add_timeline_grid(slide, months, rows, colors):
    grid_x = 4.23
    grid_w = 5.21
    cell_w = grid_w / len(months)
    header_y = 1.68
    header_h = 0.43

    for index, month in enumerate(months):
        x = grid_x + index * cell_w
        fill = WARM_PALE if index % 2 == 0 else WHITE
        add_shape(slide, MSO_SHAPE.RECTANGLE, x, header_y, cell_w, 4.22, fill, line=GRID_LIGHT, line_width=0.6)
        add_text(
            slide,
            month,
            x,
            header_y + 0.03,
            cell_w,
            header_h - 0.04,
            size=9.4,
            color=INK,
            bold=True,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    row_ys = (2.24, 3.45, 4.66)
    for row_index, row in enumerate(rows):
        y = row_ys[row_index]
        add_badge(slide, f"0{row_index + 1}", 0.57, y + 0.08, diameter=0.32, fill=colors[row_index], size=8.3)
        add_text(slide, row[0], 1.04, y, 2.93, 0.25, size=11.3, color=INK, bold=True)
        add_text(slide, row[1], 1.04, y + 0.30, 2.98, 0.35, size=9.2, color=MUTED)
        add_rich_text(
            slide,
            [("Deliverable: ", True, colors[row_index], 8.8), (row[2], True, INK, 8.8)],
            1.04,
            y + 0.69,
            3.02,
            0.30,
        )

        start = row[3]
        end = row[4]
        bar_x = grid_x + start * cell_w + 0.07
        bar_w = (end - start) * cell_w - 0.14
        bar_y = y + 0.24
        add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, bar_x, bar_y, bar_w, 0.39, colors[row_index])
        add_text(
            slide,
            row[5],
            bar_x + 0.08,
            bar_y + 0.02,
            bar_w - 0.16,
            0.31,
            size=9.1,
            color=WHITE,
            bold=True,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    return row_ys


def make_timeline_slide(prs, year, subtitle, months, rows, exit_title, exit_text, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_header(slide, f"Timeline: {year}", "Schedule", number, subtitle=subtitle)

    add_text(slide, "WORKSTREAM & OUTPUT", 0.57, 1.69, 2.6, 0.24, size=8.8, color=SLATE, bold=True, uppercase=True)
    colors = (RED, SLATE, RED_DARK)
    add_timeline_grid(slide, months, rows, colors)

    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 0.57, 6.08, 8.87, 0.61, RED_PALE)
    add_text(slide, exit_title, 0.83, 6.24, 1.55, 0.25, size=9.2, color=RED_DARK, bold=True, uppercase=True)
    add_text(slide, exit_text, 2.27, 6.18, 6.86, 0.35, size=10.2, color=INK, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_footer(slide, number)


def make_2026_slide(prs):
    rows = [
        (
            "Topology survey & selection",
            "Compare ADC options for low-power biomedical signals.",
            "SAR architecture selected",
            0,
            2,
            "SEP - OCT",
        ),
        (
            "Finalize specifications",
            "Close electrical targets, corners, and test conditions.",
            "Specification baseline",
            1,
            3,
            "OCT - NOV",
        ),
        (
            "Build block-level model",
            "Model the CDAC, comparator, and SAR conversion loop.",
            "Reference model + waveforms",
            2,
            4,
            "NOV - DEC",
        ),
    ]
    make_timeline_slide(
        prs,
        2026,
        "Architecture, requirements, and behavioral proof",
        ("SEP", "OCT", "NOV", "DEC"),
        rows,
        "2026 EXIT",
        "Selected architecture, baselined specifications, and a convergent model ready for circuit design.",
        4,
    )


def make_2027_slide(prs):
    rows = [
        (
            "Sub-block & circuit design",
            "Implement transistor-level blocks and create block layouts.",
            "Verified blocks + layout cells",
            0,
            3,
            "JAN - MAR",
        ),
        (
            "Top-level integration",
            "Complete layout, DRC/LVS, extraction, and verification.",
            "DRC/LVS-clean ADC + PEX results",
            3,
            5,
            "APR - MAY",
        ),
        (
            "Thesis & defense",
            "Document method, results, limitations, and conclusions.",
            "Submitted thesis + defense",
            4,
            6,
            "MAY - JUN",
        ),
    ]
    make_timeline_slide(
        prs,
        2027,
        "Circuit implementation, layout closure, and final reporting",
        ("JAN", "FEB", "MAR", "APR", "MAY", "JUN"),
        rows,
        "FINAL HANDOFF",
        "Complete integrated SAR ADC layout with extracted post-layout simulations and documented results.",
        5,
    )


def build_deck():
    extract_mit_figure()
    prs = Presentation()
    prs.slide_width = inch(SLIDE_W)
    prs.slide_height = inch(SLIDE_H)
    prs.core_properties.title = "SAR ADC Design for Biomedical Signal Processing in 100 nm CMOS"
    prs.core_properties.subject = "Project plan: September 2026 - June 2027"
    prs.core_properties.author = "ADC Design Project"
    prs.core_properties.keywords = "SAR ADC, biomedical, CMOS, layout, post-layout simulation"

    make_title_slide(prs)
    make_scope_slide(prs)
    make_architecture_slide(prs)
    make_2026_slide(prs)
    make_2027_slide(prs)

    prs.save(OUTPUT)
    verify_deck()
    print(f"Created and verified {OUTPUT.name} with {len(prs.slides)} slides.")


def verify_deck():
    deck = Presentation(OUTPUT)
    assert len(deck.slides) == 5
    assert deck.slide_width == inch(SLIDE_W)
    assert deck.slide_height == inch(SLIDE_H)

    text_by_slide = []
    for slide in deck.slides:
        text_by_slide.append(
            "\n".join(
                shape.text
                for shape in slide.shapes
                if hasattr(shape, "text") and shape.text.strip()
            )
        )
    full_text = "\n".join(text_by_slide)

    required = (
        "SAR ADC DESIGN",
        "Project Objectives & Design Scope",
        "SAR ADC Structure",
        "Timeline: 2026",
        "Timeline: 2027",
        "DRC/LVS",
        "post-layout",
        "Marcus Yip, MIT, 2009, Fig. 3-1, p. 42",
    )
    for phrase in required:
        assert phrase in full_text, f"Missing required phrase: {phrase}"

    assert "confidential" not in full_text.lower()
    assert "latsemi.com" not in full_text.lower()
    assert re.search(r"\bLAT\b", full_text, flags=re.IGNORECASE) is None


if __name__ == "__main__":
    build_deck()

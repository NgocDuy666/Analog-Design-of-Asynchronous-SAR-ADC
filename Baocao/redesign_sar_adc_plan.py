from collections import Counter
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "SAR_ADC_Design_Plan_100nm_CMOS.pptx"
OUTPUT = ROOT / "SAR_ADC_Design_Plan_100nm_CMOS_Redesigned.pptx"
TEMP_ROOT = Path.home() / "AppData" / "Local" / "Temp" / "opencode"

FONT = "Arial"
FONT_NARROW = "Arial Narrow"

PAPER = RGBColor(0xFB, 0xFA, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x1D, 0x1D, 0x1F)
GRAY = RGBColor(0x65, 0x65, 0x65)
LIGHT_GRAY = RGBColor(0xA0, 0x9D, 0x98)
RULE = RGBColor(0xD6, 0xD2, 0xCC)
RULE_LIGHT = RGBColor(0xE9, 0xE6, 0xE1)
RED = RGBColor(0xB9, 0x3C, 0x3F)
RED_DARK = RGBColor(0x8F, 0x2D, 0x31)
SLATE = RGBColor(0x4F, 0x62, 0x6B)


def inch(value):
    return Inches(value)


def source_texts(deck):
    return [
        [
            shape.text
            for shape in slide.shapes
            if hasattr(shape, "text") and shape.text.strip()
        ]
        for slide in deck.slides
    ]


def assert_source_structure(texts):
    expected_counts = (7, 17, 17, 28, 29)
    actual_counts = tuple(len(slide) for slide in texts)
    assert actual_counts == expected_counts, (
        f"The edited source changed unexpectedly. Expected text counts {expected_counts}, "
        f"found {actual_counts}."
    )
    anchors = (
        "SAR ADC DESIGN",
        "Project Objectives & Design Scope",
        "SAR ADC Structure",
        "Timeline: 2026",
        "Timeline: 2027",
    )
    for index, anchor in enumerate(anchors):
        assert anchor in texts[index], f"Missing source anchor on slide {index + 1}: {anchor}"


def extract_source_picture(deck):
    assert TEMP_ROOT.exists(), f"Approved temporary directory is missing: {TEMP_ROOT}"
    pictures = [
        shape
        for shape in deck.slides[2].shapes
        if shape.shape_type == MSO_SHAPE_TYPE.PICTURE
    ]
    assert len(pictures) == 1, f"Expected one source picture on slide 3, found {len(pictures)}"
    picture = pictures[0]
    path = TEMP_ROOT / f"sar_adc_redesign_source_figure.{picture.image.ext}"
    path.write_bytes(picture.image.blob)
    return path


def add_rect(slide, x, y, w, h, fill, line=None, line_width=0.8):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        inch(x),
        inch(y),
        inch(w),
        inch(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    return shape


def add_line(slide, x, y, w, color=RULE, thickness=0.012):
    return add_rect(slide, x, y, w, thickness, color)


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size=11,
    color=BLACK,
    bold=False,
    font=FONT,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin=0,
    line_spacing=1.0,
):
    box = slide.shapes.add_textbox(inch(x), inch(y), inch(w), inch(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = inch(margin)
    frame.margin_right = inch(margin)
    frame.margin_top = inch(margin)
    frame.margin_bottom = inch(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.line_spacing = line_spacing
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_rich_text(slide, text, prefix, x, y, w, h, size=9.2):
    assert text.startswith(prefix)
    box = slide.shapes.add_textbox(inch(x), inch(y), inch(w), inch(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    paragraph = frame.paragraphs[0]
    paragraph.line_spacing = 1.0

    lead = paragraph.add_run()
    lead.text = prefix
    lead.font.name = FONT
    lead.font.size = Pt(size)
    lead.font.bold = True
    lead.font.color.rgb = RED

    remainder = paragraph.add_run()
    remainder.text = text[len(prefix):]
    remainder.font.name = FONT
    remainder.font.size = Pt(size)
    remainder.font.bold = True
    remainder.font.color.rgb = BLACK
    return box


def set_background(slide):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER


def add_header(slide, kicker, title, top_page):
    add_text(slide, kicker, 0.68, 0.22, 7.8, 0.22, size=8.5, color=RED, bold=True, font=FONT_NARROW)
    add_line(slide, 0.68, 0.58, 8.66, color=RULE, thickness=0.010)
    add_rect(slide, 0.68, 0.80, 0.055, 0.43, RED)
    add_text(slide, title, 0.86, 0.76, 7.95, 0.52, size=25, color=BLACK, bold=True)
    add_text(slide, top_page, 8.94, 0.78, 0.40, 0.24, size=9, color=LIGHT_GRAY, bold=True, align=PP_ALIGN.RIGHT)


def add_footer(slide, footer_text, bottom_page):
    add_line(slide, 0.68, 6.95, 8.66, color=RULE, thickness=0.010)
    if footer_text is not None:
        add_text(slide, footer_text, 0.68, 7.07, 7.6, 0.18, size=8, color=LIGHT_GRAY)
    add_text(slide, bottom_page, 8.94, 7.07, 0.40, 0.18, size=8, color=LIGHT_GRAY, align=PP_ALIGN.RIGHT)


def make_title_slide(prs, text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)

    add_rect(slide, 0.56, 0.66, 0.06, 5.55, RED)
    add_text(slide, text[0], 0.86, 0.72, 7.4, 0.25, size=9, color=RED, bold=True, font=FONT_NARROW)
    add_text(slide, text[1], 0.86, 1.56, 7.75, 0.68, size=34, color=BLACK, bold=True)
    add_text(slide, text[2], 0.86, 2.30, 7.70, 0.55, size=23, color=BLACK, bold=False)
    add_text(slide, text[3], 0.86, 3.22, 3.20, 0.36, size=14, color=SLATE, bold=True)

    add_line(slide, 0.86, 4.48, 0.66, color=RED, thickness=0.035)
    add_text(slide, text[6], 0.86, 4.76, 4.20, 1.02, size=14, color=BLACK, bold=False, line_spacing=1.15)

    # Flat, non-text geometry provides balance without turning into a decorative card.
    add_rect(slide, 7.77, 4.62, 1.45, 0.055, RED)
    add_rect(slide, 8.12, 4.94, 1.10, 0.025, RULE)
    add_rect(slide, 8.47, 5.25, 0.75, 0.025, RULE)
    add_rect(slide, 8.82, 5.56, 0.40, 0.025, RULE)

    add_line(slide, 0.86, 6.86, 8.36, color=RULE, thickness=0.010)
    add_text(slide, text[4], 0.86, 6.98, 6.3, 0.19, size=8, color=LIGHT_GRAY)
    add_text(slide, text[5], 8.82, 6.98, 0.40, 0.19, size=8, color=LIGHT_GRAY, align=PP_ALIGN.RIGHT)


def make_scope_slide(prs, text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, text[0], text[1], text[2])

    add_rect(slide, 0.69, 1.63, 0.045, 4.70, RED)
    add_text(slide, text[3], 0.91, 1.67, 2.35, 0.25, size=9, color=RED, bold=True, font=FONT_NARROW)
    add_text(slide, text[4], 0.91, 2.08, 2.45, 2.55, size=19, color=BLACK, bold=True, line_spacing=1.04)

    add_line(slide, 3.68, 1.63, 0.012, color=RULE, thickness=4.70)
    add_text(slide, text[5], 4.05, 1.64, 2.3, 0.24, size=9, color=SLATE, bold=True, font=FONT_NARROW)

    row_y = (2.03, 3.34, 4.65)
    indices = ((6, 7, 8), (9, 10, 11), (12, 13, 14))
    for y, (number_i, title_i, body_i) in zip(row_y, indices):
        add_text(slide, text[number_i], 4.05, y + 0.02, 0.34, 0.20, size=8.5, color=RED, bold=True)
        add_text(slide, text[title_i], 4.56, y, 4.60, 0.28, size=13.2, color=BLACK, bold=True)
        add_text(slide, text[body_i], 4.56, y + 0.38, 4.52, 0.46, size=10.1, color=GRAY, line_spacing=1.05)
        add_line(slide, 4.05, y + 1.02, 5.29, color=RULE_LIGHT, thickness=0.010)

    add_footer(slide, text[15], text[16])


def make_architecture_slide(prs, text, picture_path):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, text[0], text[1], text[2])

    add_rect(slide, 0.68, 1.66, 6.05, 3.35, WHITE, line=RULE, line_width=0.8)
    slide.shapes.add_picture(str(picture_path), inch(0.84), inch(1.83), width=inch(5.73))
    add_rect(slide, 0.68, 5.00, 1.05, 0.035, RED)

    row_y = (1.66, 2.65, 3.64, 4.63)
    indices = ((3, 4, 5), (6, 7, 8), (9, 10, 11), (12, 13, 14))
    for y, (number_i, title_i, body_i) in zip(row_y, indices):
        add_text(slide, text[number_i], 7.10, y, 0.34, 0.20, size=8.5, color=RED, bold=True)
        add_text(slide, text[title_i], 7.55, y - 0.02, 1.80, 0.25, size=12.1, color=BLACK, bold=True)
        add_text(slide, text[body_i], 7.55, y + 0.31, 1.76, 0.46, size=9.2, color=GRAY, line_spacing=1.0)
        if y != row_y[-1]:
            add_line(slide, 7.10, y + 0.82, 2.24, color=RULE_LIGHT, thickness=0.010)

    add_rect(slide, 7.10, 5.58, 0.045, 0.70, RED)
    add_text(slide, text[15], 7.32, 5.57, 1.98, 0.72, size=8.6, color=RED_DARK, bold=True, line_spacing=1.0)
    add_footer(slide, None, text[16])


def draw_timeline_grid(slide, month_texts, x, y, w, h):
    cell_w = w / len(month_texts)
    add_line(slide, x, y + 0.33, w, color=RULE, thickness=0.012)
    add_line(slide, x, y + h, w, color=RULE, thickness=0.012)
    for index, month in enumerate(month_texts):
        cell_x = x + index * cell_w
        if index > 0:
            add_rect(slide, cell_x, y + 0.33, 0.010, h - 0.33, RULE_LIGHT)
        add_text(slide, month, cell_x, y, cell_w, 0.24, size=8.5, color=BLACK, bold=True, align=PP_ALIGN.CENTER)
    return cell_w


def draw_timeline_row(
    slide,
    number,
    title,
    description,
    deliverable,
    bar_text,
    y,
    grid_x,
    cell_w,
    start,
    end,
    color,
):
    add_text(slide, number, 0.68, y + 0.02, 0.30, 0.20, size=8.3, color=RED, bold=True)
    add_text(slide, title, 1.08, y, 2.95, 0.26, size=12.2, color=BLACK, bold=True)
    add_text(slide, description, 1.08, y + 0.34, 2.95, 0.38, size=9.1, color=GRAY, line_spacing=1.0)
    if deliverable is not None:
        add_rich_text(slide, deliverable, "Deliverable: ", 1.08, y + 0.77, 3.02, 0.24, size=8.7)

    bar_x = grid_x + start * cell_w + 0.08
    bar_w = (end - start) * cell_w - 0.16
    bar_y = y + 0.39
    add_rect(slide, bar_x, bar_y, bar_w, 0.28, color)
    add_text(
        slide,
        bar_text,
        bar_x,
        bar_y + 0.01,
        bar_w,
        0.22,
        size=8.2,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def make_2026_slide(prs, text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, text[0], text[1], text[2])
    add_text(slide, text[3], 0.86, 1.34, 7.50, 0.25, size=10, color=GRAY)
    add_text(slide, text[4], 0.68, 1.75, 2.70, 0.22, size=8.5, color=SLATE, bold=True, font=FONT_NARROW)

    grid_x = 4.35
    cell_w = draw_timeline_grid(slide, text[5:9], grid_x, 1.73, 4.99, 4.13)
    rows = (
        (text[9], text[10], text[11], text[12], text[13], 0, 2, RED),
        (text[14], text[15], text[16], text[17], text[18], 1, 3, SLATE),
        (text[19], text[20], text[21], text[22], text[23], 2, 4, RED_DARK),
    )
    for y, row in zip((2.19, 3.43, 4.67), rows):
        draw_timeline_row(slide, *row[:5], y, grid_x, cell_w, *row[5:])

    add_line(slide, 0.68, 6.08, 8.66, color=RED, thickness=0.025)
    add_text(slide, text[24], 0.68, 6.27, 1.55, 0.22, size=8.7, color=RED_DARK, bold=True, font=FONT_NARROW)
    add_text(slide, text[25], 2.20, 6.20, 7.05, 0.37, size=9.7, color=BLACK, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_footer(slide, text[26], text[27])


def make_2027_slide(prs, text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, text[0], text[1], text[2])
    add_text(slide, text[3], 0.86, 1.34, 7.50, 0.25, size=10, color=GRAY)
    add_text(slide, text[4], 0.68, 1.75, 2.70, 0.22, size=8.5, color=SLATE, bold=True, font=FONT_NARROW)

    grid_x = 4.35
    cell_w = draw_timeline_grid(slide, text[5:11], grid_x, 1.73, 4.99, 4.13)
    draw_timeline_row(slide, text[11], text[12], text[13], text[14], text[15], 2.19, grid_x, cell_w, 0, 3, RED)
    draw_timeline_row(slide, text[16], text[17], text[18], None, text[19], 3.43, grid_x, cell_w, 3, 5, SLATE)
    draw_timeline_row(slide, text[20], text[21], text[22], text[23], text[24], 4.67, grid_x, cell_w, 4, 6, RED_DARK)

    add_line(slide, 0.68, 6.08, 8.66, color=RED, thickness=0.025)
    add_text(slide, text[25], 0.68, 6.27, 1.55, 0.22, size=8.7, color=RED_DARK, bold=True, font=FONT_NARROW)
    add_text(slide, text[26], 2.20, 6.20, 7.05, 0.37, size=9.7, color=BLACK, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_footer(slide, text[27], text[28])


def verify_content(source_text, redesigned):
    target_text = source_texts(redesigned)
    assert len(target_text) == len(source_text)
    for slide_number, (source_slide, target_slide) in enumerate(zip(source_text, target_text), 1):
        source_counter = Counter(source_slide)
        target_counter = Counter(target_slide)
        assert source_counter == target_counter, (
            f"Slide {slide_number} content mismatch. "
            f"Missing={list((source_counter - target_counter).elements())}; "
            f"Added={list((target_counter - source_counter).elements())}"
        )


def build():
    source = Presentation(SOURCE)
    text = source_texts(source)
    assert_source_structure(text)
    picture_path = extract_source_picture(source)

    prs = Presentation()
    prs.slide_width = source.slide_width
    prs.slide_height = source.slide_height
    prs.core_properties.title = source.core_properties.title
    prs.core_properties.subject = source.core_properties.subject
    prs.core_properties.author = source.core_properties.author
    prs.core_properties.keywords = source.core_properties.keywords

    make_title_slide(prs, text[0])
    make_scope_slide(prs, text[1])
    make_architecture_slide(prs, text[2], picture_path)
    make_2026_slide(prs, text[3])
    make_2027_slide(prs, text[4])

    verify_content(text, prs)
    prs.save(OUTPUT)

    reopened = Presentation(OUTPUT)
    verify_content(text, reopened)
    print(f"Created {OUTPUT.name}; all slide text matches the edited source exactly.")


if __name__ == "__main__":
    build()

import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const workspaceDir = "C:/Users/ADMIN/Downloads/ADC";
const buildDir = `${workspaceDir}/.codex-build/saradc-deck`;
const outputDir = `${workspaceDir}/output`;
const finalPath = `${outputDir}/Plan_NguyenNgocDuy_SARADC_EEG_specs.pptx`;
const logoPath = `${workspaceDir}/.codex-build/LAT-logo.png`;
const structurePath = `${workspaceDir}/sar_adc_mit_fig_3_1.png`;
const font = "Arial";
const C = {
  red: "#C43D42",
  darkRed: "#A92F35",
  ink: "#17171A",
  blueGray: "#566A73",
  gray: "#6B6B6B",
  lightGray: "#E2E2E2",
  pale: "#F7F7F6",
  white: "#FFFFFF",
};

await fs.mkdir(outputDir, { recursive: true });
const logoBytes = await fs.readFile(logoPath);
const structureBytes = await fs.readFile(structurePath);

const presentation = Presentation.create({ slideSize: { width: 960, height: 720 } });

function addText(slide, name, value, left, top, width, height, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    name,
    position: { left, top, width, height },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = value;
  shape.text.style = {
    typeface: font,
    fontSize: 20,
    color: C.ink,
    autoFit: "shrinkTextOnOverflow",
    ...style,
  };
  return shape;
}

function addLine(slide, name, left, top, width, color = C.lightGray, thickness = 1) {
  return slide.shapes.add({
    geometry: "line",
    name,
    position: { left, top, width, height: 0 },
    fill: "none",
    line: { style: "solid", fill: color, width: thickness },
  });
}

function addRect(slide, name, left, top, width, height, fill, line = "none", radius = 0) {
  return slide.shapes.add({
    geometry: radius ? "roundRect" : "rect",
    name,
    position: { left, top, width, height },
    fill,
    line: line === "none" ? { style: "solid", fill: "none", width: 0 } : { style: "solid", fill: line, width: 1 },
    ...(radius ? { borderRadius: radius } : {}),
  });
}

function addLogo(slide, left, top, width, height, alt = "LAT Semiconductor logo") {
  return slide.images.add({
    blob: logoBytes,
    contentType: "image/png",
    alt,
    fit: "contain",
    position: { left, top, width, height },
  });
}

function addStructure(slide, left, top, width, height) {
  return slide.images.add({
    blob: structureBytes,
    contentType: "image/png",
    alt: "SAR ADC sample and hold, capacitive DAC, comparator and SAR logic structure",
    fit: "contain",
    position: { left, top, width, height },
  });
}

function commonFrame(slide, kicker, title, number, footer = "100 nm CMOS  |  EEG acquisition") {
  slide.background.fill = C.white;
  addText(slide, `${number}-kicker`, kicker, 78, 25, 600, 26, { fontSize: 13, bold: true, color: C.red });
  addLine(slide, `${number}-top-rule`, 66, 58, 828, C.lightGray, 1);
  addRect(slide, `${number}-title-accent`, 66, 80, 6, 62, C.red);
  addText(slide, `${number}-title`, title, 82, 78, 790, 72, { fontSize: 38, bold: true, color: C.ink });
  addLine(slide, `${number}-footer-rule`, 66, 663, 828, C.lightGray, 1);
  addText(slide, `${number}-footer`, footer, 66, 677, 700, 23, { fontSize: 12, color: "#969696" });
  addText(slide, `${number}-page`, String(number).padStart(2, "0"), 890, 677, 36, 23, { fontSize: 12, color: "#969696", align: "right" });
  addLogo(slide, 870, 681, 28, 28);
}

// Slide 1: cover
{
  const slide = presentation.slides.add();
  slide.background.fill = C.white;
  addText(slide, "cover-kicker", "SAR ADC PROJECT  /  SPECIFICATION BASELINE", 82, 42, 650, 28, { fontSize: 14, bold: true, color: C.red });
  addLine(slide, "cover-rule", 82, 70, 300, C.lightGray, 1);
  addRect(slide, "cover-accent", 66, 64, 6, 535, C.red);
  addText(slide, "cover-title", "SAR ADC DESIGN", 82, 155, 650, 74, { fontSize: 48, bold: true, color: C.ink });
  addText(slide, "cover-subtitle", "for EEG signal acquisition", 82, 230, 650, 52, { fontSize: 29, color: C.ink });
  addText(slide, "cover-process", "100 nm CMOS  ·  12-bit SAR ADC", 82, 332, 520, 35, { fontSize: 22, bold: true, color: C.blueGray });
  addLine(slide, "cover-red-line", 82, 436, 132, C.red, 4);
  addText(slide, "cover-author", "Nguyễn Ngọc Duy\n106220251\n22KTMT2", 82, 472, 300, 100, { fontSize: 18, color: C.ink, breakLine: true });
  addLogo(slide, 742, 190, 150, 150);
  addLine(slide, "cover-footer-rule", 82, 663, 810, C.lightGray, 1);
  addText(slide, "cover-footer-left", "21 September 2026", 82, 677, 190, 23, { fontSize: 12, color: "#969696" });
  addText(slide, "cover-footer-center", "LAT Semiconductor Co., Ltd  |  Confidential", 338, 677, 360, 23, { fontSize: 12, color: C.ink, align: "center" });
  addText(slide, "cover-page", "01", 890, 677, 36, 23, { fontSize: 12, color: "#969696", align: "right" });
  slide.speakerNotes.textFrame.setText("Theme and logo adapted from Fundamental_LDO.pdf. No timeline slides included.");
}

// Slide 2: specs table
{
  const slide = presentation.slides.add();
  commonFrame(slide, "SAR ADC PROJECT  /  SPECIFICATIONS", "SAR ADC Key Specifications", 2);
  const values = [
    ["PARAMETER", "TARGET", "PARAMETER", "TARGET"],
    ["Process", "100 nm CMOS", "Resolution", "12-bit"],
    ["SNDR", "65.5 dB", "ENOB", "10.5 bit"],
    ["Sample rate", "800 kS/s", "Input tone", "550 Hz"],
    ["Power", "100 µW", "FOMW", "86.3 fJ/conv-step"],
    ["Architecture", "SAR", "EEG band", "0.1 Hz – 1 kHz"],
  ];
  const table = slide.tables.add({
    rows: values.length,
    columns: 4,
    left: 80,
    top: 170,
    width: 800,
    height: 382,
    columnWidths: [175, 225, 175, 225],
    values,
  });
  table.borders.assign({ style: "solid", fill: C.lightGray, width: 1 });
  for (let r = 0; r < values.length; r += 1) {
    for (let c = 0; c < 4; c += 1) {
      const cell = table.getCell(r, c);
      cell.fill = r === 0 ? C.blueGray : (r === 4 ? "#FFF5F4" : C.white);
      cell.text.style = {
        typeface: font,
        fontSize: r === 0 ? 14 : 18,
        bold: r === 0 || c % 2 === 0,
        color: r === 0 ? C.white : (c % 2 === 0 ? C.blueGray : C.ink),
      };
    }
  }
  addText(slide, "spec-footnote", "FOMW = P / (fs × 2^ENOB)  |  100 µW, 800 kS/s, 10.5 ENOB → 86.3 fJ/conv-step", 82, 584, 760, 28, { fontSize: 15, color: C.red, bold: true });
  addText(slide, "spec-note", "fin = 550 Hz is the SNDR test tone", 82, 612, 450, 24, { fontSize: 14, color: C.gray, italic: true });
  slide.speakerNotes.textFrame.setText("Specifications supplied by the user. FOM uses the conventional Walden form P/(fs×2^ENOB); fin=550 Hz is the test tone for the SNDR measurement.");
}

// Slide 3: architecture
{
  const slide = presentation.slides.add();
  commonFrame(slide, "SAR ADC PROJECT  /  ARCHITECTURE", "SAR ADC Structure", 3);
  addRect(slide, "arch-image-frame", 78, 170, 574, 350, C.white, C.lightGray, 0);
  addStructure(slide, 94, 194, 540, 300);
  const items = [
    ["01", "Sample & Hold", "Acquires VIN for one conversion."],
    ["02", "Capacitive DAC", "Generates trial voltage by charge redistribution."],
    ["03", "Comparator", "Resolves the one-bit decision."],
    ["04", "SAR Logic", "Runs the MSB-to-LSB search."],
  ];
  let y = 178;
  for (const [num, head, body] of items) {
    addText(slide, `arch-num-${num}`, num, 680, y, 50, 26, { fontSize: 15, bold: true, color: C.red });
    addText(slide, `arch-head-${num}`, head, 738, y - 2, 185, 28, { fontSize: 20, bold: true, color: C.ink });
    addText(slide, `arch-body-${num}`, body, 738, y + 33, 185, 44, { fontSize: 14, color: C.gray });
    if (num !== "04") addLine(slide, `arch-sep-${num}`, 680, y + 86, 244, C.lightGray, 1);
    y += 105;
  }
  addRect(slide, "arch-note-accent", 680, 595, 5, 42, C.red);
  addText(slide, "arch-note", "12-bit target\nCapacitive SAR loop", 696, 592, 220, 50, { fontSize: 16, bold: true, color: C.red });
  slide.speakerNotes.textFrame.setText("Structure image: sar_adc_mit_fig_3_1.png, supplied in the workspace. The visual is illustrative; project resolution is 12-bit.");
}

// Slide 4: design basis
{
  const slide = presentation.slides.add();
  commonFrame(slide, "SAR ADC PROJECT  /  DESIGN BASIS", "EEG Bandwidth Sets the Sampling Target", 4);
  addText(slide, "basis-big", "BWEEG ≈ 1 kHz", 82, 166, 360, 50, { fontSize: 30, bold: true, color: C.ink });
  addText(slide, "basis-sub", "Low-frequency biopotential signal", 82, 216, 360, 30, { fontSize: 17, color: C.gray });
  addLine(slide, "band-axis", 110, 318, 520, C.blueGray, 2);
  addRect(slide, "band-eeG", 110, 302, 155, 32, C.red, "none", 5);
  addText(slide, "band-label", "0.1 Hz – 1 kHz", 124, 305, 130, 24, { fontSize: 14, bold: true, color: C.white, align: "center" });
  addText(slide, "band-zero", "0.1 Hz", 100, 346, 80, 24, { fontSize: 13, color: C.gray });
  addText(slide, "band-five", "5 kHz", 235, 346, 70, 24, { fontSize: 13, color: C.gray });
  addText(slide, "band-fs", "fs = 800 kS/s", 468, 289, 170, 28, { fontSize: 19, bold: true, color: C.blueGray });
  addText(slide, "band-margin", "fs ≫ 2BWEEG", 468, 322, 170, 28, { fontSize: 19, bold: true, color: C.red });

  addRect(slide, "formula-surface", 612, 154, 296, 278, C.pale, C.lightGray, 10);
  addText(slide, "formula-head", "Performance targets", 632, 176, 250, 28, { fontSize: 17, bold: true, color: C.blueGray });
  addText(slide, "enob-formula", "ENOB = (SNDR − 1.76) / 6.02", 632, 224, 258, 52, { fontSize: 17, bold: true, color: C.ink });
  addText(slide, "enob-calc", "= (65.5 − 1.76) / 6.02\n≈ 10.5 bit", 632, 280, 250, 62, { fontSize: 17, color: C.red, bold: true });
  addText(slide, "fom-formula", "FOMW = P / (fs × 2^ENOB)", 632, 344, 258, 40, { fontSize: 16, bold: true, color: C.ink });
  addText(slide, "fom-calc", "= 100 µW / (800 kS/s × 2^10.5)\n= 86.3 fJ/conv-step", 632, 384, 258, 44, { fontSize: 13, color: C.red, bold: true });

  addLine(slide, "power-rule", 82, 468, 826, C.lightGray, 1);
  addText(slide, "power-label", "Power target", 82, 492, 170, 28, { fontSize: 17, bold: true, color: C.red });
  addText(slide, "power-value", "100 µW @ 800 kS/s", 252, 488, 280, 32, { fontSize: 23, bold: true, color: C.ink });
  addText(slide, "power-rationale", "Low-power target benchmarked against the supplied SAR comparison set", 82, 535, 700, 28, { fontSize: 15, color: C.gray });
  addText(slide, "tone-note", "SNDR test tone: fin = 550 Hz", 82, 577, 360, 26, { fontSize: 14, italic: true, color: C.blueGray });
  slide.speakerNotes.textFrame.setText("Design rationale: EEG band is approximately 0.1 Hz–1 kHz for this plan. ENOB equation uses the standard 6.02 coefficient. FOM uses fs, not the 550 Hz test tone. Power target is benchmarked against the user-provided SAR reference table.");
}

const draftPath = `${buildDir}/candidate.pptx`;
await (await PresentationFile.exportPptx(presentation)).save(draftPath);
console.log(JSON.stringify({ draftPath, finalPath }));

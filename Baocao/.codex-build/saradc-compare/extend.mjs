import fs from "node:fs/promises";
import path from "node:path";
import { FileBlob, PresentationFile } from "@oai/artifact-tool";

const workspaceDir = "C:/Users/ADMIN/Downloads/ADC";
const sourcePath = `${workspaceDir}/output/Plan_NguyenNgocDuy_SARADC_EEG_specs_v3.pptx`;
const buildDir = `${workspaceDir}/.codex-build/saradc-compare`;
const logoPath = `${workspaceDir}/.codex-build/LAT-logo.png`;
const font = "Arial";
const C = {
  red: "#C43D42",
  ink: "#17171A",
  blueGray: "#566A73",
  gray: "#6B6B6B",
  lightGray: "#E2E2E2",
  pale: "#F7F7F6",
  paleRed: "#FFF0EF",
  white: "#FFFFFF",
};

await fs.mkdir(buildDir, { recursive: true });
const presentation = await PresentationFile.importPptx(await FileBlob.load(sourcePath));
const logoBytes = await fs.readFile(logoPath);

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

function addRect(slide, name, left, top, width, height, fill) {
  return slide.shapes.add({
    geometry: "rect",
    name,
    position: { left, top, width, height },
    fill,
    line: { style: "solid", fill: "none", width: 0 },
  });
}

function addLogo(slide, left, top, width, height) {
  return slide.images.add({
    blob: logoBytes,
    contentType: "image/png",
    alt: "LAT Semiconductor logo",
    fit: "contain",
    position: { left, top, width, height },
  });
}

const slide = presentation.slides.add();
slide.background.fill = C.white;
addText(slide, "05-kicker", "SAR ADC PROJECT  /  BENCHMARK", 78, 25, 600, 26, {
  fontSize: 13,
  bold: true,
  color: C.red,
});
addLine(slide, "05-top-rule", 66, 58, 828, C.lightGray, 1);
addRect(slide, "05-title-accent", 66, 80, 6, 62, C.red);
addText(slide, "05-title", "SAR ADC Performance Comparison", 82, 78, 790, 72, {
  fontSize: 38,
  bold: true,
  color: C.ink,
});

const values = [
  ["SOURCE", "YEAR", "PROCESS\n(nm)", "POWER\n(µW)", "ENOB", "SAMPLE RATE", "FOM\n(fJ/conv)", "ARCH."],
  ["[10]", "2007", "180", "2.47", "7.58", "200 kS/s", "64.5", "SAR"],
  ["[11]", "2007", "90", "700", "7.8", "50 MS/s", "65", "SAR"],
  ["[12]", "2007", "180", "25", "10.55", "100 kS/s", "165", "SAR"],
  ["[13]", "2008", "65", "1.9", "8.74", "1 MS/s", "4.4", "SAR"],
  ["[14]", "2008", "90", "820", "8.56", "40 MS/s", "54", "SAR"],
  ["THIS WORK", "2026", "100", "100", "10.5", "800 kS/s", "86.3", "SAR"],
];

const table = slide.tables.add({
  rows: values.length,
  columns: 8,
  left: 54,
  top: 170,
  width: 852,
  height: 390,
  columnWidths: [92, 72, 92, 92, 76, 132, 130, 92],
  values,
});
table.borders.assign({ style: "solid", fill: C.lightGray, width: 1 });

for (let r = 0; r < values.length; r += 1) {
  for (let c = 0; c < values[r].length; c += 1) {
    const cell = table.getCell(r, c);
    const isHeader = r === 0;
    const isTarget = r === values.length - 1;
    cell.fill = isHeader ? C.blueGray : isTarget ? C.paleRed : r % 2 === 0 ? C.pale : C.white;
    cell.text.style = {
      typeface: font,
      fontSize: isHeader ? 11.5 : isTarget ? 13 : 12.5,
      bold: isHeader || isTarget,
      color: isHeader ? C.white : isTarget ? C.red : C.ink,
      align: "center",
      verticalAlignment: "middle",
      autoFit: "shrinkTextOnOverflow",
    };
  }
}

addLine(slide, "05-target-rule", 54, 570, 852, C.red, 2);
addText(slide, "05-caption", "Supply voltage omitted", 54, 586, 220, 24, {
  fontSize: 13,
  italic: true,
  color: C.gray,
});
addText(slide, "05-target-note", "Target: 100 nm  ·  100 µW  ·  10.5 ENOB  ·  800 kS/s  ·  86.3 fJ/conv-step", 290, 582, 616, 30, {
  fontSize: 14,
  bold: true,
  color: C.red,
  align: "right",
});

addLine(slide, "05-footer-rule", 66, 663, 828, C.lightGray, 1);
addText(slide, "05-footer", "100 nm CMOS  |  EEG acquisition", 66, 677, 700, 23, {
  fontSize: 12,
  color: "#969696",
});
addLogo(slide, 870, 681, 28, 28);
addText(slide, "05-page", "05", 890, 677, 36, 23, {
  fontSize: 12,
  color: "#969696",
  align: "right",
});

slide.speakerNotes.textFrame.setText(
  "Reference rows [10]–[14] transcribed from the comparison table image supplied by the user. Supply voltage was omitted at the user's request. The 'This work' row uses the user-specified targets: 100 nm, 100 µW, ENOB 10.5, 800 kS/s, FOMW 86.3 fJ/conv-step, SAR architecture.",
);

const draftPath = `${buildDir}/candidate-v4.pptx`;
await (await PresentationFile.exportPptx(presentation)).save(draftPath);
console.log(JSON.stringify({ sourcePath, draftPath, slides: presentation.slides.items.length }));

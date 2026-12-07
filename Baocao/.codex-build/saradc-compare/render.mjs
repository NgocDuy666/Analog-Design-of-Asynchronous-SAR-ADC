import fs from "node:fs/promises";
import path from "node:path";
import { FileBlob, PresentationFile } from "@oai/artifact-tool";

const sourcePath = "C:/Users/ADMIN/Downloads/ADC/output/Plan_NguyenNgocDuy_SARADC_EEG_specs_v4.pptx";
const outDir = "C:/Users/ADMIN/Downloads/ADC/.codex-build/saradc-compare/final-render";
await fs.mkdir(outDir, { recursive: true });
const presentation = await PresentationFile.importPptx(await FileBlob.load(sourcePath));
let i = 0;
for (const slide of presentation.slides.items) {
  i += 1;
  const preview = await presentation.export({ slide, format: "png", scale: 1.5 });
  await fs.writeFile(
    path.join(outDir, `slide-${String(i).padStart(2, "0")}.png`),
    new Uint8Array(await preview.arrayBuffer()),
  );
}
console.log(`rendered ${i} slides`);

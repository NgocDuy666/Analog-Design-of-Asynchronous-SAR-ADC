import { FileBlob, PresentationFile } from "@oai/artifact-tool";

const paths = [
  "C:/Users/ADMIN/Downloads/ADC/Plan_NguyenNgocDuy_SARADC.pptx",
  "C:/Users/ADMIN/Downloads/ADC/SAR_ADC_Design_Plan_100nm_CMOS.pptx",
];
for (const p of paths) {
  const presentation = await PresentationFile.importPptx(await FileBlob.load(p));
  const snapshot = await presentation.inspect({
    kind: "slide,textbox,shape,image,table,chart,notes,layout",
    maxChars: 30000,
  });
  console.log(`\n=== ${p} ===`);
  console.log(snapshot.ndjson);
  console.log("SLIDE_SIZE", presentation.slideSize);
}

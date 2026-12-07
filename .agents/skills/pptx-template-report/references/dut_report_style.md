# Standard Academic Report Style Preset (`FinalExamReport.pptx` Spec)

Use this preset when building a clean widescreen technical/academic report deck
matching the user's preferred DUT report style.

## Canvas & Theme
- **Slide Size:** 16:9 widescreen — `13.33 × 7.50 in` (`12192000 × 6858000 EMU`)
- **Background:** Solid white `#FFFFFF`
- **Font Family:** `Arial` exclusively on every text run (`<a:latin typeface="Arial"/>`)

## Color Palette
| Role | Hex / Scheme | Usage |
| :--- | :--- | :--- |
| Primary Title Navy | `#233142` | Slide titles, cover title, Thank You headline, table body text |
| Accent Steel Blue | `#245B85` | Cover subtitle, active `AGENDA` item, bold lead-in labels, column sub-headers |
| Body Charcoal | `#111827` | Body bullets, cover metadata, overview `AGENDA` items |
| Muted Slate | `#94A3B8` | Inactive items on progressive `AGENDA` transition slides |
| Table Alt Row | `#F4F7FA` | Even data rows (odd rows `#FFFFFF`); highlighted target row `#E6EFF6` |
| Table Header Fill | `schemeClr accent6` (`lumMod=60000`, `lumOff=40000`) | Soft peach/orange header tint matching `FinalExamReport.pptx` theme1 |

## Exact Font Size Hierarchy
- **Cover Slide:**
  - Corner logos: left `(0.22, 0.18) 1.30 × 1.30 in`, right `(11.88, 0.18) 1.22 × 1.22 in`
  - Title: `42 pt Bold #233142`, centered (`y = 1.30`)
  - Subtitle: `34 pt Bold #245B85`, centered (`y = 2.95`)
  - Metadata table (2 columns): `26 pt` (`Bold` labels at `x = 2.45`, Regular values at `x = 5.35`, `y = 4.00`)
- **Progressive `AGENDA` Slides:**
  - Header `AGENDA`: `44 pt Bold #233142`, centered (`y = 0.22`)
  - Numbered items (typically 6 sections): `34 pt`, `x = 1.10, y = 1.45`, `spcAft = 22 pt`
  - Overview slide: all `#111827` Regular; section dividers: active item `Bold #245B85`, inactive items `#94A3B8`
- **Content Slides:**
  - Title: `40 pt Bold #233142`, centered (`pos=(0.45, 0.14), sz=(12.43 × 0.85)`)
  - Introduction & Conclusion slides: 3 concise bullets, `32 pt`, `spcAft = 14 pt`, `#245B85` Bold lead-in
  - Standard bullets / text + visual split: `20 pt`, `spcAft = 7–10 pt`, explicit `"•  "` prefix
  - Two-column comparison slides: vertical divider line at `x = 6.61, y = 0.99, h = 6.30`, `3 pt` (`38100 EMU`) black; column sub-headers `22 pt Bold #245B85`
  - Tables: `1 pt` (`12700 EMU`) solid black grid borders (`tx1`); header `22 pt Bold` (`18 pt Bold` for dense 7–8 col tables), body `20 pt` (`18 pt` for dense tables)
- **Thank You Slide:**
  - Corner logos: left `(0.22, 0.18) 1.15 × 1.15 in`, right `(11.95, 0.18) 1.10 × 1.10 in`
  - Main: `Thank You for Listening!` (`48 pt Bold #233142`, centered)
  - Sub: `<Name / Team>  —  Q & A` (`28 pt Regular #245B85`, `spcBef = 16 pt`)
  - Footer: `22 pt Regular #111827` at `y = 6.25`

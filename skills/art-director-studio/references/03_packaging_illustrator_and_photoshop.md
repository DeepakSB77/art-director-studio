# 03 — Packaging Form Factors, Illustrator `.ai` & Photoshop `.psd`

## 1. Universal Packaging Form Factors & Finish Strategy
Pick structure & finish **from the product, weight, budget, channel, and brand promise** —
not habit:

| Form Factor | Best For | Structural Priorities |
| :--- | :--- | :--- |
| **Folding Carton / Tuck Box** | Skincare, OTC, snacks, cosmetics, accessories | Glue-flap clearance, lock bottom weight support, shelf billboard face |
| **Rigid Box / Gatefold / Drawer** | Premium electronics, gifting, fragrance, watches | Reveal choreography, snug moulded/board insert, thumb scoops, drop safety |
| **Stand-Up Pouch / Gusset / Sachet** | Coffee, protein, spices, snacks, refills | Zipper zone clearance, hang-hole margin, heat-seal bands, gusset text readability |
| **Bottle / Jar / Can Wrap Label** | Beverages, serums, candles, supplements | Cylinder circumference warp math, seam overlap allowance, curved-view legibility |
| **Mailer / Shipper Box** | D2C unboxing, subscription kits | Inside-lid surprise copy, crush resistance, minimal 1–2 ink flexo economy |
| **Modular Add-Ons** | Limited/collector drops, press kits, security | Belly bands, perforated tear-strip rituals, die-cut windows, optical sleeves |

**Substrate & Finish Matching:**
- Match **front vs back contrast** intentionally (avoid accidental tonal whiplash).
- High-gloss/foil/varnish fronts require **anti-scuff OPP lamination or protective varnish**
  in shipping; keep **barcodes, QR codes, and small legal text** on a high-contrast matte
  panel with clean quiet zones (`>= 3 mm`) for guaranteed retail scanning.
- **Optional Kinetic Moiré Sleeve Math** *(when interactive motion fits the brief)*:
  `0.30 mm` clear PET, barrier pitch `P = 2.40 mm`, clear slit `0.48 mm` (20%), opaque
  barrier `1.92 mm` (80%), 5 interlaced phases — kept **modular** so mass retail can drop it.

## 2. Native Adobe Illustrator (`.ai` / `.pdf`) Production Pipeline
- **Scale & Bleed:** Strictly `1:1 mm` with `3 mm` outer bleed (check pouch/flexo vendor specs:
  often `3–5 mm` bleed + `5 mm` safe margin inside creases/seals).
- **Locked Named Overprint Technical Plates:**
  - `DIELINE_CUT` (Magenta 100%, hairline, overprint)
  - `DIELINE_FOLD` / `DIELINE_CREASE` (Cyan 100%, dashed, overprint)
  - `DIELINE_PERF` / `DIELINE_SEAL` (Orange 100%, dashed)
  - `SPOT_BRAND` / `PANTONE_<ID>` (Dedicated spot plate whenever vibrant brand colors
    fall outside 4-color CMYK gamut; add **opaque white underbase** on metallic/kraft/clear film!)
  - `SPOT_FOIL` / `SPOT_UV` / `SPOT_EMBOSS` / `MOIRE_BARRIER_INK` (finish plates as needed)
- **Crisp Native Vectors:** Parse SVG paths (`M/L/H/V/C/Z`) into Illustrator `PathPoint`
  Bezier curves. Generate EAN-13/UPC barcodes and QR matrices deterministically as native
  vector shapes — never blurry raster.
- **ExtendScript Pitfall (`Error 8705`):** Before placing or modifying layers in an existing
  `.ai`, recursively unlock ALL layers and sublayers and set `doc.activeLayer = targetLayer`.
- **Sync Rule:** Whenever a logo, claim, MRP, or brand color changes, update the `.ai`
  master, re-export the Press-Ready `.pdf`, **and** regenerate matching mockups together.

## 3. Multi-Artboard Adobe Photoshop (`.psd`) Campaign Pipeline
Works for **any format or aspect ratio**: Instagram `4:5` (`1080×1350`) / `1:1` (`1080×1080`),
Stories/Reels `9:16` (`1080×1920`), Banners/YouTube `16:9` (`1920×1080`), Amazon/Flipkart
A+ modules, web heroes, or print OOH ratios.

- **Single-Doc-to-Master Assembly (5× Faster, Zero Drift, Zero Orphans):**
  1. Build each artboard at local `(0, 0)` inside a temporary document of target size.
  2. Export its preview PNG directly from the temp doc.
  3. Explicitly set **`app.activeDocument = tmpDoc`** *(prevents `Error 8192`: "You can only
     duplicate layers from the frontmost document")*.
  4. Duplicate the artboard section into the master PSD, incrementally `translate` into its
     grid coordinate, and purge `HISTORYCACHES` regularly.
- **Full-Bleed Transparent Overlay Fix:** Place same-size transparent overlays (glows, grain,
  rings, scrims) via ActionManager `Plc ` (`Qcsa`) with **NO `resize()` and NO `translate()`**.
- **Editable Standards:** Keep all copy as live `TextLayer`s, products/packshots as embedded
  Smart Objects, and vector panels/rules as `SOLIDFILL` shape layers.
- **Feed & Campaign Context Views:** Always preview social assets inside a 3-up grid view
  (plus slide strip for carousels, keeping badges clear of index text) before finalizing.

## 4. Human-Style Natural PSD Layer Cleanup Protocol
When delivering editable PSDs to teams, clients, or hiring managers who prefer clean,
casual human-organized files (no robotic prefixes/underscores):
1. **Back up originals** first + export `before_<name>.png` composite snapshot.
2. **Keep artboard names intact** unless told otherwise.
3. Flatten numbered/underscore folders recursively inside-out using
   `kids[k].move(group, ElementPlacement.PLACEBEFORE)` so exact z-order never shifts.
4. Retain only practical plain-English groups where helpful (e.g., `Cards`, `Grid`, `Dots`,
   `Packshot`, `Copy`). For grouped items like `Dots`, move children in **reverse order**
   using `ElementPlacement.INSIDE`.
5. Strip **all underscores (`_`)** from non-artboard layers/groups:
   - `TEXT` → default Photoshop naming (actual text content, single-spaced, max 48 chars).
   - `SOLIDFILL` → `BG`, `Ellipse 1..N`, `Rectangle 1..N`.
   - `SMARTOBJECT` → short natural names (`Logo`, `Product`, `Shadow`, `Glow`, `Portrait`).
   - Preserve user-added natural layer names and default `Layer 1`..`N`.
6. **Restore Hidden Layers Bug:** Photoshop's `layer.move()` silently sets `visible = true`
   on hidden layers! Record original visibility flags beforehand and restore every hidden layer.
7. Export `after_<name>.png` and run `scripts/verify_psd_pixel_diff.py` asserting
   **`max_diff == 0` and `nonzero_pixels == 0`**.

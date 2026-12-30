---
name: ad-packaging
description: >-
  End-to-end packaging engineering, structural dielines, material/finish
  selection, regulatory checklists, and native Adobe Illustrator (.ai/.pdf)
  production across any form factor (folding carton, rigid box/gatefold,
  stand-up pouch, bottle/jar wrap label, mailer, or modular sleeve).
---

# `ad-packaging` — Structural Packaging & Native Illustrator `.ai` / `.pdf`

Follow:
- [03_packaging_illustrator_and_photoshop.md](../art-director-studio/references/03_packaging_illustrator_and_photoshop.md)
- [05_print_handoff_commercial_and_pitch.md](../art-director-studio/references/05_print_handoff_commercial_and_pitch.md)

## Bundled Production Scripts
- [scripts/build_standup_pouch_ai.py](./scripts/build_standup_pouch_ai.py) — validates JSON pouch spec, generates deterministic vector EAN-13 barcode & QR matrices, runs Adobe Illustrator headlessly, and exports multi-layer `.ai`, press-ready `.pdf`, preview sheet PNG, and clean front/back UV textures for 3D rendering.
- [scripts/standup_pouch_dieline.jsx](./scripts/standup_pouch_dieline.jsx) — parameterized ExtendScript dieline & live-layer builder for Adobe Illustrator.

## Steps
1. **Direct, don't just copy:** If the user brings a rough sketch or reference image, keep what works and proactively pitch 1–2 **"AD Recommended"** upgrades (better substrate contrast, clearer hierarchy, smarter tear/unboxing ritual, stronger shelf stop).
2. Pick form factor, substrate, and finishes fresh for the category, weight, budget, and channel.
3. Engineer `1:1 mm` dielines (`3–5 mm` bleed, `>= 5 mm` safe margins, matte high-contrast barcode/QR zones with `>= 3 mm` quiet zone).
4. **Build 100% layer-by-layer editable `.ai` masters** (exact stack in `03_packaging_illustrator_and_photoshop.md`): locked technical dieline plates, finish/spot overprint plates + white underbase over foil/kraft/clear film, **live un-outlined `TextFrame`s**, native Bezier vectors/barcodes/QR, and separate high-res product renders — never flatten a master `.ai`. Recursively unlock layers before ExtendScript edits (`Error 8705` fix).
5. Verify category regulatory copy (India Legal Metrology baseline incl. **MRP, Unit Sale Price, and Country of Origin for imports** + FSSAI / INCI / BIS-CE-RoHS / apparel care as relevant).
6. Export Press-Ready `.pdf` (embedded fonts), matching photorealistic mockups, and run [../art-director-studio/scripts/audit_design_fonts.py](../art-director-studio/scripts/audit_design_fonts.py) to confirm 100% font embedding.

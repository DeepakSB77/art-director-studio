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

## Steps
1. Pick form factor, substrate, and finishes fresh for the category, weight, budget, and channel.
2. Engineer `1:1 mm` dielines (`3–5 mm` bleed, `>= 5 mm` safe margins, matte high-contrast barcode/QR zones with `>= 3 mm` quiet zone).
3. Build native editable `.ai` masters with locked named overprint plates (`DIELINE_CUT`, `DIELINE_FOLD`, `DIELINE_PERF`, `SPOT_BRAND` + white underbase over foil/kraft/clear film, finish plates). Recursively unlock layers before ExtendScript edits (`Error 8705` fix).
4. Verify category regulatory copy (India Legal Metrology baseline + FSSAI / INCI / BIS-CE-RoHS / apparel care as relevant).
5. Export Press-Ready `.pdf`, matching photorealistic mockups, and run `audit_design_fonts.py`.

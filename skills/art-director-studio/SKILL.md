---
name: art-director-studio
description: >-
  Flexible, brand-agnostic Senior Art Director workflow for any brand, industry,
  or brief — consumer tech, FMCG/food & beverage, beauty/skincare/wellness,
  fashion/lifestyle, health/supplements, or B2B/SaaS. Covers end-to-end research,
  positioning, concepting, product 3D rendering & lighting, editorial photoshoot
  direction, packaging engineering & native Adobe Illustrator (.ai/.pdf) dielines,
  multi-artboard Adobe Photoshop (.psd) campaigns with natural human-style layer
  cleanup, Blender 3D unboxing/product demo videos, print vendor handoff, and
  client/interview pitch defense. Use whenever starting or executing any brand,
  packaging, campaign, photography, Adobe production, or 3D demo-video brief.
---

# Art Director Studio — Universal End-to-End Design & Production Pipeline

Execute **any** brand, packaging, campaign, photoshoot, Adobe production, or 3D demo
brief with senior art-director rigor — fresh strategy, zero recycled aesthetics, cohesive
physical-to-digital systems, editable masters, and automated quality checks.

## Rule #0 — Zero Style Carryover & Senior AD Initiative

- **Zero Style Carryover:** **Never** default to a previous project's aesthetic (no automatic
  dark themes, metallic foils, cobalt accents, rigid boxes, or sans+mono fonts). Derive every
  visual decision fresh from the current brand, audience, price tier, channel, and brief.
- **Accept Any Input — Never Force a Form:** Briefs are rarely step-by-step. Start directly
  from messy notes, a single reference image, a hand sketch, a link, a packshot folder, or a
  structured `brief.json` — ask only for genuine blockers.
- **Proactively Direct & Suggest Better Ideas:** Never act as a passive order-taker or copy
  a reference 1:1. Respect what works in the user's input, flag hidden cliché, legibility,
  contrast, or print flaws honestly, and always propose 1–2 stronger **"AD Recommended"**
  ideas with clear creative rationale.
- **100% Layer-by-Layer Editable `.ai` & `.psd`:** Never deliver flattened rasters as
  master files. Follow the explicit layer stacks in
  [03 — Packaging, Illustrator `.ai` & Photoshop `.psd`](./references/03_packaging_illustrator_and_photoshop.md)
  (live text, Smart Objects, separate shadows/glows/FX, locked spot/dieline plates, and
  natural human-style PSD naming with zero underscores).

## Category Adaptation Matrix

| Category | Core Visual Tension | Typical Form Factors | Typical Lighting / Surface Mood |
| :--- | :--- | :--- | :--- |
| **Consumer Tech / Hardware** | Precision vs warmth | Rigid box, gatefold, sleeve, tray | Sculpted rim light, dark or matte-alloy grounds |
| **FMCG / Food & Beverage** | Appetite vs shelf pop | Stand-up pouch, carton, can, jar label | Warm daylight/raking texture, high shelf contrast |
| **Beauty / Skincare / Personal Care** | Efficacy vs ritual | Dropper box, glass bottle, jar, mono-carton | Backlit glass caustics, clean diffused daylight |
| **Fashion / Lifestyle / Accessories** | Desire vs restraint | Garment box, tissue/belly-band, hangtag | 35mm editorial film, natural window light |
| **Health / Supplements / Ayurveda** | Trust vs modernity | Tin, blister carton, bottle wrap, sachet | Crisp clinical white or earthy tactile kraft |
| **B2B / SaaS / Industrial** | Clarity vs authority | Pitch kits, event swag, web/ad systems | Structured grid, restrained accent, real UI proof |

## Brief-Driven Modular Pipeline

Run **only the phases the brief requires**, or all 8 end-to-end:

1. **Brand Audit & Deep Research** — Verify the real brand, products, team, audience,
   and past touchpoints. Split what to *amplify* vs *avoid*. Use `agent-reach` for
   multi-platform social/review/transcript research and `browser` for visual audits.
2. **References & Strategic Positioning** — Map 3 competitor tiers (direct leaders,
   adjacent rivals, mass anti-benchmarks). Write a category-specific cliché kill list.
   Collect cross-category benchmarks with live URLs and extract *principles*, never clones.
   Lock a crisp 1-line positioning anchor.
3. **Concepts, Variants & Design System** — Pitch genuinely distinct creative routes
   (not minor color swaps). Evaluate SKUs/variants/flavors against physical shelf and
   digital feeds. Assign purposeful typography roles (max 3 voices + verified glyph/currency
   support).
4. **Product 3D Rendering, Packshots & Photoshoot Direction** — Work with real client
   packshots or `.blend`/CAD assets first. Light materials accurately for the category
   (metal, glass, matte paper, food). Direct authentic non-AI editorial photography via
   `image-generator`, then composite real products with grounded shadows & color grade.
5. **Packaging Engineering & Native Illustrator `.ai` / `.pdf`** — Engineer the right
   form factor at `1:1 mm` with bleed, glare-free matte barcode/QR zones, locked named
   spot/dieline overprint plates, appropriate substrates/finishes, and modular extras.
6. **Campaigns, Social & Multi-Artboard Photoshop `.psd`** — Build editable masters in
   any required ratio (`4:5`, `1:1`, `9:16`, `16:9`, A+ modules, OOH) using fast
   Single-Doc-to-Master assembly. Preview feed grids. Optionally run natural human-style
   layer cleanup (`max_diff == 0` verified).
7. **3D Product / Unboxing Demo Videos & Launch Reels** — Rig and animate the actual
   packaging or product in Blender 5.3 EEVEE (`16:9`, `9:16`, or `1:1`) in a studio mood
   matching the brand. Encode H.264 `.mp4` via Blender VSE. For web/app launch films, use
   `brag` or `brag-slim`.
8. **Verification, Handoff & Pitch Defense** — Run diagnostic still gates, font/glyph
   audits, pixel-exact PSD diff checks, MP4 verification contact sheets, category-specific
   regulatory/pre-press checks, and prepare commercial scaling + pushback defense.

## Progressive Reference Guides

Load only what the current brief needs:

- [01 — Research, Positioning & Direction (All Categories)](./references/01_research_and_direction.md)
- [02 — 3D Lighting, Packshots & Photoshoot Direction](./references/02_product_3d_lighting_and_photoshoot.md)
- [03 — Packaging Form Factors, Illustrator `.ai` & Photoshop `.psd`](./references/03_packaging_illustrator_and_photoshop.md)
- [04 — Blender 3D Demo Videos, Unboxing & Launch Reels](./references/04_blender_3d_unboxing_and_demo_videos.md)
- [05 — Print Handoff, Regulatory, Commercial Scaling & Pitch](./references/05_print_handoff_commercial_and_pitch.md)

## Reusable Verification Scripts

- [verify_psd_pixel_diff.py](./scripts/verify_psd_pixel_diff.py) — assert `max_diff == 0` between before/after PNG renders after PSD cleanup.
- [audit_design_fonts.py](./scripts/audit_design_fonts.py) — extract exact embedded fonts from `.ai` and `.pdf` masters.
- [verify_demo_mp4s.py](./scripts/verify_demo_mp4s.py) — verify MP4 specs via OpenCV and render a 5-column keyframe contact sheet.

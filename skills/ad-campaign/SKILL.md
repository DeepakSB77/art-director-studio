---
name: ad-campaign
description: >-
  Multi-ratio social media, performance ad, and marketplace A+ campaign design
  with authentic 3D/packshot lighting, non-AI 35mm photoshoot direction, Adobe
  Photoshop (.psd) multi-artboard assembly, feed grid views, and optional
  natural human-style layer cleanup verified with zero pixel drift.
---

# `ad-campaign` — Multi-Ratio Campaigns & Editable Photoshop `.psd` Masters

Follow:
- [02_product_3d_lighting_and_photoshoot.md](../art-director-studio/references/02_product_3d_lighting_and_photoshoot.md)
- [03_packaging_illustrator_and_photoshop.md](../art-director-studio/references/03_packaging_illustrator_and_photoshop.md)

## Bundled Production Scripts
- [scripts/build_campaign_psd.py](./scripts/build_campaign_psd.py) — runs Adobe Photoshop headlessly to assemble a genuine multi-artboard editable `.psd`, exports per-artboard PNGs, and builds a live `psd-tools` layer-tree proof sheet.
- [scripts/multi_artboard_campaign.jsx](./scripts/multi_artboard_campaign.jsx) — Single-Doc-to-Master ExtendScript builder (`app.activeDocument = tmpDoc`, genuine Artboards, live `TextLayer`s at text-content names, Smart Objects, zero underscores).

## Steps
1. **Accept any starting clue & lead creatively:** Even if the user only drops a single screenshot or mood image, proactively spot clichés/weaknesses and pitch stronger editorial routes alongside their reference.
2. Derive palette, typography (max 3 voices + verified glyph/currency fallback), and feed rhythm fresh from the brand — zero style carryover.
3. Use real client packshots/3D renders first. When directing lifestyle photography with `image-generator`, enforce non-AI 35mm realism and composite real products cleanly with grounded shadows.
4. **Build 100% layer-by-layer editable multi-artboard `.psd` masters** (exact stack in `03_packaging_illustrator_and_photoshop.md`): genuine Artboards, live editable `TextLayer`s kept at **default text-content names**, embedded Smart Objects for products/logos/icons, separate `Shadow`/`Reflection`/`Glow`/`Texture` layers, editable `BG`, simple plain-English groups (`Copy`, `Product`, `Callouts`, `Badges`, `Grid`), and **zero underscores**. Use Single-Doc-to-Master assembly (`app.activeDocument = tmpDoc` before duplicate to avoid `Error 8192`; `Plc ` full-bleed overlays with no resize/translate).
5. Preview assets in `4:5` 3-up feed grids (and carousel strips) and flex cleanly for paid Meta/Google ads and A+ content without losing the brand skeleton.
6. Run [../art-director-studio/scripts/verify_psd_pixel_diff.py](../art-director-studio/scripts/verify_psd_pixel_diff.py) with `--psd` to verify live text layers, clean naming, and visibility (plus `--before`/`--after` `max_diff == 0` after any cleanup).

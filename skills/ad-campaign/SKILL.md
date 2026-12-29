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

## Steps
1. Derive palette, typography (max 3 voices + verified glyph/currency fallback), and feed rhythm fresh from the brand — zero style carryover.
2. Use real client packshots/3D renders first. When directing lifestyle photography with `image-generator`, enforce non-AI 35mm realism and composite real products cleanly with grounded shadows.
3. Assemble multi-artboard `.psd` masters via Single-Doc-to-Master duplication (`app.activeDocument = tmpDoc` before duplicate to avoid `Error 8192`; `Plc ` full-bleed overlays with no resize/translate).
4. Preview assets in `4:5` 3-up feed grids (and carousel strips) and flex cleanly for paid Meta/Google ads and A+ content without losing the brand skeleton.
5. If human-style layer cleanup is requested: back up, keep artboard names, flatten robotic folders, remove underscores, reset text layers to content, restore hidden layers affected by `layer.move()`, and assert `max_diff == 0` via `verify_psd_pixel_diff.py`.

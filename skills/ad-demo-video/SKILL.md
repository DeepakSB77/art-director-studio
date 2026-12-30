---
name: ad-demo-video
description: >-
  3D packaging unboxing, product turntable, and launch demo video pipeline.
  Rigs and renders 16:9, 9:16, or 1:1 animations in Blender 5.3 EEVEE with
  clean dieline-free textures, diagnostic still gates, brand-matched HUDs,
  H.264 MP4 showreels, and OpenCV contact-sheet verification. Routes digital
  website/app launches to brag/brag-slim when installed.
---

# `ad-demo-video` — 3D Product / Unboxing Demo Videos & Launch Reels

Follow [04_blender_3d_unboxing_and_demo_videos.md](../art-director-studio/references/04_blender_3d_unboxing_and_demo_videos.md).

## Bundled Production Script
- [scripts/render_pouch_turntable_blender.py](./scripts/render_pouch_turntable_blender.py) — builds a curved 3D stand-up pouch in Blender 5.3 EEVEE with gusset, zipper rib, crimps, degassing valve, warm daylight studio rig, diagnostic stills, hero mockup PNG, transparent cutout PNG, and H.264 `.mp4` 360° turntable.

## Steps
1. **Route by product type:**
   - Physical product / packaging → **Blender 5.3 EEVEE** (`1 unit = 100 mm`, matching brand studio mood & target ratio `16:9` / `9:16` / `1:1`).
   - Website / app / digital launch → companion **`brag`** or **`brag-slim`** skill when installed.
2. Prepare crisp dieline-free textures (zero magenta/cyan cut lines) and choose animation archetype (box/gatefold unboxing, carton/mailer unzip, bottle/pouch 360° turntable).
3. Enforce technical guardrails: floor-contact tilt math, transformed world-center targeting, parent-chained peel strips, `interpolation = 'Closest'` for optical patterns, `hide_render` on `children_recursive`, force-overridden appended `.blend` material slots.
4. **Mandatory Diagnostic Still Gate:** Inspect 4–6 rendered keyframe stills *before* full animation rendering.
5. Composite brand-matched minimal HUD + title cards, set `media_type = 'VIDEO'` before `file_format = 'FFMPEG'` in Blender 5.3 VSE to encode H.264 `.mp4`, and verify with [../art-director-studio/scripts/verify_demo_mp4s.py](../art-director-studio/scripts/verify_demo_mp4s.py) (`--width`, `--height`, `--fps`, `--sheet` preserving aspect ratio).

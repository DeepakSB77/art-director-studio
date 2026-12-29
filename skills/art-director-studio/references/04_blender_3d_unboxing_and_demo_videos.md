# 04 — Blender 3D Demo Videos, Unboxing & Launch Reels

## 1. Universal Video Configuration (Any Brand, Any Ratio)
Choose format & mood directly from the brief:
- **Aspect Ratios:** `16:9` (`1920×1080`, pitch decks/YouTube/interviews), `9:16`
  (`1080×1920`, Reels/Shorts/TikTok), or `1:1` (`1080×1080`, PDP/feed).
- **Studio Mood (Match Brand Identity!):**
  - *Dark Architectural:* Obsidian/charcoal satin floor + sculpted rim lights.
  - *Bright Studio / Daylight:* Clean warm-white seamless cyclorama + soft bounced shadows.
  - *Warm Tabletop / Organic:* Natural plaster, stone, or wood surface + low warm key.
  - *Brand Color Stage:* Subtle tonal cyclorama matching the brand's hero palette.
- **Scale & Engine:** `1 Blender unit = 100 mm`; `BLENDER_EEVEE` GPU @ `30 fps`,
  `16–32` samples (fast & anti-aliased). Use `Standard` view transform for exact brand/spot
  color accuracy, or `AgX` for cinematic organic photography looks.

## 2. Modular Animation Archetypes (Pick What Fits the Product)
- **Box / Gatefold / Rigid Unboxing:**
  - Exterior 360° orbit → optional sleeve slide / tear-strip peel → smooth tilt to tabletop
    pose → flap(s)/lid open → insert tray reveal → hero product lifts cleanly and opens/rotates.
- **Tuck Carton / Sleeve / Mailer:**
  - Front hero → spine/back readability orbit → top tuck flap / tear-strip unzip → product
    slides smoothly upward into hero framing.
- **Bottle / Jar / Can / Pouch 360° Showcase:**
  - Smooth turntable rotation (highlighting front label, texture/finish raking light, back
    ingredients/story) → condensation/liquid/cap-lift macro detail → hero lockup hold.
- **Digital / Web / App Launch Videos:**
  - Don't force a Blender box! Use the companion **`brag`** or **`brag-slim`** skill to read
    the project website/code directly and output a motion-led launch video with music & share copy.

## 3. Core Technical Guardrails (Proven Fixes)
- **Dieline-Free Clean Textures:** Render interior copy, label panels, pull tabs, and
  inserts cleanly via HTML/Playwright or clean cropped PNGs — **zero** magenta/cyan dielines.
- **Floor-Contact Tilt Formula:** Tilting a box from upright (`rot_x = 0°`) to flat
  (`rot_x = -90°`): animate `location.z = -HALF_D * sin(theta)` so the bottom-back edge
  never dips below `Z = 0`.
- **Transformed Center Offset:** Local upright center `(0, 0, H/2)` maps to world
  `y = root.location.y + H/2` when lying flat — always aim overhead/macro cameras at the
  transformed world center!
- **Continuous Tear Strip / Seal Peel:** Build 20–24 segments as a **parented chain**
  (each child at parent's edge). Rotating progressively from start edge outward creates a
  seamless curled ribbon instead of detached confetti rectangles.
- **Clean Cutout Geometry:** Build die-cut oval/arch windows in `bmesh` with matched inner
  and outer vertex counts (clean quads, zero messy booleans), planar UV `0..1`.
- **Optical / Moiré Sleeves:** Use `interpolation = 'Closest'` on BOTH interlaced & barrier
  textures. Oscillate briefly to demonstrate live motion before sliding off. **Gotcha:**
  keyframing `hide_render = True` on an Empty parent does *not* hide child meshes — always
  hide `[parent] + list(parent.children_recursive)`.
- **Real `.blend` Hardware Appends:** Load meshes with `bpy.data.libraries.load()`, print
  original material slot names, and force-override slots when adapting colorways. Gently
  lift the hero product out of the tray pocket if an opening lid would intersect the tray.

## 4. Mandatory Diagnostic Still Gate (Before Full Renders!)
Render **5–6 diagnostic keyframes** covering every major beat (hero exterior, back info
panel, active peel/slide/open transition, interior/open reveal, macro finale). Visually
inspect every still for framing, clipping, text orientation, color fidelity, and hidden-object
leaks *before* rendering hundreds/thousands of frames.

## 5. HUD, Encoding, Showreel & Automated Verification
- **Brand-Matched Minimal HUD (Pillow):** Clean edition/SKU label + concise active step
  pill in the brand's own typography & color + subtle fade in/out. Export JPEG Q95 for speed.
- **Blender 5.3 VSE H.264 `.mp4` Requirement:**
  Always set `scene.render.image_settings.media_type = 'VIDEO'` **before**
  `scene.render.image_settings.file_format = 'FFMPEG'`, then `format = 'MPEG4'`,
  `codec = 'H264'`, `constant_rate_factor = 'HIGH'`, `gopsize = 15`.
- **Combined Showreel:** Stitch multiple SKUs/editions with `1.5s` (`45`-frame) brand-toned
  title cards in between using `se.strips.new_image(...)`.
- **Final Verification:** Run `scripts/verify_demo_mp4s.py --dir <Demo_Videos> --sheet <sheet.png>`
  to verify exact resolution, fps, frame count, duration, and file size via OpenCV, then
  visually inspect the generated contact sheet.

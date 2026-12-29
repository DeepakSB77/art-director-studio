# 02 — 3D Lighting, Packshots & Photoshoot Direction

## 1. Real Assets First Rule
- **Always use real client packshots, CAD, or `.blend` models** whenever provided.
- Never replace real products with hallucinated AI look-alikes when accurate packaging,
  logos, textures, or hardware silhouettes exist.
- Use AI generation (`image-generator` / Nano Banana) for **environments, editorial
  portraits, textures, props, and mood plates** — then composite the real product cleanly
  with matched lighting, perspective, and shadows.

## 2. Material- & Category-Specific Lighting Recipes (Blender / Studio)
Match the lighting rig to the **actual surface material** of the product:

- **Brushed / Polished Metal & Hardware (Tech, Watches, Appliances):**
  - *Vertical Reflection-Gradient World:* `TexCoord(Generated) → Normalize → SeparateXYZ(Z)
    → MapRange(-1..1 → 0..1) → ColorRamp` (dark floor anchor `0.0`, midtone charcoal `0.42`,
    bright horizon strip `0.62`, pure white crown `1.0`).
  - Split via `LightPath → Is Camera Ray` so metal reflects rich studio strips while the
    camera sees a clean controllable backdrop/alpha.
  - Pair overhead cool-white softbox + side specular strip + dual back rim lights (+ low-power
    brand-accent rim if appropriate).
- **Glass, Liquids & Translucent Bottles (Skincare, Perfume, Beverages):**
  - Backlit diffusion scrims (gradients through liquid!) + narrow side edge kickers to carve
    crisp liquid meniscus and silhouette highlights.
  - Keep shadow troughs soft so labels stay legible; add subtle caustics only when organic
    and uncluttered.
- **Matte Paper, Cartons, Ceramics & Uncoated Kraft (DTC, Tea, Wellness, Eco):**
  - Large soft overhead + 45° bounced key lights; avoid harsh pinpoint specular glare.
  - Introduce slight low-angle **raking side light** to reveal paper grain, blind emboss,
    deboss, and foil stamp edges.
- **Food, Coffee, Ingredients & FMCG:**
  - Warm natural-daylight key (`4500–5500K`) from side/back-3/4 angle to pull gloss, crumb,
    condensation, and texture; soft white bounce card opposite to keep shadows appetizing.

## 3. Multi-Angle Turnaround & Color Management
- **Auto-Framed 10-Angle Library:** From an evaluated depsgraph bounding box, calculate
  `center` & `radius`, set `dist = radius / sin(fov/2) * 0.92`, and batch-render standardized
  orthographic/3/4 angles (`front`, `front_34`, `side`, `back`, `top`, `bottom`) so packaging,
  social, PDP, and A+ modules pull from one consistent library.
- **Color Management Choice:**
  - Use **`Standard`** (`look = 'None'`) when exact brand hex or vibrant spot colors
    (electric cobalt, neon coral, pure packaging white) must match print/Photoshop 1:1.
  - Use **`AgX`** when prioritizing natural photographic highlight roll-off (skin tones,
    warm food, ambient interior lifestyle scenes).

## 4. Compositing, Pre-Keying & Grounding
- **Zero-Halo Edges:** On transparent PNG renders placed against dark or colored grounds,
  erode alpha 1–2 px inward and tint fringe pixels toward the target background tone.
- **Physical Grounding:** Always anchor floating or resting products with directional
  contact shadows + matching floor/surface reflection (masked with a steep gradient fade)
  or subtle ambient occlusion.
- **Silhouette Discipline:** On top-of-funnel hero ads/posts, prioritize the cleanest,
  most iconic silhouette of the product (e.g., open pouch vs cluttered carton, wearable
  device alone vs bulky box). Reserve full kit/bundle/case shots for unboxing, PDP, and A+.

## 5. Universal Non-AI Editorial Photoshoot Direction (`image-generator`)
Build prompts like a real photographer's call sheet:
- **Camera & Stock:** Specify real lens & texture (*"35mm / 50mm / 85mm editorial photograph,
  subtle film grain, natural shallow depth of field, authentic daylight or tungsten"*).
- **Anti-AI Realism Guards:** Explicitly request *"natural skin pores, stray hairs, real
  fabric creases, slight human asymmetry, imperfect natural surfaces — zero beauty
  retouching, zero waxy/plastic AI skin smoothing, zero stock-photo grins"*.
- **Cultural & Audience Authenticity:** Cast real-feeling subjects matching the brand's
  actual market, age bracket, wardrobe, and everyday environment.
- **Directional Lighting Lock:** Explicitly describe light side, softness, and color
  temperature to match the real product render you will composite in.
- **Staging Hygiene:** Request clean, logo-free, text-free, unobstructed zones (hand,
  ear, tabletop, shelf) where the real product packshot or 3D render lands naturally.

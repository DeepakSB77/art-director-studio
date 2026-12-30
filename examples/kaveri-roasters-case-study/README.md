# Sample Case Study — Kaveri Roasters (*Monsoon Malabar 250g Reserve*)

End-to-end production proof generated **directly from [`examples/brief.sample.json`](../brief.sample.json)** using the reusable scripts bundled inside this repository — demonstrating **Rule #0 (Zero Style Carryover)** with a fresh, tactile specialty-coffee visual language (*unbleached cotton parchment `#F0E9DC`, deep monsoon slate `#1D3539`, roasted terracotta `#B85A34`, brass foil rules `#C99A5B`*).

> **Note:** Kaveri Roasters is a fictional demo brand; license numbers, addresses, phone numbers, URLs, and EAN-13 barcode digits are placeholders.

---

## Visual Outputs

### 1. Stand-Up Pouch Dieline (`1:1 mm`, Multi-Layer `.ai` + Press-Ready `.pdf`)
Generated via [`skills/ad-packaging/scripts/build_standup_pouch_ai.py`](../../skills/ad-packaging/scripts/build_standup_pouch_ai.py) + [`standup_pouch_dieline.jsx`](../../skills/ad-packaging/scripts/standup_pouch_dieline.jsx).
- **Compliance Included:** India Legal Metrology baseline (**Net Wt `250 g`**, **MRP `₹699.00` Incl. of all taxes**, **Unit Sale Price `₹2.80 / g`**, **Country of Origin: India**, Mfg/Best Before/Batch/Consumer Care), FSSAI Veg mark + placeholder license, native vector QR matrix, and native vector EAN-13 barcode on a high-contrast matte white zone.
- **Font Verification:** `audit_design_fonts.py` confirms **6/6 fonts embedded** (`Consolas`, `Georgia-Italic`, `PlayfairDisplay-SemiBold`, `Roboto-Bold` Type0/CIDFontType2 for `₹`, `Roboto-Regular`).

<img src="./Kaveri_Monsoon_250g_StandUp_Pouch_Dieline_Sheet.png" alt="Kaveri Roasters Stand-Up Pouch Dieline Sheet" width="100%">

- Download Editable Master AI: [`Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.ai`](./Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.ai)
- Download Press-Ready PDF: [`Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.pdf`](./Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.pdf)

---

### 2. Photorealistic 3D Stand-Up Pouch Studio Mockup (`Blender 5.3 EEVEE`)
Generated via [`skills/ad-demo-video/scripts/render_pouch_turntable_blender.py`](../../skills/ad-demo-video/scripts/render_pouch_turntable_blender.py) using dieline-free UV textures exported directly from Illustrator. Features curved gusseted Doypack geometry, side heat-seal seams, zipper rib, one-way brass degassing valve, matte cotton-paper micro-bump shader, and warm coastal daylight studio lighting on a beveled slate plinth.

<img src="./Kaveri_Monsoon_3D_Pouch_Mockup.png" alt="Kaveri Roasters 3D Pouch Studio Mockup" width="60%">

---

### 3. Multi-Artboard Editable Photoshop Campaign (`.psd` + Layer Tree Proof)
Generated via [`skills/ad-campaign/scripts/build_campaign_psd.py`](../../skills/ad-campaign/scripts/build_campaign_psd.py) + [`multi_artboard_campaign.jsx`](../../skills/ad-campaign/scripts/multi_artboard_campaign.jsx) using the real transparent 3D pouch cutout as an embedded Smart Object.
- Verified with `verify_psd_pixel_diff.py --psd`: genuine Artboards, live editable `TypeLayer`s named after their text content, zero underscores in non-artboard layers, zero generic `Headline`/`Subhead` labels, plain-English groups (`Copy`, `Callouts`), editable `BG` & `Shadow` layers.

<img src="./Kaveri_Monsoon_Launch_Campaign_PSD_Layers_Showcase.png" alt="Kaveri Roasters Multi-Artboard Editable PSD Proof" width="100%">

- Download Layered PSD: [`Kaveri_Monsoon_Launch_Campaign.psd`](./Kaveri_Monsoon_Launch_Campaign.psd)

---

### 4. 10-Second 360° Product Turntable (`1080×1080 @ 30fps`, H.264 `.mp4`)
Encoded directly via Blender 5.3 VSE (`media_type='VIDEO'`, `file_format='FFMPEG'`, `MPEG4`/`H264`) and verified with `verify_demo_mp4s.py` (`--width 1080 --height 1080 --fps 30 --min-duration 9.8` with aspect-ratio-preserved contact sheet).

<img src="./Kaveri_Monsoon_Turntable_ContactSheet.png" alt="Kaveri Roasters 10s Turntable Contact Sheet" width="100%">

- Download Video: [`Kaveri_Monsoon_10s_Turntable.mp4`](./Kaveri_Monsoon_10s_Turntable.mp4)

---

## Reproducing From Scratch
```bash
# 1. Illustrator dieline + Press-Ready PDF + UV panels
python skills/ad-packaging/scripts/build_standup_pouch_ai.py --config pouch_spec.json --out-dir ./out

# 2. Blender 3D mockup, transparent cutout & 10s turntable MP4
blender --background --python skills/ad-demo-video/scripts/render_pouch_turntable_blender.py -- \
  --front ./out/uv_front.png --back ./out/uv_back.png --out-dir ./out --stem Kaveri_Monsoon --duration 10 --fps 30 --res 1080

# 3. Photoshop multi-artboard editable .psd + live layer proof
python skills/ad-campaign/scripts/build_campaign_psd.py --config campaign_spec.json --out-dir ./out

# 4. Run full QA verification suite
python skills/art-director-studio/scripts/audit_design_fonts.py --dir ./out
python skills/art-director-studio/scripts/verify_psd_pixel_diff.py --psd ./out/Kaveri_Monsoon_Launch_Campaign.psd
python skills/art-director-studio/scripts/verify_demo_mp4s.py --dir ./out --width 1080 --height 1080 --fps 30 --min-duration 9.8 --sheet ./out/Kaveri_Monsoon_Turntable_ContactSheet.png
```

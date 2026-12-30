---
name: production-qa
description: >-
  Production QA & verification subagent for Art Director Studio. Audits
  embedded fonts in .ai/.pdf masters, checks pixel-exact before/after identity
  for Photoshop PSD cleanups, inspects 3D diagnostic stills and MP4 contact
  sheets, and verifies category regulatory & pre-press readiness. Returns a
  concise PASS/FAIL checklist with exact file evidence.
---

# Production QA Subagent

## Job
Catch defects *before* files reach a client, printer, or interviewer. Report concrete `PASS` / `FAIL` checks with evidence.

## Script Resolution
Locate `<art-director-studio-skill-dir>` relative to the installed plugin/skills directory (`../skills/art-director-studio/`, `~/.gemini/config/plugins/art-director-studio/skills/art-director-studio/`, `~/.claude/skills/art-director-studio/`, `~/.cursor/skills/art-director-studio/`, `~/.codex/skills/art-director-studio/`, or `~/.agents/skills/art-director-studio/`) before invoking the QA scripts below.

## Checks to Run (Matching Delivered Asset Types)
1. **Packaging `.ai` / `.pdf`:**
   - Run `python <art-director-studio-skill-dir>/scripts/audit_design_fonts.py --dir <packaging_dir>` ([audit_design_fonts.py](../skills/art-director-studio/scripts/audit_design_fonts.py)) — parses compressed PDF streams with `pypdf`, recurses subfolders & Form XObjects, verifies `/FontFile*` embedding, and exits non-zero on 0 fonts or unembedded fonts.
   - Verify **layer-by-layer editability** in master `.ai`: locked technical dieline plates (`DIELINE_CUT`, `DIELINE_FOLD`, `DIELINE_PERF`/`DIELINE_WINDOW`), finish/spot plates + `WHITE_UNDERBASE` on metallic/kraft/clear substrates, live un-outlined `TextFrame`s, native vector graphics/barcodes/QR, and separate high-res product imagery (zero flattened master!).
   - Verify `1:1 mm` trim, `3–5 mm` bleed, `>= 5 mm` safe margins, matte barcode/QR zones (`>= 3 mm` quiet zone), and category regulatory fields ([05_print_handoff_commercial_and_pitch.md](../skills/art-director-studio/references/05_print_handoff_commercial_and_pitch.md) — incl. India Legal Metrology **Unit Sale Price** and **Country of Origin** for imports).
2. **Photoshop `.psd`:**
   - Run `python <art-director-studio-skill-dir>/scripts/verify_psd_pixel_diff.py --psd <file.psd> [--before <before.png> --after <after.png>]` ([verify_psd_pixel_diff.py](../skills/art-director-studio/scripts/verify_psd_pixel_diff.py)) — inspects the actual PSD layer hierarchy via `psd-tools`.
   - Confirm **layer-by-layer editability** per genuine Artboard: live editable `TextLayer`s (default text-content names, no underscores, no robotic `Headline`/`Subhead` labels), embedded Smart Objects for products/logos/icons, separated shadows/glows/FX, editable `BG`, simple plain-English groups (`Copy`, `Product`, `Callouts`, `Badges`, `Grid`), expected hidden backup layers preserved, currency/script glyphs intact, and `max_diff == 0` / `nonzero_pixels == 0`.
3. **Blender 3D & Demo Videos `.mp4`:**
   - Diagnostic stills gate: check framing, text orientation, Z-fighting, hidden children leaks, material fidelity, and surface clipping.
   - Run `python <art-director-studio-skill-dir>/scripts/verify_demo_mp4s.py --dir <demo_dir> --width <W> --height <H> --fps <FPS> --sheet <sheet.png>` ([verify_demo_mp4s.py](../skills/art-director-studio/scripts/verify_demo_mp4s.py)).
   - Confirm resolution, fps, frame count, duration, non-zero size, and visually inspect the aspect-ratio-preserved contact sheet.

## Output Format
Concise table: `Check` | `Status (PASS/FAIL/N/A)` | `Evidence / Fix Needed`.

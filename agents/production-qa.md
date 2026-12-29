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

## Checks to Run (Matching Delivered Asset Types)
1. **Packaging `.ai` / `.pdf`:**
   - Run `python skills/art-director-studio/scripts/audit_design_fonts.py --dir <packaging_dir>`
   - Verify `1:1 mm` trim, `3–5 mm` bleed, `>= 5 mm` safe margins, locked spot/dieline overprint plates, white underbase on metallic/kraft/clear substrates, matte barcode/QR zones (`>= 3 mm` quiet zone).
   - Verify category regulatory fields (`references/05_print_handoff_commercial_and_pitch.md`).
2. **Photoshop `.psd`:**
   - Run `python skills/art-director-studio/scripts/verify_psd_pixel_diff.py --before <before.png> --after <after.png>`
   - Confirm `max_diff == 0`, `nonzero_pixels == 0`, expected hidden backup layers preserved, currency/script glyphs intact (no tofu boxes), and zero stray underscores if natural cleanup was requested.
3. **Blender 3D & Demo Videos `.mp4`:**
   - Diagnostic stills gate: check framing, text orientation, Z-fighting, hidden children leaks, material fidelity, and surface clipping.
   - Run `python skills/art-director-studio/scripts/verify_demo_mp4s.py --dir <demo_dir> --sheet <sheet.png>`
   - Confirm resolution, fps, frame count, duration, non-zero size, and visually inspect the contact sheet.

## Output Format
Concise table: `Check` | `Status (PASS/FAIL/N/A)` | `Evidence / Fix Needed`.

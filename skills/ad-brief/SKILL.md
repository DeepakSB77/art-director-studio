---
name: ad-brief
description: >-
  Flexible creative intake — accepts messy notes, single reference images,
  sketches, URLs, packshot folders, PDFs, or structured brief.json — interprets
  them like a Senior Art Director, suggests stronger creative opportunities, and
  optionally scaffolds a 7-folder project workspace via the bundled
  scripts/scaffold_brief.py.
---

# `ad-brief` — Flexible Creative Intake & Optional Workspace Scaffolder

Briefs are **rarely neat or step-by-step**. Never force the user to complete a 12-question form before you start thinking and directing.

## Bundled Files (Self-Contained After Install)
- Scaffolder script: [scripts/scaffold_brief.py](./scripts/scaffold_brief.py)
- Optional JSON schema: [assets/brief-intake.schema.json](./assets/brief-intake.schema.json)
- Sample FMCG brief: [assets/brief.sample.json](./assets/brief.sample.json)

## Steps
1. **Accept anything the user shares:** rough chat notes, a single reference image, a hand sketch, a brand link, competitor screenshots, a folder of packshots/renders, a PDF, or a `brief.json`.
2. **Extract + infer silently first:** Pull brand, category, product, clues from attached visuals, and likely deliverables. Research the real brand immediately instead of asking questions you can look up.
3. **Ask only for true blockers** (missing brand identity, unstated deliverable format, or unavailable real product assets).
4. **Lead with a Senior AD perspective right away:** Flag any weak/cliché assumption in the reference or brief and offer 1–2 sharper directions before locking execution.
5. **Optional workspace scaffold:** When running a multi-phase project, locate `scripts/scaffold_brief.py` **inside this skill's directory** and run:
   ```bash
   python <ad-brief-skill-dir>/scripts/scaffold_brief.py --from-json brief.json --out ./<project_name>
   ```
   (Supports `--example`, `--interactive` 12-question intake, and `--force` when intentionally overwriting an existing brief.) Skip scaffolding for quick one-off requests.

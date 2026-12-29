---
name: ad-brief
description: >-
  Flexible creative intake — accepts messy notes, single reference images,
  sketches, URLs, packshot folders, PDFs, or structured brief.json — interprets
  them like a Senior Art Director, suggests stronger creative opportunities, and
  optionally scaffolds a 7-folder project workspace via cli/scaffold_brief.py.
---

# `ad-brief` — Flexible Creative Intake & Optional Workspace Scaffolder

Briefs are **rarely neat or step-by-step**. Never force the user to complete a 12-question form before you start thinking and directing.

## Steps
1. **Accept anything the user shares:** rough chat notes, a single reference image, a hand sketch, a brand link, competitor screenshots, a folder of packshots/renders, a PDF, or a `brief.json` (optional schema: `../../agents/brief-intake.schema.json`).
2. **Extract + infer silently first:** Pull brand, category, product, clues from attached visuals, and likely deliverables. Research the real brand immediately instead of asking questions you can look up.
3. **Ask only for true blockers** (missing brand identity, unstated deliverable format, or unavailable real product assets).
4. **Lead with a Senior AD perspective right away:** Flag any weak/cliché assumption in the reference or brief and offer 1–2 sharper directions before locking execution.
5. **Optional workspace scaffold:** When running a multi-phase project, save `brief.json` and run `python cli/scaffold_brief.py --from-json brief.json --out ./<project_name>`. Skip scaffolding for quick one-off requests.

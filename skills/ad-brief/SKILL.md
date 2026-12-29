---
name: ad-brief
description: >-
  Structured 12-point creative brief intake and project workspace scaffolder.
  Turns any free-text request, PDF brief, or brief.json into a validated brief
  and standardized 7-folder Art Director Studio workspace via cli/scaffold_brief.py.
---

# `ad-brief` — Creative Intake & Workspace Scaffolder

Use this skill first whenever kicking off a new brand, packaging, campaign, photoshoot, or 3D demo assignment.

## Steps
1. Extract the 12 intake fields from the user's message, attached brief, or `brief.json` (schema: `../../agents/brief-intake.schema.json`):
   - Brand & legal entity, Category, Hero differentiator, Price tier, Audience, Positioning anchor, Sales channels, Deliverables & ratios, Existing assets (`.blend`/CAD/packshots/tokens), Regulatory region & mandatory copy, Clichés to kill, Deadline & hero priority.
2. Ask *only* for genuinely missing blockers (never interrogate the user with 12 questions when details are already provided or can be researched).
3. Write `brief.json` and run:
   ```bash
   python cli/scaffold_brief.py --from-json brief.json --out ./<project_name>
   ```
   *(Or preview with `--example`.)*
4. Hand the generated `BRIEF.md` + `brief.json` straight into `ad-research` or `art-director-agent`.

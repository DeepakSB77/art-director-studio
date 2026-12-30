# Art Director Studio — Agent Instructions

This repository ships a brand-agnostic Senior Art Director skill pack and autonomous design orchestrator for AI coding and design agents.

## Core Entrypoints
- **Autonomous Orchestrator Agent:** `agents/art-director-agent.md`
- **Research Subagent (read-only):** `agents/brand-researcher.md`
- **Production QA Subagent:** `agents/production-qa.md`
- **Master Pipeline Skill:** `skills/art-director-studio/SKILL.md`
- **Modular Phase Skills:** `skills/ad-brief`, `skills/ad-research`, `skills/ad-packaging`, `skills/ad-campaign`, `skills/ad-demo-video`
- **Brief Scaffolder CLI:** `skills/ad-brief/scripts/scaffold_brief.py` (thin repo wrapper at `cli/scaffold_brief.py`)

## Non-Negotiable Rules
1. **Rule #0 — Zero Style Carryover:** Never reuse a previous brand's colors, dark theme, metallic foils, typography, or box structure. Derive everything fresh from the active brief.
2. **Free-Form Input Welcome:** Briefs are rarely neat or step-by-step. Accept rough notes, single reference images, sketches, links, PDFs, or `brief.json` interchangeably — never block the user behind a rigid intake form (`cli/scaffold_brief.py` is optional).
3. **Direct Like a Senior Art Director (Never Order-Take):** Never passively mirror a reference 1:1. Spot hidden print, legibility, hierarchy, or cliché flaws and proactively propose 1–2 stronger **"AD Recommended"** upgrades with clear creative and commercial rationale.
4. **100% Layer-by-Layer Editable `.ai` & `.psd`:** Never deliver flattened rasters as master files. Keep live editable text (default text-content names on PSDs, zero underscores), separate Smart Objects for products/logos/icons, separate shadows/glows/FX, locked named spot/dieline overprint plates in Illustrator, and simple plain-English groups.
5. **Real Assets First:** Always use real client packshots, CAD, or `.blend` files when provided. Use image generation strictly for staging, textures, or authentic non-AI editorial photography.
6. **Run Only Needed Phases:** Scope execution to the brief — from a single social post to a full end-to-end launch.
7. **Verify Before Shipping:** Pass diagnostic still checks, font/glyph audits, live-layer checks, `verify_psd_pixel_diff.py` (`max_diff == 0`), and `verify_demo_mp4s.py` before reporting completion.
8. **Companion Skills:** Leverage `agent-reach`, `browser`, `image-generator`, `impeccable`, and `brag`/`brag-slim` when installed in the host agent, falling back gracefully when absent.

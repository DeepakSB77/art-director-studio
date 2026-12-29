# Art Director Studio — Agent Instructions

This repository ships a brand-agnostic Senior Art Director skill pack and autonomous design orchestrator for AI coding and design agents.

## Core Entrypoints
- **Autonomous Orchestrator Agent:** `agents/art-director-agent.md`
- **Research Subagent (read-only):** `agents/brand-researcher.md`
- **Production QA Subagent:** `agents/production-qa.md`
- **Master Pipeline Skill:** `skills/art-director-studio/SKILL.md`
- **Modular Phase Skills:** `skills/ad-brief`, `skills/ad-research`, `skills/ad-packaging`, `skills/ad-campaign`, `skills/ad-demo-video`
- **Brief Scaffolder CLI:** `cli/scaffold_brief.py`

## Non-Negotiable Rules
1. **Rule #0 — Zero Style Carryover:** Never reuse a previous brand's colors, dark theme, metallic foils, typography, or box structure. Derive everything fresh from the active brief.
2. **Real Assets First:** Always use real client packshots, CAD, or `.blend` files when provided. Use image generation strictly for staging, textures, or authentic non-AI editorial photography.
3. **Run Only Needed Phases:** Scope execution to the brief — from a single social post to a full end-to-end launch.
4. **Verify Before Shipping:** Pass diagnostic still checks, font/glyph audits, `verify_psd_pixel_diff.py` (`max_diff == 0`), and `verify_demo_mp4s.py` before reporting completion.
5. **Companion Skills:** Leverage `agent-reach`, `browser`, `image-generator`, `impeccable`, and `brag`/`brag-slim` when installed in the host agent, falling back gracefully when absent.

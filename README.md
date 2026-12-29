<div align="center">

<img src="assets/banner.svg" alt="Art Director Studio" width="100%">

# Art Director Studio

**Brand-agnostic Senior Art Director skill pack & autonomous design orchestrator for AI agents.**
Turn *any* brief into researched positioning, packaging dielines (`.ai`/`.pdf`), multi-ratio campaigns (`.psd`), lit 3D/photoshoot visuals, and Blender unboxing demo videos.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](./LICENSE)
[![Works with](https://img.shields.io/badge/works%20with-Antigravity%20%C2%B7%20Claude%20%C2%B7%20Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini-0F172A?style=flat-square)](./INSTALL.md)
[![Skills](https://img.shields.io/badge/skills-6%20modular-3B82F6?style=flat-square)](#modular-skills)
[![Agents](https://img.shields.io/badge/agents-3%20orchestrated-10B981?style=flat-square)](#autonomous-agents)

**[Install](#install) · [Autonomous Agent](#autonomous-agents) · [Pipeline](#the-8-phase-pipeline) · [Modular Skills](#modular-skills) · [Companion Skills](#companion-skill-orchestration) · [CLI Scaffolder](#cli-brief-scaffolder)**

</div>

---

## Why This Exists

Most AI design prompts produce generic dark-mode tech mockups, recycled fonts, AI-smoothed skin, and unprintable layouts.

**Art Director Studio** fixes that with **three non-negotiable rules**:
- **Zero Style Carryover:** Every palette, typeface, lighting rig, substrate, form factor, photo mood, and video tempo is derived **fresh from your active brand, category, price tier, and brief**.
- **Free-Form Intake + Proactive Senior AD Leadership:** Drop messy notes, a single reference image, a sketch, a URL, or a formal `brief.json` — never wait on a rigid form. The agent critiques flaws honestly and always pitches stronger **"AD Recommended"** ideas instead of passively copying references.
- **100% Layer-by-Layer Editable `.ai` & `.psd`:** No flattened master shortcuts — live editable text, embedded Smart Objects, separated shadows/glows/FX, locked named spot/dieline overprint plates, and clean natural human-style PSD layer naming (zero underscores, default text-content names, simple groups like `Cards`, `Grid`, `Dots`).

Built for **any industry**:

- **Consumer Tech / Hardware** (rigid boxes, gatefolds, metal rim-lit 3D renders)
- **FMCG / Food & Beverage** (stand-up pouches, cartons, jars, warm daylight appetite lighting)
- **Beauty / Skincare / Personal Care** (dropper boxes, glass caustics, INCI/PAO compliance)
- **Fashion / Lifestyle / Accessories** (editorial 35mm film photography, garment boxes, hangtags)
- **Health / Supplements / Ayurveda** (clinical clarity or tactile kraft, dosage hierarchy)
- **B2B / SaaS / Industrial** (structured ad/deck systems, real UI proof, web launch reels)

---

## Install

### Quickest (Skills-Only via `skills.sh`)
```bash
npx skills add DeepakSB77/art-director-studio -g
```

### Auto-Detect & Install Across All Agents
**Windows (PowerShell 5.1+):**
```powershell
git clone https://github.com/DeepakSB77/art-director-studio.git
cd art-director-studio
.\install.ps1 -DryRun   # preview
.\install.ps1           # install
```

**macOS / Linux:**
```bash
git clone https://github.com/DeepakSB77/art-director-studio.git
cd art-director-studio
bash install.sh --dry-run
bash install.sh
```

### Native Platform Plugins
- **Claude Code:** `/plugin marketplace add DeepakSB77/art-director-studio` then `/plugin install art-director-studio@art-director-studio`
- **Gemini CLI:** `gemini extensions install https://github.com/DeepakSB77/art-director-studio`
- **Antigravity:** Copy repo to `~/.gemini/config/plugins/art-director-studio/` (auto-discovered plugin with all 6 skills + 3 agents)

See [INSTALL.md](./INSTALL.md) for manual Cursor, Codex, OpenCode, and ChatGPT/Claude Web setup.

---

## Autonomous Agents

Shipped under [`agents/`](./agents/) to automate the design pipeline from a single brief or `brief.json`:

| Agent | Role | What It Does |
| :--- | :--- | :--- |
| **`art-director-agent`** | **Orchestrator** | Parses your brief, scaffolds the 7-folder workspace, enforces Rule #0, chains only the phases you need, coordinates companion skills, and pauses only at creative approval gates. |
| **`brand-researcher`** | **Read-Only Subagent** | Verifies the real company, builds the *Amplify vs Avoid* Brand Split, maps 3 competitor tiers, lists category clichés to kill, and returns verified clickable reference URLs. |
| **`production-qa`** | **QA Subagent** | Audits embedded fonts in `.ai`/`.pdf`, verifies `max_diff == 0` pixel-exact PSD cleanup, checks Blender diagnostic stills & MP4 contact sheets, and flags missing regulatory/pre-press items. |

---

## The 8-Phase Pipeline

| Phase | What Happens | Primary Output |
| :--- | :--- | :--- |
| **01 · Brand Audit** | Verify real company, audience, pricing, past unboxing & social grids | Strategic Brand Split (*Amplify* vs *Avoid*) |
| **02 · References & Positioning** | 3-tier competitor matrix, category cliché kill list, cross-category benchmarks | Annotated reference archive + 1-line positioning |
| **03 · Concepts & System** | Pitch 3 genuinely distinct routes, test SKUs/variants, lock palette & 3 type roles | Unified visual tokens + approved hero route |
| **04 · 3D Lighting & Photoshoot** | Material-accurate lighting (metal/glass/paper/food) + non-AI 35mm portrait direction | Halo-free packshots/renders + real-composited lifestyle plates |
| **05 · Packaging (`.ai`/`.pdf`)** | 6 form factors, `1:1 mm` bleed, named spot/dieline overprint plates, regulatory checks | Editable `.ai`, Press-Ready `.pdf`, mockups |
| **06 · Campaigns (`.psd`)** | Multi-ratio masters (`4:5`, `1:1`, `9:16`, `16:9`, A+), feed grids & human-style cleanup | Editable `.psd` masters + `max_diff == 0` audit |
| **07 · Demo & Launch Videos** | Blender 5.3 EEVEE unboxing/turntable `.mp4` demos, brand HUD, showreels | `1080p` H.264 `.mp4`s + contact sheet |
| **08 · QA & Pitch Defense** | Diagnostic stills, font/glyph audit, OpenCV video check, print handoff & pushback prep | Zero-defect client/printer/interview pack |

---

## Modular Skills

Use the full pipeline or invoke just the phase you need:

| Skill | Purpose |
| :--- | :--- |
| [`art-director-studio`](./skills/art-director-studio/SKILL.md) | Master 8-phase Senior Art Director pipeline + 5 deep reference guides + 3 CLI verification scripts |
| [`ad-brief`](./skills/ad-brief/SKILL.md) | 12-point structured intake & automatic 7-folder project workspace scaffolding |
| [`ad-research`](./skills/ad-research/SKILL.md) | Brand audit, *Amplify vs Avoid* split, competitive white space & cliché kill list |
| [`ad-packaging`](./skills/ad-packaging/SKILL.md) | Structural packaging across 6 form factors, regulatory checklists & Illustrator `.ai`/`.pdf` |
| [`ad-campaign`](./skills/ad-campaign/SKILL.md) | Multi-ratio social/ads/A+, 3D lighting, non-AI photoshoots & editable Photoshop `.psd` |
| [`ad-demo-video`](./skills/ad-demo-video/SKILL.md) | Blender 5.3 EEVEE unboxing/turntable `.mp4` demos & web launch routing |

---

## Companion Skill Orchestration

`art-director-agent` automatically integrates these companion skills when installed — and falls back gracefully if any aren't present:

| Companion Skill | How Art Director Studio Uses It |
| :--- | :--- |
| **`agent-reach`** | Read-only research across Instagram, LinkedIn, YouTube transcripts, Reddit, X & GitHub |
| **`browser`** | Live visual audits of brand feeds, Pinterest boards, Packaging of the World & marketplace shelves |
| **`image-generator`** | Authentic 35mm editorial lifestyle plates & environment backdrops (always compositing real product assets!) |
| **`impeccable`** | Web landing page, portfolio microsite, and UI hierarchy/typography polish |
| **`brag` / `brag-slim`** | Code-driven motion launch videos for websites, SaaS, and digital products |

---

## CLI Brief Scaffolder

Bootstrap any new project workspace in 1 second with zero external dependencies:

```bash
# Preview the sample brief (specialty coffee FMCG example)
python cli/scaffold_brief.py --example

# Scaffold a 7-folder project workspace from JSON
python cli/scaffold_brief.py --from-json examples/brief.sample.json --out ./my_campaign

# Interactive 12-point intake
python cli/scaffold_brief.py --interactive
```

### Verification Scripts Included
```bash
python skills/art-director-studio/scripts/audit_design_fonts.py --dir ./03_Packaging
python skills/art-director-studio/scripts/verify_psd_pixel_diff.py --before before.png --after after.png
python skills/art-director-studio/scripts/verify_demo_mp4s.py --dir ./03_Packaging/Demo_Videos --sheet sheet.png
```

---

## Repository Structure

```text
art-director-studio/
├── plugin.json                     # Antigravity plugin manifest
├── .claude-plugin/                 # Claude Code plugin & marketplace manifests
├── .cursor-plugin/                 # Cursor plugin manifest
├── .codex-plugin/                  # OpenAI Codex plugin manifest
├── gemini-extension.json           # Gemini CLI extension manifest
├── AGENTS.md · CLAUDE.md · GEMINI.md
├── assets/                         # logo.svg + README banner.svg
├── agents/                         # Orchestrator, researcher, QA & brief JSON schema
├── skills/                         # 6 modular skills + 5 reference guides + 3 QA scripts
├── cli/scaffold_brief.py           # Zero-dependency project workspace scaffolder
├── examples/brief.sample.json      # Category-neutral FMCG sample brief
├── install.ps1 · install.sh        # Cross-platform multi-agent installers
└── .github/workflows/validate.yml  # CI: JSON, frontmatter, links, neutrality, Python smoke tests
```

---

## License

[MIT](./LICENSE) © 2026 Deepak S Bhadgaonkar

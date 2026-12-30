<div align="center">

<img src="assets/banner.svg" alt="Art Director Studio" width="100%">

# Art Director Studio

**Brand-agnostic Senior Art Director skill pack & autonomous design orchestrator for AI agents.**
Turn *any* brief into researched positioning, packaging dielines (`.ai`/`.pdf`), multi-ratio campaigns (`.psd`), lit 3D/photoshoot visuals, and Blender unboxing demo videos.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](./LICENSE)
[![Works with](https://img.shields.io/badge/works%20with-Antigravity%20%C2%B7%20Claude%20%C2%B7%20Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini-0F172A?style=flat-square)](./INSTALL.md)
[![Skills](https://img.shields.io/badge/skills-6%20modular-3B82F6?style=flat-square)](#modular-skills)
[![Agents](https://img.shields.io/badge/agents-3%20orchestrated-10B981?style=flat-square)](#autonomous-agents)

**[Sample Case Study](#sample-case-study--kaveri-roasters) · [Install](#install) · [Autonomous Agents](#autonomous-agents) · [Pipeline](#the-8-phase-pipeline) · [Production Scripts](#working-production-generators) · [QA Checkers](#verification-scripts--ci)**

</div>

---

## Why This Exists

Most AI design prompts produce generic dark-mode tech mockups, recycled fonts, AI-smoothed skin, and unprintable layouts.

**Art Director Studio** fixes that with **three non-negotiable rules**:
- **Zero Style Carryover:** Every palette, typeface, lighting rig, substrate, form factor, photo mood, and video tempo is derived **fresh from your active brand, category, price tier, and brief**.
- **Free-Form Intake + Proactive Senior AD Leadership:** Drop messy notes, a single reference image, a sketch, a URL, or a formal `brief.json` — never wait on a rigid form. The agent critiques flaws honestly and always pitches stronger **"AD Recommended"** ideas instead of passively copying references.
- **100% Layer-by-Layer Editable `.ai` & `.psd`:** No flattened master shortcuts — live editable text, embedded Smart Objects, separated shadows/glows/FX, locked named spot/dieline overprint plates, and clean natural human-style PSD layer naming (zero underscores, default text-content names, simple plain-English groups like `Copy`, `Product`, `Callouts`, `Badges`, `Grid`).

Built for **any industry**:

- **Consumer Tech / Hardware** (rigid boxes, gatefolds, metal rim-lit 3D renders)
- **FMCG / Food & Beverage** (stand-up pouches, cartons, jars, warm daylight appetite lighting)
- **Beauty / Skincare / Personal Care** (dropper boxes, glass caustics, INCI/PAO compliance)
- **Fashion / Lifestyle / Accessories** (editorial 35mm film photography, garment boxes, hangtags)
- **Health / Supplements / Ayurveda** (clinical clarity or tactile kraft, dosage hierarchy)
- **B2B / SaaS / Industrial** (structured ad/deck systems, real UI proof, web launch reels)

---

## Sample Case Study — Kaveri Roasters

Generated end-to-end from [`examples/brief.sample.json`](./examples/brief.sample.json) (*Monsoon Malabar Whole Bean — 250g Reserve*, fictional demo brand) using the **real Illustrator `.jsx`, Photoshop `.jsx`, and Blender 5.3 `.py` scripts bundled in this repo** — zero recycled tech styling: warm unbleached parchment `#F0E9DC`, deep monsoon slate `#1D3539`, roasted terracotta `#B85A34`, and brass foil rules `#C99A5B`.

| Stand-Up Pouch Dieline (`1:1 mm` `.ai`/`.pdf`) | 3D Studio Mockup (`Blender 5.3 EEVEE`) |
| :---: | :---: |
| <img src="examples/kaveri-roasters-case-study/Kaveri_Monsoon_250g_StandUp_Pouch_Dieline_Sheet.png" alt="Kaveri Roasters Dieline Sheet" width="100%"> | <img src="examples/kaveri-roasters-case-study/Kaveri_Monsoon_3D_Pouch_Mockup.png" alt="Kaveri Roasters 3D Pouch Mockup" width="82%"> |
| **6/6 fonts embedded** · India Legal Metrology (MRP `₹699`, **Unit Sale Price `₹2.80 / g`**, **Country of Origin: India**), FSSAI Veg mark, vector QR & EAN-13 | Curved gusseted Doypack, side heat-seals, zipper rib, brass degassing valve, matte cotton-paper micro-bump, warm coastal daylight |

### Editable Multi-Artboard PSD & Layer Tree Proof (`psd-tools`)
<img src="examples/kaveri-roasters-case-study/Kaveri_Monsoon_Launch_Campaign_PSD_Layers_Showcase.png" alt="Kaveri Roasters Editable PSD Proof" width="100%">

### 10-Second 360° Product Turntable (`1080×1080 @ 30fps`, H.264 `.mp4`)
<img src="examples/kaveri-roasters-case-study/Kaveri_Monsoon_Turntable_ContactSheet.png" alt="Kaveri Roasters 10s Turntable Contact Sheet" width="100%">

👉 Explore & download all editable masters ([`.ai`](./examples/kaveri-roasters-case-study/Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.ai) · [`.pdf`](./examples/kaveri-roasters-case-study/Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.pdf) · [`.psd`](./examples/kaveri-roasters-case-study/Kaveri_Monsoon_Launch_Campaign.psd) · [`.mp4`](./examples/kaveri-roasters-case-study/Kaveri_Monsoon_10s_Turntable.mp4)) in [`examples/kaveri-roasters-case-study/`](./examples/kaveri-roasters-case-study/README.md).

---

## Install

### Quickest (Skills-Only via `skills.sh`)
```bash
npx skills add DeepakSB77/art-director-studio -g
```
All executable scripts (scaffolder, Illustrator/Photoshop `.jsx`, Blender `.py`, and QA checkers) live **directly inside `skills/`**, so every skill remains self-contained after global install.

### Auto-Detect & Install Across All Agents
Both installers support piped dry-run preview without downloading/writing and **never delete existing folders silently** — updates back up existing copies safely into `~/.art-director-studio-backups/<timestamp>/` (outside scanned `skills/` and `plugins/` directories).

**Windows (PowerShell 5.1+):**
```powershell
# Remote dry-run preview (passes -DryRun — downloads & writes nothing)
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/DeepakSB77/art-director-studio/main/install.ps1))) -DryRun

# Or from a local clone
git clone https://github.com/DeepakSB77/art-director-studio.git
cd art-director-studio
.\install.ps1 -DryRun
.\install.ps1 -Force
```

**macOS / Linux:**
```bash
# Remote dry-run preview (downloads & writes nothing)
curl -fsSL https://raw.githubusercontent.com/DeepakSB77/art-director-studio/main/install.sh | bash -s -- --dry-run

# Or from a local clone
git clone https://github.com/DeepakSB77/art-director-studio.git
cd art-director-studio
bash install.sh --dry-run
bash install.sh --force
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
| **`production-qa`** | **QA Subagent** | Audits embedded fonts in `.ai`/`.pdf` (`pypdf`), inspects PSD layer/naming/visibility (`psd-tools`) + `max_diff == 0` pixel diffs, checks Blender diagnostic stills & MP4 specs/contact sheets, and verifies regulatory readiness. |

---

## The 8-Phase Pipeline

| Phase | What Happens | Primary Output |
| :--- | :--- | :--- |
| **01 · Brand Audit** | Verify real company, audience, pricing, past unboxing & social grids | Strategic Brand Split (*Amplify* vs *Avoid*) |
| **02 · References & Positioning** | 3-tier competitor matrix, category cliché kill list, cross-category benchmarks | Annotated reference archive + 1-line positioning |
| **03 · Concepts & System** | Pitch 3 genuinely distinct routes, test SKUs/variants, lock palette & 3 type roles | Unified visual tokens + approved hero route |
| **04 · 3D Lighting & Photoshoot** | Material-accurate lighting (metal/glass/paper/food) + non-AI 35mm portrait direction | Halo-free packshots/renders + real-composited lifestyle plates |
| **05 · Packaging (`.ai`/`.pdf`)** | 6 form factors, `1:1 mm` bleed, named spot/dieline overprint plates, regulatory checks | Editable `.ai`, Press-Ready `.pdf`, mockups |
| **06 · Campaigns (`.psd`)** | Multi-ratio masters (`4:5`, `1:1`, `9:16`, `16:9`, A+), feed grids & human-style cleanup | Editable `.psd` masters + layer/diff audit |
| **07 · Demo & Launch Videos** | Blender 5.3 EEVEE unboxing/turntable `.mp4` demos, brand HUD, showreels | `1080p` H.264 `.mp4`s + contact sheet |
| **08 · QA & Pitch Defense** | Diagnostic stills, font/glyph audit, OpenCV video check, print handoff & pushback prep | Zero-defect client/printer/interview pack |

---

## Modular Skills

Use the full pipeline or invoke just the phase you need:

| Skill | Purpose |
| :--- | :--- |
| [`art-director-studio`](./skills/art-director-studio/SKILL.md) | Master 8-phase Senior Art Director pipeline + 5 deep reference guides + 3 upgraded QA scripts |
| [`ad-brief`](./skills/ad-brief/SKILL.md) | Flexible intake + self-contained hardened 12-question scaffolder (`scripts/scaffold_brief.py`) |
| [`ad-research`](./skills/ad-research/SKILL.md) | Brand audit, *Amplify vs Avoid* split, competitive white space & cliché kill list |
| [`ad-packaging`](./skills/ad-packaging/SKILL.md) | Structural packaging, regulatory checklists & Illustrator `.ai`/`.pdf` generator scripts |
| [`ad-campaign`](./skills/ad-campaign/SKILL.md) | Multi-ratio social/ads/A+, 3D lighting, photoshoots & Photoshop `.psd` generator scripts |
| [`ad-demo-video`](./skills/ad-demo-video/SKILL.md) | Blender 5.3 EEVEE 3D stand-up pouch turntable/mockup renderer & web launch routing |

---

## Working Production Generators

| Format | Script | Output |
| :--- | :--- | :--- |
| **Stand-Up Pouch (`.ai`/`.pdf`)** | [`skills/ad-packaging/scripts/build_standup_pouch_ai.py`](./skills/ad-packaging/scripts/build_standup_pouch_ai.py) + [`standup_pouch_dieline.jsx`](./skills/ad-packaging/scripts/standup_pouch_dieline.jsx) | Multi-layer `1:1 mm` `.ai`, press `.pdf` (embedded fonts), preview PNG, clean front/back UV textures |
| **Multi-Artboard Campaign (`.psd`)** | [`skills/ad-campaign/scripts/build_campaign_psd.py`](./skills/ad-campaign/scripts/build_campaign_psd.py) + [`multi_artboard_campaign.jsx`](./skills/ad-campaign/scripts/multi_artboard_campaign.jsx) | Genuine editable multi-artboard `.psd` (live text, Smart Objects, zero underscores), PNG exports & live layer-tree proof |
| **3D Pouch Mockup & Turntable (`.mp4`)** | [`skills/ad-demo-video/scripts/render_pouch_turntable_blender.py`](./skills/ad-demo-video/scripts/render_pouch_turntable_blender.py) | Diagnostic stills, `4:5` hero studio mockup PNG, transparent cutout PNG, 10s `30fps` H.264 `.mp4` |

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

Bootstrap any new project workspace in 1 second with **zero external dependencies** (Python 3.9+ stdlib only):

```bash
# Canonical installed-skill path (also wrapped at cli/scaffold_brief.py)
python skills/ad-brief/scripts/scaffold_brief.py --example
python skills/ad-brief/scripts/scaffold_brief.py --from-json examples/brief.sample.json --out ./my_campaign
python skills/ad-brief/scripts/scaffold_brief.py --interactive   # true 12-question intake
```

Guards enforced automatically: path-traversal rejection (`..`, `/`, leading `.`), strict `category` enum check, strict `list[str]` validation on `deliverables`/arrays, and non-destructive overwrite protection (`--force` required to replace an existing brief).

---

## Verification Scripts & CI

Install QA dependencies once:
```bash
pip install -r requirements.txt
```

```bash
# Recursive pypdf font stream parser + /FontFile* embedding proof (exits 1 on 0 fonts / unembedded)
python skills/art-director-studio/scripts/audit_design_fonts.py --dir ./examples/kaveri-roasters-case-study

# psd-tools live layer/naming/visibility inspection + optional PNG max_diff == 0 assertion
python skills/art-director-studio/scripts/verify_psd_pixel_diff.py --psd ./examples/kaveri-roasters-case-study/Kaveri_Monsoon_Launch_Campaign.psd

# OpenCV MP4 container/spec assertions + aspect-ratio-preserved contact sheet (never squashes 9:16/1:1)
python skills/art-director-studio/scripts/verify_demo_mp4s.py --dir ./examples/kaveri-roasters-case-study --width 1080 --height 1080 --fps 30 --min-duration 9.8 --sheet sheet.png

# Full functional & edge-case test suite (also runs on every push/PR in GitHub Actions)
python tests/test_suite.py
```

---

## Repository Structure

```text
art-director-studio/
├── plugin.json                         # Antigravity plugin manifest
├── .claude-plugin/ · .cursor-plugin/ · .codex-plugin/ · gemini-extension.json
├── AGENTS.md · CLAUDE.md · GEMINI.md
├── requirements.txt                    # pypdf, psd-tools, Pillow, numpy, opencv-python-headless
├── assets/                             # logo.svg + README banner.svg
├── agents/                             # Orchestrator, researcher, QA & brief JSON schema
├── skills/
│   ├── art-director-studio/            # Master pipeline + 5 guides + 3 upgraded QA scripts
│   ├── ad-brief/                       # Self-contained scaffolder + bundled schema & sample JSON
│   ├── ad-research/                    # Brand audit & competitive research skill
│   ├── ad-packaging/                   # Packaging skill + Illustrator .jsx / .py generator
│   ├── ad-campaign/                    # Campaign skill + Photoshop .jsx / .py generator
│   └── ad-demo-video/                  # Demo video skill + Blender 5.3 .py turntable renderer
├── cli/scaffold_brief.py               # Thin repo-root wrapper -> skills/ad-brief/scripts/scaffold_brief.py
├── examples/
│   ├── brief.sample.json               # Category-neutral FMCG sample brief
│   ├── modular-moire-sleeve-note.md    # Optional kinetic barrier-grid sleeve geometry note
│   └── kaveri-roasters-case-study/     # Full end-to-end sample (.ai, .pdf, .psd, .mp4, previews)
├── tests/test_suite.py                 # Scaffolder, installer & QA checker automated tests
├── install.ps1 · install.sh            # Safe, piped-ready multi-agent installers with backups
└── .github/workflows/validate.yml      # CI: JSON, links, neutrality, py_compile & full test suite
```

---

## License

[MIT](./LICENSE) © 2026 Deepak S Bhadgaonkar

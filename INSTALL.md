# Installation Guide — Art Director Studio

Works across **Antigravity, Claude Code, Cursor, OpenAI Codex, Gemini CLI, OpenCode, and `skills.sh`** — plus manual copy-paste into ChatGPT Custom GPTs, Claude Projects, or Gemini Gems.

---

## 1. Quickest: Skills-Only (`npx skills add`)
Installs all 6 modular skills globally for supported agents:

```bash
npx skills add DeepakSB77/art-director-studio -g
```

---

## 2. Automated Multi-Agent Installer (Auto-Detects Your Installed Agents)

Preview changes first with dry-run, then run for real:

### Windows (PowerShell 5.1+)
```powershell
# Preview
irm https://raw.githubusercontent.com/DeepakSB77/art-director-studio/main/install.ps1 | iex

# Or from a local clone with -DryRun
git clone https://github.com/DeepakSB77/art-director-studio.git
cd art-director-studio
.\install.ps1 -DryRun
.\install.ps1
```

### macOS / Linux (Bash)
```bash
git clone https://github.com/DeepakSB77/art-director-studio.git
cd art-director-studio
bash install.sh --dry-run
bash install.sh
```

Detects and installs cleanly to:
- **Antigravity:** `~/.gemini/config/plugins/art-director-studio/` (full plugin: skills + agents + manifest)
- **Claude Code:** `~/.claude/skills/` + `~/.claude/agents/`
- **Cursor:** `~/.cursor/skills/` + `~/.cursor/rules/` (optional)
- **OpenAI Codex:** `~/.codex/skills/`
- **Generic Agent Skills (`skills.sh`):** `~/.agents/skills/`

---

## 3. Native Platform Installs

### Claude Code Plugin Marketplace
```text
/plugin marketplace add DeepakSB77/art-director-studio
/plugin install art-director-studio@art-director-studio
```

### Gemini CLI Extension
```bash
gemini extensions install https://github.com/DeepakSB77/art-director-studio
```

### Antigravity (Manual Local Plugin)
Clone or copy the repo folder into:
- **macOS/Linux:** `~/.gemini/config/plugins/art-director-studio/`
- **Windows:** `%USERPROFILE%\.gemini\config\plugins\art-director-studio\`

Then manage or toggle it from **Plugins → Art Director Studio** in Antigravity.

---

## 4. Recommended Companion Skills (Optional Power-Ups)

The `art-director-agent` orchestrator automatically uses these companion skills when installed, and falls back gracefully if any are missing:
- **`agent-reach`** — read-only research across Instagram, LinkedIn, YouTube transcripts, Reddit, X, GitHub
- **`browser`** — visual auditing of live brand feeds, Pinterest boards, and Packaging of the World
- **`image-generator`** — authentic 35mm editorial photography & studio scene plates
- **`impeccable`** — landing page / UI hierarchy, typography, and polish audits
- **`brag` / `brag-slim`** — code-driven launch videos for websites and digital products

---

## 5. ChatGPT / Claude Web / Gemini Gems (Manual Paste)
Open `skills/art-director-studio/SKILL.md` (plus any `references/*.md` guide you need) and paste it into your Custom GPT Instructions, Claude Project Knowledge, or Gemini Gem instructions.

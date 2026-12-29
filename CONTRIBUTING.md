# Contributing to Art Director Studio

Contributions that keep the pipeline **brand-agnostic, modular, and production-verified** are welcome!

## Guidelines
1. **Zero Brand Lock-In:** Never hard-code one brand's palette, font stack, dark theme, or product silhouette as a default inside `skills/` or `agents/`. Keep examples clearly labeled as illustrations.
2. **Valid Frontmatter:** Every `skills/*/SKILL.md` and `agents/*.md` must start with valid YAML frontmatter containing `name` and `description`.
3. **Zero Broken Links:** Verify all relative links inside Markdown files resolve cleanly.
4. **Python Compatibility:** Keep CLI and verification scripts dependency-light (prefer stdlib, plus `Pillow`/`numpy`/`opencv-python` only where image/video inspection requires them).
5. **Run CI Checks Locally Before Opening a PR:**
   - Parse every `.json` file
   - Run `python -m py_compile` on every `.py` script
   - Run `python cli/scaffold_brief.py --from-json examples/brief.sample.json --out /tmp/test-brief`

## Ideas for Contributions
- Additional packaging form-factor dieline generators (folding carton, stand-up pouch, bottle wrap)
- Regional regulatory checklists (EU/UK, US FDA/FTC, GCC, APAC)
- Additional lighting presets for glass, ceramics, textiles, and food
- Automated ExtendScript verification helpers for Illustrator and Photoshop

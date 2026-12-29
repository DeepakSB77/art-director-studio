"""Scaffold a standardized 7-folder Art Director Studio workspace from a brief.json.

Zero external dependencies (Python 3.9+ stdlib only).

Usage:
  python cli/scaffold_brief.py --from-json examples/brief.sample.json --out ./my_project
  python cli/scaffold_brief.py --example
  python cli/scaffold_brief.py --interactive --out ./my_project
"""
import argparse
import json
import re
import sys
from pathlib import Path

WORKSPACE_FOLDERS = [
    "00_Brief_And_Research",
    "01_References_Archive/01_brand_audit",
    "01_References_Archive/02_packaging_references",
    "01_References_Archive/03_social_references",
    "01_References_Archive/04_sku_variants",
    "01_References_Archive/05_final_showcases",
    "02_3D_And_Photos",
    "03_Packaging/Demo_Videos",
    "04_Campaign_And_Social/assets",
    "04_Campaign_And_Social/output",
    "04_Campaign_And_Social/gridviews",
    "05_Scripts_And_Backups",
    "06_Presentation_And_Pitch",
]

REQUIRED_KEYS = ["project_name", "brand_name", "category", "product_name", "deliverables"]


def slugify(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip()).strip("_")
    return s or "Design_Project"


def render_brief_md(b: dict) -> str:
    ea = b.get("existing_assets") or {}
    def fmt_list(v):
        if not v:
            return "_TBD_"
        return ", ".join(str(x) for x in v)

    lines = [
        f"# {b['brand_name']} — {b['product_name']} Creative Brief",
        "",
        f"> **Category:** `{b['category']}`  ",
        f"> **Project Folder:** `{b['project_name']}`  ",
        f"> **Rule #0:** Zero style carryover — derive palette, typography, lighting, substrates, packaging mechanics, and motion rhythm fresh from this brief.",
        "",
        "## 12-Point Intake",
        f"1. **Brand & Legal Entity:** {b['brand_name']}",
        f"2. **Product / Campaign Hero:** {b['product_name']}",
        f"3. **Hero Differentiator:** {b.get('hero_differentiator') or '_TBD_'}",
        f"4. **Price Point & Tier:** {b.get('price_tier') or '_TBD_'}",
        f"5. **Target Audience & Context:** {b.get('target_audience') or '_TBD_'}",
        f"6. **1-Line Positioning Anchor:** {b.get('positioning_anchor') or '_To be locked after research_'}",
        f"7. **Sales Channels:** {fmt_list(b.get('sales_channels'))}",
        f"8. **Deliverables:** {fmt_list(b.get('deliverables'))}",
        f"9. **Aspect Ratios:** {fmt_list(b.get('aspect_ratios'))}",
        f"10. **Packaging Form Factor:** {b.get('packaging_form_factor') or '_TBD_'}",
        f"11. **Regulatory Region:** {b.get('regulatory_region') or '_Verify local requirements before press_'}",
        f"12. **Priority Hero & Deadline:** {b.get('priority_hero') or '_TBD_'} | {b.get('deadline') or '_TBD_'}",
        "",
        "## Existing Assets & Constraints",
        f"- **Website:** {ea.get('website') or '_None supplied_'}",
        f"- **Social URLs:** {fmt_list(ea.get('social_urls'))}",
        f"- **Brand Colors:** {fmt_list(ea.get('brand_colors'))}",
        f"- **Fonts:** {fmt_list(ea.get('fonts'))}",
        f"- **Product / CAD / Packshot Files:** {fmt_list(ea.get('product_files'))}",
        f"- **Notes:** {ea.get('notes') or '_None_'}",
        "",
        "## Mandatory Copy & Legal Items",
    ]
    for item in b.get("mandatory_copy") or ["_TBD_"]:
        lines.append(f"- {item}")

    lines.append("")
    lines.append("## Category Clichés to Kill")
    for item in b.get("cliches_to_kill") or ["_To be finalized in Phase 2 research_"]:
        lines.append(f"- {item}")

    lines += [
        "",
        "## Ready-to-Run Agent Prompt",
        "```text",
        f"Use art-director-agent with brief.json in this workspace to execute: {fmt_list(b.get('deliverables'))}.",
        "Start with Phase 1–2 brand audit, strategic split (Amplify vs Avoid), 3-tier competitive matrix,",
        "and cliché kill list, then pitch 3 distinct creative routes before producing final assets.",
        "```",
        "",
    ]
    return "\n".join(lines)


def interactive_intake() -> dict:
    def ask(label: str, default: str = "") -> str:
        prompt = f"{label} [{default}]: " if default else f"{label}: "
        val = input(prompt).strip()
        return val or default

    brand = ask("Brand & legal entity")
    product = ask("Product / campaign name")
    cat = ask("Category (consumer-tech/fmcg-food-beverage/beauty-skincare-wellness/fashion-lifestyle/health-supplements/b2b-saas-industrial/other)", "other")
    deliv = ask("Deliverables (comma-separated)", "packaging, social-carousel, 3d-unboxing-video")
    return {
        "project_name": slugify(f"{brand}_{product}"),
        "brand_name": brand,
        "category": cat,
        "product_name": product,
        "hero_differentiator": ask("Hero differentiator"),
        "price_tier": ask("Price point & tier"),
        "target_audience": ask("Target audience & moment"),
        "sales_channels": [x.strip() for x in ask("Sales channels (comma-separated)", "D2C, Retail").split(",") if x.strip()],
        "deliverables": [x.strip() for x in deliv.split(",") if x.strip()],
        "aspect_ratios": [x.strip() for x in ask("Aspect ratios (comma-separated)", "4:5, 16:9").split(",") if x.strip()],
        "regulatory_region": ask("Regulatory region", "India Legal Metrology"),
    }


def main():
    ap = argparse.ArgumentParser(description="Scaffold a standardized Art Director Studio project folder.")
    ap.add_argument("--from-json", default="", help="Path to a brief JSON file.")
    ap.add_argument("--out", default="", help="Target output directory (defaults to ./<project_name>).")
    ap.add_argument("--interactive", action="store_true", help="Run interactive 12-point intake prompts.")
    ap.add_argument("--example", action="store_true", help="Print a sample brief.json to stdout and exit.")
    args = ap.parse_args()

    if args.example:
        sample = Path(__file__).resolve().parent.parent / "examples" / "brief.sample.json"
        print(sample.read_text(encoding="utf-8"))
        return

    if args.interactive:
        brief = interactive_intake()
    elif args.from_json:
        jp = Path(args.from_json)
        if not jp.exists():
            print(f"ERROR: Brief JSON not found: {jp}", file=sys.stderr)
            sys.exit(2)
        brief = json.loads(jp.read_text(encoding="utf-8"))
    else:
        ap.error("Specify --from-json <path>, --interactive, or --example")
        return

    missing = [k for k in REQUIRED_KEYS if not brief.get(k)]
    if missing:
        print(f"ERROR: Missing required brief fields: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    target = Path(args.out) if args.out else Path.cwd() / slugify(brief["project_name"])
    for rel in WORKSPACE_FOLDERS:
        (target / rel).mkdir(parents=True, exist_ok=True)

    (target / "00_Brief_And_Research" / "brief.json").write_text(
        json.dumps(brief, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (target / "00_Brief_And_Research" / "BRIEF.md").write_text(
        render_brief_md(brief), encoding="utf-8"
    )
    print(f"OK SCAFFOLDED: {target.resolve()}")
    print(f"  Folders created: {len(WORKSPACE_FOLDERS)}")
    print(f"  Brief written  : {(target / '00_Brief_And_Research' / 'BRIEF.md').resolve()}")


if __name__ == "__main__":
    main()

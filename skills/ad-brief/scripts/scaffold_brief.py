"""Scaffold a standardized 7-folder Art Director Studio workspace from a brief.json.

Zero external dependencies (Python 3.9+ stdlib only).

Usage:
  python scaffold_brief.py --from-json ./brief.json --out ./my_project
  python scaffold_brief.py --example
  python scaffold_brief.py --interactive --out ./my_project
"""
from __future__ import annotations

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
    "04_Campaign_And_Social/exports",
    "04_Campaign_And_Social/gridviews",
    "05_Scripts_And_Backups",
    "06_Presentation_And_Pitch",
]

ALLOWED_CATEGORIES = (
    "consumer-tech",
    "fmcg-food-beverage",
    "beauty-skincare-wellness",
    "fashion-lifestyle",
    "health-supplements",
    "b2b-saas-industrial",
    "other",
)

REQUIRED_STR_KEYS = ("project_name", "brand_name", "category", "product_name")
OPTIONAL_STR_KEYS = (
    "hero_differentiator",
    "price_tier",
    "target_audience",
    "positioning_anchor",
    "packaging_form_factor",
    "regulatory_region",
    "priority_hero",
    "deadline",
)
OPTIONAL_LIST_STR_KEYS = (
    "sales_channels",
    "aspect_ratios",
    "mandatory_copy",
    "cliches_to_kill",
)
EXISTING_ASSET_STR_KEYS = ("website", "notes")
EXISTING_ASSET_LIST_STR_KEYS = ("social_urls", "brand_colors", "fonts", "product_files")


def validate_project_name(raw: object) -> str:
    """Reject traversal tokens, path separators, leading dots, and empty names."""
    if not isinstance(raw, str):
        raise ValueError("Field 'project_name' must be a non-empty string.")
    name = raw.strip()
    if not name:
        raise ValueError("Field 'project_name' must be a non-empty string.")
    if name in (".", "..") or name.startswith("."):
        raise ValueError(f"Invalid 'project_name' ({raw!r}): cannot be '.'/'..' or start with '.'.")
    if any(tok in name for tok in ("..", "/", "\\", ":", "\x00")):
        raise ValueError(
            f"Invalid 'project_name' ({raw!r}): path separators, '..', ':', and NUL are forbidden."
        )
    return name


def slugify(name: str) -> str:
    """Convert a validated name into a safe single-segment folder name."""
    s = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip()).strip("._-")
    if not s or s in (".", ".."):
        raise ValueError(f"Invalid folder name derived from {name!r}.")
    return s


def _check_str_list(obj: dict, key: str, required: bool = False) -> None:
    if key not in obj or obj[key] is None:
        if required:
            raise ValueError(f"Missing required field '{key}' (must be a non-empty array of strings).")
        return
    val = obj[key]
    if not isinstance(val, list):
        raise ValueError(
            f"Field '{key}' must be an array of strings, got {type(val).__name__} ({val!r})."
        )
    if required and len(val) == 0:
        raise ValueError(f"Field '{key}' must be a non-empty array of strings.")
    for idx, item in enumerate(val):
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"Field '{key}[{idx}]' must be a non-empty string, got {item!r}.")


def validate_brief(brief: object) -> dict:
    """Validate brief fields strictly against agents/brief-intake.schema.json."""
    if not isinstance(brief, dict):
        raise ValueError(f"Brief JSON root must be an object, got {type(brief).__name__}.")

    for key in REQUIRED_STR_KEYS:
        val = brief.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Missing or invalid required string field '{key}'.")

    validate_project_name(brief["project_name"])

    if brief["category"] not in ALLOWED_CATEGORIES:
        raise ValueError(
            f"Invalid 'category' ({brief['category']!r}). "
            f"Allowed values: {', '.join(ALLOWED_CATEGORIES)}."
        )

    _check_str_list(brief, "deliverables", required=True)

    for key in OPTIONAL_STR_KEYS:
        val = brief.get(key)
        if val is not None and not isinstance(val, str):
            raise ValueError(f"Field '{key}' must be a string, got {type(val).__name__}.")

    for key in OPTIONAL_LIST_STR_KEYS:
        _check_str_list(brief, key, required=False)

    ea = brief.get("existing_assets")
    if ea is not None:
        if not isinstance(ea, dict):
            raise ValueError(f"Field 'existing_assets' must be an object, got {type(ea).__name__}.")
        for key in EXISTING_ASSET_STR_KEYS:
            val = ea.get(key)
            if val is not None and not isinstance(val, str):
                raise ValueError(
                    f"Field 'existing_assets.{key}' must be a string, got {type(val).__name__}."
                )
        for key in EXISTING_ASSET_LIST_STR_KEYS:
            _check_str_list(ea, key, required=False)

    return brief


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
        f"2. **Category:** {b['category']}",
        f"3. **Product / Campaign Hero:** {b['product_name']}",
        f"4. **Hero Differentiator:** {b.get('hero_differentiator') or '_TBD_'}",
        f"5. **Price Point & Tier:** {b.get('price_tier') or '_TBD_'}",
        f"6. **Target Audience & Context:** {b.get('target_audience') or '_TBD_'}",
        f"7. **1-Line Positioning Anchor:** {b.get('positioning_anchor') or '_To be locked after research_'}",
        f"8. **Sales Channels:** {fmt_list(b.get('sales_channels'))}",
        f"9. **Deliverables:** {fmt_list(b.get('deliverables'))}",
        f"10. **Aspect Ratios / Form Factor:** {fmt_list(b.get('aspect_ratios'))} | {b.get('packaging_form_factor') or '_TBD_'}",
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


def _split_csv(raw: str) -> list[str]:
    return [x.strip() for x in raw.split(",") if x.strip()]


def interactive_intake() -> dict:
    """Run a true 12-question intake matching the 12-point brief framework."""
    def ask(label: str, default: str = "") -> str:
        prompt = f"{label} [{default}]: " if default else f"{label}: "
        print(prompt, end="", flush=True)
        val = sys.stdin.readline().strip()
        return val or default

    brand = ask("[1/12] Brand & legal entity")
    cat = ask(f"[2/12] Category ({'/'.join(ALLOWED_CATEGORIES)})", "other")
    product = ask("[3/12] Product / campaign hero")
    diff = ask("[4/12] Hero differentiator")
    price = ask("[5/12] Price point & tier")
    audience = ask("[6/12] Target audience & context")
    anchor = ask("[7/12] 1-line positioning anchor")
    channels = _split_csv(ask("[8/12] Sales channels (comma-separated)", "D2C, Retail"))
    deliv = _split_csv(
        ask("[9/12] Deliverables (comma-separated)", "packaging, social-carousel, 3d-turntable-video")
    )
    ratios = _split_csv(ask("[10/12] Aspect ratios (comma-separated)", "4:5, 1:1, 16:9"))
    reg = ask("[11/12] Regulatory region", "India Legal Metrology")
    priority_raw = ask("[12/12] Priority hero & deadline (format: hero | deadline)", "Hero SKU | 7 days")

    if "|" in priority_raw:
        priority_hero, deadline = (p.strip() for p in priority_raw.split("|", 1))
    else:
        priority_hero, deadline = priority_raw.strip(), ""

    return {
        "project_name": slugify(f"{brand}_{product}"),
        "brand_name": brand,
        "category": cat,
        "product_name": product,
        "hero_differentiator": diff,
        "price_tier": price,
        "target_audience": audience,
        "positioning_anchor": anchor,
        "sales_channels": channels,
        "deliverables": deliv,
        "aspect_ratios": ratios,
        "regulatory_region": reg,
        "priority_hero": priority_hero,
        "deadline": deadline,
    }


def _find_sample_brief() -> Path:
    here = Path(__file__).resolve().parent
    candidates = [
        here.parent / "assets" / "brief.sample.json",
        here.parent.parent.parent / "examples" / "brief.sample.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError("Could not locate brief.sample.json in bundled assets/ or repo examples/.")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Scaffold a standardized Art Director Studio project folder.")
    ap.add_argument("--from-json", default="", help="Path to a brief JSON file.")
    ap.add_argument("--out", default="", help="Target output directory (defaults to ./<project_name>).")
    ap.add_argument("--interactive", action="store_true", help="Run interactive 12-point intake prompts.")
    ap.add_argument("--example", action="store_true", help="Print a sample brief.json to stdout and exit.")
    ap.add_argument("--force", action="store_true", help="Allow overwriting an existing brief.json / BRIEF.md.")
    args = ap.parse_args(argv)

    if args.example:
        print(_find_sample_brief().read_text(encoding="utf-8"))
        return

    if args.interactive:
        brief = interactive_intake()
    elif args.from_json:
        jp = Path(args.from_json)
        if not jp.exists():
            print(f"ERROR: Brief JSON not found: {jp}", file=sys.stderr)
            sys.exit(2)
        try:
            brief = json.loads(jp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"ERROR: Invalid JSON in {jp}: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        ap.error("Specify --from-json <path>, --interactive, or --example")
        return

    try:
        validate_brief(brief)
        slug = slugify(brief["project_name"])
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.out:
        target = Path(args.out).resolve()
    else:
        base = Path.cwd().resolve()
        target = (base / slug).resolve()
        if target.parent != base:
            print(
                f"ERROR: Refusing to create workspace outside {base}: {target}",
                file=sys.stderr,
            )
            sys.exit(1)

    brief_dir = target / "00_Brief_And_Research"
    brief_json_path = brief_dir / "brief.json"
    brief_md_path = brief_dir / "BRIEF.md"

    existing = [p for p in (brief_json_path, brief_md_path) if p.exists()]
    if existing and not args.force:
        names = ", ".join(p.name for p in existing)
        print(
            f"ERROR: Refusing to overwrite existing brief file(s) ({names}) in {brief_dir}. "
            "Pass --force to overwrite.",
            file=sys.stderr,
        )
        sys.exit(1)

    for rel in WORKSPACE_FOLDERS:
        (target / rel).mkdir(parents=True, exist_ok=True)

    brief_json_path.write_text(
        json.dumps(brief, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    brief_md_path.write_text(render_brief_md(brief), encoding="utf-8")
    print(f"OK SCAFFOLDED: {target}")
    print(f"  Folders created: {len(WORKSPACE_FOLDERS)}")
    print(f"  Brief written  : {brief_md_path}")


if __name__ == "__main__":
    main()

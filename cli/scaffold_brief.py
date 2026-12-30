"""Thin CLI wrapper delegating to skills/ad-brief/scripts/scaffold_brief.py.

Kept at cli/scaffold_brief.py for convenient repo-root invocation while the
canonical self-contained script ships inside skills/ad-brief/scripts/.
"""
from pathlib import Path
import runpy
import sys

CANONICAL = (
    Path(__file__).resolve().parent.parent
    / "skills"
    / "ad-brief"
    / "scripts"
    / "scaffold_brief.py"
)

if __name__ == "__main__":
    if not CANONICAL.exists():
        print(f"ERROR: Missing canonical scaffolder at {CANONICAL}", file=sys.stderr)
        sys.exit(2)
    runpy.run_path(str(CANONICAL), run_name="__main__")

"""Audit exact embedded font names inside .ai and .pdf packaging/design masters.

Usage:
  python audit_design_fonts.py --dir "D:\\path\\to\\Packaging"
"""
import argparse
import glob
import os
import re
import sys
from pathlib import Path


def scan_folder(folder: Path):
    fonts = set()
    files = []
    for ext in ("*.ai", "*.pdf"):
        files.extend(glob.glob(str(folder / ext)))
    if not files:
        return None
    for p in sorted(files):
        data = Path(p).read_bytes()
        for m in re.findall(rb"/(?:BaseFont|FontName)\s*/([A-Za-z0-9_+.\-]+)", data):
            name = m.decode("ascii", "ignore")
            if "+" in name:
                name = name.split("+", 1)[1]
            fonts.add(name)
    return sorted(fonts)


def main():
    ap = argparse.ArgumentParser(description="Extract /BaseFont and /FontName entries from .ai and .pdf files.")
    ap.add_argument("--dir", required=True, help="Root folder containing .ai/.pdf files or edition subfolders.")
    args = ap.parse_args()

    root = Path(args.dir)
    if not root.exists():
        print(f"ERROR: Directory not found: {root}", file=sys.stderr)
        sys.exit(2)

    found_any = False
    direct = scan_folder(root)
    if direct is not None:
        found_any = True
        print(f"{root.name}: ({len(direct)} fonts)")
        for f in direct:
            print(f"  - {f}")

    for child in sorted(p for p in root.iterdir() if p.is_dir()):
        res = scan_folder(child)
        if res is not None:
            found_any = True
            print(f"{child.name}: ({len(res)} fonts)")
            for f in res:
                print(f"  - {f}")

    if not found_any:
        print("No .ai or .pdf files found.")


if __name__ == "__main__":
    main()

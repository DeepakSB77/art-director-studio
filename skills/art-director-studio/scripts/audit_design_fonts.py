"""Audit embedded fonts inside .ai and .pdf design masters using pypdf.

Parses compressed PDF object streams (/FlateDecode, /ObjStm), recurses into
arbitrary subfolder depths and nested Form XObjects / Patterns / Annotations,
checks /FontDescriptor for actual embedded font streams (/FontFile, /FontFile2,
/FontFile3), and exits non-zero when no files are found, zero fonts exist, or
any font is unembedded.

Usage:
  python audit_design_fonts.py --dir ./03_Packaging
  python audit_design_fonts.py --dir ./03_Packaging --allow-unembedded
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.generic import DictionaryObject, IndirectObject, StreamObject


def _resolve(obj: Any) -> Any:
    if isinstance(obj, IndirectObject):
        try:
            return obj.get_object()
        except Exception:
            return None
    return obj


def _has_stream_data(obj: Any) -> bool:
    resolved = _resolve(obj)
    if isinstance(resolved, StreamObject):
        try:
            return len(resolved.get_data()) > 0
        except Exception:
            return False
    return False


def _clean_font_name(raw_name: Any) -> tuple[str, bool]:
    s = str(raw_name or "Unknown").lstrip("/")
    is_subset = False
    if len(s) > 7 and s[6] == "+" and s[:6].isupper() and s[:6].isalpha():
        is_subset = True
        s = s[7:]
    elif "+" in s:
        prefix, rest = s.split("+", 1)
        if len(prefix) == 6 and prefix.isupper():
            is_subset = True
        s = rest
    return s, is_subset


def _check_font_embedded(font_dict: DictionaryObject) -> tuple[bool, str]:
    subtype = str(_resolve(font_dict.get("/Subtype")) or "")
    if subtype == "/Type3":
        char_procs = _resolve(font_dict.get("/CharProcs"))
        ok = isinstance(char_procs, DictionaryObject) and len(char_procs) > 0
        return ok, "Type3"

    descriptor = _resolve(font_dict.get("/FontDescriptor"))
    if isinstance(descriptor, DictionaryObject):
        for key in ("/FontFile", "/FontFile2", "/FontFile3"):
            if key in descriptor and _has_stream_data(descriptor[key]):
                return True, f"{subtype.lstrip('/') or 'Font'} ({key.lstrip('/')})"
        return False, subtype.lstrip("/") or "Font"

    # CID / Type0 composite fonts delegate embedding to DescendantFonts
    if subtype == "/Type0":
        descendants = _resolve(font_dict.get("/DescendantFonts"))
        if isinstance(descendants, list) and descendants:
            results = []
            for d in descendants:
                dd = _resolve(d)
                if isinstance(dd, DictionaryObject):
                    results.append(_check_font_embedded(dd))
            if results:
                all_ok = all(ok for ok, _ in results)
                detail = ", ".join(sorted({lbl for _, lbl in results}))
                return all_ok, f"Type0->{detail}"

    return False, subtype.lstrip("/") or "Font"


def _walk_resources(
    resources: Any,
    visited: set[int],
    found: dict[tuple[str, bool, bool, str], None],
) -> None:
    res = _resolve(resources)
    if not isinstance(res, DictionaryObject):
        return
    obj_id = id(res)
    if obj_id in visited:
        return
    visited.add(obj_id)

    # 1. Inspect /Font entries
    fonts = _resolve(res.get("/Font"))
    if isinstance(fonts, DictionaryObject):
        for _, fref in fonts.items():
            fdict = _resolve(fref)
            if not isinstance(fdict, DictionaryObject):
                continue
            fid = id(fdict)
            if fid in visited:
                continue
            visited.add(fid)
            base_font = _resolve(fdict.get("/BaseFont"))
            if base_font is None:
                desc = _resolve(fdict.get("/FontDescriptor"))
                if isinstance(desc, DictionaryObject):
                    base_font = _resolve(desc.get("/FontName"))
            name, is_subset = _clean_font_name(base_font)
            embedded, detail = _check_font_embedded(fdict)
            found[(name, is_subset, embedded, detail)] = None

    # 2. Recurse into Form XObjects
    xobjs = _resolve(res.get("/XObject"))
    if isinstance(xobjs, DictionaryObject):
        for _, xref in xobjs.items():
            xobj = _resolve(xref)
            if not isinstance(xobj, DictionaryObject):
                continue
            if str(_resolve(xobj.get("/Subtype")) or "") == "/Form":
                _walk_resources(xobj.get("/Resources"), visited, found)

    # 3. Recurse into Pattern dictionaries
    patterns = _resolve(res.get("/Pattern"))
    if isinstance(patterns, DictionaryObject):
        for _, pref in patterns.items():
            pobj = _resolve(pref)
            if isinstance(pobj, DictionaryObject) and "/Resources" in pobj:
                _walk_resources(pobj.get("/Resources"), visited, found)


def scan_pdf(path: Path) -> list[tuple[str, bool, bool, str]]:
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as exc:
            raise RuntimeError(f"Encrypted PDF cannot be read: {exc}") from exc

    visited: set[int] = set()
    found: dict[tuple[str, bool, bool, str], None] = {}

    for page in reader.pages:
        _walk_resources(page.get("/Resources"), visited, found)
        annots = _resolve(page.get("/Annots"))
        if isinstance(annots, list):
            for aref in annots:
                aobj = _resolve(aref)
                if not isinstance(aobj, DictionaryObject):
                    continue
                ap = _resolve(aobj.get("/AP"))
                if isinstance(ap, DictionaryObject):
                    for _, sref in ap.items():
                        sobj = _resolve(sref)
                        if isinstance(sobj, DictionaryObject) and "/Resources" in sobj:
                            _walk_resources(sobj.get("/Resources"), visited, found)
                        elif isinstance(sobj, DictionaryObject):
                            for _, subref in sobj.items():
                                subobj = _resolve(subref)
                                if isinstance(subobj, DictionaryObject) and "/Resources" in subobj:
                                    _walk_resources(subobj.get("/Resources"), visited, found)

    return sorted(found.keys(), key=lambda x: (x[0].lower(), not x[2]))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description="Audit embedded fonts inside .ai and .pdf files recursively using pypdf."
    )
    ap.add_argument("--dir", required=True, help="Root folder containing .ai/.pdf files (searched recursively).")
    ap.add_argument("--allow-unembedded", action="store_true", help="Do not exit non-zero on unembedded fonts.")
    ap.add_argument("--allow-outlined", action="store_true", help="Do not exit non-zero when a file contains 0 fonts.")
    args = ap.parse_args(argv)

    root = Path(args.dir)
    if not root.exists():
        print(f"ERROR: Directory not found: {root}", file=sys.stderr)
        sys.exit(2)

    files = sorted(
        p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".ai", ".pdf")
    )
    if not files:
        print(f"FAIL: No .ai or .pdf files found under {root}", file=sys.stderr)
        sys.exit(1)

    total_fonts = 0
    total_unembedded = 0
    failures: list[str] = []

    print("=== FONT EMBEDDING AUDIT (pypdf) ===")
    for p in files:
        rel = p.relative_to(root)
        try:
            fonts = scan_pdf(p)
        except Exception as exc:
            print(f"FAIL {rel}: unable to parse PDF/AI stream ({exc})")
            failures.append(f"{rel}: parse error ({exc})")
            continue

        total_fonts += len(fonts)
        unembedded = [f for f in fonts if not f[2]]
        total_unembedded += len(unembedded)

        status = "OK"
        if len(fonts) == 0 and not args.allow_outlined:
            status = "FAIL"
            failures.append(f"{rel}: 0 fonts found (outlined text or blank file)")
        elif unembedded and not args.allow_unembedded:
            status = "FAIL"
            failures.append(f"{rel}: {len(unembedded)} unembedded font(s)")

        print(f"{status} {rel}: {len(fonts)} font(s), {len(fonts) - len(unembedded)} embedded, {len(unembedded)} unembedded")
        for name, is_subset, embedded, detail in fonts:
            emb_lbl = "EMBEDDED" if embedded else "UNEMBEDDED"
            sub_lbl = " [subset]" if is_subset else ""
            print(f"  - {name}{sub_lbl} | {emb_lbl} | {detail}")

    print(f"SUMMARY: {len(files)} file(s) scanned | {total_fonts} font entry/entries | {total_unembedded} unembedded")
    if failures:
        print("AUDIT FAILED:", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        sys.exit(1)

    print("PASS: All scanned files parsed cleanly and passed font embedding checks.")


if __name__ == "__main__":
    main()

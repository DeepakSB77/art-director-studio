"""Audit Photoshop PSD structure/naming/visibility via psd-tools and verify pixel-exact PNG diffs.

Supports either mode or both together in one command:
  python verify_psd_pixel_diff.py --psd ./campaign.psd
  python verify_psd_pixel_diff.py --before before.png --after after.png [--diff-out diff.png]
  python verify_psd_pixel_diff.py --psd ./campaign.psd --before before.png --after after.png
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from psd_tools import PSDImage

GENERIC_TEXT_NAMES = {
    "headline",
    "subhead",
    "subheading",
    "body",
    "body copy",
    "kicker",
    "caption",
    "cta",
    "title",
}


def audit_psd(
    psd_path: Path,
    min_text_layers: int = 1,
    allow_underscores: bool = False,
    allow_generic_text_names: bool = False,
    require_visible: list[str] | None = None,
    require_hidden: list[str] | None = None,
) -> list[str]:
    if not psd_path.exists():
        return [f"PSD file not found: {psd_path}"]

    psd = PSDImage.open(str(psd_path))
    print(f"=== PSD LAYER AUDIT: {psd_path.name} ({psd.width}x{psd.height}) ===")

    errors: list[str] = []
    seen_visibility: dict[str, list[bool]] = {}
    stats = {"total": 0, "artboards": 0, "groups": 0, "text": 0, "smart": 0, "visible_leaves": 0}

    def walk(container, depth: int = 0) -> None:
        for layer in container:
            stats["total"] += 1
            kind = layer.kind
            name = str(layer.name)
            vis = bool(layer.is_visible())
            own_vis = bool(layer.visible)
            seen_visibility.setdefault(name, []).append(own_vis)

            indent = "  " * depth
            is_ab = kind == "artboard"
            is_grp = layer.is_group()

            tag = kind.upper()
            extra = ""
            if kind == "type":
                stats["text"] += 1
                txt_preview = " ".join(str(getattr(layer, "text", "") or "").split())
                extra = f' text="{txt_preview[:48]}"'
                if not allow_generic_text_names:
                    if name.strip().lower() in GENERIC_TEXT_NAMES and name.strip().lower() != txt_preview.strip().lower():
                        errors.append(f"Generic text layer name {name!r} (expected text content {txt_preview[:36]!r})")
            elif kind == "smartobject":
                stats["smart"] += 1

            if is_ab:
                stats["artboards"] += 1
            elif is_grp:
                stats["groups"] += 1
            elif vis:
                stats["visible_leaves"] += 1

            if not is_ab and not allow_underscores and "_" in name:
                errors.append(f"Underscore in non-artboard layer/group name: {name!r} ({kind})")

            print(f"{indent}- [{tag}] {name!r} visible={own_vis}{extra}")

            if is_grp:
                if is_ab:
                    child_vis = any(bool(ch.visible) for ch in layer)
                    if not child_vis:
                        errors.append(f"Artboard {name!r} has no visible child layers.")
                walk(layer, depth + 1)

    walk(psd, 0)

    if stats["total"] == 0:
        errors.append("PSD contains 0 layers.")
    if stats["visible_leaves"] == 0:
        errors.append("PSD contains 0 visible leaf layers.")
    if stats["text"] < min_text_layers:
        errors.append(f"Found {stats['text']} live TypeLayer(s), expected at least {min_text_layers}.")

    for req in require_visible or []:
        if req not in seen_visibility:
            errors.append(f"Required visible layer {req!r} not found.")
        elif not any(seen_visibility[req]):
            errors.append(f"Required visible layer {req!r} is hidden.")

    for req in require_hidden or []:
        if req not in seen_visibility:
            errors.append(f"Required hidden layer {req!r} not found.")
        elif any(seen_visibility[req]):
            errors.append(f"Required hidden layer {req!r} is visible.")

    print(
        f"PSD SUMMARY: total={stats['total']} | artboards={stats['artboards']} | "
        f"groups={stats['groups']} | text={stats['text']} | smart_objects={stats['smart']} | "
        f"visible_leaves={stats['visible_leaves']}"
    )
    return errors


def check_pixel_diff(pa: Path, pb: Path, diff_out: str = "") -> list[str]:
    if not pa.exists() or not pb.exists():
        return [f"Missing input PNG file(s): {pa} / {pb}"]

    a = np.asarray(Image.open(pa).convert("RGBA"), dtype=np.int16)
    b = np.asarray(Image.open(pb).convert("RGBA"), dtype=np.int16)
    if a.shape != b.shape:
        return [f"Shape mismatch: {a.shape} vs {b.shape}"]

    diff = np.abs(a - b)
    max_diff = int(diff.max())
    mask = diff.max(axis=2) > 0
    nonzero = int(mask.sum())
    print(f"DIFF CHECK: shape={a.shape} | max_diff={max_diff} | nonzero_pixels={nonzero}")

    if nonzero > 0:
        ys, xs = np.where(mask)
        msg = (
            f"Pixel mismatch detected: max_diff={max_diff}, nonzero_pixels={nonzero}, "
            f"bbox=x[{int(xs.min())}..{int(xs.max())}], y[{int(ys.min())}..{int(ys.max())}]"
        )
        if diff_out:
            vis = np.zeros((a.shape[0], a.shape[1], 3), dtype=np.uint8)
            vis[mask] = [255, 0, 80]
            Image.fromarray(vis).save(diff_out)
            print(f"  Saved diff mask: {diff_out}")
        return [msg]

    print("PASS: Images are 100% pixel-identical.")
    return []


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Inspect PSD layers/naming/visibility and/or assert zero PNG pixel diff.")
    ap.add_argument("--psd", default="", help="Path to .psd file for layer/naming/visibility audit.")
    ap.add_argument("--min-text-layers", type=int, default=1, help="Minimum live editable text layers required (default 1).")
    ap.add_argument("--allow-underscores", action="store_true", help="Allow underscores in non-artboard PSD layer names.")
    ap.add_argument("--allow-generic-text-names", action="store_true", help="Allow generic names like Headline/Subhead on text layers.")
    ap.add_argument("--require-visible", action="append", default=[], help="Assert a named layer is visible (repeatable).")
    ap.add_argument("--require-hidden", action="append", default=[], help="Assert a named layer is hidden (repeatable).")
    ap.add_argument("--before", default="", help="Path to BEFORE PNG image.")
    ap.add_argument("--after", default="", help="Path to AFTER PNG image.")
    ap.add_argument("--diff-out", default="", help="Optional path to write red diff mask if mismatch found.")
    args = ap.parse_args(argv)

    has_psd = bool(args.psd)
    has_png = bool(args.before or args.after)
    if not has_psd and not has_png:
        ap.error("Specify --psd <file.psd> and/or --before <png> --after <png>.")
    if has_png and not (args.before and args.after):
        ap.error("Both --before and --after are required for pixel-diff mode.")

    errors: list[str] = []
    if has_psd:
        p = Path(args.psd)
        if not p.exists():
            print(f"ERROR: PSD not found: {p}", file=sys.stderr)
            sys.exit(2)
        errors.extend(
            audit_psd(
                p,
                min_text_layers=args.min_text_layers,
                allow_underscores=args.allow_underscores,
                allow_generic_text_names=args.allow_generic_text_names,
                require_visible=args.require_visible,
                require_hidden=args.require_hidden,
            )
        )

    if has_png:
        pa, pb = Path(args.before), Path(args.after)
        if not pa.exists() or not pb.exists():
            print(f"ERROR: Missing input PNG file(s): {pa} / {pb}", file=sys.stderr)
            sys.exit(2)
        errors.extend(check_pixel_diff(pa, pb, args.diff_out))

    if errors:
        print("FAIL:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print("PASS: All PSD / pixel-diff verification checks succeeded.")


if __name__ == "__main__":
    main()

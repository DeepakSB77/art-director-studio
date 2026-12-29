"""Verify pixel-exact identity between before and after PNG renders (e.g. post PSD cleanup).

Usage:
  python verify_psd_pixel_diff.py --before before.png --after after.png [--diff-out diff.png]
"""
import argparse
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser(description="Assert zero pixel difference between two PNG snapshots.")
    ap.add_argument("--before", required=True, help="Path to BEFORE PNG image.")
    ap.add_argument("--after", required=True, help="Path to AFTER PNG image.")
    ap.add_argument("--diff-out", default="", help="Optional path to write red diff mask if mismatch found.")
    args = ap.parse_args()

    pa, pb = Path(args.before), Path(args.after)
    if not pa.exists() or not pb.exists():
        print(f"ERROR: Missing input file(s): {pa} / {pb}", file=sys.stderr)
        sys.exit(2)

    a = np.asarray(Image.open(pa).convert("RGBA"), dtype=np.int16)
    b = np.asarray(Image.open(pb).convert("RGBA"), dtype=np.int16)
    if a.shape != b.shape:
        print(f"FAIL: Shape mismatch {a.shape} vs {b.shape}", file=sys.stderr)
        sys.exit(1)

    diff = np.abs(a - b)
    max_diff = int(diff.max())
    mask = diff.max(axis=2) > 0
    nonzero = int(mask.sum())
    print(f"DIFF CHECK: shape={a.shape} | max_diff={max_diff} | nonzero_pixels={nonzero}")

    if nonzero > 0:
        ys, xs = np.where(mask)
        print(f"  Diff bbox: x=[{int(xs.min())}..{int(xs.max())}], y=[{int(ys.min())}..{int(ys.max())}]")
        if args.diff_out:
            vis = np.zeros((a.shape[0], a.shape[1], 3), dtype=np.uint8)
            vis[mask] = [255, 0, 80]
            Image.fromarray(vis).save(args.diff_out)
            print(f"  Saved diff mask: {args.diff_out}")
        sys.exit(1)

    print("PASS: Images are 100% pixel-identical.")


if __name__ == "__main__":
    main()

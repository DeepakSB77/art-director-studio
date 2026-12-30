"""Verify MP4 demo videos via OpenCV and render an aspect-ratio-preserving contact sheet.

Supports strict CI assertions (--width, --height, --fps, --min-duration) and
fits every thumbnail uniformly inside its contact-sheet tile so portrait (9:16),
square (1:1), and landscape (16:9) frames never squash or distort.

Usage:
  python verify_demo_mp4s.py --dir ./Demo_Videos --width 1080 --height 1080 --fps 30 --sheet sheet.png
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def fit_preserve_aspect(im: Image.Image, cell_w: int, cell_h: int) -> Image.Image:
    """Scale uniformly to fit inside (cell_w, cell_h) without squashing."""
    canvas = Image.new("RGB", (cell_w, cell_h), (18, 22, 30))
    scale = min(cell_w / max(1, im.width), cell_h / max(1, im.height))
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (cell_w - nw) // 2
    oy = (cell_h - nh) // 2
    canvas.paste(resized, (ox, oy))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([ox, oy, ox + nw - 1, oy + nh - 1], outline=(70, 78, 92), width=1)
    return canvas


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Verify MP4 video specs and build an aspect-preserved contact sheet.")
    ap.add_argument("--dir", required=True, help="Directory containing .mp4 files.")
    ap.add_argument("--sheet", default="", help="Optional output PNG path for contact sheet.")
    ap.add_argument("--cols", type=int, default=5, help="Sample frames per video (default 5).")
    ap.add_argument("--width", type=int, default=0, help="Expected exact video width in px (optional).")
    ap.add_argument("--height", type=int, default=0, help="Expected exact video height in px (optional).")
    ap.add_argument("--fps", type=float, default=0.0, help="Expected video FPS (±0.2 tolerance, optional).")
    ap.add_argument("--min-duration", type=float, default=0.5, help="Minimum duration in seconds (default 0.5).")
    args = ap.parse_args(argv)

    d = Path(args.dir)
    if not d.exists():
        print(f"ERROR: Directory not found: {d}", file=sys.stderr)
        sys.exit(2)

    mp4s = sorted(d.glob("*.mp4"))
    if not mp4s:
        print(f"FAIL: No .mp4 files found in {d}", file=sys.stderr)
        sys.exit(1)

    rows = []
    video_dims: list[tuple[int, int]] = []
    failures: list[str] = []

    print("=== MP4 VERIFICATION REPORT ===")
    for p in mp4s:
        cap = cv2.VideoCapture(str(p))
        if not cap.isOpened():
            print(f"FAIL {p.name}: could not open video container")
            failures.append(f"{p.name}: open failed")
            continue

        fc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        mb = p.stat().st_size / (1024 * 1024)
        dur = fc / max(fps, 1e-6) if fps > 0 else 0.0

        reasons: list[str] = []
        if fc <= 0 or w <= 0 or h <= 0 or mb <= 0:
            reasons.append("empty or zero-dimension stream")
        if args.width > 0 and w != args.width:
            reasons.append(f"width {w} != expected {args.width}")
        if args.height > 0 and h != args.height:
            reasons.append(f"height {h} != expected {args.height}")
        if args.fps > 0 and abs(fps - args.fps) > 0.2:
            reasons.append(f"fps {fps:.2f} != expected {args.fps:.2f}")
        if dur < args.min_duration:
            reasons.append(f"duration {dur:.2f}s < min {args.min_duration:.2f}s")

        # Confirm at least the first frame actually decodes
        got_first, _ = cap.read()
        if not got_first:
            reasons.append("failed to decode first frame")

        if reasons:
            print(f"FAIL {p.name}: {w}x{h} @ {fps:.1f}fps | {fc} frames ({dur:.2f}s) | {mb:.2f} MB — {'; '.join(reasons)}")
            failures.append(f"{p.name}: {'; '.join(reasons)}")
            cap.release()
            continue

        print(f"OK   {p.name}: {w}x{h} @ {fps:.1f}fps | {fc} frames ({dur:.2f}s) | {mb:.2f} MB")
        video_dims.append((w, h))

        if args.sheet:
            idxs = [int(round((fc - 1) * (i + 0.5) / args.cols)) for i in range(args.cols)]
            raw_thumbs: list[Image.Image] = []
            for fidx in idxs:
                cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(fc - 1, fidx)))
                got, bgr = cap.read()
                if got:
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    raw_thumbs.append(Image.fromarray(rgb))
            if not raw_thumbs:
                failures.append(f"{p.name}: failed to sample contact-sheet frames")
            else:
                rows.append((p.name, f"{w}x{h} · {fps:.1f}fps · {dur:.1f}s · {mb:.1f} MB", raw_thumbs))
        cap.release()

    if failures:
        print("VERIFICATION FAILED:", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        sys.exit(1)

    if args.sheet and rows:
        # Pick comfortable cell dimensions for portrait/square/landscape collections
        has_tall = any(h > w for w, h in video_dims)
        all_square = all(abs(w - h) <= 2 for w, h in video_dims)
        if all_square:
            tw, th = 320, 320
        elif has_tall:
            tw, th = 320, 360
        else:
            tw, th = 420, 240

        pad, hdr_h, lbl_h = 16, 68, 32
        sw = pad + args.cols * (tw + pad)
        sh = hdr_h + len(rows) * (lbl_h + th + pad) + pad
        sheet = Image.new("RGB", (sw, sh), (10, 12, 18))
        dr = ImageDraw.Draw(sheet)
        f_hdr = load_font(24, bold=True)
        f_lbl = load_font(16, bold=False)
        dr.text((pad, 20), "DEMO VIDEOS VERIFICATION CONTACT SHEET (ASPECT-PRESERVED)", font=f_hdr, fill=(244, 245, 247))
        for r, (name, meta, raw_thumbs) in enumerate(rows):
            ry = hdr_h + r * (lbl_h + th + pad)
            dr.rectangle([pad, ry + 6, pad + 5, ry + 22], fill=(180, 130, 82))
            dr.text((pad + 14, ry + 5), f"{name}   —   {meta}", font=f_lbl, fill=(220, 224, 232))
            for c, im in enumerate(raw_thumbs):
                tile = fit_preserve_aspect(im, tw, th)
                sheet.paste(tile, (pad + c * (tw + pad), ry + lbl_h))
        out_p = Path(args.sheet)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_p)
        print(f"WROTE CONTACT SHEET: {out_p} (tile={tw}x{th}, aspect preserved)")

    print("PASS: All MP4 verification checks succeeded.")


if __name__ == "__main__":
    main()

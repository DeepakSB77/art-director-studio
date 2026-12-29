"""Verify all MP4 demo videos via OpenCV and optionally generate a 5-column contact sheet.

Usage:
  python verify_demo_mp4s.py --dir "D:\\path\\to\\Demo_Videos" [--sheet "verification_sheet.png"]
"""
import argparse
import sys
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(description="Verify MP4 video specs and build a 5-frame-per-video contact sheet.")
    ap.add_argument("--dir", required=True, help="Directory containing .mp4 files.")
    ap.add_argument("--sheet", default="", help="Optional output PNG path for contact sheet.")
    ap.add_argument("--cols", type=int, default=5, help="Sample frames per video (default 5).")
    args = ap.parse_args()

    d = Path(args.dir)
    if not d.exists():
        print(f"ERROR: Directory not found: {d}", file=sys.stderr)
        sys.exit(2)

    mp4s = sorted(d.glob("*.mp4"))
    if not mp4s:
        print(f"ERROR: No .mp4 files found in {d}", file=sys.stderr)
        sys.exit(1)

    rows = []
    print("=== MP4 VERIFICATION REPORT ===")
    for p in mp4s:
        cap = cv2.VideoCapture(str(p))
        fc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        mb = p.stat().st_size / (1024 * 1024)
        dur = fc / max(fps, 1.0)
        ok = fc > 0 and w > 0 and h > 0 and mb > 0
        status = "OK" if ok else "FAIL"
        print(f"{status} {p.name}: {w}x{h} @ {fps:.1f}fps | {fc} frames ({dur:.2f}s) | {mb:.2f} MB")
        if not ok:
            cap.release()
            sys.exit(1)
        if args.sheet:
            idxs = [int(round((fc - 1) * (i + 0.5) / args.cols)) for i in range(args.cols)]
            thumbs = []
            for fidx in idxs:
                cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(fc - 1, fidx)))
                got, bgr = cap.read()
                if got:
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    thumbs.append(Image.fromarray(rgb).resize((480, 270), Image.LANCZOS))
            rows.append((p.name, f"{w}x{h} · {dur:.1f}s · {mb:.1f} MB", thumbs))
        cap.release()

    if args.sheet and rows:
        tw, th, pad, hdr_h, lbl_h = 480, 270, 16, 68, 32
        sw = pad + args.cols * (tw + pad)
        sh = hdr_h + len(rows) * (lbl_h + th + pad) + pad
        sheet = Image.new("RGB", (sw, sh), (8, 10, 16))
        dr = ImageDraw.Draw(sheet)
        f_hdr = load_font(26, bold=True)
        f_lbl = load_font(18, bold=False)
        dr.text((pad, 20), "DEMO VIDEOS VERIFICATION CONTACT SHEET", font=f_hdr, fill=(244, 245, 247))
        for r, (name, meta, thumbs) in enumerate(rows):
            ry = hdr_h + r * (lbl_h + th + pad)
            dr.rectangle([pad, ry + 6, pad + 6, ry + 24], fill=(1, 0, 255))
            dr.text((pad + 16, ry + 5), f"{name}   —   {meta}", font=f_lbl, fill=(220, 224, 232))
            for c, im in enumerate(thumbs):
                sheet.paste(im, (pad + c * (tw + pad), ry + lbl_h))
        out_p = Path(args.sheet)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_p)
        print(f"WROTE CONTACT SHEET: {out_p}")


if __name__ == "__main__":
    main()

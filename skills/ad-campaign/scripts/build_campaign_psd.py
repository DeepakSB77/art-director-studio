"""Build a genuine multi-artboard editable Photoshop (.psd) campaign + layer-tree proof sheet.

Usage:
  python build_campaign_psd.py --config ./campaign_spec.json --out-dir ./out
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage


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


def run_photoshop_jsx(jsx_path: Path, env_config_path: Path) -> None:
    if sys.platform == "win32":
        ps_script = f"""
$ErrorActionPreference = 'Stop'
$ps = New-Object -ComObject Photoshop.Application
$jsx = (Get-Content -Raw -Encoding UTF8 '{str(jsx_path).replace("'", "''")}')
$cfgPath = '{str(env_config_path).replace("'", "''").replace(os.sep, "/")}'
$bootstrap = '$.setenv("ADS_CAMPAIGN_CONFIG", "' + $cfgPath + '");' + "`n" + $jsx
$null = $ps.DoJavaScript($bootstrap)
Write-Output 'PS_JSX_DONE'
"""
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Photoshop COM failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    elif sys.platform == "darwin":
        jsx_src = f'$.setenv("ADS_CAMPAIGN_CONFIG", "{env_config_path.as_posix()}");\n' + jsx_path.read_text(encoding="utf-8")
        with tempfile.NamedTemporaryFile("w", suffix=".jsx", delete=False, encoding="utf-8") as tf:
            tf.write(jsx_src)
            tmp_jsx = Path(tf.name)
        try:
            subprocess.run(
                ["osascript", "-e", f'tell application "Adobe Photoshop" to do javascript file "{tmp_jsx}"'],
                check=True,
            )
        finally:
            tmp_jsx.unlink(missing_ok=True)
    else:
        raise RuntimeError("Adobe Photoshop execution requires Windows or macOS with Photoshop installed.")


def render_layers_proof(psd_path: Path, post_pngs: list[Path], out_png: Path, title: str) -> None:
    """Create a crisp portfolio proof image: rendered artboards + live psd-tools layer tree."""
    psd = PSDImage.open(str(psd_path))
    lines: list[tuple[int, str, str]] = []

    def walk(container, depth: int = 0) -> None:
        for layer in container:
            k = layer.kind
            tag = {"artboard": "AB", "group": "GRP", "type": "TXT", "smartobject": "SO", "shape": "SHP"}.get(k, k[:3].upper())
            label = str(layer.name)
            if len(label) > 36:
                label = label[:35] + "…"
            vis = "●" if layer.visible else "○"
            lines.append((depth, tag, f"{vis} {label}"))
            if layer.is_group():
                walk(layer, depth + 1)

    walk(psd, 0)

    cw, ch = 1800, 960
    canvas = Image.new("RGB", (cw, ch), (24, 28, 30))
    dr = ImageDraw.Draw(canvas)
    f_title = load_font(26, bold=True)
    f_sub = load_font(16, bold=False)
    f_tree = load_font(15, bold=False)
    f_tag = load_font(13, bold=True)

    dr.text((40, 28), title, font=f_title, fill=(240, 233, 220))
    dr.text((40, 64), f"{psd_path.name}  ·  {psd.width}×{psd.height} px  ·  Editable Artboards, Live TypeLayers & Smart Objects", font=f_sub, fill=(195, 160, 108))

    # Left: up to 2 rendered artboards side by side
    px = 40
    py = 116
    card_w, card_h = 540, 675
    for idx, p in enumerate(post_pngs[:2]):
        im = Image.open(p).convert("RGB").resize((card_w, card_h), Image.Resampling.LANCZOS)
        x = px + idx * (card_w + 28)
        dr.rectangle([x - 2, py - 2, x + card_w + 2, py + card_h + 2], outline=(201, 154, 91), width=2)
        canvas.paste(im, (x, py))
        dr.text((x, py + card_h + 14), f"ARTBOARD {idx + 1:02d}  —  {p.name}", font=f_sub, fill=(220, 214, 200))

    # Right: live psd-tools layer hierarchy inspector panel
    panel_x = 1176
    panel_y = 116
    panel_w = cw - panel_x - 36
    panel_h = 770
    dr.rounded_rectangle([panel_x, panel_y, panel_x + panel_w, panel_y + panel_h], radius=12, fill=(32, 37, 40), outline=(72, 82, 86), width=2)
    dr.text((panel_x + 22, panel_y + 18), "LIVE PSD LAYER TREE (psd-tools)", font=f_sub, fill=(240, 233, 220))
    dr.line([panel_x + 20, panel_y + 48, panel_x + panel_w - 20, panel_y + 48], fill=(64, 72, 76), width=1)

    badge_colors = {
        "AB": (184, 90, 52),
        "GRP": (68, 114, 122),
        "TXT": (201, 154, 91),
        "SO": (74, 148, 108),
        "SHP": (106, 118, 134),
    }

    yy = panel_y + 60
    for depth, tag, text in lines[:32]:
        ix = panel_x + 22 + depth * 16
        bc = badge_colors.get(tag, (120, 120, 120))
        dr.rounded_rectangle([ix, yy + 1, ix + 36, yy + 17], radius=3, fill=bc)
        dr.text((ix + 5, yy + 2), tag, font=load_font(11, bold=True), fill=(255, 255, 255))
        dr.text((ix + 44, yy + 1), text, font=load_font(13, bold=False), fill=(228, 224, 214))
        yy += 21

    if len(lines) > 32:
        dr.text((panel_x + 24, yy + 4), f"… +{len(lines) - 32} more live layers", font=f_sub, fill=(170, 168, 160))

    canvas.save(out_png)
    print(f"OK {out_png.name}: {out_png.stat().st_size / 1024:.1f} KB")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Build an editable multi-artboard Photoshop .psd campaign.")
    ap.add_argument("--config", required=True, help="Path to campaign spec JSON.")
    ap.add_argument("--out-dir", required=True, help="Output directory for .psd, PNGs, and layer proof.")
    args = ap.parse_args(argv)

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    stem = cfg.get("file_stem", "Campaign_Master")
    cfg["out_psd"] = str((out_dir / f"{stem}.psd").as_posix())
    post_pngs: list[Path] = []
    for idx, ab in enumerate(cfg["artboards"], start=1):
        p = out_dir / f"{stem}_Post_{idx:02d}.png"
        ab["out_png"] = str(p.as_posix())
        post_pngs.append(p)

    jsx_path = Path(__file__).resolve().parent / "multi_artboard_campaign.jsx"
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(cfg, tf, ensure_ascii=False, indent=2)
        resolved_cfg = Path(tf.name)

    try:
        run_photoshop_jsx(jsx_path, resolved_cfg)
    finally:
        resolved_cfg.unlink(missing_ok=True)

    psd_path = Path(cfg["out_psd"])
    if not psd_path.exists() or psd_path.stat().st_size == 0:
        raise RuntimeError(f"Expected PSD missing or empty: {psd_path}")
    print(f"OK {psd_path.name}: {psd_path.stat().st_size / 1024:.1f} KB")

    # Export each Artboard PNG directly from the saved master PSD composite
    psd = PSDImage.open(str(psd_path))
    master_img = psd.topil()
    if master_img is None:
        master_img = psd.composite()
    master_rgb = master_img.convert("RGB")
    ab_w = int(cfg["artboard_w"])
    ab_h = int(cfg["artboard_h"])
    ab_gap = int(cfg.get("artboard_gap", 100))
    for idx, (ab, png_path) in enumerate(zip(cfg["artboards"], post_pngs)):
        ox = idx * (ab_w + ab_gap)
        crop = master_rgb.crop((ox, 0, ox + ab_w, ab_h))
        crop.save(png_path)
        print(f"OK {png_path.name}: {png_path.stat().st_size / 1024:.1f} KB")

    proof_png = out_dir / f"{stem}_PSD_Layers_Showcase.png"
    render_layers_proof(psd_path, post_pngs, proof_png, cfg.get("proof_title", "EDITABLE MULTI-ARTBOARD PSD PROOF"))


if __name__ == "__main__":
    main()

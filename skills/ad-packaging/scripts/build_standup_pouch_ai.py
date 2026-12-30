"""Build a 1:1 mm multi-layer Adobe Illustrator stand-up pouch dieline (.ai + .pdf + PNGs).

Generates deterministic native vector EAN-13 barcode and QR-style matrix bitmaps,
passes the resolved spec JSON to Adobe Illustrator via COM (Windows) or osascript
(macOS), and verifies outputs exist.

Usage:
  python build_standup_pouch_ai.py --config ./pouch_spec.json --out-dir ./out
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# Standard EAN-13 encoding tables
L_CODES = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
G_CODES = ["0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111"]
R_CODES = ["1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100"]
PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def ean13_check_digit(d12: str) -> str:
    total = sum(int(ch) * (1 if i % 2 == 0 else 3) for i, ch in enumerate(d12))
    return str((10 - (total % 10)) % 10)


def encode_ean13(digits: str) -> tuple[str, str]:
    clean = "".join(ch for ch in digits if ch.isdigit())
    if len(clean) == 12:
        clean += ean13_check_digit(clean)
    if len(clean) != 13:
        raise ValueError(f"EAN-13 requires 12 or 13 digits, got {digits!r}")
    first = int(clean[0])
    bits = ["101"]
    pat = PARITY[first]
    for i, ch in enumerate(clean[1:7]):
        d = int(ch)
        bits.append(L_CODES[d] if pat[i] == "L" else G_CODES[d])
    bits.append("01010")
    for ch in clean[7:13]:
        bits.append(R_CODES[int(ch)])
    bits.append("101")
    return "".join(bits), clean


def make_qr_matrix(payload: str, size: int = 21) -> list[list[int]]:
    """Deterministic QR-visual matrix (with valid 7x7 finder & timing patterns)."""
    m = [[0] * size for _ in range(size)]

    def draw_finder(r0: int, c0: int) -> None:
        for r in range(7):
            for c in range(7):
                border = r in (0, 6) or c in (0, 6)
                center = 2 <= r <= 4 and 2 <= c <= 4
                m[r0 + r][c0 + c] = 1 if (border or center) else 0

    draw_finder(0, 0)
    draw_finder(0, size - 7)
    draw_finder(size - 7, 0)

    for i in range(8, size - 8):
        m[6][i] = 1 if i % 2 == 0 else 0
        m[i][6] = 1 if i % 2 == 0 else 0

    digest = hashlib.sha256(payload.encode("utf-8")).digest()
    bit_idx = 0
    for r in range(size):
        for c in range(size):
            in_tl = r < 8 and c < 8
            in_tr = r < 8 and c >= size - 8
            in_bl = r >= size - 8 and c < 8
            if in_tl or in_tr or in_bl or r == 6 or c == 6:
                continue
            byte_val = digest[(bit_idx // 8) % len(digest)]
            m[r][c] = (byte_val >> (bit_idx % 8)) & 1
            bit_idx += 1
    return m


def run_illustrator_jsx(jsx_path: Path, env_config_path: Path) -> None:
    if sys.platform == "win32":
        ps_script = f"""
$ErrorActionPreference = 'Stop'
$ai = New-Object -ComObject Illustrator.Application
$jsx = (Get-Content -Raw -Encoding UTF8 '{str(jsx_path).replace("'", "''")}')
$cfgPath = '{str(env_config_path).replace("'", "''").replace(os.sep, "/")}'
$bootstrap = '$.setenv("ADS_POUCH_CONFIG", "' + $cfgPath + '");' + "`n" + $jsx
$null = $ai.DoJavaScript($bootstrap)
Write-Output 'AI_JSX_DONE'
"""
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Illustrator COM failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    elif sys.platform == "darwin":
        jsx_src = f'$.setenv("ADS_POUCH_CONFIG", "{env_config_path.as_posix()}");\n' + jsx_path.read_text(encoding="utf-8")
        with tempfile.NamedTemporaryFile("w", suffix=".jsx", delete=False, encoding="utf-8") as tf:
            tf.write(jsx_src)
            tmp_jsx = Path(tf.name)
        try:
            subprocess.run(
                ["osascript", "-e", f'tell application "Adobe Illustrator" to do javascript file "{tmp_jsx}"'],
                check=True,
            )
        finally:
            tmp_jsx.unlink(missing_ok=True)
    else:
        raise RuntimeError("Adobe Illustrator execution requires Windows or macOS with Illustrator installed.")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Generate a stand-up pouch dieline .ai/.pdf/PNG suite via Adobe Illustrator.")
    ap.add_argument("--config", required=True, help="Path to pouch spec JSON.")
    ap.add_argument("--out-dir", required=True, help="Output directory for .ai, .pdf, preview PNG, and UV PNGs.")
    args = ap.parse_args(argv)

    cfg_path = Path(args.config).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    bits, digits = encode_ean13(cfg["ean13_digits"])
    cfg["ean13_bits"] = bits
    cfg["ean13_digits"] = digits
    cfg["qr_matrix"] = make_qr_matrix(cfg.get("qr_url", "https://example.com"))

    stem = cfg.get("file_stem", "StandUp_Pouch_Dieline")
    cfg["out_ai"] = str((out_dir / f"{stem}.ai").as_posix())
    cfg["out_pdf"] = str((out_dir / f"{stem}.pdf").as_posix())
    cfg["out_sheet_png"] = str((out_dir / f"{stem}_Sheet.png").as_posix())
    cfg["out_uv_front"] = str((out_dir / "uv_front.png").as_posix())
    cfg["out_uv_back"] = str((out_dir / "uv_back.png").as_posix())

    jsx_path = Path(__file__).resolve().parent / "standup_pouch_dieline.jsx"
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(cfg, tf, ensure_ascii=False, indent=2)
        resolved_cfg = Path(tf.name)

    try:
        run_illustrator_jsx(jsx_path, resolved_cfg)
    finally:
        resolved_cfg.unlink(missing_ok=True)

    for key in ("out_ai", "out_pdf", "out_sheet_png", "out_uv_front", "out_uv_back"):
        p = Path(cfg[key])
        if not p.exists() or p.stat().st_size == 0:
            raise RuntimeError(f"Expected output missing or empty: {p}")
        print(f"OK {p.name}: {p.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

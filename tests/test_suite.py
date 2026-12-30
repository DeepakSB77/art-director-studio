"""Automated verification test suite for Art Director Studio.

Tests scaffolder security/schema/overwrite/12-question intake, standalone installed
skill portability, installer safety (dry-run, non-destructive skip, backup outside
scanned directories), and all 3 upgraded QA checkers on both synthetic edge-case
dummies and the real Kaveri Roasters case study.

Runs cleanly on Linux (GitHub Actions Ubuntu) and Windows.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from pypdf import PdfWriter
from pypdf.generic import (
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SCAFFOLDER = REPO_ROOT / "skills" / "ad-brief" / "scripts" / "scaffold_brief.py"
CLI_WRAPPER = REPO_ROOT / "cli" / "scaffold_brief.py"
FONT_AUDITOR = REPO_ROOT / "skills" / "art-director-studio" / "scripts" / "audit_design_fonts.py"
PSD_CHECKER = REPO_ROOT / "skills" / "art-director-studio" / "scripts" / "verify_psd_pixel_diff.py"
MP4_CHECKER = REPO_ROOT / "skills" / "art-director-studio" / "scripts" / "verify_demo_mp4s.py"
SAMPLE_BRIEF = REPO_ROOT / "examples" / "brief.sample.json"
CASE_STUDY = REPO_ROOT / "examples" / "kaveri-roasters-case-study"


def run(cmd: list[str], stdin_text: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        input=stdin_text,
        text=True,
        capture_output=True,
        cwd=str(cwd) if cwd else None,
        check=False,
    )


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def find_posix_bash() -> str | None:
    if sys.platform != "win32":
        return shutil.which("bash")
    git_bash = Path(r"C:\Program Files\Git\bin\bash.exe")
    if git_bash.exists():
        return str(git_bash)
    return None


def make_unembedded_font_pdf(path: Path) -> None:
    """Create a minimal PDF whose compressed content stream uses unembedded /Helvetica."""
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=200)

    font_desc = DictionaryObject({
        NameObject("/Type"): NameObject("/FontDescriptor"),
        NameObject("/FontName"): NameObject("/Helvetica"),
    })
    font_desc_ref = writer._add_object(font_desc)

    font_dict = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
        NameObject("/FontDescriptor"): font_desc_ref,
    })
    font_ref = writer._add_object(font_dict)

    resources = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): font_ref,
        })
    })
    page[NameObject("/Resources")] = resources

    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 18 Tf 40 120 Td (Unembedded test) Tj ET")
    stream = stream.flate_encode()
    page[NameObject("/Contents")] = writer._add_object(stream)

    with open(path, "wb") as f:
        writer.write(f)


def make_blank_pdf(path: Path) -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=200)
    with open(path, "wb") as f:
        writer.write(f)


def test_scaffolder(tmp: Path) -> None:
    print("[1/5] Testing scaffolder validation, traversal guards, overwrite protection & standalone portability...")
    base = json.loads(SAMPLE_BRIEF.read_text(encoding="utf-8"))

    # Bad project_name values
    for bad_name in ("..", "../escape", ".hidden", "foo/bar", r"foo\bar"):
        b = dict(base, project_name=bad_name)
        bp = tmp / "bad.json"
        bp.write_text(json.dumps(b), encoding="utf-8")
        res = run([sys.executable, str(SCAFFOLDER), "--from-json", str(bp)], cwd=tmp)
        assert_true(res.returncode != 0, f"Scaffolder accepted dangerous project_name {bad_name!r}")

    # String deliverables (must fail — no letter-by-letter iteration)
    bp = tmp / "str_deliv.json"
    bp.write_text(json.dumps(dict(base, deliverables="packaging")), encoding="utf-8")
    res = run([sys.executable, str(SCAFFOLDER), "--from-json", str(bp), "--out", str(tmp / "sd")], cwd=tmp)
    assert_true(res.returncode != 0, "Scaffolder accepted bare string deliverables")

    # Invalid category (must fail)
    bp = tmp / "bad_cat.json"
    bp.write_text(json.dumps(dict(base, category="spaceships")), encoding="utf-8")
    res = run([sys.executable, str(SCAFFOLDER), "--from-json", str(bp), "--out", str(tmp / "bc")], cwd=tmp)
    assert_true(res.returncode != 0, "Scaffolder accepted invalid category")

    # Valid run via cli wrapper & standardized folder names
    out_ok = tmp / "valid_proj"
    res = run([sys.executable, str(CLI_WRAPPER), "--from-json", str(SAMPLE_BRIEF), "--out", str(out_ok)])
    assert_true(res.returncode == 0, f"Valid scaffold failed: {res.stderr}")
    assert_true((out_ok / "04_Campaign_And_Social" / "exports").is_dir(), "Missing standardized exports/ folder")
    assert_true((out_ok / "01_References_Archive" / "04_sku_variants").is_dir(), "Missing standardized 04_sku_variants/ folder")
    assert_true(not (out_ok / "04_Campaign_And_Social" / "output").exists(), "Legacy output/ folder should not exist")

    # Refuse silent overwrite without --force
    res = run([sys.executable, str(SCAFFOLDER), "--from-json", str(SAMPLE_BRIEF), "--out", str(out_ok)])
    assert_true(res.returncode != 0, "Scaffolder silently overwrote existing brief without --force")

    # Allow overwrite with --force
    res = run([sys.executable, str(SCAFFOLDER), "--from-json", str(SAMPLE_BRIEF), "--out", str(out_ok), "--force"])
    assert_true(res.returncode == 0, f"Scaffolder --force failed: {res.stderr}")

    # Interactive mode asks literally 12 questions
    answers = "\n".join([
        "Test Co (Mumbai)",
        "fmcg-food-beverage",
        "Cardamom Cold Brew",
        "Slow-steeped single origin",
        "INR 180",
        "Young commuters",
        "Cool spice, zero sugar.",
        "D2C, Quick Commerce",
        "packaging, social-carousel",
        "4:5, 9:16",
        "India Legal Metrology + FSSAI",
        "250ml can | 5 days",
    ]) + "\n"
    out_int = tmp / "interactive_proj"
    res = run([sys.executable, str(SCAFFOLDER), "--interactive", "--out", str(out_int)], stdin_text=answers)
    assert_true(res.returncode == 0, f"Interactive intake failed: {res.stderr}\n{res.stdout}")
    for qnum in range(1, 13):
        assert_true(f"[{qnum}/12]" in res.stdout, f"Missing interactive question [{qnum}/12]")

    # Standalone installed copy (zero repo cli/ or examples/ dependency)
    standalone = tmp / "standalone_ad_brief"
    shutil.copytree(REPO_ROOT / "skills" / "ad-brief", standalone)
    res_ex = run([sys.executable, str(standalone / "scripts" / "scaffold_brief.py"), "--example"], cwd=tmp)
    assert_true(res_ex.returncode == 0 and "Kaveri_Roasters" in res_ex.stdout, "Standalone --example failed")
    res_st = run([sys.executable, str(standalone / "scripts" / "scaffold_brief.py"), "--from-json", str(SAMPLE_BRIEF), "--out", str(tmp / "st_out")], cwd=tmp)
    assert_true(res_st.returncode == 0, f"Standalone --from-json failed: {res_st.stderr}")
    print("  OK scaffolder")


def test_installers(tmp: Path) -> None:
    print("[2/5] Testing installer dry-run, non-destructive skip & safe backup behavior...")
    bash_exe = find_posix_bash()
    if bash_exe:
        home = tmp / "posix_home"
        (home / ".claude").mkdir(parents=True)
        (home / ".gemini").mkdir(parents=True)

        # Dry run writes nothing
        res = run([bash_exe, str(REPO_ROOT / "install.sh"), "--dry-run", "--home", str(home)])
        assert_true(res.returncode == 0, f"install.sh --dry-run failed: {res.stderr}")
        assert_true(not (home / ".claude" / "skills" / "ad-brief").exists(), "install.sh --dry-run wrote files!")

        # Fresh install copies scripts + skills + agents
        res = run([bash_exe, str(REPO_ROOT / "install.sh"), "--home", str(home)])
        assert_true(res.returncode == 0, f"install.sh failed: {res.stderr}")
        assert_true((home / ".claude" / "skills" / "ad-brief" / "scripts" / "scaffold_brief.py").exists(), "ad-brief scaffolder missing after install.sh")
        assert_true((home / ".claude" / "skills" / "ad-packaging" / "scripts" / "standup_pouch_dieline.jsx").exists(), "JSX script missing after install.sh")
        assert_true((home / ".claude" / "agents" / "art-director-agent.md").exists(), "Agent missing after install.sh")
        assert_true((home / ".gemini" / "config" / "plugins" / "art-director-studio" / "plugin.json").exists(), "Antigravity plugin missing after install.sh")

        # Non-interactive re-run WITHOUT --force must preserve sentinel file
        sentinel = home / ".claude" / "skills" / "ad-brief" / "CUSTOM_NOTE.txt"
        sentinel.write_text("do not lose me", encoding="utf-8")
        res = run([bash_exe, str(REPO_ROOT / "install.sh"), "--home", str(home)], stdin_text="")
        assert_true(res.returncode == 0, f"install.sh skip run failed: {res.stderr}")
        assert_true(sentinel.exists(), "install.sh deleted existing folder without --force!")

        # Re-run WITH --force backs up outside scanned skills/ folder
        res = run([bash_exe, str(REPO_ROOT / "install.sh"), "--force", "--home", str(home)])
        assert_true(res.returncode == 0, f"install.sh --force failed: {res.stderr}")
        backups = list((home / ".art-director-studio-backups").rglob("CUSTOM_NOTE.txt"))
        assert_true(len(backups) >= 1, "install.sh --force did not back up existing CUSTOM_NOTE.txt!")
        leftover_bak_in_skills = [p for p in (home / ".claude" / "skills").iterdir() if ".bak" in p.name]
        assert_true(not leftover_bak_in_skills, f"Backup leaked inside scanned skills/ dir: {leftover_bak_in_skills}")
        print("  OK install.sh")

    if sys.platform == "win32":
        home_ps = tmp / "win_home"
        (home_ps / ".claude").mkdir(parents=True)
        (home_ps / ".gemini").mkdir(parents=True)
        ps_exe = shutil.which("powershell") or "powershell"
        inst_ps = str(REPO_ROOT / "install.ps1")

        res = run([ps_exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", inst_ps, "-DryRun", "-HomeDir", str(home_ps)])
        assert_true(res.returncode == 0, f"install.ps1 -DryRun failed: {res.stderr}")
        assert_true(not (home_ps / ".claude" / "skills" / "ad-brief").exists(), "install.ps1 -DryRun wrote files!")

        res = run([ps_exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", inst_ps, "-HomeDir", str(home_ps)])
        assert_true(res.returncode == 0, f"install.ps1 failed: {res.stderr}")
        assert_true((home_ps / ".claude" / "skills" / "ad-brief" / "scripts" / "scaffold_brief.py").exists(), "ad-brief scaffolder missing after install.ps1")

        sentinel = home_ps / ".claude" / "skills" / "ad-brief" / "CUSTOM_NOTE.txt"
        sentinel.write_text("keep safe", encoding="utf-8")
        res = run([ps_exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", inst_ps, "-HomeDir", str(home_ps)], stdin_text="")
        assert_true(res.returncode == 0 and sentinel.exists(), "install.ps1 overwrote without -Force!")

        res = run([ps_exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", inst_ps, "-Force", "-HomeDir", str(home_ps)])
        assert_true(res.returncode == 0, f"install.ps1 -Force failed: {res.stderr}")
        backups = list((home_ps / ".art-director-studio-backups").rglob("CUSTOM_NOTE.txt"))
        assert_true(len(backups) >= 1, "install.ps1 -Force did not back up existing CUSTOM_NOTE.txt!")
        print("  OK install.ps1")


def test_font_auditor(tmp: Path) -> None:
    print("[3/5] Testing audit_design_fonts.py (empty, blank, unembedded, nested embedded PDF)...")
    empty_dir = tmp / "fonts_empty"
    empty_dir.mkdir()
    assert_true(run([sys.executable, str(FONT_AUDITOR), "--dir", str(empty_dir)]).returncode != 0, "Empty dir must fail")

    blank_dir = tmp / "fonts_blank"
    blank_dir.mkdir()
    make_blank_pdf(blank_dir / "blank.pdf")
    assert_true(run([sys.executable, str(FONT_AUDITOR), "--dir", str(blank_dir)]).returncode != 0, "0-font PDF must fail")

    unemb_dir = tmp / "fonts_unemb"
    unemb_dir.mkdir()
    make_unembedded_font_pdf(unemb_dir / "unembedded.pdf")
    res_u = run([sys.executable, str(FONT_AUDITOR), "--dir", str(unemb_dir)])
    assert_true(res_u.returncode != 0, f"Unembedded font PDF must fail! Output:\n{res_u.stdout}")
    assert_true("UNEMBEDDED" in res_u.stdout and "Helvetica" in res_u.stdout, "Did not report unembedded Helvetica")

    kaveri_pdf = CASE_STUDY / "Kaveri_Monsoon_250g_StandUp_Pouch_Dieline.pdf"
    if kaveri_pdf.exists():
        deep = tmp / "deep" / "level2" / "level3"
        deep.mkdir(parents=True)
        shutil.copy2(kaveri_pdf, deep / kaveri_pdf.name)
        res_k = run([sys.executable, str(FONT_AUDITOR), "--dir", str(tmp / "deep")])
        assert_true(res_k.returncode == 0, f"Kaveri PDF audit failed:\n{res_k.stdout}\n{res_k.stderr}")
        assert_true("EMBEDDED" in res_k.stdout, "Kaveri PDF did not report embedded fonts")
        print("  OK audit_design_fonts.py (incl. deep-nested Kaveri PDF)")
    else:
        print("  OK audit_design_fonts.py (dummy edge cases; Kaveri PDF not present)")


def test_mp4_checker(tmp: Path) -> None:
    print("[4/5] Testing verify_demo_mp4s.py (width/fps fail & 9:16 aspect-ratio contact sheet)...")
    vid_dir = tmp / "vids"
    vid_dir.mkdir()
    portrait_mp4 = vid_dir / "portrait_9x16.mp4"
    w, h, fps, nframes = 180, 320, 24, 36
    vw = cv2.VideoWriter(str(portrait_mp4), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    frame = np.zeros((h, w, 3), dtype=np.uint8)
    frame[:] = (30, 30, 30)
    # Paint centered 100x100 pure green square (BGR = 0, 255, 0)
    frame[110:210, 40:140] = (0, 255, 0)
    for _ in range(nframes):
        vw.write(frame)
    vw.release()

    # Negative assertions
    assert_true(run([sys.executable, str(MP4_CHECKER), "--dir", str(vid_dir), "--width", "1920"]).returncode != 0, "Wrong width must fail")
    assert_true(run([sys.executable, str(MP4_CHECKER), "--dir", str(vid_dir), "--fps", "60"]).returncode != 0, "Wrong fps must fail")

    # Positive + aspect-ratio geometry check on contact sheet
    sheet = tmp / "portrait_sheet.png"
    res = run([sys.executable, str(MP4_CHECKER), "--dir", str(vid_dir), "--width", "180", "--height", "320", "--fps", "24", "--sheet", str(sheet)])
    assert_true(res.returncode == 0 and sheet.exists(), f"Valid portrait MP4 check failed:\n{res.stdout}\n{res.stderr}")
    arr = np.asarray(Image.open(sheet).convert("RGB"))
    # First column tile starts at x=16, y=100, width=320, height=360
    tile = arr[100:460, 16:336]
    green = (tile[:, :, 1] > 180) & (tile[:, :, 0] < 90) & (tile[:, :, 2] < 90)
    ys, xs = np.where(green)
    assert_true(len(xs) > 100, "Could not locate test green square on contact sheet")
    gw = xs.max() - xs.min() + 1
    gh = ys.max() - ys.min() + 1
    ratio = gw / gh
    assert_true(0.95 <= ratio <= 1.05, f"9:16 frame was squashed! green square aspect={ratio:.3f} ({gw}x{gh})")

    kaveri_mp4 = CASE_STUDY / "Kaveri_Monsoon_10s_Turntable.mp4"
    if kaveri_mp4.exists():
        res_k = run([
            sys.executable, str(MP4_CHECKER),
            "--dir", str(CASE_STUDY),
            "--width", "1080", "--height", "1080", "--fps", "30", "--min-duration", "9.8",
        ])
        assert_true(res_k.returncode == 0, f"Kaveri MP4 check failed:\n{res_k.stdout}\n{res_k.stderr}")
        print("  OK verify_demo_mp4s.py (incl. 9:16 aspect math + Kaveri 10s turntable)")
    else:
        print("  OK verify_demo_mp4s.py (dummy edge cases; Kaveri MP4 not present)")


def test_psd_checker(tmp: Path) -> None:
    print("[5/5] Testing verify_psd_pixel_diff.py (PNG diff & real PSD layer/naming audit)...")
    p1 = tmp / "a.png"
    p2 = tmp / "b.png"
    p3 = tmp / "c.png"
    img = np.full((64, 64, 4), (40, 80, 120, 255), dtype=np.uint8)
    Image.fromarray(img).save(p1)
    Image.fromarray(img).save(p2)
    img2 = img.copy()
    img2[10, 10, 0] = 250
    Image.fromarray(img2).save(p3)

    assert_true(run([sys.executable, str(PSD_CHECKER), "--before", str(p1), "--after", str(p2)]).returncode == 0, "Identical PNGs must pass")
    diff_out = tmp / "diff.png"
    assert_true(run([sys.executable, str(PSD_CHECKER), "--before", str(p1), "--after", str(p3), "--diff-out", str(diff_out)]).returncode != 0, "Different PNGs must fail")
    assert_true(diff_out.exists(), "Diff mask PNG was not written")

    kaveri_psd = CASE_STUDY / "Kaveri_Monsoon_Launch_Campaign.psd"
    if kaveri_psd.exists():
        res_k = run([sys.executable, str(PSD_CHECKER), "--psd", str(kaveri_psd), "--min-text-layers", "4"])
        assert_true(res_k.returncode == 0, f"Kaveri PSD audit failed:\n{res_k.stdout}\n{res_k.stderr}")

        # Negative test: trigger --require-visible miss and --require-hidden fail
        res_miss = run([sys.executable, str(PSD_CHECKER), "--psd", str(kaveri_psd), "--require-visible", "NonExistentLayer"])
        assert_true(res_miss.returncode != 0, "--require-visible missing layer must fail")

        res_hid = run([sys.executable, str(PSD_CHECKER), "--psd", str(kaveri_psd), "--require-hidden", "BG"])
        assert_true(res_hid.returncode != 0, "--require-hidden on visible BG must fail")

        # Negative test: confirm audit_psd rejects underscores & robotic text names
        sys.path.insert(0, str(PSD_CHECKER.parent))
        import verify_psd_pixel_diff as psd_mod

        class FakeText:
            kind = "type"
            name = "Headline"
            text = "Actual Copy"
            visible = True
            def is_visible(self): return True
            def is_group(self): return False

        class FakeShape:
            kind = "shape"
            name = "Bad_Underscore_Name"
            visible = True
            def is_visible(self): return True
            def is_group(self): return False

        class FakePSD(list):
            width = 100
            height = 100

        orig_open = psd_mod.PSDImage.open
        try:
            psd_mod.PSDImage.open = staticmethod(lambda _p: FakePSD([FakeShape(), FakeText()]))
            errs = psd_mod.audit_psd(kaveri_psd)
        finally:
            psd_mod.PSDImage.open = orig_open
        assert_true(any("Underscore" in e for e in errs), f"Expected underscore error, got {errs}")
        assert_true(any("Generic text layer name" in e for e in errs), f"Expected generic text name error, got {errs}")
        print("  OK verify_psd_pixel_diff.py (incl. Kaveri PSD layer/naming/visibility checks)")
    else:
        print("  OK verify_psd_pixel_diff.py (PNG diff checks; Kaveri PSD not present)")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="ads_tests_") as td:
        tmp = Path(td)
        test_scaffolder(tmp)
        test_installers(tmp)
        test_font_auditor(tmp)
        test_mp4_checker(tmp)
        test_psd_checker(tmp)
    print("\nALL TESTS PASSED")


if __name__ == "__main__":
    main()

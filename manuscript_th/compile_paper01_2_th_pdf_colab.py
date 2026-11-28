#!/usr/bin/env python3
"""
VeriShield Paper 1.2 (ARH-Gate) — Google Colab Thai XeLaTeX PDF Compiler
Local-NVMe-First (/content/work/) compliant per AGENTS.md & Step 4A-2.

Workflow:
  1. Ensures XeLaTeX + BibTeX + poppler-utils + `fonts-tlwg` (`Garuda` / `Tlwg Typewriter`) + `DejaVu Sans` are installed.
  2. Generates 4 Thai-labeled 300 DPI figures into `figures_th/` from real `summary_metrics_p12.json`.
  3. Compiles `main_th.tex` -> `paper-01-2-anti-reward-hacking-th.pdf` (verifying 41/41 BibTeX items).
  4. Verifies embedded fonts (`pdffonts`: DejaVuSans) and Unicode text (`pdftotext`: Kunčak, Timothé, 0 boxes).
  5. Auto-downloads `paper-01-2-anti-reward-hacking-th.pdf` when executed with `%run` in Colab.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

WORK_DIR = Path("/content/work/paper01_2_th_build")
EXPECTED_BIBITEMS = 41
FIG_NAMES = [
    "fig1-arh-gate-architecture.png",
    "fig2-two-tier-lb-grpo-flow.png",
    "fig3-rq1-redteam-and-ablation.png",
    "fig4-rq3-lb-grpo-tradeoff.png",
]


def run_cmd(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    print(f"$ {' '.join(cmd)}")
    res = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if res.returncode != 0 and check:
        print(res.stdout[-3500:])
        print(res.stderr[-3500:], file=sys.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}")
    return res


def ensure_xelatex_and_thai_fonts() -> None:
    has_xelatex = shutil.which("xelatex") is not None
    has_bibtex = shutil.which("bibtex") is not None
    has_pdftotext = shutil.which("pdftotext") is not None
    has_pdffonts = shutil.which("pdffonts") is not None
    has_tlwg = False
    has_dejavu = False
    if shutil.which("fc-list"):
        chk = run_cmd(["fc-list", ":lang=th"], check=False)
        has_tlwg = "Garuda" in chk.stdout and "Tlwg Typewriter" in chk.stdout
        chk_en = run_cmd(["fc-list", "DejaVu Sans"], check=False)
        has_dejavu = "DejaVu Sans" in chk_en.stdout

    if has_xelatex and has_bibtex and has_pdftotext and has_pdffonts and has_tlwg and has_dejavu:
        print("XeLaTeX + BibTeX + poppler-utils + TLWG Thai fonts + DejaVu Sans already installed.")
        return

    print("Installing XeLaTeX + poppler-utils + Thai fonts + DejaVu Sans on Colab local NVMe...")
    # Some Colab third-party repos (e.g. cloud.r-project.org CRAN) occasionally fail during mirror sync
    # with exit code 100; do not abort if Ubuntu main/universe indices are still usable.
    upd = run_cmd(["apt-get", "update", "-qq", "-o", "Acquire::Retries=3"], check=False)
    if upd.returncode != 0:
        print("[Warn] apt-get update returned non-zero (likely third-party CRAN mirror sync); continuing with apt-get install...")
    run_cmd([
        "apt-get", "install", "-y", "-qq", "--no-install-recommends", "--fix-missing",
        "texlive-xetex",
        "texlive-lang-other",
        "texlive-latex-recommended",
        "texlive-latex-extra",
        "texlive-fonts-recommended",
        "texlive-bibtex-extra",
        "texlive-science",
        "poppler-utils",
        "fonts-dejavu-core",
        "fontconfig",
    ])
    for opt_pkg in ("fonts-thai-tlwg", "fonts-tlwg", "fonts-dejavu"):
        run_cmd(["apt-get", "install", "-y", "-qq", "--no-install-recommends", opt_pkg], check=False)
    run_cmd(["fc-cache", "-f"])
    chk_dejavu = run_cmd(["fc-list", "DejaVu Sans"], check=False)
    if "DejaVu Sans" not in chk_dejavu.stdout:
        raise RuntimeError("DejaVu Sans font is missing after installation.")


def locate_sources(script_dir: Path) -> tuple[Path, Path, Path, Path]:
    candidates = [
        script_dir,
        Path("/content"),
        Path("/content/manuscript_th_p12"),
        Path("/content/work/src"),
        Path("/content/work/src/manuscript_th_p12"),
    ]
    tex_src = bib_src = plot_src = summary_src = None
    for base in candidates:
        if (base / "main_th.tex").exists() and (base / "references.bib").exists():
            tex_src = base / "main_th.tex"
            bib_src = base / "references.bib"
            if (base / "plot_paper01_2_figures_th.py").exists():
                plot_src = base / "plot_paper01_2_figures_th.py"
            if (base / "summary_metrics_p12.json").exists():
                summary_src = base / "summary_metrics_p12.json"
            elif (base.parent / "results_p12" / "results" / "summary_metrics_p12.json").exists():
                summary_src = base.parent / "results_p12" / "results" / "summary_metrics_p12.json"
            break

    if not tex_src or not bib_src or not plot_src or not summary_src:
        raise FileNotFoundError(
            "Missing required files (main_th.tex, references.bib, plot_paper01_2_figures_th.py, summary_metrics_p12.json)."
        )
    return tex_src, bib_src, plot_src, summary_src


def stage_workspace(tex_src: Path, bib_src: Path, plot_src: Path, summary_src: Path) -> None:
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    (WORK_DIR / "figures_th").mkdir(parents=True, exist_ok=True)
    shutil.copy2(tex_src, WORK_DIR / "main_th.tex")
    shutil.copy2(bib_src, WORK_DIR / "references.bib")
    shutil.copy2(plot_src, WORK_DIR / "plot_paper01_2_figures_th.py")
    shutil.copy2(summary_src, WORK_DIR / "summary_metrics_p12.json")
    print(f"Staged Paper 1.2 Thai XeLaTeX build workspace in {WORK_DIR} (Local NVMe).")


def generate_thai_figures() -> None:
    run_cmd(
        [
            sys.executable,
            str(WORK_DIR / "plot_paper01_2_figures_th.py"),
            "--summary-json",
            str(WORK_DIR / "summary_metrics_p12.json"),
            "--out-dir",
            str(WORK_DIR / "figures_th"),
        ],
        cwd=WORK_DIR,
    )
    for name in FIG_NAMES:
        p = WORK_DIR / "figures_th" / name
        if not p.exists():
            raise FileNotFoundError(f"Expected generated Thai figure missing: {p}")


def build_overleaf_zip(out_zip: Path) -> None:
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(WORK_DIR / "main_th.tex", arcname="main_th.tex")
        zf.write(WORK_DIR / "references.bib", arcname="references.bib")
        for name in FIG_NAMES:
            zf.write(WORK_DIR / "figures_th" / name, arcname=f"figures_th/{name}")
    print(f"Created Overleaf-ready Thai bundle: {out_zip} ({out_zip.stat().st_size / 1024:.1f} KB)")


def compile_thai_pdf() -> Path:
    tex_text = (WORK_DIR / "main_th.tex").read_text(encoding="utf-8")
    included_figs = re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", tex_text)
    expected_figs = [f"figures_th/{name}" for name in FIG_NAMES]
    if included_figs != expected_figs:
        raise RuntimeError(
            f"QA check failed: main_th.tex figures {included_figs} != expected Thai figures {expected_figs}"
        )

    xelatex = ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main_th.tex"]
    run_cmd(xelatex, cwd=WORK_DIR)
    run_cmd(["bibtex", "main_th"], cwd=WORK_DIR)
    run_cmd(xelatex, cwd=WORK_DIR)
    run_cmd(xelatex, cwd=WORK_DIR)

    log_text = (WORK_DIR / "main_th.log").read_text(encoding="utf-8", errors="replace")
    undef_cites = re.findall(r"Citation `([^']+)' on page \d+ undefined", log_text)
    undef_refs = re.findall(r"Reference `([^']+)' on page \d+ undefined", log_text)
    bbl_text = (WORK_DIR / "main_th.bbl").read_text(encoding="utf-8", errors="replace")
    bibitem_count = len(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{", bbl_text))

    print(f"Compiled Thai PDF: {WORK_DIR / 'main_th.pdf'}")
    print(f"Verified BibTeX entries rendered: {bibitem_count}/{EXPECTED_BIBITEMS}")
    if undef_cites or undef_refs or bibitem_count != EXPECTED_BIBITEMS:
        raise RuntimeError(
            f"QA check failed: undef_cites={undef_cites}, undef_refs={undef_refs}, "
            f"bibitems={bibitem_count}/{EXPECTED_BIBITEMS}"
        )

    out_pdf = WORK_DIR / "paper-01-2-anti-reward-hacking-th.pdf"
    shutil.copy2(WORK_DIR / "main_th.pdf", out_pdf)

    fonts_res = run_cmd(["pdffonts", str(out_pdf)], cwd=WORK_DIR)
    print(fonts_res.stdout)
    if "DejaVuSans" not in fonts_res.stdout:
        raise RuntimeError("QA check failed: DejaVuSans not embedded in compiled PDF.")

    txt_res = run_cmd(["pdftotext", str(out_pdf), "-"], cwd=WORK_DIR)
    for token in ("Kunčak", "Timothé"):
        if token not in txt_res.stdout:
            raise RuntimeError(f"QA check failed: '{token}' missing from extracted PDF text.")
    if "\ufffd" in txt_res.stdout or "□" in txt_res.stdout:
        raise RuntimeError("QA check failed: replacement character or missing-glyph box detected in PDF text.")
    print("Verified Unicode glyphs in PDF (pdffonts: DejaVuSans embedded; pdftotext: Kunčak & Timothé OK, 0 missing boxes).")

    return out_pdf


def auto_download_if_colab(file_path: Path) -> None:
    """Auto-download artifact when executed inside an active IPython/Colab kernel (`%run`)."""
    try:
        from IPython import get_ipython  # type: ignore
        ip = get_ipython()
        if ip is not None and getattr(ip, "kernel", None) is not None:
            from google.colab import files  # type: ignore
            print(f"[Auto-Download] Triggering browser download for {file_path.name}...")
            files.download(str(file_path))
            return
    except Exception as exc:
        print(f"[Auto-Download] Skipped ({exc}); please download manually from Files sidebar.")


def main() -> None:
    ensure_xelatex_and_thai_fonts()
    tex_src, bib_src, plot_src, summary_src = locate_sources(Path(__file__).resolve().parent)
    stage_workspace(tex_src, bib_src, plot_src, summary_src)
    generate_thai_figures()
    out_zip = WORK_DIR / "paper01_2-th-overleaf-bundle.zip"
    build_overleaf_zip(out_zip)
    out_pdf = compile_thai_pdf()
    print(
        f"\nSUCCESS!\n"
        f"- Thai PDF: {out_pdf}\n"
        f"- Overleaf ZIP: {out_zip}\n"
        f"Download from Colab left Files sidebar (/content/work/paper01_2_th_build/)."
    )
    auto_download_if_colab(out_pdf)


if __name__ == "__main__":
    main()

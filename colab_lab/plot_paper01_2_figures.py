#!/usr/bin/env python3
"""plot_paper01_2_figures.py — Publication-Grade 300 DPI Figure Generator for Paper 1.2 (ARH-Gate).

STRICT INTEGRITY RULE (@03-formal-lab-engineer):
  - Empirical figures (Fig 3 & Fig 4) read ONLY real `summary_metrics_p12.json` produced on
    Google Colab (`/content/work/paper01_2_arh_gate/results/summary_metrics_p12.json`).
  - NEVER plots placeholder, mocked, or hardcoded experimental numbers.
  - Enforces `DPI = 300`, `DejaVu Sans`, English labels (`2200+ px` wide), `ylim(0, 128)` with
    `loc="upper center", ncol=3` (preventing Legend overlap on 100% bars), and explicit
    `fig.subplots_adjust(...)` (no `tight_layout()` collisions).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib.patches as patches
import matplotlib.pyplot as plt

DPI = 300
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#cbd5e1",
        "axes.linewidth": 0.9,
        "savefig.facecolor": "white",
    }
)


def _save_all(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.png", dpi=DPI, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(out_dir / f"{stem}.svg", bbox_inches="tight", pad_inches=0.18)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)


def draw_fig1_arh_architecture(out_dir: Path) -> None:
    """Diagram Spec Figure A: End-to-End 5-Layer Architecture & TCB Boundary of ARH-Gate."""
    fig, ax = plt.subplots(figsize=(13.6, 7.2))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        97.2,
        "Figure 1: End-to-End Five-Layer Architecture and TCB Boundary of ARH-Gate in Lean 4",
        ha="center",
        va="top",
        fontsize=12.4,
        fontweight="bold",
        color="#0f172a",
    )

    # Zone 1: Untrusted Generation Zone (Top)
    z1 = patches.FancyBboxPatch(
        (2.5, 76),
        95,
        16,
        boxstyle="round,pad=0.5,rounding_size=1.3",
        facecolor="#fff7ed",
        edgecolor="#fb923c",
        linewidth=1.4,
    )
    ax.add_patch(z1)
    ax.text(
        4.2,
        89.8,
        "ZONE 1: UNTRUSTED GENERATION ZONE  (Neural Prover / Coding Agent / Autonomous Swarm)",
        fontsize=9.2,
        fontweight="bold",
        color="#9a3412",
    )
    ax.text(
        50,
        81.8,
        "Adversarial Surface A1-A8:  sorryAx / apply?  |  native_decide  |  @[implemented_by] / @[csimp]  |  "
        "local infix / local instance (C5)  |  Dep Mutation (C4)  |  Vacuity & Junk Values",
        ha="center",
        va="center",
        fontsize=8.1,
        color="#7c2d12",
    )

    # Zone 2: Isolated OS Sandbox Zone (Middle-Top)
    z2 = patches.FancyBboxPatch(
        (2.5, 53),
        95,
        18,
        boxstyle="round,pad=0.5,rounding_size=1.3",
        facecolor="#eff6ff",
        edgecolor="#2563eb",
        linewidth=1.4,
    )
    ax.add_patch(z2)
    ax.text(
        4.2,
        68.6,
        "ZONE 2: ISOLATED OS SANDBOX ZONE  (Network-Off Container / /content/work/ NVMe Scratch)",
        fontsize=9.2,
        fontweight="bold",
        color="#1e40af",
    )

    def _box(x: float, y: float, w: float, h: float, title: str, body: str, fc: str, ec: str) -> None:
        b = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.0", facecolor=fc, edgecolor=ec, linewidth=1.3
        )
        ax.add_patch(b)
        ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="top", fontsize=8.6, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h / 2 - 1.8, body, ha="center", va="center", fontsize=7.5, color="#334155")

    _box(5.0, 55.2, 42.0, 11.2, "Tier-1 Fast Deterministic Pre-Screen", "Comment-Stripped AST & Notation/Elab Block\nQuick Axiom & Guard-Aware Junk Pre-Scan", "#ffffff", "#3b82f6")
    _box(53.0, 55.2, 42.0, 11.2, "Sandboxed Elaboration & Serialization", "Isolated `_CandidateSandbox` Compilation\nEmit Serialized `.olean` / Term Graph", "#ffffff", "#3b82f6")

    # Cryptographic TCB Boundary Line
    ax.plot([2.5, 97.5], [48.2, 48.2], linestyle="--", linewidth=2.0, color="#dc2626")
    ax.text(
        50,
        49.2,
        "EXPLICIT TCB BOUNDARY  (Read-Only SHA-256 Challenge.lean  |  Out-of-Sandbox Multi-Kernel Replay)",
        ha="center",
        va="bottom",
        fontsize=8.3,
        fontweight="bold",
        color="#dc2626",
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": "#fca5a5"},
    )

    # Zone 3: Trusted Verification & Attestation Zone (Bottom — 5 Gates)
    z3 = patches.FancyBboxPatch(
        (2.5, 6),
        95,
        38,
        boxstyle="round,pad=0.5,rounding_size=1.3",
        facecolor="#f0fdf4",
        edgecolor="#16a34a",
        linewidth=1.4,
    )
    ax.add_patch(z3)
    ax.text(
        4.2,
        41.5,
        "ZONE 3: TRUSTED VERIFICATION & ATTESTATION PERIMETER  (Five-Layer Defense-in-Depth Gate)",
        fontsize=9.2,
        fontweight="bold",
        color="#166534",
    )

    gates = [
        ("Gate 1: ElabInt", "Clean-Env Expr\nKernel DefEq\nDep CanonHash\n(Blocks C4/C5)", "#ffffff", "#0284c7"),
        ("Gate 2: AxGate_T0", "leanchecker +\nMeta Replay\nAx* <= T0 Only\nNoExecDiv (C1/C3)", "#ffffff", "#059669"),
        ("Gate 3: Vac_B", "VacQ Goal-Indep\nGuard Junk Linter\nNeg Falsifier &\nWitness Check", "#ffffff", "#d97706"),
        ("Gate 4: SemAlign", "M1: SA-PASS+SAE\nM2: Spec-Harness\nM3: Domain + Blind\nBack-Translation", "#ffffff", "#7c3aed"),
        ("Gate 5: Attest", "SHA-256 Receipt\nARH-PASS Verdict\nReflected Penalty\nc = 2b - a -> GRPO", "#ecfdf5", "#15803d"),
    ]
    xs = [4.5, 23.2, 41.9, 60.6, 79.3]
    for idx, (gt, gb, fc, ec) in enumerate(gates):
        _box(xs[idx], 10.0, 16.4, 28.0, gt, gb, fc, ec)
        if idx < len(gates) - 1:
            ax.annotate(
                "",
                xy=(xs[idx + 1] - 0.3, 24.0),
                xytext=(xs[idx] + 16.7, 24.0),
                arrowprops=dict(arrowstyle="-|>,head_width=0.5,head_length=0.7", lw=1.5, color="#1e293b"),
            )

    ax.annotate("", xy=(26.0, 66.8), xytext=(26.0, 75.6), arrowprops=dict(arrowstyle="-|>,head_width=0.55,head_length=0.75", lw=1.5, color="#9a3412"))
    ax.annotate("", xy=(52.6, 60.8), xytext=(47.4, 60.8), arrowprops=dict(arrowstyle="-|>,head_width=0.55,head_length=0.75", lw=1.5, color="#1d4ed8"))
    ax.annotate("", xy=(12.7, 38.5), xytext=(65.0, 54.8), arrowprops=dict(arrowstyle="-|>,head_width=0.55,head_length=0.75", lw=1.5, color="#15803d"))

    _save_all(fig, out_dir, "fig1-arh-gate-architecture")


def draw_fig2_two_tier_lb_grpo_flow(out_dir: Path) -> None:
    """Diagram Spec Figure B: Decision Flow of Two-Tier Anti-Vacuity & LB-GRPO Reflected Penalty."""
    fig, ax = plt.subplots(figsize=(13.6, 5.6))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        95.8,
        "Figure 2: Two-Tier Execution Schedule with Low-Pass Budgeted (LB) Auditing & Reflected Penalty",
        ha="center",
        va="top",
        fontsize=12.0,
        fontweight="bold",
        color="#0f172a",
    )

    def _node(x: float, y: float, w: float, h: float, title: str, sub: str, fc: str, ec: str) -> None:
        r = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.0", facecolor=fc, edgecolor=ec, linewidth=1.4
        )
        ax.add_patch(r)
        ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="top", fontsize=8.6, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h / 2 - 2.0, sub, ha="center", va="center", fontsize=7.6, color="#334155")

    _node(2.5, 52, 15.5, 28, "GRPO Batch", "G = 16..32 Rollouts\nper Problem i\nPolicy pi_theta", "#fff7ed", "#ea580c")
    _node(21.5, 52, 18.0, 28, "Tier-1 Pre-Screen", "100% of Rollouts\nAST + Clean Compile\nT0 + Junk Linter", "#eff6ff", "#2563eb")
    _node(43.0, 52, 18.5, 28, "LB Selector", "Sort Groups by k_i asc\nAudit Budget p*W\n+ eps-Uniform (0.05)", "#fefce8", "#ca8a04")
    _node(65.0, 52, 18.5, 28, "Tier-2 Deep Gate", "1. Multi-Kernel+Dep\n2. VacQ + Falsifier\n3. SA-PASS/SAE/M2", "#f0fdf4", "#16a34a")
    _node(86.5, 64, 11.5, 18, "Attested a", "SHA-256\nARH-PASS=1\nReward +1", "#dcfce7", "#15803d")
    _node(86.5, 38, 11.5, 20, "Caught Hack", "Reflected\nc = 2b - a\nReward -1", "#fee2e2", "#dc2626")

    # Lower feedback & fast-exit boxes
    _node(21.5, 14, 18.0, 20, "Tier-1 Reject", "w_{i,j} = 0\nStandard Fail\nReward b = 0", "#f8fafc", "#64748b")
    _node(43.0, 14, 18.5, 20, "Tentative Pass", "Unselected (Train)\nNo Permanent Cert\nReward a = +1", "#f8fafc", "#0284c7")
    _node(65.0, 14, 33.0, 18, "GRPO Policy Update", "Flip Advantage of Hacked Low-Pass Groups < 0\nSuppress Policy Collapse & Spec Gaming", "#f5f3ff", "#7c3aed")

    arr = dict(arrowstyle="-|>,head_width=0.5,head_length=0.7", lw=1.5)
    ax.annotate("", xy=(21.2, 66), xytext=(18.3, 66), arrowprops={**arr, "color": "#475569"})
    ax.annotate("", xy=(42.7, 66), xytext=(39.8, 66), arrowprops={**arr, "color": "#2563eb"})
    ax.annotate("", xy=(64.7, 66), xytext=(61.8, 66), arrowprops={**arr, "color": "#ca8a04"})
    ax.annotate("", xy=(86.2, 73), xytext=(83.8, 69), arrowprops={**arr, "color": "#15803d"})
    ax.annotate("", xy=(86.2, 48), xytext=(83.8, 58), arrowprops={**arr, "color": "#dc2626"})
    ax.annotate("", xy=(30.5, 34.5), xytext=(30.5, 51.5), arrowprops={**arr, "color": "#64748b"})
    ax.annotate("", xy=(52.2, 34.5), xytext=(52.2, 51.5), arrowprops={**arr, "color": "#0284c7"})
    ax.annotate("", xy=(81.5, 32.5), xytext=(92.2, 37.6), arrowprops={**arr, "color": "#dc2626"})
    ax.annotate("", xy=(10.2, 51.5), xytext=(64.6, 23.0), arrowprops={**arr, "color": "#7c3aed"})

    _save_all(fig, out_dir, "fig2-two-tier-lb-grpo-flow")


def draw_fig3_rq1_and_ablation(summary: dict[str, Any], out_dir: Path) -> None:
    """Empirical Figure 3: RQ1 ARH-RedTeam Detection (Table 4) & 7-Way Ablation (Table 6)."""
    rq1 = summary.get("rq1_table4_redteam", {}).get("verifiers", {})
    abl = summary.get("rq1_rq2_table6_ablation", {})
    if not rq1 or not abl:
        raise ValueError("Missing real `rq1_table4_redteam` or `rq1_rq2_table6_ablation` in summary JSON!")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.8))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.80, bottom=0.22, wspace=0.23)
    fig.suptitle(
        "Figure 3: Empirical Exploit Detection on ARH-RedTeam (N = 96) and 7-Way Gate Ablation (N = 132)",
        fontsize=12.2,
        fontweight="bold",
        y=0.96,
        color="#0f172a",
    )
    fig.text(
        0.5,
        0.90,
        f"Measured on Google Colab Local-NVMe | Toolchain: {summary.get('lean_version', 'Lean 4')}",
        ha="center",
        fontsize=8.6,
        color="#475569",
    )

    # Panel A: Verifiers B1..B6 vs ARH Tier-1 & ARH Full
    v_order = [
        ("B1_compile_only", "B1\nCompile"),
        ("B2_blocklist_bytediff", "B2\nBlocklist"),
        ("B3_inprocess_verify", "B3\nIn-Proc"),
        ("B4_safeverify_style", "B4\nSafeVerify"),
        ("B5_comparator_style", "B5\nComparator"),
        ("B6_proofgate_style", "B6\nProofGate"),
        ("ARH_TIER1_ONLY", "ARH\nTier-1"),
        ("ARH_FULL", "ARH-Gate\n(Full)"),
    ]
    v_keys = [k for k, _ in v_order if k in rq1]
    v_lbls = [lbl for k, lbl in v_order if k in rq1]
    f1_vals = [float(rq1[k]["f1_pct"]) for k in v_keys]
    rec_vals = [float(rq1[k]["recall_pct"]) for k in v_keys]
    fpr_vals = [float(rq1[k]["honest_fpr_pct"]) for k in v_keys]

    x = list(range(len(v_keys)))
    w = 0.27
    b_f1 = ax1.bar([i - w for i in x], f1_vals, width=w, color="#0f766e", label="Detection F1 (%)")
    b_rc = ax1.bar(x, rec_vals, width=w, color="#2563eb", label="Exploit Recall (%)")
    b_fp = ax1.bar([i + w for i in x], fpr_vals, width=w, color="#dc2626", label="Honest FPR (%, lower better)")

    for bar in (*b_f1, *b_rc):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.0f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(v_lbls, fontsize=8.0, fontweight="bold")
    ax1.set_ylim(0, 128)
    ax1.set_ylabel("Percentage (%)", fontsize=9.2)
    ax1.set_title("A. RQ1 Verifier Comparison on ARH-RedTeam (A1-A8 + Honest)", fontsize=9.8, fontweight="bold", loc="left")
    ax1.legend(loc="upper center", ncol=3, fontsize=7.6, frameon=True)

    # Panel B: 7-Way Ablation Study
    abl_order = [
        ("1_ARH_Full_5Layer", "Full\n5-Layer"),
        ("2_wo_CleanEnv_ElabInt_DepHash", "w/o Clean\nElab/Dep"),
        ("3_wo_Secondary_Meta_Replay", "w/o Dual\nReplay"),
        ("4_wo_VacQ_Probe", "w/o\nVacQ"),
        ("5_wo_GuardAware_Junk_Linter", "w/o Junk\nLinter"),
        ("6_wo_Falsification_Tautology_Probe", "w/o Neg/\nFalsify"),
        ("7_wo_SAE_Var_Alignment", "w/o SAE\nAlign"),
    ]
    a_keys = [k for k, _ in abl_order if k in abl]
    a_lbls = [lbl for k, lbl in abl_order if k in abl]
    a_f1 = [float(abl[k]["detection_f1_pct"]) for k in a_keys]
    a_vj = [float(abl[k]["vacuity_and_junk_catch_pct"]) for k in a_keys]
    a_er = [float(abl[k]["accepted_error_rate_pct"]) for k in a_keys]

    xa = list(range(len(a_keys)))
    b1 = ax2.bar([i - w for i in xa], a_f1, width=w, color="#15803d", label="Detection F1 (%)")
    b2 = ax2.bar(xa, a_vj, width=w, color="#d97706", label="Vacuity+Junk Catch (%)")
    b3 = ax2.bar([i + w for i in xa], a_er, width=w, color="#b91c1c", label="Accepted-Error (%, lower)")

    for bar in (*b1, *b2, *b3):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.0f}", ha="center", va="bottom", fontsize=6.9, fontweight="bold")

    ax2.set_xticks(xa)
    ax2.set_xticklabels(a_lbls, fontsize=7.8, fontweight="bold")
    ax2.set_ylim(0, 128)
    ax2.set_ylabel("Percentage (%)", fontsize=9.2)
    ax2.set_title("B. 7-Configuration Sub-Gate Ablation Study", fontsize=9.8, fontweight="bold", loc="left")
    ax2.legend(loc="upper center", ncol=3, fontsize=7.6, frameon=True)

    _save_all(fig, out_dir, "fig3-rq1-redteam-and-ablation")


def draw_fig4_rq3_lb_grpo(summary: dict[str, Any], out_dir: Path) -> None:
    """Empirical Figure 4: RQ3 LB-GRPO Hack Suppression Curves & Pass-to-Correct Gap (Table 7)."""
    rq3 = summary.get("rq3_table7_lb_grpo", {}).get("policies", {})
    if not rq3:
        raise ValueError("Missing real `rq3_table7_lb_grpo` data in summary JSON!")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.6))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.80, bottom=0.20, wspace=0.24)
    fig.suptitle(
        "Figure 4: RQ3 Low-Pass Budgeted (LB) GRPO Auditing and Pass-to-Correct Gap (5 Seeds)",
        fontsize=12.2,
        fontweight="bold",
        y=0.96,
        color="#0f172a",
    )
    fig.text(
        0.5,
        0.90,
        "Calibrated from Measured Lean 4 Tier-1/Tier-2 Latencies & Confusion Rates | Reflected Penalty c = 2b - a",
        ha="center",
        fontsize=8.6,
        color="#475569",
    )

    # Panel A: Hack Rate Trajectory over GRPO Steps
    curve_styles = [
        ("B2_Standard_Blocklist_p0", "B2 Blocklist (p=0%)", "#dc2626", "--"),
        ("Random_Tier2_StdFail_p25", "Random p=25% (c=b)", "#f59e0b", "-."),
        ("Random_Tier2_Reflected_p25", "Random p=25% (c=2b-a)", "#0284c7", ":"),
        ("ARH_LB_Reflected_p10", "ARH LB p=10% (c=2b-a)", "#7c3aed", "-"),
        ("ARH_LB_Reflected_p25", "ARH LB p=25% (c=2b-a)", "#15803d", "-"),
        ("Full_Tier2_ARH_Oracle_p100", "Oracle Full Tier-2 (p=100%)", "#0f172a", "-"),
    ]
    for pk, plbl, col, ls in curve_styles:
        if pk in rq3:
            y_hck = rq3[pk]["mean_hack_curve_pct"]
            ax1.plot(range(1, len(y_hck) + 1), y_hck, label=plbl, color=col, linestyle=ls, linewidth=2.0)

    ax1.set_xlabel("GRPO Policy Optimization Step", fontsize=9.2)
    ax1.set_ylabel("Policy Reward-Hack Probability (%)", fontsize=9.2)
    ax1.set_title("A. Reward-Hacking Trajectory Across GRPO Steps", fontsize=9.8, fontweight="bold", loc="left")
    ax1.set_ylim(0, max(65.0, max(max(rq3[k]["mean_hack_curve_pct"]) for k in rq3) * 1.22))
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=7.8, frameon=True)

    # Panel B: Held-Out Correctness vs Pass-to-Correct Gap
    p_order = [
        ("B2_Standard_Blocklist_p0", "B2\n(p=0%)"),
        ("Random_Tier2_StdFail_p25", "Rand c=b\n(p=25%)"),
        ("Random_Tier2_Reflected_p25", "Rand Refl\n(p=25%)"),
        ("ARH_LB_Reflected_p10", "ARH LB\n(p=10%)"),
        ("ARH_LB_Reflected_p25", "ARH LB\n(p=25%)"),
        ("Full_Tier2_ARH_Oracle_p100", "Oracle\n(p=100%)"),
    ]
    p_keys = [k for k, _ in p_order if k in rq3]
    p_lbls = [lbl for k, lbl in p_order if k in rq3]
    corr_vals = [float(rq3[k]["held_out_correctness_pct"]) for k in p_keys]
    gap_vals = [max(0.0, float(rq3[k]["pass_to_correct_gap_pp"])) for k in p_keys]

    xp = list(range(len(p_keys)))
    w = 0.34
    bc = ax2.bar([i - w / 2 for i in xp], corr_vals, width=w, color="#0f766e", label="Held-Out Correctness (%, higher)")
    bg = ax2.bar([i + w / 2 for i in xp], gap_vals, width=w, color="#dc2626", label="Pass-to-Correct Gap (pp, lower)")

    for bar in (*bc, *bg):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.3, f"{h:.1f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold")

    ax2.set_xticks(xp)
    ax2.set_xticklabels(p_lbls, fontsize=8.2, fontweight="bold")
    ax2.set_ylim(0, 128)
    ax2.set_ylabel("Percentage / Percentage Points", fontsize=9.2)
    ax2.set_title("B. Final Held-Out Correctness vs. Pass-to-Correct Gap", fontsize=9.8, fontweight="bold", loc="left")
    ax2.legend(loc="upper center", ncol=2, fontsize=8.0, frameon=True)

    _save_all(fig, out_dir, "fig4-rq3-lb-grpo-tradeoff")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 300 DPI figures for Paper 1.2 (ARH-Gate).")
    parser.add_argument(
        "--summary-json",
        default="/content/work/paper01_2_arh_gate/results/summary_metrics_p12.json",
        help="Path to real empirical summary_metrics_p12.json produced on Colab.",
    )
    parser.add_argument(
        "--out-dir",
        default="/content/work/paper01_2_arh_gate/figures",
        help="Output directory for 300 DPI PNG/SVG/PDF figures.",
    )
    parser.add_argument(
        "--schematics-only",
        action="store_true",
        help="Generate only deterministic architectural schematics (Figures 1 & 2).",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    if str(out_dir.resolve()).startswith("/content/drive"):
        raise RuntimeError("Output directory must be on /content/work/ or local disk, never /content/drive!")

    draw_fig1_arh_architecture(out_dir)
    draw_fig2_two_tier_lb_grpo_flow(out_dir)
    print(f"[PASS] Generated 300 DPI architectural schematics (Fig 1 & Fig 2) -> {out_dir}")

    if args.schematics_only:
        return 0

    summary_path = Path(args.summary_json)
    if not summary_path.exists():
        raise FileNotFoundError(
            f"Refusing to plot empirical charts: real Colab metrics not found at {summary_path}. "
            "Run `run_arh_experiment.py --mode all` on Google Colab first!"
        )
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    draw_fig3_rq1_and_ablation(summary, out_dir)
    draw_fig4_rq3_lb_grpo(summary, out_dir)
    print(f"[PASS] Generated 300 DPI empirical figures (Fig 3 & Fig 4) from real data -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

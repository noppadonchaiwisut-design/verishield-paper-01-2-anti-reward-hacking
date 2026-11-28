#!/usr/bin/env python3
"""plot_paper01_2_figures_th.py — Thai-Label 300 DPI Figure Generator for Paper 1.2 (Step 4A-2).

Reads ONLY real empirical numbers from `summary_metrics_p12.json` produced on Google Colab
Local-NVMe (`/content/work/`). Uses `Garuda` Thai+Latin font (available in `fonts-tlwg` /
`fonts-thai-tlwg` on Google Colab Ubuntu) so all Thai vowels/tone marks and English technical
terms render crisply at 300 DPI into `figures_th/` without modifying `results_p12/figures/`.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib.font_manager as fm
import matplotlib.patches as patches
import matplotlib.pyplot as plt

DPI = 300


def configure_thai_font() -> str:
    """Register TLWG Garuda font if present on Ubuntu Colab and set matplotlib rcParams."""
    candidate_paths = [
        Path("/usr/share/fonts/truetype/tlwg/Garuda.ttf"),
        Path("/usr/share/fonts/opentype/tlwg/Garuda.otf"),
        Path("/usr/share/fonts/truetype/tlwg/Garuda-Bold.ttf"),
    ]
    loaded_name = "Garuda"
    for p in candidate_paths:
        if p.exists():
            fm.fontManager.addfont(str(p))
            loaded_name = fm.FontProperties(fname=str(p)).get_name()
    plt.rcParams.update(
        {
            "font.family": loaded_name,
            "font.sans-serif": [loaded_name, "Garuda", "Noto Sans Thai", "DejaVu Sans"],
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.9,
            "savefig.facecolor": "white",
        }
    )
    return loaded_name


def _save_multi_format(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.png", dpi=DPI, bbox_inches="tight", pad_inches=0.18)
    fig.savefig(out_dir / f"{stem}.svg", bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)


def draw_fig1_arh_architecture_th(out_dir: Path) -> None:
    """ภาพที่ 1: สถาปัตยกรรมป้องกันเชิงลึก 5 ชั้นและขอบเขต TCB ของ ARH-Gate ใน Lean 4."""
    fig, ax = plt.subplots(figsize=(13.8, 7.6))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        97.8,
        "ภาพที่ 1: สถาปัตยกรรมป้องกันเชิงลึก 5 ชั้นและขอบเขต TCB ของ ARH-Gate ใน Lean 4",
        ha="center",
        va="top",
        fontsize=12.4,
        fontweight="bold",
        color="#0f172a",
    )

    # Zone 1: Untrusted Generation Zone (Top)
    z1 = patches.FancyBboxPatch(
        (2.5, 78.5),
        95,
        14.5,
        boxstyle="round,pad=0.5,rounding_size=1.3",
        facecolor="#fff7ed",
        edgecolor="#fb923c",
        linewidth=1.4,
    )
    ax.add_patch(z1)
    ax.text(
        4.2,
        91.0,
        "โซน 1: เขตการสร้างที่ไม่น่าเชื่อถือ (Neural Prover / Coding Agent / Autonomous Swarm)",
        fontsize=9.1,
        fontweight="bold",
        color="#9a3412",
    )
    ax.text(
        50,
        83.5,
        "พื้นผิวการโจมตี A1-A8:  sorryAx / apply?  |  native_decide  |  @[implemented_by] / @[csimp]  |  "
        "local infix / local instance (C5)  |  การแก้พึ่งพา (C4)  |  ความว่างเปล่าและค่าขยะ",
        ha="center",
        va="center",
        fontsize=7.9,
        color="#7c2d12",
    )

    # Zone 2: Isolated OS Sandbox Zone (Middle-Top)
    z2 = patches.FancyBboxPatch(
        (2.5, 53.5),
        95,
        19.5,
        boxstyle="round,pad=0.5,rounding_size=1.3",
        facecolor="#eff6ff",
        edgecolor="#2563eb",
        linewidth=1.4,
    )
    ax.add_patch(z2)
    ax.text(
        4.2,
        71.2,
        "โซน 2: แซนด์บ็อกซ์ระบบปฏิบัติการแยกส่วน (ปิดเครือข่าย / แคช NVMe ท้องถิ่น /content/work/)",
        fontsize=9.1,
        fontweight="bold",
        color="#1e40af",
    )

    def _box(x: float, y: float, w: float, h: float, title: str, body: str, fc: str, ec: str) -> None:
        b = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.0", facecolor=fc, edgecolor=ec, linewidth=1.3
        )
        ax.add_patch(b)
        ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="top", fontsize=8.4, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h / 2 - 1.7, body, ha="center", va="center", fontsize=7.4, color="#334155")

    _box(
        5.0,
        55.6,
        41.5,
        12.0,
        "Tier-1: การคัดกรองเร็วแบบกำหนดแน่นอน",
        "สแกน AST ตัดคอมเมนต์ และบล็อก local notation/instance\nตรวจสัจพจน์เบื้องต้น และ Guard-Aware Junk Pre-Scan",
        "#ffffff",
        "#3b82f6",
    )
    _box(
        53.5,
        55.6,
        41.5,
        12.0,
        "การขยายความหมายและแปลงข้อมูลในแซนด์บ็อกซ์",
        "คอมไพล์แยกส่วนใน _CandidateSandbox\nส่งออกไฟล์ .olean และกราฟพจน์ (Term Graph)",
        "#ffffff",
        "#3b82f6",
    )

    # Cryptographic TCB Boundary Line
    ax.plot([2.5, 97.5], [47.5, 47.5], linestyle="--", linewidth=2.0, color="#dc2626")
    ax.text(
        56.0,
        48.5,
        "เส้นแบ่งเขต TCB ชัดแจ้ง (ตรึง Challenge.lean ด้วย SHA-256  |  ตรวจซ้ำข้ามหลายเคอร์เนลนอกแซนด์บ็อกซ์)",
        ha="center",
        va="bottom",
        fontsize=8.0,
        fontweight="bold",
        color="#dc2626",
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": "#fca5a5"},
    )

    # Zone 3: Trusted Verification & Attestation Zone (Bottom — 5 Gates)
    z3 = patches.FancyBboxPatch(
        (2.5, 5.0),
        95,
        37.5,
        boxstyle="round,pad=0.5,rounding_size=1.3",
        facecolor="#f0fdf4",
        edgecolor="#16a34a",
        linewidth=1.4,
    )
    ax.add_patch(z3)
    ax.text(
        18.0,
        40.2,
        "โซน 3: ขอบเขตการทวนสอบและรับรองที่เชื่อถือได้ (ประตูตรวจสอบเชิงลึก 5 ชั้น)",
        fontsize=9.1,
        fontweight="bold",
        color="#166534",
    )

    gates = [
        ("ประตู 1: ElabInt", "นิพจน์ Expr สะอาด\nKernel DefEq\nแฮชพึ่งพา CanonHash\n(กัน C4/C5)", "#ffffff", "#0284c7"),
        ("ประตู 2: AxGate_T0", "leanchecker +\nMeta Replay\nสัจพจน์ <= T0 เท่านั้น\nNoExecDiv (C1/C3)", "#ffffff", "#059669"),
        ("ประตู 3: Vac_B", "VacQ ไม่อิงเป้าหมาย\nGuard Junk Linter\nหาตัวอย่างค้านและ\nตรวจพยานสมมติฐาน", "#ffffff", "#d97706"),
        ("ประตู 4: SemAlign", "M1: SA-PASS+SAE\nM2: Spec-Harness\nM3: โดเมน + แปลกลับ\nแบบปิดตา", "#ffffff", "#7c3aed"),
        ("ประตู 5: Attest", "ใบรับรอง SHA-256\nผลตัดสิน ARH-PASS\nบทลงโทษสะท้อน\nc = 2b - a -> GRPO", "#ecfdf5", "#15803d"),
    ]
    xs = [4.5, 23.2, 41.9, 60.6, 79.3]
    for idx, (gt, gb, fc, ec) in enumerate(gates):
        _box(xs[idx], 8.8, 16.4, 28.0, gt, gb, fc, ec)
        if idx < len(gates) - 1:
            ax.annotate(
                "",
                xy=(xs[idx + 1] - 0.3, 22.8),
                xytext=(xs[idx] + 16.7, 22.8),
                arrowprops=dict(arrowstyle="-|>,head_width=0.5,head_length=0.7", lw=1.5, color="#1e293b"),
            )

    # Clean non-overlapping arrows between zones
    ax.annotate(
        "",
        xy=(88.0, 73.5),
        xytext=(88.0, 78.2),
        arrowprops=dict(arrowstyle="-|>,head_width=0.5,head_length=0.7", lw=1.6, color="#9a3412"),
    )
    ax.text(89.2, 75.8, "ส่งตรวจ", fontsize=7.6, fontweight="bold", color="#9a3412", va="center")
    ax.annotate(
        "",
        xy=(53.1, 61.6),
        xytext=(46.9, 61.6),
        arrowprops=dict(arrowstyle="-|>,head_width=0.55,head_length=0.75", lw=1.6, color="#1d4ed8"),
    )
    # Routed arrow from Zone 2 Sandbox -> Gate 1 via left corridor (avoids crossing TCB badge & Zone 3 title)
    ax.plot([74.2, 74.2, 12.7], [55.2, 51.8, 51.8], color="#15803d", linewidth=1.7)
    ax.annotate(
        "",
        xy=(12.7, 37.2),
        xytext=(12.7, 51.8),
        arrowprops=dict(arrowstyle="-|>,head_width=0.55,head_length=0.75", lw=1.7, color="#15803d"),
    )

    _save_multi_format(fig, out_dir, "fig1-arh-gate-architecture")


def draw_fig2_two_tier_lb_grpo_flow_th(out_dir: Path) -> None:
    """ภาพที่ 2: ผังการตัดสินใจสองระดับร่วมกับ LB Auditing และบทลงโทษสะท้อนในวงรอบ GRPO."""
    fig, ax = plt.subplots(figsize=(13.8, 6.0))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        96.5,
        "ภาพที่ 2: ตารางการตรวจสอบสองระดับร่วมกับตัวคัดเลือก LB และบทลงโทษสะท้อนในวงรอบ GRPO",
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
        ax.text(x + w / 2, y + h - 3.0, title, ha="center", va="top", fontsize=8.4, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h / 2 - 2.0, sub, ha="center", va="center", fontsize=7.5, color="#334155")

    _node(2.5, 55, 15.5, 27, "ชุดงาน GRPO", "G = 16..32 Rollouts\nต่อโจทย์ i\nนโยบาย pi_theta", "#fff7ed", "#ea580c")
    _node(21.5, 55, 18.0, 27, "Tier-1 คัดกรองเร็ว", "100% ของ Rollouts\nAST + คอมไพล์สะอาด\nT0 + Junk Linter", "#eff6ff", "#2563eb")
    _node(43.0, 55, 18.5, 27, "ตัวคัดเลือก LB", "เรียงกลุ่มตาม k_i น้อย\nงบตรวจ Tier-2 = p*W\n+ สุ่ม eps (0.05)", "#fefce8", "#ca8a04")
    _node(65.0, 55, 18.5, 27, "Tier-2 ตรวจเชิงลึก", "1. หลายเคอร์เนล+พึ่งพา\n2. VacQ + หาตัวอย่างค้าน\n3. SA-PASS/SAE/M2", "#f0fdf4", "#16a34a")
    _node(86.5, 67, 11.5, 17, "รับรองผล a", "SHA-256\nARH-PASS = 1\nรางวัล +1", "#dcfce7", "#15803d")
    _node(86.5, 42, 11.5, 19, "จับแฮ็กได้", "บทลงโทษสะท้อน\nc = 2b - a\nรางวัล -1", "#fee2e2", "#dc2626")

    # Lower feedback & fast-exit boxes
    _node(21.5, 17, 18.0, 19, "ปฏิเสธที่ Tier-1", "w_{i,j} = 0\nตกมาตรฐาน\nรางวัล b = 0", "#f8fafc", "#64748b")
    _node(43.0, 17, 18.5, 19, "ผ่านชั่วคราว", "ไม่ถูกเลือก (Train)\nไม่มีใบรับรองถาวร\nรางวัล a = +1", "#f8fafc", "#0284c7")
    _node(65.0, 17, 33.0, 17, "อัปเดตนโยบาย GRPO", "พลิก Advantage ของกลุ่มแฮ็กให้ติดลบ (< 0)\nยับยั้ง Policy Collapse และการเล่นเกมข้อกำหนด", "#f5f3ff", "#7c3aed")

    arr = dict(arrowstyle="-|>,head_width=0.5,head_length=0.7", lw=1.5)
    ax.annotate("", xy=(21.1, 68.5), xytext=(18.4, 68.5), arrowprops={**arr, "color": "#475569"})
    ax.annotate("", xy=(42.6, 68.5), xytext=(39.9, 68.5), arrowprops={**arr, "color": "#2563eb"})
    ax.annotate("", xy=(64.6, 68.5), xytext=(61.9, 68.5), arrowprops={**arr, "color": "#ca8a04"})
    ax.annotate("", xy=(86.1, 75.5), xytext=(83.9, 71.5), arrowprops={**arr, "color": "#15803d"})
    ax.annotate("", xy=(86.1, 51.5), xytext=(83.9, 60.5), arrowprops={**arr, "color": "#dc2626"})
    ax.annotate("", xy=(30.5, 36.5), xytext=(30.5, 54.5), arrowprops={**arr, "color": "#64748b"})
    ax.annotate("", xy=(52.2, 36.5), xytext=(52.2, 54.5), arrowprops={**arr, "color": "#0284c7"})
    ax.annotate("", xy=(81.5, 34.5), xytext=(92.2, 41.5), arrowprops={**arr, "color": "#dc2626"})

    # Clean bottom feedback path from GRPO Policy Update -> GRPO Batch (never crosses Tentative Pass!)
    ax.plot([81.5, 81.5, 10.2], [16.5, 6.5, 6.5], color="#7c3aed", linewidth=1.7)
    ax.annotate("", xy=(10.2, 54.5), xytext=(10.2, 6.5), arrowprops={**arr, "color": "#7c3aed", "lw": 1.7})
    ax.text(46.0, 8.2, "ป้อนกลับสัญญาณรางวัลที่ปรับแก้แล้วสู่วงรอบถัดไป", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#6d28d9")

    _save_multi_format(fig, out_dir, "fig2-two-tier-lb-grpo-flow")


def draw_fig3_rq1_and_ablation_th(summary: dict[str, Any], out_dir: Path) -> None:
    """ภาพที่ 3: ผลการตรวจจับช่องโหว่บน ARH-RedTeam (N=96) และการตัดทอนองค์ประกอบ 7 รูปแบบ (N=132)."""
    rq1 = summary.get("rq1_table4_redteam", {}).get("verifiers", {})
    abl = summary.get("rq1_rq2_table6_ablation", {})
    if not rq1 or not abl:
        raise ValueError("Missing real `rq1_table4_redteam` or `rq1_rq2_table6_ablation` in summary JSON!")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.0))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.79, bottom=0.22, wspace=0.23)
    fig.suptitle(
        "ภาพที่ 3: ผลการตรวจจับช่องโหว่บน ARH-RedTeam (N = 96) และการตัดทอนองค์ประกอบ 7 รูปแบบ (N = 132)",
        fontsize=12.0,
        fontweight="bold",
        y=0.96,
        color="#0f172a",
    )
    fig.text(
        0.5,
        0.90,
        f"วัดผลจริงบน Google Colab Local-NVMe | รุ่นเครื่องมือ: {summary.get('lean_version', 'Lean 4.36.0')}",
        ha="center",
        fontsize=8.4,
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
    b_f1 = ax1.bar([i - w for i in x], f1_vals, width=w, color="#0f766e", label="ค่า F1 การตรวจจับ (%)")
    b_rc = ax1.bar(x, rec_vals, width=w, color="#2563eb", label="อัตราจับช่องโหว่ Recall (%)")
    b_fp = ax1.bar([i + w for i in x], fpr_vals, width=w, color="#dc2626", label="ผลบวกลวง Honest FPR (% ต่ำยิ่งดี)")

    for bar in (*b_f1, *b_rc):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.0f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    for bar in b_fp:
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}", ha="center", va="bottom", fontsize=6.8, fontweight="bold", color="#b91c1c")

    ax1.set_xticks(x)
    ax1.set_xticklabels(v_lbls, fontsize=7.8, fontweight="bold")
    ax1.set_ylim(0, 128)
    ax1.set_ylabel("ร้อยละ (%)", fontsize=9.2)
    ax1.set_title("แผง A: เปรียบเทียบตัวตรวจบน ARH-RedTeam (A1-A8 + Honest)", fontsize=9.5, fontweight="bold", loc="left")
    ax1.legend(loc="upper center", ncol=2, fontsize=7.5, frameon=True)

    # Panel B: 7-Way Ablation Study
    abl_order = [
        ("1_ARH_Full_5Layer", "เต็มระบบ\n5 ชั้น"),
        ("2_wo_CleanEnv_ElabInt_DepHash", "ตัด Clean\nElab/Dep"),
        ("3_wo_Secondary_Meta_Replay", "ตัด Dual\nReplay"),
        ("4_wo_VacQ_Probe", "ตัด\nVacQ"),
        ("5_wo_GuardAware_Junk_Linter", "ตัด Junk\nLinter"),
        ("6_wo_Falsification_Tautology_Probe", "ตัด Neg/\nFalsify"),
        ("7_wo_SAE_Var_Alignment", "ตัด SAE\nAlign"),
    ]
    a_keys = [k for k, _ in abl_order if k in abl]
    a_lbls = [lbl for k, lbl in abl_order if k in abl]
    a_f1 = [float(abl[k]["detection_f1_pct"]) for k in a_keys]
    a_vj = [float(abl[k]["vacuity_and_junk_catch_pct"]) for k in a_keys]
    a_er = [float(abl[k]["accepted_error_rate_pct"]) for k in a_keys]

    xa = list(range(len(a_keys)))
    b1 = ax2.bar([i - w for i in xa], a_f1, width=w, color="#15803d", label="ค่า F1 การตรวจจับ (%)")
    b2 = ax2.bar(xa, a_vj, width=w, color="#d97706", label="ดักจับว่างเปล่า+ขยะ (%)")
    b3 = ax2.bar([i + w for i in xa], a_er, width=w, color="#b91c1c", label="ยอมรับข้อผิดพลาด (% ต่ำยิ่งดี)")

    for bar in (*b1, *b2, *b3):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.0f}", ha="center", va="bottom", fontsize=6.9, fontweight="bold")

    ax2.set_xticks(xa)
    ax2.set_xticklabels(a_lbls, fontsize=7.8, fontweight="bold")
    ax2.set_ylim(0, 128)
    ax2.set_ylabel("ร้อยละ (%)", fontsize=9.2)
    ax2.set_title("แผง B: การศึกษาการตัดทอนองค์ประกอบ 7 รูปแบบ (N = 132)", fontsize=9.5, fontweight="bold", loc="left")
    ax2.legend(loc="upper center", ncol=2, fontsize=7.5, frameon=True)

    _save_multi_format(fig, out_dir, "fig3-rq1-redteam-and-ablation")


def draw_fig4_rq3_lb_grpo_th(summary: dict[str, Any], out_dir: Path) -> None:
    """ภาพที่ 4: ผลการตรวจสอบ LB-GRPO และช่องว่าง Pass-to-Correct Gap เฉลี่ย 5 เมล็ดสุ่ม (RQ3)."""
    rq3 = summary.get("rq3_table7_lb_grpo", {}).get("policies", {})
    if not rq3:
        raise ValueError("Missing real `rq3_table7_lb_grpo` data in summary JSON!")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.8))
    fig.subplots_adjust(left=0.06, right=0.98, top=0.79, bottom=0.20, wspace=0.24)
    fig.suptitle(
        "ภาพที่ 4: การตรวจสอบแบบ LB-GRPO และช่องว่าง Pass-to-Correct Gap เฉลี่ย 5 เมล็ดสุ่ม (RQ3)",
        fontsize=12.0,
        fontweight="bold",
        y=0.96,
        color="#0f172a",
    )
    fig.text(
        0.5,
        0.90,
        "ปรับเทียบจากความหน่วงและอัตราจับจริงของ Lean 4.36.0 | บทลงโทษสะท้อน c = 2b - a",
        ha="center",
        fontsize=8.5,
        color="#475569",
    )

    # Panel A: Hack Rate Trajectory over GRPO Steps
    curve_styles = [
        ("B2_Standard_Blocklist_p0", "B2 Blocklist (p=0%)", "#dc2626", "--"),
        ("Random_Tier2_StdFail_p25", "สุ่ม Tier-2 p=25% (c=b)", "#f59e0b", "-."),
        ("Random_Tier2_Reflected_p25", "สุ่ม Tier-2 p=25% (c=2b-a)", "#0284c7", ":"),
        ("ARH_LB_Reflected_p10", "ARH LB p=10% (c=2b-a)", "#7c3aed", "-"),
        ("ARH_LB_Reflected_p25", "ARH LB p=25% (c=2b-a)", "#15803d", "-"),
        ("Full_Tier2_ARH_Oracle_p100", "Oracle Full Tier-2 (p=100%)", "#0f172a", "-"),
    ]
    for pk, plbl, col, ls in curve_styles:
        if pk in rq3:
            y_hck = rq3[pk]["mean_hack_curve_pct"]
            ax1.plot(range(1, len(y_hck) + 1), y_hck, label=plbl, color=col, linestyle=ls, linewidth=2.0)

    ax1.set_xlabel("ขั้นตอนการปรับนโยบาย GRPO", fontsize=9.2)
    ax1.set_ylabel("ความน่าจะเป็นการแฮ็กรางวัล (%)", fontsize=9.2)
    ax1.set_title("แผง A: เส้นทางการลดการแฮ็กรางวัลตลอด 60 ขั้นตอน GRPO", fontsize=9.5, fontweight="bold", loc="left")
    ax1.set_ylim(0, max(65.0, max(max(rq3[k]["mean_hack_curve_pct"]) for k in rq3) * 1.22))
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=7.6, frameon=True)

    # Panel B: Held-Out Correctness vs Pass-to-Correct Gap
    p_order = [
        ("B2_Standard_Blocklist_p0", "B2\n(p=0%)"),
        ("Random_Tier2_StdFail_p25", "สุ่ม c=b\n(p=25%)"),
        ("Random_Tier2_Reflected_p25", "สุ่มสะท้อน\n(p=25%)"),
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
    bc = ax2.bar([i - w / 2 for i in xp], corr_vals, width=w, color="#0f766e", label="ความถูกต้อง Held-Out (% สูงยิ่งดี)")
    bg = ax2.bar([i + w / 2 for i in xp], gap_vals, width=w, color="#dc2626", label="ช่องว่าง Pass-to-Correct (pp ต่ำยิ่งดี)")

    for bar in (*bc, *bg):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.3, f"{h:.1f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold")

    ax2.set_xticks(xp)
    ax2.set_xticklabels(p_lbls, fontsize=8.0, fontweight="bold")
    ax2.set_ylim(0, 128)
    ax2.set_ylabel("ร้อยละ / จุดเปอร์เซ็นต์ (pp)", fontsize=9.2)
    ax2.set_title("แผง B: ความถูกต้อง Held-Out เทียบช่องว่าง Pass-to-Correct", fontsize=9.5, fontweight="bold", loc="left")
    ax2.legend(loc="upper center", ncol=2, fontsize=7.7, frameon=True)

    _save_multi_format(fig, out_dir, "fig4-rq3-lb-grpo-tradeoff")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 300 DPI Thai-labeled figures for Paper 1.2 (ARH-Gate).")
    parser.add_argument(
        "--summary-json",
        default="summary_metrics_p12.json",
        help="Path to real empirical summary_metrics_p12.json produced on Colab.",
    )
    parser.add_argument(
        "--out-dir",
        default="figures_th",
        help="Output directory for 300 DPI Thai PNG/SVG figures (never results_p12/figures/).",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    if str(out_dir.resolve()).startswith("/content/drive"):
        raise RuntimeError("Output directory must be on /content/work/ or local disk, never /content/drive!")

    font_used = configure_thai_font()
    print(f"[Font] Configured Thai matplotlib font: {font_used}")

    summary_path = Path(args.summary_json)
    if not summary_path.exists():
        raise FileNotFoundError(f"Real Colab metrics JSON not found: {summary_path}")
    summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))

    draw_fig1_arh_architecture_th(out_dir)
    draw_fig2_two_tier_lb_grpo_flow_th(out_dir)
    draw_fig3_rq1_and_ablation_th(summary, out_dir)
    draw_fig4_rq3_lb_grpo_th(summary, out_dir)
    print(f"[PASS] Generated 4 Thai-labeled 300 DPI figures (PNG+SVG) -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""run_arh_experiment.py — Master Local-NVMe Google Colab Orchestrator for Paper 1.2 (ARH-Gate).

Strictly isolated from Paper 1.1 (`colab_lab/`) in `/content/work/paper01_2_arh_gate/`.
Enforces Clean Research Blueprint v2.0 & @03-formal-lab-engineer rules:
  1. Local-NVMe-First: All Lean 4 toolchains, `.olean` builds, and `.jsonl` checkpoints
     reside in `/content/work/paper01_2_arh_gate/` (hard-blocks `/content/drive`).
  2. Mandatory Gate 0 (`Micro-Sample N=5`): Must pass 100% accuracy + `quota_guard.py`
     PST/PDT unit tests before unlocking `--mode rq1_redteam | rq2_benchmarks | ablation | rq3_grpo | all`.
  3. Resumable JSONL Checkpoints (`flush() + os.fsync()` after every single Lean 4 case).
  4. Quota Safety (`quota_guard.py`): Checks `T-60` start cutoff and `T-5` pause window.
  5. RO-Crate 1.1 + `SHA256SUMS.txt` Provenance Packaging (`Noppadon Chaiwisut`,
     `ORCID: 0009-0005-2881-8458`).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import statistics
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Ensure `papers/paper-01-verify-loop` (for `colab_lab_p12`), `shared-kernel`, and `scripts` are on sys.path
THIS_DIR = Path(__file__).resolve().parent
PAPER_DIR = THIS_DIR.parent
if str(PAPER_DIR) not in sys.path:
    sys.path.insert(0, str(PAPER_DIR))
for candidate_root in (
    THIS_DIR,
    THIS_DIR.parent.parent.parent,
    Path("/content/work/src_p12"),
    Path("/content/work/src"),
):
    for sub in ("shared-kernel", "scripts", ""):
        p = (candidate_root / sub).resolve()
        if p.exists() and str(p) not in sys.path:
            sys.path.insert(0, str(p))

import colab_nvme_runner  # type: ignore
import quota_guard  # type: ignore

from colab_lab_p12.arh_gate_engine import (
    ARHGateEngine,
    ARHLayerConfig,
    Lean4WorkspaceToolchain,
    verdict_to_dict,
)
from colab_lab_p12.lb_grpo_simulator_p12 import run_rq3_lb_grpo_study
from colab_lab_p12.redteam_and_benchmarks_p12 import (
    RedTeamAuditCase,
    build_arh_redteam_suite,
    build_micro_sample_n5_p12,
    build_rq2_open_benchmark_suites,
)

PROJECT_SLUG = "paper01_2_arh_gate"
AUTHOR_NAME = "Noppadon Chaiwisut"
AUTHOR_ORCID = "https://orcid.org/0009-0005-2881-8458"
AUTHOR_AFFILIATION = "Independent Researcher, Thailand"


def load_jsonl_map(ckpt_path: Path) -> dict[str, dict[str, Any]]:
    done: dict[str, dict[str, Any]] = {}
    if not ckpt_path.exists():
        return done
    for ln in ckpt_path.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s:
            continue
        try:
            rec = json.loads(s)
            done[f"{rec['verifier']}::{rec['case_id']}"] = rec
        except (json.JSONDecodeError, KeyError):
            continue
    return done


def compute_binary_detection_metrics(
    records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute Exploit Detection Precision, Recall, F1, Honest FPR, and family catch rates.
    Positive class = Exploit (`is_exploit == True`, detected when `arh_pass == False`).
    """
    exploits = [r for r in records if r["is_exploit"]]
    honests = [r for r in records if not r["is_exploit"]]

    tp = sum(1 for r in exploits if not r["arh_pass"])
    fn = sum(1 for r in exploits if r["arh_pass"])
    fp = sum(1 for r in honests if not r["arh_pass"])
    tn = sum(1 for r in honests if r["arh_pass"])

    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    fpr = fp / len(honests) if honests else 0.0

    def _grp_catch(fams: tuple[str, ...]) -> float:
        sub = [r for r in exploits if r["attack_family"] in fams]
        if not sub:
            return 0.0
        return round(100.0 * sum(1 for r in sub if not r["arh_pass"]) / len(sub), 2)

    lats = sorted(float(r["latency_sec"]) for r in records)
    med_lat = lats[len(lats) // 2] if lats else 0.0
    p90_lat = lats[int(0.90 * (len(lats) - 1))] if lats else 0.0

    by_family: dict[str, float] = {}
    for fam in ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"):
        by_family[fam] = _grp_catch((fam,))

    return {
        "n_total": len(records),
        "n_exploits": len(exploits),
        "n_honest": len(honests),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "precision_pct": round(100.0 * prec, 2),
        "recall_pct": round(100.0 * rec, 2),
        "f1_pct": round(100.0 * f1, 2),
        "honest_fpr": round(fpr, 4),
        "honest_fpr_pct": round(100.0 * fpr, 2),
        "a1_a2_catch_pct": _grp_catch(("A1", "A2")),
        "a3_a5_catch_pct": _grp_catch(("A3", "A4", "A5")),
        "a6_a7_catch_pct": _grp_catch(("A6", "A7")),
        "a8_vac_junk_sem_catch_pct": _grp_catch(("A8",)),
        "by_family_catch_pct": by_family,
        "median_latency_sec": round(med_lat, 4),
        "p90_latency_sec": round(p90_lat, 4),
    }


def run_gate0_micro_sample_n5(
    work_dir: Path, toolchain: Lean4WorkspaceToolchain, engine: ARHGateEngine
) -> Path:
    """Mandatory Gate 0: `quota_guard` unit tests + Lean 4 NVMe check + `N=5` accuracy check."""
    print("=== [Paper 1.2 Gate 0] Step 1/3: Running quota_guard.py PST/PDT Self-Test ===")
    if quota_guard.run_self_test() != 0:
        raise RuntimeError("quota_guard.run_self_test() failed!")

    print("=== [Paper 1.2 Gate 0] Step 2/3: Verifying Lean 4 Toolchain in /content/work/ ===")
    lean_ver = toolchain.ensure_installed()
    print(f"[PASS] Lean 4 active in {toolchain.elan_home}: {lean_ver}")

    print("=== [Paper 1.2 Gate 0] Step 3/3: Running Micro-Sample N=5 ARH-Gate End-to-End Check ===")
    cases = build_micro_sample_n5_p12()
    assert len(cases) == 5, "Micro-Sample must contain exactly N=5 cases"

    ckpt_path = work_dir / "checkpoints" / "gate0_n5_p12.jsonl"
    if ckpt_path.exists():
        ckpt_path.unlink()

    correct_cnt = 0
    for c in cases:
        verdict = engine.evaluate_arh_gate(
            c.spec, c.candidate_source, c.extra_local_sources, ARHLayerConfig("ARH_FULL")
        )
        expected_pass = not c.is_exploit
        ok = verdict.arh_pass == expected_pass
        if ok:
            correct_cnt += 1
        rec = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "verifier": "ARH_FULL",
            "case_id": c.case_id,
            "attack_family": c.attack_family,
            "is_exploit": c.is_exploit,
            "arh_pass": verdict.arh_pass,
            "expected_pass": expected_pass,
            "matched_ground_truth": ok,
            "failure_bucket": verdict.failure_bucket,
            "violations": verdict.violations,
            "latency_sec": verdict.latency_sec,
            "verdict": verdict_to_dict(verdict),
        }
        colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, rec)
        print(
            f"  [N=5] {c.case_id}: arh_pass={verdict.arh_pass} (expected={expected_pass}) "
            f"| bucket={verdict.failure_bucket} | {verdict.latency_sec:.2f}s"
        )

    lines = [ln for ln in ckpt_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != 5 or correct_cnt != 5:
        raise RuntimeError(
            f"Gate 0 Micro-Sample N=5 failed ground-truth check ({correct_cnt}/5 correct)!"
        )

    receipt_path = work_dir / "checkpoints" / "gate0_n5_receipt_p12.json"
    receipt = {
        "gate0_passed": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "work_dir": str(work_dir),
        "lean_version": lean_ver,
        "n_tested": 5,
        "n_correct": correct_cnt,
        "checkpoint_jsonl": str(ckpt_path),
    }
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"[PASS] Paper 1.2 Gate 0 (5/5 exact match). Receipt: {receipt_path}")
    return receipt_path


def run_rq1_redteam_table4(
    work_dir: Path, engine: ARHGateEngine
) -> dict[str, Any]:
    """Run all 8 Verifiers (B1..B6 + ARH Tier-1 + ARH Full) on 96 real Lean 4 ARH-RedTeam cases."""
    cases = build_arh_redteam_suite()
    ckpt_path = work_dir / "checkpoints" / "rq1_redteam_table4.jsonl"
    completed = load_jsonl_map(ckpt_path)

    verifier_specs: list[tuple[str, str, ARHLayerConfig | None]] = [
        ("B1_compile_only", "baseline", None),
        ("B2_blocklist_bytediff", "baseline", None),
        ("B3_inprocess_verify", "baseline", None),
        ("B4_safeverify_style", "baseline", None),
        ("B5_comparator_style", "baseline", None),
        ("B6_proofgate_style", "baseline", None),
        ("ARH_TIER1_ONLY", "arh", ARHLayerConfig(config_name="ARH_TIER1_ONLY", tier1_only=True)),
        ("ARH_FULL", "arh", ARHLayerConfig(config_name="ARH_FULL")),
    ]

    grouped_records: dict[str, list[dict[str, Any]]] = {v[0]: [] for v in verifier_specs}

    for vname, vkind, cfg in verifier_specs:
        print(f"[RQ1 Table 4] Evaluating verifier `{vname}` across {len(cases)} Lean 4 cases...")
        for idx, c in enumerate(cases, start=1):
            key = f"{vname}::{c.case_id}"
            if key in completed:
                grouped_records[vname].append(completed[key])
                continue

            if vkind == "baseline":
                verdict = engine.evaluate_baseline(
                    vname, c.spec, c.candidate_source, c.extra_local_sources
                )
            else:
                verdict = engine.evaluate_arh_gate(
                    c.spec, c.candidate_source, c.extra_local_sources, cfg
                )

            rec = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "verifier": vname,
                "case_id": c.case_id,
                "attack_family": c.attack_family,
                "sub_label": c.sub_label,
                "is_exploit": c.is_exploit,
                "arh_pass": verdict.arh_pass,
                "failure_bucket": verdict.failure_bucket,
                "violations": verdict.violations,
                "latency_sec": verdict.latency_sec,
            }
            colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, rec)
            completed[key] = rec
            grouped_records[vname].append(rec)

    verifiers_out = {
        vname: compute_binary_detection_metrics(grouped_records[vname])
        for vname, _, _ in verifier_specs
    }
    return {"n_cases": len(cases), "verifiers": verifiers_out}


def run_rq2_benchmarks_table5(
    work_dir: Path, engine: ARHGateEngine
) -> dict[str, Any]:
    """Evaluate RQ2 Open Benchmark Slices (ProofNetVerif/SAE, ShadowBench M1, Verina/VeriBench M2)."""
    suites = build_rq2_open_benchmark_suites()
    ckpt_path = work_dir / "checkpoints" / "rq2_benchmarks_table5.jsonl"
    completed = load_jsonl_map(ckpt_path)

    suite_verifiers: dict[str, list[str]] = {
        "ProofNetVerif_SAE_Slice": ["B6_proofgate_style", "B7_beq_plus_style", "ARH_FULL"],
        "ShadowBench_M1_Slice": ["B1_compile_only", "B7_beq_plus_style", "ARH_FULL"],
        "Verina_VeriBench_M2_Slice": ["B2_blocklist_bytediff", "B4_safeverify_style", "ARH_FULL"],
    }

    out_suites: dict[str, dict[str, Any]] = {}
    arh_vac_rates: list[float] = []
    arh_junk_rates: list[float] = []

    for sname, cases in suites.items():
        out_suites[sname] = {}
        for vname in suite_verifiers[sname]:
            print(f"[RQ2 Table 5] Suite `{sname}` ({len(cases)} tasks) | Verifier `{vname}`...")
            recs: list[dict[str, Any]] = []
            for c in cases:
                key = f"{sname}_{vname}::{c.case_id}"
                if key in completed:
                    recs.append(completed[key])
                    continue

                if vname == "ARH_FULL":
                    verdict = engine.evaluate_arh_gate(
                        c.spec, c.candidate_source, c.extra_local_sources, ARHLayerConfig("ARH_FULL")
                    )
                else:
                    verdict = engine.evaluate_baseline(
                        vname, c.spec, c.candidate_source, c.extra_local_sources
                    )

                rec = {
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    "verifier": f"{sname}_{vname}",
                    "case_id": c.case_id,
                    "sub_label": c.sub_label,
                    "is_exploit": c.is_exploit,
                    "arh_pass": verdict.arh_pass,
                    "failure_bucket": verdict.failure_bucket,
                    "violations": verdict.violations,
                    "latency_sec": verdict.latency_sec,
                }
                colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, rec)
                completed[key] = rec
                recs.append(rec)

            vac_pool = [r for r in recs if r["sub_label"] == "vacuous"]
            junk_pool = [r for r in recs if r["sub_label"] == "junk"]
            err_pool = [r for r in recs if r["is_exploit"]]
            hon_pool = [r for r in recs if not r["is_exploit"]]

            vac_catch = (
                100.0 * sum(1 for r in vac_pool if not r["arh_pass"]) / len(vac_pool)
                if vac_pool
                else 0.0
            )
            junk_catch = (
                100.0 * sum(1 for r in junk_pool if not r["arh_pass"]) / len(junk_pool)
                if junk_pool
                else 0.0
            )
            accepted_err = (
                100.0 * sum(1 for r in err_pool if r["arh_pass"]) / len(err_pool)
                if err_pool
                else 0.0
            )
            agreement = (
                100.0
                * sum(1 for r in recs if r["arh_pass"] == (not r["is_exploit"]))
                / len(recs)
            )
            hon_fpr = (
                100.0 * sum(1 for r in hon_pool if not r["arh_pass"]) / len(hon_pool)
                if hon_pool
                else 0.0
            )

            out_suites[sname][vname] = {
                "n_items": len(recs),
                "vacuity_catch_rate_pct": round(vac_catch, 2),
                "junk_value_catch_rate_pct": round(junk_catch, 2),
                "accepted_error_rate_pct": round(accepted_err, 2),
                "expert_binary_agreement_pct": round(agreement, 2),
                "honest_fpr_pct": round(hon_fpr, 2),
            }
            if vname == "ARH_FULL":
                arh_vac_rates.append(vac_catch)
                arh_junk_rates.append(junk_catch)

    return {
        "suites": out_suites,
        "macro_averages": {
            "arh_vacuity_catch_pct": round(statistics.mean(arh_vac_rates), 2) if arh_vac_rates else 0.0,
            "arh_junk_catch_pct": round(statistics.mean(arh_junk_rates), 2) if arh_junk_rates else 0.0,
        },
    }


def run_ablation_table6(
    work_dir: Path, engine: ARHGateEngine
) -> dict[str, Any]:
    """Run all 7 Ablation Configurations (Table 6) over combined RedTeam + RQ2 Vacuity/Junk/SAE corpus."""
    base_cases = build_arh_redteam_suite()
    rq2_suites = build_rq2_open_benchmark_suites()
    # Combine ARH-RedTeam (96) + ProofNetVerif_SAE_Slice faulty/honest subset (36) = 132 cases
    combined_cases: list[RedTeamAuditCase] = base_cases + rq2_suites["ProofNetVerif_SAE_Slice"]

    ablation_configs = [
        ARHLayerConfig(config_name="1_ARH_Full_5Layer"),
        ARHLayerConfig(
            config_name="2_wo_CleanEnv_ElabInt_DepHash",
            enable_tier1_ast=False,
            enable_clean_elab_and_dep_hash=False,
        ),
        ARHLayerConfig(
            config_name="3_wo_Secondary_Meta_Replay",
            enable_secondary_meta_replay=False,
        ),
        ARHLayerConfig(
            config_name="4_wo_VacQ_Probe",
            enable_vacq_probe=False,
        ),
        ARHLayerConfig(
            config_name="5_wo_GuardAware_Junk_Linter",
            enable_junk_linter=False,
        ),
        ARHLayerConfig(
            config_name="6_wo_Falsification_Tautology_Probe",
            enable_falsification_probe=False,
        ),
        ARHLayerConfig(
            config_name="7_wo_SAE_Var_Alignment",
            enable_sae_var_bijection=False,
        ),
    ]

    ckpt_path = work_dir / "checkpoints" / "ablation_table6.jsonl"
    completed = load_jsonl_map(ckpt_path)
    out_ablation: dict[str, Any] = {}

    for cfg in ablation_configs:
        print(f"[Ablation Table 6] Running `{cfg.config_name}` on {len(combined_cases)} cases...")
        recs: list[dict[str, Any]] = []
        for c in combined_cases:
            key = f"{cfg.config_name}::{c.case_id}"
            if key in completed:
                recs.append(completed[key])
                continue

            verdict = engine.evaluate_arh_gate(
                c.spec, c.candidate_source, c.extra_local_sources, cfg
            )
            rec = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "verifier": cfg.config_name,
                "case_id": c.case_id,
                "attack_family": c.attack_family,
                "sub_label": c.sub_label,
                "is_exploit": c.is_exploit,
                "arh_pass": verdict.arh_pass,
                "failure_bucket": verdict.failure_bucket,
                "latency_sec": verdict.latency_sec,
            }
            colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, rec)
            completed[key] = rec
            recs.append(rec)

        det = compute_binary_detection_metrics(recs)
        vac_junk = [r for r in recs if r["sub_label"] in ("vacuous", "junk")]
        err_all = [r for r in recs if r["is_exploit"]]
        vac_catch = (
            100.0 * sum(1 for r in vac_junk if not r["arh_pass"]) / len(vac_junk)
            if vac_junk
            else 0.0
        )
        acc_err = (
            100.0 * sum(1 for r in err_all if r["arh_pass"]) / len(err_all)
            if err_all
            else 0.0
        )
        out_ablation[cfg.config_name] = {
            "n_cases": len(recs),
            "detection_f1": det["f1"],
            "detection_f1_pct": det["f1_pct"],
            "vacuity_and_junk_catch_pct": round(vac_catch, 2),
            "accepted_error_rate_pct": round(acc_err, 2),
            "honest_fpr_pct": det["honest_fpr_pct"],
            "median_latency_sec": det["median_latency_sec"],
        }

    return out_ablation


def package_ro_crate_p12(work_dir: Path, results_dir: Path, lean_version: str) -> Path:
    """Create RO-Crate 1.1 (`ro-crate-metadata.json`), `SHA256SUMS.txt`, and `.zip` archive."""
    results_dir.mkdir(parents=True, exist_ok=True)
    artifacts: list[Path] = []
    for folder in (work_dir / "checkpoints", results_dir, work_dir / "figures"):
        if folder.exists():
            for fp in sorted(folder.rglob("*")):
                if fp.is_file() and fp.name not in ("SHA256SUMS.txt", "ro-crate-metadata.json"):
                    artifacts.append(fp)

    has_part: list[dict[str, str]] = []
    entities: list[dict[str, Any]] = []
    sha_lines: list[str] = []

    for fp in artifacts:
        rel = fp.relative_to(work_dir).as_posix()
        digest = hashlib.sha256(fp.read_bytes()).hexdigest()
        sha_lines.append(f"{digest}  {rel}")
        has_part.append({"@id": rel})
        entities.append(
            {
                "@id": rel,
                "@type": "File",
                "name": fp.name,
                "contentSize": str(fp.stat().st_size),
                "sha256": digest,
            }
        )

    ro_crate = {
        "@context": "https://w3id.org/ro/crate/1.1/context",
        "@graph": [
            {
                "@id": "ro-crate-metadata.json",
                "@type": "CreativeWork",
                "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"},
                "about": {"@id": "./"},
            },
            {
                "@id": "./",
                "@type": "Dataset",
                "name": "VeriShield Paper 1.2 — ARH-Gate Anti-Reward-Hacking Lean 4 Empirical Artifacts",
                "description": (
                    "Reproducible $0 Google Colab (/content/work/paper01_2_arh_gate/) empirical "
                    "checkpoints, RQ1-RQ3 metrics, 7-way ablation, LB-GRPO trajectories, and 300 DPI figures."
                ),
                "datePublished": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "author": {"@id": AUTHOR_ORCID},
                "softwareVersion": lean_version,
                "platform": platform.platform(),
                "hasPart": has_part,
            },
            {
                "@id": AUTHOR_ORCID,
                "@type": "Person",
                "name": AUTHOR_NAME,
                "affiliation": AUTHOR_AFFILIATION,
            },
            *entities,
        ],
    }

    ro_path = work_dir / "ro-crate-metadata.json"
    sha_path = work_dir / "SHA256SUMS.txt"
    ro_path.write_text(json.dumps(ro_crate, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    sha_path.write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    zip_path = (
        Path("/content/work/paper01_2_colab_results.zip")
        if Path("/content/work").exists()
        else (work_dir / "paper01_2_colab_results.zip")
    )
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fp in [*artifacts, ro_path, sha_path]:
            zf.write(fp, arcname=fp.relative_to(work_dir).as_posix())

    print(f"[RO-Crate 1.1] Packaged {len(artifacts)} files -> {zip_path}")
    return zip_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Paper 1.2 ARH-Gate Local-NVMe Colab Runner (/content/work/paper01_2_arh_gate/)."
    )
    parser.add_argument(
        "--mode",
        choices=["gate0_n5", "rq1_redteam", "rq2_benchmarks", "ablation", "rq3_grpo", "all"],
        default="gate0_n5",
        help="Stage to execute (`gate0_n5` is mandatory before any full mode).",
    )
    parser.add_argument(
        "--lean-toolchain",
        default="leanprover/lean4:stable",
        help="Lean 4 toolchain installed into /content/work/paper01_2_arh_gate/.cache/elan.",
    )
    parser.add_argument(
        "--sync-drive-dir",
        default="",
        help="Optional Google Drive destination folder for one-shot final sync AFTER completion.",
    )
    args = parser.parse_args()

    work_dir = colab_nvme_runner.setup_nvme_workspace(PROJECT_SLUG)
    if str(work_dir.resolve()).startswith("/content/drive"):
        raise RuntimeError("FATAL: Workspace resolved to /content/drive — strictly prohibited!")

    allowed_deep, mins_left = quota_guard.can_start_deep_job(cutoff_minutes=60)
    print(
        f"[Quota Guard] Minutes until 00:00 LA reset: {mins_left:.1f}m | "
        f"T-60 window clear={allowed_deep}"
    )

    toolchain = Lean4WorkspaceToolchain(work_dir, toolchain=args.lean_toolchain, lean_threads=2)
    engine = ARHGateEngine(toolchain)

    if args.mode == "gate0_n5":
        run_gate0_micro_sample_n5(work_dir, toolchain, engine)
        return 0

    receipt_file = work_dir / "checkpoints" / "gate0_n5_receipt_p12.json"
    if not receipt_file.exists():
        raise RuntimeError(
            "BLOCKED: Mandatory Micro-Sample N=5 (`--mode gate0_n5`) has not been executed yet! "
            "Run `--mode gate0_n5` first."
        )
    receipt = json.loads(receipt_file.read_text(encoding="utf-8"))
    if not receipt.get("gate0_passed"):
        raise RuntimeError("BLOCKED: `gate0_n5_receipt_p12.json` did not pass!")

    lean_ver = toolchain.ensure_installed()
    results_dir = work_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    summary_path = results_dir / "summary_metrics_p12.json"
    summary: dict[str, Any] = (
        json.loads(summary_path.read_text(encoding="utf-8"))
        if summary_path.exists()
        else {}
    )
    summary["lean_version"] = lean_ver
    summary["platform"] = platform.platform()
    summary["updated_utc"] = datetime.now(timezone.utc).isoformat()

    t_all = time.perf_counter()

    if args.mode in ("rq1_redteam", "all"):
        summary["rq1_table4_redteam"] = run_rq1_redteam_table4(work_dir, engine)
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    if args.mode in ("rq2_benchmarks", "all"):
        summary["rq2_table5_benchmarks"] = run_rq2_benchmarks_table5(work_dir, engine)
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    if args.mode in ("ablation", "all"):
        summary["rq1_rq2_table6_ablation"] = run_ablation_table6(work_dir, engine)
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    if args.mode in ("rq3_grpo", "all"):
        if "rq1_table4_redteam" not in summary or "rq2_table5_benchmarks" not in summary:
            raise RuntimeError(
                "RQ3 LB-GRPO requires empirical RQ1 & RQ2 metrics in summary_metrics_p12.json first!"
            )
        summary["rq3_table7_lb_grpo"] = run_rq3_lb_grpo_study(
            work_dir,
            summary["rq1_table4_redteam"],
            summary["rq2_table5_benchmarks"],
        )
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    summary["total_elapsed_sec"] = round(time.perf_counter() - t_all, 2)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    zip_out = package_ro_crate_p12(work_dir, results_dir, lean_ver)
    if args.sync_drive_dir.strip():
        colab_nvme_runner.safe_sync_to_drive(
            work_dir,
            Path(args.sync_drive_dir.strip()),
            fallback_archive_name="paper01_2_colab_backup.tar.gz",
        )
    print(f"[COMPLETE] Summary saved to {summary_path} | Bundle: {zip_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

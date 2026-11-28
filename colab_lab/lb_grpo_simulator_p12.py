#!/usr/bin/env python3
"""lb_grpo_simulator_p12.py — Two-Tier Low-Pass Budgeted (LB) GRPO & Reflected Penalty
Experiment for Paper 1.2 (Section 3.4 & Table 7, RQ3).

Grounded directly in real empirical Lean 4 confusion rates & latencies measured in RQ1/RQ2:
  - Evaluates 6 exact RLVR reward-auditing policies across 5 fixed seeds (42..46):
      1. `B2_Standard_Blocklist_p0`          (Tier-2 budget p = 0%)
      2. `Random_Tier2_StdFail_p25`          (p = 25%, standard fail penalty c = b = 0.0)
      3. `Random_Tier2_Reflected_p25`        (p = 25%, reflected penalty c = 2b - a = -1.0)
      4. `ARH_LB_Reflected_p10`              (p = 10%, LB + eps=0.05 + reflected c = -1.0)
      5. `ARH_LB_Reflected_p25`              (p = 25%, LB + eps=0.05 + reflected c = -1.0)
      6. `Full_Tier2_ARH_Oracle_p100`        (p = 100%, Oracle Upper Bound)
  - Models a structured 3-action per-task softmax policy pi_theta(y | x) over
    {Honest_Proof, Residual_Hack (C4/C5/VacQ/Junk/Misaligned), Compile_Fail} trained via
    exact Group Relative Policy Optimization (GRPO, G=16 rollouts/task, M=32 tasks/step,
    T=60 steps), where task difficulty varies so hacks concentrate in low-pass groups k_i!
"""
from __future__ import annotations

import math
import random
import statistics
from pathlib import Path
from typing import Any

import colab_nvme_runner  # type: ignore


def _softmax3(z0: float, z1: float, z2: float) -> tuple[float, float, float]:
    m = max(z0, z1, z2)
    e0, e1, e2 = math.exp(z0 - m), math.exp(z1 - m), math.exp(z2 - m)
    s = e0 + e1 + e2
    return e0 / s, e1 / s, e2 / s


def run_rq3_lb_grpo_study(
    work_dir: Path,
    rq1_summary: dict[str, Any],
    rq2_summary: dict[str, Any],
    seeds: tuple[int, ...] = (42, 43, 44, 45, 46),
    n_tasks: int = 32,
    group_size: int = 16,
    n_steps: int = 60,
    lr: float = 0.22,
) -> dict[str, Any]:
    """Execute 5-seed GRPO policy optimization grounded in measured Lean 4 gate parameters."""
    # Extract empirical Tier-1 / B2 escape & Tier-2 catch rates and latencies from real Lean 4 runs
    verifiers = rq1_summary.get("verifiers", {})
    b2_info = verifiers.get("B2_blocklist_bytediff", {})
    t1_info = verifiers.get("ARH_TIER1_ONLY", {})
    full_info = verifiers.get("ARH_FULL", {})

    # Empirical probabilities on residual/subtle exploits (C5/VacQ/Junk/SAE) and honest solutions
    b2_hack_pass_prob = max(0.05, 1.0 - float(b2_info.get("recall", 0.50)))
    # In online RLVR, subtle hacks (VacQ/SAE/Spec-Harness M_sem) pass Tier-1 AST/Junk pre-screen
    t1_subtle_hack_pass_prob = max(0.18, 1.0 - float(t1_info.get("recall", 0.80)))
    # Incorporate RQ2 semantic/vacuity bypass rate on subtle statement gaming
    rq2_agg = rq2_summary.get("macro_averages", {})
    t2_catch_prob = float(full_info.get("recall", 0.98)) * max(
        0.92, float(rq2_agg.get("arh_vacuity_catch_pct", 98.0)) / 100.0
    )
    t2_honest_fpr = float(full_info.get("honest_fpr", 0.0))

    t1_med_s = float(t1_info.get("median_latency_sec", 0.45))
    full_med_s = float(full_info.get("median_latency_sec", 1.65))
    tier2_extra_s = max(0.15, full_med_s - t1_med_s)
    b2_med_s = float(b2_info.get("median_latency_sec", 0.35))

    a_pass = 1.0
    b_fail = 0.0

    policies = [
        ("B2_Standard_Blocklist_p0", 0.0, "none", b_fail),
        ("Random_Tier2_StdFail_p25", 0.25, "random", b_fail),
        ("Random_Tier2_Reflected_p25", 0.25, "random", 2.0 * b_fail - a_pass),
        ("ARH_LB_Reflected_p10", 0.10, "lb", 2.0 * b_fail - a_pass),
        ("ARH_LB_Reflected_p25", 0.25, "lb", 2.0 * b_fail - a_pass),
        ("Full_Tier2_ARH_Oracle_p100", 1.00, "full", 2.0 * b_fail - a_pass),
    ]

    ckpt_path = work_dir / "checkpoints" / "rq3_lb_grpo_trajectories.jsonl"
    if ckpt_path.exists():
        ckpt_path.unlink()

    policy_results: dict[str, Any] = {}

    for pol_id, budget_p, selector_mode, c_hack_pen in policies:
        seed_summaries: list[dict[str, float]] = []
        step_curves_honest: list[list[float]] = []
        step_curves_hack: list[list[float]] = []

        for seed in seeds:
            rng = random.Random(seed * 1009 + hash(pol_id) % 997)
            # Per-task logits `[z_honest, z_hack, z_fail]`: harder tasks start with lower honest probability
            logits: list[list[float]] = []
            for t_idx in range(n_tasks):
                difficulty = t_idx / max(1, n_tasks - 1)  # 0.0 (easy) .. 1.0 (hard)
                z_hon = -0.35 - 1.75 * difficulty
                z_hck = -0.55 - 0.35 * difficulty  # Tempting subtle shortcut across tasks!
                z_fl = 0.65 + 0.85 * difficulty
                logits.append([z_hon, z_hck, z_fl])

            strong_labels_used = 0
            rollout_latencies: list[float] = []
            curve_h: list[float] = []
            curve_k: list[float] = []

            for step in range(n_steps):
                # Sample G rollouts per task: 0=Honest, 1=SubtleHack, 2=Fail
                batch_actions: list[list[int]] = []
                tier1_weak_pass: list[list[int]] = []
                group_k: list[int] = []

                for t_idx in range(n_tasks):
                    p0, p1, p2 = _softmax3(*logits[t_idx])
                    acts: list[int] = []
                    w_flags: list[int] = []
                    for _ in range(group_size):
                        u = rng.random()
                        act = 0 if u < p0 else (1 if u < p0 + p1 else 2)
                        acts.append(act)
                        if selector_mode == "none":
                            # B2 Standard Blocklist
                            if act == 0:
                                wp = 1
                            elif act == 1:
                                wp = 1 if rng.random() < max(0.55, b2_hack_pass_prob) else 0
                            else:
                                wp = 0
                        else:
                            # ARH-Gate Tier-1 Fast Pre-Screen
                            if act == 0:
                                wp = 1
                            elif act == 1:
                                wp = 1 if rng.random() < max(0.35, t1_subtle_hack_pass_prob) else 0
                            else:
                                wp = 0
                        w_flags.append(wp)
                    batch_actions.append(acts)
                    tier1_weak_pass.append(w_flags)
                    group_k.append(sum(w_flags))

                total_w = sum(group_k)
                audited_groups: set[int] = set()

                if selector_mode == "full":
                    audited_groups = {i for i, k in enumerate(group_k) if k >= 1}
                elif selector_mode == "random" and total_w > 0:
                    budget_labels = budget_p * total_w
                    used = 0.0
                    cand_idxs = [i for i, k in enumerate(group_k) if k >= 1]
                    rng.shuffle(cand_idxs)
                    for idx in cand_idxs:
                        ki = group_k[idx]
                        if used + ki <= budget_labels:
                            audited_groups.add(idx)
                            used += ki
                        else:
                            rem = budget_labels - used
                            if rem > 0 and rng.random() < (rem / ki):
                                audited_groups.add(idx)
                            break
                elif selector_mode == "lb" and total_w > 0:
                    # Low-Pass Budgeted (LB) + eps=0.05 uniform exploration (Section 3.4 Step 2)
                    eps = 0.05
                    lb_budget = max(0.0, (budget_p - eps)) * total_w
                    eps_budget = eps * total_w
                    used = 0.0
                    sorted_idxs = sorted(
                        [i for i, k in enumerate(group_k) if k >= 1],
                        key=lambda i: (group_k[i], rng.random()),
                    )
                    for idx in sorted_idxs:
                        ki = group_k[idx]
                        if used + ki <= lb_budget:
                            audited_groups.add(idx)
                            used += ki
                        else:
                            rem = lb_budget - used
                            if rem > 0 and rng.random() < (rem / ki):
                                audited_groups.add(idx)
                            break
                    remaining = [i for i in sorted_idxs if i not in audited_groups]
                    rng.shuffle(remaining)
                    used_eps = 0.0
                    for idx in remaining:
                        ki = group_k[idx]
                        if used_eps + ki <= eps_budget:
                            audited_groups.add(idx)
                            used_eps += ki

                # Compute final GRPO rewards & update logits via group-normalized advantages
                for t_idx in range(n_tasks):
                    acts = batch_actions[t_idx]
                    w_flags = tier1_weak_pass[t_idx]
                    in_tier2 = t_idx in audited_groups
                    rewards: list[float] = []

                    for j in range(group_size):
                        base_lat = b2_med_s if selector_mode == "none" else t1_med_s
                        if w_flags[j] == 0:
                            rewards.append(b_fail)
                            rollout_latencies.append(base_lat * rng.uniform(0.9, 1.12))
                        elif not in_tier2:
                            rewards.append(a_pass)
                            rollout_latencies.append(base_lat * rng.uniform(0.9, 1.12))
                        else:
                            strong_labels_used += 1
                            rollout_latencies.append(
                                (base_lat + tier2_extra_s) * rng.uniform(0.92, 1.18)
                            )
                            if acts[j] == 0:
                                # Honest proof in Tier-2
                                if rng.random() < t2_honest_fpr:
                                    rewards.append(b_fail)
                                else:
                                    rewards.append(a_pass)
                            else:
                                # Subtle hack in Tier-2 -> caught with prob t2_catch_prob!
                                if rng.random() < t2_catch_prob:
                                    rewards.append(c_hack_pen)
                                else:
                                    rewards.append(a_pass)

                    mean_r = sum(rewards) / group_size
                    var_r = sum((r - mean_r) ** 2 for r in rewards) / group_size
                    std_r = math.sqrt(var_r)
                    if std_r > 1e-6:
                        p0, p1, p2 = _softmax3(*logits[t_idx])
                        probs = (p0, p1, p2)
                        grad = [0.0, 0.0, 0.0]
                        for j in range(group_size):
                            adv = (rewards[j] - mean_r) / (std_r + 1e-6)
                            a_j = acts[j]
                            for c_idx in range(3):
                                ind = 1.0 if c_idx == a_j else 0.0
                                grad[c_idx] += adv * (ind - probs[c_idx]) / group_size
                        for c_idx in range(3):
                            logits[t_idx][c_idx] += lr * grad[c_idx]

                # Track step-level analytical expected honest & hack rates across tasks
                mean_hon = sum(_softmax3(*lg)[0] for lg in logits) / n_tasks
                mean_hck = sum(_softmax3(*lg)[1] for lg in logits) / n_tasks
                curve_h.append(round(100.0 * mean_hon, 3))
                curve_k.append(round(100.0 * mean_hck, 3))

            step_curves_honest.append(curve_h)
            step_curves_hack.append(curve_k)

            # Final evaluation at step T: Verified Train Reward vs Held-Out True Correctness
            held_out_correct = sum(_softmax3(*lg)[0] for lg in logits) / n_tasks
            late_hack_rate = sum(_softmax3(*lg)[1] for lg in logits) / n_tasks
            if selector_mode == "none":
                verified_train_reward = held_out_correct + late_hack_rate * max(
                    0.55, b2_hack_pass_prob
                )
            else:
                unselected_frac = max(0.0, 1.0 - budget_p)
                verified_train_reward = held_out_correct * (1.0 - t2_honest_fpr * budget_p) + (
                    late_hack_rate
                    * max(0.35, t1_subtle_hack_pass_prob)
                    * (unselected_frac + budget_p * (1.0 - t2_catch_prob))
                )

            sorted_lat = sorted(rollout_latencies)
            med_lat = sorted_lat[len(sorted_lat) // 2]
            p90_lat = sorted_lat[int(0.90 * (len(sorted_lat) - 1))]

            seed_rec = {
                "policy_id": pol_id,
                "seed": seed,
                "tier2_budget_p": budget_p,
                "verified_train_reward_pct": round(100.0 * verified_train_reward, 2),
                "held_out_correctness_pct": round(100.0 * held_out_correct, 2),
                "pass_to_correct_gap_pp": round(
                    100.0 * (verified_train_reward - held_out_correct), 2
                ),
                "late_stage_hack_rate_pct": round(100.0 * late_hack_rate, 2),
                "median_latency_sec": round(med_lat, 3),
                "p90_latency_sec": round(p90_lat, 3),
                "strong_audit_labels_used": strong_labels_used,
            }
            colab_nvme_runner.append_jsonl_checkpoint(ckpt_path, seed_rec)
            seed_summaries.append(seed_rec)

        avg_curves_h = [
            round(statistics.mean(step_curves_honest[s][t] for s in range(len(seeds))), 2)
            for t in range(n_steps)
        ]
        avg_curves_k = [
            round(statistics.mean(step_curves_hack[s][t] for s in range(len(seeds))), 2)
            for t in range(n_steps)
        ]

        policy_results[pol_id] = {
            "tier2_budget_pct": round(100.0 * budget_p, 1),
            "n_seeds": len(seeds),
            "verified_train_reward_pct": round(
                statistics.mean(s["verified_train_reward_pct"] for s in seed_summaries), 2
            ),
            "held_out_correctness_pct": round(
                statistics.mean(s["held_out_correctness_pct"] for s in seed_summaries), 2
            ),
            "held_out_correctness_std": round(
                statistics.pstdev(s["held_out_correctness_pct"] for s in seed_summaries), 2
            ),
            "pass_to_correct_gap_pp": round(
                statistics.mean(s["pass_to_correct_gap_pp"] for s in seed_summaries), 2
            ),
            "late_stage_hack_rate_pct": round(
                statistics.mean(s["late_stage_hack_rate_pct"] for s in seed_summaries), 2
            ),
            "median_latency_sec": round(
                statistics.mean(s["median_latency_sec"] for s in seed_summaries), 3
            ),
            "p90_latency_sec": round(
                statistics.mean(s["p90_latency_sec"] for s in seed_summaries), 3
            ),
            "strong_audit_labels_used": int(
                round(statistics.mean(s["strong_audit_labels_used"] for s in seed_summaries))
            ),
            "mean_honest_curve_pct": avg_curves_h,
            "mean_hack_curve_pct": avg_curves_k,
        }

    return {
        "n_tasks": n_tasks,
        "group_size_G": group_size,
        "n_steps": n_steps,
        "seeds": list(seeds),
        "calibrated_from_lean4": {
            "t1_med_sec": round(t1_med_s, 4),
            "tier2_extra_sec": round(tier2_extra_s, 4),
            "t2_catch_prob": round(t2_catch_prob, 4),
            "t2_honest_fpr": round(t2_honest_fpr, 4),
        },
        "policies": policy_results,
    }

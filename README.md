# Anti-Reward-Hacking Axiom Gate in Lean 4: Preventing Vacuous Truths, Unsound Axioms, and Specification Gaming in Neuro-Symbolic Verification

> **VeriShield Research Program — Paper 1.2 (`v1.0.0`)**  
> **Author:** Noppadon Chaiwisut (`นพดล ชัยวิสูตร`) — Independent Researcher, Thailand  
> **ORCID:** [0009-0005-2881-8458](https://orcid.org/0009-0005-2881-8458)  
> **License:** Dual-licensed under [CC BY 4.0](./LICENSE) (manuscripts, figures, & datasets) and [MIT](./LICENSE) (source code in `colab_lab/`)

---

## Overview

`ARH-Gate` (*Anti-Reward-Hacking Axiom & Vacuity Gate*) is a five-layer defense-in-depth admission architecture for `Lean 4.36.0` designed to prevent reward hacking and specification gaming in LLM-driven Automated Theorem Proving (ATP), formally verified program synthesis, and Reinforcement Learning with Verifiable Rewards (RLVR / GRPO). It unifies:

1. **OS-Sandboxed Clean-Environment Elaboration & Dependency Hash Pinning (`ElabInt`)**: Isolates elaborated `Expr` objects and locks transitive dependency hashes.
2. **Independent Multi-Kernel Replay & Execution-Path Integrity (`NoExecDiv`)**: Enforces strict kernel axiom closure $\mathcal{T}_0 = \{\texttt{propext}, \texttt{Classical.choice}, \texttt{Quot.sound}\}$ with zero `sorryAx` or unsound `native_decide` / `@[csimp]` smuggling.
3. **Four-Way Anti-Vacuity & Junk-Value Gate**: Combines `VacQ`, `TrivNeg`, Guard-Aware Junk Linter, and executable witness checking.
4. **Mode-Adaptive Semantic Alignment**: Integrates `SA-PASS`/`SAE`, Hoare-triple behavioral testing, and blind back-translation.
5. **Two-Tier Low-Pass Budgeted (`LB-GRPO`) Auditing Schedule**: Uses reflected penalties ($c = 2b - a$) to bound strong-audit overhead during RLVR training.

---

## Key Empirical Results (`Lean 4.36.0`, \$0 Colab Budget)

- **RQ1 — `ARH-RedTeam` ($N=96$: 48 Exploits `A1`–`A8` + 48 Honest Proofs):**
  - **Tier-1 (`ARH-Gate` Fast Mode):** **96.77% F1** (**93.75%** exploit recall, **0.00%** honest FPR, **0.5750 s** median latency).
  - **Full Mode (`ARH-Gate` Full):** **100.00% exploit recall (48/48)** (**92.31% F1**, **16.67%** honest FPR isolated to M2 code stubs, **5.5791 s** median latency).
- **RQ2 — Vacuity & Junk-Value Detection ($N=96$ across 3 slices):**
  - **100.00%** vacuity and junk catch with **0.00%** accepted-error across all three slices (with transparent root-cause diagnosis of prototype SAE $\alpha$-renaming FPR).
- **RQ3 — 5-Seed Calibrated `LB-GRPO` ($p=10\%$):**
  - Reduces strong-audit labels by **90.0%** (**1,619** vs. **16,203**), cuts late-stage hack rate from **12.70%** to **2.68%**, raises held-out correctness from **84.19%** to **91.44%**, and runs **8.92×** faster than Full Tier-2 Oracle (**0.584 s** vs. **5.209 s** median latency).

---

## Repository Structure

- [`manuscript_en/`](./manuscript_en/) — English 2-column manuscript ([`paper-01-2-anti-reward-hacking-en.pdf`](./manuscript_en/paper-01-2-anti-reward-hacking-en.pdf), 11 pp.), `main_en.tex`, `references.bib` (41 verified primary references), and Colab compilation script.
- [`manuscript_th/`](./manuscript_th/) — Thai 1-column manuscript ([`paper-01-2-anti-reward-hacking-th.pdf`](./manuscript_th/paper-01-2-anti-reward-hacking-th.pdf), 13 pp.), `main_th.tex`, `references.bib`, and Colab compilation/plotting scripts.
- [`figures/`](./figures/) — Publication-grade `300 DPI` figures (`PDF` / `PNG` / `SVG`).
- [`colab_lab/`](./colab_lab/) — Reproducible `/content/work/paper01_2_arh_gate/` \$0 Google Colab CPU runbook (`README_COLAB_P12_RUNBOOK.md`), notebook (`colab_paper01_2_runner.ipynb`), and Python/Lean 4 evaluation harness (`arh_gate_engine.py`, `redteam_and_benchmarks_p12.py`, `lb_grpo_simulator_p12.py`, `run_arh_experiment.py`, `plot_paper01_2_figures.py`).
- [`results/`](./results/) — `RO-Crate 1.1` metadata (`ro-crate-metadata.json`), cryptographic checksums (`SHA256SUMS.txt`, `19/19 OK`), `.jsonl` checkpoints (`gate0_n5_p12.jsonl`, `rq1_redteam_table4.jsonl`, `rq2_benchmarks_table5.jsonl`, `ablation_table6.jsonl`, `rq3_lb_grpo_trajectories.jsonl`), and `summary_metrics_p12.json`.
- [`CITATION.cff`](./CITATION.cff) & [`LICENSE`](./LICENSE) — Machine-readable citation metadata and `CC BY 4.0 + MIT` dual license.

---

## Reproducibility

1. Open [`colab_lab/colab_paper01_2_runner.ipynb`](./colab_lab/colab_paper01_2_runner.ipynb) in Google Colab (CPU runtime, \$0 budget).
2. Follow [`colab_lab/README_COLAB_P12_RUNBOOK.md`](./colab_lab/README_COLAB_P12_RUNBOOK.md) to execute `Gate 0 (N=5)` ➔ `RQ1` ➔ `RQ2 + Ablation` ➔ `RQ3 + Figures + RO-Crate 1.1` inside `/content/work/paper01_2_arh_gate/`.
3. Verify artifact integrity inside [`results/`](./results/) using:
   ```bash
   sha256sum -c SHA256SUMS.txt
   ```

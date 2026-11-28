# คู่มือปฏิบัติการทดลอง Google Colab งบ $0 (`Paper 1.2 — ARH-Gate`)

> **ผู้วิจัยหลัก:** `นพดล ชัยวิสูตร (Noppadon Chaiwisut)` | `Independent Researcher, Thailand` | `ORCID: 0009-0005-2881-8458`  
> **การแยกขอบเขตคู่ขนาน (`Parallel Multi-Chat Isolation`):** โฟลเดอร์ `colab_lab_p12/` แยกขาดจาก `colab_lab/` ของ Paper 1.1 100% รันใน `/content/work/paper01_2_arh_gate/` และใช้ **Colab `CPU` Runtime (`$0`)** เพียงอย่างเดียว จึง **ไม่แย่งคิว `T4 GPU`** กับ Paper 1.1

---

## 1. โครงสร้างชุดไฟล์ทดลอง (`papers/paper-01-verify-loop/colab_lab_p12/`)

| ไฟล์ | หน้าที่หลักและความเชื่อมโยงกับตารางใน Paper 1.2 |
| :--- | :--- |
| `arh_gate_engine.py` | ประตูทวนสอบ 5 ชั้น (`ARH-Gate`: `Clean-Env ElabInt & DepHash`, `leanchecker + Meta Replay T0 + NoExecDiv`, `VacQ + Guard-Aware Junk Linter + Falsifier`, `SA-PASS + SAE / Spec-Harness`, `SHA-256 Attestation`) และตัวตรวจเปรียบเทียบ `B1–B7` |
| `redteam_and_benchmarks_p12.py` | ด่าน `Gate 0: Micro-Sample N=5`, ชุดโจมตีจริง `ARH-RedTeam 96 เคส` (`48 Exploits A1–A8 + 48 Honest Proofs` สำหรับ **ตารางที่ 4 & 6**), และชุดข้อมูล `RQ2 96 เคส` (`ProofNetVerif/SAE`, `ShadowBench M1`, `Verina/VeriBench M2` สำหรับ **ตารางที่ 5**) |
| `lb_grpo_simulator_p12.py` | การทดลองวงรอบ `Low-Pass Budgeted (LB) GRPO` + `Reflected Penalty (c = 2b - a)` 6 นโยบาย × 5 Seeds ที่ปรับเทียบค่าความหน่วงและอัตราจับกลโกงจากผลรัน Lean 4 จริง (สำหรับ **ตารางที่ 7**) |
| `run_arh_experiment.py` | ตัวควบคุมหลักบน `/content/work/paper01_2_arh_gate/` บังคับ `Gate 0 (N=5)`, ตรวจ `quota_guard.py`, เขียน `.jsonl` พร้อม `flush() + fsync()`, และแพ็ก `RO-Crate 1.1` + `SHA256SUMS.txt` |
| `plot_paper01_2_figures.py` | วาดแผนภาพสถาปัตยกรรม (`Fig 1–2`) และกราฟผลรันจริง (`Fig 3–4`) ที่ความละเอียด `300 DPI` (`PNG`, `SVG`, `PDF`, กว้าง `2200+ px`) จาก `summary_metrics_p12.json` เท่านั้น |
| `colab_paper01_2_runner.ipynb` | สมุดบันทึก Google Colab พร้อมกดรันทีละเซลล์ (`Cell 1` ➔ `Cell 5`) |

---

## 2. วิธีรันบน Google Colab (`CPU` งบ `$0` — ใช้เวลารวม ~6–10 นาที)

1. **แพ็กไฟล์บน Windows (PowerShell 5.1):** *(สคริปต์รันให้แล้ว พร้อมใช้งานทันทีที่ `papers\paper-01-verify-loop\colab_lab_p12\paper01_2_colab_lab_bundle.zip`)*
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\pack_paper01_2_colab_bundle.ps1
   ```
2. **เปิด Google Colab (`Runtime -> Change runtime type -> CPU`):**
   - อัปโหลด `colab_paper01_2_runner.ipynb`
   - อัปโหลด `paper01_2_colab_lab_bundle.zip` วางไว้ในแถบ **Files (`/content/`)** ด้านซ้าย
3. **กดรันตามลำดับ `Cell 1` ➔ `Cell 2` (`Gate 0: N=5`) ➔ `Cell 3` (`RQ1`) ➔ `Cell 4` (`RQ2 + Ablation`) ➔ `Cell 5` (`RQ3 + 300 DPI Figs + RO-Crate ZIP`)**
4. **ดาวน์โหลดผลลัพธ์กลับเครื่อง:** เปิดแถบ **Files** ➔ โฟลเดอร์ `work` ➔ ดาวน์โหลด **`paper01_2_colab_results.zip`** กลับมาวางเพื่อผสานเข้าต้นฉบับ Paper 1.2 (ก้าวที่ 4A/4B) และอัปเดต `STATE.md` ต่อไป

# XenoGeometry 5D Sparse Ising / Max-Cut Solver: Black-Box Verification Note, Operating-Boundary Map & Client-Blinded Evaluation Protocol

**Author:** Jimmy Williams (Independent Researcher, New York, NY)  
**Contact:** `messagejimmywilliams@gmail.com`  
**Date:** 2026-12-25  |  **Version:** `v1.0.0`  
**Zenodo DOI:** `10.5281/zenodo.25648226`  |  **Public Verification Repository:** https://github.com/xenogeometry/xeno-oim-verify  
**Intellectual Property:** **Patent Pending** — 3 U.S. Provisional Patent Applications filed December 2026 (Sole Inventor: Jimmy Williams).

> **Statutory Enablement & Honesty Notice (35 U.S.C. § 112(a)):** All benchmark scores, wall-clock runtimes, throughput metrics, and spin bitstrings reported in this note are **Deterministic Offline GPU Coupled-Oscillator Simulations (NOT Quantum Hardware Measurements and NOT Physical Laboratory Bench Data)**.

---

## 1. Scope, Black-Box Verification Posture, Non-Disclosure Statement & Core Claims

This technical note provides an independently auditable **black-box empirical verification package** for the XenoGeometry 5D sparse Ising / Max-Cut GPU solver across standard Stanford Gset instances (`N = 7,000` to `20,000`), synthetic structured sparse benchmarks (`N = 4,000`), and a `1,000,000`-node sparse toroidal lattice.

### Black-Box Non-Disclosure Posture
- **Included Publicly:** Exact multi-seed benchmark tables parsed programmatically from archived GPU receipts, conservative fixed-cycle time-to-target (`TTT99`) measurements, candid operating-boundary disclosures where a matched-budget discrete symplectic reference baseline outperforms the baseline solver mode, independently verifiable `+1/-1` spin bitstrings (`verify_cuts.py`), same-SKU deterministic `SHA-256` state receipts, and a pure-Python zero-dependency client-side graph-blinding toolkit (`blind_eval/`).
- **Intentionally Withheld:** Proprietary GPU compute kernels, binary executables, continuous-phase update formulations, escape/crossover internal mechanics, and hyperparameter schedules are withheld as trade secrets and pending patent subject matter. Independent verification relies solely on externally checkable outputs (bitstring cuts, Ising energies, wall-clock budgets, deterministic hashes, and exact gauge-symmetry checks).

### Core Empirical Claims (Strictly Scoped)
1. **Same-Silicon `G81` (`N = 20,000`, `|E| = 40,000`) 10-Seed Advantage:** On `1x NVIDIA GeForce RTX 5090` at matched `367.1B` edge-step-replicas (ESR), XenoGeometry 5D achieves `Mean = 14024.00` (`Min = 14016`, `Max = 14032`, `+0` residual single-flip defects across `10/10` seeds) vs. `Mean = 13941.20` (`Max = 13944`) for the Goto et al. (2021) discrete-spin symplectic CUDA baseline (`+82.80` mean cut lift; `10/10` vs. `0/10` hitting `13,992`).
2. **Explicit Topology Operating Boundary:** Across 9 sparse topologies (`5` seeds each on both `RTX 5090` and `RTX PRO 4500`), the baseline solver mode wins `4/4` sub-percolating sparse / toroidal spin-glass instances (`G67`, `G70`, `G72`, `G77`) by `+38.0` to `+109.2` cut, while the Goto et al. (2021) CUDA baseline is faster and achieves higher mean cuts on `5/5` spanning-percolated / dense-hub instances under the unmodified baseline mode. An adaptive multi-island hybrid mode substantially narrows this gap on `4x RTX PRO 4500` (`+34.67` on `G64`, `+9.33` on `G60`, and beating `1x` matched-ESR Goto CUDA on weighted `synth_powergrid_4k`).
3. **Deterministic Reproducibility & Exact Global-pi Gauge Invariance:** Every reported run passes exact `0.00` cut delta and bit-exact `SHA-256` invariance under uniform global half-turn phase inversion (`Global-pi`), plus `100%` cross-SKU bit-exact state parity across `RTX 5090` and `RTX PRO 4500` Blackwell GPUs.

---

## 2. Multi-Seed TTT99 Shootout (Conservative Upper Bound) & 9-Topology Operating Boundary Map

> **Conservative Fixed-Cycle TTT99 Methodology:** All `TTT99` values in Table 1 are computed using the **full fixed-cycle wall-clock runtime** `T_run` with **no early-exit stopping** upon first target crossing: `TTT99 = T_run * ln(0.01) / ln(1 - p)` (or `T_run` when `p = 1.0`). Because `G81` already crosses `99.0%` of the `14,030` reference cut at cycle `C4` and `99.5%` at cycles `C10–C33` (out of `200` total cycles), every reported `TTT99` figure below is a **strict conservative upper bound** relative to early-stopping implementations.

### Table 1 — `1x RTX 5090` `G81` (`N = 20,000`, `|E| = 40,000`) 10-Seed Same-Silicon Matched-ESR Shootout (`367.1B` ESR)

| Engine (`1x NVIDIA GeForce RTX 5090`, Seeds `20261224..20261233`) | Budget (`1,024` Replicas) | Mean Cut (`Min / Max`) | `+1-Flip` Defects | Mean Wall (`s`) | `>= 13,992` Hits (`TTT99`) | `>= 14,020` Hits (`TTT99`) | `>= 14,028` Hits (`TTT99`) | Global-pi Pass |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| **XenoGeometry 5D (Baseline GPU Mode)** | `200` cycles (`367.10B` ESR) | **14,024.00** (`14,016` / `14,032`) | `+0.0` | `19.522 s` | **`10/10` (`19.522 s`)** | **`8/10` (`55.859 s`)** | `1/10` (`853.271 s`) | `10/10` (`0.00`) |
| **Goto et al. (2021) Symplectic CUDA Ref** | `8,962` steps (`367.08B` ESR) | `13,941.20` (`13,938` / `13,944`) | N/A | `10.534 s` | `0/10` (`unreached`) | `0/10` (`unreached`) | `0/10` (`unreached`) | N/A |

### Table 2 — `1x RTX 5090` & `1x RTX PRO 4500` 9-Topology Operating Boundary Map (`5` Seeds, `512R x 120C`, Matched ESR)

To eliminate cherry-picking, Table 2 reports all 9 benchmark topologies (`5` independent seeds `20261224..20261228`) across both Blackwell SKUs. XenoGeometry 5D produced `100%` bit-exact identical cuts across `RTX 5090` and `RTX PRO 4500` on all `45/45` trials (`45/45` Global-pi pass). The empirical overlap percolation fraction cleanly separates the two operating regimes:

| Graph | `N` / `|E|` (`avg_deg`) | Overlap Percolation | Xeno Mean (`Min/Max`) | Xeno Wall `5090` / `PRO 4500` | Goto CUDA Mean (`5090` / `PRO 4500`) | Goto Wall `5090` / `PRO 4500` | `Delta` (Xeno − Goto `5090`) | Regime Outcome |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `G67` | `10,000` / `20,000` (`4.00`) | `32.46%` | `6,937.20` (`6,930/6,942`) | `4.399 s` / `6.019 s` | `6,898.40` / `6,898.00` | `1.003 s` / `2.230 s` | `+38.80` | **Sub-Percolating Win (5/5)** |
| `G64` | `7,000` / `41,459` (`11.85`) | `46.95%` | `8,599.80` (`8,580/8,625`) | `14.219 s` / `18.641 s` | `8,711.00` / `8,710.20` | `0.758 s` / `1.488 s` | `-111.20` | Percolated / Goto Baseline Advantage |
| `G60` | `7,000` / `17,148` (`4.90`) | `46.65%` | `14,110.40` (`14,102/14,122`) | `5.852 s` / `8.050 s` | `14,157.40` / `14,161.60` | `0.626 s` / `1.314 s` | `-47.00` | Percolated / Goto Baseline Advantage |
| `G61` | `7,000` / `17,148` (`4.90`) | `47.05%` | `5,723.80` (`5,709/5,746`) | `5.825 s` / `8.039 s` | `5,780.40` / `5,781.00` | `0.627 s` / `1.319 s` | `-56.60` | Percolated / Goto Baseline Advantage |
| `G70` | `10,000` / `9,999` (`2.00`) | `34.20%` | `9,557.00` (`9,549/9,569`) | `3.730 s` / `4.872 s` | `9,447.80` / `9,448.00` | `0.911 s` / `2.137 s` | `+109.20` | **Sub-Percolating Win (5/5)** |
| `G72` | `10,000` / `20,000` (`4.00`) | `32.09%` | `6,988.80` (`6,984/6,994`) | `4.385 s` / `5.994 s` | `6,950.80` / `6,949.60` | `1.001 s` / `2.229 s` | `+38.00` | **Sub-Percolating Win (5/5)** |
| `G77` | `14,000` / `28,000` (`4.00`) | `31.58%` | `9,912.00` (`9,910/9,916`) | `5.785 s` / `7.930 s` | `9,863.60` / `9,862.80` | `1.597 s` / `4.027 s` | `+48.40` | **Sub-Percolating Win (5/5)** |
| `SYNTH_POWERGRID_4K` | `4,000` / `9,600` (`4.80`) | `47.16%` | `5,332.40` (`5,327/5,342`) | `3.184 s` / `4.231 s` | `5,340.20` / `5,338.40` | `0.567 s` / `0.813 s` | `-7.80` | Percolated / Goto Baseline Advantage |
| `SYNTH_CHIPROUTE_4K` | `4,000` / `13,000` (`6.50`) | `46.65%` | `3,753.60` (`3,741/3,765`) | `3.954 s` / `5.240 s` | `3,782.80` / `3,785.80` | `0.588 s` / `0.811 s` | `-29.20` | Percolated / Goto Baseline Advantage |

*Candid Operating-Boundary Summary:* On the **4 sub-percolating sparse / toroidal topologies** (`G67`, `G70`, `G72`, `G77`), XenoGeometry 5D beats the matched-ESR Goto et al. (2021) CUDA baseline on `20/20` trials (`+38.00` to `+109.20` mean cut, hitting `>= 99.7%` of literature reference cuts on `5/5` seeds vs. `0/5` for Goto CUDA). On the **5 spanning-percolated / transitional topologies** (`G64`, `G60`, `G61`, `synth_powergrid_4k`, `synth_chiproute_4k`), Goto CUDA executes `5x–18x` faster wall-clock and outperforms the unmodified single-GPU baseline mode on all 5 instances.

---

## 3. Fixed-Budget 4x Blackwell Weak Scaling & Phase 2 Hybrid A/B Ablation

> **Strict Statistical Separation Notice:** Table 3 reports **single-seed (`N = 1`, seed `20261224`) fixed-budget multi-GPU weak scaling and throughput**, NOT statistical `TTT99`. Table 4 reports a **3-seed (`N = 3`, seeds `20261224..20261226`) `4x RTX PRO 4500` A/B ablation** (`homogeneous` vs. `hybrid`) with no `4x`-scaled Goto baseline. Neither table is conflated with the 10-seed `TTT99` shootout in Table 1.

### Table 3 — `4x` Blackwell Fixed-Budget Multi-GPU Weak Scaling & Throughput (`N = 1`, Seed `20261224`)

| Cluster SKU | Graph (`N`) | Replicas x Cycles | Raw Cut (`+1-Flip`) | Cluster Wall (`s`) | E2E Throughput (`ps/esr`) | `bt_990` / `bt_995` Cycle | Global-pi | State `SHA-256` (first 16) |
|---|---|---|---:|---:|---:|:---:|:---:|---|
| `1x RTX 5090` | `G81 (20k)` | `1,024R x 200C` | **`14,026`** (`+0`) | `19.568 s` | `53.30 ps/esr` | `C4` / `C33` | `PASS (0.00)` | `8ed2a0b838d98c08` |
| `2x RTX 5090` | `G81 (20k)` | `2,048R x 200C` | **`14,032`** (`+0`) | `19.917 s` | `27.13 ps/esr` | `C4` / `C10` | `PASS (0.00)` | `7c039f972824e0c5` |
| `4x RTX 5090` | `G81 (20k)` | `4,096R x 200C` | **`14,040`** (`+0`) | `19.901 s` | `13.55 ps/esr` | `C4` / `C10` | `PASS (0.00)` | `c28895dcd2d29e4b` |
| `4x RTX 5090` | `G67 (10k)` | `4,096R x 200C` | **`6,944`** (`+0`) | `11.730 s` | `15.98 ps/esr` | `C4` / `C7` | `PASS (0.00)` | `d3b34b376c2aef55` |
| `4x RTX 5090` | `Torus-1M (1M)` | `1,024R x 40C` | **`696,568`** (`+2`) | `108.414 s` | `12.83 ps/esr` | N/A (synthetic) | `PASS (0.00)` | `b70f967068f0b4eb` |
| `4x RTX PRO 4500` | `G81 (20k)` | `4,096R x 200C` | **`14,040`** (`+0`) | `27.480 s` | `18.71 ps/esr` | `C4` / `C10` | `PASS (0.00)` | `c28895dcd2d29e4b` |
| `4x RTX PRO 4500` | `G67 (10k)` | `4,096R x 200C` | **`6,944`** (`+0`) | `15.324 s` | `20.87 ps/esr` | `C4` / `C7` | `PASS (0.00)` | `d3b34b376c2aef55` |
| `4x RTX PRO 4500` | `Torus-1M (1M)` | `1,024R x 40C` | **`696,568`** (`+2`) | `164.641 s` | `19.49 ps/esr` | N/A (synthetic) | `PASS (0.00)` | `b70f967068f0b4eb` |

- **Weak-Scaling Efficiency (`1x -> 2x -> 4x RTX 5090` on `G81`):** Wall time stays nearly constant (`19.568 s -> 19.917 s -> 19.901 s`, **`98.33%`** 4-GPU weak-scaling efficiency) while aggregate `4x` throughput reaches **`13.55 ps/esr`** on `G81` (`14,040`) and **`12.83 ps/esr`** (`77.92 billion` esr/sec) on the `1,000,000`-node torus (`696,568`).
- **Cross-SKU Bit-Exact Parity (`4x RTX 5090 == 4x RTX PRO 4500`):** All three `4x` benchmarks (`G81`, `G67`, `Torus-1M`) produce **100% bit-exact identical `SHA-256` final state digests** across both Blackwell SKUs.

### Table 4 — Phase 2 Adaptive Hybrid Mode `4x RTX PRO 4500` A/B Ablation (`N = 3` Seeds, `2,048R x 120C`)

| Graph | `4x` Homogeneous Mean (`Max`, `+1-Flip`) | Hom Wall (`s`) | `4x` Hybrid Mean (`Max`, `+1-Flip`) | Hyb Wall (`s`) | `Delta` (Hybrid − Hom) | Global-pi (`3/3`) |
|---|---:|---:|---:|---:|---:|:---:|
| `G64` | `8,621.67` (`8,625`, `+17.67`) | `19.545 s` | **`8,656.33`** (`8,674`, `+0.33`) | `20.586 s` | **`+34.67`** | `PASS (0.00)` |
| `G60` | `14,133.33` (`14,139`, `+0.67`) | `8.252 s` | **`14,142.67`** (`14,157`, `+0.00`) | `8.459 s` | **`+9.33`** | `PASS (0.00)` |
| `G61` | `5,746.67` (`5,760`, `+0.67`) | `8.284 s` | **`5,742.33`** (`5,747`, `+0.00`) | `8.509 s` | **`-4.33`** | `PASS (0.00)` |
| `synth_powergrid_4k` | `5,344.00` (`5,348`, `+1.67`) | `4.300 s` | **`5,345.67`** (`5,351`, `+1.33`) | `4.278 s` | **`+1.67`** | `PASS (0.00)` |
| `synth_chiproute_4k` | `3,764.67` (`3,772`, `+1.33`) | `5.376 s` | **`3,763.00`** (`3,768`, `+0.00`) | `5.588 s` | **`-1.67`** | `PASS (0.00)` |

- **Zero-Regression Sub-Percolating Controls (`4x RTX PRO 4500`, `4,096R x 200C`):** On `G81` (`14,040` in `27.121 s`, `SHA-256 = c28895dcd2d29e4b...`) and `G67` (`6,944` in `15.437 s`, `SHA-256 = d3b34b376c2aef55...`), Hybrid mode preserves `100%` bit-exact parity with Homogeneous mode (`+0` regression, `AllIslandsGPi = true`).
- **Candid Scope Note:** Hybrid mode delivers strong gains on dense frustrated `G64` (`+34.67` mean, `Max = 8,674`, reducing residual 1-flip defects from `+17.67` to `+0.33`), lifts `G60` (`+9.33`, `Max = 14,157`), and beats `1x` matched-ESR Goto CUDA on weighted `synth_powergrid_4k` (`5,345.67` vs. `5,338.40–5,340.20`), while remaining slightly below `1x` Goto CUDA on `G64`, `G60`, `G61`, and `synth_chiproute_4k` at `120` cycles.

---

## 4. Independent Bitstring Verification, Same-SKU SHA-256 Receipts & Exact Global-pi Invariance

### Included Verifiable Spin Bitstrings (`bitstrings/` + `verify_cuts.py`)
The `4x` cloud benchmark receipts summarized in Tables 1–4 persisted cryptographic state `SHA-256` hashes rather than raw `N`-node spin dumps on disk. Rather than fabricating or relabeling cloud vectors, this release ships **two fresh, independently verifiable local GPU bitstrings** exported directly on `NVIDIA GeForce GTX 1660 Ti` (`local_GTX1660Ti`) under exact `Global-pi = 0.00` verification:

| Bitstring File (`bitstrings/`) | Graph (`N`, `|E|`) | Hardware Label | Verified Max-Cut | Ising Energy | Bitstring `SHA-256` (verified by `verify_cuts.py`) | Solver State `SHA-256` |
|---|---|---|---:|---:|---|---|
| `G81_local_GTX1660Ti_cut14012.spins.txt` | `G81` (`20,000`, `40,000`) | `local_GTX1660Ti` | **`14,012`** | `27,990` | `a71433807b6249baa895d18be6329bb2b4aa5482997de54fce9262dd26965bf0` | `dcaf6059bd6c9e9d964deddc9fa2eb43cce50056e1fc9ba4c61192b976b802e4` |
| `G67_local_GTX1660Ti_cut6932.spins.txt` | `G67` (`10,000`, `20,000`) | `local_GTX1660Ti` | **`6,932`** | `14,006` | `353331179d7d4a294d671b67791a18923ab80f790fa35553f63d75b25120b6ba` | `f300e1b90eb02fa44810aef4760a30117972b12355e4efb65509fb9c37105d20` |

- **Gate A Deterministic Replay Receipt:** Local `G81` (`14,012`, `+0` 1-flip) reproduces the exact locked Gate A digest `GlobalSHA256 = dcaf6059bd6c9e9d964deddc9fa2eb43cce50056e1fc9ba4c61192b976b802e4` (`GPiD = 0.00`, `GPiE = 0.00e0`, `AllIslandsGPi = true`).
- **Independent Local Check (2 Commands):** Download official `G67` / `G81` Stanford Gset files and run:
  ```bash
  python3 verify_cuts.py G67.txt bitstrings/G67_local_GTX1660Ti_cut6932.spins.txt
  python3 verify_cuts.py G81.txt bitstrings/G81_local_GTX1660Ti_cut14012.spins.txt
  ```
  The verifier recomputes Max-Cut and Ising energy directly from the edge list, checks the bitstring `SHA-256`, and exits `0` iff cut error is strictly `0`.
- **Exact `0.00` Global-pi Gauge Invariance:** Every reported XenoGeometry 5D run in Tables 1–4 and `bitstrings/` was executed in duplicate under a uniform global half-turn phase shift (`+pi` across all initial oscillators), asserting `0.00` cut delta, `0.00e0` energy delta, and `100%` `SHA-256` parity across all islands.

---

## 5. Client-Side Blinded-Graph Evaluation Protocol (`blind_eval/`)

To allow institutional and enterprise evaluators to test proprietary sparse graphs without disclosing sensitive asset labels—and without transferring proprietary solver binaries—this release includes the open-source pure-Python client blinding package in `blind_eval/` (`blind_graph.py`, `README_CLIENT_EVAL.md`, `EVALUATION_MNDA_TERMS.txt`, `SHA256SUMS.txt`).

### Verified End-to-End Blinding & Security Gate Summary
- **Exact Mathematical Round-Trip (`0.00` Cut & Energy Error):** Verified end-to-end on `G67` (`10,000` nodes, recovered original Max-Cut `6,932.0`, Ising energy `14,006`, parity error `0.00 / 0.00`) and weighted `synth_powergrid_4k` (`4,000` nodes, `w in [-3..3]`, recovered Max-Cut `5,323.0`, Ising energy `10,713`, parity error `0.00 / 0.00`).
- **Adversarial Server-Side Gate (`8/8` Fail-Closed Rejections):** Replay of a spent single-use token, expired token, 1-character signature tamper, unauthorized mode escalation, replica-cap escalation, oversized `N`, integer weight overflow (`|w| > 10,000`), and malformed edge injection were all rejected fail-closed with zero GPU invocations and zero residual temporary files.

### Candid Signed-Graph Switching Isomorphism Scope
- **Completely Erased Before Upload:** Original vertex IDs, netlist/bus/asset labels, physical spatial coordinates, edge ordering, local spin polarities, and non-frustrated edge signs (via OS CSPRNG vertex permutation `pi` and local `Z_2` gauge `sigma`, with `secret_key.json` kept strictly local and air-gapped).
- **Preserved by Mathematical Necessity:** Graph dimensions `(N, |E|)`, degree sequence, unlabeled adjacency structure up to graph isomorphism, unsigned edge weight magnitudes `|w|`, and frustrated cycle parities.
- **Regulated / Topology-Classified Upgrade Path:** Workloads whose unlabeled graph structure itself is classified or regulated (ITAR, EAR, classified government, PII, PHI) MUST NOT be submitted via software blinding; they upgrade to **Hardware-Attested Confidential GPU (TEE)** execution or a **Post-Contract On-Premise Sealed Appliance**.

### Ephemeral Zero-Data-Retention (ZDR) Honesty
- **Production Cloud Tier:** Ephemeral job workspaces execute strictly in volatile RAM-only (`tmpfs`) storage purged immediately on job completion or error.
- **Local Single-Node Demonstrations:** Perform best-effort logical zero-overwrite (`0x00`), `fsync`, and `unlink` immediately upon exit, candidly acknowledging that physical NVMe/SSD controllers perform hardware wear-leveling beyond OS-level overwrite guarantees.

### Evaluation Terms & Legal Notice Summary (Full Text in `LICENSE_EVAL_NOTICE.txt`)
1. **AS-IS & Liability Cap:** Provided strictly AS-IS with zero express or implied warranties and a maximum aggregate liability of `$0.00` for unpaid evaluations.
2. **Data Compliance Warranty:** Evaluators warrant that submitted graphs contain zero ITAR, EAR, classified, PII, or PHI material.
3. **IP Reservation & Anti-Probing:** All solver internals remain the exclusive property of Jimmy Williams (**Patent Pending — 3 U.S. Provisional Patent Applications filed Dec. 2026**); automated oracle probing or reverse engineering is strictly prohibited.
4. **35 U.S.C. § 112(a) Simulation Notice:** All outputs are Deterministic Offline GPU Simulations and are not quantum or physical bench data.

### Request a Single-Use Blinded Evaluation Token
To benchmark your own blinded sparse graph (`N` up to `250,000+`) using `blind_eval/blind_graph.py`, contact **Jimmy Williams** at **`messagejimmywilliams@gmail.com`** with your target dimensions `(N, |E|)` and intended evaluation scope, or inspect the public verification kit at **https://github.com/xenogeometry/xeno-oim-verify** (Zenodo DOI: `https://doi.org/10.5281/zenodo.25648226`).

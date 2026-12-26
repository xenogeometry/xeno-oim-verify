# XenoGeometry 5D — Black-Box Ising / Max-Cut Verification Kit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25648226.svg)](https://doi.org/10.5281/zenodo.25648226)  
**Preprint PDF (1-Click Download):** [Download `Zenodo_Verification_Note.pdf` (Zenodo)](https://zenodo.org/records/25648226/files/Zenodo_Verification_Note.pdf?download=1) | **Permanent DOI:** [https://doi.org/10.5281/zenodo.25648226](https://doi.org/10.5281/zenodo.25648226)  
**Author:** Jimmy Williams (Independent Researcher, New York, NY) | **Contact:** `messagejimmywilliams@gmail.com`  
**Intellectual Property:** **Patent Pending** — 3 U.S. Provisional Patent Applications filed Dec. 2026 (Sole Inventor: Jimmy Williams).

> **Statutory Notice (35 U.S.C. § 112(a)):** All benchmark outputs, timings, and spin bitstrings in this repository are **Deterministic Offline GPU Coupled-Oscillator Simulations (NOT Quantum Hardware and NOT Physical Bench Data)**.

---

## 1. Two-Command Independent Bitstring Verification

Verify the included `local_GTX1660Ti` spin bitstrings directly against official Stanford Gset edge-list files (`G67.txt`, `G81.txt`) using zero-dependency Python 3:

```bash
python3 verify_cuts.py path/to/G67.txt bitstrings/G67_local_GTX1660Ti_cut6932.spins.txt
python3 verify_cuts.py path/to/G81.txt bitstrings/G81_local_GTX1660Ti_cut14012.spins.txt
```

`verify_cuts.py` recomputes exact Max-Cut and Ising energy directly from the edge list, checks the bitstring `SHA-256`, and exits `0` iff cut error is strictly `0`.

---

## 2. Headline Audited Results (See `Zenodo_Verification_Note.md` for Full Tables & Operating Boundaries)

- **`1x RTX 5090` `G81` (`20k`) 10-Seed Matched-ESR Shootout (`367.1B` ESR, Conservative Fixed-Cycle `TTT99`):**
  - **XenoGeometry 5D:** `Mean = 14,024.00` (`Max = 14,032`, `+0` 1-flip defects), **`10/10 >= 13,992` (`TTT99 = 19.522 s`)**, **`8/10 >= 14,020` (`TTT99 = 55.859 s`)**, `10/10` exact `0.00` Global-pi.
  - **Goto et al. (2021) CUDA Ref:** `Mean = 13,941.20` (`Max = 13,944`, `10.534 s`), `0/10 >= 13,992`.
- **9-Topology Operating Boundary (`5` Seeds, `RTX 5090` & `RTX PRO 4500`):** `4/4` wins on sub-percolating sparse/toroidal graphs (`G67`, `G70`, `G72`, `G77`: `+38.0` to `+109.2`); candid disclosure of `5/5` spanning-percolated topologies where Goto CUDA outperforms unmodified baseline mode, plus `4x RTX PRO 4500` 3-seed Phase 2 Hybrid A/B ablation (`G64 +34.67`, `G60 +9.33`, `synth_powergrid_4k` beating `1x` Goto CUDA).
- **Fixed-Budget `4x` Blackwell Weak Scaling (`N = 1`, Seed `20261224`):** `G81 = 14,040 (+0)` in `19.901 s` (`98.33%` 4-GPU efficiency, `13.55 ps/esr`), `G67 = 6,944 (+0)` in `11.730 s`, `1,000,000`-node torus = `696,568 (+2)` at **`12.83 ps/esr` (`77.92B esr/s`)**, `100%` bit-exact cross-SKU `SHA-256` parity (`4x RTX 5090 == 4x RTX PRO 4500`).

---

## 3. Client-Side Blinded-Graph Evaluation (`blind_eval/`)

Want to benchmark your own proprietary sparse graph without disclosing node labels, coordinates, or netlist names—and without receiving closed binaries?

1. Inspect and verify `blind_eval/blind_graph.py` (`sha256sum -c blind_eval/SHA256SUMS.txt`).
2. Blind your graph locally (keep `secret_key.json` strictly air-gapped):
   ```bash
   python3 blind_eval/blind_graph.py blind --input my_graph.txt --out-graph blinded.txt --out-key secret_key.json
   ```
3. Request a single-use, expiring ZDR evaluation token from **`messagejimmywilliams@gmail.com`** with target `(N, |E|)`.
4. Unblind locally and assert exact `0.00` Max-Cut & Ising energy parity.

*See `Zenodo_Verification_Note.md` Section 5 and `LICENSE_EVAL_NOTICE.txt` for the candid cryptographic blinding boundary, RAM-only ZDR posture, TEE/on-prem upgrade path, and evaluation terms.*

---

## 4. Citation

```bibtex
@misc{williams2026xenogeometry_oim_verify,
  author       = {Williams, Jimmy},
  title        = {XenoGeometry 5D Sparse Ising / Max-Cut Solver: Black-Box Verification Note, Operating-Boundary Map and Client-Blinded Evaluation Protocol},
  year         = {2026},
  month        = dec,
  version      = {v1.0.0},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25648226},
  url          = {https://github.com/xenogeometry/xeno-oim-verify}
}
```

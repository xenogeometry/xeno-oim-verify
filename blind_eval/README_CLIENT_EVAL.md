# XENOGEOMETRY 5D — Blind-Graph Evaluation Client Guide (`v1.0`)

> **Statutory Notice (35 U.S.C. § 112(a)):** All benchmark and evaluation outputs produced by the XenoGeometry 5D solver are **Deterministic Offline GPU Coupled-Oscillator (OIM) Sparse Graph Simulations (NOT Quantum / NOT Physical Bench Data)**.  
> **Intellectual Property:** **Patent Pending** — 3 U.S. Provisional Patent Applications filed December 2026 (Sole Inventor: Jimmy Williams).

---

## 1. Two-Sided Protection Architecture (Why Both Sides Stay Safe)

Traditional GPU optimization pilots create a deadlock: enterprises refuse to upload raw chip-routing netlists or power-grid topologies, while vendors refuse to hand over proprietary solver binaries or compute shaders for reverse engineering. **XenoGeometry 5D Track A3 resolves both sides cleanly:**

1. **Client-Side Local Blinding (`blind_graph.py`, 100% Open Pure Python Stdlib):**
   - Runs locally inside your air-gapped environment with zero external dependencies and zero network calls.
   - Generates a cryptographically random vertex permutation $\pi: \{1..N\} \to \{1..N\}$ and local $\mathbb{Z}_2$ gauge vector $\sigma \in \{-1, +1\}^N$ via `secrets.SystemRandom()` (OS CSPRNG).
   - Transforms every edge $(u, v, w) \mapsto (\min(\pi(u), \pi(v)), \max(\pi(u), \pi(v)), \sigma_u \sigma_v w)$ and canonically sorts all edges by `(u', v')`.
   - Saves `secret_key.json` **strictly on your machine** (NEVER uploaded).
2. **Zero-Binary Server-Side ZDR Evaluation:**
   - No solver binaries, shaders, or source code are transferred to the client.
   - Each evaluation requires a **single-use, expiring, HMAC-SHA256-signed token** binding `buyer_id`, `expires_utc`, `max_nodes`, `max_edges`, `max_replicas`, `max_cycles`, and `allowed_modes`, enforced by an atomic replay lock before GPU execution.
   - **Zero-Data-Retention (ZDR) Handling:** Production cloud evaluations execute inside volatile RAM-only (`tmpfs`) ephemeral workspaces; local single-node demonstrations perform best-effort logical zero-overwrite (`0x00`) and deletion immediately upon completion (including on error).

---

## 2. Exact Mathematical Invariance & Candid Threat Model

### Exact Objective Proof (0.00 Reconstruction Error)
Under $s'_{\pi(i)} = \sigma_i s_i$ and $w'_{u'v'} = \sigma_u \sigma_v w_{uv}$, every coupling product satisfies $w'_{u'v'} s'_{u'} s'_{v'} = w_{uv} s_u s_v$:
- **Exact Ising Energy Invariance:** $E_{\text{blind}}(s') = -\sum w'_{u'v'} s'_{u'} s'_{v'} = E_{\text{orig}}(s)$.
- **Exact Max-Cut Recovery:** $\text{Cut}_{\text{orig}}(s) = \text{Cut}_{\text{blind}}(s') + \text{cut\_offset}$, where $\text{cut\_offset} = (\sum w_{\text{orig}} - \sum w_{\text{blind}}) / 2$ is an exact integer known only to the client via `secret_key.json`.
- Running `blind_graph.py unblind` independently recomputes $E_{\text{orig}}(s)$ and $\text{Cut}_{\text{orig}}(s)$ on your original graph and asserts **exact `0.00` parity** plus exact `Global-π = 0.00` verification (`all_islands_gpi == True`).

### Candid Blinding Scope (Exact Cryptographic Boundary)
- **Completely Erased Before Upload:** Vertex IDs, netlist names, physical spatial coordinates, edge ordering, local spin polarities, and non-frustrated edge signs.
- **Preserved by Necessity for Exact Physical Solving:** Unlabeled graph topology (up to graph isomorphism), dimensions `(N, |E|)`, degree sequence, unsigned edge weight magnitudes `|w|`, and frustrated cycle parities.
- **Upgrade Path for Classified / Topology-Sensitive / Regulated Workloads:** Do **not** submit ITAR, EAR, classified, PII, or PHI workloads through the standard software-blinded evaluation tier. Regulated deployments upgrade directly to **Hardware-Attested Confidential GPU (TEE)** execution or a **Post-Contract On-Premise Sealed Appliance**.

---

## 3. Verified Operating Envelope (Offline GPU Simulation Receipts)

- **Sub-Percolating Sparse & Toroidal Spin Glasses:** `4/4` wins vs. matched-ESR Goto et al. (2021) CUDA (`G70 +109.2`, `G77 +48.4`, `G67 +38.8`, `G72 +38.0`; `+0` residual 1-flip defects).
- **4× Blackwell Multi-GPU Scaling (`O(|E| + R·|V|)` Sparse VRAM):** `G81` (`20k`) = **`14,040 (+0)`** in `19.90 s` (`98.33%` 4-GPU efficiency, `13.55 ps/esr`); `G67` (`10k`) = **`6,944 (+0)`**; `1,000,000`-node torus = **`696,568 (+2)`** at **`12.83 ps/esr` (`77.92B esr/s`)**; **100% same-architecture cross-SKU bit-exact SHA-256 parity** across `RTX 5090` and `RTX PRO 4500 Blackwell` (1-ULP FMA variance applies across distinct GPU microarchitectures).
- **Phase 2 Percolation-Aware Hybrid Mode (Spanning / Weighted Graphs):** Preserves `4/4` bit-exact zero regression on `G81`/`G67`, lifts dense `G64` (`max_deg=589`) by `+34.67` over `4× homogeneous` (`-98.3%` single-flip defects), lifts `G60` by `+9.33` (`-100%` defects), and beats matched-ESR Goto CUDA on weighted `synth_powergrid_4k` (`w ∈ [-3..3]`) on `3/3` seeds (`+7.27` Pro 4500 / `+5.47` RTX 5090).

---

## 4. Quick-Start Client Commands

```bash
# 1. Verify package integrity locally
sha256sum -c SHA256SUMS.txt

# 2. Blind your graph locally (KEEP secret_key.json AIR-GAPPED!)
python3 blind_graph.py blind \
  --input my_graph.txt \
  --out-graph blinded_graph.txt \
  --out-key secret_key.json

# 3. Submit ONLY blinded_graph.txt + your single-use evaluation token.
#    Receive back: blind_spins.txt + receipt.json.

# 4. Unblind locally and verify exact 0.00 Ising & Max-Cut parity
python3 blind_graph.py unblind \
  --orig-graph my_graph.txt \
  --key secret_key.json \
  --blind-spins blind_spins.txt \
  --receipt receipt.json \
  --out-spins recovered_orig_spins.txt
```

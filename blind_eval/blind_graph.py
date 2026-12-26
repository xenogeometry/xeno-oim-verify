#!/usr/bin/env python3
"""
XENOGEOMETRY 5D — Track A3 Zero-Leakage Client Graph Blinding & Unblinding Tool (v1.0)
Pure Python 3 Standard Library | Zero External Dependencies | 100% Open & Auditable

STATUTORY NOTICE (35 U.S.C. § 112(a)):
  Companion client utility for Deterministic Offline GPU Coupled-Oscillator (OIM)
  Sparse Graph Simulation (NOT Quantum / NOT Physical Bench Data).
  Patent Pending — 3 U.S. Provisional Patent Applications filed Dec. 2026 (Jimmy Williams).

CRYPTOGRAPHIC BLINDING SCOPE (Exact Signed-Graph Switching Isomorphism):
  - Erased before upload: Vertex IDs, netlist names, physical coordinates, edge ordering,
    local spin polarities, and non-frustrated edge signs.
  - Preserved by necessity for exact physical solving: Unlabeled graph topology (up to
    isomorphism), (N, |E|), degree sequence, unsigned edge weight magnitudes |w|, and
    cycle frustration parities.
  - KEEP <secret_key.json> STRICTLY LOCAL / AIR-GAPPED. NEVER UPLOAD IT.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path

DISCLAIMER = (
    "Deterministic Offline GPU Coupled-Oscillator (OIM) Sparse Graph Simulation "
    "(NOT Quantum / NOT Physical Bench Data; 35 U.S.C. § 112(a)). "
    "Patent Pending (U.S. Provisional Patent Applications filed Dec. 2026 — Jimmy Williams)."
)

MAX_ABS_WEIGHT = 10_000
MAX_ABS_WEIGHT_SUM = 400_000_000
MAX_INPUT_BYTES = 64 * 1024 * 1024


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().upper()


def reject_unsafe_path(path: Path, must_exist: bool = False) -> Path:
    if ".." in path.parts:
        raise ValueError(f"Path traversal rejected: {path}")
    if path.is_symlink():
        raise ValueError(f"Symlink path rejected: {path}")
    if must_exist and not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")
    return path


def parse_gset_graph(path: Path) -> tuple[int, int, list[tuple[int, int, int]]]:
    reject_unsafe_path(path, must_exist=True)
    sz = path.stat().st_size
    if sz <= 0 or sz > MAX_INPUT_BYTES:
        raise ValueError(f"Graph file size {sz} B out of allowed bounds (1..{MAX_INPUT_BYTES} B)")

    lines = path.read_text(encoding="utf-8").splitlines()
    non_empty = [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]
    if not non_empty:
        raise ValueError("Graph file is empty")

    hdr = non_empty[0].split()
    if len(hdr) != 2:
        raise ValueError(f"Invalid header (expected 'N |E|'): {non_empty[0]!r}")
    n_nodes = int(hdr[0])
    n_edges = int(hdr[1])
    if n_nodes < 2 or n_edges < 1:
        raise ValueError(f"Invalid graph dimensions: N={n_nodes}, |E|={n_edges}")

    if len(non_empty) - 1 != n_edges:
        raise ValueError(f"Header |E|={n_edges} does not match edge count {len(non_empty) - 1}")

    edges: list[tuple[int, int, int]] = []
    seen: set[tuple[int, int]] = set()
    abs_sum = 0
    for idx, ln in enumerate(non_empty[1:], start=2):
        toks = ln.split()
        if len(toks) != 3:
            raise ValueError(f"Malformed edge line {idx}: expected 'u v w', got {ln!r}")
        u, v, w = int(toks[0]), int(toks[1]), int(toks[2])
        if u < 1 or u > n_nodes or v < 1 or v > n_nodes:
            raise ValueError(f"Vertex out of bounds on line {idx}: ({u}, {v}) for N={n_nodes}")
        if u == v:
            raise ValueError(f"Self-loop rejected on line {idx}: ({u}, {v})")
        if w == 0 or abs(w) > MAX_ABS_WEIGHT:
            raise ValueError(f"Edge weight out of allowed bounds (1..{MAX_ABS_WEIGHT}) on line {idx}: w={w}")
        pair = (u, v) if u < v else (v, u)
        if pair in seen:
            raise ValueError(f"Duplicate undirected edge rejected on line {idx}: {pair}")
        seen.add(pair)
        abs_sum += abs(w)
        if abs_sum > MAX_ABS_WEIGHT_SUM:
            raise ValueError(f"Total |w| sum exceeds {MAX_ABS_WEIGHT_SUM} safety bound")
        edges.append((pair[0], pair[1], w))

    return n_nodes, n_edges, edges


def parse_spins(path: Path, n_nodes: int) -> list[int]:
    reject_unsafe_path(path, must_exist=True)
    raw_lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(raw_lines) != n_nodes:
        raise ValueError(f"Spin vector length mismatch: got {len(raw_lines)}, expected N={n_nodes}")
    spins: list[int] = []
    for i, tok in enumerate(raw_lines, start=1):
        val = int(tok)
        if val not in (-1, 1):
            raise ValueError(f"Invalid spin value on line {i}: {tok!r} (expected +1 or -1)")
        spins.append(val)
    return spins


def eval_ising_and_cut(edges: list[tuple[int, int, int]], spins: list[int]) -> tuple[int, float]:
    """
    Exact Ising energy E(s) = -sum w_uv * s_u * s_v
    Exact Max-Cut Cut(s) = sum w_uv * (1 - s_u * s_v) / 2 = (sum_w + E(s)) / 2
    """
    energy = 0
    cut_2x = 0
    for u, v, w in edges:
        prod = spins[u - 1] * spins[v - 1]
        energy -= w * prod
        if prod < 0:
            cut_2x += 2 * w
    return energy, cut_2x / 2.0


def cmd_blind(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    out_graph = reject_unsafe_path(Path(args.out_graph))
    out_key = reject_unsafe_path(Path(args.out_key))

    n_nodes, n_edges, orig_edges = parse_gset_graph(in_path)
    orig_sha = sha256_file(in_path)

    rng = secrets.SystemRandom()
    # 1-indexed permutation pi: orig_u (1..N) -> blind_u (1..N), stored 0-indexed perm[u-1] = pi(u)
    perm = list(range(1, n_nodes + 1))
    rng.shuffle(perm)
    # Local Z2 gauge sigma_i in {-1, +1}
    gauge = [1 if rng.getrandbits(1) else -1 for _ in range(n_nodes)]

    sum_w_orig = sum(w for _, _, w in orig_edges)
    blind_edges: list[tuple[int, int, int]] = []
    sum_w_blind = 0
    for u, v, w in orig_edges:
        bu = perm[u - 1]
        bv = perm[v - 1]
        bw = gauge[u - 1] * gauge[v - 1] * w
        if bu > bv:
            bu, bv = bv, bu
        blind_edges.append((bu, bv, bw))
        sum_w_blind += bw

    # Canonical sort erases original edge ordering completely
    blind_edges.sort(key=lambda e: (e[0], e[1]))

    diff_w = sum_w_orig - sum_w_blind
    assert diff_w % 2 == 0, "Internal invariant violated: weight parity mismatch"
    cut_offset = diff_w / 2.0

    out_graph.parent.mkdir(parents=True, exist_ok=True)
    with out_graph.open("w", encoding="utf-8", newline="\n") as f:
        f.write(f"{n_nodes} {n_edges}\n")
        for bu, bv, bw in blind_edges:
            f.write(f"{bu} {bv} {bw}\n")
    blind_sha = sha256_file(out_graph)

    key_obj = {
        "schema_version": "xeno_blind_key_v1",
        "WARNING": "SECRET LOCAL BLINDING KEY — NEVER UPLOAD TO ANY SERVER OR THIRD PARTY",
        "n_nodes": n_nodes,
        "n_edges": n_edges,
        "sum_w_orig": sum_w_orig,
        "sum_w_blind": sum_w_blind,
        "cut_offset": cut_offset,
        "orig_graph_sha256": orig_sha,
        "blinded_graph_sha256": blind_sha,
        "perm": perm,
        "gauge": gauge,
    }
    out_key.parent.mkdir(parents=True, exist_ok=True)
    out_key.write_text(json.dumps(key_obj, indent=2) + "\n", encoding="utf-8")

    print("=" * 88)
    print("XENOGEOMETRY 5D // TRACK A3 CLIENT GRAPH BLINDING COMPLETE")
    print(f"NOTICE             : {DISCLAIMER}")
    print(f"ORIGINAL GRAPH     : N={n_nodes:,} | |E|={n_edges:,} | sum_w={sum_w_orig} | SHA256={orig_sha}")
    print(f"BLINDED GRAPH      : {out_graph} | sum_w={sum_w_blind} | SHA256={blind_sha}")
    print(f"EXACT CUT OFFSET   : {cut_offset:+.1f}  (Cut_orig = Cut_blind + cut_offset)")
    print(f"SECRET KEY (LOCAL) : {out_key}  [KEEP AIR-GAPPED — NEVER UPLOAD]")
    print("=" * 88)
    return 0


def cmd_unblind(args: argparse.Namespace) -> int:
    orig_path = Path(args.orig_graph)
    key_path = reject_unsafe_path(Path(args.key), must_exist=True)
    blind_spins_path = Path(args.blind_spins)
    receipt_path = reject_unsafe_path(Path(args.receipt), must_exist=True)
    out_spins_path = reject_unsafe_path(Path(args.out_spins))

    n_nodes, n_edges, orig_edges = parse_gset_graph(orig_path)
    orig_sha = sha256_file(orig_path)

    key = json.loads(key_path.read_text(encoding="utf-8"))
    if key.get("schema_version") != "xeno_blind_key_v1":
        raise ValueError("Unsupported secret key schema version")
    if key["n_nodes"] != n_nodes or key["n_edges"] != n_edges:
        raise ValueError("Key dimensions do not match original graph")
    if key["orig_graph_sha256"] != orig_sha:
        raise ValueError("Original graph SHA-256 mismatch against secret key")

    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt.get("blinded_graph_sha256") != key["blinded_graph_sha256"]:
        raise ValueError("Receipt blinded_graph_sha256 mismatch against secret key")

    blind_spins_sha = sha256_file(blind_spins_path)
    if receipt.get("spins_sha256") != blind_spins_sha:
        raise ValueError("Returned blind spins SHA-256 mismatch against server receipt")

    blind_spins = parse_spins(blind_spins_path, n_nodes)
    perm: list[int] = key["perm"]
    gauge: list[int] = key["gauge"]
    cut_offset: float = float(key["cut_offset"])
    sum_w_blind: int = int(key["sum_w_blind"])

    # Recover original spins: s_i = sigma_i * s'_{pi(i)}
    orig_spins = [gauge[i] * blind_spins[perm[i] - 1] for i in range(n_nodes)]
    # Canonicalize global Z2 orientation (s_1 = +1) without altering energy or Max-Cut
    if orig_spins[0] < 0:
        orig_spins = [-s for s in orig_spins]

    e_orig, cut_orig = eval_ising_and_cut(orig_edges, orig_spins)

    blind_raw_cut = float(receipt["blind_raw_cut"])
    expected_cut_orig = blind_raw_cut + cut_offset
    expected_e_blind = 2.0 * blind_raw_cut - float(sum_w_blind)

    cut_err = abs(cut_orig - expected_cut_orig)
    energy_err = abs(float(e_orig) - expected_e_blind)
    gpi_d = float(receipt["gpi_d"])
    all_gpi = bool(receipt["all_islands_gpi"])

    if cut_err != 0.0:
        raise AssertionError(f"EXACT MAX-CUT PARITY FAILED: cut_orig={cut_orig}, expected={expected_cut_orig}, err={cut_err}")
    if energy_err != 0.0:
        raise AssertionError(f"EXACT ISING ENERGY PARITY FAILED: E_orig={e_orig}, expected={expected_e_blind}, err={energy_err}")
    if gpi_d != 0.0 or not all_gpi:
        raise AssertionError(f"GLOBAL-PI INVARIANCE GATE FAILED: gpi_d={gpi_d}, all_islands_gpi={all_gpi}")

    out_spins_path.parent.mkdir(parents=True, exist_ok=True)
    with out_spins_path.open("w", encoding="utf-8", newline="\n") as f:
        for s in orig_spins:
            f.write("+1\n" if s > 0 else "-1\n")
    out_sha = sha256_file(out_spins_path)

    print("=" * 88)
    print("XENOGEOMETRY 5D // TRACK A3 CLIENT UNBLINDING & INDEPENDENT PROOF [PASS]")
    print(f"NOTICE                 : {DISCLAIMER}")
    print(f"TOKEN / BUYER          : {receipt.get('token_id')} | {receipt.get('buyer_id')}")
    print(f"BLINDED SERVER CUT     : {blind_raw_cut:.1f}")
    print(f"LOCAL SECRET OFFSET    : {cut_offset:+.1f}")
    print(f"RECOVERED ORIG MAX-CUT : {cut_orig:.1f}  (Parity Error = {cut_err:.2f})")
    print(f"RECOVERED ISING ENERGY : {e_orig}  (Parity Error = {energy_err:.2f})")
    print(f"SERVER GLOBAL-PI GATE  : GPiD={gpi_d:.2f} | AllIslandsGPi={all_gpi}")
    print(f"OUTPUT SPINS           : {out_spins_path} | SHA256={out_sha}")
    print("=" * 88)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="blind_graph.py",
        description="XenoGeometry 5D Zero-Leakage Client Graph Blinding & Unblinding Tool (Pure Python Stdlib)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("blind", help="Blind a 1-indexed signed integer graph locally using OS CSPRNG")
    p_b.add_argument("--input", required=True, help="Path to original 1-indexed graph file")
    p_b.add_argument("--out-graph", required=True, help="Output path for blinded graph (safe to submit)")
    p_b.add_argument("--out-key", required=True, help="Output path for local secret key JSON (NEVER UPLOAD)")

    p_u = sub.add_parser("unblind", help="Recover original spins and verify exact 0.00 Ising & Max-Cut parity")
    p_u.add_argument("--orig-graph", required=True, help="Path to original unblinded graph file")
    p_u.add_argument("--key", required=True, help="Path to local secret key JSON")
    p_u.add_argument("--blind-spins", required=True, help="Path to returned blinded spin vector")
    p_u.add_argument("--receipt", required=True, help="Path to server verification receipt JSON")
    p_u.add_argument("--out-spins", required=True, help="Output path for recovered original spin vector")

    args = parser.parse_args()
    try:
        if args.cmd == "blind":
            return cmd_blind(args)
        if args.cmd == "unblind":
            return cmd_unblind(args)
        return 2
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

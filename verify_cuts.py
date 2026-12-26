#!/usr/bin/env python3
"""Independent Black-Box Max-Cut & Ising Bitstring Verifier (Pure Python 3 Stdlib).

Usage:
    python verify_cuts.py <gset_graph.txt> <bitstring.spins.txt>
"""

import hashlib
import sys


def load_spins(path):
    spins = []
    declared_cut = None
    declared_sha = None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                if s.lower().startswith("# declared_cut:"):
                    declared_cut = float(s.split(":", 1)[1].strip())
                elif s.lower().startswith("# bitstring_sha256:"):
                    declared_sha = s.split(":", 1)[1].strip().lower()
                continue
            v = int(s)
            if v not in (-1, 1):
                raise ValueError(f"Invalid spin value: {v}")
            spins.append(v)
    return spins, declared_cut, declared_sha


def verify(graph_path, spins_path):
    spins, declared_cut, declared_sha = load_spins(spins_path)
    payload = ("\n".join("+1" if v > 0 else "-1" for v in spins) + "\n").encode("utf-8")
    computed_sha = hashlib.sha256(payload).hexdigest()

    n = m_decl = edges = 0
    cut = 0
    ising_energy = 0
    with open(graph_path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("%"):
                continue
            parts = s.split()
            if n == 0:
                n, m_decl = int(parts[0]), int(parts[1])
                if len(spins) != n:
                    raise SystemExit(f"FAIL: spin count {len(spins)} != graph N={n}")
                continue
            u, v, w = int(parts[0]) - 1, int(parts[1]) - 1, int(parts[2])
            su, sv = spins[u], spins[v]
            ising_energy -= w * su * sv
            if su != sv:
                cut += w
            edges += 1

    if edges != m_decl:
        raise SystemExit(f"FAIL: parsed {edges} edges != header {m_decl}")

    print(f"Graph            : {graph_path} (N={n}, |E|={edges})")
    print(f"Bitstring        : {spins_path}")
    print(f"Computed Max-Cut : {cut}")
    print(f"Ising Energy     : {ising_energy}")
    print(f"Bitstring SHA256 : {computed_sha}")

    if declared_sha is not None and computed_sha != declared_sha:
        raise SystemExit(f"FAIL: SHA-256 mismatch (declared={declared_sha})")
    if declared_cut is not None and abs(cut - declared_cut) > 1e-9:
        raise SystemExit(f"FAIL: cut mismatch (computed={cut}, declared={declared_cut})")
    print("VERDICT          : PASS (0 cut error)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python verify_cuts.py <gset_graph.txt> <bitstring.spins.txt>")
    verify(sys.argv[1], sys.argv[2])

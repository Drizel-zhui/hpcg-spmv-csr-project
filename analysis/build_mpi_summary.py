#!/usr/bin/env python3
"""Parse the six multi-node HPCG reports into a scaling summary CSV."""
from __future__ import annotations

import pathlib
import re

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "hpcg_mpi"
OUT = ROOT / "results" / "summary" / "mpi_scaling.csv"

CONFIGS = [
    ("hpcg64_1node_20threads.txt", "strong/weak baseline", "1node_x20", 1, False),
    ("hpcg64_1node_40threads.txt", "strong/weak baseline", "1node_x40", 1, False),
    ("hpcg64_strong_2node_2x20.txt", "strong", "2node_x20", 2, True),
    ("hpcg64_strong_2node_2x40.txt", "strong", "2node_x40", 2, True),
    ("hpcg64_2node_2x20threads.txt", "weak", "2node_x20", 2, True),
    ("hpcg64_2node_2x40threads.txt", "weak", "2node_x40", 2, True),
]

rows = []
for fn, scaling, topology, nodes, _ in CONFIGS:
    t = (RAW / fn).read_text(encoding='utf-8', errors='replace')
    def search(pat, cast=float, default=None):
        m = re.search(pat, t)
        return cast(m.group(1)) if m else default
    procs = search(r'Machine Summary::Distributed Processes=(\d+)', int)
    tpp = search(r'Machine Summary::Threads per processes=(\d+)', int)
    nx = search(r'Global Problem Dimensions::Global nx=(\d+)', int)
    ny = search(r'Global Problem Dimensions::Global ny=(\d+)', int)
    nz = search(r'Global Problem Dimensions::Global nz=(\d+)', int)
    valid = 'VALID' if 'Final Summary::HPCG result is VALID' in t else 'INVALID'
    rating = search(r'Final Summary::HPCG result is VALID with a GFLOP/s rating of=([0-9.eE+-]+)', float)
    total = search(r'Benchmark Time Summary::Total=([0-9.eE+-]+)', float)
    rawtot = search(r'GFLOP/s Summary::Raw Total=([0-9.eE+-]+)', float)
    rawspmv = search(r'GFLOP/s Summary::Raw SpMV=([0-9.eE+-]+)', float)
    # per-thread-count single-node baseline for the same scaling axis
    baseline = (OUT.parent / '').resolve()
    rows.append(dict(file=fn, scaling=scaling, topology=topology, processes=procs,
                     threads_per_process=tpp, nodes=nodes, total_threads=nodes * tpp,
                     global_nx=nx, global_ny=ny, global_nz=nz, valid=valid,
                     benchmark_total_s=total, raw_total_gflops=rawtot,
                     raw_spmv_gflops=rawspmv, hpcg_rating=rating))
df = pd.DataFrame(rows)
# strong & weak 2-node rows use the single-node config with the same threads/process as baseline.
base = df[df.nodes == 1].set_index('threads_per_process')['hpcg_rating']
df['single_node_baseline_rating'] = df['threads_per_process'].map(base)
df['speedup_vs_single_same_threads'] = df['hpcg_rating'] / df['single_node_baseline_rating']
df['parallel_efficiency_pct'] = df['speedup_vs_single_same_threads'] / df['nodes'] * 100
df = df.sort_values(['scaling', 'threads_per_process', 'nodes'])
df.to_csv(OUT, index=False)
print(df[['file', 'scaling', 'nodes', 'total_threads', 'global_nx', 'valid', 'raw_total_gflops',
          'hpcg_rating', 'speedup_vs_single_same_threads', 'parallel_efficiency_pct']].round(3).to_string(index=False))

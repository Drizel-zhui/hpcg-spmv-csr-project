#!/usr/bin/env python3
"""Combine single-T4 and two-T4 row-partitioned SpMV CSVs."""
from __future__ import annotations

import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw" / "multigpu"
OUT = ROOT / "results" / "summary" / "multigpu_scaling.csv"
datasets = ["hpcg_64cube_27pt", "syn_n250000_avg64", "syn_n250000_avg128", "web-Google"]

rows = []
for ds in datasets:
    single = pd.read_csv(RAW / "single" / f"{ds}.csv").iloc[0]
    p0 = pd.read_csv(RAW / "part0" / f"{ds}.csv").iloc[0]
    p1 = pd.read_csv(RAW / "part1" / f"{ds}.csv").iloc[0]
    multi_gflops = p0.gflops + p1.gflops
    multi_time = max(p0.median_s, p1.median_s)
    speedup = float(multi_gflops / single.gflops)
    rows.append({
        "dataset": ds, "kernel": single.kernel,
        "full_nrows": int(single.nrows), "full_nnz": int(single.nnz),
        "single_gpu_median_s": float(single.median_s), "single_gpu_gflops": float(single.gflops),
        "part0_nrows": int(p0.nrows), "part1_nrows": int(p1.nrows),
        "part0_nnz": int(p0.nnz), "part1_nnz": int(p1.nnz),
        "part0_median_s": float(p0.median_s), "part1_median_s": float(p1.median_s),
        "two_gpu_median_s": float(multi_time), "two_gpu_aggregate_gflops": float(multi_gflops),
        "speedup": speedup, "parallel_efficiency_pct": speedup / 2.0 * 100.0,
        "part_imbalance_pct": abs(float(p0.median_s) - float(p1.median_s)) / max(float(p0.median_s), float(p1.median_s)) * 100.0,
    })
df = pd.DataFrame(rows)
df.to_csv(OUT, index=False)
print(df.round(3).to_string(index=False))

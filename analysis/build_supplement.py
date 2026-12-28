#!/usr/bin/env python3
"""Aggregate the 2026-12-28 supplementary experiments.

- Fixed-total-nnz sweep (6 matrices, n varies, 2M nnz each)
- Lognormal row-length skew sweep (4 matrices, n=250k, 16M nnz each)
- Current-session own-GPU 3-round means and cuSPARSE comparison
- Nsight Compute DRAM counters vs compulsory byte model
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results" / "summary"
OUT.mkdir(parents=True, exist_ok=True)


def load(kind: str) -> pd.DataFrame:
    frames = []
    for r in (1, 2, 3):
        for f in sorted((RAW / f"{kind}_r{r}").glob("*.csv")):
            d = pd.read_csv(f)
            d["dataset"] = f.stem
            d["round"] = r
            frames.append(d)
    return pd.concat(frames, ignore_index=True)


def agg(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["dataset", "kernel"])
    out = g.agg(gflops=("gflops", "median"), gbps=("gbps_compulsory", "median"),
                cv=("gflops", lambda x: x.std(ddof=1) / x.mean() * 100)).reset_index()
    return out


cont_frames = []
for exp, cp, gp in [("same_nnz", "same_nnz_cpu", "same_nnz_gpu"), ("skew", "skew_cpu", "skew_gpu")]:
    c = agg(load(cp)); c["device"] = "cpu"; c["experiment"] = exp
    g = agg(load(gp)); g["device"] = "gpu"; g["experiment"] = exp
    cont_frames += [c, g]
cont_long = pd.concat(cont_frames, ignore_index=True)
cont_long.to_csv(OUT / "supp_controlled_long.csv", index=False)

# Metadata for the controlled matrices.
smeta = pd.DataFrame(__import__("json").loads((RAW / "manifests" / "manifest_same_nnz.json").read_text(encoding="utf-8")))
kmeta = pd.DataFrame(__import__("json").loads((RAW / "manifests" / "manifest_skew.json").read_text(encoding="utf-8")))
meta = pd.concat([
    smeta.assign(experiment="same_nnz", sigma_lognormal=np.nan, p99_nnz_per_row=np.nan),
    kmeta.assign(experiment="skew"),
], ignore_index=True)
meta = meta[["name", "experiment", "nrows", "nnz", "mean_nnz_per_row", "max_nnz_per_row",
             "sigma_lognormal", "p99_nnz_per_row"]].rename(columns={"name": "dataset"})

rows = []
for (exp, ds), q in cont_long.groupby(["experiment", "dataset"]):
    rd = meta[meta.dataset == ds].iloc[0]
    best = q.loc[q.groupby("device")["gflops"].idxmax()]
    b = best.set_index("device")["gflops"].to_dict()
    kb = best.set_index("device")["kernel"].to_dict()
    cpu_base = float(q[(q.device == "cpu") & (q.kernel == "csr_scalar")]["gflops"].iloc[0])
    gpu_base = float(q[(q.device == "gpu") & (q.kernel == "gpu_thread_per_row")]["gflops"].iloc[0])
    rows.append({
        "experiment": exp, "dataset": ds, "nrows": int(rd.nrows), "nnz": int(rd.nnz),
        "mean_nnz_per_row": float(rd.mean_nnz_per_row), "max_nnz_per_row": int(rd.max_nnz_per_row),
        "sigma_lognormal": rd.sigma_lognormal, "p99_nnz_per_row": rd.p99_nnz_per_row,
        "cpu_best_gflops": b["cpu"], "cpu_best_kernel": kb["cpu"],
        "gpu_best_gflops": b["gpu"], "gpu_best_kernel": kb["gpu"],
        "cpu_baseline_gflops": cpu_base, "gpu_baseline_gflops": gpu_base,
        "cpu_speedup": b["cpu"] / cpu_base, "gpu_speedup": b["gpu"] / gpu_base,
    })
best = pd.DataFrame(rows)
best.to_csv(OUT / "supp_controlled_best.csv", index=False)

# Current-session own GPU and cuSPARSE external baseline.
own = agg(load("gpu_20261228"))
cus = agg(load("cusparse"))
own.to_csv(OUT / "gpu_20261228_summary.csv", index=False)
cus.to_csv(OUT / "cusparse_summary.csv", index=False)
rows = []
for ds in sorted(own.dataset.unique()):
    q = own[own.dataset == ds]; r = q.loc[q.gflops.idxmax()]
    c = cus[(cus.dataset == ds) & (cus.kernel == "cusparse_spmv_default")].iloc[0]
    rows.append({"dataset": ds, "own_best_kernel": r.kernel, "own_gflops": r.gflops,
                 "cusparse_gflops": c.gflops, "own_over_cusparse": r.gflops / c.gflops,
                 "own_cv": r.cv, "cusparse_cv": c.cv})
cmp = pd.DataFrame(rows)
cmp.to_csv(OUT / "gpu_vs_cusparse.csv", index=False)

# Current-session own CPU best and Intel oneMKL external baseline.
owncpu = agg(load("cpu_20261228"))
mkl = agg(load("mkl"))
owncpu.to_csv(OUT / "cpu_20261228_summary.csv", index=False)
mkl.to_csv(OUT / "mkl_summary.csv", index=False)
rows = []
for ds in sorted(owncpu.dataset.unique()):
    q = owncpu[owncpu.dataset == ds]; r = q.loc[q.gflops.idxmax()]
    m = mkl[(mkl.dataset == ds) & (mkl.kernel == "mkl_sparse_d_mv")].iloc[0]
    rows.append({"dataset": ds, "own_best_kernel": r.kernel, "own_gflops": r.gflops,
                 "mkl_gflops": m.gflops, "own_over_mkl": r.gflops / m.gflops,
                 "own_cv": r.cv, "mkl_cv": m.cv})
cpucmp = pd.DataFrame(rows)
cpucmp.to_csv(OUT / "cpu_vs_mkl.csv", index=False)

# Nsight Compute DRAM counter audit.
ncu = pd.read_csv(RAW / "ncu_metrics_wide.csv")
dm = pd.read_csv(OUT / "dataset_manifest.csv")[["dataset", "nnz", "nrows", "family", "mean_nnz_per_row"]]
n = ncu.merge(dm, on="dataset", how="left", suffixes=("", "_meta"))
n["flops"] = 2.0 * n["nnz_meta"] if "nnz_meta" in n else 2.0 * n["nnz"]
# ncu_metrics_wide lacks nnz; merge gives nnz and family from dm (no collision with wide).
n["dram_bytes"] = n["dram__bytes_read.sum"] + n["dram__bytes_write.sum"]
n["compulsory_bytes"] = 12.0 * n["nnz"] + 8.0 * (n["nrows"] + 1) + 8.0 * n["nrows"]
n["ai_actual"] = n["flops"] / n["dram_bytes"]
n["duration_s"] = n["gpu__time_duration.sum"] * 1e-9
n["ncu_gflops"] = n["flops"] / n["duration_s"] / 1e9
n["ncu_gbps"] = n["dram_bytes"] / n["duration_s"] / 1e9
n["bytes_ratio"] = n["dram_bytes"] / n["compulsory_bytes"]
n.to_csv(OUT / "ncu_roofline.csv", index=False)

print("controlled best")
print(best.round(2).to_string(index=False))
print("\nGPU vs cuSPARSE")
print(cmp.sort_values("own_over_cusparse").round(2).to_string(index=False))
print("geomean own/cusparse", np.exp(np.log(cmp.own_over_cusparse).mean()).round(2))
print("\nCPU vs oneMKL")
print(cpucmp.sort_values("own_over_mkl").round(2).to_string(index=False))
print("geomean own/MKL", np.exp(np.log(cpucmp.own_over_mkl).mean()).round(3),
      "own wins", int((cpucmp.own_over_mkl > 1).sum()), "of", len(cpucmp))
print("\nNCU dram")
cols = ["dataset", "dram_bytes", "compulsory_bytes", "bytes_ratio", "ai_actual", "ncu_gflops", "ncu_gbps",
        "gpu__dram_throughput.avg.pct_of_peak_sustained_elapsed"]
print(n[cols].sort_values("bytes_ratio", ascending=False).round(2).to_string(index=False))

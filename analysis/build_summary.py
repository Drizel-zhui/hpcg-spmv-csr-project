#!/usr/bin/env python3
"""Aggregate the three cloud benchmark rounds into report-ready CSV tables.

Inputs are the raw spmv_bench CSVs copied verbatim from the rented server
(``results/raw/cpu_r{1,2,3}/`` and ``results/raw/gpu_r{1,2,3}/``).
For each dataset x kernel we take the median of the three per-round medians
and report the spread across rounds. All derived files go to results/summary.
"""
from __future__ import annotations

import json
import pathlib
import re

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
OUT = ROOT / "results" / "summary"
OUT.mkdir(parents=True, exist_ok=True)


def load_rounds(kind: str) -> pd.DataFrame:
    frames = []
    for r in (1, 2, 3):
        for f in sorted((RAW / f"{kind}_r{r}").glob("*.csv")):
            d = pd.read_csv(f)
            d["dataset"] = f.stem
            d["round"] = r
            frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    return df


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["dataset", "kernel"])
    s = pd.DataFrame({
        "gflops_med3": g["gflops"].median(),
        "gflops_min": g["gflops"].min(),
        "gflops_max": g["gflops"].max(),
        "gbps_med3": g["gbps_compulsory"].median(),
        "round_cv_pct": g["gflops"].std(ddof=1) / g["gflops"].mean() * 100,
    }).reset_index()
    s["round_spread_pct"] = (s["gflops_max"] - s["gflops_min"]) / s["gflops_med3"] * 100
    return s.sort_values(["dataset", "gflops_med3"], ascending=[True, False])


cpu = summarize(load_rounds("cpu"))
gpu = summarize(load_rounds("gpu"))
cpu.to_csv(OUT / "cpu_summary.csv", index=False)
gpu.to_csv(OUT / "gpu_summary.csv", index=False)


def load_manifests() -> pd.DataFrame:
    rows = []
    for f, family in [
        (RAW / "manifests" / "manifest_synthetic.json", "synthetic"),
        (RAW / "manifests" / "manifest_real.json", "SuiteSparse"),
        (RAW / "manifests" / "manifest_hpcg.json", "HPCG"),
    ]:
        for r in json.loads(f.read_text(encoding="utf-8")):
            r["family"] = family
            rows.append(r)
    return pd.DataFrame(rows)

meta = load_manifests()
meta["dataset"] = meta["name"]
meta["bytes_compulsory"] = (12.0 * meta["nnz"] + 8.0 * (meta["nrows"] + 1) + 8.0 * meta["nrows"])
meta["arithmetic_intensity"] = 2.0 * meta["nnz"] / meta["bytes_compulsory"]
meta["sparsity_pct"] = 100.0 * meta["nnz"] / (meta["nrows"].astype(float) * meta["ncols"])
meta.to_csv(OUT / "dataset_manifest.csv", index=False)

cpu_best = cpu.loc[cpu.groupby("dataset")["gflops_med3"].idxmax()].set_index("dataset")
gpu_best = gpu.loc[gpu.groupby("dataset")["gflops_med3"].idxmax()].set_index("dataset")
cpu_scalar = cpu[cpu.kernel == "csr_scalar"].set_index("dataset")
gpu_base = gpu[gpu.kernel == "gpu_thread_per_row"].set_index("dataset")
head = pd.DataFrame(index=meta.sort_values("family").dataset)

head["family"] = meta.set_index("dataset")["family"]
head["nrows"] = meta.set_index("dataset")["nrows"]
head["ncols"] = meta.set_index("dataset")["ncols"]
head["nnz"] = meta.set_index("dataset")["nnz"]
head["avg_nnz_per_row"] = meta.set_index("dataset")["mean_nnz_per_row"]
head["max_nnz_per_row"] = meta.set_index("dataset")["max_nnz_per_row"]
head["cpu_baseline_gflops"] = cpu_scalar["gflops_med3"]
head["cpu_best_kernel"] = cpu_best["kernel"]
head["cpu_best_gflops"] = cpu_best["gflops_med3"]
head["cpu_speedup_over_scalar"] = head["cpu_best_gflops"] / head["cpu_baseline_gflops"]
head["gpu_baseline_gflops"] = gpu_base["gflops_med3"]
head["gpu_best_kernel"] = gpu_best["kernel"]
head["gpu_best_gflops"] = gpu_best["gflops_med3"]
head["gpu_speedup_over_threadrow"] = head["gpu_best_gflops"] / head["gpu_baseline_gflops"]
head["gpu_over_cpu_best"] = head["gpu_best_gflops"] / head["cpu_best_gflops"]
head["cpu_best_gbps"] = cpu_best["gbps_med3"]
head["gpu_best_gbps"] = gpu_best["gbps_med3"]
head.reset_index().to_csv(OUT / "headline.csv", index=False)

# Show CPU kernel-by-kernel medians (nice wide table for the report).
for kind, tbl in [("cpu", cpu), ("gpu", gpu)]:
    w = tbl.pivot(index="dataset", columns="kernel", values="gflops_med3")
    w.to_csv(OUT / f"{kind}_gflops_wide.csv")

roof = meta[["name", "family", "nrows", "nnz", "mean_nnz_per_row",
             "arithmetic_intensity", "bytes_compulsory"]].copy()
roof = roof.rename(columns={"name": "dataset"})
roof = roof.merge(
    head.reset_index()[["dataset", "cpu_best_gflops", "gpu_best_gflops", "cpu_best_gbps", "gpu_best_gbps"]],
    on="dataset", how="left",
)
roof.to_csv(OUT / "roofline.csv", index=False)

# Thread scaling (median over the already median runs read from csv).
thread_frames = []
for sub, dsname in [("threads_avg64", "syn_n250000_avg64"), ("threads_hpcg", "hpcg_64cube_27pt")]:
    for f in sorted((RAW / sub).glob("t*.csv"), key=lambda p: int(p.stem[1:])):
        d = pd.read_csv(f)
        d["threads"] = int(f.stem[1:])
        d["dataset"] = dsname
        thread_frames.append(d[["dataset", "threads", "kernel", "gflops", "gbps_compulsory", "median_s"]])
threads = pd.concat(thread_frames, ignore_index=True)
threads.to_csv(OUT / "thread_scaling.csv", index=False)

# STREAM results
stream = {}
for line in (RAW / "env" / "stream.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("cpu_triad") or line.startswith("gpu_triad"):
        key = line.split()[0]
        vals = dict(re.findall(r"(\w+)=([0-9.eE+-]+)", line))
        stream[key] = {k: float(v) for k, v in vals.items() if k not in ("check",)}
pd.DataFrame(stream).T.to_csv(OUT / "stream_summary.csv")
(OUT / "stream_summary.json").write_text(json.dumps(stream, indent=2), encoding="utf-8")

# HPCG report metrics
def parse_hpcg(path: pathlib.Path) -> dict:
    t = path.read_text(encoding="utf-8", errors="replace")
    out = {"file": path.name}
    for key in ["DDOT", "WAXPBY", "SpMV", "MG", "Total"]:
        m = re.search(r"Benchmark Time Summary::" + key + r"=([0-9.eE+-]+)", t)
        if m: out["time_" + key] = float(m.group(1))
    for key in ["Raw SpMV", "Raw Total"]:
        m = re.search(r"GFLOP/s Summary::" + key + r"=([0-9.eE+-]+)", t)
        if m: out["gflops_" + key.replace(" ", "_")] = float(m.group(1))
    m = re.search(r"Final Summary::HPCG result is ([A-Z]+) with a GFLOP/s rating of=([0-9.eE+-]+)", t)
    if m: out["valid"] = m.group(1); out["rating"] = float(m.group(2))
    m = re.search(r"Final Summary::HPCG result is=([A-Z]+)", t)
    if m: out["valid"] = m.group(1)
    m = re.search(r"User Optimization Overheads::Optimization phase time \(sec\)=([0-9.eE+-]+)", t)
    if m: out["opt_time_sec"] = float(m.group(1))
    return out

hpcg = pd.DataFrame([parse_hpcg(f) for f in sorted((RAW / "hpcg_reports").glob("hpcg64_*.txt"))])
hpcg.to_csv(OUT / "hpcg_summary.csv", index=False)

# Print concise console summary used while writing the report.
print("datasets", len(meta), "cpu rows", len(cpu), "gpu rows", len(gpu))
print("\nHEADLINE")
print(head[["cpu_baseline_gflops", "cpu_best_gflops", "cpu_speedup_over_scalar",
           "gpu_baseline_gflops", "gpu_best_gflops", "gpu_speedup_over_threadrow",
           "gpu_over_cpu_best"]].round(2).to_string())
print("\ngeomean CPU speedup", np.exp(np.log(head.cpu_speedup_over_scalar).mean()).round(2))
print("geomean GPU speedup", np.exp(np.log(head.gpu_speedup_over_threadrow).mean()).round(2))
print("max median round CV%", cpu.round_cv_pct.max().round(2), gpu.round_cv_pct.max().round(2))
print("\nHPCG summary")
print(hpcg.to_string(index=False))
print("\nSTREAM")
print(pd.DataFrame(stream).T.to_string())

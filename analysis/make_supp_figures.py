#!/usr/bin/env python3
"""Figures for the 2026-12-28 supplementary experiments (English labels)."""
from __future__ import annotations

import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SUM = ROOT / "results" / "summary"
FIG = ROOT / "results" / "figures"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 160})
C_CPU = "#2B6CB0"; C_GPU = "#DD6B20"; C_BASE = "#718096"; C_GRID = "#CBD5E0"

best = pd.read_csv(SUM / "supp_controlled_best.csv")
long = pd.read_csv(SUM / "supp_controlled_long.csv")

# 1 — controlled experiments
s = best[best.experiment == "same_nnz"].sort_values("mean_nnz_per_row")
k = best[best.experiment == "skew"].sort_values("sigma_lognormal")
sub4 = long[(long.experiment == "skew") & (long.device == "gpu") & (long.kernel == "gpu_subwarp4")].sort_values("dataset")
skew_names = [f"skew_lognormal_sig{x}" for x in ["0", "0p5", "1p0", "1p5"]]
sub4 = sub4.set_index("dataset").loc[skew_names]
fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.25))
ax = axes[0]
ax.plot(s.mean_nnz_per_row, s.cpu_baseline_gflops, "o--", color=C_BASE, label="CPU scalar 1 thread")
ax.plot(s.mean_nnz_per_row, s.cpu_best_gflops, "o-", color=C_CPU, label="CPU best (40 threads)")
ax.plot(s.mean_nnz_per_row, s.gpu_baseline_gflops, "s--", color="#B7791F", label="GPU thread-per-row")
ax.plot(s.mean_nnz_per_row, s.gpu_best_gflops, "s-", color=C_GPU, label="GPU best sub-warp/warp")
ax.set_xscale("log", base=2); ax.set_xticks(s.mean_nnz_per_row)
ax.set_xticklabels([f"{int(a)}\n(n={int(n):,})" for a, n in zip(s.mean_nnz_per_row, s.nrows)], fontsize=8.4)
ax.set_xlabel("mean nnz/row (total nnz fixed at 2,000,000)")
ax.set_ylabel("GFLOP/s (2 flop/non-zero)")
ax.set_title("Fixed total nnz: longer rows / fewer rows → much faster", loc="left", fontsize=10.5, fontweight="bold")
ax.grid(color=C_GRID, alpha=0.7, linewidth=0.6); ax.legend(frameon=False, fontsize=8)
ax = axes[1]
ax.plot(k.sigma_lognormal, k.cpu_best_gflops, "o-", color=C_CPU, label="CPU best")
ax.plot(k.sigma_lognormal, k.gpu_best_gflops, "s-", color=C_GPU, label="GPU best")
ax.plot(k.sigma_lognormal, sub4.gflops.values, "^--", color="#A0522D", label="GPU subwarp G=4")
ax.set_xticks(k.sigma_lognormal); ax.set_xticklabels(["0\nmax64", "0.5\nmax469", "1.0\nmax3,394", "1.5\nmax10,266"], fontsize=8.4)
ax.set_xlabel("lognormal sigma of row lengths (n=250k, nnz=16M, mean=64)")
ax.set_ylabel("GFLOP/s")
ax.set_title("Heavy-tail row-length skew: best stays robust", loc="left", fontsize=10.5, fontweight="bold")
ax.grid(color=C_GRID, alpha=0.7, linewidth=0.6); ax.legend(frameon=False, fontsize=8)
plt.tight_layout()
fig.savefig(FIG / "fig_controlled.png", bbox_inches="tight"); plt.close(fig)

# 2 — NCU actual DRAM bytes + actual-AI roofline
n = pd.read_csv(SUM / "ncu_roofline.csv")
n["short"] = n.dataset.replace({"hpcg_64cube_27pt": "HPCG 64³", "syn_n250000_avg4": "syn avg4",
                                "syn_n250000_avg8": "syn avg8", "syn_n250000_avg16": "syn avg16",
                                "syn_n250000_avg32": "syn avg32", "syn_n250000_avg64": "syn avg64",
                                "syn_n250000_avg128": "syn avg128"})
fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.1))
ax = axes[0]
d = n.sort_values("bytes_ratio")
bars = ax.barh(d.short, d.bytes_ratio, color="#805AD5")
ax.axvline(1.0, color="#4A5568", linewidth=1, linestyle="--")
ax.set_xlabel("measured DRAM bytes / compulsory bytes (Nsight Compute)")
ax.set_title("Actual DRAM traffic is 1.4–5× the compulsory model", loc="left", fontsize=10.5, fontweight="bold")
for bar, v in zip(bars, d.bytes_ratio):
    ax.text(v + 0.06, bar.get_y() + bar.get_height()/2, f"{v:.2f}×", va="center", fontsize=7.4)
ax.set_xlim(0, 6.0)
ax.grid(axis="x", color=C_GRID, alpha=0.7, linewidth=0.6); ax.set_axisbelow(True)
ax = axes[1]
xx = np.linspace(0.02, 0.12, 100)
ax.plot(xx, 320 * xx, "-", color=C_GPU, label="T4 peak 320 GB/s × actual AI")
ax.plot(xx, 225.21 * xx, "--", color="#A0522D", label="STREAM Triad 225.2 GB/s × actual AI")
ax.scatter(n.ai_actual, n.ncu_gflops, s=42, color=C_CPU, zorder=3, label="NCU-profiled best kernels")
for _, r in n.iterrows():
    if r.dataset in ("hpcg_64cube_27pt", "web-Google", "syn_n250000_avg64", "email-Eu-core", "syn_n250000_avg4"):
        ax.annotate(r.short, (r.ai_actual, r.ncu_gflops), textcoords="offset points",
                    xytext=(5, 5 if r.dataset != "syn_n250000_avg64" else -14), fontsize=7.8, color=C_CPU)
ax.set_xlim(0.02, 0.12); ax.set_ylim(0, 40)
ax.set_xlabel("actual arithmetic intensity = 2·nnz / measured DRAM bytes")
ax.set_ylabel("GFLOP/s (NCU measured duration)")
ax.set_title("Roofline recomputed with measured DRAM bytes", loc="left", fontsize=10.5, fontweight="bold")
ax.grid(color=C_GRID, alpha=0.7, linewidth=0.6); ax.legend(frameon=False, fontsize=7.6, loc="upper left")
plt.tight_layout()
fig.savefig(FIG / "fig_ncu.png", bbox_inches="tight"); plt.close(fig)

# 3 — cuSPARSE external baseline
cmp = pd.read_csv(SUM / "gpu_vs_cusparse.csv").sort_values("own_over_cusparse")
fig, ax = plt.subplots(figsize=(8.6, 5.0))
bars = ax.barh(cmp.dataset, cmp.own_over_cusparse, color="#0F766E")
ax.axvline(1.0, color="#4A5568", linewidth=1, linestyle="--")
for bar, v in zip(bars, cmp.own_over_cusparse):
    ax.text(v + 0.025, bar.get_y() + bar.get_height()/2, f"{v:.2f}×", va="center", fontsize=8)
ax.set_xlim(0, 2.9)
ax.set_xlabel("own best GPU kernel / cuSPARSE default SpMV (GFLOP/s; same session and CSR)")
ax.set_title("T4: our best sub-warp kernel beats cuSPARSE default on 14/14 matrices (geomean 1.42×)", loc="left", fontsize=10.5, fontweight="bold")
ax.grid(axis="x", color=C_GRID, alpha=0.7, linewidth=0.6); ax.set_axisbelow(True)
plt.tight_layout()
fig.savefig(FIG / "fig_cusparse.png", bbox_inches="tight"); plt.close(fig)

# 4 — oneMKL CPU external baseline
mkl = pd.read_csv(SUM / "cpu_vs_mkl.csv").sort_values("own_over_mkl")
fig, ax = plt.subplots(figsize=(8.8, 5.0))
colors = ["#C53030" if v < 1 else "#2B6CB0" for v in mkl.own_over_mkl]
bars = ax.barh(mkl.dataset, mkl.own_over_mkl, color=colors)
ax.axvline(1.0, color="#4A5568", linewidth=1, linestyle="--")
for bar, v in zip(bars, mkl.own_over_mkl):
    ax.text(v + 0.025, bar.get_y() + bar.get_height()/2, f"{v:.2f}×", va="center", fontsize=8)
ax.set_xlim(0, 2.35)
ax.set_xlabel("own best CPU kernel / Intel oneMKL 2026.3 default mkl_sparse_d_mv (GFLOP/s)")
ax.set_title("CPU vs oneMKL: own wins 12/14, but HPCG 64³ is 0.54× (19.66 vs 36.23 GFLOP/s)", loc="left", fontsize=10.5, fontweight="bold")
ax.grid(axis="x", color=C_GRID, alpha=0.7, linewidth=0.6); ax.set_axisbelow(True)
plt.tight_layout()
fig.savefig(FIG / "fig_mkl.png", bbox_inches="tight"); plt.close(fig)

# 5 — two-node HPCG MPI scaling (strong and weak)
mpi = pd.read_csv(SUM / "mpi_scaling.csv")
fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.1), sharey=True)
for ax, scaling, title in [
    (axes[0], "strong", "Strong scaling: same global 64³"),
    (axes[1], "weak", "Weak scaling: same local work per node"),
]:
    x = np.arange(2); w = 0.33
    one = []; two = []; labels = []
    for j, tpp in enumerate((20, 40)):
        b = mpi[(mpi.nodes == 1) & (mpi.threads_per_process == tpp)].iloc[0]
        c = mpi[(mpi.scaling == scaling) & (mpi.nodes == 2) & (mpi.threads_per_process == tpp)].iloc[0]
        one.append(b.hpcg_rating); two.append(c.hpcg_rating); labels.append(f"{tpp} threads/node")
        eff = c.parallel_efficiency_pct; sp = c.speedup_vs_single_same_threads
        ax.text(j, max(one[-1], two[-1]) + 0.10, f"{sp:.2f}×\n{eff:.1f}%", ha="center", va="bottom", fontsize=8.3, color="#2D3748")
    ax.bar(x - w/2, one, w, label="1 node", color="#A0AEC0")
    ax.bar(x + w/2, two, w, label="2 nodes", color="#2B6CB0")
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 3.8); ax.set_ylabel("HPCG rating (GFLOP/s)")
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold")
    ax.grid(axis="y", color=C_GRID, alpha=0.7, linewidth=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
plt.suptitle("Two-node OpenMPI 4.1.2 + OpenMP HPCG scaling (strong: global 64³; weak: global 128×64×64)", fontsize=10.5, fontweight="bold", y=1.02)
plt.tight_layout()
fig.savefig(FIG / "fig_mpi_scaling.png", bbox_inches="tight"); plt.close(fig)

# 6 — two-T4 row-partitioned SpMV (each node one GPU; replicated x)
mg = pd.read_csv(SUM / "multigpu_scaling.csv")
fig, ax = plt.subplots(figsize=(9.8, 4.1))
x = np.arange(len(mg)); w = 0.36
ax.bar(x - w / 2, mg.single_gpu_gflops, w, label="1 × T4 (full matrix)", color="#A0AEC0")
ax.bar(x + w / 2, mg.two_gpu_aggregate_gflops, w, label="2 × T4 (row-partitioned, aggregate)", color="#2B6CB0")
for j, r in enumerate(mg.itertuples()):
    ax.text(j + w / 2, r.two_gpu_aggregate_gflops + 1.0,
            f"{r.speedup:.2f}×\n{r.parallel_efficiency_pct:.1f}%", ha="center", va="bottom", fontsize=8.3, color="#2D3748")
ax.set_xticks(x); ax.set_xticklabels([d.replace("syn_n250000_", "syn ") for d in mg.dataset], fontsize=8.8)
ax.set_ylabel("GFLOP/s"); ax.set_ylim(0, 83)
ax.set_title("Two-node data-parallel SpMV on 2×Tesla T4 (equal-nnz row partition, replicated x)", loc="left", fontsize=10.5, fontweight="bold")
ax.grid(axis="y", color=C_GRID, alpha=0.7, linewidth=0.6); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8)
plt.tight_layout()
fig.savefig(FIG / "fig_multigpu.png", bbox_inches="tight"); plt.close(fig)
print("supplementary figures written")

#!/usr/bin/env python3
"""Generate report figures from the aggregated CSV tables (English labels)."""
from __future__ import annotations

import pathlib
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = pathlib.Path(__file__).resolve().parents[1]
SUM = ROOT / "results" / "summary"
FIG = ROOT / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 160,
})

C_CPU = "#2B6CB0"
C_GPU = "#DD6B20"
C_BASE = "#718096"
C_GRID = "#CBD5E0"


def system_diagram() -> None:
    fig, ax = plt.subplots(figsize=(11.5, 6.3))
    ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis("off")

    def box(x, y, w, h, title, body, face, edge, title_color=None):
        b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.0",
                           linewidth=1.3, edgecolor=edge, facecolor=face)
        ax.add_patch(b)
        ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="top",
                fontsize=10.5, fontweight="bold", color=title_color or edge)
        ax.text(x + w / 2, y + h / 2 - 2.2, body, ha="center", va="center",
                fontsize=8.5, color="#2D3748", linespacing=1.45)

    def arrow(x1, y1, x2, y2, color="#4A5568"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                     mutation_scale=12, linewidth=1.2, color=color,
                                     shrinkA=0, shrinkB=0))

    box(8, 48, 84, 12, "Input workloads (14 CSR matrices)",
        "7 SuiteSparse matrices (CC-BY-4.0)   |   HPCG 64^3 27-point matrix: 262,144 rows, 6,859,000 nnz\n"
        "6 synthetic matrices: n=250,000, mean nnz/row = 4 ... 128 (seed 20261227)",
        "#EBF8FF", "#2B6CB0")
    arrow(50, 48, 50, 42)

    box(8, 25, 84, 17, "Common binary CSR ingestion (little-endian: row_ptr int64, col_idx int32, values float64)",
        "deterministic Python generators / download + mmread -> CSR -> binary + SHA-256\nshared x[i] = sin(0.001 i) + 1.25; all kernels compared with scalar reference (relative L2 error recorded)",
        "#F7FAFC", "#4A5568")
    arrow(31, 25, 31, 17)
    arrow(69, 25, 69, 17)

    box(4, 3, 45, 14, "CPU path: Intel Xeon Platinum 8163, 40 vCPU",
        "scalar 1 thread -> OpenMP static/dynamic (40 threads)\n-> AVX-512 row gather (single / OpenMP)\n-> SELL-C sorted row chunks (C=8/16/32)",
        "#EBF4FF", "#2B6CB0")
    box(51, 3, 45, 14, "GPU path: NVIDIA Tesla T4, 15 GiB, sm_75",
        "thread-per-row -> warp-per-row (32 lanes)\n-> sub-warp per row: G=4 / 8 / 16\n(only one row per group, 256 threads / block, __ldg, shfl reduction)",
        "#FFF7ED", "#DD6B20")
    arrow(50, 3, 50, -6)
    ax.text(50, -9.5, "Correctness gate: rel-L2 vs CPU scalar <= 1e-12 (all observed <= 1e-15)   |   3 warm-up + 10 timed launches x 3 independent rounds\n"
                      "-> median per round -> median of 3 rounds + round CV   |   Roofline: 2*nnz flops / (12*nnz + 16*n + 6) bytes + STREAM Triad roofs",
            ha="center", va="top", fontsize=8.6, color="#2D3748")
    ax.set_ylim(-18, 62)
    plt.tight_layout()
    fig.savefig(FIG / "fig_system.png", bbox_inches="tight")
    plt.close(fig)


def cmd_ladders() -> None:
    h = pd.read_csv(SUM / "headline.csv").set_index("dataset")
    c = pd.read_csv(SUM / "cpu_gflops_wide.csv").set_index("dataset")
    g = pd.read_csv(SUM / "gpu_gflops_wide.csv").set_index("dataset")
    ds = ["hpcg_64cube_27pt", "syn_n250000_avg64", "web-Google", "bcsstk18"]
    labels = ["HPCG 64^3", "syn avg64", "web-Google", "bcsstk18"]

    cpu_kernels = ["csr_scalar", "csr_scalar_omp_static", "csr_scalar_omp_dynamic",
                   "csr_avx512_omp_static", "csr_avx512_omp_dynamic", "sell_c16_omp"]
    cpu_names = ["scalar", "OMP scalar static", "OMP scalar dynamic",
                 "AVX-512 OMP static", "AVX-512 OMP dynamic", "SELL-C16 OMP"]
    gpu_kernels = ["gpu_thread_per_row", "gpu_warp32_per_row", "gpu_subwarp16",
                   "gpu_subwarp8", "gpu_subwarp4"]
    gpu_names = ["thread per row", "warp 32 per row", "sub-warp G=16", "sub-warp G=8", "sub-warp G=4"]

    fig, axes = plt.subplots(2, 1, figsize=(10.8, 8.2))
    for ax, kernels, names, tbl, base, title, color in [
        (axes[0], cpu_kernels, cpu_names, c, "csr_scalar", "CPU: speed-up over scalar CSR baseline (40 threads)", C_CPU),
        (axes[1], gpu_kernels, gpu_names, g, "gpu_thread_per_row", "GPU: speed-up over thread-per-row baseline (T4 locked 1590 MHz)", C_GPU),
    ]:
        x = np.arange(len(ds)); w = 0.82 / len(kernels)
        cmap = plt.get_cmap("Blues" if ax is axes[0] else "Oranges")
        for j, (k, n) in enumerate(zip(kernels, names)):
            vals = [tbl.loc[d, k] / tbl.loc[d, base] for d in ds]
            bar_color = "#A0AEC0" if j == 0 else cmap(0.32 + 0.52 * j / (len(kernels) - 1))
            ax.bar(x + (j - (len(kernels) - 1) / 2) * w, vals, w, label=n,
                   color=bar_color)
        ax.axhline(1.0, color="#4A5568", linewidth=0.9, linestyle="--")
        ax.set_xticks(x, labels, rotation=0)
        ax.set_ylabel("speed-up vs baseline (x)")
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
        ax.legend(fontsize=7.6, ncol=3, frameon=False, loc="upper right")
        ax.grid(axis="y", color=C_GRID, linewidth=0.6, alpha=0.8)
        ax.set_axisbelow(True)
        # add best value labels
        for i, d in enumerate(ds):
            best = max(tbl.loc[d, k] for k in kernels) / tbl.loc[d, base]
            ax.text(i, best + max(vals) * 0.02, f"{best:.1f}x", ha="center", va="bottom",
                    fontsize=8.5, fontweight="bold", color="#2D3748")
    plt.tight_layout()
    fig.savefig(FIG / "fig_ladders.png", bbox_inches="tight")
    plt.close(fig)


def sparsity_curve() -> None:
    h = pd.read_csv(SUM / "headline.csv")
    s = h[h.family == "synthetic"].sort_values("avg_nnz_per_row")
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.plot(s.avg_nnz_per_row, s.cpu_baseline_gflops, "o--", color=C_BASE, label="CPU scalar 1 thread")
    ax.plot(s.avg_nnz_per_row, s.cpu_best_gflops, "o-", color=C_CPU, label="CPU best (40 threads)")
    ax.plot(s.avg_nnz_per_row, s.gpu_baseline_gflops, "s--", color="#B7791F", label="GPU thread-per-row")
    ax.plot(s.avg_nnz_per_row, s.gpu_best_gflops, "s-", color=C_GPU, label="GPU best sub-warp")
    ax.set_xscale("log", base=2); ax.set_xticks(s.avg_nnz_per_row)
    ax.set_xticklabels([str(int(v)) for v in s.avg_nnz_per_row])
    ax.set_xlabel("mean non-zeros per row (n=250,000, synthetic uniform)")
    ax.set_ylabel("GFLOP/s (2 flop per non-zero)")
    ax.set_title("Sparsity sweep: best achieved SpMV throughput", loc="left", fontweight="bold")
    ax.grid(color=C_GRID, alpha=0.7, linewidth=0.6); ax.legend(frameon=False, fontsize=9)
    plt.tight_layout()
    fig.savefig(FIG / "fig_sparsity.png", bbox_inches="tight")
    plt.close(fig)


def roofline() -> None:
    h = pd.read_csv(SUM / "roofline.csv")
    s = h[h.family == "synthetic"].sort_values("arithmetic_intensity")
    stream = pd.read_csv(SUM / "stream_summary.csv", index_col=0)
    bw_cpu = float(stream.loc["cpu_triad", "GBps"])
    bw_gpu = float(stream.loc["gpu_triad", "GBps"])
    x = np.linspace(0.115, 0.18, 200)
    fig, ax = plt.subplots(figsize=(8.6, 5.5))
    ax.plot(x, bw_cpu * x, "-", color=C_CPU, lw=2.2, label=f"CPU STREAM Triad roof ({bw_cpu:.1f} GB/s)")
    ax.plot(x, bw_gpu * x, "-", color=C_GPU, lw=2.2, label=f"GPU STREAM Triad roof ({bw_gpu:.1f} GB/s)")
    ax.scatter(s.arithmetic_intensity, s.cpu_best_gflops, s=52, marker="o", color=C_CPU, zorder=3, label="CPU best (synthetic sweep)")
    ax.scatter(s.arithmetic_intensity, s.gpu_best_gflops, s=52, marker="s", color=C_GPU, zorder=3, label="GPU best (synthetic sweep)")
    for _, r in s.iterrows():
        avg = int(r.mean_nnz_per_row)
        if avg not in (4, 16, 64, 128):
            continue
        ax.annotate(f"avg{avg}", (r.arithmetic_intensity, r.cpu_best_gflops),
                    textcoords="offset points", xytext=(-3, 8 if avg in (4, 64) else -14),
                    fontsize=7.2, color=C_CPU, ha="right")
    ax.set_xlim(0.115, 0.18); ax.set_ylim(0, 40)
    ax.set_xlabel("arithmetic intensity (flop / compulsory byte)   [2*nnz / (12*nnz + 16*n + 6)]")
    ax.set_ylabel("GFLOP/s")
    ax.set_title("Sparsity sweep against empirical STREAM bandwidth roofs", loc="left", fontweight="bold")
    ax.grid(color=C_GRID, alpha=0.7, linewidth=0.6); ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    plt.tight_layout()
    fig.savefig(FIG / "fig_roofline.png", bbox_inches="tight")
    plt.close(fig)


def threads_plot() -> None:
    d = pd.read_csv(SUM / "thread_scaling.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=False)
    for ax, ds, title in [(axes[0], "syn_n250000_avg64", "Synthetic avg64"),
                          (axes[1], "hpcg_64cube_27pt", "HPCG 64^3")]:
        q = d[d.dataset == ds]
        for kernel, color, label, marker in [
            ("csr_scalar_omp_static", "#718096", "scalar + OpenMP", "o"),
            ("csr_avx512_omp_static", C_CPU, "AVX-512 + OpenMP", "s"),
        ]:
            z = q[q.kernel == kernel].sort_values("threads")
            ax.plot(z.threads, z.gflops, marker=marker, color=color, label=label)
        ax.set_xscale("log", base=2)
        ax.set_xticks([1, 2, 4, 8, 16, 20, 32, 40]); ax.set_xticklabels([1, 2, 4, 8, 16, 20, 32, 40])
        ax.set_xlabel("OpenMP threads (Xeon 8163: 20 cores / 40 threads)")
        ax.set_ylabel("GFLOP/s")
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(color=C_GRID, alpha=0.7, linewidth=0.6); ax.legend(frameon=False, fontsize=8.5)
    plt.tight_layout()
    fig.savefig(FIG / "fig_threads.png", bbox_inches="tight")
    plt.close(fig)


def hpcg_breakdown() -> None:
    h = pd.read_csv(SUM / "hpcg_summary.csv")
    b = h[h.file == "hpcg64_base.txt"].iloc[0]
    names = ["MG", "SpMV", "DDOT", "WAXPBY"]
    times = [b.time_MG, b.time_SpMV, b.time_DDOT, b.time_WAXPBY]
    fig, ax = plt.subplots(figsize=(8.6, 3.1))
    bars = ax.barh(names[::-1], times[::-1], color=["#A0AEC0", "#63B3ED", C_CPU, C_GPU])
    ax.set_xscale("log")
    ax.set_xlabel("seconds in HPCG 64^3 baseline (log scale)")
    ax.set_title("HPCG time breakdown: MG dominates (overall 1.415 GFLOP/s, SpMV raw 18.55 GFLOP/s)", loc="left", fontweight="bold")
    for bar, t in zip(bars, times[::-1]):
        pct = t / b.time_Total * 100
        ax.text(t * 1.12, bar.get_y() + bar.get_height() / 2, f"{t:.3f} s  ({pct:.2f}%)", va="center", fontsize=8.5)
    ax.set_xlim(0.01, 40)
    plt.tight_layout()
    fig.savefig(FIG / "fig_hpcg_breakdown.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    system_diagram()
    cmd_ladders()
    sparsity_curve()
    roofline()
    threads_plot()
    hpcg_breakdown()
    print("figures written to", FIG)

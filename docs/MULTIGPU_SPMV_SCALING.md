# 两节点 × 两块 Tesla T4 的数据并行 SpMV 强扩展（2026-12-28）

## 范围与边界

- 两台云节点各 1×Tesla T4（旧 `8.156.74.104`，新 `8.156.37.41`，同 VPC 私网）；不是单机多 GPU，也没有 NVLink。
- 这是 **row-partitioned, replicated-x** 的 SpMV kernel 强扩展：两个 rank 各负责一半 nnz 的行块，每个 rank 的 `x` 是完整的 `ncols` 向量（在本实验里两 rank 都用同一确定性生成规则得到同一 x），`y` 只保留本地行。计时循环内没有 x 的 Allgather/Halo 交换。
- 因此它验证的是“数据并行 SpMV 内核在双 GPU 上可近线性扩展”，**不能**当作完整分布式多 GPU 求解器的端到端结果，也未把多 GPU 接入 HPCG。报告 4.8.6 与摘要/局限都明确这一限定。

## 方法

1. 选 4 个矩阵：`hpcg_64cube_27pt`、`syn_n250000_avg64`、`syn_n250000_avg128`、`web-Google`；每个矩阵的 kernel 使用单 GPU 最佳：`gpu_subwarp4`、`gpu_subwarp16`、`gpu_warp32_per_row`、`gpu_subwarp8`。
2. `analysis/make_gpu_partitions.py` 读取 CSR 二进制，扫描 row_ptr 找累计 nnz 最接近一半的行界 `split`，写 `part0`（前 split 行）与 `part1`（余下行）；两块的 `ncols` 与原矩阵保持一致。nnz 最多相差 0.0012%。
3. 单 GPU baseline：在同 session 旧节点、SM clock 1590 MHz，`spmv_bench_gpu` 对完整矩阵执行同一 kernel：3 warmup + 10 reps、中位数。
4. 双 GPU：从新节点用 OpenMPI 4.1.2 启动 2 个进程（每节点 1 个），每 rank 读本地 `part$r`，同一 kernel、同 x 生成规则、3 warmup + 10 reps；两 GPU 同时跑。并行时间取两个 rank 中位数的较大者，aggregate GFLOP/s = 两 GPU 报告值之和。
5. 两卡都 `nvidia-smi -lgc 1590,1590`；原始 CSV 在 `results/raw/multigpu/{single,part0,part1}/`，分块 manifest 为 `manifest_partitions.json`。

## 结果（全部 rel_l2 ≤3.36e-16，VALID/正确）

| 数据集 | kernel | 1×T4 GFLOP/s | 2×T4 aggregate GFLOP/s | 加速比 | 并行效率 |
|---|---|---:|---:|---:|---:|
| hpcg_64cube_27pt | gpu_subwarp4 | 34.150 | 67.014 | **1.962×** | 98.1% |
| syn_n250000_avg64 | gpu_subwarp16 | 33.387 | 65.911 | **1.974×** | 98.7% |
| syn_n250000_avg128 | gpu_warp32_per_row | 36.130 | 71.846 | **1.989×** | 99.4% |
| web-Google | gpu_subwarp8 | 7.808 | 15.501 | **1.985×** | 99.3% |

分块 nnz 相等（差≤0.0012%），两个 rank 本地时间差异≤0.243%。两卡各拥有独立 16 GB HBM，故等 nnz 行分块后 aggregate 吞吐近线性；这与 4.8.5 的 CPU MPI 强扩展（20 threads/node 1.974×）一起说明瓶颈主要是片外带宽、跨节点可扩展性良好。

- 解析/聚合脚本：`analysis/build_multigpu_summary.py` → `results/summary/multigpu_scaling.csv`。
- 分块脚本：`analysis/make_gpu_partitions.py`；双节点启动 wrapper：`analysis/run_gpu_mpi_scaling.sh`（云路径 `/root/spmv`、`/root/hpcg_mpi_runs/hosts_private.txt`）。
- 图：`results/figures/fig_multigpu.png`；报告表 4-11 / 图 4-11 / 4.8.6。
- 运行日志/MPI wrapper：本次通过 `mpirun -np 2 --bind-to none -x MPI_DS=... -x MPI_KER=... /bin/bash -c '... /root/spmv/build_gpu/spmv_bench_gpu /root/spmv/data/partition/${MPI_DS}.part${OMPI_COMM_WORLD_RANK}.csr ...'`，从新节点发起；结果 CSV 由两个节点各自的 `/tmp/<ds>.part<rank>.gpu.csv` 收集到 `results/raw/multigpu`。

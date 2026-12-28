# 数据来源、版本与许可

本文件对应课程 PDF 的“原始数据 / 输入来源（出处、版本、许可）”要求。所有原始下载包都不进入资料仓库；仓库只保留转换前后的哈希、下载地址和统计量。原始 CSV/日志在 `results/raw/`。

## 1. SuiteSparse Matrix Collection（7 个真实矩阵）

- 集合：Davis, T. A. and Hu, Y., *The University of Florida sparse matrix collection*, ACM Trans. Math. Softw. 38(1), Article 1, 2011, DOI 10.1145/2049662.2049663.
- 界面/引用：Kolodziej et al., *The SuiteSparse Matrix Collection Website Interface*, Journal of Open Source Software 4(35), 1244, 2019.
- 访问日期：**2026-12-27**；下载接口：`https://sparse.tamu.edu/MM/<group>/<name>.tar.gz`。
- **许可**：`https://sparse.tamu.edu/about` 明确写明“the matrices themselves are under the CC-BY 4.0 License”；网站软件（除 `ssget` 外）为 MIT，`ssget` 为 BSD-3-Clause（访问日期同上）。原始 Matrix Market 文件的头部保留了各矩阵自带的元数据和附加引用。
- **我们的修改**：只做存储格式转换：SciPy `mmread` 读入 → 求和重复项 → 去掉显式零 → 按行排序索引 → 写成 `SPMVCSR1` 小端二进制（`int32 nrows,ncols`, `int64 nnz`, `int64 row_ptr[n+1]`, `int32 col_idx[nnz]`, `float64 values[nnz]`）。**未改变数值**，并保留原矩阵名；文件名加 `.csr`，与原 `.mtx` 明确区分。原始 `.tar.gz` 在下载目录保留，哈希记录在 manifest 中。

| 矩阵名 | 类别/原描述 | 行 × 列 | nnz | 平均 nnz/行 | 最大行 | 页面 | 转换后 SHA-256（前 16 位） |
|---|---|---:|---:|---:|---:|---|---|
| HB/bcsstk14 | structural engineering, symmetric, FEM | 1806×1806 | 63,454 | 35.135 | 48 | https://sparse.tamu.edu/HB/bcsstk14 | 4d37ca50db7dd647 |
| HB/bcsstk18 | structural engineering, symmetric, FEM | 11948×11948 | 149,090 | 12.478 | 49 | https://sparse.tamu.edu/HB/bcsstk18 | 6ebd726c37e7b28d |
| SNAP/email-Eu-core | directed email network, power-law degrees | 1005×1005 | 25,571 | 25.444 | 334 | https://sparse.tamu.edu/SNAP/email-Eu-core | 52181de88d9f2d51 |
| SNAP/wiki-Vote | directed Wikipedia voting network | 8297×8297 | 103,689 | 12.497 | 893 | https://sparse.tamu.edu/SNAP/wiki-Vote | ed1ecc094de40ba2 |
| SNAP/cit-HepPh | citation network, high length skew | 34546×34546 | 421,578 | 12.203 | 411 | https://sparse.tamu.edu/SNAP/cit-HepPh | 2c53f4fc9f2747e6 |
| DIMACS10/coAuthorsDBLP | co-authorship graph, sparse | 299067×299067 | 1,955,352 | 6.538 | 336 | https://sparse.tamu.edu/DIMACS10/coAuthorsDBLP | 796d5cecb0da481d |
| SNAP/web-Google | web graph, large scale, skewed degrees | 916428×916428 | 5,105,039 | 5.571 | 456 | https://sparse.tamu.edu/SNAP/web-Google | b8c7da86962123df |

完整 SHA-256、tar 大小与 tar SHA-256：`results/raw/manifests/manifest_real.json`。

## 2. HPCG 64³ 生成矩阵（1 个）

- 上游：`hpcg-benchmark/hpcg`，commit `114602d458d1034faa52b71e4c15aba9b3a17698`（2023-09-23，HPCG 3.1），BSD-3-Clause。
- 生成方式：在同一台 Xeon 8163 机器上用 HPCG 的 `GenerateProblem` 生成 nx=ny=nz=64 单进程问题，临时在 HPCG 的 `main.cpp` 中启用 `WriteProblem` 导出 1-based `A.dat`（6,859,000 行三元组，261,529,000 字节），再用 `spmv_opt/scripts/convert_hpcg_dat.py` 转换。**脚本不随核心仓库提交原 A.dat**，仅提交转换与校验逻辑；原件 SHA-256 记录于 manifest。
- 规模：262,144 行 × 262,144 列，nnz 6,859,000，平均 26.165/行，最小 8、最大 27；非零元无重复。
- 许可：HPCG 自身为 BSD-3-Clause；生成的矩阵属于由 HPCG 基准产生的测试数据，用于本项目分析与复现。
- 用于本项目的 HPCG baseline/64³ 运行结果：`results/raw/hpcg_reports/hpcg64_base.txt`（VALID，1.3944 GFLOP/s rating，raw SpMV 18.5458 GFLOP/s）。

## 3. 合成矩阵（6 个）

- 生成脚本：`spmv_opt/scripts/prepare_synthetic.py`，种子 **20261227**；n=250,000；`--avg` = 4,8,16,32,64,128；`scipy.sparse.random` 在 250000² 位置均匀随机（允许重复，CSR 化时合并），数值 U(0.5,1.5)。
- 行 nnz 的实际均值分别为 4.000000/8.000000/16.000000/32.000000/64.000000/128.000000；最大行 16/27/41/61/102/190；全部无显式零。
- 许可：本项目生成，随代码以 BSD-3-Clause 发布；生成参数、SHA-256 见 `results/raw/manifests/manifest_synthetic.json`。生成/写入耗时：`0.155–7.5 s` / `0.014–0.7 s`（云端 Xeon 机器）。
- 这是受控的“稀疏度扫描”：varying mean nnz/row 从 4 到 128，同时保持 n、值域和随机种子结构一致。

### 3.1 2026-12-28 控制变量合成矩阵（10 个）

这两组由同一个 `spmv_opt/scripts/` 流程生成，许可同为本项目 BSD-3-Clause；原始 CSV 与 manifest 在 `results/raw/manifests/manifest_same_nnz.json`、`manifest_skew.json`。

- **固定总 nnz=2,000,000（6 个）**：`scripts/prepare_synthetic.py` 逐次指定 n；n = 500,000 / 250,000 / 125,000 / 62,500 / 31,250 / 15,625 对应 mean nnz/row = 4/8/16/32/64/128；seed=20261228；所有 nnz 严格 2,000,000（scipy.sparse.random + density；已固定）。
- **固定 n=250,000、nnz=16,000,000、mean=64（4 个）**：新增 `scripts/prepare_skew.py`；每行长度从单位均值 lognormal 生成（σ=0,0.5,1.0,1.5），用最大余数法调整使总 nnz 精确为 16,000,000，每行 `rng.choice(n, size=len, replace=False)` 选不重复列，值 U(0.5,1.5)；seed=20261228+1000k。σ=0 时每行恰 64；σ=1.5 时 max=10,266、p99=678（mean 仍 64，n 仍 250,000）。manifest 的 p99/p99.9/max 字段用于偏斜报告。

## 4. 本机软件与文档来源

- HPCG 3.1：<https://github.com/hpcg-benchmark/hpcg>，BSD-3-Clause。
- NVIDIA CUDA Toolkit 12.8.93，driver 580.196.07；T4 规格来自 `nvidia-smi` 与 NVIDIA 公开 datasheet（16GB/320 GB/s/250 GFLOPS FP64）。实际 STREAM 实测为 225.21 GB/s，报告使用实测值。
- Intel oneAPI Math Kernel Library 2026.3（PyPI 包 `mkl/mkl-include/mkl-devel`，Build 20261215），仅用于 session B 的 CPU 外部基线 `mkl_sparse_d_mv`（`bench/bench_mkl.cpp`）；不是核心 HPCG 依赖。
- Open MPI 4.1.2（Ubuntu 22.04 `openmpi-bin`/`libopenmpi-dev`），用于 4.8.5 的两节点 HPCG MPI+OpenMP 强/弱扩展；原始报告在 `results/raw/hpcg_mpi/`。
- 课程要求：`第8讲-最终版.pdf`（p.61–70）与《项目报告模板》（从课程模板 zip 解压）。引用位置见 `docs/project_requirements.md`。
- 本仓库新增文字与图：CC-BY-4.0（除适用 BSD-3-Clause 的代码外）；引用他人图表/数据时保留上述出处。

## 5. 复现准备命令

```bash
# From core repo root:
python spmv_opt/scripts/prepare_synthetic.py \
  --out-dir data/synthetic --n 250000 --avg 4,8,16,32,64,128 --seed 20261227
python spmv_opt/scripts/prepare_real.py --out-dir data/real --raw-dir data/raw_suitesparse
# optional HPCG matrix (follow docs/HPCG_REAL_MATRIX.md):
python spmv_opt/scripts/convert_hpcg_dat.py /path/to/A.dat --out data/real/hpcg_64cube_27pt.csr
```

所有 downstream 哈希核对：`sha256sum data/real/*.csr data/synthetic/*.csr` 应与两个 manifest 中 `sha256` 一致。

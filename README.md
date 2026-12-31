# HPCG SpMV / CSR 课程项目资料仓库

**题目（五）SpMV / CSR：HPCG 核心核的向量化、多线程、GPU 优化与 Roofline 分析**

- 组长：**谢长君 / 2024141530011**（单人队）
- GitHub：**[@Drizel-zhui](https://github.com/Drizel-zhui)**
- 课程：《计算机组成与体系结构》课程项目（第 8 讲，题目五）
- 核心仓库（fork）：<https://github.com/Drizel-zhui/hpcg>
- 上游原始仓库：<https://github.com/hpcg-benchmark/hpcg>（HPCG 3.1，commit `114602d4…`，BSD-3-Clause）
- 上游 PR：<https://github.com/hpcg-benchmark/hpcg/pull/89>
- 项目报告 PDF：[`report/项目报告_谢长君_2024141530011.pdf`](report/项目报告_谢长君_2024141530011.pdf)
- 答辩 PPT：[`slides/答辩_谢长君_2024141530011.pptx`](slides/答辩_谢长君_2024141530011.pptx)

> 先看报告 PDF（六章）；本 README 是导航与复现入口；所有数字都能在 `results/raw/` 或 `results/summary/` 追溯。

## 一句话总结

在 HPCG 官方仓库的 fork 上新增独立可复现的 `spmv_opt/` 模块：在 **40 vCPU Xeon 8163 + 1×Tesla T4** 上，对 14 个 CSR 矩阵（6 个受控稀疏度合成矩阵、7 个 SuiteSparse 真实矩阵、HPCG 64³ 真实矩阵）实测 9 个 CPU kernel 与 5 个 CUDA kernel。

- **CPU**：相对单线程标量 CSR 基线，最佳配置的几何平均加速 **15.46×**（14 个工作负载），最高 **23.94×**（syn avg128）；HPCG 64³ 上最佳 **22.26 GFLOP/s**。
- **GPU**：相对 thread-per-row 基线，最佳 sub-warp/warp 配置几何平均加速 **2.33×**，最高 **4.64×**（syn avg64）；HPCG 64³ 上最佳 **34.13 GFLOP/s**（约 215 GB/s，为实测 T4 STREAM Triad roof 225.21 GB/s 的 **95%**）。
- **正确性**：588 行计时结果全部对照 CPU 标量参考；rel-L2 最大 **5.94e-16**。
- **Roofline**：实测 CPU STREAM Triad **98.66 GB/s**、T4 **225.21 GB/s**；SpMV 的算术强度约 0.125–0.165 flop/byte，硬件 roofline 交点远离该区间 → 典型 memory-bound。
- **重要负结果**：单线程 AVX-512 gather 在全部 14 个矩阵上都不如标量（随机访问的 gather 代价压过向量收益）；SELL-C 在多数随机/真实矩阵上也不如 scalar+OpenMP。CPU 的主要收益来自 **40 线程 OpenMP**，AVX-512 只在 3/14 个矩阵上取得最佳配置。HPCG 集成得到 VALID 但比 reference 慢，故不宣称应用级加速（详见 `docs/HPCG_integration.md`）。

### 2026-12-28 补充验证（v2，报告 4.8）

- **控制变量**：固定总 nnz=2,000,000 时，CPU 最佳从 avg4 的 8.43 升到 avg128 的 39.40 GFLOP/s（4.67×），GPU 10.19→34.62（3.40×）；固定 n/nnz/mean64 只变行长 lognormal σ（0→1.5，max 64→10,266）时，最佳 CPU/GPU 只降 5–7%，但固定 subwarp4 降约 28%。说明原 n 固定扫描中“avg 越大越慢”主要来自总工作集/缓存，不是行长本身。
- **Nsight Compute 实测**：14 个最佳 GPU kernel 的 DRAM 总字节是 compulsory 模型的 **1.40–5.05×**；HPCG 64³ 实际 **286.2 GB/s = 91.3% T4 峰值**；web-Google 5.05×（随机 x 导致），真实 AI≈0.0266 flop/B、带宽利用 83.5% 但 GFLOP/s 仅 7.08。CPU vPMU 仍未暴露（perf events `<not supported>`），CPU 仍依赖 STREAM+字节模型。
- **cuSPARSE default 外部基线**：同一 session B、同 T4/CSR/x，我方最佳 GPU kernel 在 **14/14 个矩阵**胜出，几何平均 **1.42×**（1.02–2.51×；HPCG 1.30×、bcsstk14 2.51×）。
- **oneMKL CPU 外部基线**：同一 session B、同 40 线程，oneMKL 2026.3 默认 `mkl_sparse_d_mv` 对照我方最佳 CPU kernel；我方 **12/14 胜**、几何平均 **1.185×**，但 HPCG 64³ 为 **19.66 vs 36.23 GFLOP/s（0.54×）**、email-Eu-core 0.91× → 规则结构化矩阵上 oneMKL 的 inspector 更强，不能声称全面超过厂商库。
- **两节点 MPI HPCG 强/弱扩展**（2026-12-28，新节点 + 旧节点；同 VPC 私网 172.25.60.235/236；OpenMPI 4.1.2，每节点 1 rank，20/40 OpenMP threads/rank）：强扩展（同一全局 64³）加速 **1.974× / 1.937×**，并行效率 **98.7% / 96.9%**；弱扩展（每节点局部 64³，全局 128×64×64）加速 **1.893× / 1.876×**，效率 **94.7% / 93.8%**。所有 6 次 HPCG VALID；20 threads/node 反而优于 40。具体数据 `results/summary/mpi_scaling.csv`、`results/raw/hpcg_mpi/`、`fig_mpi_scaling.png`，报告 4.8.5。
- **两节点 × 两块 Tesla T4 数据并行 SpMV**：每个 T4 处理等 nnz 行块，x 全向量复制（计时内无 Halo），选每个矩阵单 GPU 最佳 kernel。四矩阵 aggregate GFLOP/s：HPCG 64³ 67.01、avg64 65.91、avg128 71.85、web-Google 15.50；加速 **1.962–1.989×**、效率 **98.1–99.4%**。限定：这不是 x 也分布式的完整多 GPU 求解器，未接入 HPCG；报告 4.8.6 / 表4-11 / 图4-11；数据 `results/raw/multigpu/`、`multigpu_scaling.csv`、`analysis/build_multigpu_summary.py`。
- 新数据/图/表：`results/summary/{supp_controlled_best,supp_controlled_long,gpu_20261228_summary,cusparse_summary,gpu_vs_cusparse,ncu_roofline}.csv`；`results/figures/{fig_controlled,fig_ncu,fig_cusparse}.png`；分析脚本 `analysis/build_supplement.py`、`make_supp_figures.py`、`ncu_all.py`；核心新增 `scripts/prepare_skew.py`、`cuda/bench_cusparse.cu`。

## 目录

| 路径 | 内容 |
|---|---|
| `report/` | 六章项目报告 PDF、可编辑 Word 源（按课程模板：题目/队员/仓库信息 + 六章） |
| `slides/` | 答辩 PPT（及导出 PDF） |
| `results/raw/` | 云端原始 CSV 与日志：CPU 3 轮、GPU 锁频 3 轮、线程伸缩、STREAM、HPCG 报告、环境信息；`manifests/` 为数据来源/哈希/参数 |
| `results/summary/` | 由 `analysis/build_summary.py` 重算的汇总：`headline.csv`、`cpu_summary.csv`、`gpu_summary.csv`、`thread_scaling.csv`、`roofline.csv`、`hpcg_summary.csv`、`stream_summary.csv` 等 |
| `results/figures/` | 12 张报告图：6 张主图（系统数据流、CPU/GPU 优化阶梯、稀疏度扫描、线程伸缩、Roofline、HPCG 时间分解）+ 6 张补充图（fig_controlled、fig_ncu、fig_cusparse、fig_mkl、fig_mpi_scaling、fig_multigpu） |
| `analysis/` | `build_summary.py`（三轮→中位数/CV/加速比）、`make_figures.py`（主图）、`build_supplement.py` + `make_supp_figures.py`（控制变量/NCU/厂商库基线）、`build_mpi_summary.py`、`build_multigpu_summary.py`、`make_gpu_partitions.py`、`build_report.py`、`make_slides.py` |
| `docs/` | `project_requirements.md`（与第8讲 PDF 的对照）、`data_sources.md`（出处/版本/许可）、`experiment_log.md`（操作日志与修正）、`HPCG_REAL_MATRIX.md`、`HPCG_integration.md`、`HPCG_MPI_SCALING.md`、`MULTIGPU_SPMV_SCALING.md`、`design_decisions.md` |
| `submission/` | 学习通答题框可直接粘贴的答案与最终核对清单 |
| `template/` | 课程《项目报告模板》原件（生成报告/复算排版的输入；版权属课程提供方） |
| `LICENSE` | 文字/图表 CC-BY-4.0；代码遵循核心仓库 HPCG 的 BSD-3-Clause |

## 复现（最短路径）

环境：Ubuntu 22.04（或等价 Linux）；g++ 11.4 / CMake ≥3.18 / OpenMP；Python 3.10 与 numpy、scipy、pandas、matplotlib；GPU 可选 CUDA 12.8 + T4。

```bash
# 1) 取核心仓库（含 spmv_opt 模块）
git clone https://github.com/Drizel-zhui/hpcg.git core
cd core
git checkout feature/csr-spmv-optimization
git log --oneline -4                       # 8822bb6, 8b415d9, cd0b0ce, 0a43b12 (作者 Drizel-zhui)

# 2) 构建 + 单元测试（CPU，Xeon 上约 10 秒）
cmake -S spmv_opt -B build_spmv -DCMAKE_BUILD_TYPE=Release
cmake --build build_spmv -j 40
./build_spmv/test_spmv                     # ALL TESTS PASSED (AVX-512)
ctest --test-dir build_spmv --output-on-failure

# 3) 数据（不进 Git；重新下载/生成，约 1 GB 磁盘）
python -m venv venv && . venv/bin/activate
pip install numpy scipy pandas
python spmv_opt/scripts/prepare_synthetic.py \
  --out-dir data/synthetic --n 250000 --avg 4,8,16,32,64,128 --seed 20261227
python spmv_opt/scripts/prepare_real.py \
  --out-dir data/real --raw-dir data/raw_suitesparse
# HPCG 64^3 矩阵：见 docs/HPCG_REAL_MATRIX.md（A.dat 250 MB，可复现）
python spmv_opt/scripts/convert_hpcg_dat.py /path/to/A.dat \
  --out data/real/hpcg_64cube_27pt.csr

# 4) 三轮全套（CPU 40 线程；GPU 先锁 SM 时钟）
bash spmv_opt/scripts/run_suite.sh cpu 40 3
sudo nvidia-smi -lgc 1590,1590
bash spmv_opt/scripts/run_suite.sh gpu 3

# 5) 汇总与图（重建本仓库的 summary / figures）
python ../materials/analysis/build_summary.py
python ../materials/analysis/make_figures.py
```

> 实际云端运行路径与输出名：`results/raw/cpu_r{1,2,3}/`、`results/raw/gpu_r{1,2,3}/`（锁频轮）；`build_summary.py` 的输入就是这些文件。
> 复现时可在任意目录执行脚本；`DATA_DIR` 可覆盖数据位置。`run_suite.sh` 中的 OpenMP 环境为 `OMP_PROC_BIND=close`、`OMP_PLACES=cores`、`OMP_WAIT_POLICY=active`，计时参数为 3 warmup + 10 timed，每轮独立；3 轮独立 suite。2026-12-28 已在旧节点实跑验证 `run_suite.sh cpu 40 1` 与 `run_suite.sh gpu 1` 两条分支（RUN_SUITE_OK / RUN_SUITE_GPU_OK；日志在 `results/raw/validation/`）。

## 测法与口径（一页）

- 每个 kernel 每个矩阵：3 次预热 + 10 次计时/轮 × **3 轮**（独立进程/suite），轮内取中位数，再取三轮中位数；`round_cv_pct` 与 `round_spread_pct` 在 `cpu_summary.csv`/`gpu_summary.csv` 中。
- CPU 用 `std::chrono::steady_clock`；GPU 用 CUDA events（核内，含 launch/同步）。
- `gflops = 2 * nnz / time`（每次乘加 2 flop）。
- `gbps_compulsory = (12*nnz + 8*(n+1) + 8*n) / time`：含矩阵 value/column、行指针与 y 写出，**不含 x 读取**（x 在多数矩阵可驻留缓存；含 x 会重复计算其复用）。故 `gbps_compulsory` 是“compulsory/有意识保守的字节模型”，不是完整 DRAM 流量。
- 算术强度 = `2nnz / bytes_compulsory`，与 STREAM 实测 roofline 对照；报告里对高于经验线的点用缓存复用/测量口径解释，没有把它们当作超硬件峰值。
- 正确性：每个 kernel 每个数据集都与 `csr_spmv_scalar` 比较，在 CSV 中写 `rel_l2` 和 `max_rel_err`；通过阈值 1e-12，实测最大 rel-L2=5.94e-16、最大 max-rel=9.17e-12（极小分母项）。
- 硬件测量环境原文：`results/raw/env/environment.txt`；T4 SM 时钟锁定证据：`results/raw/env/gpu_clock_lock_note.txt`、`nvidia_smi_after_lock.txt`。

## 结果速览

### 表 1　14 个数据集上的最佳吞吐与基线（GFLOP/s，三轮中位数）

完整表：`results/summary/headline.csv`；逐 kernel 表：`cpu_gflops_wide.csv`、`gpu_gflops_wide.csv`。

| 数据集 | CPU 标量 | CPU 最佳 | 加速 | GPU thread/row | GPU 最佳 | 加速 |
|---|---:|---:|---:|---:|---:|---:|
| HPCG 64³（262,144 行，6,859,000 nnz） | 1.48 | 22.26 | 15.08× | 13.44 | 34.13 | 2.54× |
| bcsstk14 | 1.81 | 12.98 | 7.18× | 7.75 | 16.59 | 2.14× |
| bcsstk18 | 1.61 | 21.10 | 13.10× | 17.13 | 25.32 | 1.48× |
| email-Eu-core | 1.60 | 6.28 | 3.93× | 1.49 | 6.37 | 4.27× |
| wiki-Vote | 1.13 | 12.34 | 10.96× | 3.66 | 14.47 | 3.95× |
| cit-HepPh | 1.27 | 19.38 | 15.28× | 12.95 | 20.65 | 1.59× |
| coAuthorsDBLP | 0.72 | 13.44 | 18.74× | 14.66 | 20.67 | 1.41× |
| web-Google | 0.34 | 6.71 | 19.56× | 5.91 | 7.80 | 1.32× |
| syn avg4 | 0.63 | 12.55 | 20.07× | 18.94 | 21.91 | 1.16× |
| syn avg8 | 0.60 | 12.52 | 20.83× | 14.74 | 23.24 | 1.58× |
| syn avg16 | 0.44 | 10.16 | 23.26× | 10.79 | 28.83 | 2.67× |
| syn avg32 | 0.40 | 9.29 | 23.43× | 8.48 | 31.02 | 3.66× |
| syn avg64 | 0.39 | 9.27 | 23.90× | 6.84 | 31.74 | 4.64× |
| syn avg128 | 0.39 | 9.27 | 23.94× | 7.81 | 33.29 | 4.26× |

**几何平均**：CPU 15.46×；GPU 2.33×；GPU best / CPU best = 1.72×（14 个工作负载）。

### 关键结论（报告第 4–5 章的缩短版）

1. **CPU 的主要收益来自多线程**：40 线程 OpenMP 将 scalar 0.39→8.94 GFLOP/s（avg64，22.9×）；`csr_avx512` 单线程在 14/14 个矩阵上**慢于** scalar，因为 `_mm512_i32gather_pd` 的随机访存代价。AVX-512 只在 `csr_avx512_omp_dynamic/static` 组合下对 3/14 个矩阵成为最佳。
2. **GPU sub-warp 参数强烈依赖行长**：avg4 的 G=4 最好（21.91），avg64 的 G=16 最好（31.74），avg128 则 warp32 最好（33.29）；email-Eu-core（ avg25、max334）用 G=16 最好（6.37）。不能固定一个 G。
3. **稀疏度扫描**：n 固定时，avg4 的 CPU 12.55 GFLOP/s 到 avg128 的 9.27；部分原因是数据量从 16MB 到 388MB，超过 33MiB L3 后失去缓存复用。GPU best 则从 21.91 升到 33.29（长行更利于合并访存）。
4. **HPCG 真实矩阵**：CPU 22.26（CSR AVX-512+OMP），GPU 34.13（subwarp4）；相比从 HPCG `A.dat` 同矩阵跑出的独立 benchmark 数据，局部性/结构化邻接使吞吐高于随机 avg64（CPU 9.27、GPU 31.74）。HPCG baseline raw SpMV=18.55 GFLOP/s，因此独立 CPU kernel 22.26 约 1.20×；**但** HPCG 的 64³ 总 rating=1.3944，SpMV 只占 1.12% 时间（MG 占 98.55%）。
5. **集成是负结果**：见 `docs/HPCG_integration.md`；HPCG 结果 VALID 但 raw SpMV 15.12 < 18.55，故不进最终核心提交，也不在报告里宣称应用级加速。
6. **稳定性**：3 轮独立重复，所选最佳 kernel 的跨轮 CV 最大约 3.2%（CPU/GPU），非锁频轮已剔除。`round_cv_pct` 中少数非最佳/小矩阵 kernel 较大（如一个 SELL-C 点的 58%），报告如实标注，未用于 headline。

## 数据来源与许可

- 7 个 SuiteSparse 矩阵：**CC-BY-4.0**；引用 Davis & Hu, ACM TOMS 38(1), 2011 与 Kolodziej et al., JOSS 4(35), 2019；下载日期 2026-12-27；转换只改存储格式（mmread→CSR→CSR binary；重复项求和、显式零去除、索引排序），不改数值；原文件名保留（`.csr` 后缀区分）。完整哈希/链接：`docs/data_sources.md`、`results/raw/manifests/manifest_real.json`。
- HPCG 64³ 生成矩阵：HPCG 3.1（BSD-3-Clause）的 `GenerateProblem` + 临时启用 `WriteProblem`；`A.dat` 不提交（只记录 SHA256），可据 `docs/HPCG_REAL_MATRIX.md` 再生。
- 6 个合成矩阵：本项目生成，seed=20261227，随代码以 BSD-3-Clause 发布；manifest 含 SHA256。
- 本资料仓库文字/图表：CC-BY-4.0（`LICENSE`）；代码引用自核心仓库 BSD-3-Clause（HPCG 原 LICENSE 保留）。

## 提交物核对 / 答题框

- `submission/学习通答题框.txt`：已按模板填好的答题框答案（题目编号名称、组长、组员—、上游、核心、资料仓库、PR URL）。
- `docs/final_check.md`：三仓库 public、PR 状态、作者署名、commit 链接、最终 URL 的核对记录。
- 报告 PDF 与 PPT 为附件；如平台附件大小限制，可先从本仓库相应路径下载。

## 附录：目录级复现实验的实际操作

1. 2026-12-27 在阿里云单台 T4 实例上运行（环境、会话时间见 `docs/experiment_log.md`）；本机未做正式计时，仅编辑/接收结果。
2. 数据规模约 0.87GB（synthetic 0.77GB + real 0.1GB）+ HPCG 64³ 转换后 82MB；均不入 Git。
3. 三轮 CPU/GPU + 线程伸缩 + STREAM + HPCG baseline/集成负结果，原始数据 ~0.3MB；完整下载包内容见 `results/raw/`。
4. 本仓库中每个汇总数字可通过 `analysis/build_summary.py` 从 `results/raw/` 重算；`results/summary` 是重算产物，不是手工填表。
5. 复现环境差异（不同 CPU/编译器/GPU）会改变绝对吞吐；本报告请求的是相对同机基线、同口径的比较，以及可解释的 Roofline 分析。

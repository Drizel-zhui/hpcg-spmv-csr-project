# 实验日志（2026-12-27，Asia/Shanghai）

> 所有正式实验都在租用的单台云端实例上完成（Ubuntu 22.04.5；40 vCPU Intel Xeon Platinum 8163，20 核/40 线程；152 GiB；1×Tesla T4 15360 MiB；CUDA 12.8 / driver 580.196.07）。本机只做代码编辑、数据/结果文件传输与报告排版；正式数据没有在本机复测。实例在数据取回后由用户释放；连接凭据未写入仓库。
>
> 时间来自终端输出与 HPCG 报告文件名，精确到分钟；实验均在 12:15–13:00 左右完成。

## 1. 环境与数据准备

| 时间 | 操作 | 结果/证据 |
|---|---|---|
| 12:15–12:16 | SSH 检查服务器：`lscpu`, `free -h`, `nvidia-smi`, `nvcc --version`, `g++ --version` | 环境原文：`results/raw/env/environment.txt` |
| 12:17 | 上传 `spmv_opt/`；`python3 -m venv`、安装 numpy/scipy/matplotlib/pandas | venv 创建成功；系统镜像初始无 numpy |
| 12:18 | 云端运行 `prepare_synthetic.py --n 250000 --avg 4,8,16,32,64,128 --seed 20261227` | 6 个矩阵；manifest：`results/raw/manifests/manifest_synthetic.json` |
| 12:18 | 云端运行 `prepare_real.py` 下载 7 个 SuiteSparse 矩阵 | URL/哈希：`manifest_real.json`；日志 `results/raw/prep_real.log` |
| 12:19 | `cmake -S spmv_opt -B build ... && cmake --build`；`./test_spmv` | `ALL TESTS PASSED (AVX-512)` |
| 12:20 | CPU 冒烟测试（13 矩阵×全部 CPU kernel，平均 5 次） | 正确性 relL2 ≤ 2.3e-16；发现小矩阵被 OpenMP 线程启动/绑定开销主导 → 正式实验用大矩阵和 40 线程 |
| 12:20 | 线程伸缩测试（avg64：1,2,4,8,16,20,24,32,40） | 最终目录 `results/raw/threads_avg64/` |

## 2. 第一轮完整矩阵测试

| 时间 | 操作 | 结果/证据 |
|---|---|---|
| 12:20–12:22 | CPU `spmv_bench`：6 合成 + 7 真实，9 个 CPU kernel，40 线程，warmup 3、reps 10 | `results/raw/cpu_r1/*.csv`；共 117 行（13×9） |
| 12:21–12:23 | GPU `spmv_bench_gpu`：5 个 CUDA kernel，warmup3、reps10 | 首轮未锁频，观察到 3 轮之间波动大（见 §5 时钟修正） |
| 12:22–12:24 | 构建 HPCG 上游（OpenMP，无 MPI，`-O3 -march=native`）并运行 64³ | `hpcg64_base.txt`：VALID；Raw SpMV=18.5458 GFLOP/s；Total=10.0773 s；rating=1.3944 |
| 12:24 | 临时 4 路标量累加 `ComputeSPMV` 集成（非最终） | `hpcg64_unroll4apt.txt`：Raw SpMV=18.6406，rating=1.3917（差异在噪声内，未采用） |
| 12:25–12:40 | STREAM Triad（CPU/GPU）与线程伸缩分析 | `results/raw/env/stream.txt`：CPU 98.66 GB/s（40 线程）；GPU 225.21 GB/s（20 reps） |

## 3. 第三轮以前的补充

| 时间 | 操作 | 结果/证据 |
|---|---|---|
| 12:42 | 在临时 HPCG 副本中启用 `WriteProblem` 导出 64³ `A.dat` | 6,859,000 行，261,529,000 字节（只存哈希，不提交原文件） |
| 12:42 | `convert_hpcg_dat.py` 转成 CSR | `data/real/hpcg_64cube_27pt.csr`；manifest_hpcg.json；nnz=6,859,000 |
| 12:43–12:44 | 用 HPCG 真实矩阵跑 CPU/GPU 全套（14 矩阵），补 CPU/GPU 3 轮重复 | 目录 `cpu_full`,`cpu_r2`,`cpu_r3`,`gpu_locked_r1..3`（注：锁频后的 GPU 轮才是最终数据） |
| 12:44 | 集成 AVX-512 ComputeSPMV 到 HPCG（临时） | 报 INVALID：HPCG `TestCG` 会临时缩放矩阵对角线；内存副本未同步；原始报告保留在 `results/raw/hpcg_reports/hpcg64_integrated_avx512_INVALID.txt` |
| 12:45–12:57 | 锁 T4 SM 时钟到 1590 MHz 后重测 3 轮 GPU | 结果波动明显下降；最终 `results/raw/gpu_r1..3` 即锁频轮（由 `gpu_locked_r1..3` 复制）；`env/gpu_clock_lock_note.txt`、`nvidia_smi_after_lock.txt` |
| 12:58 | 修复 HPCG 集成的对角线变更检测（快速采样 8 个对角元，变化时回退 reference） | `hpcg64_integrated_avx512_valid_but_slower.txt`：VALID，但 Raw SpMV=15.1226 vs 基线 18.5458；**不采用，作为负结果/局限写入报告** |
| 12:59 | 补 HPCG 矩阵 CPU 线程伸缩（1..40） | `results/raw/threads_hpcg/` |
| 13:00 左右 | 打包全部结果并下载到本机；用户释放实例 | `cloud_artifacts_v4.tar.gz`（之后被复制到资料仓库 `results/raw/`） |

## 4. 复现入口与原始结果命名

- 核心仓库脚本文档：`spmv_opt/README.md`，批量复现脚本 `spmv_opt/scripts/run_suite.sh`。
- 最终用于报告的原始结果：
  - CPU：`results/raw/cpu_r1/`, `cpu_r2/`, `cpu_r3/`（各 14 个矩阵 = 6 合成 + 7 SuiteSparse + HPCG 64³；每个同名 CSV 含 9 个 kernel，旁边 `.log` 是控制台输出）
  - GPU：`results/raw/gpu_r1/`, `gpu_r2/`, `gpu_r3/`（锁频轮，每 CSV 5 个 kernel）
  - 线程伸缩：`results/raw/threads_avg64/`, `threads_hpcg/`
  - 环境/带宽/HPCG：`results/raw/env/`, `hpcg_reports/`
  - 哈希/参数：`results/raw/manifests/`
- **被丢弃的 f/kernel 结果**：第一轮未锁频 GPU（`cloud_artifacts_v4` 内的 `gpu_full/`, `gpu_r2/`,`gpu_r3/`）未复制进资料仓库；只用锁频轮。未锁频轮对比见本日志 §5，不进入报告 headline。`hpcg64_integrated_avx512_INVALID.txt` 保留为失败记录，报告不据此作性能结论。
- 最终汇总：`results/summary/*.csv`（`build_summary.py` 生成）；图片 `results/figures/*.png`（`make_figures.py` 生成）。

## 5. 关键修正记录

1. **OpenMP 小矩阵开销**：bcsstk14 (1806 行) 在 40 线程下 per-call 加入并行区开销，比单线程慢；所以正式对比用 n=250k 的受控矩阵和 64³ HPCG 矩阵，同时保留小真实矩阵仅作为大小/偏斜的边界样本。
2. **GPU 时钟波动**：首轮未锁频，avg64 的 subwarp16 三轮 GFLOP/s 约 32.4→26.6→24.1；于是执行 `nvidia-smi -lgc 1590,1590`，再测三轮，数值趋稳（31.71/31.74/33.34；多数 kernel CV≈1–3%）。未锁频轮不用于结论。
3. **HPCG 对角线**：HPCG `TestCG` 会修改矩阵对角线做收敛测试；静态副本会产生 INVALID。加入 8 个采样对角元的 O(1) 变更检测并回退参考实现后校验 PASSED；但集成 AVX-512 路径仍比 reference 慢，因此不宣称应用级加速。
4. **`gbps_compulsory` 口径**：分母只算矩阵值、列索引、行指针与 y（不含 x），所以它会高于“含 x 的全流量”；报告明确说明 x 在多数工作负载可驻留 L2/L3，Roofline 结论按此口径表述。

## 6. 2026-12-28：实例重启后的补充验证（session B）

用户重新打开同一 IP 的实例后（系统盘/数据仍保留：`/root/spmv`、`/root/hpcg_*` 均存在），在 CPU/GPU 温度与负载已稳定后补做以下实验；所有新 raw 都来自本次 session B，和 12-27 的 session A 绝对值不混用。

| 时间（约） | 操作 | 结果/证据 |
|---|---|---|
| 16:48 | 实例启动；检查目录/GPU/CPU 与之前一致（T4 15360MiB、40 线程） | CPU 初始几分钟较慢（MG 12.9s vs 稳定后 9.67s），等待并复测后才用于比较；GPU 重新 `nvidia-smi -lgc 1590,1590` |
| 16:49–16:54 | 诊断 HPCG 集成：验证 `omp_get_max_threads()`=40；在 `OptimizeProblem` 中对每行列索引排序后重测（仍 13.5 GFLOP/s）；改用 `csr_spmv_scalar_omp` 重测（13.5 GFLOP/s）；再与同 session 的 baseline（raw SpMV 16.49、rating 1.429）比较 → 集成仍慢约 18%，非线程数 bug；不采用 | `hpcg_runs/integ64_sorted*`、`hpcg_runs/base64_now*`（新日志暂未纳入最终材料；报告维持 12-27 的 VALID/较慢证据） |
| 16:55 | `apt-get install linux-tools-5.15.0-198-generic`；`perf_event_paranoid` 从 4 调到 1；`perf stat -e cycles,instructions,cache-misses` 全部返回 `<not supported>`，仅 task-clock 可用 → CPU vPMU 未暴露 | 不将 CPU 模型冒充计数器；GPU 改用 NCU |
| 16:55–16:56 | 使用 `/usr/local/cuda/bin/ncu` 2025.1.1.0 对 14 个最佳 GPU kernel 采 DRAM/峰值/L2/SM 指标 | `results/ncu_metrics.csv`, `results/ncu_metrics_wide.csv`; HPCG DRAM 286.2GB/s、91.3%峰值；web-Google 5.05× compulsory |
| 16:56–16:58 | 新增 `cuda/bench_cusparse.cu`（CUDA12.8 generic `cusparseSpMV`, default alg；col_idx 转 int64 以满足 API）并编译；跑 14 矩阵×3 轮；同时重跑 own GPU 14 矩阵×3 轮（`gpu_20261228_r*`）作同 session 对照 | 14/14 我方最佳胜 cuSPARSE default，geomean1.42×，范围1.02–2.51×；HPCG34.17 vs26.21；own avg64 31.36 vs25.40 |
| 16:57–16:58 | 新增 `scripts/prepare_skew.py`：固定 n=250k、nnz=16M、mean64，lognormal σ=0/0.5/1.0/1.5 行长度；exact rng.choice 无重复 | 4 矩阵，max=64/469/3394/10266，p99=64/182/397/678；manifest_skew.json |
| 16:58–16:59 | 生成固定总 nnz=2M 的 6 个 (n,avg) 控制矩阵（n=500k…15.6k；`prepare_synthetic.py` 输出 manifest 合并修复） | 6 矩阵均 2,000,000 nnz；manifest_same_nnz.json |
| 16:59–17:02 | 对 10 个新矩阵跑 CPU/GPU 全部 kernel，3 轮×10 次计时 | `results/{same_nnz,skew}_{cpu,gpu}_r1..3`；CPU best 8.43→39.40（固定 nnz），skew CPU 9.51→9.04、GPU34.11→31.64、subwarp4 26.7→19.2 |
| 17:02–17:05 | 打包/下载 `supp_artifacts.tar.gz`；本地 `analysis/build_supplement.py`、`make_supp_figures.py` 生成 summary; `make_figures.py` 修正 compulsory 常数笔误后重生成旧图；报告 builder 增 4.8 节（初版 24 页，3 新图/4 新表；后在 §7 再补 oneMKL 至 26 页） | `results/summary/ncu_roofline.csv`、`gpu_vs_cusparse.csv`、`supp_controlled*.csv`；`fig_controlled/fig_ncu/fig_cusparse`；报告 `项目报告_...pdf` 24 页 |

**口径**：session B 的 `gpu_20261228_r*` / `cusparse_r*` / `same_nnz_*` / `skew_*` 都保存在 `results/raw`；session A 的 `gpu_r1..3` 主结果保持不变。NCU 的 replay 时长只用于计数字节与 `% peak`，不替换 benchmark 的 median FLOPS。

## 7. 2026-12-28 17:10–17:15：CPU oneMKL 外部基线（session B 续）

- 在 `/root/spmv/venv` 安装 PyPI 的 `mkl/mkl-include/mkl-devel`（oneMKL 2026.3 Build 20261215）；新增 `bench/bench_mkl.cpp`，用 `g++ -O3 -march=native -fopenmp` 编译，调用 `mkl_sparse_d_create_csr` → `mkl_sparse_set_mv_hint(...,1000)` → `mkl_sparse_optimize` → 计时 `mkl_sparse_d_mv`；row_ptr 转成 MKL_INT(int32)，col_idx 原样 int32；`mkl_set_num_threads(40)` 且环境 `OMP_NUM_THREADS=40 MKL_NUM_THREADS=40`。
- 同一 session B 下重跑我方 CPU suite（`cpu_20261228_r1..3`，14 矩阵×9 kernel×3 轮），再跑 oneMKL（`mkl_r1..3`，14 矩阵×3 轮，每轮 3warmup+10计时）；汇总 `analysis/build_supplement.py` 新增 `cpu_vs_mkl.csv`、`mkl_summary.csv`、`cpu_20261228_summary.csv`；新图 `fig_mkl.png`（Fig.4-9）。
- 结果：我方 CPU best 在 12/14 胜出、几何平均 1.185×；但 **HPCG 64³ oneMKL 36.23 vs 我方 19.66 GFLOP/s（0.54×）**，email-Eu-core 6.84 vs6.22（0.91×）。因此报告把 oneMKL 列为外部基线并如实写：规则结构化 HPCG 矩阵上 vendor 库明显更强，不能声称全面超过厂商库。这是 session B 的公平同场比较；不替换主表 session A 的 numbers。

- 17:15–17:25：另做临时 oneMKL-in-HPCG 集成（`/root/hpcg_mkl`，从带 TestCG 对角回退的集成副本复制）：`OptimizeProblem` 创建 `mkl_sparse_d_create_csr` handle（hint+optimize在计时外），`ComputeSPMV` 调 `mkl_sparse_d_mv`。HPCG VALID，raw SpMV 0.115468 s /18.177 GFLOP/s vs reference 0.127237 s /16.496（约+10%）；但 DDOT 0.31353 s vs0.02032（约15×慢），WAXPBY0.0196 vs0.0138，Total10.2109 vs9.82935、rating1.37085 vs1.42909 →整体更差。试 `MKL_THREADING_LAYER=GNU`、`MKL_WAIT_POLICY=PASSIVE`、`KMP_BLOCKTIME=0`、移除全局 `mkl_set_num_threads`，DDOT仍0.31–0.35s。结论是线程层冲突；该集成不进入核心仓库，报告4.8.4与 `docs/HPCG_integration.md` §4 如实声明为负结果。


## 8. 2026-12-28 17:48–18:10：两节点 OpenMPI 4.1.2 HPCG 强/弱扩展

- 用户提供第二台同规格节点 8.156.37.41；旧节点 8.156.74.104 仍在线。两台各自 40 vCPU / 152 GiB / T4，处同一 VPC：新 172.25.60.236、旧 172.25.60.235。
- 在两台安装 `openmpi-bin libopenmpi-dev`（Open MPI 4.1.2）；新节点生成 ed25519 密钥，公开钥写入两机 `/root/.ssh/authorized_keys`；用私网 IP 做 SSH/MPI（公网 IP + hostfile 的初次启动出现 Open MPI peer 警告并挂起，改为同 VPC 私网 + `--mca btl_tcp_if_include eth0 --mca oob_tcp_if_include eth0` 后正常）。
- 两机均用 `/root/hpcg_work`（上游 commit 114602d）以 `-DHPCG_ENABLE_MPI=ON -DHPCG_ENABLE_OPENMP=ON -DHPCG_ENABLE_CONTIGUOUS_ARRAYS=ON -DCMAKE_CXX_FLAGS='-O3 -march=native -I/usr/lib/x86_64-linux-gnu/openmpi/include -I/usr/lib/x86_64-linux-gnu/openmpi/include/openmpi'` 构建 MPI 版 `xhpcg`（注意 HPCG 旧 CMake 只 link MPI libraries、没有 target include，需要手动加 include path）。
- 运行：`mpirun --allow-run-as-root --hostfile hosts_private.txt --mca btl_tcp_if_include eth0 --mca oob_tcp_if_include eth0 -np 2 --bind-to none --wdir ... -x OMP_NUM_THREADS=<20|40> -x OMP_PROC_BIND=close -x OMP_PLACES=cores -x OMP_WAIT_POLICY=active /root/hpcg_mpi_build/xhpcg`。
- 强扩展：`hpcg.dat` 的每 rank 局部网格写 `32 64 64`（npx=2 ⇒ 全局 64×64×64，与单节点基线同工作量）；弱扩展：局部 `64 64 64`（全局 128×64×64，每节点局部工作量与单节点相同）。单节点基线另外在同 session 旧节点运行：20 threads rating 1.60129、40 threads 1.41998。
- HPCG MPI 结果：强 2×20 = rating 3.1611（1.974×, 98.7%）；强 2×40 = 2.75116（1.937×, 96.9%）；弱 2×20 =3.03194（1.893×,94.7%）；弱 2×40=2.66363（1.876×,93.8%）。全部 VALID。原始 6 份报告在 `results/raw/hpcg_mpi/`，解析脚本 `analysis/build_mpi_summary.py` → `results/summary/mpi_scaling.csv`，图 `fig_mpi_scaling.png`，报告 4.8.5/表 4-10/图 4-10。
- 观察：20 threads/node 在两节点强/弱扩展均优于 40 threads/node（3.161>2.751、3.032>2.664），SMT 对 HPCG 64³ 的 MG/Smoother 无益；MPI 强/弱扩展效率 93.8–98.7%。当时尚未做 multi-GPU（后在 §10 补两块 T4 的数据并行 SpMV 强扩展；x 复制）；仍未做 >2节点、GPU+MPI HPCG 混合。


## 9. 2026-12-28 18:20：run_suite.sh 端到端烟雾验证

- 在旧节点（保留了 session A 的 data/ 与 venv）把 `spmv_opt/` 的最终脚本上传后，执行 `bash spmv_opt/scripts/run_suite.sh cpu 40 1`（1 轮，每矩阵 3warmup+10计时，40 线程），`timeout 300s` 内成功结束。脚本重新 configure/build `/root/spmv/build_spmv`，然后按 `data/synthetic/*.csr` 与 `data/real/*.csr` 对 14 个矩阵生成 `results/cpu_r1/<name>.csv` 与 `.log` 共 28 个文件，退出码 0（RUN_SUITE_OK）。
- 这验证了 `run_suite.sh` 的 shell 语法、路径、构建、遍历和 CSV/log 写出可以端到端运行；之前只有脚本审阅、没有实跑的这种可复现性缺口已补。日志保存在 `results/raw/validation/run_suite_cpu_40_1_round1.log`。该烟雾测试只做 1 轮，报告主结果仍用 session A 的 3 轮数据；未用它替代主表。 另以 `nvidia-smi -lgc 1590,1590` 后执行 `bash spmv_opt/scripts/run_suite.sh gpu 1`（同样 1 轮、14 矩阵、5 个 CUDA kernel）也 RUN_SUITE_GPU_OK 并生成 28 个文件；日志 `results/raw/validation/run_suite_gpu_40threads_round1.log`。脚本的 CPU 与 GPU 两条分支均实际跑通。


## 10. 2026-12-28 18:25–18:48：两节点 × 两块 Tesla T4 数据并行 SpMV 强扩展

- 在旧节点 `/root/spmv` 用 `make_gpu_partitions.py` 把 4 个矩阵按等 nnz 行块切成 `part0/part1`（`hpcg_64cube_27pt`、`syn_n250000_avg64`、`syn_n250000_avg128`、`web-Google`；nnz 差≤0.0012%）；把 `spmv_opt`、`build_gpu` 与 700MB 分区文件从旧节点拷到新节点 `/root/spmv`（两机各一卡T4，同 VPC）。
- 单 GPU 对照：旧节点 `nvidia-smi -lgc 1590,1590`，`spmv_bench_gpu` 对完整矩阵、每个矩阵单GPU最佳 kernel，`--reps 10 --warmup 3`，结果 `results/multigpu_single/<ds>.csv`（下载到 `results/raw/multigpu/single/`）。
- 双 GPU：从新节点 `mpirun --allow-run-as-root --hostfile hosts_private.txt -np 2 --bind-to none -x MPI_DS=$ds -x MPI_KER=$ker /bin/bash -c '... spmv_bench_gpu /root/spmv/data/partition/${MPI_DS}.part${OMPI_COMM_WORLD_RANK}.csr --out /tmp/... --reps 10 --warmup 3 --kernels $MPI_KER'`；两 rank 同时算各自等 nnz 行块、同一 x 生成规则（x 完整复制）、y 本地，计时内无通信。新节点同样把SM clock锁1590。
- 结果（单GPU→双GPU aggregate GFLOP/s，速度和效率）：HPCG 34.150→67.014（1.962×，98.1%）；avg64 33.387→65.911（1.974×，98.7%）；avg128 36.130→71.846（1.989×，99.4%）；web-Google 7.808→15.501（1.985×，99.3%）；两rank local time差≤0.243%，rel_l2≤3.36e-16。原始 CSV 在 `results/raw/multigpu/{single,part0,part1}/`（由两节点 `/tmp/<ds>.part<rank>.gpu.csv` 收集），`manifest_partitions.json`，汇总 `results/summary/multigpu_scaling.csv`，`analysis/build_multigpu_summary.py`、图 `fig_multigpu.png`，报告4.8.6/表4-11/图4-11。
- 范围限定：x 全向量复制、没有计时内 Allgather/Halo；是行分区数据并行 SpMV kernel 强扩展，不是完整 x 分布式 multi-GPU solver，也没有把多GPU接入HPCG；报告4.8.6/README/`docs/MULTIGPU_SPMV_SCALING.md`均写明。


## 11. 2027-01-01：报告排版字体复核

- 重读模板与第8讲 p.68–70，检查封面/六章/图表/颜色/段落。发现并修正：
  1. 封面“提交日期：2026-12-27”与 4.8 补充（12-28）不一致 → 改为“报告日期：2026-12-28”。
  2. Word 的 Heading 1–3 样式残留主题字体属性（majorHAnsi/majorEastAsia），PDF 中一级标题出现 MS-Gothic/NotoSansSC-Bold/Calibri-Bold 混排 → 从 rFonts 删除 theme 属性，统一 eastAsia=SimHei、ascii/hAnsi=Times New Roman；六个一级标题现在全部 SimHei 16pt。
  3. 二级标题原用 Normal+宋体；改为 SimHei/Times New Roman Bold 13pt 深蓝 #1F4E79，与一级标题字族一致。
  4. 报告中 −/∈/⇒ 回退成 SegoeUI/OpenSymbol → 换成 ASCII -/“取”/→；最终 PDF 字体使用统计仅 TimesNewRomanPSMT/Bold、SimSun、SimHei。
  5. README 旧“6 张报告图”、analysis 列表、3-commit 示例与字节模型措辞修正；requirements.md 进阶范围/预热带宽/补充验证修正；design_decisions 增加 16–22 条。
- 最终 PDF 29 页，fitz 检查无文本/图越过页边（阈值 x<20、x>575.3、y<15、y>811.9）；15 表、12 图、六 Heading1、无“提示：”/“**”/反引号；最终哈希见 final_check。
- 交付物只改 DOCX/PDF/文档，不改实验数值；机器保持释放。

## 12. 2027-01-01：按学习通实际提交页模板重写答题框

- 用户贴回的提交页明确要求答题框按模板逐段填写：【一、队员信息】、【二、仓库信息】、【三、报告正文】；正文必须按 1.背景与选题…6.AI 使用说明六节，并说明教师 AI 辅助评阅、无答辩。
- 旧 `submission/学习通答题框.txt` 只有“字段：值”的短答案（无三段结构、无六节正文），不符合该提交页模板 → 已重写为完整段式约 4800 字答案，含题目/人员、四 URL、六节正文（14 数据集、9 CPU/5 GPU kernel、Roofline、真实结果/负结果、两节点限定、AI 使用验证）。
- 同步复制到用户提交文件夹 `期末项目/提交_谢长君_2024141530011/01_学习通答题框.txt`；提交说明注明 PPT 非必需（无答辩）。报告附录核心 commit 旧列表 2 条 → 4 条，重新生成 PDF，更新 final_check 哈希。
- 提交动作仍由用户在学习通点击；提交页显示“未提交”、截止 2027-01-02 23:59。


## 13. 2027-01-01：作者分工与压缩版答题框

- 用户指出上一版 AI 使用说明只写 AI/授权角色，低估了本人实际工作；经用户确认，本人在六个环节实际参与：选题与调研、环境与数据、代码与脚本、运行与复算、报告与 PPT、审核与提交。已同步写入报告 6.1 与答题框第 6 节：既保留 AI 辅助的真实披露，也明确本人的实际参与和最终责任。
- 用户要求答题框压缩到 2500–3000 字符：最终 `submission/学习通答题框.txt` 为 **2988 字符**，保留【一】【二】【三】模板、六节小标题与关键结果；完整数据、论证、图表在 29 页 PDF 附件与非必需备份 PPT 中。§12 的“约4800字”是压缩前的字数，已被本条取代。
- 提交 folder 清理为只剩 `学习通答题框.txt` 和 `项目报告_谢长君_2024141530011.pdf` 两个必需文件；docx/pptx/data_sources/说明/checksum 已移到 `备用附件_无需上传_谢长君_2024141530011`。同步更新报告、final_check 哈希（29 页/15 表/12 图不变）。

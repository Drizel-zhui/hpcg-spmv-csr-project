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

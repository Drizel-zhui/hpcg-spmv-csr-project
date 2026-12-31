# 讨论与设计决策记录

本文件是单人队的连续讨论/决策日志（2026-12-27；2026-12-28 追加见文末），用于说明“为什么是这个系统方案”，而不是只列出最终结果。所有决策都可以在 commit、实验日志和原始 CSV 中核对。

| 序号 | 问题/备选 | 决策与理由 |
|---:|---|---|
| 1 | 选哪类课程题目 | 选第五类 **SpMV / CSR**：它有真实上游 HPCG、真实矩阵和明确瓶颈；而且可同时做 CPU 向量化/多线程、GPU、Roofline，工作量与“进阶版”匹配。没有为追新而选模型推理等与 SpMV 无关的方向。 |
| 2 | 上游用什么 | 用官方 **hpcg-benchmark/hpcg**（BSD-3-Clause），fork 后分支 `feature/csr-spmv-optimization`。不新建一个玩具仓库冒充上游；PR 的改动是可选的 `spmv_opt/` 模块，默认构建路径不变。 |
| 3 | 在哪里跑 | 用户明确不想在本机做实验，最终均在租用的单台 40 vCPU + T4 实例上跑；本机只做编辑/传文件/排版。实例开始计时后优先跑了能形成报告主结论的矩阵。 |
| 4 | 基线是什么 | CPU：单线程 `csr_scalar`（教材式 CSR 行循环）；GPU：`gpu_thread_per_row`。这两个都是“能工作但没优化”的自然实现，不拿弱化到不能用的基线刷倍数。 |
| 5 | 稀疏度如何变 | 自建 6 个 n=250,000、mean nnz/row=4…128 的受控合成矩阵（同一 seed、值域、n），再辅以 7 个 SuiteSparse 真实矩阵与 HPCG 64³，避免只测“好看的”分布。 |
| 6 | CPU 优化路径 | scalar → OpenMP (static/dynamic) → AVX-512 gather (单/多线程) → SELL-C 分块重排（C=8/16/32）。保留全部变体的实测结果，而不只保留最快的那个。 |
| 7 | 是否加 Intrinsics | 明确使用 `_mm512_i32gather_pd`，因为随机列索引不适合靠编译器自动向量化；实测也表明 gather 在部分小/不规则矩阵上会比 scalar 慢，因此报告口径采用“按矩阵选最佳 kernel”，并标注单线程 AVX-512 的负结果。 |
| 8 | 是否做 SELL-C | 做了；对均匀随机矩阵 slower（填充+重排破坏局部性），HPCG 27-point 与 scalar OMP 接近但不胜出。保留为“负结果”，不能只因为名字高级就声称有效。 |
| 9 | GPU kernel 选择 | thread-per-row → warp-32 → subwarp G=4/8/16。用 `__shfl_down_sync(mask,...)` 在组内归约、`__ldg` 只读缓存；不改变 CSR 格式。测到对 skew 的 email-Eu-core，G=16 最好；对 avg4 G=4 最好：证实 G 不能写死。 |
| 10 | GPU 测量稳定性 | 第一轮未锁频，同一 kernel 三轮差异可到 50%；用 `nvidia-smi -lgc 1590,1590` 固定 SM 时钟后再测 3 轮，总体波动降至 ~1–3%。未锁频轮不进 headline。 |
| 11 | 计时口径 | CPU `std::chrono::steady_clock`，GPU CUDA events；3 次 warmup + 10 次计时/轮，做 3 轮独立进程（或独立 suite）。取轮内中位数→三轮中位数；同时报轮间 CV。 |
| 12 | bytes 口径 | 使用 compulsory bytes=12nnz+8(n+1)+8n，不含 x（x 多可驻留缓存，含它会把缓存复用算成流量）；另提供 `gbps_compulsory` 列。Roofline 的 AI=2nnz/bytes；同时明确其局限。 |
| 13 | 是否把 HPCG 集成算成功 | 做了临时集成，先 INVALID（`TestCG` 对角元被改），修复后 VALID 但 raw SpMV 15.12 < reference 18.55，且整体 rating 从 1.3944 到 1.3892。因此**不把它算优化成果**，核心仓库不带集成补丁，报告作为负结果和 Amdahl 局限。 |
| 14 | Roofline 参考线 | 用同一机器的 STREAM Triad 实测（CPU 98.66 GB/s、T4 225.21 GB/s），不拿厂商峰值代替实测；同时报告 T4 320 GB/s datasheet 与 225 实测之间仍有差距。少量点高于经验线用缓存复用/测量口径解释，不掩盖。 |
| 15 | 报告与展示 | 报告按模板六章，先表后图再原因；PPT 只做 11 页答辩概括；原始 CSV/log 全留资料仓库，报告中的每个数字可追溯到 summary/raw。 |

## 需要强调的取舍

- **不是**“GPU 一定比 CPU 快很多”：email-Eu-core 只有 1.01×；小矩阵/高度不规则 graph 上 GPU 的线程调度/归约/访存开销明显。我们在结论里写边界，而不是只展示最好 case。
- **不是**“SELL-C 必然更好”：在这 14 个带内排序的矩阵上大部分不敌 scalar OMP/AVX-512；保留为实测负结果。
- **不是**“独立 microbenchmark 的 GFLOP/s 直接等于 HPCG 应用加速”：HPCG baseline SpMV 只占 1.12% 时间，MG 占 98.55%；应用级需要另一个量级的工程。报告的主指标始终是 SpMV kernel 的吞吐/带宽/加速比。


## 2026-12-28 / 2027-01-01 追加：面对质疑逐项补证

| 序号 | 问题/质疑 | 决策与理由 |
|---:|---|---|
| 16 | 稀疏度扫描混淆了总工作集 | 不辩解，新增 6 个固定总 nnz=2M 的 (n,avg) 矩阵与 4 个固定 n/nnz 的 lognormal σ 矩阵；控制变量实验成为 4.8.1，不替换主表。 |
| 17 | Roofline 的 compulsory 字节只是假设 | 用 Nsight Compute 对 14 个最佳 GPU kernel 实测 DRAM 字节（为 compulsory 的 1.40–5.05×）；HPCG DRAM 286.2 GB/s=91.3% T4 峰值；同时承认 CPU vPMU 不可用，不用伪造计数器。 |
| 18 | 只和自写基线比会刷数 | 补 cuSPARSE/oneMKL 两个外部基线，并且把不利事实写入报告：GPU 14/14 胜 cuSPARSE default（1.42×），但 CPU HPCG 64³ 19.66 vs oneMKL 36.23（0.54×）；oneMKL 直接接入 HPCG 因线程层冲突使 DDOT 约 15×慢、整体 rating 变差，保留为负结果而不宣传。 |
| 19 | 只有单节点不够 | 用用户提供的第二台同规格节点实现两节点 OpenMPI HPCG 强/弱扩展（20/40 threads/node，全部 VALID；强 1.974×/1.937×，弱 1.893×/1.876×）。注意 HPCG 的 `hpcg.dat` 是每 rank 局部网格，强扩展要把局部 nx 32→全局 64³；公开写清楚该口径。 |
| 20 | 没有任何跨 GPU 实验 | 补两节点×双 T4 的等 nnz 行分块 SpMV 强扩展：4 个矩阵 aggregate 1.962–1.989×、效率 98.1–99.4%；明确局限为 x 全向量复制、无计时内 Allgather/Halo，不把它说成完整多 GPU 求解器，也不假装已接入 HPCG。 |
| 21 | 文档/脚本是否真的能用 | 旧节点实际跑通 `run_suite.sh cpu 40 1` 与 `run_suite.sh gpu 1`（各 14 矩阵、28 个输出文件；CPU/GPU 两分支均成功），保存原始日志；同时修 README 中旧的“6 张图”、旧 commit 示例和 date，补齐 MPI/multiGPU 复现文档与 final_check。 |
| 22 | 报告与模板/最新数据不一致 | 2027-01-01 逐项重读第 8 讲 p.68–70 与模板：固定六章、无提示残留；封面“提交日期 12-27”与补充实验日期矛盾，改为“报告日期 2026-12-28”；最终核对哈希/页数/表图数（29 页、15 表、12 图）与 GitHub 实际 HEAD/PR 状态。 |

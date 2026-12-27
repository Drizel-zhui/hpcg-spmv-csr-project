# HPCG 集成尝试：为什么没有把“更快的 kernel”直接算成 HPCG 加速

真实需求不仅是“写一个独立 benchmark”，还要问：把优化接到 HPCG 的 `ComputeSPMV` 上，应用会不会变快？我们做了两轮临时集成（只在 `materials` 记录，未进入核心仓库的最终提交）。

## 1. 第一次：4 路标量累加（不采用）

把 `src/ComputeSPMV.cpp` 的参考行循环改成 4 个独立累加器（保持原始 jagged 数据结构、MPI Halo 与 OpenMP 行为）：

- 64³ baseline：Raw SpMV 18.5458 GFLOP/s，HPCG rating 1.39440
- 4 路累加：Raw SpMV 18.6406 GFLOP/s，rating 1.39170
- SpMV 时间 0.113171 → 0.112596 s（约 0.5%，在 3 轮波动内）；总时间 10.0773 → 10.0994 s（噪声）
- 结论：**不足以作为一个优化成果**。原始参考行循环在 40 线程下已经是带宽受限；额外累加器没有显露 FMA 延迟，HPCG 的总体 rating 又主要受 MG 支配。

原始报告：`results/raw/hpcg_reports/hpcg64_unroll4apt.txt`。

## 2. 第二次：把 `spmv_opt::csr_spmv_avx512_omp` 接到 `ComputeSPMV`

临时做法：`OptimizeProblem` 将 HPCG 的局部行压成紧凑 CSR（存 `A.optimizationData`），`ComputeSPMV` 调 `spmv_opt::csr_spmv_avx512_omp`；MPI 下仍先 `ExchangeHalo`，不修改 `ComputeSPMV_ref` 基线。

### 2.1 第一版：INVALID

第一版没有考虑 HPCG 的 `TestCG`：它为了测谱收敛，会**就地放大矩阵对角线**（`ReplaceMatrixDiagonal`），然后恢复。`A.optimizationData` 里的 CSR 是 `OptimizeProblem` 时的副本，仍用旧对角线，收敛测试得不到预期迭代数（Unpreconditioned max 50 vs expected 12），最终 `HPCG result is=INVALID`。

- 报告：`results/raw/hpcg_reports/hpcg64_integrated_avx512_INVALID.txt`
- 现象：SpMV 0.137723 s（15.2397 GFLOP/s），整体 INVALID。**不能算结果**。

### 2.2 修复：对角元变更时回退 reference

在优化数据结构里保存对角元快照；`ComputeSPMV` 每次检查 8 个均匀采样的对角元（O(1)，因为 HPCG `TestCG` 会缩放*所有*对角元）。不一致时回退 `ComputeSPMV_ref`，测试恢复后再走优化路径。

- 第二次结果：`Spectral Convergence Tests::Result=PASSED`；最终 **VALID**，rating 1.38922。
- 但 raw SpMV=15.1226 GFLOP/s、SpMV 时间 0.138789 s，而 reference 18.5458 GFLOP/s、0.113171 s。
- 我们独立在导出的 64³ CSR 上跑 `spmv_opt`：CPU 可到 22.26 GFLOP/s（见报告第 4 章）。所以差距不是 kernel 本身在孤立状态下慢，而是**HPCG 实际调用序列中的冷缓存、线程绑定/OpenMP 嵌套环境、预取与内存状态**；也说明把微基准吞吐直接当应用加速比会高估。

原始报告：`results/raw/hpcg_reports/hpcg64_integrated_avx512_valid_but_slower.txt`。

## 3. 最终处理与可复现性

- **核心仓库不提交以上集成补丁**（只在资料仓库留报告与说明）；核心仓库保持上游参考实现原样，新增的是独立的 `spmv_opt` 模块。
- 报告中把以上称为“负结果/局限”：应用级 HPCG rating 的瓶颈主要在 MG，仅优化 SpMV 的 Amdahl 上限也约 1.1%（SpMV 占 baseline 时间 1.12%）；即使 kernel 提速 100×，整体最多提升 ~1.1%。这比编一个“整体加速×倍”的结论更诚实。
- 若后续要真正改 HPCG，需要同时：
  1. 处理验证期间的矩阵修改（我们已找到 `TestCG` 这一个具体例子）；
  2. 保持 MPI Halo 语义，测试多进程；
  3. 优化 `ComputeMG`（含 smoother）而不是仅 SpMV；
  4. 在每个平台的实际 HPCG 工作负载上跑三轮并报告整体 rating。

相关日志：`results/raw/hpcg_reports/hpcg64_base.txt`, `hpcg64_unroll4apt.txt`, `hpcg64_integrated_avx512_INVALID.txt`, `hpcg64_integrated_avx512_valid_but_slower.txt`。

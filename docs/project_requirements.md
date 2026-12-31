# 课程要求对照（来源：第8讲-最终版.pdf p.61–70 与项目报告模板）

> 说明：课程 PDF 没有单独的“验收”页；以下按 p.68 的“提交物与评分”以及报告模板的要求理解。
> 本项目按单人队完成（系数 1.0；1–3 人/组，可独立）。

## 1. 选题

- 项目目标：**“把真实需求转化为架构方案并建模仿真”**（p.62）。
- 从五类题目中选**题目（五）SpMV / CSR**（p.63–67）：
  > 稀疏矩阵乘是 HPCG 的核心核之一。任务：**CSR / 向量化 / 多线程优化，测不同稀疏度下的带宽与 Roofline**。
- 我们使用 HPCG 官方仓库作为真实上游，以 HPCG 的 27-point 3D 稀疏矩阵、SuiteSparse 真实图/工程矩阵和受控稀疏度合成矩阵作为输入；不是脱离真实工作负载的 toy benchmark。
- 单人队；基础版=单机 CPU；进阶部分首先是单机 40 vCPU + 1×Tesla T4 的 GPU 扩展；2026-12-28 又在两台同规格云节点上补了两节点 MPI HPCG 强/弱扩展（4.8.5）与两节点×双 T4 行分区数据并行 SpMV（4.8.6；x 复制、无 Halo 的限定结果）。p.62 允许进阶版使用自带机器/多机。

## 2. 提交物（p.68、p.69）

| 要求 | 本项目 |
|---|---|
| 核心仓库：fork 上游；代码/实验/复现脚本；全部改动 commit；最终向上游 PR | `https://github.com/Drizel-zhui/hpcg`（fork），分支 `feature/csr-spmv-optimization`，新增 `spmv_opt/` 模块；向上游 `hpcg-benchmark/hpcg` 提 PR（见资料仓库 README 的最终 URL） |
| 资料仓库：文档、资料、PPT、讨论记录、来源、实验日志 | `https://github.com/Drizel-zhui/hpcg-spmv-csr-project`，含本目录、原始 CSV、manifest、图表、报告、答辩 PPT、实验日志 |
| 项目报告 PDF；报告固定六章 | `report/项目报告_谢长君_2024141530011.pdf`（同名 .docx 可编辑）；六章完全按模板 |
| 原始数据/输入来源（出处、版本、许可） | `docs/data_sources.md`、`results/raw/manifests/*.json`；SuiteSparse 页面/许可；HPCG 版本/commit、许可；合成种子与 SHA-256 |
| 所有工作走 Git；不接受 zip/邮件；commit/PR 历史是参与度证据 | 核心/资料仓库均有分阶段 commits，作者名 `Drizel-zhui`；资料仓库提交日志可对照实验日志 |
| 三仓库一律 public | 上游仓库 public；fork 与资料仓库 public（详见提交核对清单） |

## 3. 评分权重（p.68）

| 维度 | 权重 | 本项目的对应证据 |
|---|---:|---|
| 优化效果 | 35% | `results/summary/headline.csv`：CPU 相对标量基线几何平均 15.46×（14 个工作负载）；GPU 相对 thread-per-row 基线几何平均 2.33×；HPCG 64³ 上 CPU 22.26 / GPU 34.14 GFLOP/s，约 1.20× / 1.84× HPCG raw reference。补充：GPU best 在 14/14 胜 cuSPARSE default（1.42×），CPU best 12/14 胜 oneMKL（1.185×，但 HPCG 0.54×）；两节点 HPCG 强/弱扩展 1.974×/1.893×；两节点×双 T4 SpMV 1.962–1.989×（x 复制限定） |
| 代码质量与可复现 | 30% | CMake 可选 CPU/GPU 构建；`test_spmv` 单元测试；CSV 字段固定；`run_suite.sh` 三轮复现（3 次预热+10 次计时/轮，2026-12-28 已实跑 CPU/GPU 两条分支）；全量 SHA-256 manifest；README/build/run 命令；汇总/报告/PPT 均由 analysis 脚本生成 |
| 项目报告 | 25% | 六章报告；数据表→图→原因分析；线程伸缩、稀疏度扫描、STREAM/Roofline、HPCG 实测；负结果和局限如实写出 |
| 提交规范 | 10% | GitHub 提交作者为本人账号；fork 上游而非新建；上游 PR；数据来源/许可；资料仓库提交日志与实验记录 |
| PR 被上游合并（加分） | +10% | 已提交 PR，是否合并由上游决定，报告如实写链接与状态 |

## 4. 报告模板要求（项目报告模板.docx）

- 固定六章：**一、背景与选题；二、方法与系统结构；三、实验设置；四、结果与分析；五、结论；六、AI 使用说明**。
- 各节灰色“提示”提交前删除；本报告已删除。
- 结果表列示例：配置 / 吞吐·延迟·耗时 / 相对基线加速比 / 备注；本报告使用该列结构并补充关键数据。
- 报告 PDF 是必需附件；PPT 为额外答辩材料（放在资料仓库 `slides/`）。
- 学习通答题框填写：题目编号与名称、组长姓名/学号、组员1/2（单人可—）、上游、核心、资料仓库、PR URL。
- AI 使用说明如实写（模板明确：如实填写不影响评分）。

## 5. 完成核对（交付前以仓库文件/URL 为准）

- [x] 上游 PR URL 写入报告和提交表
- [x] 三仓库 public / URL 可访问
- [x] 核心 commit 作者=本人，无 AI co-author
- [x] 报告 PDF 六章齐全、无“提示：”、图表编号与数据一致
- [x] 资料仓库 README 与实际目录一致
- [x] 学习通答题框答案文件 `submission/学习通答题框.txt`
- [x] 最终核对脚本/记录（见 `docs/final_check.md`）


## 6. 2027-01-01 最终复核

- 按第 8 讲 p.68–70 再次逐项核对：优化效果、代码质量与可复现、项目报告、提交规范（及未获得的上游合并加分）分别见本文件第 3 节；没有新的硬性提交物缺口。
- 实际查询：上游/核心/资料仓库均 public；核心分支 head `8822bb6…`（4 commits）；PR #89 `OPEN`、`MERGEABLE`、无 review/comment（合并加分未获得，如实不声称）；复核时资料仓库 head `d40d128…`；随后 2027-01-01 文档校订 commit 见 GitHub history 最新。
- 报告 29 页、六章固定、15 表、12 图、无模板提示残留；README 的图数/脚本/字节口径与 `results/`、`analysis/` 实际目录已重新对齐；报告封面的报告日期改为 2026-12-28（本轮补充实验日期，避免旧 12-27 与 4.8 矛盾）。
- 结论：课程要求的四类提交物（核心 fork+PR、资料仓库含文档/数据/PPT/讨论、报告 PDF、数据来源/许可）齐全；仍未实现的只是可选的工程扩展（x 分布式多 GPU、>2 节点、GPU 版 HPCG、CPU PMU 裸机计数），已在报告/README 明确写出，不作虚假声明。

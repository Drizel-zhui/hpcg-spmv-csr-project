# 最终提交核对记录（2027-01-01 最终复核）

本文件是提交前的核对，不以“计划”代替结果；URL/visibility/PR/commit 均通过 GitHub API 在实际提交后查询。2026-12-28 的补充验证已更新到核心代码、资料数据、报告（29 页）与答辩 PPT（11 页）；`run_suite.sh` 已做端到端 1 轮实跑验证。2027-01-01 对照第 8 讲 p.68–70 与报告模板完成最终复核（见 `project_requirements.md` §6），并重查 GitHub public/PR/HEAD。

## 1. 三仓库 public 与提交物

| 仓库 | 可见性 | 默认分支 | 本次相关 ref/状态 |
|---|---|---|---|
| 上游原始仓库 https://github.com/hpcg-benchmark/hpcg | public | master | baseline commit `114602d458d1034faa52b71e4c15aba9b3a17698`（HPCG 3.1 HEAD） |
| 核心仓库（fork）https://github.com/Drizel-zhui/hpcg | public；`fork=true` | master | 分支 `feature/csr-spmv-optimization` head = `8822bb6ce6f62b02bfc40289b6f4a259524e68c5`（4 条课程 commits，见下） |
| 资料仓库 https://github.com/Drizel-zhui/hpcg-spmv-csr-project | public | main | 复核时 head = `d40d128d9b457df9294c85cf23f1c98afbc99b8d`；随后 2027-01-01 文档校订 commit 见 GitHub history 最新 |

- GitHub API 查询 `private=false`：三个仓库均为 public（fork 继承上游 public；资料库为 public）。
- 上游 PR：**https://github.com/hpcg-benchmark/hpcg/pull/89**，state=`OPEN`，title=`Add an SpMV/CSR optimization and Roofline benchmark module`，author=`Drizel-zhui`，base=`master`，head=`Drizel-zhui:feature/csr-spmv-optimization`；2026-12-28 补充提交后 **commits=4**，head=`8822bb6ce6f62b02bfc40289b6f4a259524e68c5`。是否合并由上游决定，报告与 README 均如实写 PR URL（**不声称已合并**）。
- 2027-01-01 再次核对 GitHub API：PR 仍为 `OPEN`、`MERGEABLE`、`mergeStateStatus=CLEAN`、commits=4、reviews=0、comments=0、isDraft=false、mergedAt=null；没有上游合并加分。三仓库 `private=false`（核心 `fork=true`）。

## 2. 提交作者和署名

核心仓库分支上新增的四条 commit（GitHub API / git log 核对）：

| commit | author / email | message |
|---|---|---|
| `0a43b12` | Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com> | spmv_opt: add SpMV/CSR optimization and Roofline benchmark module |
| `cd0b0ce` | Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com> | docs: link the spmv_opt course-project module from HPCG README |
| `8b415d9` | Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com> | spmv_opt: add cuSPARSE baseline and controlled row-skew experiments |
| `8822bb6` | Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com> | spmv_opt: add Intel oneMKL CPU SpMV external baseline |

资料仓库 commits 作者均为 `Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com>`。截至 2026-12-27 的基线提交：

- `7759d1b` docs: add project guide, requirements checklist, data provenance and experiment logs
- `d37c962` results: add raw three-round measurements, summaries, figures and analysis scripts
- `8b77fb2` docs: add six-chapter report PDF, defense deck and submission form
- `5e5190c` docs: add final submission verification record

2026-12-28 的补充数据/报告/文档由后续提交（commit 名含 `supplement`）加入，见 GitHub history。

- 提交使用本机 repo-local `user.name=Drizel-zhui`、`user.email=219619891+Drizel-zhui@users.noreply.github.com`；**未使用 AI 账号或 AI co-author 署名**。未改全局 git 配置。
- 报告作者/负责人：谢长君，2024141530011（学号来自本机文件/用户上下文；GitHub 实际账号 @Drizel-zhui）。

## 3. 最终文件与校验（2027-01-01 复核）

| 文件（资料仓库） | 大小 (bytes) | SHA-256 |
|---|---:|---|
| `report/项目报告_谢长君_2024141530011.pdf` | 1,934,198 | `42eb9bc18ae822f33257f94f49bd2989bebab06fe9f113279679a11ac48af920` |
| `report/项目报告_谢长君_2024141530011.docx` | 1,175,704 | `0661ec1f5169a9622678b84393407db45d0df4329349b646f5d30e52cb4d63a3` |
| `slides/答辩_谢长君_2024141530011.pdf` | 1,425,367 | `ab31aa27585e1d5408f6f5a1bd52a4c4ba211040031fd29f12f62322a8d97dae` |
| `slides/答辩_谢长君_2024141530011.pptx` | 713,296 | `95fb764b7d9bdf4481625710284c7c37212ad0399d1e9b410f9e4a2d62f81694` |

- 报告 PDF **29 页**（pypdf 计数）；由课程 Word 模板生成；python-docx 核对：**6 个 Heading 1 恰好为模板六章**，无“提示：”/示例表残留；**15 个表格、12 幅图**（含 4.8 新增 7 表 6 图）；第 1 页为题目/队员/仓库信息；含 AI 使用说明、参考文献与附录。
- 答辩 PPT **11 页**，16:9；新增第 9 页“补充验证”（控制变量、NCU、cuSPARSE、oneMKL），第 10 页结论，第 11 页交付物；报告页数在 PPT 中更新为 29。
- 2027-01-01 复核修正：报告封面“提交日期 2026-12-27”与 4.8 补充实验日期不一致，已改“报告日期：2026-12-28”（哈希同步更新）；README 的旧“6 张图”、旧 3-commit 示例和字节口径措辞已与 `results/`、`analysis/` 实际目录对齐。
- 2027-01-01 答题框已改为提交页“三、报告正文”模板（六节完整正文）；报告附录 commit 列表由旧的三条更新为四条。
- 2027-01-01 字体/段落复核：报告 PDF 嵌入字体仅 Times New Roman / SimSun / SimHei（无 SegoeUI/Calibri/NotoSans/MS-Gothic/OpenSymbol 回退）；移除 Heading 1–3 样式的主题字体属性，六个一级标题全部 SimHei 16pt，二级标题 SimHei/Times New Roman Bold 13pt 深蓝 #1F4E79，正文 11pt Times New Roman/宋体、首行缩进 22pt、行距 1.28；表头白字深蓝底 #1F4E79、隔行 #EDF2F7、注释 #555 8.5pt；未发现文本框/图越出页边（fitz 检查 29 页通过）。
- 2027-01-01 按用户确认的六类实际参与工作改写 AI 使用说明（报告 6.1 与答题框第6节）：用户实际参与选题与调研、环境与数据、代码与脚本、运行与复算、报告与PPT、审核与提交；同时说明 AI 在用户授权指导下辅助、Git 提交通过用户账号署名 Drizel-zhui、AI 非作者/co-author、最终提交由用户负责。
- 报告内写入全部最终 URL（上游、核心、资料、PR #89）；`submission/学习通答题框.txt` 同样填写（组长/学号/组员—）。
- 主结果 `results/raw/cpu_r1..3` / `gpu_r1..3`（锁频轮）未改变：14 矩阵 × 9/5 kernel × 3 轮 = 588 行正确性比较；最大 rel-L2=5.94e-16、最大 max_rel_err=9.17e-12；`ALL TESTS PASSED (AVX-512)`。
- 2026-12-28 补充原始数据（session B，全部独立于主表）：`results/raw/same_nnz_*_r1..3`、`skew_*_r1..3`、`gpu_20261228_r1..3`、`cusparse_r1..3`、`ncu_metrics.csv`、`ncu_metrics_wide.csv`；summary 新增 `supp_controlled_best.csv`, `supp_controlled_long.csv`, `gpu_20261228_summary.csv`, `cusparse_summary.csv`, `gpu_vs_cusparse.csv`, `ncu_roofline.csv`。
- 2026-12-28 补充计算核对：固定总 nnz=2M 时 CPU best 8.43→39.40 GFLOP/s、GPU 10.19→34.62；skew σ=0→1.5 时 CPU 9.51→9.04、GPU 34.11→31.64、gpu_subwarp4 26.7→19.2。NCU 实测 DRAM 字节为 compulsory 1.40–5.05×；HPCG 286.2 GB/s=91.3% T4 峰值（NCU）。cuSPARSE default 对照：own best 在 14/14 胜出，几何平均 1.42×（1.02–2.51×）。
- 2026-12-28 新增 CPU oneMKL 2026.3 外部基线：同一 session B、40 线程，我方 CPU best 12/14 胜、几何平均 1.185×，但 HPCG 64³ 为 19.66 vs 36.23 GFLOP/s（0.54×）、email-Eu-core 0.91×；数据 `results/raw/mkl_r1..3`、`cpu_20261228_r1..3`，汇总 `cpu_vs_mkl.csv`、`mkl_summary.csv`、`cpu_20261228_summary.csv`，图 `fig_mkl.png`。另做临时 oneMKL-in-HPCG ComputeSPMV 集成：VALID、raw SpMV 18.18 vs 16.496 GFLOP/s（约+10%），但 MKL/OpenMP 线程层冲突令 DDOT 约 15×慢、Total 10.211 vs 9.829 s、rating 1.371 vs 1.429；整体更差，不进入核心。详见报告 4.8.4 与 docs/HPCG_integration.md §4。
- 2026-12-28 补两节点 OpenMPI 4.1.2 HPCG 3.1 MPI+OpenMP 强/弱扩展（每节点1rank、20或40 threads/rank）：强扩展（全局64³） rating 1.601→3.161（20 threads/node，1.974×,98.7%）与1.420→2.751（40 threads/node，1.937×,96.9%）；弱扩展（局部64³/节点→全局128×64×64）1.601→3.032（1.893×,94.7%）与1.420→2.664（1.876×,93.8%）。6份 HPCG报告全部 VALID，原始在 `results/raw/hpcg_mpi/`，汇总 `mpi_scaling.csv`，图 `fig_mpi_scaling.png`，报告4.8.5/表4-10/图4-10。
- 2026-12-28 补两节点×双 T4 数据并行 SpMV：4 个矩阵等 nnz 行分块（每节点1块T4，x 全向量复制、计时内无 Halo），单GPU→双GPU aggregate GFLOP/s：HPCG 34.15→67.01（1.962×,98.1%）、avg64 33.39→65.91（1.974×,98.7%）、avg128 36.13→71.85（1.989×,99.4%）、web-Google 7.808→15.50（1.985×,99.3%）。原始 `results/raw/multigpu/{single,part0,part1}/` 12份 CSV+manifest；`multigpu_scaling.csv`，`fig_multigpu.png`，报告4.8.6/表4-11/图4-11。限定：x复制、不是完整分布式多GPU求解器、未接入HPCG。
- 2026-12-28 计量局限：CPU vPMU 未暴露；`perf_event_paranoid` 已从 4 调到 1，`linux-tools-5.15.0-198-generic` 已安装，但 `perf stat -e cycles,instructions,cache-misses` 仍 `<not supported>`（仅 task-clock 可用）；GPU 侧 Nsight Compute 2025.1.1.0 成功采集 DRAM 字节/带宽/利用率（报告 4.8.2）。不要把 GPU 的数字写成 CPU 的计数器结果。
- 数据来源/许可：`docs/data_sources.md`（SuiteSparse CC-BY-4.0、HPCG BSD-3-Clause、合成矩阵由本项目生成）与 `results/raw/manifests/*.json`（URL/日期/哈希；新 `manifest_skew.json`/`manifest_same_nnz.json`）。
- 资料仓库自身 LICENSE=CC-BY-4.0（文字/图）；代码遵循核心仓库 HPCG 的 BSD-3-Clause。

- 测试：`ALL TESTS PASSED (AVX-512)`（本地与云端 g++/AVX-512 构建均通过）；3 轮中最佳 kernel 的轮间 CV CPU/GPU 均 ≤3.2%（`results/summary/cpu_summary.csv` / `gpu_summary.csv`）。主结果 588 行正确性数据的 rel-L2 最大 5.94e-16、max_rel_err 最大 9.17e-12。
- 复现脚本端到端：旧节点（保留 data/）实际跑通 `bash spmv_opt/scripts/run_suite.sh cpu 40 1`（RUN_SUITE_OK，300s 内结束，重建 build_spmv、14 矩阵、生成 `results/cpu_r1/` 28 文件）；`nvidia-smi -lgc 1590,1590` 后 `bash spmv_opt/scripts/run_suite.sh gpu 1` 也 RUN_SUITE_GPU_OK（14 矩阵×5 CUDA kernel，28 文件）。日志在 `results/raw/validation/run_suite_cpu_40_1_round1.log`、`run_suite_gpu_40threads_round1.log`。这补上了只审阅脚本未实跑的缺口。

## 4. 学习通答题框（按提交页模板重写）

提交页原文（2027-01-01 查看）要求“答题框内按以下模板逐段填写”：【一、队员信息】【二、仓库信息】【三、报告正文】，正文按 1. 背景与选题 … 6. AI 使用说明六节；“教师将结合 Git 仓库历史与报告正文进行 AI 辅助评阅（无答辩）”。原 `submission/学习通答题框.txt` 的字段式短答案**不符合该模板**，已重写为完整段式答案；按用户要求压缩至约 2988 字符（2500–3000 区间，保留六节和小标题；完整论证/图表在 PDF 附件）：

- 【一、队员信息】题目编号与名称、组长：谢长君（2024141530011）、组员1/2：—。
- 【二、仓库信息】上游、核心、资料仓库、向上游 PR 四个 URL。
- 【三、报告正文】先注明 PDF 附件名与 29 页/15 表/12 图；再按 **1. 背景与选题、2. 方法与系统结构、3. 实验设置、4. 结果与分析、5. 结论、6. AI 使用说明** 完整填写：包含 14 个数据集、CPU 9/GPU 5 个 kernel、STREAM/Roofline、测法/许可、主结果与负结果、两节点/双 T4 限定、下一步和 AI 使用验证。

附件：资料仓库 `report/项目报告_谢长君_2024141530011.pdf`（必需，29 页）；`slides/答辩_谢长君_2024141530011.pdf`（非必需；提交页已说明“无答辩”）。本项由用户在提交页粘贴新答题框并上传 PDF；PPT 不作为必需附件。

## 5. 核对命令（可复跑）

```bash
# 三个 URL 的可见性（GitHub API；需 gh login 或 curl）
gh api repos/hpcg-benchmark/hpcg --jq '.private'
gh api repos/Drizel-zhui/hpcg --jq '{private,fork,default_branch}'
gh api repos/Drizel-zhui/hpcg-spmv-csr-project --jq '{private,default_branch}'
gh pr view 89 --repo hpcg-benchmark/hpcg --json state,url,mergeable,author,commits
gh api repos/Drizel-zhui/hpcg/commits?sha=feature%2Fcsr-spmv-optimization --jq '.[0:3][] | [.sha,.commit.author.name,.commit.author.email]'
# 本地重算
python analysis/build_summary.py
python analysis/build_supplement.py
python analysis/make_figures.py
python analysis/make_supp_figures.py
python analysis/build_report.py     # 需 python-docx
python analysis/make_slides.py      # 需 python-pptx + Pillow
```

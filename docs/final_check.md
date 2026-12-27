# 最终提交核对记录（2026-12-27）

本文件是提交前的最终核对，不以“计划”代替结果；URL/visibility/PR/commit 均通过 GitHub API 在实际提交后查询。

## 1. 三仓库 public 与提交物

| 仓库 | 可见性 | 默认分支 | 本次相关 ref/状态 |
|---|---|---|---|
| 上游原始仓库 https://github.com/hpcg-benchmark/hpcg | public | master | baseline commit `114602d458d1034faa52b71e4c15aba9b3a17698`（HPCG 3.1 当前 HEAD） |
| 核心仓库（fork）https://github.com/Drizel-zhui/hpcg | public；`fork=true` | master | 分支 `feature/csr-spmv-optimization` head = `cd0b0ceefcfe194fba484bb67b9ccb4aae97a24b` |
| 资料仓库 https://github.com/Drizel-zhui/hpcg-spmv-csr-project | public | main | head `8b77fb2` + final-check follow-up commit（见 GitHub history） |

- GitHub API 查询 `private=false`：三个仓库均为 public（fork 继承上游 public；资料库新建 public）。
- 上游 PR：**https://github.com/hpcg-benchmark/hpcg/pull/89**，state=`OPEN`，title=`Add an SpMV/CSR optimization and Roofline benchmark module`，author=`Drizel-zhui`，base=`master`，head=`Drizel-zhui:feature/csr-spmv-optimization`，commits=2，mergeable=`MERGEABLE`，mergeStateStatus=`CLEAN`（查询时）。是否合并由上游决定，报告与 README 均如实写 PR URL（不声称已合并）。

## 2. 提交作者和署名

核心仓库分支上新增的两条 commit（GitHub API 核对）：

| commit | author / email | message |
|---|---|---|
| `0a43b12` | Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com> | spmv_opt: add SpMV/CSR optimization and Roofline benchmark module |
| `cd0b0ce` | Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com> | docs: link the spmv_opt course-project module from HPCG README |

资料仓库 commit 作者均为 `Drizel-zhui <219619891+Drizel-zhui@users.noreply.github.com>`（`git log` / GitHub commits API 核对）；初始 3 个 commits：

- `7759d1b` docs: add project guide, requirements checklist, data provenance and experiment logs
- `d37c962` results: add raw three-round measurements, summaries, figures and analysis scripts
- `8b77fb2` docs: add six-chapter report PDF, defense deck and submission form

- 提交使用本机 repo-local `user.name=Drizel-zhui`、`user.email=219619891+Drizel-zhui@users.noreply.github.com`；**未使用 AI 账号或 AI co-author 署名**。未改全局 git 配置。
- 报告作者/负责人：谢长君，2024141530011（学号来自本机文件/用户上下文；GitHub 实际账号 @Drizel-zhui）。

## 3. 最终文件与校验

| 文件（资料仓库） | 大小 (bytes) | SHA-256 |
|---|---:|---|
| `report/项目报告_谢长君_2024141530011.pdf` | 1,318,265 | `eb7df8796596f55650718fc271d50e833a4464cb3e36638fdc22475c157d5203` |
| `report/项目报告_谢长君_2024141530011.docx` | 587,751 | `c23467af944032d0fd432e173937f4fe6f16d8c9a000fa3ad9a5e95c7eb52d58` |
| `slides/答辩_谢长君_2024141530011.pdf` | 1,257,971 | `9098e860419c6abffbc8fa33e48d6e52934a14aa956007d733da8a8e76f1372d` |
| `slides/答辩_谢长君_2024141530011.pptx` | 572,240 | `6fb4026db729e62b63a123253e30b09e2f0936af3e6477f5005c831a16597dbe` |

- 报告 PDF **19 页**（pypdf 计数），由课程 Word 模板（模板原件在 `template/项目报告模板.docx`）生成；用 python-docx 核对：**6 个 Heading 1 恰好为模板六章**，无“提示：”或“结果数据表（示例…”等模板残留；共 8 个表格、6 幅图；第 1 页为题目/队员/仓库信息；含 AI 使用说明；参考文献/附录在六章之后。
- 答辩 PPT **10 页**（python-pptx/PDF 导出均 10 页），16:9；内容与报告数字一致；已渲染检查关键页面无文字重叠（第 3 页系统图曾修正后重渲染）。
- 报告内写入了全部最终 URL：上游、核心、资料、PR #89；`submission/学习通答题框.txt` 同样填写，含组长/学号/组员—。
- `results/raw/` 中三轮数据：CPU `cpu_r1..3`（各14矩阵×9 kernel）、GPU `gpu_r1..3`（锁频轮，各14×5 kernel）、threads、env、manifests、hpcg_reports；手工/脚本自动核对：588 行正确性数据，最大 rel-L2=5.94e-16、最大 max_rel_err=9.17e-12。
- 测试：`ALL TESTS PASSED (AVX-512)`（本地与云端 g++ 构建均通过；云端为最终数据环境）；3 轮中最佳 kernel 的轮间 CV CPU/GPU 均 ≤3.2%（`results/summary/cpu_summary.csv` / `gpu_summary.csv`）。
- 数据来源/许可：`docs/data_sources.md`（SuiteSparse CC-BY-4.0、HPCG BSD-3-Clause、合成矩阵由本项目生成）与 `results/raw/manifests/*.json`（URL/日期/哈希）。
- 资料仓库自身 LICENSE=CC-BY-4.0（文字/图）；代码遵循核心仓库 HPCG 的 BSD-3-Clause。

## 4. 学习通答题框

`submission/学习通答题框.txt` 已填：
```
题目编号与名称：题目（五）SpMV / CSR —— HPCG 核心核的向量化、多线程与 GPU 优化
组长姓名：谢长君
组长学号：2024141530011
组员 1：—
组员 2：—
上游原始仓库：https://github.com/hpcg-benchmark/hpcg
核心仓库：https://github.com/Drizel-zhui/hpcg
资料仓库：https://github.com/Drizel-zhui/hpcg-spmv-csr-project
向上游 PR：https://github.com/hpcg-benchmark/hpcg/pull/89
```
附件：资料仓库 `report/项目报告_谢长君_2024141530011.pdf`（必需）；`slides/答辩_谢长君_2024141530011.pdf`（可选）。学习通平台若限制文件附件大小，可按资料仓库路径下载/转存；本项由用户在提交页粘贴答题框并上传 PDF。

## 5. 核对命令（可复跑）

```bash
# 三个 URL 的可见性（GitHub API；需 gh login 或 curl）
gh api repos/hpcg-benchmark/hpcg --jq '.private'
gh api repos/Drizel-zhui/hpcg --jq '{private,fork,default_branch}'
gh api repos/Drizel-zhui/hpcg-spmv-csr-project --jq '{private,default_branch}'
gh pr view 89 --repo hpcg-benchmark/hpcg --json state,url,mergeable,author
gh api repos/Drizel-zhui/hpcg/commits?sha=feature%2Fcsr-spmv-optimization --jq '.[0:2][] | [.sha,.commit.author.name,.commit.author.email]'
# 本地重算
python analysis/build_summary.py
python analysis/make_figures.py
python analysis/build_report.py     # 需 python-docx
python analysis/make_slides.py      # 需 python-pptx + Pillow
```

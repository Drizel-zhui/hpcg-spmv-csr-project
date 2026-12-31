#!/usr/bin/env python3
"""Build the six-chapter project report from the course Word template and the
machine-generated summary tables. Requires python-docx (bundled runtime)."""
from __future__ import annotations

import pathlib

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = pathlib.Path(__file__).resolve().parent
MATERIALS = HERE.parent
WORKSPACE = MATERIALS.parent.parent
TEMPLATE = MATERIALS / "template" / "项目报告模板.docx"
if not TEMPLATE.exists():
    TEMPLATE = WORKSPACE / "_proj_template_extract" / "项目报告模板.docx"
OUT_DOCX = MATERIALS / "report" / "项目报告_谢长君_2024141530011.docx"
SUMMARY = MATERIALS / "results" / "summary"
FIG = MATERIALS / "results" / "figures"
OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)

UPSTREAM = "https://github.com/hpcg-benchmark/hpcg"
CORE = "https://github.com/Drizel-zhui/hpcg"
MATERIALS_URL = "https://github.com/Drizel-zhui/hpcg-spmv-csr-project"
PR_URL = "https://github.com/hpcg-benchmark/hpcg/pull/89"

CPU_W = pd.read_csv(SUMMARY / "cpu_gflops_wide.csv", index_col=0)
GPU_W = pd.read_csv(SUMMARY / "gpu_gflops_wide.csv", index_col=0)
HEAD = pd.read_csv(SUMMARY / "headline.csv")
HPCG = pd.read_csv(SUMMARY / "hpcg_summary.csv")
THREADS = pd.read_csv(SUMMARY / "thread_scaling.csv")
ROOF = pd.read_csv(SUMMARY / "roofline.csv")
STREAM = pd.read_csv(SUMMARY / "stream_summary.csv", index_col=0)
CONTROL = pd.read_csv(SUMMARY / "supp_controlled_best.csv")
CONTROL_LONG = pd.read_csv(SUMMARY / "supp_controlled_long.csv")
NCU = pd.read_csv(SUMMARY / "ncu_roofline.csv")
CUSP = pd.read_csv(SUMMARY / "gpu_vs_cusparse.csv")
MKL = pd.read_csv(SUMMARY / "cpu_vs_mkl.csv")
MPI = pd.read_csv(SUMMARY / "mpi_scaling.csv")
MG = pd.read_csv(SUMMARY / "multigpu_scaling.csv")

short = {
    "hpcg_64cube_27pt": "HPCG 64³",
    "syn_n250000_avg4": "syn avg4", "syn_n250000_avg8": "syn avg8",
    "syn_n250000_avg16": "syn avg16", "syn_n250000_avg32": "syn avg32",
    "syn_n250000_avg64": "syn avg64", "syn_n250000_avg128": "syn avg128",
    "bcsstk14": "bcsstk14", "bcsstk18": "bcsstk18", "email-Eu-core": "email-Eu-core",
    "wiki-Vote": "wiki-Vote", "cit-HepPh": "cit-HepPh",
    "coAuthorsDBLP": "coAuthorsDBLP", "web-Google": "web-Google",
}


def base_font(style, east="宋体"):
    style.font.name = "Times New Roman"
    rpr = style.element.get_or_add_rPr()
    rf = rpr.rFonts
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    # Theme fonts take precedence over explicit rFonts in Word/LibreOffice.
    # Remove the template's theme references so every heading really uses
    # the intended SimHei/Times New Roman pair instead of MS-Gothic/Calibri fallbacks.
    for a in list(rf.attrib):
        if "theme" in a.rsplit("}", 1)[-1].lower():
            del rf.attrib[a]
    rf.set(qn("w:eastAsia"), east)
    rf.set(qn("w:ascii"), "Times New Roman")
    rf.set(qn("w:hAnsi"), "Times New Roman")


doc = Document(TEMPLATE)
base_font(doc.styles["Normal"], "宋体")
for sname in ("Heading 1", "Heading 2", "Heading 3"):
    base_font(doc.styles[sname], "SimHei")
doc.core_properties.title = "HPCG SpMV / CSR 课程项目报告"
doc.core_properties.author = "谢长君 (2024141530011)"
doc.core_properties.subject = "《计算机组成与体系结构》课程项目：题目（五）SpMV / CSR"
doc.core_properties.keywords = "HPCG, SpMV, CSR, AVX-512, OpenMP, CUDA, Roofline"
doc.core_properties.comments = "GitHub: Drizel-zhui; materials: " + MATERIALS_URL

# ---------------------------------------------------------------------------
# Front matter: fill the template fields without changing its layout.
# ---------------------------------------------------------------------------
paras = doc.paragraphs
paras[1].runs[0].text = "题目编号与名称：题目（五）SpMV / CSR —— HPCG 核心核的向量化、多线程与 GPU 优化"
# Make the very long topic line a bit smaller, keeping it centred.
paras[1].runs[0].font.size = Pt(14)

t_team, t_repo = doc.tables[0], doc.tables[1]
for row, name, sid in [(1, "谢长君", "2024141530011"), (2, "—", "—"), (3, "—", "—")]:
    t_team.cell(row, 1).text = name
    t_team.cell(row, 2).text = sid
    for c in (t_team.cell(row, 1), t_team.cell(row, 2)):
        for p in c.paragraphs:
            for r in p.runs:
                r.font.size = Pt(10.5)

urls = [UPSTREAM, CORE, MATERIALS_URL, PR_URL]
for i, url in enumerate(urls, start=1):
    c = t_repo.cell(i, 1)
    c.text = url
    for p in c.paragraphs:
        p.paragraph_format.space_after = Pt(0)
        for r in p.runs:
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

# Add submission date and a page break after the cover information.
info_p = doc.add_paragraph()
info_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = info_p.add_run("报告日期：2026-12-28　　｜　　单人队　　｜　　GitHub：@Drizel-zhui　　｜　　报告版本：final")
r.font.size = Pt(9)
r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
t_repo._tbl.addnext(info_p._p)
bp = doc.add_paragraph()
bp.add_run().add_break(WD_BREAK.PAGE)
info_p._p.addnext(bp._p)

# Remove the template hints and the example result table/caption.
for p in list(doc.paragraphs):
    if p.text.startswith("提示：") or p.text.startswith("结果数据表（示例"):
        p._element.getparent().remove(p._element)
if len(doc.tables) >= 3:
    t = doc.tables[2]
    t._element.getparent().remove(t._element)

headings = {p.text: p for p in doc.paragraphs if p.style.name == "Heading 1"}
print("headings:", list(headings))


class Ins:
    """Insert content immediately after an anchor element and keep a cursor."""

    def __init__(self, anchor):
        self.el = anchor

    def _place(self, el):
        self.el.addnext(el)
        self.el = el

    def p(self, text="", *, size=11, bold=False, color=None, align=None,
          first=True, before=0, after=4, line=1.28, italic=False, keep=False,
          east="宋体"):
        p = doc.add_paragraph()
        p.style = doc.styles["Normal"]
        pf = p.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.line_spacing = line
        if first:
            pf.first_line_indent = Pt(22)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if keep:
            pf.keep_with_next = True
        if text:
            r = p.add_run(text)
            r.font.size = Pt(size)
            r.bold = bold
            r.italic = italic
            if color:
                r.font.color.rgb = RGBColor(*color)
            rpr = r._element.get_or_add_rPr()
            rf = rpr.rFonts
            if rf is None:
                rf = OxmlElement("w:rFonts")
                rpr.append(rf)
            rf.set(qn("w:eastAsia"), east)
        self._place(p._p)
        return p

    def heading2(self, text, *, before=10):
        return self.p(text, size=13, bold=True, color=(0x1F, 0x4E, 0x79), first=False,
                      before=before, after=3, keep=True, east="SimHei")

    def bullets(self, items):
        for it in items:
            self.p("• " + it, first=False, after=2, size=10.5)

    def caption(self, text):
        return self.p(text, size=9.5, bold=True, align="center", first=False,
                      before=2, after=4, keep=True)

    def note(self, text):
        return self.p(text, size=8.5, color=(0x55, 0x55, 0x55), first=False,
                      after=5, line=1.1)

    def image(self, filename, width_cm=15.6):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(FIG / filename), width=Cm(width_cm))
        self._place(p._p)

    def table(self, headers, rows, widths_cm=None, font_size=8.4, caption=None, note=None):
        if caption:
            self.caption(caption)
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = doc.styles["Table Grid"]
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = True
        # Repeat the header row when a table continues on the next page.
        tr_pr = t.rows[0]._tr.get_or_add_trPr()
        tbl_header = OxmlElement("w:tblHeader")
        tbl_header.set(qn("w:val"), "true")
        tr_pr.append(tbl_header)
        hdr = t.rows[0]
        for i, h in enumerate(headers):
            hdr.cells[i].text = ""
            p = hdr.cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(h))
            run.bold = True
            run.font.size = Pt(font_size)
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "1F4E79")
            hdr.cells[i]._tc.get_or_add_tcPr().append(shade)
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            for ci, v in enumerate(row):
                cells[ci].text = ""
                p = cells[ci].paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                if ci > 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(str(v))
                run.font.size = Pt(font_size)
                if ri % 2 == 1:
                    shade = OxmlElement("w:shd")
                    shade.set(qn("w:fill"), "EDF2F7")
                    cells[ci]._tc.get_or_add_tcPr().append(shade)
        if widths_cm:
            for row in t.rows:
                for ci, w in enumerate(widths_cm):
                    row.cells[ci].width = Cm(w)
            for ci, w in enumerate(widths_cm):
                t.columns[ci].width = Cm(w)
        self._place(t._tbl)
        if note:
            self.note(note)
        return t


# ---------------------------------------------------------------------------
# One: 背景与选题
# ---------------------------------------------------------------------------
s1 = headings["一、背景与选题"]
i = Ins(s1._p)
i.heading2("1.1 真实需求：HPCG 的稀疏矩阵向量乘")
i.p("HPCG（High Performance Conjugate Gradients Benchmark）是面向真实科学与工程应用的、与体系结构强相关的 HPC 基准，官方实现为 hpcg-benchmark/hpcg（本项目使用 3.1，commit 114602d4…）。它在一组共轭梯度迭代中组合 fine-grid SpMV、AXPY/WAXPBY、DDOT 和多重网格（MG）等核，用于衡量超级计算机在真实稀疏求解负载下的表现。稀疏矩阵–向量乘 y = Ax 是其中最基础、也最典型的访存受限核：每读入一个非零元只做一次浮点乘加，却同时需要值为 8 字节、列索引为 4 字节以及对应 x 访问；若按最保守的 compulsory 口径，算术强度仅约 0.125–0.165 flop/byte。")
i.p("这不是一个凭空构造的“玩具矩阵乘”。本文所有结论都从 HPCG 官方仓库与真实稀疏矩阵出发：上游 HPCG 的 ComputeSPMV_ref.cpp 以逐行标量循环作为默认参考实现；我们在这台 40 vCPU Xeon 8163 上用 64³ 问题运行 HPCG 3.1 得到 VALID 的 baseline（HPCG rating 1.3944 GFLOP/s，raw SpMV 18.5458 GFLOP/s），并实测 baseline 的 SpMV 总时间 0.113171 s、总时间 10.0773 s；MG 的 9.9308 s 占 98.55%。这提示了一个真实的工程约束：SpMV 的微基准优化可以非常显著，但若把目标放到整个 HPCG rating，仅优化 SpMV 的 Amdahl 上限很小。本文因此同时报告 kernel 级加速和真实 HPCG 集成尝试，不用微基准去冒充应用级提升。")
i.p("从架构课程角度，这一负载恰好覆盖了并行、向量化、存储格式、数据局部性、硬件带宽与 Roofline 几条主线：行与行之间天然可并行，但每行内部是不规则且不可预测的间接访问；直接向量化的 gather 成本高昂；把行按长度排序成 SELL-C 可以消去部分分支/不均衡，却可能破坏局部性并增加 padding；GPU 上“一条线程负责一行 / 一个 warp 负责一行 / 子 warp 负责一行”的选择又强烈依赖行长分布与偏斜。它们都是同一个真实问题下必须用数据回答的架构设计问题。")
i.heading2("1.2 选题、范围与边界")
i.p("按课程第 8 讲 p.63–67 的题目清单，本项目选择题目（五）SpMV / CSR；按 p.62 的“把真实需求转化为架构方案并建模仿真”组织工作。题目原文要求聚焦 CSR、向量化、多线程优化，并测不同稀疏度下的带宽与 Roofline；我们完整覆盖，并增加了 GPU 对比作为进阶扩展。")
i.bullets([
    "基础版（已完成）：单机 CPU 上从单线程标量 CSR 基线出发，实现并验证 OpenMP 多线程（static / dynamic 调度）、AVX-512 gather 跨列向量化、SELL-C 分块重排以及组合式 AVX-512 + OpenMP。",
    "进阶版（已完成，单机扩展）：在同一台节点上使用 1×NVIDIA Tesla T4 实现 thread-per-row、warp-per-row 与 subwarp G=4/8/16 四类并行映射；GPU SM 时钟锁到 1590 MHz 后做三轮可重复测量。",
    "真实负载扩展：使用 HPCG 64³ 生成并导出的 27-point 稀疏矩阵（262,144 行，6,859,000 nnz）；同时在 7 个 SuiteSparse 真实矩阵上检验泛化。",
    "不声称/未做：>2 节点、x 也分布式的完整多 GPU 求解器（4.8.6 只做 x 复制的数据并行 SpMV）、GPU 版 HPCG 整体 solver 优化、生产级 cuSPARSE/MKL 自动调优。4.8 已补两节点 MPI 的 HPCG 强/弱扩展（每节点 1 rank × 20/40 threads）与两节点×双 T4 的行分区 SpMV；HPCG 临时集成只作为负结果和工程边界分析，见第 4.6 节与资料仓库 docs/HPCG_integration.md。",
])
i.p("围绕上述范围，我们提出并回答四个问题：RQ1，CPU 上向量化、多线程和格式重排各自贡献多少、是否存在“越优化越慢”的反例；RQ2，GPU 的 warp 组织方式如何随行长/偏斜变化；RQ3，该 SpMV 在 Roofline 上离带宽屋顶还有多少，实测 STREAM 参考线能解释什么、不能解释什么；RQ4，把最快的微基准接回真实 HPCG 会发生什么，应用级的瓶颈在哪里。")
i.p("主要贡献是：① 在 HPCG 官方仓库的 fork 上新增一个完全不改动参考路径、可单独构建测试的 spmv_opt/ 模块与三轮复现脚本；② 对 6 个受控稀疏度合成矩阵、7 个真实结构/图矩阵和 HPCG 64³ 共 14 个数据集做 9 个 CPU kernel 与 5 个 GPU kernel 的系统基准（588 行正确性验证），并补充 10 个固定 nnz/行长偏斜控制变量矩阵、Nsight Compute DRAM 字节审计与 cuSPARSE 外部基线；③ 用同机 STREAM Triad 建立经验 Roofline，给出不同稀疏度、线程数与 GPU 映射的完整分析；④ 给出 AVX-512 gather、SELL-C、GPU 时钟和 HPCG 集成的可复核负结果，明确不夸大之处；⑤ 补做 oneMKL/cuSPARSE 外部基线、两节点 MPI HPCG 强/弱扩展与两节点×双 T4 行分区 SpMV 扩展（4.8.3–4.8.6，且限定各自适用范围）。")

# ---------------------------------------------------------------------------
# Two: 方法与系统结构
# ---------------------------------------------------------------------------
s2 = headings["二、方法与系统结构"]
i = Ins(s2._p)
i.heading2("2.1 系统结构与数据流")
i.p("图 2-1 给出端到端结构：统一的数据入口把矩阵转为同一套小端 CSR 二进制；CPU 与 GPU 两条执行路径共享相同的逻辑 CSR（row_ptr 为 int64、col_idx 为 int32、values 为 float64、nrows/ncols 为 int32），随后各自实现一组由简单到复杂的 kernel；每个 kernel 都输出 median_s 与相对 CPU 标量的相对 L2 误差；最后汇总为每数据集×kernel 的吞吐，并用 STREAM Bandwidth 线做 Roofline 对照。核心仓库的 spmv_opt/ 目录就是这套结构的代码（核心仓 https://github.com/Drizel-zhui/hpcg，分支 feature/csr-spmv-optimization）。")
i.image("fig_system.png", 15.3)
i.caption("图 2-1　系统结构与数据流（数据入口 → CPU/GPU 两路 kernel → 正确性与三轮统计 → STREAM/Roofline）")
i.p("二进制格式为：8 字节魔数 SPMVCSR1，int32 nrows、int32 ncols、int64 nnz，随后是 int64 row_ptr[nrows+1]、int32 col_idx[nnz] 与 float64 values[nnz]。这样 C++ 基准不需要解析文本，输入/输出的哈希也固定，便于在三轮和跨机器之间核对。需要特别指出的是，HPCG 原生的 SparseMatrix 是 jagged row（matrixValues[i] 指针数组 + nonzerosInRow[i] + mtxIndL[i]）；为独立微基准测量和跨语言/跨 GPU 复用，我们统一转成扁平 CSR；在第 4.6 节的 HPCG 集成尝试里才重新面对原生 jagged 布局的转换开销与验证语义。")
i.p("测试输入统一使用 x[i] = sin(0.001 i) + 1.25（i 从 0 起），参考输出 y_ref 由 csr_spmv_scalar 计算。对每个矩阵、每个 kernel，写出 rel_l2 = ||y-y_ref||₂/||y_ref||₂ 以及 max_rel_err = max_i |y_i-y_ref_i|/(1+|y_ref_i|)。这使“加速”与“正确”绑定在同一张 CSV 里，而不是先跑出一个不能验证的数。")
i.heading2("2.2 CPU 优化路径：从标量到 AVX-512 与 SELL-C")
i.p("所有 CPU kernel 的数学任务均为 y_i = Σ_{j=row_ptr[i]}^{row_ptr[i+1]-1} A.values[j] · x[A.col_idx[j]]。在从单线程标量到 40 线程的过程中，我们刻意把优化因子拆开，便于归因：")
i.bullets([
    "csr_scalar（基线）：单线程逐行扫描；每行一个标量累加器，使用 row_ptr 的连续区间。它代表典型教材 CSR 实现，也是所有正确性比较的参考。",
    "csr_scalar_omp_static / _dynamic：只把最外层行循环交给 OpenMP；static 是默认均匀分块（schedule(static)），dynamic 以 64 行为一块（schedule(dynamic,64)）应对行长分布不均；可用线程数通过 num_threads 显式传入，避免 hidden oversubscription。",
    "csr_avx512：每行内部用 AVX-512 对所有非零元做 16 宽 gather。主体是两个 __m512d 累加器（每轮处理 16 个元素：将两个 int32 索引向量加载后，分别 _mm512_i32gather_pd 取 x，再做 _mm512_fmadd_pd），尾部再用 8 宽和标量循环处理；最后用 _mm512_reduce_add_pd 归约。它不是“让编译器自动向量化”：在不可预测稀疏列索引下，gather 代价必须在数据上验证。",
    "csr_avx512_omp_static / _dynamic：把上述 AVX-512 行内核嵌入 40 线程 OpenMP 行循环；调度策略与 scalar 版本一一对应，保证对比只变“每行内向量化”。",
    "sell_c8 / sell_c16 / sell_c32_omp：SELL-C 格式重排。先将所有行按行长稳定降序排序，每 C 行一个 chunk；每个 chunk 用 max_len 个 slot 的列主序存储（padding 的值为 0、列索引为 0），因而每个 slot 上 C 行的同位置非零元连续，可用 AVX-512 寄存器跨 C 行并行。C 只能是 8 的倍数，我们测 8/16/32；build_sell_c 的排序与重排时间在计时外单独记录（ms）并在日志中给出。",
])
i.p("此外，为了让对照有意义，我们在 CUDA 版本中也保留了所有对应的中间步骤并为每个 kernel 设置唯一名字。所有已编译的 kernel 都做了 14 个矩阵的全量正确性比较。需要说明：SELL-C 的 padding 和重新排序会改变浮点加法顺序；对于非零填充值 0 的乘加不会改变结果，但不同归约树可能带来 ulp 级差异（实测仍在 1e-15 相对 L2 内）。")
i.heading2("2.3 GPU 优化路径：从一行一线程到子 warp 协作")
i.p("GPU 路径在 NVIDIA Tesla T4（sm_75，40 SM，15 GiB GDDR6）上实现，统一使用 256 threads/block，x 和矩阵数组用 cudaMalloc 连续存放，main 输入与 CPU 相同的 CSR 二进制。内核设计点是：CSR 的每一行是独立的，但同一行内的索引/值可以被多个 lane 协作加载；关键是在“每行参与协作的 lane 数 G”与“coalescing / 活跃 lane 比例 / 归约开销”之间权衡。")
i.bullets([
    "gpu_thread_per_row（GPU 基线）：一个 CUDA 线程负责一整行，grid-stride 循环写成逐元素 y[row] += values[j]·x[col_idx[j]]；不同线程的行长和地址互不相关，写回 y 也分散。它代表最直接的 CSR 映射。",
    "gpu_warp32_per_row：一个 32-lane warp 负责一行；lane=lane_id 从 b+lane 开始、步长 32 扫描该行，然后 __shfl_down_sync(0xffffffff, sum, offset) 做 warp 归约，lane 0 写 y[row]。对长行有更好的合并访存，但短行会让大部分 lane 空转。",
    "gpu_subwarp4/8/16：每组 G 取 {4,8,16} 个 lane 负责一行，每行内步长 G；归约使用与组对应的掩码和 __shfl_down_sync(mask, sum, offset, G)（宽度 G），仅组内 lane 0 写回。G=4 时一个 block 处理 64 行，G=8 时 32 行，G=16 时 16 行。这样在低平均 nnz 的图中减少空转，同时保留一定 coalescing；但组内负载不均和归约步数会随 G 变化。",
])
i.p("x 的读取在三个 GPU kernel 族里都使用 __ldg（只读数据缓存），values/col_idx 的连续访问也依赖编译器生成向量/合并加载；所有指针都标记 __restrict__。由于 GPU 的动态时钟会显著影响性能与轮间方差，正式三轮测量前通过 nvidia-smi -lgc 1590,1590 把 SM 时钟固定到该卡的最大值 1590 MHz（memory clock 5001 MHz、power limit 70 W），并保留 nvidia-smi 输出作为证据（results/raw/env/nvidia_smi_after_lock.txt）。")
i.heading2("2.4 指标定义与 Roofline 模型")
i.p("一次 SpMV 的浮点运算量取 FLOPs = 2·nnz（每个非零元的乘与加）。为刻画“从主存至少需要搬运多少字节”，我们定义 compulsory bytes = 12·nnz + 8·(nrows+1) + 8·nrows，即 values 8 B + col_idx 4 B 每个非零元，row_ptr 每行 8 B 与 y 输出每行 8 B；x 的读取不计入该保守口径，因为多数测试矩阵的 x（2 MB 或更小）能驻留 L3/GPU L2，而且重复运行也必然产生缓存复用。相应的 GFLOP/s 与“有效带宽”定义为：")
i.p("GFLOP/s = 2·nnz / median_s；GB/s_compulsory = compulsory_bytes / median_s；算术强度 AI = 2·nnz / compulsory_bytes。", first=False, size=10.5)
i.p("Roofline（Williams–Waterman–Patterson, 2009）的屋顶取 min(P_peak, BW_peak·AI)。对本项目这类 SpMV，AI 约 0.125–0.165 flop/B，远小于该节点 CPU 的 compute/bandwidth 拐点（约 1.6 TFLOP/s / 98.7 GB/s ≈16 flop/B）和 T4 的拐点（约 0.25 TFLOP/s / 225 GB/s ≈1.1 flop/B），所以性能上限应由带宽一侧主导。经验带宽 BW_peak 来自同一台机器、同一轮实验的 STREAM-like Triad：a[i] = b[i] + scalar·c[i]，每个元素 24 B 流量；数组含 67,108,864 个 double（每数组 512 MiB，总流量约 1.5 GiB），CPU 用 40 线程、10 次计时，GPU 用 20 次 CUDA events 计时，取中位数。结果为 CPU 98.6565 GB/s、T4 225.2096 GB/s（results/raw/env/stream.txt）。")
i.p("需要诚实指出：STREAM 实测值是同一机器上“可达到的经验带宽”，不是严格物理峰值（T4 的 datasheet 标称 320 GB/s，实测 Triad 225 GB/s；Xeon 8163 6-channel DDR4-2666 的理论约 128 GB/s，实测 98.7 GB/s）。另一方面，compulsory 模型没有计入 x 读取以及缓存命中/重用；因此个别数据点会高于这条经验线。Roofline 的用途是判断“该核在带宽受限区”以及量化离该机器可达到上限的距离，而不是把经验线当硬天花板。报告在第 4.5 节逐点讨论这些偏差。")

# ---------------------------------------------------------------------------
# Three: 实验设置
# ---------------------------------------------------------------------------
s3 = headings["三、实验设置"]
i = Ins(s3._p)
i.heading2("3.1 软硬件环境")
i.table(
    ["项目", "实测/配置值"],
    [
        ["计算实例", "阿里云：主实验节点 40 vCPU / 152 GiB RAM / 1×Tesla T4；4.8.5 的 MPI 扩展额外使用第二台同规格节点（两机同 VPC 私网）。未使用本机做正式计时"],
        ["CPU", "Intel Xeon Platinum 8163 @ 2.50 GHz；1 socket，20 物理核 / 40 逻辑线程；L1d 32 KiB×20，L1i 32 KiB×20，L2 1 MiB×20，L3 33 MiB 共享；支持 AVX-512F/BW/DQ/VL"],
        ["GPU", "NVIDIA Tesla T4，15,360 MiB，sm_75，40 SM；最大 SM/Graphics 1590 MHz，显存 5001 MHz，power limit 70 W；driver 580.196.07"],
        ["OS / kernel", "Ubuntu 22.04.5 LTS；Linux 5.15.0-198-generic x86_64；KVM 虚拟机"],
        ["编译器/工具链", "g++ (Ubuntu 11.4.0-1ubuntu1~22.04.3) 11.4.0；CMake 3.22.1；NVIDIA CUDA Toolkit 12.8.93（nvcc V12.8.93）；Python 3.10.12"],
        ["编译与优化选项", "CPU：Release，-O3 -march=native -Wall -Wextra；OpenMP 4.5；CUDA：-arch=sm_75、-O3；spmv_opt 以 C++17 编译"],
        ["运行时/绑核", "OMP_NUM_THREADS=40，OMP_PROC_BIND=close，OMP_PLACES=cores，OMP_WAIT_POLICY=active；CPU 进程 40 线程；T4 固定 SM clock 1590 MHz（nvidia-smi -lgc）"],
        ["STREAM Triad 实测", "CPU 98.6565 GB/s（40 线程，10 次）；T4 225.2096 GB/s（20 次 CUDA event）；67,108,864 doubles/数组"],
    ],
    widths_cm=[3.0, 12.3], font_size=8.8,
    caption="表 3-1　硬件、软件与测量环境（原文：results/raw/env/environment.txt）",
)
i.heading2("3.2 输入数据集与出处、版本、许可")
i.p("完整 URL、下载日期、原 tar.gz/转换后 SHA-256、修改说明见资料仓库 docs/data_sources.md 与 results/raw/manifests/*.json；此处给出规模摘要。SuiteSparse 矩阵的许可为 CC-BY-4.0（https://sparse.tamu.edu/about，2026-12-27 访问），对应 Davis & Hu (ACM TOMS 38(1), 2011) 与 Kolodziej et al. (JOSS 4(35), 2019) 的引用要求；HPCG 为 BSD-3-Clause；合成矩阵由本项目生成。")
rows = []
for _, r in HEAD.iterrows():
    ds = r["dataset"]
    if r["family"] == "HPCG":
        origin = "HPCG 3.1 64³"
    elif r["family"] == "SuiteSparse":
        origin = "SuiteSparse"
    else:
        origin = "synthetic (seed 20261227)"
    rows.append([short.get(ds, ds), origin, f"{int(r['nrows']):,}", f"{int(r['nnz']):,}",
                 f"{r['avg_nnz_per_row']:.2f}", f"{int(r['max_nnz_per_row'])}"])
i.table(["数据集", "来源", "行数", "nnz", "均值/行", "最大/行"], rows,
        widths_cm=[2.5, 3.5, 1.9, 2.4, 1.8, 1.6], font_size=8.2,
        caption="表 3-2　14 个基准数据集（nrows=ncols；最小值/许可/哈希见 manifest 与 data_sources.md）",
        note="注：7 个 SuiteSparse 矩阵包括 HB/bcsstk14、HB/bcsstk18、SNAP/email-Eu-core、SNAP/wiki-Vote、SNAP/cit-HepPh、DIMACS10/coAuthorsDBLP、SNAP/web-Google；HPCG 64³ 由 HPCG 的 GenerateProblem/WriteProblem 生成并转换；6 个合成矩阵使用同一 seed 20261227、相同 n=250,000、U(0.5,1.5) 值域，只改变 mean nnz/row。")
i.p("合成矩阵的生成方式为 scipy.sparse.random 在 250000×250000 中均匀随机选位置（有放回，CSR 化时合并重复），因此每行 nnz 服从近似 Poisson(λ)，实际均值精确为 4.000…128.000（见表 3-2）。HPCG 64³ 矩阵的 6,859,000 个非零元中最小行 8、最大 26.165 均值 / 27 最大，是真实 27-point 三维邻接；这是本报告中最接近课程/真实 HPC 场景的输入。原 A.dat（261,529,000 字节）不进入 Git，只保存哈希和转换脚本：docs/HPCG_REAL_MATRIX.md 给出再生步骤。")
i.heading2("3.3 测法、预热、重复与正确性")
i.p("计时框架为同一 C++/CUDA 程序内：先做 3 次 warmup，再计时 10 次，取得该“轮”的中位数；每个配置独立重复 3 轮。对 CPU 使用 std::chrono::steady_clock 包住单次 kernel 调用（不含矩阵加载/CSV 写）；对 GPU 使用 CUDA events 包住 kernel launch 到同步（核内时间，不是主机端 sleep）。最终报告每一个数据点取三轮中位数的中位数，并同时给出轮内 min/max 与轮间 CV（cpu_summary.csv / gpu_summary.csv）。GPU 的三轮为锁频后的三轮；未锁频的首轮（gpu_full 与未锁频 gpu_r2/r3）在资料仓库中不参与本报告。")
i.p("正确性判据：每个矩阵对每个 kernel 都以 CPU scalar 的输出 y_ref 为参考，计算相对 L2 误差（阈值 1e-12），并在 CSV 里保留 rel_l2 与 max_rel_err。588 行计时结果（3×14×9 CPU + 3×14×5 GPU）全部通过；实测最大相对 L2 为 5.94e-16、最大 max_rel_err 为 9.17e-12（后者来自接近零的分量分母）。test_spmv 另含一个可手算的 3×3 例子（期望 [5,6,19]）和一个 257×193、含全零行的随机矩阵，覆盖空行与尾块；所有测试在本地 g++/AVX-512 构建与云端 g++/AVX-512 构建上都为 ALL TESTS PASSED (AVX-512)。不同 kernel 的相对 L2 差异来自浮点加法结合律的重排（AVX-512 双累加器、GPU warp 树形归约），不是数学偏差。")
i.p("基线选择与加速比口径：CPU 基线是单线程 csr_scalar；GPU 基线是 gpu_thread_per_row；分别记为 S_cpu = P_best_CPU / P_csr_scalar 与 S_gpu = P_best_GPU / P_gpu_thread_per_row。我们还报告 GPU best / CPU best 的跨设备比，但最终不将它与加速比混为一谈。所有吞吐为 GFLOP/s（2 flop/nonzero），不是“多线程数×单线程吞吐”的理论值。线程伸缩测试单独在 avg64 和 HPCG 64³ 上做 1,2,4,8,16,20,24,32,40 线程（每线程点 7 次计时+2 warmup 的中位数，仅作趋势）；所有 headline 对比都用 40 线程。")

# ---------------------------------------------------------------------------
# Four: 结果与分析
# ---------------------------------------------------------------------------
s4 = headings["四、结果与分析"]
i = Ins(s4._p)
i.heading2("4.1 正确性与完整结果表")
i.p("先看正确性再看性能：三轮全部 588 个计时 CSV 行均完成 y 与 y_ref 比较，rel_l2 最大 5.94e-16、max_rel_err 最大 9.17e-12；单测和手算 3×3 案例通过。下面的表 4-1 给出本轮 14 个工作负载上的最佳 CPU/GPU 吞吐、相对各自基线的加速比以及 GPU/CPU 比。它是本报告的“主结果表”；每个 kernel 的完整九列/五列数据在资料仓库 results/summary/cpu_gflops_wide.csv、gpu_gflops_wide.csv 以及 results/raw 的原始 CSV 中。")
i.table(
    ["数据集", "CPU 标量", "CPU 最佳", "CPU 加速", "GPU thread/row", "GPU 最佳", "GPU 加速", "GPU/CPU"],
    [
        [short.get(r.dataset, r.dataset), f"{r.cpu_baseline_gflops:.2f}", f"{r.cpu_best_gflops:.2f}",
         f"{r.cpu_speedup_over_scalar:.2f}×", f"{r.gpu_baseline_gflops:.2f}",
         f"{r.gpu_best_gflops:.2f}", f"{r.gpu_speedup_over_threadrow:.2f}×", f"{r.gpu_over_cpu_best:.2f}×"]
        for r in HEAD.itertuples()
    ],
    widths_cm=[2.8, 1.8, 1.8, 1.5, 1.95, 1.85, 1.5, 1.45], font_size=7.6,
    caption="表 4-1　14 个数据集上的最佳实现与相对基线加速比（三轮中位数；单位 GFLOP/s）",
    note="CPU 最佳 kernel 分布：scalar_omp_static 6/14、scalar_omp_dynamic 5/14、avx512_omp_dynamic 2/14、avx512_omp_static 1/14；GPU 最佳：subwarp4 6/14、subwarp8 4/14、subwarp16 3/14、warp32 1/14。两种基线：CPU=单线程 csr_scalar，GPU=gpu_thread_per_row。",
)
i.p("表 4-1 读法：CPU 最佳相对标量基线的几何平均加速为 15.46×，范围 3.93×（email-Eu-core）到 23.94×（syn avg128）；GPU 最佳相对 thread-per-row 的几何平均加速为 2.33×，范围 1.16×（syn avg4）到 4.64×（syn avg64）；GPU best/CPU best 的几何平均为 1.72×，但最低只有 1.01×（email-Eu-core）、最高 3.59×（syn avg128）。这说明“GPU 一定压倒 CPU”不成立：低行数/高度偏斜的图数据会削弱 GPU 的优势，且小规模下归约与调度开销占比高。")
i.p("跨轮稳定性：对每个数据集选取三轮中位数中的最佳 kernel 后，CPU 与 GPU 的最大 round CV 都约 3.2%；多数在 1–3%。round CV 最大 58% 的单个点出现在非最佳 CPU kernel sell_c32_omp/syn avg32（一个轮次异常），未进入 headline；报告没有把该点当作 kernel 结论。GPU 首轮未锁频时曾出现 24–32 GFLOP/s 的大幅落点（subwarp16/avg64 32.4→26.6→24.1），用 nvidia-smi -lgc 1590,1590 后重测三轮为 31.71/31.74/33.34；锁频是 GPU 部分可重复性的关键。")

i.heading2("4.2 CPU：多线程是主要收益，纯 AVX-512 gather 和 SELL-C 都是负结果")
i.p("表 4-2 选取 4 个代表性负载（真实 HPCG、合成 avg64、不规则 web-Google、工程矩阵 bcsstk18）展示各 CPU kernel 的绝对 GFLOP/s；图 4-1 则给出相同四个负载的相对标量加速比（便于看出“台阶”）。")
rows = []
for ds in ["hpcg_64cube_27pt", "syn_n250000_avg64", "web-Google", "bcsstk18"]:
    c = CPU_W.loc[ds]
    rows.append([short[ds], f"{c['csr_scalar']:.2f}", f"{c['csr_scalar_omp_static']:.2f}",
                 f"{c['csr_scalar_omp_dynamic']:.2f}", f"{c['csr_avx512']:.2f}",
                 f"{c['csr_avx512_omp_static']:.2f}", f"{c['csr_avx512_omp_dynamic']:.2f}",
                 f"{c['sell_c16_omp']:.2f}"])
i.table(["数据集", "scalar", "OMP scalar static", "OMP scalar dynamic", "AVX-512 单线程",
         "AVX-512 OMP static", "AVX-512 OMP dynamic", "SELL-C16 OMP"], rows,
        widths_cm=[2.3, 1.15, 1.65, 1.75, 1.55, 1.8, 1.8, 1.75], font_size=7.6,
        caption="表 4-2　代表性 CPU kernel 吞吐（GFLOP/s；40 线程列均用 OMP_NUM_THREADS=40）")
i.image("fig_ladders.png", 15.0)
i.caption("图 4-1　CPU（上）与 GPU（下）优化阶梯：相对各自基线的加速比；四个代表负载。CPU 的阶跃主要出现在 OpenMP 一行，GPU 的阶跃取决于子 warp 分组。")
i.p("从表 4-2 和图 4-1 上可读出三点。第一，CPU 从单线程 scalar 到 40 线程 OMP scalar 的加速远大于向量化带来的变化：例如 HPCG 64³ 从 1.48→22.11 GFLOP/s（14.9×）、avg64 从 0.39→8.62（22.1×）、web-Google 0.34→6.71（19.7×）。OpenMP 把 20 个物理核/40 个逻辑线程都用于独立行，行间没有依赖；这是规则的行级并行收益。")
i.p("第二，纯 AVX-512 gather 是明确的负结果：在 14/14 个矩阵上，单线程 csr_avx512 都慢于 csr_scalar（平均只有标量的约 0.71×，最差 bcsstk18 的 0.52×、最好 avg64 的 0.87×）。原因不是 vector ALU 不够，而是 _mm512_i32gather_pd 对不可预测列索引逐个发起的间接加载、以及短行（4–16 个 nnz）只有 1–2 个 16-wide 向量，固定开销占比高；向量化把指令数降了下来，却把瓶颈推向更昂贵的随机 load 带宽/延迟。这个结果与“一行内 gather 是低效的”相符。把 AVX-512 再叠加 40 线程时，它在 avg64、avg128、HPCG 这三个相对“长行或规则”的矩阵上拿到最佳（9.27、9.27、22.26，分别比 scalar OMP dynamic 的 8.94、8.82、20.41 好约 3.7%、5.1%、9.1%）；在其余 11 个矩阵上并未胜出。因此“AVX-512 向量化”不是必然 2× 的开关，必须与行长分布和调度结合，不能只报最好的一个例子。")
i.p("第三，SELL-C 也不是普遍赢家。表 4-2 中 HPCG 的 SELL-C16 为 22.23 GFLOP/s（与 scalar OMP 22.11 接近），但 avg64 只有 7.21（vs 9.27 最佳），bcsstk18 10.51（vs 21.10），web-Google 1.65（vs 6.71）——在所有 14 个矩阵上 SELL-C16 都优于单线程 scalar（这是它排序重排/跨行 simd 的收益），但都不如最好的 CPU 多线程 kernel（0/14）；其填充导致额外 nnz 工作（尤其偏斜图）且重排破坏了 CSR 的原始访存局部性。build_sell_c 的排序/重排耗时在 avg64 的一个 C=16 chunk 构建约 0.78 s（日志），比单次 SpMV 的毫秒级大两个数量级；只有当同一矩阵会被重复乘很多次（如 CG 的多次迭代）时，预处理成本才可能摊薄。我们的默认结论是：在这些 14 个行内索引随机的矩阵上，先做好行级 OpenMP + 数据布局的缓存友好比“上 SELL-C 名字”更重要；不能凭直觉宣称它更快。")
i.p("此外，表 4-1 中最佳 CPU kernel 绝大多数是 scalar_omp_static/dynamic（合计 11/14），AVX-512 OMP 只拿 3/14。出于报告可读性，图 4-1 只画代表负载；全量 14 行×9 kernel 表在 results/summary/cpu_gflops_wide.csv。我们保留并公开全部负结果（如单线程 AVX-512、SELL-C 的坏 case），因为优化空间里“没赢”的实测同样重要。")
i.heading2("4.3 稀疏度扫描与 GPU：行长分布决定 kernel 选择")
i.image("fig_sparsity.png", 14.8)
i.caption("图 4-2　n=250,000 的 6 个合成矩阵：1 线程标量 CPU、最佳 CPU、GPU thread-per-row、最佳 GPU 的 GFLOP/s 随平均 nnz/row 的变化（三轮中位数）")
i.p("图 4-2 中，CPU 最佳从 avg4 的 12.55 GFLOP/s 降到 avg128 的 9.27；同期矩阵数据量从约 16 MB 增到 388 MB，后者超过 33 MiB L3，缓存复用显著下降。GPU 最佳则从 21.91 升到 33.29 GFLOP/s：行长增加时，一个 row 内可供 warp/subwarp 合并访问的非零元更多，固定开销（warp 归约、启动、索引）被摊薄，长行也更适合 warp32；但 avg4 仍以 subwarp4 最好（21.91）。四种 GPU 映射在 14 个数据集上“最佳”的次数为 subwarp4 6、subwarp8 4、subwarp16 3、warp32 1，说明不存在一个最优 G；生产中应按矩阵 profile 或运行时自动调参选择。")
rows = []
for ds in ["hpcg_64cube_27pt", "syn_n250000_avg64", "web-Google", "bcsstk18"]:
    g = GPU_W.loc[ds]
    rows.append([short[ds], f"{g['gpu_thread_per_row']:.2f}", f"{g['gpu_warp32_per_row']:.2f}",
                 f"{g['gpu_subwarp16']:.2f}", f"{g['gpu_subwarp8']:.2f}", f"{g['gpu_subwarp4']:.2f}"])
i.table(["数据集", "thread/row", "warp32", "subwarp16", "subwarp8", "subwarp4"], rows,
        widths_cm=[2.7, 2.0, 1.8, 2.1, 1.9, 1.9], font_size=8.0,
        caption="表 4-3　代表性 GPU kernel 吞吐（GFLOP/s；T4，SM clock 1590 MHz，3 轮中位数）")
i.p("GPU 上几个有代表性的对比：HPCG 64³ 的 thread-per-row 为 13.44、warp32 为 26.31、subwarp4 为 34.13（相对 GPU 基线 2.54×）；avg64 的 thread-per-row 仅 6.84，而 subwarp16 达到 31.74（4.64×）；web-Google（高度不规则、平均 5.57 nnz/行）最好只有 7.80（subwarp8，1.32×）。coAuthorsDBLP 与 cit-HepPh 等图矩阵中 subwarp4 最好，而平均 nnz 更高/最大行长更大的 email-Eu-core 与 wiki-Vote 由 subwarp16 胜出：在偏斜图上，较少的组（多 lane 协作）能吸收个别很长行的归约成本，但会增加短行空转。此权衡无法通过单个“平均 nnz”完全解释，必须看行长方差/最大行长。")
i.p("与 CPU 最佳对比，GPU 在大规模/长行/规则矩阵清楚领先（avg16–avg128 为 2.8–3.6×，HPCG 1.53×），但在 email-Eu-core 只有 1.01×（6.367 vs 6.284）、cit-HepPh 1.07×、web-Google 1.16×、wiki-Vote 1.17×：这些矩阵的 nnz 量不大或高度偏斜，GPU 的 40 SM/成千上万 warp 的并行度并没有被填满，thread-per-row 与子 warp 的负载不均、归约和启动开销抵消了带宽优势。结论不是“GPU 更好”或“CPU 更好”，而是：架构匹配要由行数、平均行长、行长偏斜与总 nnz 共同决定。")
i.heading2("4.4 线程伸缩：40 逻辑线程不是线性等于 40×")
i.image("fig_threads.png", 15.4)
i.caption("图 4-3　CPU 线程伸缩（avg64 与 HPCG 64³；scalar+OpenMP 与 AVX-512+OpenMP 的 static 版本；1–40 线程）")
i.p("在 HPCG 64³ 上，scalar 路径从 1 线程的 1.43 升到 40 线程的 22.30 GFLOP/s（15.6×），AVX-512 路径从 0.99 升到 22.30（22.5×）；avg64 上 scalar 从 0.39 到 8.60（22.1×），AVX-512 从 0.44 到 8.94（20.3×）。20 线程时 HPCG scalar 已到 20.88 GFLOP/s，40 线程只再快 6.8%——SMT 的第二个硬件线程主要隐藏延迟，对带宽受限的 SpMV 贡献有限。两条曲线在 24 线程都有明显回落（HPCG scalar 20.88→17.65，AVX-512 18.02→16.65；avg64 7.09→5.53 等），之后 32/40 恢复；这与 OMP_PROC_BIND=close 在只有 20 个物理 core place 时对超线程的放置/调度不均一致，属于该 OpenMP runtime/绑核策略的实测现象，未在本文中进一步调 OS 调度参数。所有 headline 结果统一用 40 线程，不取每个矩阵的“最优线程数”，以免方法不一致。")
i.heading2("4.5 Roofline：带宽是主约束，经验 STREAM 线不是硬天花板")
i.p("表 4-1 的最佳点与 STREAM 数据可以对照。图 4-4 对受控的 6 个合成 avg 点画出 AI（0.125–0.165）与 GFLOP/s 的关系，并叠加 CPU/GPU 的 STREAM Triad 经验屋顶（98.66/225.21 GB/s×AI）。所有合成点都在带宽斜线附近或下方：CPU 实测为经验带宽屋顶的 57–102%，GPU 为 72–90%。例如 avg64 的 GPU best 31.74、roof=225.21×0.1633≈36.8，达到约 86%；HPCG 真实矩阵的 GPU best 34.13、AI≈0.1586、roof≈35.7（215.2 vs225.2 GB/s 约 95.6%），是本文最接近带宽上限的结果。")
i.image("fig_roofline.png", 14.8)
i.caption("图 4-4　合成稀疏度扫描的 Roofline 对照（横轴为 2·nnz / compulsory_bytes；斜线为同机 STREAM Triad 实测带宽×AI；CPU/GPU 点分别是最佳 kernel 的三轮中位数）")
i.p("低于 roof 的原因分两类：算术强度/访存模式（随机 gather 的 x 访问不能像 STREAM 一样连续流式；即使在带宽受限区，实际可达的 DRAM 带宽也低于 Triad 的 98.7/225.2 GB/s）和负载/并行度（真实图矩阵的偏斜、行长不均与低占用）。例如全部 14 个点中，GPU 的 email-Eu-core 只有其经验带宽屋顶的 18%、web-Google 的 26%；CPU 的 email-Eu-core 仅 40%。这些点用小数据量和高偏斜，难以填满整个 GPU 的 SM，说明“带宽屋顶”只是必要上界，不是充分解释。")
i.p("高于经验线的点并不是“超过硬件物理峰值”：CPU 的 bcsstk18（1.42×线）、cit-HepPh（1.31×）、HPCG（1.42×）以及 avg4（1.02×）在重复运行中有部分矩阵/x 数据驻留 L3（例如 HPCG 矩阵 86.5 MB 略大于 L3 33 MiB，但 10 次连续计时时仍有缓存复用，且 x 仅 2 MB），使按 compulsory 字节算出的“有效带宽”大于只由 STREAM 一条顺序扫描实测的 DRAM 带宽。加上 x 的真实读取或使用理论峰值后这些比值会下降，但也会掩盖缓存复用；我们没有用任何一点去宣称超峰值，而是把它作为“compulsory 字节模型 + STREAM 经验线只是近似”的证据。Roofline 的正确用法在此得到验证：SpMV 的 AI 远小于拐点，优化重点应放在减少/重叠字节搬运和负载均衡，不是堆 FP64 FMA 峰值，也不可能靠向量化把带宽受限内核“算快”两倍。")
i.heading2("4.6 HPCG 真实负载与集成尝试：VALID 但不快的负结果")
i.p("真实 HPCG 64³ baseline（同机 40 线程，本机一次 HPCG 运行得到的 VALID 报告）为：HPCG rating 1.3944 GFLOP/s、raw Total 1.41513 GFLOP/s、总时间 10.0773 s。时间分解为 DDOT 0.019381 s、WAXPBY 0.012973 s、SpMV 0.113171 s、MG 9.93080 s（图 4-5）；MG 占 98.55%，SpMV 仅 1.12%。这份 baseline 默认调用的是 reference ComputeSPMV/ComputeMG，HPCG 报告也提示 “Reference version of ComputeSPMV used … suboptimal”。在这个真实工作负载上，用同一 A.dat 转换得到 14 个数据集中的 HPCG 矩阵，独立 spmv_bench 测得最佳 CPU 22.26 GFLOP/s（csr_avx512_omp_static）与 GPU 34.13 GFLOP/s（gpu_subwarp4），分别约为 raw SpMV baseline 18.55 的 1.20× 与 1.84×；这是“同矩阵、独立计时上下文”的对比，不能直接当作 HPCG 内 1.20×/1.84×。")
i.image("fig_hpcg_breakdown.png", 15.2)
i.caption("图 4-5　HPCG 64³ baseline 的时间分解（log 横轴；MG 9.93 s 占 98.55%，SpMV 0.113 s 占 1.12%）")
i.p("为了回答 RQ4，我们将自己写的 ComputeSPMV 接入 HPCG 做了临时集成（不进入核心提交）。结果汇总如下表 4-4。4 路标量累加的 Raw SpMV 18.6406 与基线 18.5458 只差 0.5%，总时间反而在噪声内变差，rating 1.3917；它证明 reference 在 40 线程下已经带宽受限，不奇缺 FMA 依赖。把紧凑 CSR + AVX-512 + OpenMP 接到 ComputeSPMV 的第一版得到 INVALID：原因是 HPCG 的 TestCG 会就地放大矩阵对角线来测谱收敛，A.optimizationData 的 CSR 副本却仍含旧对角元；我们在副本上做 8 个采样对角元的 O(1) 检查并在变更时回退 reference 后，Spectral Convergence Tests 通过、HPCG 最终 VALID——但该路径 Raw SpMV 15.1226 GFLOP/s、SpMV 0.138789 s，比 reference 18.5458 / 0.113171 慢约 18%。")
rows_h = []
for fn, label in [("hpcg64_base.txt", "reference baseline"),
                  ("hpcg64_unroll4apt.txt", "4-way scalar accumulate"),
                  ("hpcg64_integrated_avx512_valid_but_slower.txt", "compact-CSR AVX-512 OMP (diag fallback)")]:
    r = HPCG[HPCG.file == fn].iloc[0]
    rel = r.gflops_Raw_SpMV / float(HPCG.loc[HPCG.file == "hpcg64_base.txt", "gflops_Raw_SpMV"].iloc[0])
    rows_h.append([label, "是" if str(r.valid) == "VALID" else "否", f"{r.gflops_Raw_SpMV:.4f}", f"{r.time_SpMV:.6f}",
                   f"{r.time_Total:.4f}", f"{r.rating:.4f}" if pd.notna(r.rating) else "—", f"{rel:.3f}×"])
i.table(["配置", "有效", "Raw SpMV GFLOP/s", "SpMV/s", "总/s", "Rating", "相对 SpMV"],
        rows_h, widths_cm=[4.4, 1.25, 1.9, 1.55, 1.45, 1.45, 1.45], font_size=7.8,
        caption="表 4-4　HPCG 64³ baseline 与两次临时集成尝试（同一 40 线程、同机；完整报告在 results/raw/hpcg_reports/）",
        note="注：第一次紧凑 CSR/AVX-512 集成因未处理 TestCG 对角线修改而 INVALID（报告保留但不计入本表）；修改后 VALID 但比 reference 慢，故未进入核心仓库。HPCG rating 与 raw total 的差别来自 HPCG 的加权/验证阶段测量口径；本表只比较同口径的 raw SpMV。")
i.p("这个负结果与 Amdahl 分析一致地给出了真实边界：SpMV 只占 HPCG 64³ 总时间的 1.12%，即使把它优化到 0 秒，总时间也只从 10.0773 降到约 9.9641 s，按时间倒数估算 rating 最多约 1.410 GFLOP/s（相对 1.3944 约 +1.1%）；而实际应用的瓶颈是 MG 9.93 s。要把“独立 kernel 的 GFLOP/s 提升”转化为“HPCG 的分数提升”，必须优化 ComputeMG/smoother、减少 Halo/同步、并处理验证期间对矩阵的可变修改；本文把这一点明确写为未完成/下一步，而不是将微基准数据包装成端到端成果。")
i.heading2("4.7 可重复性、有效性与局限")
i.p("可重复性：全部 code/CSV/manifest 在核心仓库与资料仓库；三轮独立重复。所选择的“最佳 kernel”在 CPU/GPU 上的跨轮 CV 均不超过 3.2%；图/表由 analysis/build_summary.py 与 make_figures.py 从 raw CSV 自动重算，不做手工拷贝。所有输入可用 SHA-256 校验；HPCG 64³ 可用 docs/HPCG_REAL_MATRIX.md 再生。")
i.p("局限：① 主实验为单机 40 vCPU + 1×T4；4.8.5 已补两节点 MPI（2×40 vCPU，每节点 1rank ×20/40 线程）的 HPCG 强/弱扩展；4.8.6 又补两节点×双 T4 的等 nnz 行分区数据并行 SpMV（x 全向量复制、计时内无 Halo，1.96–1.99×）；仍未做 x 也分布式的完整 multi-GPU/Halo 求解器、>2 节点或 GPU 版 HPCG 端到端；② CPU 侧该 VM 的 vPMU 未暴露：虽然把 perf_event_paranoid 从 4 调到 1 并安装 linux-tools，perf stat 的 cycles/instructions/cache-misses 仍是 <not supported>，故 CPU 带宽分析依赖 STREAM 与 compulsory 字节模型；GPU 侧已用 Nsight Compute 实测 DRAM 字节（4.8.2）；③ 外部基线已补 GPU 的 cuSPARSE default（4.8.3）和 CPU 的 oneMKL 2026.3 default（4.8.4），但两者都只测了默认算法/hint，未做厂商库全部配置的 tuning，且不能将“我方 best”外推为全面超过厂商库（HPCG CPU 上 oneMKL 反而 36.23 vs 19.66）；④ 真实图矩阵大多 sparse directed graph，并不是数值求解器里的 PDE 矩阵，但有代表性；HPCG 64³ 补足了规则 27-point 的真实案例；⑤ 只测了 preformat SELL-C，且构建时间不计入每次 SpMV（已提前说明）；⑥ HPCG 集成失败路径说明“微基准 ≠ 应用”，生产级集成需要 further work。")
i.p("反直觉结果的价值：本报告的核心学习不在于得到最大数字，而在于用可复现数据识别出：单线程 AVX-512 gather 在 14/14 个矩阵上更慢、SELL-C 在 14/14 个矩阵上输给最佳多线程、GPU 在 email-Eu-core 上只比 CPU 快 1%，HPCG 集成 VALID 却更慢。如果只挑一个最快 case 报告，会得出相反的工程决策。")

i.heading2("4.8 补充验证：控制变量、Nsight 字节审计与厂商库外部基线")
i.p("在初版提交之后，我们又针对三类“最可能被严格评审追问”的问题补做了实验：① 原 4.3 的稀疏度扫描同时改变了行长和总工作集，无法判断因果；② Roofline 的 compulsory 字节是假设值，不是硬件实测；③ 之前只和自实现基线比较，没有 NVIDIA/Intel 官方库对照。以下结果来自 2026-12-28 重启同一规格云实例后的 session B；跨 boot 的绝对 GFLOP/s 会有约 10% 漂移，所以 cuSPARSE 与 oneMKL 的对照只使用 session B 内同一时间的 own 与厂商库数值，不把它们与表 4-1 的旧 session 绝对值混比。原始结果分别在 results/raw/{same_nnz,skew}_*、results/raw/gpu_20261228_r*、results/raw/cpu_20261228_r*、results/raw/cusparse_r*、results/raw/mkl_r*、results/raw/ncu_metrics*.csv。")
i.heading2("4.8.1 固定总 nnz 与行长偏斜的控制变量")
i.p("原来的图 4-2（n 固定 250,000）从 avg4 到 avg128 时 nnz 从 1M 增到 32M，工作集从约 16MB 增到 388MB，同时越过 33MiB 的 L3；因此“行长变长导致 CPU 吞吐下降”的说法并不成立。为了拆开变量，我们生成两组新矩阵（scripts/prepare_synthetic.py 的 n 可调；新增 scripts/prepare_skew.py）。第一组固定总 nnz=2,000,000，只改变 n 与 mean nnz/row：n=500,000/avg4、250,000/8、125,000/16、62,500/32、31,250/64、15,625/128。第二组固定 n=250,000、nnz=16,000,000、均值 64，只改变行长的对数正态 σ 取 {0,0.5,1.0,1.5}（单位均值、每行随机选择不重复列）；σ=1.5 时最大行已达到 10,266、p99=678，但总 nnz 仍严格为 16,000,000。表 4-5 与表 4-6 先给数据，图 4-6 给两种扫描的全貌。")
same = CONTROL[CONTROL.experiment == "same_nnz"].sort_values("mean_nnz_per_row")
i.table(["mean nnz/row", "nrows", "CPU 最佳 GFLOP/s", "GPU 最佳 GFLOP/s"],
        [[f"{r.mean_nnz_per_row:.0f}", f"{int(r.nrows):,}", f"{r.cpu_best_gflops:.2f}", f"{r.gpu_best_gflops:.2f}"]
         for r in same.itertuples()],
        widths_cm=[2.2, 2.1, 2.7, 2.7], font_size=8.3,
        caption="表 4-5　固定总 nnz=2,000,000：只改变 n 与 mean nnz/row（3 轮中位数）",
        note="六行的 nnz 都严格为 2,000,000；n 从 500k 降到 15,625 时，行均 nnz 从 4 升到 128。随 n 降低，row_ptr 与 y 的行数开销也同比减少（数据总量仍相同）。")
skew = CONTROL[CONTROL.experiment == "skew"].sort_values("sigma_lognormal")
i.table(["lognormal σ", "max nnz/row", "p99 nnz/row", "CPU 最佳 GFLOP/s", "GPU 最佳 GFLOP/s"],
        [[f"{r.sigma_lognormal:.1f}", f"{int(r.max_nnz_per_row):,}", f"{r.p99_nnz_per_row:.0f}",
          f"{r.cpu_best_gflops:.2f}", f"{r.gpu_best_gflops:.2f}"] for r in skew.itertuples()],
        widths_cm=[1.7, 1.9, 1.8, 2.4, 2.4], font_size=8.3,
        caption="表 4-6　固定 n=250,000、nnz=16,000,000、均值 64：只改变行长偏斜（σ=0 的每一行都恰为 64 个 nnz）",
        note="log-normal 行长用 largest-remainder 调整到总 nnz 精确等于 16,000,000；每行用 rng.choice(replace=False) 选择列，避免显式重复。")
i.image("fig_controlled.png", 15.5)
i.caption("图 4-6　控制变量扫描：左为固定总 nnz 的 (n, avg) 扫描，右为固定 n/nnz 的行长偏斜扫描；均为 session B 的三轮中位数")
i.p("固定总 nnz 后，CPU 最佳从 avg4 的 8.43 GFLOP/s 单调升到 avg128 的 39.40（4.67×），GPU 最佳从 10.19 升到 34.62（3.40×）；这与图 4-2 中 n 固定时 CPU 从 12.55 降到 9.27 的方向相反。因此先前的下降至少主要由数据量/缓存（n 固定时 avg 增大使 nnz 32×）与总行数减少（固定 nnz 时 n 从 500k 降到 15.6k 也减少 32×）共同驱动，而不是“行长越长越慢”。在固定 nnz 下，行长越长意味着每行更多次乘加、row_ptr/y 的行数更少、AVX-512/warp 的向量填充率与并行度更高，带宽利用也更充分。这个控制变量实验修正了解释：行长与工作集是两条独立轴，不能从单条 n 固定的平均 nnz 曲线直接归因。")
i.p("行长偏斜的扫描给出了第二条独立的发现。在 row 均值固定 64 时，σ 从 0 到 1.5 使最大行从 64 增到 10,266、p99 从 64 增到 678，但最佳 CPU 吞吐只从 9.51 变到 9.04（-5%），最佳 GPU 从 34.11 变到 31.64（-7%）：整体不是灾难性的，因为绝大多数行仍接近均值，负载均衡的最坏尾部只占很小比例的非零元。然而固定 group 的 gpu_subwarp4 从 26.7 降到 19.2（约 -28%），而 warp32 或 subwarp16 在 σ=1.0/1.5 仍可到 30–32 GFLOP/s；σ=0（每行恰 64）时最好的 CPU 甚至是 sell_c32_omp（9.51），说明 SELL-C 的收益依赖“行长高度整齐”，在真实偏斜图上则被重排/padding 的代价抵消。这也再次说明 kernel 选择必须按矩阵 profile（平均、最大、p99、行长分布），不能只用一个平均 nnz。")

i.heading2("4.8.2 Nsight Compute：用硬件计数器审计 compulsory 字节")
i.p("我们用 T4 上的 Nsight Compute 2025.1.1.0 对 14 个数据集各自的最佳 GPU kernel 做单次 launch 的 profiling（命令入口见 materials/analysis/ncu_all.py；raw metrics 在 results/raw/ncu_metrics.csv）。采集了由硬件计数器直接给出的 dram__bytes_read.sum、dram__bytes_write.sum、gpu__dram_throughput.avg.pct_of_peak_sustained_elapsed、gpu__time_duration.sum、lts__t_sectors_op_read.sum、sm__throughput.avg.pct_of_peak_sustained_elapsed。NCU 的 replay 会改变单次时长，故下表只用实测 DRAM 字节、由它重算的 AI 与 NCU 的“% of peak”来衡量带宽利用，不用 NCU 的绝对时间替换前文 benchmark 的 median。")
ncu_sort = NCU.sort_values("bytes_ratio", ascending=False).copy()
ncu_sort["peak_pct"] = ncu_sort["gpu__dram_throughput.avg.pct_of_peak_sustained_elapsed"]
i.table(["数据集", "实测 DRAM MB", "compulsory MB", "实测/compulsory", "DRAM GB/s", "峰值 %"],
        [[short.get(r.dataset, r.dataset), f"{r.dram_bytes/1e6:.1f}", f"{r.compulsory_bytes/1e6:.1f}",
          f"{r.bytes_ratio:.2f}×", f"{r.ncu_gbps:.1f}",
          f"{r.peak_pct:.1f}%"] for r in ncu_sort.itertuples()],
        widths_cm=[2.45, 1.55, 1.75, 1.55, 1.55, 1.35], font_size=7.8,
        caption="表 4-7　Nsight Compute 实测的 DRAM 字节与峰值带宽利用率（每行是各自最佳 GPU kernel，单次 launch，应用 replay 前的硬件计数）",
        note="compulsory MB=12·nnz+8·(n+1)+8·n；实测 DRAM MB=dram__bytes_read.sum+dram__bytes_write.sum。峰值 % 为 NCU 的 gpu__dram_throughput.avg.pct_of_peak_sustained_elapsed；T4 峰值 320 GB/s 与之对应。NCU 的时长包含 replay 开销，故未把其 GFLOP/s 与表 4-1 混用。")
i.image("fig_ncu.png", 15.5)
i.caption("图 4-7　左：NCU 实测 DRAM 字节 / compulsory 模型（网页图 web-Google 达 5.05×）；右：真实 DRAM 字节重算 AI 后的 Roofline（实线 T4 320 GB/s 峰值，虚线为同机 STREAM Triad 225.2 GB/s）")
i.p("实测 DRAM 字节是 compulsory 的 1.40–5.05×：14 个数据集中只有 HPCG 64³ 的比值最低（1.43×）而达到 286.2 GB/s、91.3% T4 峰值；web-Google 实测 383.4MB 对 compulsory 75.9MB（5.05×），因为其 n=916,428、x=7.33MB 已超过 T4 的 L2（4MB），随机图列索引导致每次 x 访问带来 cache-line 之外的重复流量，真实 AI≈0.0266 flop/B；它的 DRAM 吞吐其实有 265.9 GB/s（83.5% 峰值），GFLOP/s 低是因为分母（AI）更低，并非“带宽没用满”。email-Eu-core（13.1%）、wiki-Vote（24.0%）、bcsstk14（30.1%）等小/偏斜矩阵则是真正用不满峰值（占用率/SM 工作少与负载不均），与 4.5 的 compulsory 分析相互印证。")
i.p("这项审计有三个直接结论：第一，4.5 的 compulsory 线是保守下界，真实 AI 更低，用实测字节画的 Roofline 更陡、GPU 点更贴近峰值线；HPCG 64³ 的 GPU kernel 距 T4 的物理 DRAM 峰值只剩约 9% 的余量，进一步“优化 SpMV kernel”收益很有限。第二，web-Google 等真实图的低 GFLOP/s 主要是随机 x 访问和低 AI，并不是某个子 warp 配置没选对；第三，NCU 也显示 t4 的 shader/SM throughput 远低于 DRAM（HPCG 47% vs DRAM 91%），进一步确认这是 memory-bound 而不是 compute-bound。CPU 侧则未能取得硬件计数器：我们把 perf_event_paranoid 从 4 调到 1 并安装了 linux-tools，但该 VM 的 vPMU 未暴露，perf stat -e cycles,instructions,cache-misses 全部返回 <not supported>（仅 task-clock 等软件事件可用）。因此 CPU 的数字仍是模型+STREAM，不伪造“实测 CPU 字节”；这是明确的局限，而 GPU 侧已用 NCU 补齐。")

i.heading2("4.8.3 cuSPARSE 默认 CSR SpMV 外部基线")
i.p("同为 session B、同一 T4 锁频与相同 x/CSR 数据（为满足 cuSPARSE API 对 row/column 索引等宽的要求，基线用的 col_idx 转为 int64；我们的 kernel 仍用 int32，故这对基线略不利；cuSPARSE 使用 CUDA 12.8 cusparseSpMV 的 CUSPARSE_SPMV_ALG_DEFAULT，未做算法调优）。我们重测了自己的 5 个 GPU kernel 三轮取 median，再和 cuSPARSE default 的三轮 median 比较。表 4-8 给每个数据集的数据，图 4-8 给比值。")
cmp = CUSP.sort_values("own_over_cusparse")
i.table(["数据集", "我方最佳 GPU GFLOP/s", "cuSPARSE GFLOP/s", "我方 / cuSPARSE"],
        [[short.get(r.dataset, r.dataset), f"{r.own_gflops:.2f}", f"{r.cusparse_gflops:.2f}",
          f"{r.own_over_cusparse:.2f}×"] for r in cmp.itertuples()],
        widths_cm=[2.8, 2.7, 2.5, 2.4], font_size=8.0,
        caption="表 4-8　session B 中我方最佳 GPU kernel 与 NVIDIA cuSPARSE 默认 CSR SpMV 的吞吐对照（3 轮中位数）",
        note="我方最佳 kernel 的逐数据集名称见 results/summary/gpu_vs_cusparse.csv。相同矩阵数据与 x；cuSPARSE 的索引宽度转换（col_idx→int64）使其内存流量略大。该对照不是对 cuSPARSE 的全面评测，只说明在这一 GPU、这些矩阵上默认库基线的位置。")
i.image("fig_cusparse.png", 14.6)
i.caption("图 4-8　session B：我方最佳 GPU kernel / cuSPARSE 默认 SpMV 的 GFLOP/s 比值（几何平均 1.42×；14/14 均大于 1）")
i.p("结果：14/14 个数据集我方最佳 GPU kernel 都高于 cuSPARSE default，比值几何平均 1.42×、范围 1.02×（web-Google）到 2.51×（bcsstk14）；HPCG 64³ 为 34.17 vs 26.21 GFLOP/s（1.30×），syn avg64 为 31.36 vs 25.40（1.23×），bcsstk14 18.11 vs 7.22（2.51×）、email-Eu-core 7.23 vs 3.13（2.31×）。这说明我们的 subwarp/warp 设计不是“只比自写标量快”的自我循环：在相同 T4、相同矩阵和 x 下，它也能超过 NVIDIA 官方默认 CSR SpMV。需要保留的限定：我们没有调 cuSPARSE 的 algorithm hint、行/列索引联合类型与预处理器；它只是 default 配置的一个外部基线，不是 cuSPARSE 在全部配置下的最优值。")
i.heading2("4.8.4 反过来的 CPU 外部基线：Intel oneMKL 的 CSR SpMV")
i.p("GPU 侧我们赢了 cuSPARSE default；CPU 侧也必须接受同等的外部基线检验。我们在同一 session B、同一台 40 vCPU Xeon 上，从 PyPI 安装 Intel oneMKL 2026.3（pip 包 mkl/mkl-include/mkl-devel，版本输出为 oneAPI Math Kernel Library 2026.3-Product），用 g++ -O3 -march=native -fopenmp 编译 bench/bench_mkl.cpp；该程序用同一二进制 CSR、同一 x、同一 3 warmup+10 计时×3 轮的计时框架（mkl_sparse_d_create_csr → mkl_sparse_set_mv_hint → mkl_sparse_optimize，只计 mkl_sparse_d_mv 调用；mkl_set_num_threads(40)，OMP_NUM_THREADS/MKL_NUM_THREADS=40）。MKL 要求 MKL_INT row_ptr，我们将 int64 row_ptr 转成 int32（nnz<2^31，不改变数值）；col_idx 仍是同一 int32 数组。")
mkl = MKL.sort_values("own_over_mkl")
i.table(["数据集", "我方 CPU 最佳 GFLOP/s", "oneMKL GFLOP/s", "我方 / oneMKL"],
        [[short.get(r.dataset, r.dataset), f"{r.own_gflops:.2f}", f"{r.mkl_gflops:.2f}",
          f"{r.own_over_mkl:.2f}×"] for r in mkl.itertuples()],
        widths_cm=[2.8, 2.7, 2.4, 2.3], font_size=8.0,
        caption="表 4-9　session B：我方最佳 CPU kernel 与 Intel oneMKL 2026.3 default mkl_sparse_d_mv 的对照（3 轮中位数）",
        note="我方 CPU 数值来自同一 session B 的 cpu_20261228_r1..3（全部 9 个 kernel，取各数据集三轮中位数最大者）；MKL 为 14 个矩阵的同一计时口径。MKL 的 mkl_sparse_optimize 及可能的内部格式转换在计时外，与我们对 SELL-C 预处理在计时外的口径一致；MKL 只测了默认 hint/默认内部选择。")
i.image("fig_mkl.png", 14.8)
i.caption("图 4-9　CPU 外部基线：我方最佳 / Intel oneMKL 的 GFLOP/s 比值；几何平均 1.185×、12/14 胜，但 HPCG 64³ 为 0.54×（19.66 vs 36.23 GFLOP/s）")
i.p("结果比只看自写基线更能说明边界：我方 CPU 最佳在 12/14 个数据集胜出，几何平均 1.185×，在受控合成/真实图上多数的优势为 1.05–1.88×（bcsstk18、cit-HepPh、coAuthorsDBLP、web-Google 最大）；但 HPCG 64³ 上 oneMKL 36.23 vs 我方 19.66 GFLOP/s（我方 0.54×），email-Eu-core 也是 0.91×（6.22 vs 6.84）。这反驳了“我们的手写 AVX-512/OpenMP 已经是 CPU 上最好”的可能夸大：oneMKL 的 inspector/executor 能够识别结构化的 27-point/规则稀疏模式并生成更强专业化代码，而我们的最佳 HPCG kernel 仍是通用行内核；对于不可预测的高度不规则图，我们按 profile 选择的自适应/多 kernel 反而经常快于 MKL 的通用默认路径。正确结论是条件化的：没有对所有矩阵都最优的实现；HPCG 规则结构化矩阵上 oneMKL 更强（差约 1.84×），不规则图（特别是 bcsstk18/cit-HepPh）上我们的手写实现有优势。")
i.p("这给出了最明确的下一步工程方向，而不是再调子 warp：CPU 侧把 oneMKL 作为一个可选的 mkl_sparse_d_mv 后端/自动分支（默认不启用，保持核心可构建），或学习其 inspector 针对规则矩阵的格式与向量化；GPU 侧保留我们的 subwarp 并在 14/14 上胜 cuSPARSE default 的事实作为补充。必须强调：这是统一的 “我方 best vs vendor default” 比较；MKL 未调参数不代表其最优，我们未用 MKL 的其它 hints；也不能宣称“比 MKL 快”作为整体结论。")
i.p("作为该方向的第一步，我们还把 oneMKL 临时接到 HPCG 的 ComputeSPMV（临时副本，不进入核心提交）：OptimizeProblem 对同一扁平 CSR 创建 mkl_sparse_d_mv handle（mkl_sparse_set_mv_hint/mkl_sparse_optimize 在计时外），HPCG 实际迭代得到 VALID。raw SpMV 0.115468 s / 18.177 GFLOP/s，比同 session reference 0.127237 s / 16.496 GFLOP/s 快约 10%；但 DDOT 0.31353 s vs baseline 0.02032 s（约 15 倍慢）——oneMKL 使用的线程层与 HPCG 的 GNU OpenMP 发生争用。Total 10.2109 s vs 9.82935 s、HPCG rating 1.37085 vs 1.42909，反而变差。我们还试了 MKL_THREADING_LAYER=GNU、MKL_WAIT_POLICY=PASSIVE、KMP_BLOCKTIME=0、去掉全局 mkl_set_num_threads 等设置，DDOT 仍为 0.31–0.35 s，未解决。故 oneMKL 集成是一个有价值的失败工程实验：vendor library 在孤立 SpMV 上更快，但全应用引入线程层冲突；核心仓库不提交，报告如实记录。若要用 oneMKL，需要先统一/隔离 HPCG 与 MKL 的 OpenMP 线程层。")
i.p("最后补上前面列出的“只有单机”缺口：使用两台同规格云实例（旧节点 40 vCPU/152GiB/T4 + 新节点同规格；同一 VPC 私网 172.25.60.235/172.25.60.236），两机都安装 OpenMPI 4.1.2；将同一 HPCG 3.1 上游源码重新 cmake -DHPCG_ENABLE_MPI=ON -DHPCG_ENABLE_OPENMP=ON -DHPCG_ENABLE_CONTIGUOUS_ARRAYS=ON -DCMAKE_CXX_FLAGS='-O3 -march=native' 编译并确认两个 xhpcg 二进制大小相同。运行方式：mpirun 从新节点以 --allow-run-as-root --hostfile hosts_private.txt -np 2 --bind-to none 启动，每节点 1 个 MPI rank，线程 20 或 40；hostfile 使用私网 IP，并设 --mca btl_tcp_if_include eth0 --mca oob_tcp_if_include eth0。此前用公网 IP 的 hostfile 出现过 NAT 下的 Open MPI peer 警告并挂起，改用同 VPC 私网后主程序正常——这是本次多节点部署的实际教训。6 次运行全部 HPCG VALID。")

mpi_order = [MPI[(MPI.nodes == 1) & (MPI.threads_per_process == 20)].iloc[0],
             MPI[(MPI.nodes == 1) & (MPI.threads_per_process == 40)].iloc[0],
             MPI[(MPI.scaling == 'strong') & (MPI.threads_per_process == 20)].iloc[0],
             MPI[(MPI.scaling == 'strong') & (MPI.threads_per_process == 40)].iloc[0],
             MPI[(MPI.scaling == 'weak') & (MPI.threads_per_process == 20)].iloc[0],
             MPI[(MPI.scaling == 'weak') & (MPI.threads_per_process == 40)].iloc[0]]

def _mpi_label(r):
    if r.nodes == 1:
        return "单节点基线"
    return "强扩展" if r.scaling == "strong" else "弱扩展"

i.table(["设置", "节点 × 线程/节点", "全局网格", "HPCG rating", "加速比", "并行效率"],
        [[_mpi_label(r), f"{int(r.nodes)} × {int(r.threads_per_process)}",
          f"{int(r.global_nx)}×{int(r.global_ny)}×{int(r.global_nz)}",
          f"{r.hpcg_rating:.3f}", f"{r.speedup_vs_single_same_threads:.2f}×",
          f"{r.parallel_efficiency_pct:.1f}%"] for r in mpi_order],
        widths_cm=[1.9, 1.9, 2.0, 1.75, 1.25, 1.35], font_size=7.9,
        caption="表 4-10　两台同规格节点上的 HPCG 3.1 MPI 强/弱扩展（每节点 1 rank；单节点基线用同一份源码、无 MPI 的 1 rank 运行）",
        note="强扩展：hpcg.dat 的本 rank 局部网格 32×64×64，npx=2 → 全局 64×64×64，与单节点基线同总工作量。弱扩展：局部 64×64×64 → 全局 128×64×64，每节点局部工作量与单节点相同。加速比=2节点rating / 对应单节点同线程数的 rating；并行效率=加速比/2。全部 VALID；都是 CPU MPI+OpenMP HPCG，未在 MPI 中启用 GPU。")
i.image("fig_mpi_scaling.png", 15.2)
i.caption("图 4-10　两台同规格节点（每节点 1 MPI rank + 20/40 OpenMP threads）的 HPCG 3.1 强/弱扩展；柱上数字为加速比与并行效率")
i.p("结果非常接近线性：强扩展（同一全局 64³）在 20 线程/节点时 rating 1.601→3.161 GFLOP/s、加速 1.974×、并行效率 98.7%；40 线程/节点时 1.420→2.751、1.937×、96.9%。弱扩展（每节点局部 64³、全局 128×64×64）在 20 线程/节点时 1.601→3.032、1.893×、94.7%；40 线程/节点时 1.420→2.664、1.876×、93.8%。所有 6 份 HPCG 报告均为 VALID，评测节点为两块 CPU 内存域各自 40 vCPU、每节点 152 GiB，OpenMPI 通过同 VPC 私网通信。另一个可重复的观察是 20 threads/node 在两节点都优于 40 threads/node（强扩展 3.161 vs 2.751；弱扩展 3.032 vs 2.664）：HPCG 64³ 的 MG/Smoother 也不从 SMT 受益，与 4.4 的线程伸缩一致。该实验把“进阶版仅单机”这一范围缺口补成真正的两节点 MPI scaling，但仍是纯 CPU HPCG；随后 4.8.6 再补跨两节点 T4 的数据并行 SpMV，>2 节点仍未做。")
i.heading2("4.8.6 两块 T4 的数据并行 SpMV：行分区强扩展")
i.p("最后利用两台节点的各一块 Tesla T4 做了跨节点 GPU 的 SpMV 强扩展（仍是同一对 2 节点；不是多 GPU 卡插在同一机）。做法：在旧节点把 4 个代表性矩阵按行切成 nnz 近似各半的两块（等 nnz 行分块，分界点由 analysis/make_gpu_partitions.py 扫描 CSR row_ptr 找到；见 results/raw/multigpu/manifest_partitions.json），在两台节点保留同一套 spmv_opt 与 CUDA benchmark；单 GPU 的对照在同一 session 的旧节点 T4（SM clock 1590 MHz）上对完整矩阵重测，双 GPU 则从新节点用 OpenMPI -np 2 --bind-to none 在两节点同时启动 spmv_bench_gpu，每个 rank 只对本地行块执行同一 kernel、读同一全长度 x（ncols 不变，x 在各 rank 完整复制），只计时本地 SpMV；3 warmup+10 reps、取中位数，两个分块的耗时用最大值得到并行时间，aggregate GFLOP/s 为两 GPU 之和。kernel 沿用单 GPU 最佳：HPCG 64³ subwarp4、avg64 subwarp16、avg128 warp32、web-Google subwarp8。")
mg_rows = []
for r in MG.itertuples():
    mg_rows.append([short.get(r.dataset, r.dataset), r.kernel, f"{r.single_gpu_gflops:.2f}",
                    f"{r.two_gpu_aggregate_gflops:.2f}", f"{r.speedup:.3f}×", f"{r.parallel_efficiency_pct:.1f}%"])
i.table(["数据集", "kernel", "1×T4 GFLOP/s", "2×T4 合计", "加速比", "并行效率"], mg_rows,
        widths_cm=[2.75, 2.55, 1.75, 1.65, 1.25, 1.35], font_size=6.9,
        caption="表 4-11　两块 Tesla T4（两节点各一块）上的等 nnz 行分块 SpMV：单 GPU 完整矩阵 vs 双 GPU 数据并行（x 全向量复制，计时内不含通信）",
        note="每个 GPU 只处理本地行块；part0/part1 的 nnz 最多差 0.0012%，本地 median 的差异≤0.243%。单 GPU baseline 与双 GPU 运行同 session、两卡都锁 SM 1590 MHz；相同 kernel/CSR/x（x 的生成规则相同，ncols 保持原值）。")
i.image("fig_multigpu.png", 15.0)
i.caption("图 4-11　两块 T4 数据并行 SpMV：1×T4 vs 2×T4 aggregate GFLOP/s；柱上为加速比与并行效率（x 复制；不计跨 GPU Halo）")
i.p("四个矩阵都接近理想的 2×：HPCG 64³ 34.15→67.01 GFLOP/s（1.962×, 98.1%）、syn avg64 33.39→65.91（1.974×, 98.7%）、syn avg128 36.13→71.85（1.989×, 99.4%）、web-Google 7.81→15.50（1.985×, 99.3%）。两块 T4 各自有独立 16 GB HBM 与带宽，行分区后每个 GPU 的 compulsory 字节和计算量约减半，因此 aggregate 吞吐近线性；分块 nnz 误差不超过 0.0012%、耗时差异≤0.243%，排除了严重负载不均。限定：x 全向量在每个 rank 复制、y 各自保留本地行；计时循环内没有 x 的 Allgather/Halo 交换，这测到的是“行分区的数据并行 SpMV kernel 强扩展”，不是 x 也分布式的完整多 GPU 求解器，也没有做把多 GPU 接入 HPCG 的端到端结果。即便有该限制，它填补了此前“完全没有跨 GPU 实验”的空白，并证明我们的 subwarp/warp SpMV 在双 T4 数据并行下可达 1.96–1.99×、98–99% 的并行效率。")
i.p("补充实验合计新增了 10 个控制变量矩阵（6 个固定 nnz + 4 个行长偏斜）、3 轮 own GPU（14 矩阵 ×5 kernel）、3 轮 cuSPARSE（14 矩阵）、3 轮 oneMKL（14 矩阵）、3 轮 own CPU（14 矩阵）、14 个 NCU profile、两节点的 6 次 HPCG MPI 强/弱扩展运行与 4 个矩阵的两节点×双 T4 数据并行 SpMV。它们没有改变前文主结果，却把六类最容易被质疑的解释补成了可复核的证据：行长效应需要固定工作集才能归因；compulsory 字节只是下界而实测 DRAM 在 HPCG 上已到 91.3% 峰值；自己的 GPU kernel 在 T4 上超过 cuSPARSE 默认基线；自己的 CPU kernel 在 12/14 上超过 oneMKL 默认但在 HPCG 结构化矩阵上明显落后；两节点 MPI HPCG 强/弱扩展并行效率约 94–99%；两节点两块 T4 的行分区数据并行 SpMV 达 1.96–1.99×（x 复制、无 Halo）。")

# ---------------------------------------------------------------------------
# Five: 结论
# ---------------------------------------------------------------------------
s5 = headings["五、结论"]
i = Ins(s5._p)
i.heading2("5.1 结论")
i.p("按第 8 讲题目（五）的要求，本项目完成了从真实 HPCG 需求 → fork 上游 → 统一 CSR 数据/测试 → CPU 优化（标量、OpenMP、AVX-512、SELL-C）→ GPU 优化（thread-per-row、warp、subwarp）→ STREAM/Roofline → 三轮可复现实验 → 报告/PPT/GitHub 提交的闭环；同时完成了单机 1×T4 的进阶扩展。核心衡量结果：CPU 最佳相对单线程标量基线在 14 个工作负载上几何平均 15.46×、最高 23.94×；GPU 最佳相对 thread-per-row 几何平均 2.33×、最高 4.64×；HPCG 64³ 上 CPU 22.26 GFLOP/s、GPU 34.13 GFLOP/s（约 215 GB/s，达同机 STREAM Triad 经验屋顶的 95.6%）。全部 588 个计时结果与 CPU 标量参考的 rel-L2 ≤5.94e-16；三轮中最佳 kernel 的跨轮 CV≤3.2%。")
i.p("更细的结论是：① CPU 的主要收益来自行级 OpenMP（20 核/40 线程）；单线程 AVX-512 gather 在全部 14 个矩阵上慢于 scalar（约 0.52–0.87×），AVX-512+OMP 只在 3/14 个矩阵上成为最佳，说明向量化必须匹配行长/访存模式；② SELL-C 的排序重排没有在这 14 个矩阵上超过最佳多线程（0/14），它的收益只在相对单线程；③ GPU 的最优 G 随平均行长/偏斜变化（subwarp4 6/14、8 4/14、16 3/14、warp32 1/14），不存在万能参数；④ 在受控合成扫描上 SpMV 的 AI 约 0.125–0.165，远在 Roofline 的带宽受限区，观察到的 GPU 34.13 在 HPCG 64³ 上接近经验带宽（95.6%），但小规模/偏斜图（email-Eu-core、web-Google）的带宽利用率只有 18–26%，说明 Roofline 只是上界，负载均衡/占用率同样重要；⑤ HPCG 64³ 的 SpMV 只占 1.12% 时间，MG 占 98.55%，独立 kernel 的 1.20×/1.84× 不能冒充端到端加速。")
i.p("补充实验（4.8）进一步收紧了结论：固定总 nnz=2M 时，CPU 最佳从 avg4 的 8.43 升到 avg128 的 39.40 GFLOP/s（4.67×），GPU 从 10.19 升到 34.62（3.40×），所以 n 固定的原扫描中“随 avg 下降”主要是工作集/缓存与行数变化，而非行长本身越短越好；在 n=250k、nnz=16M、mean=64 下把行长的对数正态 σ 从 0 增到 1.5（max row 64→10,266），最佳 CPU/GPU 只降 5–7%，但固定 subwarp4 降约 28%，说明选组要按 profile。Nsight Compute 的实测 DRAM 字节是 compulsory 的 1.40–5.05×，HPCG 64³ 上实际 DRAM 吞吐 286.2 GB/s = 91.3% T4 峰值（比 STREAM 经验线更接近物理峰值）；web-Google 则是 5.05× compulsory、真实 AI≈0.0266 flop/B，带宽利用 83.5% 但 GFLOP/s 只有 7.08，解释了低吞吐的成因。最后，同 session 的 cuSPARSE default CSR SpMV 对照中，我方最佳 GPU kernel 在 14/14 个矩阵胜出，几何平均 1.42×（1.02–2.51×，HPCG 1.30×），说明它不只是超过自写标量基线；但 CPU 侧 oneMKL 2026.3 default 对照给出另一面：我方在 12/14 胜、几何平均 1.185×，HPCG 64³ 却只有 19.66 vs 36.23 GFLOP/s（0.54×），说明规则结构化矩阵上 vendor inspector 仍明显更强；两节点 MPI HPCG 强扩展加速1.97×/1.94×（效率98.7%/96.9%），弱扩展1.89×/1.88×（94.7%/93.8%，20/40 threads per node）；两节点×双 T4 的等 nnz 行分区 SpMV 在四个矩阵上 1.962–1.989×（98.1–99.4% 效率，x 复制、无 Halo）。")
i.heading2("5.2 不足与下一步")
i.bullets([
    "范围：主实验单机 T4；4.8.5 已补两节点 MPI 的 HPCG 强/弱扩展，4.8.6 已补两节点×双 T4 的行分区数据并行 SpMV（x 复制、无 Halo）。仍未做 x 分布式多 GPU 求解器、>2 节点、GPU 版 HPCG 端到端。",
    "测量：GPU 侧已用 Nsight Compute 补齐 DRAM 字节/带宽利用率（4.8.2）；CPU 侧该 VM 的 vPMU 不可用（perf stat 仅能取 task-clock，cycles/instructions/cache-misses 均为 <not supported>），下一步在裸机 perf/AMD uProf 或 cache simulator 上补 CPU 的 cache-miss/CPI。",
    "基线：GPU 的 cuSPARSE default（4.8.3，14/14 胜、几何平均 1.42×）与 CPU 的 oneMKL 2026.3 default（4.8.4，12/14 胜、几何平均 1.185×）已补；但 HPCG 64³ 的 CPU oneMKL 为 36.23 vs 我方 19.66 GFLOP/s，且直接接入 HPCG 的临时试验因 MKL/OpenMP 线程层冲突使 DDOT 慢约 15×（4.8.4）而整体变差。下一步应先解决线程层隔离/统一，再针对规则结构优化 MKL inspector，并对两个库的 algorithm/hint 调优后下结论。",
    "算法：未做 CSR5/merge-path/row-splitting/降精度等；下一步在大规模偏斜图上做 merge-based 负载均衡，并测量预处理摊销。",
    "HPCG：当前集成只触及 ComputeSPMV，且 VALID 后仍比 reference 慢；下一步要同时优化 MG smoother、Halo、减少同步，以及以实际 HPCG 的多次迭代/缓存状态为测量条件。",
    "数据：合成矩阵已补 6 个固定总 nnz 的 (n,avg) 扫描与 4 个同 n/nnz 的 lognormal 行长偏斜扫描（4.8.1）；下一步可加更多幂律/真实 PDE矩阵，并把主结果的 3 轮重复提升到 5–10 轮、给出置信区间。",
])
i.p("总体而言，本项目达到了“完整、可复现、以真实 HPCG 为上游、覆盖题目要求的 CSR/向量化/多线程/不同稀疏度带宽与 Roofline”的目标，并把所有未达标的猜测（AVX-512 一定快、SELL-C 一定好、GPU 一定赢、HPCG 集成一定提分）用数据否定；这比只呈现一个最高数字更符合课程“从真实需求转化为架构方案并建模仿真”的本意。")

# ---------------------------------------------------------------------------
# Six: AI 使用说明
# ---------------------------------------------------------------------------
s6 = headings["六、AI 使用说明"]
i = Ins(s6._p)
i.p("在作者本人的参与和授权下，本项目的代码、实验执行脚本、数据汇总/绘图与报告/PPT 的初稿使用了 AI 编程智能体（DeepSeek Harness 的 coding agent）辅助。按课程模板要求如实披露如下。")
i.p("作者分工与责任：本人实际参与选题与调研（确定题目、查阅 HPCG/CSR/Roofline 资料、确定方案）、环境与数据（准备运行环境，上传/下载/生成/整理数据与云实例资源）、代码与脚本（编写或修改部分代码、命令和脚本）、运行与复算（实际运行测试/实验、复算与核对结果）、报告与PPT（撰写或修改文字、图表、排版）及逐轮审核、验收和最终提交。AI（DeepSeek Harness coding agent）在本人授权和指导下辅助起草/调试 kernel、CMake/Python 脚本、测试/run_suite.sh，整理汇总与图，辅助实验和文档排版。Git 提交通过本人账号授权、署名 Drizel-zhui/谢长君；AI 非作者或 co-author，未编造测量数据。最终提交内容由本人负责。")
i.heading2("6.1 使用范围与用途")
i.bullets([
    "代码：AI 参与起草并调试 spmv_opt 的 C++/CUDA 内核算子、CMake、Python 数据准备脚本、测试与 run_suite.sh；包括提示/补全、解释报错、重构建议。最终代码经编译、单元测试和与 CPU 标量参考的逐矩阵比较。",
    "实验：AI 通过 SSH 在用户租用的云服务器上执行了编译、数据生成/下载、三轮基准、STREAM、HPCG baseline 与集成尝试；生成了汇总脚本与图。用户提供了计算实例与授权，实例在实验结束后释放。",
    "文档：AI 辅助撰写报告与 PPT 的初稿、英文 README、中文技术说明、表格/图的自动排版；使用本报告模板结构并删除模板灰色提示。",
    "署名与责任：Git 提交通过用户账号授权创建、署名 Drizel-zhui/谢长君；AI 不作为提交作者或 co-author；未编造测量数据；AI 辅助不等于替代作者的最终责任；全部 commits 可由 GitHub 历史核查。",
])
i.heading2("6.2 如何验证 AI 的产出")
i.bullets([
    "代码正确性：test_spmv 的 3×3 手算例（期望 [5,6,19]）与 257×193、含零行随机矩阵测试通过；14 个矩阵 × (9 CPU + 5 GPU) × 3 轮 = 588 行计时记录都与 CPU scalar 参考比较，最大 rel-L2=5.94e-16、max_rel_err=9.17e-12；阈值 1e-12。",
    "实验可靠性：三轮独立重复；每轮 3 warmup+10 计时，报告轮内中位数/轮间 CV；所选最佳 kernel 的跨轮 CV≤3.2%。GPU 未锁频首轮因波动大被剔除，锁频证据保留；CPU/GPU 线程、时钟、编译器 flags 均写入 environment.txt。",
    "数据来源：SuiteSparse 页面/许可（CC-BY-4.0）与下载日期、tar/CSR SHA-256 在 manifest 和 docs/data_sources.md；HPCG 64³ 的 A.dat SHA-256 及转换脚本在 docs/HPCG_REAL_MATRIX.md；生成种子/参数在 manifest_synthetic.json。",
    "分析可重算：报告 headline、表格和全部图由 results/raw 的原始 CSV 经 analysis/build_summary.py、make_figures.py 自动生成；4.8 的补充结果由 results/raw/{same_nnz,skew}_*、gpu_20261228_r*、cusparse_r*、ncu_metrics.csv 经 analysis/build_supplement.py、make_supp_figures.py 自动生成，不依赖人工填表。本报告的所有数值引用了对应的原始文件或 summary 文件。",
    "负结果/失败可核：AVX-512 单线程与 SELL-C 的较差结果保留；HPCG 第一次集成的 INVALID 报告与修正后的 VALID 但更慢的报告均保留在 results/raw/hpcg_reports/，没有删除失败证据。",
    "最终检查：三仓库 public/链接/PR 状态、commit 作者/邮箱（Drizel-zhui / 219619891+Drizel-zhui@users.noreply.github.com）与学习通答题框 URL 已核对；核心仓库的 fork 源为 hpcg-benchmark/hpcg，未造假 fork。",
])
i.p("AI 的输出可能会出错或过度自信，因此本项目采用“能编译、能单测、能重算、原始 CSV 可追溯、负结果保留”的验证闭环；本人对最终提交内容负责。以上说明不影响评分（课程模板原文如此说明）。")

# ---------------------------------------------------------------------------
# References + appendix
# ---------------------------------------------------------------------------
ref = doc.add_paragraph()
ref.style = doc.styles["Normal"]
ref.paragraph_format.space_before = Pt(12)
rr = ref.add_run("参考文献与资料")
rr.bold = True
rr.font.size = Pt(13)
rr.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
i.el.addnext(ref._p)
i.el = ref._p
refs = [
    "[1] HPCG: High Performance Conjugate Gradient Benchmark, hpcg-benchmark/hpcg, v3.1, commit 114602d4…, BSD-3-Clause. https://github.com/hpcg-benchmark/hpcg",
    "[2] T. A. Davis, Y. Hu. The University of Florida sparse matrix collection. ACM TOMS 38(1), Article 1, 2011. DOI: 10.1145/2049662.2049663.",
    "[3] Kolodziej et al. The SuiteSparse Matrix Collection Website Interface. JOSS 4(35), 1244, 2019.",
    "[4] S. Williams, A. Waterman, D. Patterson. Roofline: an insightful visual performance model for multicore architectures. Commun. ACM 52(4), 2009.",
    "[5] J. D. McCalpin. Memory bandwidth and machine balance in current high performance computers. IEEE TCCA Newsletter, 1995（STREAM 基准）.",
    "[6] M. Kreutzer, G. Hager, G. Wellein, H. Fehske, A. R. Bishop. A unified sparse matrix data format for efficient general SpMV on modern processors with wide SIMD units. SIAM J. Sci. Comput. 36(5), C401–C423, 2014（SELL-C-σ）.",
    "[7] NVIDIA Tesla T4 Datasheet / NVIDIA GPU Cloud: T4 16GB GDDR6, 320 GB/s, 40 SM, sm_75（本机实际 STREAM 225.21 GB/s，实测值优先）.",
    "[8] 课程资料：第8讲-最终版.pdf p.61–70（选题与评分）、项目报告模板（报告格式）；项目资料仓库 " + MATERIALS_URL + " 与其中的 docs/。",
    "[9] NVIDIA Nsight Compute 2025.1.1.0, Nsight Compute CLI metrics documentation（dram__bytes_read/write、gpu__dram_throughput、gpu__time_duration；实验中实际采集的命令与 raw CSV 见 results/raw/ncu_metrics.csv）。",
    "[10] NVIDIA CUDA Toolkit 12.8, cuSPARSE Library: generic cusparseSpMV（CUSPARSE_SPMV_ALG_DEFAULT，参考实现见 cuda/bench_cusparse.cu）。",
    "[11] Intel oneAPI Math Kernel Library 2026.3 (PyPI mkl/mkl-include/mkl-devel)；CPU 外部基线用 mkl_sparse_d_create_csr / mkl_sparse_d_mv，参考实现见 bench/bench_mkl.cpp；mkl_get_version_string 输出 “Intel(R) oneAPI Math Kernel Library Version 2026.3-Product Build 20261215”。",
    "[12] Open MPI 4.1.2 (Ubuntu 22.04 openmpi-bin/libopenmpi-dev): two-node HPCG 3.1 MPI+OpenMP weak/strong scaling, 1 rank per node, 20/40 OpenMP threads per rank（原始报告 results/raw/hpcg_mpi/；由 analysis/build_mpi_summary.py 解析）。",
]
for x in refs:
    i.p(x, size=9, first=False, after=2, line=1.1)

ap = doc.add_paragraph()
ap.paragraph_format.space_before = Pt(10)
ar = ap.add_run("附录 A　材料索引（所有数字可重算）")
ar.bold = True
ar.font.size = Pt(13)
ar.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
i.el.addnext(ap._p)
i.el = ap._p
i.p("核心仓库：https://github.com/Drizel-zhui/hpcg （分支 feature/csr-spmv-optimization；commits 0a43b12、cd0b0ce、8b415d9、8822bb6）。资料仓库：" + MATERIALS_URL + "。上游 PR：" + PR_URL + "。")
i.p("本报告涉及的文件：results/summary/headline.csv（主结果）、cpu_summary.csv、gpu_summary.csv、cpu_gflops_wide.csv、gpu_gflops_wide.csv、thread_scaling.csv、roofline.csv、hpcg_summary.csv、stream_summary.csv；results/raw/（原始 CSV/log、三轮 dirs、threads_*、env、manifests、hpcg_reports）；results/figures/（fig_system, fig_ladders, fig_sparsity, fig_threads, fig_roofline, fig_hpcg_breakdown）；docs/data_sources.md、experiment_log.md、HPCG_REAL_MATRIX.md、HPCG_integration.md、design_decisions.md；analysis/build_summary.py、make_figures.py、build_report.py。")
i.p("4.8 补充材料：results/summary/supp_controlled_best.csv、supp_controlled_long.csv、gpu_20261228_summary.csv、cusparse_summary.csv、gpu_vs_cusparse.csv、ncu_roofline.csv；results/raw/{same_nnz,skew}_{cpu,gpu}_r1..r3、gpu_20261228_r1..r3、cusparse_r1..r3、ncu_metrics.csv、ncu_metrics_wide.csv、manifests/manifest_skew.json、manifests/manifest_same_nnz.json；results/figures/fig_controlled.png、fig_ncu.png、fig_cusparse.png；analysis/build_supplement.py、make_supp_figures.py、ncu_all.py；scripts/prepare_skew.py、cuda/bench_cusparse.cu。")
i.p("4.8.5 多节点：results/raw/hpcg_mpi/（6 份 HPCG 报告：1 节点20/40线程、两节点强扩展2×20/2×40、弱扩展2×20/2×40）；results/summary/mpi_scaling.csv；results/figures/fig_mpi_scaling.png；analysis/build_mpi_summary.py。硬件仍是同规格的旧节点+新节点，运行 openmpi 4.1.2；报告声明每节点 1rank、未启用 GPU MPI。")
i.p("4.8.6 两块 T4 数据并行：results/raw/multigpu/{single,part0,part1}/ 的 12 份原始 CSV 与 manifest_partitions.json；results/summary/multigpu_scaling.csv；results/figures/fig_multigpu.png；analysis/build_multigpu_summary.py、make_gpu_partitions.py。每块 T4 处理等 nnz 行块，x 全向量复制、无计时内 Halo；每卡锁 SM 1590 MHz。")
i.p("复现最短路径（详见 README）：克隆核心仓库 → cmake -S spmv_opt -B build_spmv → cmake --build → test_spmv → 数据脚本 → run_suite.sh cpu/gpu 3 轮 → build_summary.py / make_figures.py → 本报告 build_report.py。原始数据的时间、环境、hash、许可均可在资料仓库逐项核对。", size=9.5)

# ---------------------------------------------------------------------------
# Footer page numbers: simple PAGE of NUMPAGES fields
# ---------------------------------------------------------------------------
footer_p = doc.sections[0].footer.paragraphs[0]
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
function_run = footer_p.add_run("第 ")
function_run.font.size = Pt(9)
for code in ("PAGE", "NUMPAGES"):
    pass
# build "第 {PAGE} 页 / 共 {NUMPAGES} 页" via field code XML
footer_p.clear()
def add_field(run, instr):
    fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
    fld_instr = OxmlElement("w:instrText"); fld_instr.set(qn("xml:space"), "preserve"); fld_instr.text = " " + instr + " "
    fld_sep = OxmlElement("w:fldChar"); fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
    for el in (fld_begin, fld_instr, fld_sep, fld_end):
        run._r.append(el)
r = footer_p.add_run("第 "); r.font.size = Pt(9)
r2 = footer_p.add_run(); r2.font.size = Pt(9); add_field(r2, "PAGE")
r = footer_p.add_run(" 页 / 共 "); r.font.size = Pt(9)
r3 = footer_p.add_run(); r3.font.size = Pt(9); add_field(r3, "NUMPAGES")
r = footer_p.add_run(" 页"); r.font.size = Pt(9)

doc.save(OUT_DOCX)
print("wrote", OUT_DOCX)

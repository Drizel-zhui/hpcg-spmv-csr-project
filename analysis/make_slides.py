#!/usr/bin/env python3
"""Build the 10-slide defense deck from the report's headline numbers."""
from __future__ import annotations

import pathlib

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = pathlib.Path(__file__).resolve().parent
M = HERE.parent
FIG = M / "results" / "figures"
OUT = M / "slides" / "答辩_谢长君_2024141530011.pptx"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x1B, 0x2A, 0x41)
BLUE = RGBColor(0x2B, 0x6C, 0xB0)
ORANGE = RGBColor(0xDD, 0x6B, 0x20)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
LIGHT = RGBColor(0xF3, 0xF6, 0xFA)
GRAY = RGBColor(0x4A, 0x55, 0x68)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xC5, 0x30, 0x30)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def style_run(run, size=20, color=GRAY, bold=False, font="Microsoft YaHei"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", font)


def txbox(slide, x, y, w, h, text, size=20, color=GRAY, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, font="Microsoft YaHei"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.03); tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02); tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        # simple bold prefix marker:  "**...**"
        parts = line.split("**")
        for j, part in enumerate(parts):
            r = p.add_run(); r.text = part
            style_run(r, size=size, color=color, bold=bold or (j % 2 == 1), font=font)
    return box


def rect(slide, x, y, w, h, color, radius=False, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = color
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line; shape.line.width = Pt(1)
    return shape


def base_slide(title, subtitle=None, number=None):
    slide = prs.slides.add_slide(blank)
    rect(slide, 0, 0, 13.333, 0.86, NAVY)
    rect(slide, 0, 0.86, 13.333, 0.055, ORANGE)
    txbox(slide, 0.45, 0.12, 12.4, 0.62, title, size=27, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        txbox(slide, 0.46, 1.02, 12.4, 0.4, subtitle, size=13, color=GRAY)
    if number:
        txbox(slide, 12.25, 7.1, 0.7, 0.25, str(number), size=9, color=GRAY, align=PP_ALIGN.RIGHT)
        txbox(slide, 0.4, 7.08, 10.0, 0.3,
              "HPCG SpMV/CSR · 谢长君 2024141530011 · Drizel-zhui", size=8.5, color=GRAY)
    return slide


def image(slide, filename, x, y, w=None, h=None):
    path = FIG / filename
    iw, ih = Image.open(path).size
    if w is not None and h is None:
        h = w * ih / iw
    elif h is not None and w is None:
        w = h * iw / ih
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def card(slide, x, y, w, h, title, body, accent=BLUE, body_size=14):
    rect(slide, x, y, w, h, LIGHT, radius=True)
    rect(slide, x, y, 0.09, h, accent)
    txbox(slide, x + 0.24, y + 0.12, w - 0.35, 0.45, title, size=17, color=accent, bold=True)
    txbox(slide, x + 0.24, y + 0.56, w - 0.35, h - 0.64, body, size=body_size, color=GRAY, spacing=1.04)


# 1 — title
s = prs.slides.add_slide(blank)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0.0, 0.0, 0.18, 7.5, ORANGE)
txbox(s, 0.75, 1.35, 11.8, 0.5, "《计算机组成与体系结构》课程项目", size=22, color=RGBColor(0xBE, 0xD3, 0xEE))
txbox(s, 0.75, 2.0, 11.8, 1.45, "SpMV / CSR：HPCG 核心核的\n向量化、多线程与 GPU 优化", size=42, color=WHITE, bold=True, spacing=0.98)
rect(s, 0.78, 3.61, 6.8, 0.045, ORANGE)
txbox(s, 0.78, 3.84, 11.7, 0.45, "题目（五）· 单人队 · 报告与实验日期 2026-12-27", size=20, color=RGBColor(0xE2, 0xE8, 0xF0))
txbox(s, 0.78, 4.55, 11.7, 1.0,
      "谢长君　/　2024141530011　/　GitHub @Drizel-zhui\n"
      "核心仓库 github.com/Drizel-zhui/hpcg　　资料仓库 github.com/Drizel-zhui/hpcg-spmv-csr-project\n"
      "上游 PR hpcg-benchmark/hpcg #89", size=17, color=RGBColor(0xC2, 0xD3, 0xE8), spacing=1.0)
txbox(s, 0.78, 6.68, 11.8, 0.35, "40 vCPU Xeon 8163 + 1×Tesla T4　｜　14 个 CSR 矩阵　｜　9 CPU + 5 GPU kernel　｜　3 轮独立重复", size=12, color=RGBColor(0x9F, 0xB3, 0xCB))

# 2 — real need
s = base_slide("真实需求不是“玩具 SpMV”：HPCG 64³ 的真实瓶颈", "题目（五）p.63–67；先看 Amdahl 上限，再谈 kernel 优化", 2)
card(s, 0.45, 1.55, 4.05, 2.0, "真实负载",
     "HPCG 官方仓库 3.1（commit 114602d4…），BSD-3-Clause。\n"
     "64³ 生成矩阵：262,144 行，6,859,000 nnz，27-point。", BLUE)
card(s, 4.72, 1.55, 4.05, 2.0, "真实基线",
     "HPCG rating 1.3944 GFLOP/s；raw SpMV 18.5458 GFLOP/s。\n"
     "VALID；同机 40 线程、无 MPI。", TEAL)
card(s, 8.99, 1.55, 3.9, 2.0, "为什么值得做",
     "SpMV 是 HPCG 的核心核之一；\nCSR、向量化、多线程、\n带宽/Roofline都能对应课程模型。", ORANGE)
image(s, "fig_hpcg_breakdown.png", 0.55, 3.85, w=7.7)
txbox(s, 8.5, 3.95, 4.35, 2.55,
      "**64³ 实测时间 / 占比**\n"
      "MG　9.9308 s　**98.55%**\n"
      "SpMV　0.113171 s　**1.12%**\n"
      "DDOT　0.019381 s　0.19%\n"
      "WAXPBY　0.012973 s　0.13%\n\n"
      "→ SpMV 即使优化到 0 s，整体 rating 也只能约 +1.1%；所以报告同时做“kernel 级基准 + HPCG 集成负结果”，不虚报应用级加速。",
      size=13.5, color=GRAY, spacing=1.08)
txbox(s, 0.45, 6.55, 12.3, 0.45,
      "范围：基础版 CPU（标量→OpenMP→AVX-512→SELL-C）；进阶版单机 1×T4（thread→warp→subwarp G=4/8/16）；14 个矩阵（6 合成 + 7 SuiteSparse + HPCG 64³）",
      size=12, color=BLUE, bold=True)

# 3 — structure
s = base_slide("方法与系统结构：统一 CSR 入口，共享正确性口径", "图 2-1（报告）；核心仓库新增 spmv_opt/，不改 HPCG 参考路径", 3)
image(s, "fig_system.png", 1.95, 1.31, w=9.45)
above = "统一流水线：14 个矩阵 → CSR 二进制 → CPU/GPU kernel → 正确性 + 三轮统计 → STREAM/Roofline。"
txbox(s, 0.65, 6.79, 12.0, 0.26, above, size=10.8, color=GRAY)
# 4 — CPU
s = base_slide("CPU：多线程是主要收益，纯 AVX-512 gather 与 SELL-C 是负结果", "14 个工作负载，3 轮中位数；基线 = 单线程 scalar CSR", 4)
image(s, "fig_ladders.png", 0.15, 1.0, w=8.05)
txbox(s, 8.42, 1.25, 4.5, 5.65,
      "**核心数字**\n"
      "CPU 最佳 / 标量基线：\n几何平均 **15.46×**\n范围 3.93×–23.94×\n"
      "HPCG 64³：22.26 GFLOP/s\n"
      "avg64：9.27 GFLOP/s\n\n"
      "**反直觉实测**\n"
      "单线程 AVX-512：14/14 个矩阵比 scalar 慢（0.52–0.87×）\n"
      "AVX-512+OMP 只在 3/14 最佳\n"
      "SELL-C16：0/14 超过最佳多线程\n"
      "→ 主收益来自 40 线程 OpenMP；gather 的随机访存代价压过向量收益。",
      size=12.7, color=GRAY, spacing=1.08)
# 5 — GPU & sparsity
s = base_slide("GPU：行长分布决定 sub-warp 分组；没有万能 G", "T4 SM clock 锁 1590 MHz；5 个 CUDA kernel；3 轮中位数", 5)
image(s, "fig_sparsity.png", 0.25, 1.35, w=8.0)
txbox(s, 8.45, 1.45, 4.45, 5.4,
      "**GPU 最佳 / thread-per-row**\n"
      "几何平均 **2.33×**\n最高 **4.64×**（syn avg64）\n"
      "HPCG 64³：**34.13 GFLOP/s**\n\n"
      "**最佳 G 的次数（14 个矩阵）**\n"
      "G=4：6　　　G=8：4\n"
      "G=16：3　　 warp32：1\n"
      "→ 不存在一个最佳 G：avg4 用 G=4，avg64 用 G=16，avg128 用 warp32。\n\n"
      "**不是 GPU 一定赢**\n"
      "email-Eu-core GPU/CPU = 1.01×\n"
      "cit-HepPh 1.07×，web-Google 1.16×，wiki-Vote 1.17×。\n"
      "GPU/CPU 几何平均 1.72×，最高 3.59×。",
      size=12.1, color=GRAY, spacing=1.05)
# 6 — roofline
s = base_slide("Roofline：SpMV 在带宽受限区；经验 STREAM 线不是硬天花板", "AI = 2·nnz / compulsory_bytes = 0.125–0.165 flop/B", 6)
image(s, "fig_roofline.png", 0.35, 1.35, w=7.95)
txbox(s, 8.25, 1.4, 4.65, 5.5,
      "**同机 STREAM Triad**\n"
      "CPU 40 线程：98.6565 GB/s\n"
      "T4 20 reps：225.2096 GB/s\n\n"
      "**合成扫描（图 4-4）**\n"
      "CPU 达经验屋顶：57–102%\n"
      "GPU 达经验屋顶：72–90%\n\n"
      "**HPCG 64³**\n"
      "GPU 34.13 GFLOP/s / roof≈35.7\n"
      "≈ **95.6%** 经验带宽屋顶；\n"
      "实测约 215 GB/s（225.2 的 95%）。\n\n"
      "CPU 部分真实矩阵点 >100% 经验线：\n"
      "compulsory 不含 x 读取且重复计时有 L3 复用。这是模型局限，不是“超过物理峰值”。",
      size=12.3, color=GRAY, spacing=1.05)
# 7 — threads/stability
s = base_slide("线程伸缩、正确性与可重复性", "每点 2 warmup + 7 计时（趋势）；headline 每轮 3 warmup + 10 计时 × 3 轮", 7)
image(s, "fig_threads.png", 0.22, 1.35, w=7.95)
txbox(s, 8.35, 1.45, 4.5, 5.5,
      "**线程伸缩**\n"
      "HPCG scalar：1.43 → 22.30 GFLOP/s（15.6×）\n"
      "HPCG AVX512：0.99 → 22.30（22.5×）\n"
      "avg64 scalar：0.39 → 8.60（22.1×）\n"
      "20→40 线程仅 +6.8%（HPCG scalar）\n"
      "24 线程两条曲线都回落：绑定/SMT 调度。\n\n"
      "**稳健性**\n"
      "14 数据集 × (9+5) kernel × 3 轮 = 588 行\n"
      "rel-L2 最大 5.94e-16\n"
      "所有最佳 kernel 的轮间 CV ≤ 3.2%\n"
      "锁频后 GPU 三轮基本稳定；未锁频轮不用于结论。",
      size=12.3, color=GRAY, spacing=1.05)
# 8 — HPCG & integration
s = base_slide("真实 HPCG：独立 kernel 很快，集成仍要面对验证与 Amdahl", "HPCG 64³；40 线程；同机；完整报告在 results/raw/hpcg_reports/", 8)
# small numeric boxes
for j, (title, val, unit, col) in enumerate([
    ("raw SpMV reference", "18.55", "GFLOP/s", BLUE),
    ("独立最佳 CPU", "22.26", "GFLOP/s", BLUE),
    ("独立最佳 GPU", "34.13", "GFLOP/s", ORANGE),
    ("HPCG rating baseline", "1.3944", "GFLOP/s", TEAL),
]):
    x = 0.45 + j * 3.16
    rect(s, x, 1.48, 2.95, 1.35, LIGHT, radius=True)
    rect(s, x, 1.48, 2.95, 0.075, col)
    txbox(s, x + 0.15, 1.65, 2.65, 0.25, title, size=11, color=GRAY)
    txbox(s, x + 0.15, 1.94, 2.65, 0.6, val, size=30, color=col, bold=True)
    txbox(s, x + 0.15, 2.48, 2.65, 0.22, unit, size=9.5, color=GRAY)
image(s, "fig_hpcg_breakdown.png", 0.55, 3.05, w=7.25)
txbox(s, 8.0, 3.05, 4.95, 3.55,
      "**HPCG 集成尝试（临时，未进核心提交）**\n"
      "reference baseline：18.5458 GFLOP/s\n"
      "4 路标量累加：18.6406，rating 1.3917（噪声）\n"
      "紧凑 CSR + AVX-512 + OMP：\n"
      "  初版 INVALID（TestCG 改对角元）\n"
      "  修好对角元回退后 VALID\n"
      "  但 Raw SpMV 15.1226 < 18.5458（慢约18%）\n"
      "→ 不声称应用级提速；记录为负结果。\n\n"
      "**Amdahl**\n"
      "SpMV 只占 64³ 总时间 1.12%，MG 98.55%；\n"
      "SpMV → 0 s 也只能约 +1.1% rating。",
      size=11.5, color=GRAY, spacing=1.05)
# 9 — supplementary validation
s = base_slide("补充验证：控制变量、硬件计数器与厂商库", "2026-12-28 session B；对应报告 4.8，不替换前文主表", 9)
image(s, "fig_controlled.png", 1.27, 1.35, w=10.8)
txbox(s, 0.55, 5.25, 12.2, 1.55,
      "固定总 nnz=2M：CPU 8.43→39.40、GPU 10.19→34.62 GFLOP/s；σ 0→1.5 时最佳 CPU/GPU 只降 5–7%，固定 G=4 降 28%\n"
      "Nsight Compute：实测 DRAM 字节为 compulsory 的 1.40–5.05×；HPCG 64³ 实际 286.2 GB/s = 91.3% T4 峰值；web-Google 真实 AI≈0.0266\n"
      "GPU cuSPARSE default：我方最佳 14/14 胜，几何平均 1.42×（HPCG 1.30×）\n"
      "CPU oneMKL 默认：我方 12/14 胜、几何平均 1.185×，但 HPCG 64³ 19.66 vs 36.23（0.54×）",
      size=11.7, color=GRAY, spacing=1.18)

# 10 — conclusions
s = base_slide("结论：可复现的加速，也有同样可复现的反例", "所有数字可由 results/raw → analysis/build_summary.py / build_supplement.py / build_mpi_summary.py / build_multigpu_summary.py 重算", 10)
cards = [
    ("① 正确性 / 重复性", "588 行计时结果均对照 CPU 标量；rel-L2 ≤ 5.94e-16；最佳 kernel 的 3 轮 CV ≤ 3.2%。", BLUE),
    ("② CPU", "OpenMP 行级并行是主收益：几何平均 15.46×、最高 23.94×；单线程 AVX-512 gather 在 14/14 矩阵慢于 scalar；SELL-C 0/14 超过最佳多线程。", TEAL),
    ("③ GPU", "subwarp/warp 最佳：几何平均 2.33×、最高 4.64×；HPCG 34.13 GFLOP/s ≈ 95% 经验屋顶；但 email-Eu-core 只比 CPU 快 1%。", ORANGE),
    ("④ 真实 HPCG / 局限", "独立 kernel 22.26 / 34.13 与 HPCG raw 18.55 的对比不等于应用加速；SpMV 仅占 1.12%，MG 98.55%；集成 VALID 但更慢，作为负结果。", RED),
]
for j, (title, body, color) in enumerate(cards):
    x = 0.45 + (j % 2) * 6.35
    y = 1.48 + (j // 2) * 2.4
    card(s, x, y, 6.10, 2.1, title, body, accent=color, body_size=13.2)
txbox(s, 0.45, 6.4, 12.4, 0.5,
      "已补两节点：MPI HPCG 强1.97×/弱1.89×；双T4 SpMV 1.96–1.99×；下一步：分布式多GPU、CPU PMU、oneMKL线程隔离、merge-path、MG。",
      size=12, color=BLUE, bold=True)

# 11 — deliverables
s = base_slide("交付物与复现入口", "按第8讲 p.68–70：核心仓库 + 资料仓库 + 报告 PDF + 原始数据/来源/许可", 11)
links = [
    ("上游原始仓库", "github.com/hpcg-benchmark/hpcg", BLUE),
    ("核心仓库（fork）", "github.com/Drizel-zhui/hpcg  ·  feature/csr-spmv-optimization", BLUE),
    ("资料仓库", "github.com/Drizel-zhui/hpcg-spmv-csr-project", TEAL),
    ("向上游 PR", "hpcg-benchmark/hpcg/pull/89", ORANGE),
]
for j, (k, v, col) in enumerate(links):
    y = 1.55 + j * 0.7
    rect(s, 0.55, y, 2.1, 0.46, col)
    txbox(s, 0.62, y + 0.05, 2.0, 0.36, k, size=12.5, color=WHITE, bold=True)
    txbox(s, 2.8, y + 0.035, 9.9, 0.42, v, size=15.5, color=GRAY)
txbox(s, 0.65, 4.55, 12.0, 2.3,
      "**报告**　report/项目报告_谢长君_2024141530011.pdf（29 页，固定六章，Word 可编辑源同目录）\n"
      "**PPT**　slides/答辩_谢长君_2024141530011.pptx（本文件）\n"
      "**原始数据**　results/raw/（CPU/GPU 三轮 CSV、线程伸缩、STREAM、环境、HPCG 报告）\n"
      "**汇总与图**　results/summary/、results/figures/；analysis/build_summary.py、make_figures.py、build_report.py\n"
      "**复现**　cmake -S spmv_opt -B build_spmv → build → test_spmv → 数据脚本 → run_suite.sh cpu 40 3 / gpu 3",
      size=13.2, color=GRAY, spacing=1.2)
txbox(s, 0.65, 6.75, 12.0, 0.35, "谢谢！欢迎提问 / 复核原始 CSV 与代码。", size=15, color=BLUE, bold=True)

prs.save(OUT)
print("wrote", OUT, "slides", len(prs.slides))

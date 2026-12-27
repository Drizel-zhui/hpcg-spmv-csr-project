# 从 HPCG 生成 64³ 真实矩阵并转换为 CSR

## 1. 版本

- 上游：<https://github.com/hpcg-benchmark/hpcg>
- commit：`114602d458d1034faa52b71e4c15aba9b3a17698`（2023-09-23，HPCG 3.1）
- 许可：BSD-3-Clause（HPCG 根目录 `LICENSE`）
- 机器：40 vCPU Xeon 8163，Ubuntu 22.04.5，g++ 11.4，OpenMP；无 MPI

## 2. 构建 HPCG baseline

```bash
git clone --depth 1 https://github.com/hpcg-benchmark/hpcg.git hpcg_work
cmake -S hpcg_work -B hpcg_build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_FLAGS='-O3 -march=native' \
  -DHPCG_ENABLE_MPI=OFF -DHPCG_ENABLE_OPENMP=ON \
  -DHPCG_ENABLE_CONTIGUOUS_ARRAYS=ON -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build hpcg_build -j 40
```

运行 64³：在运行目录放 `hpcg.dat`（三行 body 为 `64 64 64` 和运行时间 `10`），然后
`OMP_NUM_THREADS=40 ... ../hpcg_build/xhpcg`。我们的结果见 `results/raw/hpcg_reports/hpcg64_base.txt`：
VALID，rating 1.3944 GFLOP/s，raw SpMV 18.5458 GFLOP/s，raw total 1.41513 GFLOP/s。

## 3. 导出 64³ 的 A.dat

HPCG 的 `WriteProblem` 被放在 `#ifdef HPCG_DETAILED_DEBUG` 分支里，而且 `HPCG_DETAILED_DEBUG`
还启用了额外的交互等待/调试路径。我们在一个**临时副本**中只把 `main.cpp` 的该调用解除 #ifdef
（不修改上游工作区；这里没有提交改动）：

```python
p = 'hpcg_work/src/main.cpp'
s = open(p).read()
old = '#ifdef HPCG_DETAILED_DEBUG\n  if (geom->size == 1) WriteProblem(*geom, A, b, x, xexact);\n#endif'
assert old in s
open(p, 'w').write(s.replace(old, 'if (geom->size == 1) WriteProblem(*geom, A, b, x, xexact);'))
```

重新构建后，在运行目录直接运行 `xhpcg` 即可同时写出 `A.dat x.dat xexact.dat b.dat`。
64³ 的 `A.dat` 有 6,859,000 行，261,529,000 字节，SHA-256 前缀 `c977682903bf4bf41ecf9628b1f59a38d6cc149e5333e7f8c0adc94718cb1606`。
完整记录在 `results/raw/manifests/manifest_hpcg.json` 中。

> 该 `A.dat` 体积较大且可由脚本再生，资料仓库只保留它的哈希、规模与转换后 CSR 的哈希，不提交原文件。

## 4. 转成与 `spmv_bench` 相同的 CSR 二进制

```bash
cd <core repo root>
python spmv_opt/scripts/convert_hpcg_dat.py /path/to/A.dat \
  --out data/real/hpcg_64cube_27pt.csr
```

转换：读 1-based triplet → 减 1 → COO → CSR，sum duplicates（本矩阵无重复）→ 去掉显式零 → 排序索引 → 写 `SPMVCSR1` 二进制。
结果：262144×262144，nnz=6,859,000，最小行 8、均 26.165、最大 27。
转换后 CSR SHA-256 前缀 `1fbb015e990972b286b9dc7f89b33acceb57d5925c89e47fb5e0646e5aa2e9bc`。
manifest：`results/raw/manifests/manifest_hpcg.json`。

## 5. 在三个地方使用这个矩阵

1. CPU/GPU `spmv_bench` 的 14 个数据集之一（`hpcg_64cube_27pt`）。
2. HPCG baseline 的 raw SpMV 参考值：18.5458 GFLOP/s（对整个 HPCG 来说，SpMV 只占 1.12%；MG 占 98.55%）。
3. 集成尝试见 `docs/HPCG_integration.md`：得到 VALID 但 raw SpMV 变慢的结果，因此只作为负结果，没有进入核心仓库。

## 6. 为什么值得用真实 HPCG 矩阵

合成随机矩阵可以控制 avg nnz/row，但没有 HPCG 结构化的 27-point 邻接和局部性。用真实 HPCG 64³
矩阵后，CPU 最好 22.26 GFLOP/s、GPU 最好 34.13 GFLOP/s，均高于在随机 avg64 上的 9.27 / 31.74；
这既说明数据局部性会改变 SpMV 性能，也提醒我们不能只凭单一合成数据下结论。

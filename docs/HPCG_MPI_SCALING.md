# 两节点 OpenMPI 4.1.2 HPCG 3.1 强/弱扩展（2026-12-28）

## 拓扑与软件

- 节点：旧节点 `8.156.74.104`（私网 `172.25.60.235`）＋新节点 `8.156.37.41`（私网 `172.25.60.236`）；同一 VPC；各 40 vCPU / 152 GiB / 1×Tesla T4。
- OS：Ubuntu 22.04.5；OpenMPI **4.1.2**（`openmpi-bin libopenmpi-dev`，两机同版本）；HPCG 3.1 上游 commit `114602d458d1034faa52b71e4c15aba9b3a17698`，两机同源码。
- **这里没有使用 GPU**：实验是 HPCG 的 CPU MPI+OpenMP 强/弱扩展，和前面单机 T4 的 SpMV 微基准是互补的两类证据；报告 4.8.5 明确这里的 HPCG 是纯 CPU。跨两块 T4 的数据并行 SpMV 另见 4.8.6（x 复制、无 Halo 的限定结果）。

## 1. 互信

新节点生成 root 的 ed25519 公钥并分别追加到两机 `~/.ssh/authorized_keys`；用**私网 IP**测试：

```bash
ssh 172.25.60.235 hostname   # old: iZ2vc5ygrrjj2j3xl5ripqZ
ssh 172.25.60.236 hostname   # new: iZ2vcbalweacdrvsvqy2c3Z
```

公网 IP 的 hostfile 曾让 OpenMPI 出现 peer 连接警告并挂起；`hosts_private.txt` 改为

```
172.25.60.235 slots=1
172.25.60.236 slots=1
```

并加 `--mca btl_tcp_if_include eth0 --mca oob_tcp_if_include eth0` 后稳定。

## 2. 构建 MPI+OpenMP HPCG（两机相同）

Ubuntu 的 HPCG CMake 只 link `${MPI_CXX_LIBRARIES}`、不自动加 MPI include 路径，需要显式给 include：

```bash
git clone --depth 1 https://github.com/hpcg-benchmark/hpcg.git /root/hpcg_work
cmake -S /root/hpcg_work -B /root/hpcg_mpi_build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_FLAGS='-O3 -march=native -I/usr/lib/x86_64-linux-gnu/openmpi/include -I/usr/lib/x86_64-linux-gnu/openmpi/include/openmpi' \
  -DHPCG_ENABLE_MPI=ON -DHPCG_ENABLE_OPENMP=ON -DHPCG_ENABLE_CONTIGUOUS_ARRAYS=ON \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build /root/hpcg_mpi_build -j 40
```

两机都得到 `/root/hpcg_mpi_build/xhpcg`（301,512 bytes）。

## 3. hpcg.dat 语义（重要）

HPCG 的 `hpcg.dat` 尺寸是**每个 MPI rank 的局部网格**；`npx=2` 时全局 `gnx=npx*nx`：

| 扩展方式 | hpcg.dat 三行 size | 局部网格 | 全局网格（npx=2） | 目的 |
|---|---|---|---|---|
| 强扩展 | `32 64 64` | 32×64×64 | 64×64×64 | 与单节点基线（全局64³）同总工作量，2×资源 |
| 弱扩展 | `64 64 64` | 64×64×64 | 128×64×64 | 每节点局部工作量与单节点相同，2×问题/资源 |

运行目录 `/root/hpcg_mpi_runs/run64strong`（强）与 `/root/hpcg_mpi_runs/run64`（弱），`hpcg.dat` 第4行为运行时间 10 s。

## 4. 运行

```bash
cd /root/hpcg_mpi_runs/run64strong   # 或 run64
timeout 180s mpirun --allow-run-as-root --hostfile ../hosts_private.txt \
  --mca btl_tcp_if_include eth0 --mca oob_tcp_if_include eth0 \
  -np 2 --bind-to none --wdir /root/hpcg_mpi_runs/run64strong \
  -x OMP_NUM_THREADS=20 -x OMP_PROC_BIND=close -x OMP_PLACES=cores -x OMP_WAIT_POLICY=active \
  /root/hpcg_mpi_build/xhpcg > mpirun_strong20.log 2>&1
```

`OMP_NUM_THREADS` 分别取 **20** 与 **40**（每节点 1 个 MPI rank）；`--bind-to none` 避免 OpenMPI 和 OpenMP 争线程绑定。单节点基线：在旧节点（同 session）用 `/root/hpcg_build/xhpcg`（无 MPI 单进程）以 20/40 线程、`hpcg.dat=64 64 64` 各跑一次。

## 5. 结果（全部 VALID）

| 扩展 | 节点×线程/节点 | 全局网格 | rating | 加速比 | 并行效率 |
|---|---|---:|---:|---:|---:|
| 单节点基线 | 1×20 | 64³ | 1.60129 | 1.0 | 100% |
| 单节点基线 | 1×40 | 64³ | 1.41998 | 1.0 | 100% |
| 强扩展 | 2×20 | 64³ | **3.16110** | **1.974×** | **98.7%** |
| 强扩展 | 2×40 | 64³ | **2.75116** | **1.937×** | **96.9%** |
| 弱扩展 | 2×20 | 128×64×64 | **3.03194** | **1.893×** | **94.7%** |
| 弱扩展 | 2×40 | 128×64×64 | **2.66363** | **1.876×** | **93.8%** |

- 加速比 = 2 节点 rating / 相同线程数/节点的单节点 rating；效率 = 加速比 / 2。不是用时间直接除，口径见 `analysis/build_mpi_summary.py`。
- 20 threads/node 在两节点都优于 40 threads/node（强 3.161 vs 2.751；弱 3.032 vs 2.664），与单机线程伸缩一致：HPCG 64³ 的 MG/Smoother 不从 SMT 受益。
- 全部原始 HPCG 报告在 `results/raw/hpcg_mpi/`：`hpcg64_1node_20threads.txt`、`hpcg64_1node_40threads.txt`、`hpcg64_strong_2node_2x20.txt`、`hpcg64_strong_2node_2x40.txt`、`hpcg64_2node_2x20threads.txt`、`hpcg64_2node_2x40threads.txt`；解析脚本 `analysis/build_mpi_summary.py` → `results/summary/mpi_scaling.csv`；图 `fig_mpi_scaling.png`。
- 复现范围：只测了同硬件/同 VPC 两个节点；未做 GPU 版 HPCG / GPU+MPI HPCG 混合、>2 节点、网络性能调优（OpenMPI 参数保持默认，仅改了 btl/oob 网卡）。跨两块 T4 的数据并行 SpMV 另见 4.8.6。 |

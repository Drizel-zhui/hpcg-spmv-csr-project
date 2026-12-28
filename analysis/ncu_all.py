#!/usr/bin/env python3
"""Profile the selected best GPU kernels with Nsight Compute on the cloud T4."""
import csv
import io
import pathlib
import subprocess
import sys

import pandas as pd

ROOT = pathlib.Path('/root/spmv')
TARGETS = ROOT / 'ncu_targets.tsv'
OUT = ROOT / 'results' / 'ncu_metrics.csv'
LC = '/usr/local/cuda/bin/ncu'
METRICS = ','.join([
    'gpu__time_duration.sum',
    'dram__bytes_read.sum',
    'dram__bytes_write.sum',
    'gpu__dram_throughput.avg.pct_of_peak_sustained_elapsed',
    'lts__t_sectors_op_read.sum',
    'sm__throughput.avg.pct_of_peak_sustained_elapsed',
])
rows = []
lines = TARGETS.read_text(encoding='utf-8-sig').splitlines()
for line in lines:
    if not line.strip():
        continue
    dataset, kernel = line.split('\t')
    if dataset.startswith('syn_'):
        matrix = ROOT / 'data' / 'synthetic' / f'{dataset}.csr'
    else:
        matrix = ROOT / 'data' / 'real' / f'{dataset}.csr'
    if 'subwarp' in kernel:
        regex = 'csr_subwarp_per_row'
    elif 'warp32' in kernel:
        regex = 'csr_warp_per_row'
    else:
        regex = 'csr_thread_per_row'
    cmd = [
        LC, '--target-processes', 'all', '--kernel-name-base', 'demangled',
        '--kernel-name', f'regex:{regex}', '--launch-count', '1', '--metrics', METRICS,
        '--csv', str(ROOT / 'build_gpu' / 'spmv_bench_gpu'), str(matrix),
        '--out', '/tmp/ncu_bench.csv', '--reps', '1', '--warmup', '1', '--kernels', kernel,
    ]
    print('NCU', dataset, kernel, flush=True)
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True, timeout=600)
    csv_lines = [x for x in p.stdout.splitlines() if x.startswith('"')]
    if not csv_lines:
        print('NO CSV', p.returncode, p.stdout[-1000:], p.stderr[-1000:], flush=True)
        continue
    reader = csv.DictReader(io.StringIO('\n'.join(csv_lines)))
    for rec in reader:
        try:
            val = float(rec['Metric Value'].replace(',', ''))
        except Exception:
            continue
        rows.append({
            'dataset': dataset, 'kernel': kernel, 'metric': rec['Metric Name'],
            'value': val, 'unit': rec['Metric Unit'],
            'profiled_kernel': rec['Kernel Name'], 'grid': rec['Grid Size'], 'block': rec['Block Size'],
        })
    sys.stdout.flush()

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False)
wide = df.pivot_table(index=['dataset', 'kernel'], columns='metric', values='value').reset_index()
wide['dram_gb'] = (wide['dram__bytes_read.sum'] + wide['dram__bytes_write.sum']) / 1e9
wide['dram_gbps'] = wide['dram_gb'] / (wide['gpu__time_duration.sum'] * 1e-9)
wide.to_csv(ROOT / 'results' / 'ncu_metrics_wide.csv', index=False)
print(wide.to_string(index=False))

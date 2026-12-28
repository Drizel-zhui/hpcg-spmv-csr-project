#!/usr/bin/env python3
"""Split selected CSR binaries into two equal-nnz row partitions for multi-GPU."""
from __future__ import annotations

import json
import pathlib
import numpy as np

ROOT = pathlib.Path('/root/spmv')
OUT = ROOT / 'data' / 'partition'
OUT.mkdir(parents=True, exist_ok=True)
datasets = ['hpcg_64cube_27pt', 'syn_n250000_avg64', 'syn_n250000_avg128', 'web-Google']
manifest = []

def read_bin(p: pathlib.Path):
    b = p.read_bytes()
    assert b[:8] == b'SPMVCSR1'
    off = 8
    nrows, ncols = np.frombuffer(b[off:off+8], dtype='<i4'); off += 8
    nnz = int(np.frombuffer(b[off:off+8], dtype='<i8')[0]); off += 8
    rp = np.frombuffer(b[off:off+8*(int(nrows)+1)], dtype='<i8').copy(); off += 8*(int(nrows)+1)
    ci = np.frombuffer(b[off:off+4*nnz], dtype='<i4').copy(); off += 4*nnz
    va = np.frombuffer(b[off:off+8*nnz], dtype='<f8').copy(); off += 8*nnz
    assert off == len(b)
    return int(nrows), int(ncols), nnz, rp, ci, va

def write_bin(p: pathlib.Path, nr, nc, rp, ci, va):
    with open(p, 'wb') as f:
        f.write(b'SPMVCSR1')
        f.write(np.asarray(nr, dtype='<i4').tobytes())
        f.write(np.asarray(nc, dtype='<i4').tobytes())
        f.write(np.asarray(len(va), dtype='<i8').tobytes())
        f.write(rp.astype('<i8').tobytes())
        f.write(ci.astype('<i4').tobytes())
        f.write(va.astype('<f8').tobytes())

for ds in datasets:
    p = ROOT / 'data' / ('real' if ds in ('hpcg_64cube_27pt','web-Google') else 'synthetic') / (ds + '.csr')
    nr, nc, nnz, rp, ci, va = read_bin(p)
    split = int(np.searchsorted(rp, nnz // 2, side='left'))
    cut = int(rp[split])
    for rank in (0, 1):
        if rank == 0:
            nloc = split
            rp_loc = rp[:split+1] - rp[0]
            ci_loc = ci[:cut]; va_loc = va[:cut]
        else:
            nloc = nr - split
            rp_loc = rp[split:] - rp[split]
            ci_loc = ci[cut:]; va_loc = va[cut:]
        out = OUT / f'{ds}.part{rank}.csr'
        write_bin(out, nloc, nc, rp_loc, ci_loc, va_loc)
        manifest.append({'dataset': ds, 'rank': rank, 'nrows': nloc, 'ncols': nc,
                         'nnz': int(len(va_loc)), 'split_row': split, 'file': str(out)})
    print(ds, 'nrows', nr, 'nnz', nnz, 'split', split, 'cut', cut, 'part_nnz', cut, nnz-cut, flush=True)
(OUT / 'manifest_partitions.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print('wrote', OUT / 'manifest_partitions.json')

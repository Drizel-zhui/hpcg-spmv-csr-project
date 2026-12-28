set -e
cd /root/hpcg_mpi_runs
for spec in "hpcg_64cube_27pt gpu_subwarp4" "syn_n250000_avg64 gpu_subwarp16" "syn_n250000_avg128 gpu_warp32_per_row" "web-Google gpu_subwarp8"; do
  set -- $spec
  ds=$1; ker=$2
  echo "=== $ds $ker"
  mpirun --allow-run-as-root --hostfile hosts_private.txt --mca btl_tcp_if_include eth0 --mca oob_tcp_if_include eth0 -np 2 --bind-to none \
    -x MPI_DS=$ds -x MPI_KER=$ker \
    /bin/bash -c 'r=${OMPI_COMM_WORLD_RANK}; /root/spmv/build_gpu/spmv_bench_gpu "/root/spmv/data/partition/${MPI_DS}.part${r}.csr" --out "/tmp/${MPI_DS}.part${r}.gpu.csv" --reps 10 --warmup 3 --kernels "$MPI_KER" > "/tmp/${MPI_DS}.part${r}.gpu.log" 2>&1; echo "RANK=$r"; tail -1 "/tmp/${MPI_DS}.part${r}.gpu.csv"'
done

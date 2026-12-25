#!/bin/bash
# The paper's threaded and Q8_0 cells: 1, 4 and 8 threads, f32 and Q8_0, with every large and small
# buffer of every engine at the start of a page. One hardware thread per core (cpus 0,2,4,...).
# Then the same f32 cells with one shared exp, f32 with every buffer 16 bytes off, and peak memory
# without the placing allocator. usage: threads.sh ROUNDS [STAGE...]   (main shared off16 memory build lanes kernels place8 sharedl3 memkeep)
# lanes: is C held back in Q8_0 by the order of additions all three share, or by x86-64-v3?
cd "$(dirname "$0")/.." && mkdir -p results/threads
R=$1; shift; STAGES=${*:-main shared off16 memory build}
U=bin/unified
declare -A CPUS=([1]=4 [4]=0,2,4,6 [8]=0,2,4,6,8,10,12,14)
declare -A STEPS=([synthetic_l3]=256 [stories15M]=256 [stories42M]=128)
engines() { for e in "$@"; do n=${e%%=*}; b=${e#*=}; case $b in *@*) echo "$n=$U/$b" ;; *) echo "$n=$U/$b@0$PLACE" ;; esac; done; }
bench() {   # NAME MODEL THREADS ROUNDS FLAGS -- ENGINES
    local name=$1 m=$2 t=$3 r=$4; shift 4; local flags=(); while [ "$1" != -- ]; do flags+=("$1"); shift; done; shift
    local base=${m%.q8}
    echo "--- $name  $(date +%T)  $(uptime | sed 's/.*load/load/')"
    python3 harness/bench.py models/$m.bin ${STEPS[$base]} $r --cpu ${CPUS[$t]} --threads $t --loose C-lanes,C-lanes-native,B19-block,B19-scalar,B19-checked "${flags[@]}" --out results/threads/$name.$m.t$t.json $(engines "$@")
}
for m in synthetic_l3 stories15M stories42M; do
    [ -f models/$m.q8.bin ] || python3 unified/quantize.py models/$m.bin models/$m.q8.bin
done
for s in $STAGES; do
    PLACE=%0
    case $s in
    main) for t in 1 4 8; do for m in stories15M stories42M synthetic_l3 stories15M.q8 stories42M.q8 synthetic_l3.q8; do
              bench main $m $t $R -- C=c_pool_v3 Rust=rust_v3 B19=blood_0.0.19 B22=blood_0.0.22 C-nopause=c_nopause_v3 C-omp=c_omp_v3
          done; done ;;
    shared) for t in 1 8; do for m in stories15M stories42M; do
              bench shared $m $t $R --shared -- C=c_pool_v3 Rust=rust_v3 B19=blood_0.0.19 B22=blood_0.0.22
          done; done ;;
    off16) PLACE=%16; for t in 1 8; do for m in stories15M stories42M; do
              bench off16 $m $t $R -- C=c_pool_v3 Rust=rust_v3 B19=blood_0.0.19 B22=blood_0.0.22
          done; done ;;
    memory) PLACE=; for m in stories15M stories42M stories15M.q8 stories42M.q8; do
              bench memory $m 1 5 -- C=c_pool_v3 Rust=rust_v3 B19=blood_0.0.19 B22=blood_0.0.22
          done ;;
    lanes) for t in 1 8; do for m in stories15M.q8 stories42M.q8 synthetic_l3.q8; do
              bench lanes $m $t $R -- C=c_pool_v3 C-lanes=c_lanes_v3 C-native=c_pool_native C-lanes-native=c_lanes_native Rust=rust_v3 Rust-native=rust_native B22=blood_0.0.22
          done; done ;;
    kernels) for t in 1 4; do for m in stories15M.q8 synthetic_l3.q8 stories42M.q8; do      # needs unified/variants.sh
              bench kernels $m $t $R -- C=c_pool_v3 C-lanes=c_lanes_v3 C-maddubs=c_maddubs_v3 C-omp=c_omp_v3 Rust=rust_v3 B19=blood_0.0.19 B19-block=blood_block_0.0.19 B19-scalar=blood_scalar_0.0.19 B19-checked=blood_checked_0.0.19
          done; done ;;
    place8) PLACE=; for m in synthetic_l3.q8 stories15M.q8; do                                # 16 bytes off, in 8-bit
              bench place8 $m 1 $R -- C=c_pool_v3@0%0 C+16=c_pool_v3@0%16 Rust=rust_v3@0%0 Rust+16=rust_v3@0%16 B19=blood_0.0.19@0%0 B19+16=blood_0.0.19@0%16
          done ;;
    sharedl3) bench shared synthetic_l3 1 $R --shared -- C=c_pool_v3 Rust=rust_v3 B19=blood_0.0.19 B22=blood_0.0.22 ;;
    memkeep) PLACE=; for m in stories15M stories42M stories15M.q8 stories42M.q8; do           # outgrown blocks go back to the system
              bench memkeep $m 1 5 --env MALLOC_MMAP_THRESHOLD_=131072 -- C=c_pool_v3 Rust=rust_v3 B19=blood_0.0.19 B22=blood_0.0.22
          done ;;
    build) python3 harness/buildtime.py 10 results/threads/build.json ;;
    esac
done
echo "THREADS-DONE $(date '+%F %T')"

#!/bin/sh
# Extra 8-bit kernels, for explaining gaps. They never replace the main engines.
#   c_maddubs_v3   C with vpsignb and vpmaddubsw, the usual fast AVX2 pair. Same bits as c_pool_v3.
#   blood_block    Blood, one block at a time, the block's eight partial sums added in vectors
#   blood_scalar   the same, added one by one with wrapping_add
#   blood_checked  the same, added one by one with plain +, which checks for overflow
# The paper says its Blood loop "performs per-block scalar horizontal reductions".
# The three Blood variants round differently from the main engine, so their tokens may differ.
set -e
cd "$(dirname "$0")"
CLANG=${CLANG:-clang}; BLOOD_DIR=${BLOOD_DIR:-$HOME/.blood/toolchains}; V=0.0.19
OUT=$(cd ../bin/unified && pwd)
$CLANG -O3 -march=x86-64-v3 -std=c11 -Wall -Wextra c/run.c -o "$OUT/c_maddubs_v3" -DPOOL -DQ8_MADDUBS -pthread -lm
for k in block scalar checked; do
    D=$OUT/src_blood_$k; rm -rf "$D"; mkdir -p "$D"; cp blood/*.blood "$D/"
    python3 - "$D/main.blood" $k <<'P'
import sys
p, k = sys.argv[1:]; s = open(p).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub("while b + 8 <= blocks {", "while b + 8 <= 0 {")
if k != "block":
    sub("        let two = add_pairs(v, v)\n        let one = std.simd.i32x8.to_array(add_pairs(two, two))\n", "        let one = std.simd.i32x8.to_array(v)\n" + (
        "        let sum: i32 = 0\n        for lane in 0..8 { sum = sum + one[lane] }\n" if k == "checked" else
        "        let sum = one[0]" + "".join(f".wrapping_add(one[{i}])" for i in range(1, 8)) + "\n"))
    sub("one[0].wrapping_add(one[4]).to_f32()", "sum.to_f32()")
open(p, "w").write(s)
P
    (cd "$D" && "$BLOOD_DIR/v$V/blood" build llm.main --release --opt 3 --lto thin -o "$OUT/blood_${k}_$V" >/dev/null)
done
ls "$OUT"

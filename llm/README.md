# An independent check of a Blood, C and Rust inference benchmark

The preprint *Evaluating Memory-Safe Systems Languages for CPU LLM Inference: A Controlled
Comparison of C, Rust, and Blood* (Lionel Arce, 23 December 2026) times Llama2-style text
generation in C, safe Rust and [Blood](https://blood-lang.org) 0.0.19. We found no source
code for it, so its numbers cannot be re-run as they stand.

This repository is a second, independent build of the same benchmark from the paper's
description, measured on a different machine. Sections 1 to 4 cover the single-thread f32 results,
section 5 threads, 8-bit weights, memory, binary size and build time.

## Short version

- **Agrees with the paper:** all three engines produce identical tokens, and the same story text
  the paper quotes (353 characters in f32, as there; in 8-bit the quoted opening, and 338 characters against 339). Blood's hot loop compiles to the same machine code as C's.
- **Not reproduced:** the paper's 8.1% lead for Blood over C on a memory-bound model. Here Blood is
  0 to 4% behind by median, and in no series ahead by more than 0.5%. The spread the paper reports over its 5 runs (6.9% for C, 3.9% for
  Blood) is about as large as the lead; without its raw timings no more can be said.
- **Not reproduced:** the 34 to 39% gap between Blood and C with 8-bit weights. On models that fit the
  cache it is 10 to 13% here at 1 and 4 threads, with the same core instructions in both. A likely part of the
  difference is how the loop adds up its blocks: written one block at a time, as the paper
  describes its own, our Blood falls 25 to 27% behind, or 46 to 50% with overflow-checked additions. A one-block version added in
  vectors is 33 to 36% behind. (On the two story models the one-block versions give different tokens, because they round
  differently. On the cache-sized model the tokens are the same and so are the gaps.)
- **New:** where a program's buffers happen to start in memory changes its speed by 14 to 16% on a
  model that fits the cache (f32, one thread, this CPU), in all three languages. That is larger than any
  single-thread f32 gap the paper reports, and the paper does not say how its buffers were allocated. It
  costs 2 to 4% on the memory-bound model, with intervals that include zero, so it does not explain the 8.1%, and almost none with
  8-bit weights (0 to 2.5%). On this machine Blood
  is 8 to 12% faster than the C program when C uses ordinary `malloc`, and 7 to 10% slower than
  the same C program when C asks for aligned buffers.
- **New:** with every buffer of every engine placed the same way, Rust and C cannot be told apart, and
  Blood trails by about 5% on the cache-sized model and 3.5 to 5% on the 15M model (first engines). The gap is in the attention step, where
  Blood checks bounds on every vector store. Two rewrites, still safe code, cut it to about 2%.

The fair words for the 8.1% result are "not reproduced on different hardware", not "wrong". For gaps on
models that fit the cache, buffer placement is a likely cause of differences between studies. See [What this does not show](#what-this-does-not-show).

## What the paper reports

Single thread, f32, medians of 5 runs on a Ryzen 7 7800X3D under WSL2:

| Model | C | Rust | Blood 0.0.19 |
|---|---|---|---|
| 15M (58 MB, fits that CPU's 96 MB cache) | 845.1 tok/s | 790.4 (-6.5%) | 844.0 (-0.1%) |
| 42M (159 MB, does not fit) | 223.7 tok/s | 222.5 (-0.5%) | 241.8 (+8.1%) |

The run-to-run spread it reports for these cells is 2.0% to 6.9%.

## What was built here

Three programs that do the same work in the same order of floating-point operations:
`c/run.c`, `rust/src/main.rs` (no crates, `#![forbid(unsafe_code)]`) and `blood/main.blood`
(no FFI, no unsafe). Each loads a llama2.c checkpoint in 64 KiB pieces, decodes greedily from
the start token, and times from token 1 to the last step, as the paper does. The matrix product
uses four 8-lane FMA accumulators, as the paper describes.

| | |
|---|---|
| Machine | Ryzen 9 5950X (Zen 3, 32 MB L3), WSL2, Ubuntu 24.04 |
| C | clang 18.1.3, `-O3 -march=native -std=c11` |
| Rust | rustc 1.100.1, `opt-level=3`, `lto="thin"`, `-C target-cpu=native` |
| Blood | 0.0.19 and 0.0.22, `--release --opt 3 --lto thin` |
| Method | one warm-up run each, then 30 rounds; every engine runs once a round and the starting engine rotates; pinned to one virtual CPU (WSL2 decides the physical core); tokens checked on every run |

Models: `stories15M` and `stories42M` (public, from Karpathy's tinyllamas), and
`synthetic_l3`, a seeded random model with stories15M's layer shape cut to 15.9 MB so that it
fits this CPU's cache, as the 15M model fits the paper's.

## Results

### 1. Where buffers start decides the result

Every buffer was started 0 to 15 floats into its block, with each large block mapped separately so
that it begins 16 bytes past a 64-byte boundary. Starts 4 and 12 put the weights on a 32-byte
boundary. **Correction, 24 Dec, late evening:** the small working vectors (1 to 3 KB) were not under
control here. They stayed on the heap, at offsets that differed by engine. The pattern below holds,
but the gaps between languages in it should not be used. Section 3 was run again with every
buffer placed. Median tok/s on `synthetic_l3`, 7 rounds:

| Start | C | Rust | Blood 0.0.19 | Blood 0.0.22 |
|---|---|---|---|---|
| 0 | 3298 | 3379 | 3432 | 3296 |
| 1 | 3417 | 3458 | 3237 | 3292 |
| 2 | 3383 | 3418 | 3229 | 3350 |
| 3 | 3446 | 3411 | 3290 | 3278 |
| **4** | **4159** | **4084** | **3652** | **3860** |
| 5 | 3405 | 3385 | 3285 | 3270 |
| 6 | 3350 | 3308 | 3218 | 3207 |
| 7 | 3287 | 3348 | 3237 | 3154 |
| 8 | 3404 | 3475 | 3402 | 3249 |
| 9 | 3318 | 3306 | 3228 | 3184 |
| 10 | 3393 | 3459 | 3313 | 3195 |
| 11 | 3376 | 3274 | 3224 | 3225 |
| **12** | **3958** | **3902** | **3602** | **3826** |
| 13 | 3412 | 3441 | 3249 | 3302 |
| 14 | 3476 | 3349 | 3183 | 3310 |
| 15 | 3439 | 3417 | 3203 | 3326 |

Off a 32-byte boundary, every 32-byte load in the hot loop has an even chance of straddling two
cache lines. The slowest start is 21% below the fastest for C, 20% for Rust, 13% for Blood
0.0.19 and 18% for Blood 0.0.22.

### 2. The same C program, faster or slower than Blood

Ordinary heap, nothing forced. C can ask for aligned memory in one line. A Rust or Blood vector
of floats lands wherever the allocator puts it. `synthetic_l3`, 30 rounds:

| Engine | tok/s | against aligned C | 95% interval |
|---|---|---|---|
| C, `aligned_alloc(64)` | 4070 | | |
| C, `malloc` | 3391 | -16.7% | -18.0% to -15.0% |
| Rust | 3458 | -15.0% | -16.3% to -12.7% |
| Blood 0.0.19 | 3790 | -6.9% | -8.5% to -5.3% |
| Blood 0.0.22 | 3647 | -10.4% | -12.3% to -8.9% |

Against C with `malloc`, Blood 0.0.19 is 11.8% faster and Blood 0.0.22 is 7.6% faster. Against C
with aligned buffers, they are 6.9% and 10.4% slower. It is the same C program, told to ask for memory in another way (the aligned request is also rounded up).

### 3. With every engine's buffers placed the same way

Run again on 24 December with an allocator that puts every buffer the model uses at a chosen
distance from a page start, in every engine, without touching the programs (`harness/placed.sh`, and
`suites/place/place.c`). Each column is against C with the same placement.

| Model | Placement | C, tok/s | Rust | Blood 0.0.19 | Blood 0.0.22 |
|---|---|---|---|---|---|
| synthetic_l3 (fits the cache) | aligned | 3887 | +0.1% (-1.5 to +1.7) | -4.7% (-6.2 to -3.4) | -4.8% (-6.6 to -3.4) |
| synthetic_l3 | 16 bytes off | 3252 | +1.0% (-0.2 to +2.2) | -3.4% (-4.5 to -2.2) | -2.5% (-4.3 to -1.1) |
| stories15M (58 MB) | aligned | 363.6 | +1.5% (-3.2 to +2.6) | -3.5% (-5.3 to -2.3) | -3.9% (-7.3 to -1.8) |
| stories15M | 16 bytes off | 339.5 | -1.3% (-3.4 to +1.6) | -1.4% (-4.4 to +3.2) | -1.2% (-3.9 to +2.0) |
| stories42M (159 MB) | aligned | 114.9 | +0.7% (-5.7 to +4.2) | -1.6% (-4.5 to +3.0) | -1.2% (-6.5 to +5.0) |
| stories42M | 16 bytes off | 111.5 | 0.0% (-4.6 to +1.5) | -0.7% (-3.0 to +2.3) | -0.9% (-3.5 to +2.7) |

60, 30 and 20 rounds, all engines of a model interleaved in one run. Intervals are 95%, from
resampling whole rounds.

- **What 16 bytes cost:** C loses 16.3% on the cache-sized model, Rust 15.7%, Blood 15.2% and 14.3%.
  On 15M C loses 6.6% (-9.8 to -4.9). On 42M nothing that can be told from noise.
- **Rust and C** cannot be told apart in any row.
- **Blood trails by 4 to 5%** on the two smaller models when everything is aligned, and by less when
  nothing is. On the 42M model no gap can be seen, and Blood is not ahead.
- An earlier version of this table, with only the large blocks placed, had Blood 6 to 11% behind on
  the first row. That overstated the gap.

### 4. Where Blood's gap comes from

Phase timers, `synthetic_l3`, 60 interleaved rounds, aligned. Milliseconds a run, against C:

| | C | Rust | Blood 0.0.22 | with both rewrites |
|---|---|---|---|---|
| matrix products | 56 to 57 | the same | the same | the same |
| attention | 7.37 | +1.1% | +36.4% | +11.8% |
| whole run | | | +5.5% (+2 to +8) | +2.1% (0 to +3.5) |

The matrix products, about 86% of the run, take the same time in all three. In attention, the loop
`y[at + i] += a * x[i]` keeps a bounds check on every 8-float store in Blood, 14 instructions against
6 in C. Taking an exact-length writable slice first (`xb.items.slice_mut(a, b)`) lets the compiler
drop it. Carrying row offsets forward by addition removes some checked multiplications. Both
versions are in `variants/`. It is not Blood's overflow checks in the kernels: a build with
`@overflow(wrap)` on them changed the medians by less than 2%.

Blood's own `exp` is compiled inline and vectorized in this step while C and Rust call the C
library's, so the attention figure flatters Blood.

### 5. Threads, 8-bit weights, memory, size and build time

The engines in `unified/`, 30 interleaved rounds, every buffer at the start of a page, tokens identical
in every run. C and Rust are built for x86-64-v3 here, the target Blood uses. Blood 0.0.19 against C, with
the paper's figure for comparison. "Same pool" is C with the kind of thread pool Rust and Blood have;
the paper's C uses OpenMP.

| Model | Threads | Paper | Here, same pool | Here, OpenMP C | Fits the cache there / here |
|---|---|---|---|---|---|
| 42M f32 | 1 | +8.1% | -2.1% (-3.2 to -0.3) | -1.5% (-2.9 to +1.0) | no / no |
| 42M f32 | 4 | -4.9% | -0.3% (-1.6 to +0.9) | -0.6% (-1.3 to +0.5) | no / no |
| 42M f32 | 8 | -2.1% | -0.8% (-1.5 to 0.0) | +0.3% (-0.6 to +1.4) | no / no |
| 15M 8-bit | 1 | -33.6% | -10.1% (-10.8 to -8.6) | -10.2% (-11.0 to -9.4) | yes / yes |
| 15M 8-bit | 4 | -34.8% | -12.8% (-13.4 to -12.0) | -3.2% (-3.9 to -2.6) | yes / yes |
| 15M 8-bit | 8 | -36.3% | -7.1% (-9.9 to -0.2) | +6.1% (+1.5 to +8.6) | yes / yes |
| 42M 8-bit | 1 | -37.0% | -5.6% (-6.8 to -4.7) | -5.0% (-6.7 to -4.0) | yes / no |
| 42M 8-bit | 4 | -38.8% | -1.0% (-3.6 to +0.9) | +1.3% (-0.9 to +3.8) | yes / no |
| 42M 8-bit | 8 | -36.4% | -2.8% (-3.5 to -1.8) | +2.7% (+1.5 to +4.5) | yes / no |

- **The paper's 15M f32 cells at 4 and 8 threads were not tested.** Its model fits its cache. Ours of
  that kind runs for 15 to 20 ms, and at 4 and 8 threads that mostly measures how threads hand over work.
- **8-bit at 8 threads is not settled** either: C's runs spread by 16%.
- **Rust** is level with C in f32 and 4 to 8% behind Blood in 8-bit at 1 and 4 threads on models that fit
  the cache. The paper has Blood ahead of Rust in every f32 cell; that is not seen here.
- **Memory.** When the C library gives outgrown blocks back to the system, the three are within 0.7 MB in
  every case, too close to rank (15M f32: Blood 63.6 MB, C 63.7, Rust 64.3). Without that setting Blood
  is highest in f32 (72.8). It comes from vectors that grow by doubling. The paper has Blood lowest by 1 to
  2 MB.
- **Binary:** Blood's is 19.4% smaller than Rust's as built (paper: 19.5%) and 2% larger once both are
  stripped.
- **Clean build:** C 0.59 s, Rust 2.01 s, Blood 2.54 s (paper: 1.18, 2.83, 12.87). Blood keeps finished
  pieces in a cache shared by all projects; with that warm it is 0.75 s. These programs are shorter
  than the paper's.

### 6. Why the 8-bit gap differs

The paper says its Blood loop "performs per-block scalar horizontal reductions" and names AVX-512 in C and
Rust as the other cause. Ours adds up eight blocks together in vectors. These variants change only the
8-bit kernel (`unified/variants.sh`). Against C with the same instructions, 30 rounds, Blood 0.0.19:

| | 15M, 1 thread | 15M, 4 | cache-sized, 1 | cache-sized, 4 |
|---|---|---|---|---|
| Blood, eight blocks together | -10.0% | -11.9% | -12.4% | -12.8% |
| Blood, one block at a time, `wrapping_add` | -25.4% | -27.1% | -27.1% | -25.5% |
| Blood, one block at a time, added in vectors | -34.4% | -36.3% | -36.5% | -33.3% |
| Blood, one block at a time, plain `+` (checks for overflow) | -49.1% | -49.5% | -49.1% | -45.8% |
| C with `vpmaddubsw` | +8.6% | +10.9% | +9.0% | +6.9% |
| C, the usual order of additions | -2.1% | -3.2% | -4.8% | -4.3% |
| *Paper, Blood* | *-33.6%* | *-34.8%* | | |

- The paper's gap lies inside the range of the one-block-at-a-time versions. That fits the second
  cause the paper gives. It is still a guess about code we have not seen.
- **AVX-512 could not be measured** on this CPU. clang 18.1.3 puts none in our C kernel when built for the
  paper's CPU, so for C it looks like the weaker cause.
- **C has a faster usual kernel** with the same tokens. Against that one our Blood is 17 to 21% behind.
- Building C and Rust for this exact CPU instead of x86-64-v3 made them 1 to 3% slower at 1 thread.
- **Placement:** 16 bytes off costs C 0 to 1%, Rust 2 to 2.5% and Blood 0 to 1% in 8-bit. The loads are 16
  bytes wide, so at that offset none of them crosses a cache line.

## What this does not show

- **Not the paper's code.** These are new implementations. A gap here may come from this code,
  not from the language, and the paper's own C, Rust and Blood were never seen.
- **Not the paper's machine.** Zen 3 with 32 MB of cache against Zen 4 with 96 MB. The cost of a
  load that straddles two cache lines was measured on Zen 3 only. Whether Zen 4 pays the same is
  not known here.
- **Not the paper's allocation.** The paper does not say how buffers were allocated or aligned.
  Section 2 shows the result can go either way on that choice. It does not show which case the
  paper was in.
- **Not the paper's 42M model.** That model is synthetic and was not published. `stories42M` has
  the same shape and size.
- **Not the best 8-bit code** in the main table. All three use the instructions the paper names; section 6
  has a faster C.
- **Not attempted:** the second preprint by the same author, on constrained decoding.
- **Noise.** Runs here usually vary by 2% to 7%, and by up to 26% on the small models with 8 threads. We read nothing into gaps under about 3%.
- **Intervals** in this file were made by the harness. The paper's come from `analysis/make_tables.py`, which keeps rounds together, and can
  differ by a few tenths.

## Run it

```sh
mkdir -p models && (cd ../suites/place && mkdir -p bin && gcc -O2 -shared -fPIC -o bin/place.so place.c -ldl)
sh build.sh                                   # needs clang, cargo and Blood 0.0.19 and 0.0.22
python3 harness/make_model.py models/synthetic_l3.bin 288 768 3 6 4096 256 20261224
sh unified/build.sh && ./harness/threads.sh 30        # section 5
sh unified/variants.sh && ./harness/threads.sh 30 kernels place8 sharedl3 memkeep lanes   # section 6
sh harness/final.sh 30 4                      # the first runs, 30 rounds on core 4
sh harness/placed.sh MODEL STEPS ROUNDS CPU "0 16"   # placement, one offset at a time; section 3 used one interleaved run (engine=binary@0%OFF)
python3 harness/phases.py MODEL STEPS ROUNDS CPU OUT.json name=binary ...   # section 4
python3 harness/sweep.py models/synthetic_l3.bin 128 7 4 C=bin/run_c Rust=bin/run_rust Blood=bin/run_blood_0.0.22
```

`stories15M.bin` and `stories42M.bin` come from
[karpathy/tinyllamas](https://huggingface.co/karpathy/tinyllamas). The first engines (`bin/run_*`) take
`CHECKPOINT STEPS [START]`, where `START` moves every buffer that many floats into its block; the threaded ones (`bin/unified/*`) take
`CHECKPOINT STEPS THREADS [START [shared]]`. `make_model.py` needs NumPy. The harness writes into
`results/`, so work in a copy if you want to keep the supplied timings.
`--mapped` in the harness sets `MALLOC_MMAP_THRESHOLD_=1024`, which gives most buffers their own
mapping (some small vectors stayed on the heap, which is why section 3 uses the allocator). Raw results are in `results/`.

`build.sh` and `build_variants.sh` also make "phases" builds, which report the time spent in the
matrix products, in attention and in everything else.

## Credit

The checkpoint layout and the two story models are from Andrej Karpathy's llama2.c.

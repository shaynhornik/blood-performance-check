# Findings: published Blood performance claims against our own runs

Runs finished 25 Dec 2026, 3:50 AM; labels aligned with the paper later that morning. Status: **confirmed** = the same program is faster and
our ratio is within 10% of the published one; **same direction** = the same program is faster, ratio further away; **differs** = the faster program
changes; **could not test**. *Near level* means both ratios are within 5% of 1. The inference intervals are the paper's (`analysis/make_tables.py`, whole rounds kept together). Numbers in brackets are entries in `published-claims.json`. Our machine: Ryzen 9 5950X (Zen 3, 32 MB L3),
WSL2, Ubuntu 24.04. "Differs" means our run gave a different answer on our machine with the
versions named. It does not mean the claim is wrong where it was made.

## Preprint 1: LLM inference in C, Rust and Blood (Arce, 23 Dec 2026). No code published.

Our own engines, written from the paper's description (`llm/`). Blood 0.0.19,
as in the paper, unless 0.0.22 is named. In the threaded, 8-bit and memory runs C and Rust are built
for x86-64-v3, the same as Blood; the paper built them for its own CPU. Intervals are 95%, resampling
whole rounds; 30 rounds in the main runs, 60 (small model) and 20 (42M) in the interleaved placement runs. "Pool C" is C with a similar thread pool to Rust and Blood; the
paper's C uses OpenMP, and that comparison is given too. Reworded on 25 Dec after an adversarial review
(`reviews/review-2026-12-25-llm.md`).

**Which of our cells answer which of the paper's.** Its CPU has 96 MB of cache, ours 32 MB. Its 15M f32,
15M 8-bit and 42M 8-bit models all fit its cache. Here only the 15M 8-bit model and our own
small model (`synthetic_l3`, f32 and 8-bit) do. The 42M f32 model fits neither.

| Claim | Our result | Status | Run |
|---|---|---|---|
| Same tokens in all three languages, and the quoted story text [19] | Same tokens as each other in all 18 main configurations, f32 and 8-bit, at 1, 4 and 8 threads (the one-block 8-bit variants change the text). The opening the paper quotes is the same. A run of 97 tokens gives 353 characters in f32 and 338 in 8-bit; the paper has 353 and 339 for 96. The full texts could not be compared | **confirmed** | all runs |
| No bounds checks in the inner dot-product loops | f32: same instructions as C's loop. 8-bit: ours keeps a pair of checks per eight blocks, and more for leftover blocks | **confirmed** for f32; our 8-bit loop is not theirs | objdump |
| 1 thread, f32 model that fits the cache: Blood ties C (-0.1%, CV 2.9% and 5.2%) [14] | Placed identically: -4.7% (-6.2 to -3.3) with the first engine, -2.0% (-3.5 to +0.1) with the newer one, against pool C. Changing how C asks for memory moves the same Blood engine from 11% ahead to 8% behind | **confirmed**, near level, and fragile | `placed/synthetic_l3`, `threads/main.synthetic_l3.t1` |
| 1 thread, f32 model in main memory: Blood +8.1% over C [14] | -1.6% (-4.3 to +3.0) and -2.1% (-3.2 to -0.3) against C without OpenMP. Against OpenMP C, as in the paper: -1.5% (-2.9 to +0.9). By median, no series has Blood ahead of C placed the same way by more than 0.5% | **differs** (not reproduced). The spread the paper reports (CV 6.9% and 3.9%, 5 runs) is about as large as the lead. Buffer placement does not explain it: 16 bytes cost 2 to 4% on this model here, with intervals that include zero | `placed/stories42M`, `threads/main.stories42M.t1` |
| Blood faster than safe Rust at every f32 point (+5% to +19%) [14] | 42M: Rust ahead by 2.3% at 1 thread, level at 4 and 8. Cache-sized model, 1 thread: Rust ahead by 3.3% (+1.0 to +4.3) | **differs** | `threads/main.*` |
| 4 and 8 threads, f32 model in main memory: Blood 5% and 2% behind C, Rust 9.5% and 6.8% behind [14] | Blood -0.3% and -0.8%, Rust +0.7% and -0.4%: all level at the memory limit | **confirmed** for Blood, near level; Rust **differs** at 4 threads and is **confirmed** at 8 | `threads/main.stories42M.t4, t8` |
| 4 and 8 threads, f32 model in cache: Blood 11.5% and 3.0% behind C, Rust 16.5% and 18.7% behind [14] | No good match: the real 15M does not fit our cache, and our small model runs for only about 20 ms (Blood 12 and 18% behind pool C, 1 and 5% behind OpenMP C) | **could not test** | `threads/main.synthetic_l3.t4, t8` |
| 8-bit weights: Blood 34 to 39% behind C, Rust 19 to 35% behind [15] | Models that fit the cache, same core instructions in both: Blood 10 to 13% behind pool C at 1 and 4 threads; against OpenMP C 10 to 13% behind at 1 thread and between 3% behind and 1% ahead at 4. 8 threads is too noisy to say. 42M does not fit our cache (Blood 1 to 6% behind pool C there), so it is not comparable. Rust is 4 to 8% behind Blood on the models that fit the cache, at 1 and 4 threads | **same direction**, a much smaller gap, against pool C and at 1 thread against OpenMP C. At 4 threads against OpenMP C Blood is 3.2% behind on 15M and 1.3% ahead on the small model | `threads/main.*.q8.*` |
| The 8-bit gap comes from AVX-512 and from "per-block scalar horizontal reductions" [15] | Our Blood adds eight blocks together in vectors and is 10 to 13% behind. Written one block at a time it is 25 to 27% (added one by one, no overflow check), 33 to 36% (added in vectors) or 46 to 50% behind (plain `+`, checked). The paper's 34 to 39% is inside that range. The one-block versions give other tokens on the story models (different rounding) and the same tokens on the cache-sized model, with the same gaps. AVX-512 cannot be measured here; clang puts no 512-bit instructions in our C kernel for the paper's CPU, rustc does in our Rust one | Second cause **plausible**: the result is that sensitive to one loop. We have not seen their code. First cause **could not test** | `threads/kernels.*` |
| Lowest memory of the three in all four cases [16] | With one C library setting (outgrown blocks go back to the system) all three are within 0.73 MiB in every case, too close to rank. Without it Blood is highest in f32 (72.8 MiB against 63.8 and 64.3; 181.3 against 165.4 and 166.0; highest of five runs) and level in 8-bit | **depends on one C library setting** (how growing vectors leave memory behind) | `threads/memkeep.*`, `threads/memory.*`, `run2/*` |
| Blood's binary 19.5% smaller than Rust's [17] | 19.4% smaller as built (0.0.22: 12.9%); 2% larger after `strip` (0.0.22: 10.2%) | **confirmed** as built, **differs** once both are stripped | `threads/build.json` |
| Clean build: C 1.18 s, Rust 2.83 s, Blood 12.87 s [17] | 0.59, 2.01 and 2.54 s with nothing cached; Blood 0.75 s with its shared cache warm | **same direction**: Blood 1.3 times Rust here, 4.5 times there. Our Blood source is half the size of theirs (841 lines against 1,838), which may be part of it. | `threads/build.json` |

Our own additions, not claims of the paper: in the first engine Blood's attention loop checked every
vector store and took 36% longer than C's; two safe rewrites cut Blood 0.0.22's extra time over C from 5.5% to
2.1% of the whole run. C is not at its best in 8-bit either: the usual fast AVX2 instruction pair gives the same tokens and is
7 to 11% faster (`threads/kernels.*`), which leaves our Blood 17 to 21% behind. Moving buffers by 16 bytes
costs 14 to 16% in f32 on the model that fits the cache (1 thread) and at most 2.5% in 8-bit, where the weights are loaded 16 bytes at a time (`threads/place8.*`).

## Preprint 2: constrained decoding (Arce). No code published.

| Claim | Our result | Status |
|---|---|---|
| Everything in it [20 to 27] | Too large to rebuild from the description | **could not test** |

## Anomaly's own numbers

Measured by Anomaly with Blood 0.0.17 on a shared cloud machine, labelled "exploratory" by them.
We found no public 0.0.17, so ours are on 0.0.19 and 0.0.22.

| Claim | Our result | Status |
|---|---|---|
| The published tables follow from the raw receipts | Their own three checks pass on our copy (commit 0e90979) | **confirmed** |
| Five small kernels against C: 0.98x overall [8] | 0.97x as built, 1.00x with thin LTO (0.0.22). nbody 0.83 to 0.89x, fannkuch 1.17 to 1.28x, binary-trees 0.91x (published 1.09x, called inconclusive there) | **confirmed** overall, near level; binary-trees **differs** |
| spectral-norm: Blood 0.83x of C [8] | 0.98x | **same direction**, a smaller loss |
| LZ4 against liblz4: 0.94 to 1.01x [9] | 1.00 to 1.05x against clang, 1.02x overall (published 0.96x) | **differs**, near level |
| zlib level 6: 1.38x faster than libdeflate, file 1.1% smaller (home page) [3] | 1.17x. Level 1: 1.46x (published 1.76x); level 9: 1.17x (1.35x); decompress 1.13 to 1.17x (1.27x). Our file is 1.07% smaller | speed: **same direction**, about half the lead; file size: **confirmed** |
| JSON stream, gsoc file: 1.42x faster than simdjson (home page) [2] | 1.16x with thin LTO, 1.11x without | **same direction**, about a third of the lead |
| JSON, all 11 rows: 1.16x, with typed twitter a loss at 0.72x | 1.12x with thin LTO; typed twitter a loss at 0.76x (0.0.19) to 0.80x (0.0.22) | **confirmed** |
| 4K JPEG decode: 1.23x faster than libjpeg-turbo (home page) [5] | 1.23x (0.0.19), 1.20x (0.0.22) | **confirmed** |
| PNG decode 3.2 to 4.4x libpng; WebP lossless decode 1.34x [5] | 3.1 to 3.9x; 1.13x | PNG photo **confirmed**, PNG screen and WebP **same direction** |
| PNG encode 12.7x, lossless WebP encode 14.3x [5] | 7.9x and 9.8x on the vendor's own pictures, but the presets differ and the WebP picture compresses to about 2.5 KB | **same direction**, about two thirds of the lead; the set-up is not like for like. See the next row |
| The same two encoders on real pictures, against the rival's settings that give files of about the same size (our own test: three photos and one screen) | PNG: 1.2 to 1.6x faster than libpng's fastest normal level, with files 12 to 19% smaller. libpng with one fixed filter is as fast or faster on three of four, with files 20 to 33% larger. WebP: about 3x faster than libwebp's fastest preset, files 2% smaller to 4% larger on photos and a third of the size on the screen. libwebp's default makes files 7 to 20% smaller on photos and half the size on the screen, and takes 5 to 30 times as long. | Blood **leads**, by much less than the headline suggests |
| Regex: 2.5x faster than Rust's regex, 8 of 8 [10] | 2.4 to 2.5x, 8 of 8 | **confirmed** |
| bgrep 2.37x faster than ripgrep 14.1.0, one thread, regex over a log (home page) [0] | 2.33x (2.28 to 2.41); 2.31x against ripgrep 16.0.0 built its fastest way. Same ripgrep file, same corpus, same matches | **confirmed** |
| Two more searches: 2.09x (compiler source, one thread), 1.49x (tree count, threads) [0] | 1.68x (1.65 to 1.71) and 1.47x (1.44 to 1.50); against the best ripgrep 16 build 1.35x and 1.41x. Our compiler source is v0.0.19's, theirs v0.0.17's | first **same direction**, second **confirmed** |
| All 54 command-line comparisons, nine tools: 2.65x overall against the rival each table names | 2.49x overall (0.0.22), outputs match in all 54 (16 of them after sorting or removing headers). By tool, published / ours: bgrep pinned 1.52 / 1.52, unrestricted 1.63 / 1.53, bjq 12.5 / 11.4, bawk 2.65 / 2.61, bdiff 4.4 / 4.9, bwc 3.5 / 4.0, bsed 3.2 / 2.4, bsort 6.7 / 5.3, bdu 1.03 / 1.07, bhash 1.09 / 1.12 | **confirmed** |
| bgrep with threads beats ripgrep on the compiler source: 1.11x and 1.06x | 0.78x and 0.72x: ripgrep is faster on both here | **differs** on these two of the six threaded rows. The machine has 16 threads; theirs is not matched |
| WebAssembly 25 to 27% smaller than Rust after gzip [6] (Blood 0.0.18, clang 23) | Blood 0.0.19: 23% smaller built for speed, 24% built for size. Blood 0.0.22: 23% and only 14%. Built with clang 19.1.1 | **confirmed** for speed builds and for 0.0.19; **same direction** for the for-size build on 0.0.22. Sizes only (`results/wasm-sizes.txt`), output not tested |

## Third parties

| Claim | Our result | Status |
|---|---|---|
| Pixel restore: Blood level with Rust (10.58 against 10.67 ms) [46] | Level or a little ahead with 0.0.22 (+2 to +7% in all four later runs); 0.0.19 anywhere from 17% behind to 8% ahead. The first run had both about 20% behind (0.80x and 0.81x). All against Rust's GNU build; the source used musl, against which ours are 0.82x and then 1.05x. Each program, in both languages, runs at one of two speeds (about 3.3 or 4.5 ms), and how often it lands in the slow one drifts between runs (on one picture, 0.0.22 in 23 of 30 rounds at first and 5 of 30 in the repeat; Rust 5 and 6). Cause not known; changing the build, the input method or the placement did not bring the first result back. Our own stand-in pictures; Rattle not run | first session **differs** (0.80x), later ones **confirmed**. Do not rank by this test |
| lang-speed-bench against C++: raster2d 0.76x, mini-wasm 0.74x, mini-sql 0.84x, mini-uv 1.09x, cdcl-sat 0.96x, zlib 1.01x [47] | 0.83, 0.72, 0.96, 1.28 and 0.92x (0.0.22). zlib 0.98x: 0.95x on the real files (0.94 to 0.99), 1.01x on the made-up one. Our compilers are clang 18 and Rust 1.100.1, theirs clang 21 and Rust 1.94.1 | raster2d, mini-wasm and cdcl-sat **confirmed**; mini-sql and mini-uv **same direction**, Blood doing better here; zlib **differs**, near level |
| blood-lab: Blood with overflow checks equals Rust with them (3.95 against 3.98 ms), Rust without them slower (4.55 ms) [53] | Level within the noise (2.9 to 3.1 ms; 0.0.22 is 3 to 7% slower, but its interval includes zero), Rust without checks not slower | first half **differs**, near level (1.01x there, 0.97x here); second half **differs** (1.15x there, 0.93x here) |
| bhexyl: Blood binary 524.2 KiB stripped, Rust 527.8 [45] | 524.1 and 524.6 KiB with 0.0.19; 550.1 KiB with 0.0.22 | **confirmed** on 0.0.19 (sizes) |
| Rechecking after an edit, 500 and 2,000 functions: 4.2x and 2.5x faster than a cold check (56 and 111 ms, on a Mac, 0.0.20) [66] | 6.1 to 6.5x and 3.4 to 3.5x (30 to 31 and 71 to 77 ms) | **same direction**, larger gain here |
| Check after a one-line edit, Blood against `cargo check`: bhexyl 5.9x faster [45], B-tree ports 4.7 and 5.0x [30] | bhexyl 3.9 to 4.2x (28 to 30 ms against 118); B-tree 1.8 to 2.1x (Astra) and 1.03 to 1.11x (Opus, edit in the main file) | **same direction**, smaller lead |
| B-tree ported by six AI models, against the Rust original on a million keys (numbers / text) [28]: Astra 1.98 / 2.43x, Opus 1.06 / 1.62x, MiniMax 0.55 / 0.45x, Kimi 0.41 / 0.70x, DeepSeek 0.34 / 1.09x | 2.59 / 2.41x, 2.00 / 1.96x, 0.93 / 0.50x, 0.69 / 0.73x, 0.60 / 1.29x (0.0.19, 30 rounds). The article's own driver for the original is not in its archive; we used the archive's other driver over the same library | Astra text and Kimi text **confirmed**; the rest **same direction**. The order of the ports is the same |
| Neon's port: 0.46 / 0.46x [28] | Text 0.47x. On number keys its checksums differ from the Rust original's in four of six tests, with both Blood versions | text **confirmed**; numbers **could not test** |
| The same tree design in Rust: Astra 2.7x against 2.2x in Blood, Opus 1.4x against 1.3x [28] | Rust is ahead or level in both pairs: Blood at 0.98 (numbers) and 0.57 (text) of its Rust twin for Astra, 0.95 and 0.92 for Opus | the design of the tree seems to matter more than the language, as the article says. Astra's reported lead of about 15% over its Rust twin on numbers did not recur (0.98x) |
| Optimized rebuild after a one-line edit: bhexyl 14x faster than cargo (0.48 s against 6.72) [45], B-tree ports 3.0 and 2.7x [30] | bhexyl 2.6 to 2.8x (1.27 to 1.33 s against 3.49); B-tree 2.2x and 1.9 to 2.0x. The edited line is code the program runs, and the program file changed every time | **same direction**, smaller, for all three. The author's edit is not stated; an edit to unused code gives 54 to 60x, so the choice of edit decides this number |
| Dev rebuild after a one-line edit, bhexyl: Blood 1.28 s, cargo 1.08 s [45] | Blood 0.93 (0.0.19) and 1.17 s (0.0.22), cargo 0.26 s: cargo is 3.6 to 4.5x faster | **same direction**, a larger loss here |
| bhexyl speed against the idiomatic Rust version: 0.78x overall, ahead in 6 of 14 rows [45] | With four virtual processors 0.77x over the 14 shared rows, ahead in 7 of 15, same winner as published in 13 of the 14 shared rows (0.0.22). **With all 16 virtual processors available the picture flips** (ahead in 12 of 15), because on the five biggest rows that Rust build takes 1.8 to 10 times as long with 16 available as with four. Why is not known; keeping freed memory does not help. The author's low-level Rust version beats Blood in 14 of 15 with all 16 available | **confirmed** with four processors. The thread count decides the ranking |

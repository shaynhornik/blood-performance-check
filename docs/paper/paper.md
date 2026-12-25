---
title: "Do Blood's Speed Claims Hold Up? An Independent Re-Run on One Desktop, and What Sixteen Bytes Can Do to a Benchmark"
author:
  - |
    Shayn Hornik, independent researcher\
    shayn@shaynhornik.com, shayn.hornik@sinclair.edu\
    ORCID [0009-0006-2129-9939](https://orcid.org/0009-0006-2129-9939)
date: "25 December 2026"
abstract: |
  Blood is a new memory-safe systems language, and many claims about its speed were published in December 2026. We
  re-ran a selection of them on one desktop computer (AMD Ryzen 9 5950X, Zen 3), mostly with 30 interleaved rounds. Most of
  the vendor's results hold in direction, often with a smaller lead. Blood's search tool was 2.33x as fast as ripgrep on the published
  test (published: 2.37x). Over the vendor's 54 command-line comparisons the geometric mean, the usual average for ratios, is 2.49x (2.65x from the published timings). In
  compression Blood led by 1.17x and in JSON streaming by 1.11x, where 1.38x and 1.42x were published. Of 54 tool and 42 library
  comparisons, 51 and 37 kept the same faster program. One preprint on language-model inference came without code, so
  we wrote C, Rust and Blood engines from its description. On a 42M-parameter model and one thread it reports Blood 8.1% ahead of C built with OpenMP;
  our Blood's median was 1.5% behind such a build, with an interval that includes zero, and it was not ahead of safe Rust either. With 8-bit weights it reports Blood 34 to 39% behind; on models that
  fit our cache, at one and four threads, ours was 10 to 13% behind a C build with a similar thread pool. Adding up the products one block at a time widened that gap to between 25 and 50%, depending on how
  the sums were written. We also found that moving a program's buffers by 16 bytes cost C, Rust and Blood 14 to 16% of their speed on
  one thread, on a 32-bit model that fits the cache. That is more than the three differ from each other when their buffers are placed alike. Our C program was slower or
  faster than the same Blood program depending on whether it asked for aligned memory. We release our code, the timings and the runs we set aside.
---

<!--
Build: bash docs/paper/build.sh (pandoc + tectonic; writes docs/paper/paper.pdf).
analysis/make_tables.py recomputes the ratios and intervals from the raw per-round files into analysis/out/.
-->

# Introduction

Blood is a systems language that is designed to prevent memory errors without a garbage collector. It also checks for integer overflow, even in
optimized builds. The first public version we found, 0.0.19, came out in December 2026. Within days its makers, independent programmers
and one preprint had published numbers comparing it with C, C++, Rust and well-known command-line tools. Many of the
numbers are striking: 2.37 times as fast as ripgrep, 15 times as fast as jq, 8.1% faster than C.

We re-ran a selection of these claims and asked three questions:

1. Do the published claims hold on a different machine, with compilers anyone can download?
2. Where a claim does not hold here, can we find out why?
3. How much of a typical gap between two languages could come from something that has nothing to do with the language?

Our main findings:

- **The vendor's claims mostly hold, often with smaller leads.** We could test six of the seven headline claims on the
  language's home page. Four came within 10% of the published ratio, two showed a clearly smaller lead, and none changed its
  winner (Section 5.3).
- **The preprint's f32 leads did not reproduce with our engines.** On the large model and one thread, our Blood was 1.5% behind C with OpenMP where the preprint has it 8.1% ahead,
  and it was not ahead of safe Rust (Section 5.2). Our code, processor and model are not the preprint's, so this does not show that its numbers
  were wrong where they were measured.
- **The 8-bit gap depends on how the kernel is written.** Four ways of adding up the same products put safe Blood anywhere
  from 10% to 50% behind C on the models that fit our cache (Section 5.2).
- **Sixteen bytes can matter more than the language.** On one thread and a 32-bit model that fits the cache, moving the buffers by 16 bytes costs
  14 to 16% in every language we tried. Placed alike, the languages are within 5% of each other (Section 6).

This is a check of published numbers on one computer. It is not a ranking of languages, and it cannot say that a
result was wrong on the machine where it was measured.

# Related work

**Layout can decide a benchmark.** Mytkowicz et al. (2009) showed that changing the link order or the size of the Unix environment can
reverse whether `-O3` beats `-O2`. Stabilizer (Curtsinger and Berger, 2013) randomizes the placement of code, stack and heap so that a result does not rest on one
layout. Small effects of this kind keep turning up: eight bytes of padding nearly closed the gap between two SIMD implementations in a database
engine (Benson et al., 2023), and code alignment moved microbenchmarks by up to 10% on an isolated core (Allain et al., 2024). AMD's guide for its Zen 3 server
processors says that a load spanning a 64-byte boundary takes at least one extra cycle (AMD, 2020). That alignment matters is therefore old news. What we add is narrow: a measurement
of what data placement does to the same application in three languages, in a comparison where the ranking of those languages is the claim.

**Repeating a measurement.** Georges et al. (2007) separate variation between fresh processes from variation inside one process, and Kalibera and
Jones (2013) show how to spend repetitions where the variation is; they also find layouts that are consistently slow with little spread, so a tight interval does not rule out layout bias. Timings are often
skewed or have several modes, which is a reason to resample instead of assuming a normal distribution (Li et al., 2015). The order of trials can matter too (Duplyakin et al., 2023).

**Comparing languages.** Marr et al. (2016) restrict their benchmarks to features that all the languages share, so as to compare compilers. Comparisons of independently written programs, such
as the well-known energy ranking of 27 languages (Pereira et al., 2017), answer a broader question. Van Kempen et al. (2025) show how much of that ranking comes from differences in
parallelism, vector instructions and libraries. Most of the claims we check are of this broader kind: they compare one tool with another.

**Re-running performance claims.** Wang et al. (2022) revisited eleven database studies and found that a large advantage could disappear when one setting
changed. In a reproducibility report for SIGMOD, Shen (2024) confirmed most speedups and listed the ones that reversed. We follow that style: a verdict for each claim, not one for a whole paper.

**The cost of safety checks.** Restoring bounds checks in a Rust decompressor cost between 2.5% and 7.7% depending on compiler, processor and workload (Popescu et al., 2021), while on
Arm Morello removing them changed little (Harris et al., 2023). Section 6.3 removes a bounds check from one Blood loop with two safe rewrites.

# What we checked

We collected published claims about Blood's performance on 24 December 2026: 71 entries, some of them repeating each other,
from the language's website and benchmark repository, two preprints, news articles and public repositories. From these
we took the claims that (a) compare Blood with another language or tool, or give a time that can be measured again,
(b) come with code, or with a description complete enough to rebuild from, and (c) run on x86-64 Linux with free
software. This is a selection by what could be re-run, not a random sample, and claims that come with code may well be the more
careful ones.

| Source | What it claims | Code public? | Tested here |
|---|---|---|---|
| Anomaly, the vendor (2026a, 2026b) | Search, JSON, compression, images, regex, small kernels, WebAssembly size | Yes; compiler version 0.0.17 is not | 42 library workloads, 54 tool comparisons, module sizes |
| Arce (2026a) | LLM inference in C, Rust and Blood | No | Speed, output, memory, size and build time, with our own engines |
| Arce (2026b) | Constrained decoding for LLMs | No | Not tested |
| Caparas (2026) | B-tree ported to Blood by six AI models; build times | Mostly | Six ports, build times |
| sharifhsn (2026) | Hex viewer against Rust | Yes | Speed, size, build times |
| Shomvel (2026) | Ten workloads against C++ | Yes | Six of ten |
| bebuu-998 (2026) | Pixel restore against Rust | Yes | Yes, without the third language in it |
| Eufrasio (2026) | Game simulation against Rust | Yes | Yes |
| Folch (2026) | Time to re-check after an edit | Yes | Yes |

Table: Sources. "Tested here" covers Blood against its rivals, not every row each source prints.

**Not tested.** One of the seven headline claims on the home page (parsing numbers 1.40x faster than fast_float); the vendor's
compile-time claims on programs of a million lines and more; its newer 28-case comparison with ripgrep 16 (we did run ripgrep 16 on the 21 older searches and report three); its network and database benchmarks; the preprint's latency and bandwidth figures; the second preprint; several small community projects; and claims made on Apple
hardware, except one that only compares Blood with itself. The full list of 71 is in the repository.

# Method

## Machine and compilers

All timings used for the comparisons come from one desktop: an AMD Ryzen 9 5950X (Zen 3, 16 cores, 32 MB of L3 cache per group of eight
cores, no AVX-512), running Ubuntu 24.04 under WSL2 with 16 virtual processors. Single-thread programs were pinned to one virtual
processor (one repeat of the pixel test was not); compilers were not. WSL2 decides which physical core that is, and we do not control it. We also do not
control clock speed or temperature.

We used Blood 0.0.19 and 0.0.22, clang 18.1.3, gcc 13.3 and rustc 1.100.1. The vendor's timings used Blood 0.0.17, for which
we found no public version, and clang 23, on a shared cloud server (EPYC 9554P, Zen 4). The vendor itself calls them exploratory. Unless we say otherwise, numbers for the
preprint use Blood 0.0.19, the version it tested, and other numbers use 0.0.22.

## Timing

Within a test, every program runs once per round, and the order rotates from round to round after one or two warm-up rounds (for the vendor and third-party tests it is also reversed every other round). We ran 30 rounds unless
stated. The exceptions: 20 to 60 for buffer placement, 40 for two pixel tests, 12 processes for the matrix test in Section 6.1, 10 for builds of
our engines, and 5 for memory and for one compiler test. Where a program reports the time of its own work we use that; otherwise we time the whole process.

We take each program's median and divide, so that a ratio above 1 means Blood is faster. Intervals are 95% bootstrap intervals: we draw 5,000 new samples of whole rounds, so that a slow moment that
hits all programs together does not count as a difference between them. They describe one session on one machine, not other sessions or other machines. Rotating does
not balance everything: a program can keep the same neighbours, and with some program counts it does not visit every position. Randomizing the order would be better (Duplyakin et al., 2023).

For the vendor's tests we compared the printed output with the rival's, in the timed runs or, for 16 tools whose lines or headers may differ, in a separate run after sorting or removing them.
The inference engines must print the same tokens. The compiler tests check only that the build succeeds and, for the edits we report in Table 4, that the program file changes.

Partway through the study, other work on the same computer disturbed some runs. We set those runs aside, kept them in
the release, and added a guard: the harness reads the system's total processor time and repeats a round, up to a limit, in which more than 1.5
threads were busy with something else. The guard never looks at the timings.

We do not read meaning into gaps under about 3%, whatever their interval says, because repeats moved by that much: our Rust and C engines, both placed at
the start of a page, gave a ratio of 0.98 in one run (12 rounds) and 1.01 in another (60 rounds).

## Rebuilding the preprint's engines

We found no code for the first preprint, and it says that its checkpoint for the 42M model is synthetic. We wrote C, safe Rust and Blood engines from its
description: the same model layout, 64 KiB streaming loader, four 8-lane fused multiply-add accumulators in the f32
kernel, one dispatch for the three attention projections, spinning thread pools in Rust and Blood, OpenMP in C, and
8-bit blocks of 32 weights. We added a C build with a similar pool of waiting threads ("pool C"), so that C and Blood can be compared without OpenMP on one side only.
These builds target x86-64-v3, Blood's default, while the preprint built C and Rust for its own processor. Rust and Blood use no unsafe code.
These engines add in the same order and must produce the same tokens as each other, and they do, in
each of the 18 combinations of model, precision and 1, 4 or 8 threads. We generate 256 tokens on the small models and 128 on the 42M model, twice as many as the preprint; the 42M model here is the
public stories42M, which has the shape and size of its synthetic one.

The model files follow llama2.c (Karpathy, 2023). The preprint's models are 58 MB (15M parameters, f32), 159 MB (42M, f32), 16 MB and 45 MB (8-bit). Its processor has 96 MB of cache and
ours has 32 MB, so its 58 MB model fits its cache and not ours. We therefore added a synthetic model of 15.9 MB with the 15M
model's layer shape, and we compare cells by whether the model fits the cache, not by name.

## Placing buffers

To control where buffers start, we wrote a small allocator that is loaded in front of the system's. It gives every
ordinary heap block of 256 bytes or more its own pages and starts it a chosen number of bytes past a page boundary, in any language, without changing the
program. We checked with its log that this covers the model, the key/value cache and every working vector (the log is not in the release). Requests that
already ask for an alignment pass through, so in these runs our C engine uses ordinary `malloc`. We compare 0 bytes with 16 bytes. The processor moves data in
64-byte cache lines. Starting 16 bytes late makes every second 32-byte load in a loop that walks through an array span two of them; starting 32 bytes late does not, which gives us a control (Section 6.1). The placement runs use an earlier set of engines, with C and Rust built for
this processor.

## Verdicts

We use four labels, applied to the unrounded ratios. **Confirmed**: the same program is faster, and our ratio is within 10% of the published one. **Same direction**: the
same program is faster, but our ratio is more than 10% away. **Differs**: the faster program changes. **Could not test**: we have no comparable
measurement. We add *near level* where both ratios are within 5% of 1, because a change of winner means little there. The labels are only a reading aid. With a limit of 5% in place of 10%, about a third of the "Confirmed" rows in Tables 3 and 4 that give a single ratio would become "Same direction". We settled on these rules when writing up, after the runs, so readers
should look at the numbers and not only at the labels.

# Results

## Overview

Figure 1 puts the published ratios beside ours.

![Selected speed comparisons, published and ours. Values above 1 mean Blood is faster. Published ratios are computed from the published timings, so they can differ from the home page in the last digits. The JSON stream row uses the builds with link-time optimization. The inference rows use C with OpenMP, like the preprint; Table 2 shows both C builds. The 15M f32 and 42M 8-bit models fit the preprint's cache but not ours.](figs/fig-claims.pdf)

Of the 54 command-line comparisons, 51 have the same faster program as published, and of the 42 library comparisons, 37. The changes go both ways. Two
threaded searches, one small kernel and one JSON test turn against Blood; three LZ4 tests and one disk-usage test turn in its favour. All eight were within 14% of level when published.

## The LLM inference preprint

**The same words.** Our engines produce identical tokens in all three languages, as the preprint reports for its own. In a separate run of 97 tokens our f32 text has 353 characters
and opens with the sentences the preprint quotes; it reports 353 for 96 tokens. The 8-bit text has 338 characters against 339. We do not know whether the two count tokens in the same way.

**f32 speed.** Table 2 compares the cells that can be compared, against both of our C builds.

| Model, threads | Blood, published | Blood vs OpenMP C | Blood vs pool C | Rust, published | Rust vs pool C |
|---|---|---|---|---|---|
| 42M, 1 | +8.1% | -1.5% (-2.9 to +0.9) | -2.1% (-3.2 to -0.3) | -0.5% | +0.2% (-1.0 to +1.3) |
| 42M, 4 | -4.9% | -0.6% (-1.3 to +0.5) | -0.3% (-1.6 to +0.8) | -9.5% | +0.7% (-0.6 to +1.5) |
| 42M, 8 | -2.1% | +0.3% (-0.6 to +1.5) | -0.8% (-1.5 to 0.0) | -6.8% | -0.4% (-1.0 to +0.1) |
| In cache, 1 | -0.1% | -2.9% (-3.9 to -1.2) | -2.0% (-3.5 to +0.1) | -6.5% | +1.3% (-0.8 to +3.4) |

Table: f32 speed against C. The published columns are against C with OpenMP; the other columns are ours. Blood 0.0.19, 30 rounds, every buffer at the start of a page. The
last row compares the preprint's 15M model with our 15.9 MB model. The 42M model
fits neither processor's cache; the models in the last row fit theirs.

The 8.1% lead over C on the 42M model did not appear. On one thread Blood's median was 2.1% behind pool C and 1.5% behind OpenMP C (interval -2.9 to +0.9), which is what the preprint used. Comparing medians, no single-thread
series on that model, with any engine version or placement, has Blood ahead of a C program placed the same way by more than 0.5%. We cannot say why. The preprint reports five runs in which the standard deviation was
6.9% of the average for C and 3.9% for Blood. That is spread of about the same size as the lead, but without the single timings we cannot say how likely such a lead is by chance.
Our buffer placement effect on this model is smaller than 8.1% (2 to 4%, with intervals that include zero, Section 6), but that does not settle what placement does on the preprint's processor.

The preprint also has Blood ahead of safe Rust in all six f32 cells, by 5 to 19%. Here Rust was within 1.3% of pool C in every row of Table 2, and
2 to 3% ahead of Blood on one thread. Blood computes exponentials with its own code while C and Rust call the C library. In a separate run with common exponential and rotation routines, Blood's 2.0% deficit in the last row becomes 3.3%.
We have no good match for the preprint's 15M cells at 4 and 8 threads. The real 15M model does not fit our cache (Blood 1% behind pool C and 2% ahead of OpenMP C, Figure 1).
On our small model Blood runs for only about 20 ms there, so the time threads spend waiting for each other may matter; on it Blood was 12 and 18% behind pool C and 1 and 5% behind OpenMP C.

**8-bit speed.** The preprint has Blood 34 to 39% behind C. On the models that fit our cache, with the same core instructions
in both languages, Blood was 10 to 13% behind pool C at one and four threads. Against OpenMP C, the preprint's own set-up, it was 10 to 13%
behind at one thread and between 3% behind and 1% ahead at four. Eight threads were unstable on these models: on the 15M model Blood was 7% behind pool C and 6% ahead of OpenMP C. Safe Rust was
4 to 8% behind Blood in the same one- and four-thread cells; the preprint has it ahead in most.

The preprint gives two reasons for its gap: its C and Rust builds could use AVX-512, and its Blood loop "performs per-block
scalar horizontal reductions". We could not measure AVX-512. When we compile for the preprint's processor, clang 18.1.3 puts
no 512-bit instructions in our C kernel, but rustc does in our Rust one. We could test the second reason, by changing only how our Blood kernel adds up its products
(Figure 2).

![8-bit kernels against pool C. The band is the preprint's gap. The 42M model does not fit our cache.](figs/fig-q8.pdf)

Our normal kernel keeps eight running totals and joins them at the end; it is 10 to 13% behind. Handling one block at a time costs much more. When a block's eight
partial sums are added one by one, which is how we read the preprint's description, Blood is 25 to 27% behind without overflow checks and 46 to 50% behind with Blood's
ordinary checked `+`. A version that adds them in vectors is 33 to 36% behind. The preprint's 34 to 39% lies inside this range. This shows how sensitive the result is to one loop; it does not prove what happened in code we have not seen.

One caution: the one-block versions round differently, so on the two story models they generate different tokens from the other engines. On our small model all versions give the
same tokens, and the gaps there are within four points of those on the 15M model.

C was not at its best either. The usual AVX2 instruction pair for this job (`vpmaddubsw`, `vpmaddwd`) gives the same tokens and made C 7
to 11% faster on the models that fit the cache. Against that kernel our Blood is 17 to 21% behind.

**Memory, size and build time.** The preprint has Blood lowest in memory in all four cases, by 1.0 to 1.7 MB. We kept the highest peak of five runs. With one C library setting
that returns outgrown blocks to the system, our three engines are within 0.73 MiB of each other in every case; Blood is lowest in f32 and C in 8-bit. Without it Blood is
highest in f32 (72.8 MiB against 63.8 for C and 64.3 for Rust on the 15M model), probably because of the memory that growing vectors leave behind. Blood's program file is 19.4% smaller than Rust's as built (published: 19.5%). After
stripping extra information such as symbol names from both, it is 2% larger. A clean build took 2.54 s for Blood, 2.01 s for Rust and 0.59 s for C (published: 12.87, 2.83 and 1.18 s). Our Blood source has 841 lines and the
preprint's 1,838, so this is a weak comparison. With its shared cache warm, Blood took 0.75 s.

## The vendor's numbers

| Claim | Published | Here | Verdict |
|---|---|---|---|
| Regex search in a 50 MB log, vs ripgrep 14.1 * | 2.37x | 2.33x | Confirmed |
| Word search in source code, vs ripgrep 14.1 | 2.09x | 1.68x | Same direction, smaller |
| Count in a folder tree, vs ripgrep 14.1 | 1.49x | 1.47x | Confirmed |
| Filter a 15 MB JSON array, vs jq 1.7 * | 15.4x | 14.3x | Confirmed |
| All 54 command-line comparisons (geometric mean) | 2.65x | 2.49x | Confirmed |
| JSON stream, vs simdjson * | 1.42x | 1.11x | Same direction, smaller |
| The same, link-time optimized | 1.43x | 1.16x | Same direction, smaller |
| JSON, 11 rows, vs yyjson and simdjson | 1.16x | 1.12x | Confirmed |
| zlib level 6, vs libdeflate * | 1.38x | 1.17x | Same direction, smaller |
| zlib level 6, size of the output | 1.1% smaller | 1.1% smaller | Confirmed |
| 4K JPEG decode, vs libjpeg-turbo * | 1.23x | 1.20x | Confirmed |
| PNG decode, vs libpng (photo / screen) | 3.24 / 4.35x | 3.15 / 3.88x | Confirmed / same direction |
| WebP lossless decode, vs libwebp | 1.34x | 1.13x | Same direction, smaller |
| PNG encode, vs libpng | 12.7x | 7.9x | Same direction, smaller |
| WebP lossless encode, vs libwebp | 14.3x | 9.8x | Same direction, smaller |
| Regex library, vs Rust's regex (8 patterns) | 2.50x | 2.36x | Confirmed |
| LZ4, vs liblz4 (4 rows) | 0.96x | 1.02x | Differs, near level |
| Five small kernels, vs clang | 0.984x | 0.997x | Confirmed, near level |
| WebAssembly module, gzipped, vs Rust * | 1.36x smaller | 1.29x smaller | Confirmed |
| The same, built for size | 1.33x smaller | 1.16x smaller | Same direction, smaller |

Table: Anomaly's claims (Blood 0.0.17 or 0.0.18, theirs) against ours (Blood 0.0.22). An asterisk marks a home-page headline. Rows with several
tests are geometric means that we computed from the vendor's timings and from ours, with one rival per test. Our jq is 1.7.1.

Our tool runs are not copies of the vendor's: nine of the 54 run over a slightly different source tree, and some send their output to a pipe
instead of discarding it. Outputs matched the rival's in all 54 tool and all 42 library comparisons. The vendor's image program prints only sizes, so for
images that is a weak check; separately, Blood's decoded pixels were identical to the C libraries' on every test picture. We did not decode what the encoders wrote. The average leans towards search, which is 21 of the 54. Four points need more than a table row.

**Single rows move more than averages.** The five kernels agree on average, but one by one they do not. The published
17% loss on spectral-norm is a 2% loss here, and a published 9% win on binary-trees, which the vendor calls inconclusive, is a 9% loss. Two threaded searches that
Blood won in the published tables (1.11x and 1.06x) go to ripgrep here (0.78x and 0.72x), on a different source tree and with a different number of processors. One test can also carry an average: a 52x result on
counting words lifts the mean of three word-count tests to 3.96x, while the other two average 1.09x.

**The encoder rows compare different presets.** Blood's fast encoders are timed against the rivals' defaults, on
synthetic pictures. On three photographs and one screen, Blood was 1.2 to 1.6x as fast as libpng's fastest normal level and wrote smaller files. With one fixed filter libpng was faster on three of the four, with
larger files. Blood's lossless WebP encoder was about 3x as fast as libwebp's fastest preset, with files of about the same size on the photographs and a third of the size on the screen. libwebp's default took longer and made
the screen file half the size of Blood's. Blood still leads against comparable settings, by much less than the headline ratios.

**The ripgrep build matters a little.** Against ripgrep 16.0.0, using the fastest build we found for each search, the three searches give 2.31x, 1.35x and 1.41x.

**The WebAssembly result depends on the version.** Built for size, Blood 0.0.19's module is 24% smaller than Rust's, close to the published
25%. Blood 0.0.22's is only 14% smaller. We compared sizes and did not run the modules; the Blood ones were built with clang 19 on a second machine.

## Third-party claims

Table 4 lists the claims by independent authors.

| Claim | Published | Here | Verdict |
|---|---|---|---|
| B-tree by Astra, vs Rust original (numbers / text) | 1.98 / 2.43x | 2.59 / 2.41x | Same direction / confirmed |
| B-tree by Opus | 1.06 / 1.62x | 2.00 / 1.96x | Same direction, larger |
| B-tree by MiniMax | 0.55 / 0.45x | 0.93 / 0.50x | Same direction, smaller gap |
| B-tree by Kimi | 0.41 / 0.70x | 0.69 / 0.73x | Same direction / confirmed |
| B-tree by DeepSeek | 0.34 / 1.09x | 0.60 / 1.29x | Same direction |
| B-tree by Gemini (text only) | 0.46x | 0.47x | Confirmed |
| Hex viewer vs idiomatic Rust, 14 tests, four processors | 0.78x | 0.77x | Confirmed |
| Hex viewer file size, Blood / Rust (KiB) | 524.2 / 527.8 | 524.1 / 524.6 | Confirmed (0.0.19) |
| Pixel restore vs Rust (GNU build), first session | 1.01x | 0.80x | Differs (see 6.4) |
| Pixel restore vs Rust (GNU build), later sessions | 1.01x | 1.02 to 1.07x | Confirmed |
| raster2d vs C++ | 0.76x | 0.83x | Confirmed |
| mini-wasm vs C++ | 0.74x | 0.72x | Confirmed |
| mini-sql vs C++ | 0.84x | 0.96x | Same direction, smaller gap |
| mini-uv vs C++ | 1.09x | 1.28x | Same direction, larger |
| SAT solver vs C++ | 0.96x | 0.92x | Confirmed |
| zlib vs C++ (two inputs) | 1.01x | 0.98x | Differs, near level |
| Game simulation vs Rust with overflow checks | 1.01x | 0.97x | Differs, near level |
| Game simulation vs Rust as normally built | 1.15x | 0.93x | Differs |
| Re-check after an edit, vs a cold check (500 / 2,000 functions) | 4.2 / 2.5x | 6.1 to 6.5 / 3.4 to 3.5x | Same direction, larger |
| Check after a one-line edit, vs cargo: hex viewer | 5.9x | 3.9 to 4.2x | Same direction, smaller |
| The same, B-tree (Astra / Opus) | 4.7 / 5.0x | 1.8 to 2.1 / 1.03 to 1.11x | Same direction, smaller |
| Optimized rebuild after a one-line edit, vs cargo: hex viewer | 14x | 2.6 to 2.8x | Same direction, smaller |
| The same, B-tree | 2.7 to 3.0x | 1.9 to 2.2x | Same direction, smaller |
| Development rebuild, hex viewer | 0.84x | 0.22 to 0.28x | Same direction, larger loss |

Table: Claims by others. Speed ratios above 1 mean Blood is faster. The B-tree speeds use Blood 0.0.19, the hex viewer's file size 0.0.19 (0.0.22 writes 550.1 KiB), the build and check rows both versions, the rest 0.0.22.
The C++ rows use the source's own summary for each workload. The published pixel figure is against Rust built with musl; against that build ours are 0.82x at first and 1.05x later. In the game rows our intervals (0.93 to 1.07 and 0.89 to 1.01) include level.

**The B-tree wins seem to come from the tree, not from the language.** The article says so, and our runs agree. The two
fastest ports redesigned the data structure. Table 4 compares each port with the original Rust tree. Against a Rust version of the same new design, Blood runs at 0.98 and 0.57 of the speed for Astra's design (numbers, text), and at 0.95 and 0.92 for Opus's. The article's own test driver for
the Rust original was missing, so we rebuilt one around the same library. A sixth port, by Gemini, returned checksums that differ from the Rust original's in four of six tests with number keys, so we give no speed for those; its text results
match. The article has Astra's port about 15% ahead of its Rust twin on numbers, at the edge of what it counts as a tie; here the two are level. It also notes that the Kimi and DeepSeek ports skip the full text comparison, so their text figures may flatter them. Each port is one attempt by one model.

**Rebuild times depend on the edit.** We changed a line the program runs, to a new value each time, and
checked that the program file changed. For the hex viewer that gives Blood 2.6 to 2.8x in optimized builds. Editing a function that nothing calls gives 54 to 60x. The source of the 14x claim does not say which line was edited.

# Sixteen bytes

## The effect

On our synthetic model that fits the cache, on one thread, starting every buffer 16 bytes past a page boundary instead of at the boundary costs C 16.3%, Rust 15.7% and
Blood 15.2% (0.0.19) or 14.3% (0.0.22) of its speed (Figure 3). It slowed C, Rust and Blood 0.0.19 in all 60 rounds and Blood 0.0.22 in 59. Starting 32 bytes past the boundary made no clear difference (C +0.4%, Blood 0.0.22 +0.8%, the two we
tried). That fits the explanation that loads crossing a cache line are to blame, but we did not confirm it with hardware counters.

The effect is smaller on models that do not fit the cache: 4 to 9% on the 58 MB model, and 2 to 4% on the 159 MB model, with intervals that include zero. With 8-bit weights we measured between a 2.5% loss
and a 0.5% gain. The weights in that kernel are loaded 16 bytes at a time, and at this offset none of those loads crosses a cache line.

![Speed with every placed buffer at a page start and 16 bytes past it, single thread, f32.](figs/fig-placement.pdf)

A small test with only a matrix-vector product, over all 256 pairs of starting points for its two arrays, shows the same pattern in all three
languages. When both arrays start off a 32-byte boundary, the product takes 49 to 52% longer if the data is in the first-level cache, 34 to 38% longer from the second level, 15 to 22% longer from the third,
and 1 to 2% longer when it comes from memory, which is below what we trust. (Each process timed the fully aligned pair first. Leaving that first timing out raises
these figures by up to 1.6 points.)

## One program, two answers

C programmers can ask for aligned memory in one line. A growing vector in Rust or Blood starts wherever the system's allocator
puts it. On the cache-sized model, with nothing else controlled, Blood 0.0.19 was 11.8% faster than our C engine when C used `malloc` and 6.9%
slower than the same engine when C used `aligned_alloc`. A second series gave 11.3% and 8.1%. The way one program asks for memory decides which language wins.

This does not explain the preprint's 8.1%, which was measured on a model that does not fit the cache. It does mean that a comparison of
engines on a cache-sized model needs to say how its buffers were placed. We looked for this in the text of
both preprints and in the code and documents we had for the other sources in Table 1. Some ask for a particular alignment for particular objects. We found none that varies the starting offset in both languages
and reports what it does to the speed.

## What is left when placement is equal

With all buffers placed the same way, C and Rust are within 2% of each other in this set of runs on all three models, and every interval includes zero. Blood 0.0.19 trails C by 4.7% (3.3 to 6.2) on the cache-sized
model and by 3.5% on the 15M model. In a separate timing breakdown the matrix products take 56 to 57 ms in every language, 80 to 86% of the run. The largest difference is in the attention step, where
our first Blood engine kept a bounds check on every vector store. Two rewrites, both still safe code, cut that step from 10.1 to 8.2 ms (C: 7.4) and the extra time of the whole run from 5.5% to 2.1% (Blood 0.0.22).

## Two more cases where the set-up decides

**Threads.** When both programs may use all 16 virtual processors, Blood's hex viewer beats the idiomatic Rust version in 12 of 15 tests. With four it wins 7
of 15, and the winner matches the published one in 13 of the 14 tests whose settings were published. On the five largest inputs the Rust version takes 1.8 to 10 times as long with 16 processors as
with four. We do not know why. The choice of rival matters too: with all 16 available, the same author's low-level Rust version beats Blood in 14 of 15 tests.

**Two speeds.** In our first session of the pixel test, Blood was 20% behind Rust. In the later ones Blood 0.0.22 was 2 to 7% ahead. Both
programs run at one of two speeds, about 3.3 or 4.5 ms, and how often each lands on the slow one changes between sessions. On one picture Blood was slow in 23 of 30 rounds in the first session and 5 of 30 in the repeat; Rust in 5 and 6.
Changing the build, the way the input arrives and buffer placement did not bring the first result back. The narrow interval of the first session did not predict the next one. The source of this claim also warns that the order varied.

# Limitations

- **One computer.** Everything was timed on one Zen 3 desktop under WSL2, which adds noise of its own. Alternating the programs spreads that noise over all of them but does not remove it. We do not know what a load across two cache lines costs on
  Zen 4 or on Intel, and the size of the 16-byte effect may be quite different there.
- **Not the preprint's code.** Our engines are new. A difference from the preprint may come from our code, its code, the processor, the memory or the
  placement of its buffers. "Not reproduced" here means on different hardware with different code.
- **Not the vendor's compiler.** We found no public Blood 0.0.17, and we used clang 18 where the vendor used clang 23. Blood
  is changing fast, and these numbers will age quickly.
- **A selection of claims.** We tested what could be re-run or rebuilt in one night. Section 3 names the main claims we left out.
- **Stand-in inputs.** We made our own inputs of the same size for the hex viewer and the pixel test. The source-code search uses the source of Blood 0.0.19
  because that of 0.0.17 is not public.
- **Many comparisons.** We report well over a hundred ratios and did not correct intervals for that. Some intervals may miss by chance.

# What would make the next comparison easier to trust

Four habits would have settled most of the doubts we ran into, and none costs much: publish the code; say how buffers were allocated, or test
two placements; run each comparison in more than one session, since the spread inside one session can be much smaller than the spread between them; and say how
many threads were used and whether the result holds with fewer.

# Conclusion

Most of the vendor's claims that we tested hold up on an ordinary desktop, often with a smaller lead: 88 of 96 comparisons kept the same faster program. Third-party claims were
more mixed. We could not reproduce one preprint's f32 lead over C and safe Rust with our own engines, and its 8-bit deficit was about a third as large here, at one and four threads against C with a similar thread pool, and depended on how a single loop was written.
In one-thread f32 inference that fits the cache, 16 bytes of buffer placement moved every language by more than the languages differed. Gaps of a few percent between compiled languages should not be read as facts about the languages unless placement is
controlled and the result survives a second session and a second machine. This one still needs the second machine.

# Disclosure {.unnumbered}

**Author contributions and use of AI.** Shayn Hornik is the sole author. He started the study, set its aims and limits, provided the
computer, and is accountable for the content. AI systems did most of the hands-on work at his direction. They are not authors, because they cannot
answer for the work. Claude (Anthropic; Claude Opus 5.6 in Claude Code, with smaller Claude models as helpers) collected the claims, wrote the engines and test harnesses, ran the
experiments and drafted and revised the text. Astra (OpenAI; GPT-6.3 Astra in Codex) recomputed the numbers from the raw files with its own scripts, though it could also see a summary of Claude's, drew the
figures, searched the literature and reviewed the draft critically. Gemma 4 26B (Google, run on the author's computer) and Grok (xAI, Expert mode) each read a late draft
once, without access to the data; Claude checked their points against the data before changing the text.

**Conflicts of interest.** The author uses Blood in his own projects. He has no financial tie to Anomaly, to the author of the preprints or
to any project tested here. Two of the B-tree ports in Section 5.4 were written by versions of the same AI models that helped with this study.

**Contact with the authors of the claims.** We did not contact them before release. Corrections are welcome and will be added to the repository.

# Data and code {.unnumbered}

Our engines, the harnesses, the retained timings, the runs we set aside, the lab notebook and the scripts that rebuild the ratios, intervals and figures are at
<https://github.com/ShaynHornik/blood-performance-check> and archived at <https://doi.org/10.5281/zenodo.25633477> (code under the MIT licence; data and text under CC BY 4.0). A few results survive only as summaries: memory peaks, one compiler test, and module and file sizes.

# References {.unnumbered}

Advanced Micro Devices (2020). *Software Optimization Guide for AMD EPYC 7003 Processors*. Publication 56665, revision 3.00, Section 2.6.2. <https://docs.amd.com/v/u/en-US/56665>

Allain, C., Clément, B., Moine, A., & Scherer, G. (2024). Snapshottable Stores. *Proceedings of the ACM on Programming Languages*, 8 (ICFP), article 248. <https://doi.org/10.1145/3674637>

Anomaly (2026a). *Blood* (website and source repository). <https://blood-lang.org>, <https://github.com/anomalyco/blood>. Accessed 25 December 2026.

Anomaly (2026b). *blood-benchmarks* (repository, commit 0e90979). <https://github.com/anomalyco/blood-benchmarks>

Arce, L. (2026a). Evaluating Memory-Safe Systems Languages for CPU LLM Inference: A Controlled Comparison of C, Rust, and Blood. Preprint, 23 December 2026. <https://www.alphaxiv.org/abs/2612.cpu-llm-inference-c-rust-blood>

Arce, L. (2026b). Zero-Allocation Constrained LLM Decoding in Python, C++17, Rust, and Blood: Controlled Benchmarks and Causal Ablations. Preprint, 23 December 2026. <https://www.alphaxiv.org/abs/2612.zero-allocation-constrained-llm-decoding-blood>

bebuu-998 (2026). *rattle-vs-blood-vs-rust* (repository, commit a2a01b1). <https://github.com/bebuu-998/rattle-vs-blood-vs-rust>

Benson, L., Ebeling, R., & Rabl, T. (2023). Evaluating SIMD Compiler-Intrinsics for Database Systems. *ADMS 2023*, CEUR Workshop Proceedings 3462. <https://hpi.de/fileadmin/user_upload/fachgebiete/rabl/publications/2023/autovec_db_adms23.pdf>

Caparas, J. P. (2026). Testing Blood, the new language from OpenCode's makers. *Sulat AI & Tech News*, 23 December 2026. <https://news.sulat.com/2026/12/23/blood-compiler/>

Curtsinger, C., & Berger, E. D. (2013). STABILIZER: Statistically Sound Performance Evaluation. *ASPLOS 2013*, 219–228. <https://doi.org/10.1145/2451116.2451141>

Duplyakin, D., Ramesh, N., Imburgia, C., Al Sheikh, H. F., Jain, S., Tekta, P., Maricq, A., Wong, G., & Ricci, R. (2023). Avoiding the Ordering Trap in Systems Performance Measurement. *USENIX ATC 2023*. <https://www.usenix.org/system/files/atc23-duplyakin.pdf>

Eufrasio, L. (2026). *blood-lab* (repository, commit fdbb743). <https://github.com/lucaswilliameufrasio/blood-lab>

Folch, A. (2026). *blood-receipts* (repository, commit 42423bd). <https://github.com/Folch/blood-receipts>

Georges, A., Buytaert, D., & Eeckhout, L. (2007). Statistically Rigorous Java Performance Evaluation. *OOPSLA 2007*, 57–76. <https://doi.org/10.1145/1297027.1297033>

Harris, S., Cooksey, S., Vollmer, M., & Batty, M. (2023). Rust for Morello: Always-On Memory Safety, Even in Unsafe Code. *ECOOP 2023*, article 39. <https://doi.org/10.4230/LIPIcs.ECOOP.2023.39>

Kalibera, T., & Jones, R. (2013). Rigorous Benchmarking in Reasonable Time. *ISMM 2013*, 63–74. <https://doi.org/10.1145/2464157.2464160>

Karpathy, A. (2023). *llama2.c* (repository). <https://github.com/karpathy/llama2.c>

Li, B., Chen, S., & Peng, L. (2015). Precise Computer Comparisons via Statistical Resampling Methods. *IEEE ISPASS 2015*, 83–92. <https://doi.org/10.1109/ISPASS.2015.7095787>

Marr, S., Daloze, B., & Mössenböck, H. (2016). Cross-Language Compiler Benchmarking: Are We Fast Yet? *DLS 2016*, 120–131. <https://doi.org/10.1145/2989225.2989232>

Mytkowicz, T., Diwan, A., Hauswirth, M., & Sweeney, P. F. (2009). Producing Wrong Data Without Doing Anything Obviously Wrong! *ASPLOS 2009*, 265–276. <https://doi.org/10.1145/1508244.1508275>

Pereira, R., Couto, M., Ribeiro, F., Rua, R., Cunha, J., Fernandes, J. P., & Saraiva, J. (2017). Energy Efficiency across Programming Languages: How Do Energy, Time, and Memory Relate? *SLE 2017*, 256–267. <https://doi.org/10.1145/3136014.3136031>

Popescu, N., Xu, Z., Apostolakis, S., August, D. I., & Levy, A. (2021). Safer at Any Speed: Automatic Context-Aware Safety Enhancement for Rust. *Proceedings of the ACM on Programming Languages*, 5 (OOPSLA), article 103. <https://doi.org/10.1145/3485480>

sharifhsn (2026). *bhexyl* (repository, commit 9d6011d). <https://github.com/sharifhsn/bhexyl>

Shen, Z. (2024). Reproducibility Report for ACM SIGMOD 2023 Paper: "Efficient and Effective Algorithms for Generalized Densest Subgraph Discovery". *ACM SIGMOD Availability & Reproducibility Initiative*. <https://reproducibility.sigmod.org/rep_rep/2023/SIGMOD23ARIReport-19.pdf>

Shomvel (2026). *lang-speed-bench* (repository, commit 10a4969). <https://github.com/Shomvel/lang-speed-bench>

van Kempen, N., Kwon, H.-J., Nguyen, D. T., & Berger, E. D. (2025). It's Not Easy Being Green: On the Energy Efficiency of Programming Languages. *ASE 2025*, 1553–1565. <https://doi.org/10.1109/ASE63991.2025.00131>

Wang, Y., Yu, M., Hui, Y., Zhou, F., Huang, Y., Zhu, R., Ren, X., Li, T., & Lu, X. (2022). A Study of Database Performance Sensitivity to Experiment Settings. *Proceedings of the VLDB Endowment*, 15(7), 1439–1452. <https://doi.org/10.14778/3523210.3523221>

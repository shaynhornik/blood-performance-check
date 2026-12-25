# Adversarial review: LLM inference study (25 Dec 2026)

Reviewed: `llm` at 3f41dfa, first table of `RESULTS-BY-CLAIM.md` (unchanged between 10856b5 and
7958c2e), `suites/place/place.c`. Every median below was recomputed from the raw samples. The desktop
was not used.

Side tests ran on the VPS (Intel Broadwell, 4 shared cores, no AVX-512). They show direction and mechanism.
**They are not publishable speeds.** "vs C" means `c_pool_v3` unless it says OpenMP. "Paired" intervals
resample whole rounds, 95%.

**Short answer.** No engine is rigged, and the raw numbers are copied correctly with a few exceptions. What
needs fixing is what the rows compare, two explanations, and five statuses. Fix 1 to 5 before anyone quotes
the table.

## High: changes a number or a conclusion

### 1. The 8-bit row does not compare what the paper compared
**Claimed:** "Blood 5 to 10% behind at 1 thread, 1 to 13% at 4, 3 to 6% at 8", against the paper's 34 to 39%.

**a. Different C.** The paper's C uses OpenMP (Table 1, `-fopenmp`). This row uses our pthread C and does not
say so, although the f32 cache row above it does use OpenMP C. Blood 0.0.19:

| Cell | paper | vs OpenMP C | vs pool C (row's base) | vs pool C, no `pause` |
|---|---|---|---|---|
| 15M, 1 thread | -33.6% | -10.2% | -10.1% | -9.9% |
| 15M, 4 | -34.8% | -3.2% | -12.8% | -12.5% |
| 15M, 8 | -36.3% | **+6.1%** | -7.1% | -12.8% |
| 42M, 1 | -37.0% | -5.0% | -5.6% | -5.9% |
| 42M, 4 | -38.8% | **+1.3%** | -1.0% | -1.5% |
| 42M, 8 | -36.4% | **+2.7%** | -2.8% | -2.6% |

Against the paper's own kind of C, Blood runs from 10% behind to 6% ahead. NOTES.md says `c_nopause` is the
build to compare for hand-over, and on that base 15M at 8 threads is -13%, not "3 to 6%".

**b. The small gaps come from memory, not from the kernel.** The 42M 8-bit model is 44.8 MB. It fits the
paper's 96 MB cache and not our 32 MB. At 1 thread C moves 20.6 GB/s on it, the same as on the f32 models
(21.4 and 21.8), so it is at the memory limit. The "1%" and "3%" are both 42M cells.

**c. Cells left out.** `synthetic_l3.q8` is not mentioned: -12.2% (1 thread), -11.9% (4), **+22.4%** (8, paired
+2 to +35).

**d. 8 threads on 15M is not resolved.** C's runs spread from 5,153 to 9,935 tok/s (CV 16%). Paired interval
for 0.0.19: -10.1 to -0.2; for 0.0.22: -10.9 to +0.8.

**Fix:** "On models that fit the cache, as both of the paper's did, Blood is 10 to 13% behind C at 1 and 4
threads with the same thread pool (3 to 10% behind OpenMP C on 15M). At 8 threads our runs are too noisy to
say. The 42M model does not fit our cache, so its 1 to 6% is not comparable." **"Differs" stands.**

### 2. The cause given for the 8-bit gap misquotes the paper
**Claimed:** "The paper's Blood kernel summed each block one number at a time; ours sums eight blocks together,
in safe code, and most of the gap is gone."

**The paper's words:**
- "Second, Blood's Q8_0 loop performs per-block scalar horizontal reductions rather than Clang's tighter
  reduction sequences."
- "hardware intrinsics std.simd.i16x16.widen_i8 plus madd in Blood", and "vpmovsxbw + vpmaddwd in Q8_0".
- "First, clang -march=native and rustc -C target-cpu=native emit native Zen 4 instructions (including
  AVX-512), whereas Blood 0.0.19 compiles by default for x86-64-v3 (AVX2)."

So the 32 products were made and paired in vectors. Only the last step, adding a block's eight partial sums,
was scalar. "Each block one number at a time" says more than that. "Most of the gap is gone" implies a test
that was never run.

**I ran that test.** Blood 0.0.19, small 8-bit model (288 wide, 1 layer), 1 thread, 60 rounds:

| Engine | tok/s | vs usual C order |
|---|---|---|
| C, usual order (`c_lanes_v3`) | 9,801 | |
| C, shared order (ours) | 11,219 | +14% |
| Blood, eight blocks together (ours) | 9,228 | -6% |
| Blood, one block at a time, `wrapping_add` | 7,834 | -20% |
| Blood, one block at a time, plain `+` | 4,740 | -52% |

With plain `+`, Blood's overflow check stops the compiler joining the additions: `vpextrd`, `add`, `jo`, eight
times a block. With `wrapping_add` it becomes the same shuffles C uses. The paper's 34 to 39% lies between.
**The proposed cause survives, and now has a mechanism.** It is still our guess about code we have not seen.

**Is AVX-512 as good an explanation? For C, no.** clang 18.1.3 with `-march=znver4` on our `run.c` (both
orders) puts no 512-bit register and no `vpdp*` instruction in the 8-bit dot product. llvm-mca's Zen 4 model
gives the same cycles for v3 and znver4 code (6.2 a block). rustc does use 512-bit `vpmaddwd` there, and the
paper's Rust still trails C by 19 to 35%. This holds for C written with the instructions the paper names.
Other C could differ.

**maddubs?** Ruled out by the paper's text, which names `vpmovsxbw + vpmaddwd`. **Block layout?** Not stated.
**Their C is also slower than ours:** ours does 1,669 tok/s on 15M at 1 thread against their 1,181, on an older
CPU and over twice as many steps. Both languages' kernels differ from theirs, not only Blood's.

**Fix:** "The paper puts it down to AVX-512 and to adding up each block's partial sums in scalar code. Our Blood
adds eight blocks together in vectors. In a side test on another CPU, going back to one block at a time cost
Blood 15%, or 49% with overflow-checked additions. The paper's C instructions compile to no AVX-512 with its
own compiler, so that is the weaker explanation." Run the two variants on the desktop before publishing.

### 3. C's 8-bit kernel is not C's best, and the queued `lanes` test will not show it
**Claimed:** "C's fair second look is queued (`lanes`)".

**Found:** `lanes` asks the wrong question. The shared order does not hold C back. It is faster than the usual
order here (+14% above; +13 to +29% in the bare kernel; 6.2 against 6.8 cycles a block in the Zen 3 model).
What holds C back is the instruction choice. The standard AVX2 kernel (`vpsignb` twice, `vpmaddubsw`,
`vpmaddwd`) is exact here, because no pair exceeds 2 x 127 x 127 = 32,258. It gives **bit-identical state**.
Changing only `block()` made C 25% faster on the small model (13,985 against 11,219). Against that C, our Blood
is 34% behind. I found no `maddubs` call in Blood 0.0.22's source.

This is not a flaw in the replication, since the paper's C used the slower pair. It is a flaw in any sentence
that reads "Blood is 1 to 13% behind C in 8-bit".

**Fix:** say "with the same instructions in both". Add a `c_maddubs` build to the `lanes` stage and report it.

### 4. "With a likely cause" is not supported for the 8.1% result
**Claimed:** README, short version: the fair word for the 8.1% is "not reproduced on different hardware, with a
likely cause". The cause offered is where buffers start.

**Found:** the 8.1% is on the memory-bound model, and there our own data show no placement effect. 42M, C 16
bytes off against aligned: -3.0% (paired -5.3 to +3.0). The micro-test says "Nothing when data comes from
memory". README section 3 says the same.

There is a simpler point nobody has written down. From the paper's own spread (CV 6.9% and 3.9%, 5 runs), a
rough 95% band on +8.1% is **-1 to +17%**. Its own runs do not separate it from zero.

**Fix:** "Not reproduced on different hardware. The paper's own run-to-run spread is wide enough to cover it.
Buffer placement explains gaps on models that fit the cache, not this one." Keep "likely cause" for the cache
cells.

### 5. The memory row is contradicted by our own earlier runs, and its reason is wrong
**Claimed:** "f32: Blood highest (72.9 MB against 63.8 and 64.3 ...)", **differs**, "depends on how each program
loads the file".

**Found:** in `results/run2/*.aligned.json` (first engines, `MALLOC_MMAP_THRESHOLD_=1024`), Blood 0.0.19 is lowest
in both f32 cases, as in the paper (C and Rust swap places):

| | C | Rust | Blood 0.0.19 | paper (C, Rust, Blood) |
|---|---|---|---|---|
| 15M | 62.1 | 62.6 | **61.4** | 63.4, 62.9, 61.8 |
| 42M | 163.5 | 163.9 | **162.8** | 165.0, 164.3, 163.3 |

In plain runs of the same binaries it is 70.6 and 178.8. The extra 9 to 16 MB is not file loading. `floats()`
grows its vector by doubling, and it looks as if glibc keeps the outgrown blocks. On the VPS, with the new engine and no code
change, `MALLOC_MMAP_THRESHOLD_=131072` takes Blood 0.0.19 from 69.5 to 60.1 MB (C 60.4, Rust 60.9).

**Fix:** status "**depends on one C library setting**: lowest with it, as the paper says, highest without. The
three are within 2% once it is set." Reason: "how the vectors grow", not "loads the file".

## Medium: a status or a sentence

### 6. One paper cell has two opposite statuses
The paper's 15M, 1 thread, -0.1% is "differs, causes found" in row 3 and "confirmed" in row 5. Its 15M model
fits its cache, so our match is `synthetic_l3`. Our `stories15M` is memory-bound (21.8 GB/s).
- **"Between +11% and -11% depending only on where C's buffers start" mixes versions.** +11.3% is 0.0.19 and
  -10.9% is 0.0.22. For 0.0.19 it is +11% to -8%; for 0.0.22, +8% to -11%.
- **"-4.7%, or -2.1% after two rewrites" also mixes versions and runs.** -4.7% is 0.0.19 in the main run. -2.1%
  is 0.0.22 in the phase-timer build. 0.0.19 with both rewrites is -2.7%.
- **The newer engine was left out.** Same cell, `threads/main.synthetic_l3.t1`: Blood 0.0.19 **-2.0%** (paired
  -3.5 to +0.1).
- The paper's -0.1% carries roughly +/-6.5% from its own spread.

**Fix:** one row, "**consistent with the paper** once placement is equal (-2% to -5%), and placement alone can
move it from +11% to -8%". In row 5, say the model does not fit our cache and drop "confirmed".

### 7. "Confirmed for Blood" rests on cells the notebook says not to use
**Claimed:** 4 and 8 threads, model in cache: Blood 8% and 5% behind OpenMP C, "confirmed".
**Found:** those are 0.0.22. The paper used 0.0.19, which gives **-0.7%** (paired -4.8 to +2.2) at 4 threads
against the paper's -11.5%, and -5.2% at 8. The notebook says of these cells: "Do not build a claim on them."
Removing `pause` moves C by +15.5% at 8 threads.
**Fix:** "**could not test**: our cache-sized runs last 15 to 20 ms and measure thread hand-over", for Blood and
for Rust.

### 8. "Rust is ahead by 3%, 21% and 11%" has the wrong base
21% and 11% are how far Blood 0.0.22 is **behind Rust**. Rust is **ahead** by 27.0% and 12.9% of 0.0.22, and by
17.8% and 12.8% of 0.0.19. The same row uses the story models against the paper's 15M cells, but ours are at
the memory limit, where any two engines tie. Only the paper's 42M cells can be tested this way.
**Fix:** "Rust ahead by 3%, 18% and 13% (0.0.19; the last two from noisy cells)". "Differs" is fair for the 42M
cells and for the cache model at 1 thread.

### 9. Headline numbers use 0.0.22; the paper tested 0.0.19
0.0.19 values: 15M 1 thread -1.3% (paired -3.0 to -0.3), not -1.0%. 42M 4 and 8 threads -0.3% and -0.8%, not
+0.5% and -0.4%. 42M 1 thread -2.1% (-3.2 to -0.2), where the brief says "level (-1.6%)". None flips a result,
but each one moves in Blood's favour.
**Fix:** quote 0.0.19 against this paper, with 0.0.22 second.

### 10. "Confirmed in substance" is generous for 42M at 4 and 8 threads
Ours at 4 threads (0.0.19: -1.6 to +0.8) excludes the paper's -4.9%. The row leaves out Rust, which the paper
has 9.5% and 6.8% behind and we have level (+0.7%, -0.4%).
**Fix:** "level here; the small Blood gap and the larger Rust gap did not appear". Status "differs, small" or
"consistent within the paper's spread" for Blood, "differs" for Rust. Use the same test as for the +8.1%.

### 11. "Differs for the other hot loop" answers a claim the paper did not make
The paper claims no bounds checks only for "the inner SIMD dot-product loops". The attention store check was in
**our** first engine. The newer one does not have it: 6 instructions a turn in both versions, the same as C. What is
missing is the 8-bit half of the claim. **Our 8-bit Blood loop does check bounds**, one pair every eight blocks
(`add/jb`, `cmp/ja`), where the paper reports none.
**Fix:** f32 dot product "confirmed"; 8-bit "ours keeps one check per eight blocks". Move the attention loop to
our own findings.

### 12. "Pinned core" is a pinned virtual CPU
`taskset` in WSL2 pins to a virtual CPU. Hyper-V decides which core, and which half of the 5950X with its own
32 MB cache, runs it. The 8-thread data look like that kind of outside effect: `stories15M.t8` moves from about
727 to 800 and back to 730 tok/s in blocks of rounds, all engines together, and `synthetic_l3.q8.t8` has two
clusters. I cannot prove the cause from here.
**Fix:** write "pinned to a virtual CPU under WSL2; the physical core is not controlled" in README and NOTES,
next to "one hardware thread per core".

### 13. "14 to 17% in every language, more than the gaps between the languages" is too wide
`our summary` and `our outline` drop the condition. It holds for f32, 1 thread, a model that fits the
cache, on this CPU. On 15M it is 6.6% for C, on 42M nothing. It was not measured in 8-bit, where the language
gaps are 10 to 18%.
**Fix:** add "on a model that fits the cache (f32, one thread, Zen 3)".

### 14. FINDINGS does not say C and Rust were built for x86-64-v3
The paper used `native`. README's table also says `native`, which is true of the first engines only. The
threaded and 8-bit runs use v3 (NOTES.md says so; FINDINGS does not).
**Fix:** one line above the table. Report the `native` rows when `lanes` finishes.

## Low

- **15. The shared-`exp` control was not run on the cache-sized model.** The notebook's "changes nothing on the
  story models" is true, but those are memory-bound. In a side test on a small f32 model it helped C by 4%, Rust
  and Blood by 2 to 3% (best of 70, noisy), so the f32 gap may be understated by about 2 points. Run `shared` on
  `synthetic_l3` at 1 thread.
- **16. "A tie (-0.8 to -4.1%)"** (42M, 1 thread). -4.1% has a paired interval of -5.4 to -2.9, which is not a tie.
  It also comes from run2, whose small buffers were not placed. Use `placed/` and `threads/`: -1.6% (-4.3 to
  +3.0) and -2.1% (-3.2 to -0.2). "0 to 4% behind, never ahead" is the accurate phrase.
- **17. Two interval methods.** `bench.py` and its JSON resample engines separately; README section 3 and
  FINDINGS resample whole rounds; README section 4 is unpaired again. Paired, both rewrites leave +0.1 to +3.5%,
  so "inside the noise" depends on the method. No script in that repo makes the paired numbers. Pick one, commit it.
- **18. README: matrix products are "about 90% of the run".** `phases.json` gives 85.5% for C.
- **19. Binary size.** Only 0.0.19 is quoted. 0.0.22 is 12.9% smaller than Rust as built, 10.2% larger stripped.
- **20. Build time, "cause not known".** One candidate is in the paper: its Blood source is 1,838 lines, ours
  841 (Rust 1,583 against 609). The programs are not the same size.
- **21. Tokens row undersells.** Tokens also matched at 4 and 8 threads and in 8-bit. The 8-bit story text (339
  characters in the paper) was not checked and is easy to check.
- **22. Notebook: "8.1% ... at most 0.14% of draws".** Drawing the same five rounds for both, I get 0 to 0.2% for
  0.0.19 but 3.3% for 0.0.22 in `placed/stories42M`. Say which version and which draw.
- **23. OpenMP C alone is bound to its CPUs** (`OMP_PROC_BIND`). The pool engines can move inside the set.

## Question 5: the placing allocator
**It does what the study needs.** With its log on, f32 and 8-bit, 2 threads, offsets 0 and 16: every model,
cache and working vector in C, Rust and both Blood versions lands on the asked offset. Nothing is allocated
inside the timed loop (96 more steps add 3 blocks in C and Rust, 20 in Blood, all from longer buffers).

**README's "every block of 256 bytes or more" is not literally true.** `aligned_alloc` and `posix_memalign` pass
through. In Rust and Blood that covers the "done" words, and in 0.0.19 four thread blocks (72 KB and 1 MB). C is
placed only because the harness gives it a START; without one its buffers bypass the allocator. Fix: "every
buffer the model uses".

**Side effect.** Its `realloc` copies into a new mapping, so Blood's growing vectors take 3.5 times the page
faults (57,648 against 15,941 on 15M; 15,904 against 4,712 on `synthetic_l3`), before the clock. The notebook
blames "one more copy" in loading. That is wrong: under plain malloc the counts on `synthetic_l3` are equal
(4,692 against 4,690). Memory figures taken under it mean nothing, and
the study rightly does not use them.

**Not covered:** threaded and 8-bit runs start every buffer at offset 0 with no stagger. Stagger was tested only
in f32, 1 thread.

## Cells recomputed
All 18 `main` cells, 4 `shared`, 4 `off16`, 4 `memory`, the 3 `mix` files, `phases`, `build` and run2. Medians
match the JSON everywhere. Against FINDINGS (0.0.22 unless noted):

| Cell | FINDINGS | Recomputed (paired) | |
|---|---|---|---|
| synthetic f32 t1, placed, 0.0.19 | -4.7% | -4.7% (-6.2 to -3.3) | ok |
| synthetic f32, C start only | +11 / -11% | 0.0.19 +11.3 / -8.1; 0.0.22 +8.0 / -10.9 | versions mixed |
| 42M f32 t1, run2 | -0.8 to -4.1% | -0.4 to -4.1% (0.0.19) | not a tie at -4.1 |
| 15M f32 t1, Blood | -1.0% (-2.4 to +0.2) | -1.0% (-2.4 to +0.2) | ok |
| 15M f32 t1, Rust | +1.6% (+0.1 to +2.8) | +1.6% (0.0 to +2.8) | ok |
| 42M f32 t4, t8 | +0.5, -0.4% | +0.5, -0.4%; 0.0.19 -0.3, -0.8 | ok |
| synthetic f32 t4 vs OpenMP | -8% | -7.9%; 0.0.19 -0.7% | version |
| synthetic f32 t8 vs OpenMP | -5% | -5.3%; 0.0.19 -5.2% | ok |
| synthetic f32 t4, t8, Rust ahead of Blood | 21, 11% | 27.0, 12.9% | wrong base |
| 15M 8-bit t1 | -10% | -10.0% (-10.6 to -8.6) | ok |
| 15M 8-bit t4 | -13% | -12.8% (-13.1 to -12.1) | ok; -3.1% vs OpenMP |
| 15M 8-bit t8 | -6% | -6.0% (-10.9 to +0.8) | not resolved |
| 42M 8-bit t1, t4, t8 | -5, -1, -3% | -5.4, -1.4, -3.2% | ok; memory-bound |
| 15M 8-bit t8, Blood over Rust | +18% | +18.3% | ok |
| f32 memory | 72.9, 181.5 MB | same | ok; see 5 |
| build, binary | 0.59, 2.01, 2.54 s; 19.4% | same | ok |

No wrong signs. The slips run both ways: item 9 flatters Blood; items 1, 5, 7, 8 and 11 are hard on it. That
looks like mixed versions and baselines, not cherry-picking.

## Attacked, could not break
- **The Rust engine.** Read line by line. Same steps, split, barrier, quantize count and key/value layout; every
  buffer touched before the clock; indexing and edge cases right. State is bit-identical to C at 1, 2 and 3
  threads, f32 and 8-bit, start 3. Its slower 8-bit dot is the lack of safe intrinsics, as stated.
- **Blood gets nothing in the 8-bit loop that C lacks.** Same loads, `vpmaddwd`, six `vphaddd` and one FMA per
  eight blocks. Blood carries eight extra `vpmaxsd` and the bounds pair, so it is slightly worse off.
- **C is not held back by the shared order of additions.** The reverse, on two kinds of evidence (item 3).
- **C quantizing once on main** while the others do it in every thread: same critical path, identical at 1 thread.
- **Timed region:** starts and ends at the same points; no allocation inside.
- **f32 dot product:** 13 instructions a turn, four FMAs, no checks, in both Blood versions.
- **Blood's 8.1% lead over C on 42M does not appear here:** in no 1-thread 42M run, any engine, placement or
  version, does Blood lead C placed the same way by more than 0.4%.
- **8-bit "differs":** even the least favourable C we have (no `pause`, same instructions) leaves Blood 13%
  behind, not 34 to 39%.
- **Rust and C level in f32** at 1 thread with equal placement, in every current run.
- **Placement effect of 14 to 17%** on the cache-sized f32 model, in all three languages.

## How the side tests were made
Blood variants: copy `unified/blood`, make the eight-block loop never run (`while b + 8 <= 0`), and for the
checked one sum `to_array(v)` with plain `+`. C variant: `block(w, x)` becomes
`madd(maddubs(sign(x, x), sign(w, x)), 1)`. Model: `make_model.py 288 288 1 6 256 256 1`, then `quantize.py`.
256 steps, 1 thread, placing allocator at 0, rotating order. llvm-mca is Ubuntu's 18.1.3. Files are in
a temporary folder and will not outlive the session.

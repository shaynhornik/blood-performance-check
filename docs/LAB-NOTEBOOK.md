# Lab notebook

Kept during the runs by the AI assistant that ran them (Claude Opus 5.6). "I" is the assistant. "The desktop" is the measuring machine; "the VPS" is a small server used for editing and for builds, never for published timings.

Newest at the bottom. Every hiccup: what happened, the cause, the fix, the effect on results.

## 24 Dec 2026, evening (first session)

- **Starting point.** Two preprints by Lionel Arce on alphaXiv, dated 23 Dec, compare Blood with
  C, C++ and Rust. Neither links code (checked the PDFs, both alphaXiv pages, his GitHub
  `lzvxck`, Hugging Face `Lzvick`, portfolio and ORCID record). So an exact re-run is not
  possible. Chose to rebuild the inference paper from its description; the constrained-decoding
  paper is too large to redo that way.
- **Three engines written** (`llm/`): C, safe Rust, Blood. Same order of
  floating-point operations, checked by identical token ids on every run. They reproduce the
  story text the paper quotes for stories15M.
- **Hiccup: C fused multiply-adds.** clang contracts `a*b+c` in scalar code by default, which
  Rust and Blood never do. Fix: `#pragma STDC FP_CONTRACT OFF`; only the explicit FMA calls
  fuse. No effect on speed (the kernels use intrinsics).
- **Hiccup: Blood file handle.** `Fs.open` returns a linear value; every `?` after it was
  refused until `defer std.sys.Fs.close_quiet(move fd)` was added.
- **Hiccup: this CPU's cache is smaller than the paper's.** The paper's 15M model fits its 96 MB
  cache; here (32 MB) it does not. Made `synthetic_l3` (seeded, 15.9 MB, stories15M's layer
  shape with 3 layers and a 4096-token vocabulary) as the cache-resident case.
- **Finding: placement.** A C build with buffers 8, 16 or 48 bytes off a 64-byte boundary ran
  16 to 18% slower than at 0 or 32. Then gave all three engines a `START` argument and swept 0
  to 15 floats with `MALLOC_MMAP_THRESHOLD_=1024` (every buffer its own mapping, all starting
  16 bytes past a boundary): fast only at starts 4 and 12 in every engine.
- **Hiccup: Blood has no aligned allocation.** A `Vec<f32>` from a comprehension grows by
  `realloc` doubling and lands wherever glibc puts it; a vector of 8-lane elements is no
  different. So "aligned Blood" can only be had through the `START` argument under the
  one-mapping-per-buffer layout.
- **Four-reviewer check** (sonnet helpers; notes not released). Real problems
  found and fixed before the final runs: Rust's key/value cache was `calloc`'d and first touched
  inside the timed loop (now written once at allocation); Rust's attention kernels compiled to
  scalar code for 48-element vectors (now fixed-array steps); slices rebuilt inside the hot
  attention loop in Rust and Blood (hoisted, and the same in C). Effect: Rust's attention time
  fell from 3.9 ms to about 2.2 ms per run and Rust now matches C when aligned. Run 1 (before
  the fixes) is kept in `results/run1`; quote run 2 and later.
- **Reviewers' wording limit, accepted:** "not reproduced on different hardware, with a likely
  cause". Our C's `aligned_alloc(64)` is our choice, so the default-build gap says nothing
  about the paper's C.
- **Test: overflow checks.** `@overflow(wrap)` on the Blood kernels changed nothing (30 rounds).
  So Blood's 6 to 11% gap to aligned C is something else. Open.
- **Noise.** Run-to-run spread on the desktop was 2 to 7%, with occasional slow outliers. The
  same condition moved by up to 9% between two 30-round runs an hour apart (C aligned: 4278
  then 3879 tok/s). Treat gaps under 3% as nothing and repeat anything that matters.
- **Installed on the desktop for this:** rustc and cargo 1.100.1 (rustup, minimal, about 0.6 GB
  in `~/.rustup` and `~/.cargo`), Blood 0.0.19. Models in `llm/models`
  (stories15M, stories42M, tokenizer from Karpathy's public files; two seeded synthetic ones).

## 24 Dec 2026, night (second session)

- **Set-up check (queue 1).** `build.sh` ran clean on the desktop (load 0.11). All four engines
  print the same 128 tokens on stories15M.
- **New: the alignment micro-test** (`suites/alignment`): the same dot product in C, safe Rust
  and Blood 0.0.19 and 0.0.22, every pairing of 16 starting places for the two arrays. All four
  binaries return bit-identical sums.
- **Hiccup, and a correction to the first study: small buffers were never all aligned.**
  `MALLOC_MMAP_THRESHOLD_=1024` does not give every buffer its own mapping. glibc serves a block
  from the free top of the heap first and maps only what does not fit there. Seen with a logging
  allocator on the first study's own binaries at start 4: the large weight arrays sat 16 bytes past
  a page as intended, but the working vectors (x, xb, q, hb and so on, 1 to 3 KB) sat at 0, 16, 32
  or 48 bytes past a line, a different mix in C, Rust and each Blood version. Effect: README
  sections 1 and 3 say "every buffer"; that holds for the weights only. The 13 to 21% effect is
  still a real effect of moving the weights, but "Blood trails aligned C by 6 to 11%" compared
  engines whose small vectors were placed differently. Being re-measured.
- **Fix: a placing allocator** (`suites/place/place.c`, `LD_PRELOAD`). It puts every block of
  256 bytes or more at a chosen distance past a page, for any engine, without changing the
  binary. It can also stagger blocks so they do not share a page offset.
- **Harness:** `bench.py` now takes `--env NAME=VALUE` for the engines and records minor page faults.
- **Hiccup: the placing allocator was deleted by my own sync** (`rsync --delete`) before the first
  micro-test run. A missing `LD_PRELOAD` file is only a warning, so a run without it would have
  looked normal. The runner's address check stopped it; nothing was recorded. The six placement
  runs of the inference engines (22:17 to 22:20) were before the sync and are good: their fault
  counts match throughout. Fix: the file now lives in `bin/`, which the sync leaves alone, and both
  harnesses refuse to run without it.
- **Interleaved placement run** (18 engine and placement pairs in one 60-round run,
  `results/placed/synthetic_l3.s256.mix.json` in `llm/`). On a 32-byte boundary
  against 16 bytes past it: C -16.3%, Rust -15.7%, Blood 0.0.19 -15.2%, 0.0.22 -14.3%. Staggering
  the blocks by 64 bytes each changed nothing in any engine, so shared page offsets are ruled out.
  Page faults per run are the same in every engine under plain malloc (4690 to 4721), so they are
  ruled out too. Placed identically, Rust = C (+0.1%) and Blood is 4.7 to 4.8% behind (interval
  -6.7 to -3.2). The first study's "6 to 11%" was partly placement of the small vectors.
- **Where the last 5% may come from.** The hot loops are the same. Around them, for every row Blood
  computes both ends of the row's slice with overflow-checked multiplications and then checks the
  slice: about 20 extra instructions per row of nine loop turns. Variant written that carries the
  offset forward by addition (`variants/blood_offsets`), still safe code.
- **Hiccup: my first matrix-vector micro-test was unfair.** With a constant row length and nothing
  stored, clang and rustc copied the small vector into aligned stack slots once, so its starting
  place cost them nothing while Blood paid 24 to 37%. That looked like a language difference and was
  an artefact of the test. Fix: run-time row length and a stored result per row, as in the real
  program. The first grid is kept as `results/grid1-constant-rows.json`; quote `grid.json`.
- **Micro-test result** (12 processes, all 256 pairings of starts): off a 32-byte boundary, weights
  alone cost 23 to 27% in L1, 19 to 21% in L2, 6 to 8% in L3; the small vector alone 23 to 24%,
  10 to 13%, 1 to 3%; both together 49 to 52%, 34 to 38%, 15 to 18%. Nothing when data comes from
  memory. Same in C, Rust and Blood. When two long arrays both stream from L2 or beyond, the
  starting place hardly matters (0 to 10%).
- **Two sonnet helpers** prepared the vendor suites (`suites/vendor`) and third-party
  repositories (`suites/thirdparty`) by reading only. The vendor repo's own three checks (tables
  and charts follow from the raw receipts) pass on our clone, commit 0e90979.
- **Two wrong guesses, then the answer to "why does Blood trail C?"** Guess 1 (row offsets worked out
  with checked multiplications) changed nothing in total time. The phase timers then showed that
  matrix products take the same time in all three languages (56 to 57 ms) and that the whole gap is
  in attention: 7.37 ms in C, 7.45 in Rust, 10.05 in both Blood versions (+36%, interval +32 to
  +39; 60 interleaved rounds, `results/placed/phases.json`). The machine code shows why: in the
  loop `y[at + i] += a * x[i]` Blood keeps a bounds check on the store every 8 floats, 14
  instructions against C's 6. Writing it through an exact-length writable slice
  (`xb.items.slice_mut(a, b)`, still safe) removes the check: attention +19%. Carrying the offsets
  forward by addition as well: +12%. Whole run: +5.5% down to +2.1% (interval -1 to +4), so with
  both changes Blood 0.0.22 and C cannot be told apart on this model. Vectors there are 48 floats
  long; the long dot products pay nothing for safety.
- **Noise note.** The 60-round run at 22:44 had a spread of 5 to 7% (a helper's download and my own
  builds had just ended). Its totals cannot settle gaps of a few percent. The phase timings can,
  because the attention step is timed by itself.
- **Compilers unpacked on the VPS** for helpers: `toolchains/` in this repo's folder (not in git)
  holds copies of Blood 0.0.19 and 0.0.22, Rust 1.100.1 and Ubuntu's clang 18.1.3 with OpenMP
  (`apt-get download` and `dpkg-deb -x`, no root). 1.4 GB. Nothing there is used for timing.
- **An Opus helper** is writing the threaded and 8-bit engines on the VPS
  (`llm/unified`).
- **All prepared suites build on the desktop**, Blood 0.0.19 and 0.0.22, except the pieces listed in
  `suites/thirdparty/PLAN.md`. The vendor's published output hashes match for the kernels.
  Disk: 4.6 GB (vendor) and 4.0 GB (third party).
- **WebAssembly sizes (deterministic).** The Blood half would not build on the desktop (cause not
  found; the script kept no error text), so it was built on the VPS with clang 19.1.1 from the
  v0.0.19 and v0.0.22 source tags. Gzip -9 bytes, Blood 0.0.19 / 0.0.22 / Rust 1.100.1: for speed
  73,192 / 73,800 / 95,420; for size 56,964 / 64,493 / 74,659. Published (0.0.18, clang 23): 70,195
  against 95,585, and 56,040 against 74,777. The 0.0.22 for-size module is the same with
  `--lto thin` and `--lto full`. Modules kept in `suites/results/wasm`. Not checked: that the
  modules pass the vendor's own output test.
- **Long timing run started 11:00 PM** (`suites/night.sh`, log `night1.log` on the desktop):
  the two story models with controlled placement, then the vendor's kernels, LZ4, zlib, JSON,
  images and regex. 30 rounds each, core 4.
- **Story models with placement controlled (done 11:09 PM).** 15M, 30 rounds, against aligned C at
  363.6 tok/s: Rust +1.5% (-4.0 to +4.9), Blood 0.0.19 -3.5% (-7.5 to +0.1), 0.0.22 -3.9% (-8.5 to
  +0.3), 0.0.22 with both safe rewrites -2.0% (-6.5 to +1.9); C 16 bytes off -6.6% (-11.1 to -3.0).
  42M, 20 rounds: nothing can be told apart, every interval includes zero. Blood takes 3.5 times as
  many page faults as C and Rust there (144,920 against 41,972): it loads the file through one more
  copy. That is before the timer starts.
- **What a 5-run study would have seen.** Drawing 5 rounds at random from our longer runs 20,000
  times, a Blood lead of 8.1% or more over C comes up in at most 0.14% of draws on the 42M model.
  So on this machine chance alone does not explain the paper's number. Its own machine may be noisier.
- **Near miss.** `sync.sh --delete` would have removed the live `night1.log` on the desktop. Logs are
  now excluded, and nothing is synced while a run is going.
- **Harness for third-party cases.** `timecases.py` now reads their format (programs that time
  themselves, output sent to /dev/null, no pinning with CPU `all`). Tested on dummy programs only.
  `compilecases.py` runs the compile-time cases. `night2.sh` runs them all, after `night1` ends.
- **Threaded and 8-bit engines written** by the Opus helper (`llm/unified`, notes in its
  NOTES.md), read through by me for C and Blood, not yet for Rust. All engines give the same tokens at
  1, 3 and 4 threads in f32 and Q8_0, also under the placing allocator. 8 threads: untested until the
  desktop run. No timings taken on the VPS count.
- **Something this showed about the first study.** Blood's own `exp` is compiled inline and eight
  lanes wide in softmax. C and Rust call glibc's `expf` once per value. So the attention step already
  flattered Blood, and the 36% attention gap is a low estimate. The threaded engines can be run with
  one shared `exp` in all three to remove this.
- **Placing allocator was not safe with threads** (its block table had no lock, and Blood's workers
  allocate for themselves). Found before any threaded run. Now locked and tested. The single-thread
  runs so far are not affected. Must be rebuilt on the desktop after the next sync.
- **"Clean build" has two meanings for Blood.** It keeps finished objects in `~/.cache/blood`, shared
  by all projects, and that folder ignores `XDG_CACHE_HOME`. On the VPS the same program takes 22 s
  with nothing cached and 2.0 s when only the project's `.blood` folder is deleted. The paper's
  12.87 s does not say which it is. To be measured on the desktop with an empty temporary HOME.
- **Binary size depends on `strip`.** Paper: Blood 19.5% smaller than Rust. Ours, as built: Blood
  0.0.19 455.3 KiB against Rust 564.7, 19.4% smaller. After `strip`: 455.3 against 446.1, 2% larger.
  Rust's extra is its symbol table; Blood's file has none. Whether the paper stripped is not said.
- **Vendor suites timed (11:09 to 11:43 PM), 42 workloads, 30 interleaved rounds each**, core 4,
  Blood 0.0.19 and 0.0.22, rivals built here with clang 18 and gcc 13. All outputs identical, none
  failed. Log `suites/results/night1.log`. Geometric means, published then ours (0.0.22): kernels
  0.98 / 0.97, LZ4 0.96 / 1.02, zlib 1.43 / 1.23, JSON 1.16 / 1.09 (1.12 with thin LTO), images
  2.94 / 2.49, regex 2.50 / 2.46. Direction agrees nearly everywhere; the leads are mostly smaller here.
  Not the same: CPU (theirs Zen 4), clang 23, and Blood 0.0.17, which nobody outside can get.
- **Encoder comparison looked at again.** The vendor's PNG and WebP encode rows compare different
  presets on synthetic pictures. Rough sizes on the VPS with three NASA photographs and a drawn editor
  screen: Blood's PNG files are smaller than libpng's at levels 1, 3 and 6. Against libwebp's fastest
  lossless preset Blood's WebP files are 1.5% smaller to 3.5% larger on photographs and a third of the
  size on the screen; against its default preset (what the vendor timed) they are 7 to 25% larger on
  photographs and twice the size on the screen. Proper timing to follow on the desktop.
- Kodak's usual photo set was not used: the site hosting it refuses scripts.
- **Desktop queue running since 11:44 PM:** blood-lab, pixels, lang-speed-bench, then the threaded
  and Q8_0 engines, then bhexyl, B-tree, compile times. One background command, one thing at a time.
- **A Sonnet helper** is preparing the command-line tools suite (the ripgrep headline) on the VPS.

## 25 Dec 2026, after midnight

- **Threaded and Q8_0 runs done** (11:59 PM to 12:37 AM, `llm/results/threads`). 18 cells of
  six engines, 30 interleaved rounds, one hardware thread per core, every buffer at a page start.
  Tokens identical in every run, 8 threads included. Main results are in RESULTS-BY-CLAIM.md.
  - f32 on both story models: no engine more than 2.5% from C at any thread count.
  - Q8_0: Blood 1 to 13% behind C on the story models where the paper has 34 to 39%.
  - One shared `exp` in all three changes nothing on the story models (Blood -1.1 to -1.6%).
  - The cache-sized model at 4 and 8 threads takes 15 to 20 ms a run. Spread 7 to 26%, and leaving out
    `pause` moves C by -21% to +15%. Those cells measure thread hand-over, not arithmetic. Do not
    build a claim on them.
- **C was held to a shared order of additions in Q8_0** so that all engines give the same bits. If its
  usual order is faster, C's lead is understated. `threads.sh lanes` tests this; queued.
- **Third-party runs, first part** (`suites/night2a.log`): blood-lab, pixels, lang-speed-bench.
  One Blood 0.0.21 cell has a 33% spread from a single slow run; its median is in line.
- **Command-line tools suite prepared** by the Sonnet helper (`suites/cli`). The ripgrep 14.1.0
  binary is byte-identical to the one in the vendor's receipts, and so is the generated corpus. The
  compiler-source corpus is not: v0.0.17 is not public, so v0.0.19's is used.
- **Next stage waits for the current one by itself** (`night3.sh`): the tools suite, the fair encoder
  test, C's second look.
- **Pixel restore, second look started.** On the VPS (another CPU) Blood is level with Rust or ahead, as
  its author found on a laptop; on the desktop it was 20% behind. `suites/pixels_look` times each
  pass with overflow checks on and off in both languages and with placed buffers. Queued.
- **bhexyl: do not quote yet.** Blood beats the idiomatic Rust version in 12 of 15 rows here (published:
  6 of 14), but only because that Rust build runs up to 4 times slower than published (64 ms
  against 15.7; 220 against 7.5 on zeros) while the no-std Rust build is close to its published time.
  Suspect: fresh memory for every batch, and page faults that cost more under WSL2. Test queued with
  the C library told to keep freed memory (`thirdparty/cases_keepmem.json`).

### 25 Dec, 1:28 to 1:40 AM

- **Night2 ended at 1:28** (the exit code 1 came from my own `tail` call after it, not from a run).
  `btree.json`, `compile.json`, `bhexyl.json`, `pixels.json`, `bloodlab.json`, `langbench.json` copied
  back. Night3 started at 1:29.
- **The Rust original of the B-tree test was missing from the run.** Its build had failed quietly
  during set-up: the article's `Cargo.lock` does not fit the bbtree commit we pinned, and `--locked`
  refused it. Built on the VPS without `--locked` (same flags otherwise; both lock files kept in
  `suites/btree_ref/`). Its answers match the ports. Effect: `btree.json` compares the ports only
  with the two Rust twins. `night4.sh` repeats the test with the original in the same rounds, 30
  rounds, Blood 0.0.19 only. It starts when night3 ends.
- **`btree.json` has 15 rounds, not 30.** Use the night4 numbers in anything we publish.
- **The Gemini 4 Neon port gives wrong answers on number keys.** Four of six tests (find, batch,
  delete, scan) return a different checksum from the Rust original, on both machines and with Blood
  0.0.19 and 0.0.22. Text keys are right. Our notes on the article did not mention it. So its
  speeds on number keys are not a fair entry.
- **Edit-and-rebuild test was unfair to Rust; its build rows are not used.** It changed a function
  nothing calls, so Blood had nothing to rebuild (58 ms, against 480 ms published) while cargo rebuilt
  everything. New test in `suites/live_edit/`: the edited line is code the program runs, every
  edit is a number never used before, and the program file must change each time. Being tried on the
  VPS, then the desktop. The check-only rows stand.
- **Fact check of the vendor and third-party rows** (a helper recomputed every number from the raw
  files, `docs/reviews/review-2026-12-25-facts.md`): no wrong signs, four ranges widened, three statuses
  made less kind (PNG and WebP encoding, zlib in lang-speed-bench, blood-lab). To do when the desktop is
  free: copy back the two Rust `.wasm` files and the bhexyl file sizes, which exist only there.

### 25 Dec, about 1:50 AM: an adversarial review of the LLM results

A helper (Opus) spent 17 minutes trying to break them: `docs/reviews/review-2026-12-25-llm.md`. I recomputed
its main numbers from the raw files (`suites/check_review.py`) and they hold. No engine is unfair and
no sign was wrong. What changed:

- **8.1% result:** "with a likely cause" is dropped. Placement has no visible effect on that model here.
  The paper's own spread (CV 6.9% and 3.9%, 5 runs) gives about -1 to +17%.
- **8-bit row:** now says which C (OpenMP or pool), and only counts models that fit the cache. The "1%" in
  the old range was a model limited by memory. I had also described the paper's kernel too strongly; its
  words are "per-block scalar horizontal reductions".
- **Memory row was wrong in its reason and one-sided:** with one C library setting Blood is lowest, as the
  paper says. Our own run2 files already showed it and I missed it.
- **Cache-sized f32 at 4 and 8 threads:** "could not test", as this notebook already said.
- **Version mixing:** the table now uses 0.0.19, the paper's version, unless it says otherwise.
- **bench.py stopped when an engine's tokens differed**, which would have killed the queued second look at C
  in 8-bit (that kernel rounds differently). Fixed with `--loose`; `lanes` runs again in the next stage.
- **Queued after night4** (`threads.sh 30 kernels place8 sharedl3 memkeep lanes`): C with `vpmaddubsw`,
  Blood adding one block at a time in three ways, 16 bytes off in 8-bit, one shared `exp` on the
  cache-sized model, memory with the setting.

### 25 Dec, about 2 AM: command-line tools

- `cli.json` and `cli-mt.json` copied back (30 rounds each, core 4, or all threads for the `_mt` rows). All
  54 outputs identical between Blood and its rival. Two system tools are not the vendor's exact
  files (`jq`, `git`); grep, sed, sort, diff, awk, wc, du and sha256sum are.
- Every row of the vendor's tables was run, wins and losses. Two threaded searches flip to a ripgrep
  win here. Two small losses in their tables are 0.92x and 1.04x here.

### 25 Dec, 2:12 to 2:18 AM: other work was using the machine

- **What happened:** the load reached 14 during a one-core image test (about 1:52 to 1:58) and stayed at 6
  to 8 from about 2:07. `ps` showed nothing, because the work ran in a **second Linux on the same PC**. The two
  share the processor. `/proc/stat` and the load average cover both, `ps` does not. Left alone.
- **Runs set aside** (kept in `_aborted` folders, none of them used): `pixels-look.json`,
  `bhexyl-keepmem.json`, both `lanes` files, the unfinished B-tree run, and two rows of `fairimage.json`
  (WebP "window", PNG "horizon").
- **Earlier runs are clean.** The load written beside each case was about 1 for one-core runs and matched the
  thread count for threaded ones, in night1, night2, all of `threads.log`, and night3 up to the image test.
- **Fix:** `suites/quiet.py`. All four harnesses now wait for a quiet machine and repeat any round in
  which more than 1.5 threads were busy with something else. That number decides, never the times. The
  disturbed rounds stay in the result files. Tested with made-up load.
- **A clue about bhexyl:** while the machine was busy the slow Rust build got *faster* (220 to 56 ms on zeros,
  64 to 49 on text), and keeping memory did not help it. So page faults look like the wrong explanation. Waking
  sleeping threads is slow under WSL2, and a busy machine keeps them awake. Queued: the same
  test on one core and on four.
- **`night5.sh`** now holds everything left, in order: 8-bit kernels, placement and memory; B-tree and rebuild
  test (`night4.sh`); pixels; the two image rows; bhexyl three ways. Started 2:16, waiting for quiet.

### 25 Dec, about 3:12 AM

- **The LLM runs the review asked for are done** (2:17 to 2:29, quiet machine, 9 rounds repeated by the
  guard). Results in `llm/README.md` section 6. Short: one block at a time puts Blood where
  the paper has it; the shared order of additions never held C back; C with `vpmaddubsw` is 7 to 11%
  faster; building for this exact CPU helps nobody; 16 bytes off costs almost nothing in 8-bit; one shared
  `exp` on the cache-sized f32 model leaves Blood 3.3% behind (-4.9 to -1.5) instead of 2.0%.
- `lanes` at 8 threads on the cache-sized 8-bit model is as noisy as before (C varies by 24%). Not used.
- **B-tree with the Rust original is done** (30 rounds, one round repeated). `btree-ref.json` replaces
  `btree.json` for anything we publish.

### 25 Dec, about 3:35 AM

- **Night5 ended at 3:28** on a quiet machine (no rounds repeated in the last three parts). The rebuild test is
  written up. The two Rust `.wasm` files and the bhexyl file sizes are now in `results/files/`.
- **The two image rows did not run:** `sync.sh --delete` had removed `fair_image/cases.json`, which is made on
  the desktop. It is now left alone, and the test is in `night6.sh`.
- **bhexyl explained.** On four cores Blood is at 0.51, 0.46, 0.34 and 0.30 of the idiomatic Rust build's speed;
  published 0.66, 0.44, 0.34 and 0.30. With all 16 threads that Rust build takes 2 to 10 times as long as with
  four (text: 70 ms against 21; zeros: 217 against 21), Blood does not on most rows, and Blood looks ahead. So "Blood wins 12 of 15" from the first run is
  a result about thread handling on this machine and must not be quoted. It is not page faults: keeping
  memory made Rust slower. All 15 rows on four cores are in `night6.sh`.
- **Pixel restore: the two runs disagree.** First run: Blood 20% behind (4.5 against 3.65 ms). Second: level to
  9% ahead (3.7 to 3.9 against 4.0). Two things differed, where the programs were built and how the picture was
  fed in. `pixels_look/cross.py` crosses them (in `night6.sh`).

### 25 Dec, about 3:50 AM: all runs done

- **bhexyl on four cores, all 15 rows:** 0.76x overall against 0.78x published, same winner in 13 of 14.
- **Pixel restore, why the runs disagree.** Not the build, not how the picture is fed in, not placement
  (`pixels-cross.json`). The original set-up, repeated, gives level too (`pixels-again.json`). The raw rounds show
  two speeds, about 3.3 and 4.5 ms, in both languages; what drifts is how often each program lands in
  the slow one (Blood 70 to 80% of rounds in the first run, 5 to 38% in most later ones). Probably which
  physical memory the program is given; not tested. All five runs are kept and reported.
- **Image rows redone:** same values as before within 7%, so the disturbance had not moved them much.
- **Story text:** 97 tokens give 353 characters in f32, the paper's number, in all three languages. In 8-bit
  338 (paper 339), with the quoted opening the same. With C's usual order of additions the 8-bit text is the
  f32 text again (353), so this length says nothing about right or wrong.
- **Desktop left idle.** Nothing of ours is running there. Installed for this study and still there: clang 19
  for WebAssembly, ripgrep 16, jaq, sd, libomp unpacked in our folders. Nothing system-wide.

### 25 Dec, about 7 AM: a second analysis from the raw files, by another model

Astra (GPT-6.3, through Codex) recomputed every table from the per-round files with its own scripts (`analysis/`), drew the
figures and wrote a referee report. Its ratios match ours. It could see `llm/README.md`, so it was not fully blind. No runs were made.
What it changed in our wording:

- **"-1 to +17%" is dropped.** Five unpaired medians with a CV do not support an interval. The entry of 1:50 AM above is superseded.
- **8-bit:** "25 to 37%, as the paper describes" mixed two things. Added one by one is 25 to 27% (or 46 to 50% checked);
  33 to 37% is the version added in vectors. The one-block versions also give other tokens on the story models.
- **"No visible effect" on the 42M model** is now "2 to 4%, intervals include zero".
- **"Outputs match" was too strong for images:** the vendor's image program prints only sizes. The set-up log has the pixel
  check (`suites/vendor/CHECKS.md`).
- **The matrix test timed the fully aligned pair first** in every process, which made it look slower. Without that timing the
  penalties rise by up to 1.4 points.

### 25 Dec, about 7:45 AM: a hostile review of the finished draft

Astra went through every sentence and table cell of the paper against the raw files (`docs/reviews/review-2026-12-25-draft.md`). It asked for
nine changes before release. We checked its numbers and took nearly all of them. The ones that change something written above:

- The 16-byte cost on the cache-sized model is 14 to 16%, not 14 to 17%.
- bhexyl with four processors is 0.77x over the 14 shared rows, not 0.76x.
- The labels were not applied by one rule. They are now, before rounding, and LZ4, zlib against C++ and the game replay are "differs, near level".
- JSON stream: the home page's 1.42x belongs to the ordinary build, where we get 1.11x; 1.16x is the link-time optimized build (1.43x published).
- "Wrong answers" for Neon's B-tree is now "checksums that differ from the Rust original's", which is what we have.
- The rows with different timing set-ups are named in the paper's method section. Several scripts had paths that only worked on our machines.

A second, short pass by Astra on the revised draft found no wrong number in the paper's main results, and eight places where the text did not say which C build,
thread count, Blood version or Rust build a number belongs to. All eight were changed. It was not asked for a third pass.

## 25 Dec 2026, 8:05 to 8:35 AM: outside AI reviews (Shayn asked for Grok and an open model)

- Installed on the desktop, on D: because C: is nearly full: Ollama 0.40.26 (checksum matched) and `gemma4:26b` (18 GB, Apache 2.0) in `/mnt/d/ollama-models`.
  The installed Ollama 0.15.5 was too old for the model and was left alone. Start with `~/astra/blood-paper/ai-reviews/serve.sh` (port 11500); it is stopped now.
  No timed runs were going, so no effect on results.
- Prompt: `reviews-ai/PROMPT.md`, then the paper. Gemma's answer: `reviews-ai/gemma4-26b.md` (165 s, one run).
- Gemma: "publish after the must-fix items". Two of them. (1) Table 4 against the text on Astra's B-tree: false alarm, two different Rust programs, wording made clearer.
  (2) the headline 1.5% was not in Table 2: right, column added for OpenMP C (it also shows -2.9% on the cache-sized model). Also taken: "can matter more", WSL2 noise in the limits.
  Not taken: presenting the verdict rule as set before the runs. It was not, and the paper says so.
- Grok (Shayn said "Go"; his normal Windows Chrome, private chat, Expert mode; his clipboard was put back and the window closed). Answer: `reviews-ai/grok-expert.md`.
  No must-fix items, six smaller ones, all worth a sentence: interval in the abstract, the reason for the 3% limit (the same Rust and C engines gave 0.98 in 12 rounds and
  1.01 in 60), a word on the geometric mean, the 32-byte control, "with our engines", and what a 5% limit would do to the labels (5 of 15 single-number "Confirmed" rows move).
- Neither model saw the data. Each ran once. The PDF is now 16 pages, with better page breaks.

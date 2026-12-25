# Re-run plan: the "faster than ripgrep" CLI suite (Blood home page, 2.37x)

Written 2026-12-25 on the VPS. Receipts: `vendor/blood-benchmarks/results/v0.0.17/cli-suite.json` (24 workloads + 18 supplemental bgrep runs, "cli") and `film-cli6.json` ("cli6", 12 workloads). Runner source: `apps/bdev/bench/cli/` and `benches/cli-suite/run.sh`. Nothing here was timed for results; speeds seen on the VPS mean nothing.
Files: `setup.sh [fetch corpus rivals blood check]` (all under `./work/`), `gen_corpus.py`, `make_cases.py` (writes `cases.json` from the receipts), `cases.json` (54 entries: 42 `cli`, 12 `cli6`), `tools/{stdin,sorted,normdiff}.sh`. Run: `python3 timecases.py cli/cases.json cli/work OUT.json 30 CPU` (CPU `2` for pinned rows; `all` for rows whose `vendor_pin` is `none`: run those with `--only bgrep-supp/...mt`).

## What the vendor did
- Hardware: 8-vCPU slice of an EPYC 9554P (Zen 4, shared VM), Ubuntu 24.04.5, kernel 6.12.115, clang 23.1.6 as Blood's C backend. Blood 0.0.17 (private source, tags 0.0.16-0.0.18 are not public). bbench: whole process, ABBA, 3 warm-up + 10 runs, load gate 0.42, stdout through a pipe, `LC_ALL=C`.
- Blood build: `blood build <app>.main -o OUT` from the repo root with `BLOOD_CPU=x86-64-v3 BLOOD_STD_STORE=0 BLOOD_JOBS=3` and no flags (film-cli6 says `--release`; here a plain build and `--release` give byte-identical bgrep at 0.0.22). **No receipt mentions LTO; none used.** Receipts say 0 `%zmm` instructions, libc only.
- `cli-suite.json` rows: `taskset -c 2` on Blood and rival, so one core even where bgrep spawns workers. Only the 6 supplemental `*_mt` rows were unpinned (default threads on 8 vCPUs). film-cli6: strict single thread, child on core 2.

## Which rows can be re-run how
| Group | Status |
|---|---|
| Corpus (10 files, 10,000-file tree), 250k diff pair | **Exact**: all SHA-256 match both receipts (`gen_corpus.py` is a port of `corpus.blood`; `setup.sh corpus` checks) |
| bgrep log rows, tree rows, regex rows on `log50m.txt`, bjq, bawk, bdiff, bwc, bsed, bsort, bdu, bhash, all 12 film-cli6 | **Approximate**: same commands, same inputs, same rival binary (see below), stdout SHA-256 equal across candidates and, for the 25 rows whose output has no path in it, equal to the receipt's `expected_stdout_sha256` (rows printing the vendor's absolute corpus path - bgrep tree_count, bwc, bdu, bhash - cannot match a hash; the git rows are normalized); but Blood is 0.0.19 / 0.0.22, not 0.0.17, and the CPU and C backend differ |
| `compiler` rows (6 pinned + 3 `_mt`, 9 supplemental) | **Approximate, different input**: receipt tree = v0.0.17 `compiler/` (2,016 files, 68,272,324 B). Ours = v0.0.19 `compiler/` (2,113 files, 79,887,877 B). Match counts differ (`pub fn` 10,814 here; the receipt hashed 10,000 lines), so times are not comparable in absolute terms, only the ratios between candidates |
| Rows with output `null` (GNU `grep -c` at 1.3 ms) | Harness always pipes: these 1.3 ms numbers are a `/dev/null` shortcut that cannot be reproduced; our `grep` rows scan fully |
| `bfd` (fd) | **Not at all**: the receipt skipped it (no fd on the host), nothing published |
| Hardware counters, `%zmm` audit, steal time | Not reproducible in WSL2 / not collected |

Rivals as set up: **rg 14.1.0** = Ubuntu 24.04 package `ripgrep 14.1.0-1` (universe); its `rg` has the same SHA-256 as the receipts' (`be2fbcdd...`). It is a distro build (dynamic glibc + libpcre2, generic x86-64 code, `+pcre2`); upstream's 14.1.0 Linux release is, as far as we know, a different (static musl) binary; not built here. **rg 16.0.0** = `cargo install`-style build of the crates.io crate (sha pinned), `RUSTFLAGS=-C target-cpu=x86-64-v3`, rustc 1.100.1, ripgrep's *default* release profile (no LTO, 16 codegen units, `debug=1`): 31,136,552 B vs the receipt's 31,095,672 B. jaq 3.2.0 and sd 1.0.0 same recipe (sizes within 0.2%). GNU grep 3.11, sed 4.9, sort/wc/du/sha256sum 9.4, diff 3.10, mawk 1.3.4, gawk 5.2.1: system copies, `setup.sh rivals` writes `work/meta/system-tools.txt` saying which are byte-identical to the receipts (here all except `jq` 1.7.1-3ubuntu0.24.04.4 and `git` 2.43.0, which are later security builds; jq's code is in libjq, so its speed may differ from the receipt's).

## The three home-page rows, as published
1. "50 MB log regex 36.3 vs 86.2 ms": `bgrep -j1 'svc-(0[0-9]|1[0-5]).*ms=[89][0-9]{2}' log50m.txt` vs `rg -j1 ...` (14.1.0), child on core 2, output (28,166 matching lines) to a pipe. Row `bgrep-supp/corpus_log_regex_1t_pipe`.
2. "source code words 34.8 vs 72.7 ms": `bgrep -j1 -n 'pub fn' compiler` vs `rg -j1 -n 'pub fn' compiler`, core 2, pipe. Row `bgrep-supp/compiler_pub_fn_1t_pipe`. (Not words: a search for `pub fn` in the compiler source.)
3. "whole folder count 14.1 vs 21.0 ms": `bgrep -c NEEDLE_A tree` vs `rg -c NEEDLE_A tree`, **unpinned, many threads**, 10,000 tiny files. Row `bgrep-supp/corpus_tree_count_mt_nosort` (run with CPU `all`). Thread counts on our 16-thread desktop differ from 8 vCPUs; rg defaults to its own thread count, bgrep to up to 16 workers.

## What is unfair or asymmetric (reader beware), and the fairer command we add
- **Threads.** `cli-suite.json` pins to one core, so "bgrep uses 16 workers" cost it nothing and gained nothing there; but README states bgrep `log_count`/`tree_count` use workers while rg `--sort path` is single-threaded. Extras: `blood-<v>-j1`, `rg-14.1.0-j1`, and `rg-14.1.0-nosort` (drops `--sort path`; its raw stdout order differs, hash check uses sorted output).
- **`--sort path`** (`tree_count`, `corpus_tree_count_sorted_mt`): turns off rg's parallel walk. The unsorted row is the matched one.
- **ripgrep build.** The published rival is a distro 14.1.0 and, in film-cli6, a 16.0.0 built without LTO or codegen-units=1. Extras: `rg-16.0.0` (the receipt's recipe), `rg-16.0.0-lto` (ripgrep's own `release-lto` profile, v3), `rg-16.0.0-lto-native` (same, `target-cpu=native`, built on the machine that runs setup.sh), `rg-16.0.0-musl` (upstream release binary, sha pinned; it reports git rev 669cb4c755, the crates.io build 5bec8f7006). Added to every bgrep row with `--no-config`.
- **GNU grep.** Receipt rows with `grep -c` under `/dev/null` are shortcuts (README says so). `grep -E`/`-rn` rows are real scans. GNU grep is run with `LC_ALL=C`, as the vendor did; the locale makes it faster than the usual UTF-8 default.
- **Output modes.** Pipe vs `/dev/null` changes who pays for writing 28k lines; our harness always pipes (as film-cli6).
- **Pattern choice.** Receipt notes the three regex rows were added with bgrep's PR #10816 ("AST required literal sets + adaptive multi-hint switch"), so they target what that change speeds up. `ERROR.*ms=[89][0-9]{2}` (rg 15.8 vs bgrep 13.9 ms in the receipt) is the ordinary case.
- **bsort.** film-cli6 gives GNU sort `-S 50%`; cli-suite gives it its small default buffer, so the cli-suite sort ratios (up to 11x) lean on that. Extra: `sort-S50` on every bsort row.
- **bwc, bsed, bdu, bhash.** `wc -m` and `bwc -m` are both sub-millisecond (process start); `bwc -l` stripes 4 workers (one core here). `sed` rows use GNU sed, which is slow on `s///g`; mawk `gsub` is a faster rival (cli6 rows only). `bdu -j 1` vs `du`.
- **stdin rows** (cli6): `tools/stdin.sh` adds one `sh` start to every candidate equally. git diff (cli6): receipt's parity is on normalized hunks, timing is raw git output with headers; `tools/normdiff.sh` is used only for the check.
- **Compilers / CPU.** Blood's C backend here is clang 18 (receipt: 23.1.6); Zen 3 (no AVX-512; all binaries are x86-64-v3 so none used it). Rivals from Ubuntu are generic builds; Blood and rg-16 are v3.
- **Whole-process timing.** Every row below about 5 ms is mostly process start; do not read ratios there.

## Not tested / not reproducible
bfd; /dev/null output mode; the v0.0.17 compiler tree; Blood 0.0.17 itself; bbench's ABBA/load gate and counters (our rotating harness replaces them); b3sum and fd rivals (absent in receipts); behaviour on a warm vs cold page cache beyond the harness warm-up; any machine other than our desktop.

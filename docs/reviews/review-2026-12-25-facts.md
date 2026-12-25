# Fact check of RESULTS-BY-CLAIM.md: "Anomaly's own numbers" and "Third parties" (25 Dec 2026)

Method: every number recomputed from `suites/results/*.json` (medians stored under `results.<engine>.median_ms`; ratios under `speed_vs_*` as [median, low, high], where above 1 means Blood is faster, checked against the raw medians for every file). Published numbers checked against `docs/prior-work/catalogue.md` and the vendor copies in `vendor/`. Read-only; the desktop was not used.

Direction check: in every file `speed_vs_X` = X time / Blood time, and the vendors' `published_ratio` = rival time / Blood time (e.g. zlib 1204.2 / 945.8 = 1.2732). So above 1 means Blood faster everywhere the table uses it. No sign errors found.

Output check: `same_output` is true in every case of clbg, lz4, zlib, json, image, regex, langbench, bloodlab, pixels and bhexyl, and `missing` is empty. The only differing outputs are in btree.json (below). The table says nothing about them because the B-tree row is still "running".

## Row by row

### Anomaly's own numbers

1. Published tables follow from the raw receipts: ok. The notebook (line 99) records the vendor's three checks passing on commit 0e90979, and the vendor clone is at 0e90979. I did not re-run `validate_receipts.py`.
2. Five kernels 0.98x [8]: ok. Catalogue: "5-kernel geomean 0.98x"; vendor README line 40 says 0.98x. Ours, geomean of the five `speed_vs_clang-18` values (mandelbrot against `-nofma`): 0.972 (0.0.19), 0.972 (0.0.22), 1.003 (0.0.19 thin), 0.997 (0.0.22 thin). So "0.97x as built, 1.00x with thin LTO" is right.
   - **Fix:** fannkuch is 1.17 to 1.28x, not 1.26. 0.0.19 thin gives 1.277. 0.0.22 gives 1.173 and 1.255.
   - nbody 0.83 to 0.89x is right (0.826 to 0.886). binary-trees 0.91x is right (0.907 to 0.916; published 1.0917).
   - Against gcc-13 the geomean would be 1.09 to 1.13, because gcc-13 builds nbody 1.55x slower than clang. The published rival is clang, so clang is the right column.
   - "Confirmed overall" is fair (0.97 against 0.98).
   - Run-time note: in `clbg.json` nbody, all Blood engines show a burst of about +9% in rounds 15 to 20. Medians are not affected.
3. spectral-norm 0.83x [8]: ok. Published 394.5 / 329.4 ms gives 0.835. Ours 0.98 (0.977 to 0.984), a tie. "Differs, in Blood's favour" is fair.
4. LZ4 0.94 to 1.01x [9]: the claim is right (0.9377, 1.0117, 0.9569, 0.9481).
   - **Fix:** ours is 0.99 to 1.05x, not 1.01 to 1.05. Frame compress with 0.0.19 gives 0.998 against clang (interval 0.975 to 1.02) and 0.993 against gcc.
   - Every other cell is 1.01 to 1.05x. Frame decompress 0.0.19 against clang has interval 1.001 to 1.06, close to a tie.
   - "A tie or a small Blood lead" is the right wording. "Differs slightly" is fair, since the published result is a tie or small loss.
5. zlib L6 1.38x, file 1.1% smaller (home page) [3]: ok. Catalogue: 1.38x, 66,789,619 against 67,510,056 B (-1.07%).
   - Ours against libdeflate (clang): L6 1.173 and 1.174; L1 1.454 and 1.457 (published 1.7601); L9 1.171 and 1.173 (published 1.3455); decompress 1.166 (0.0.19) and 1.131 (0.0.22) (published 1.2732).
   - Against gcc the figures are 1.167, 1.46, 1.10 and 1.15 to 1.18. L9 against gcc is 1.10, not 1.17; the table quotes only the clang column. Consider saying so.
   - "About half the lead" is right for L6: 0.17 against 0.38 is 45%.
   - "Confirmed in direction" is acceptable, since the lead survives in all rows, but it is a 55% smaller lead on every compress level.
6. JSON gsoc 1.42x [2]: ok. Home page 1.42; the catalogue also says 1.43 in the README. Ours is 1.149 (0.0.19 thin) and 1.162 (0.0.22 thin), and 1.116 and 1.113 without thin. "1.16x with thin LTO, 1.11x without" is right (1.11 to 1.12). "About a third of the lead" is right: 0.16 / 0.42 = 38%.
7. JSON all 11 rows 1.16x, typed twitter 0.72x: the published geomean is not in the catalogue. I computed it from `published_ratio` of the 11 rows: 1.1608, so the 1.16 is right, and 0.7207 for typed twitter is right. Ours is 1.063 (0.0.19), 1.090 (0.0.22), 1.118 (0.0.19 thin) and 1.124 (0.0.22 thin).
   - **Fix:** typed twitter is 0.76 (0.0.19 thin) and 0.80 (0.0.22 thin). The table gives only 0.80. A range is more honest.
   - Status "confirmed" is fair (1.12 against 1.16, a loss on typed twitter in both).
   - Notice: DOM canada with thin LTO is 1.00 (a tie) against 1.13 published.
8. 4K JPEG decode 1.23x [5]: ok. Published 1.2274; ours 1.234 (0.0.19) and 1.200 (0.0.22), so "1.23 and 1.20" is right.
9. PNG decode 3.2 to 4.4x, WebP lossless decode 1.34x [5]: the claim is right (3.2419, 4.353, 1.3365).
   - Ours: photo 3.134 and 3.147; UI 3.925 and 3.876; WebP VP8L 1.125 and 1.129, so "3.1 to 3.9x" is right.
   - **Nit:** WebP is 1.13 (1.125 to 1.129). The table says 1.12.
10. PNG encode 12.7x, WebP lossless encode 14.3x [5]: the claim is right (12.6636, 14.2682). Ours is 7.84 and 7.87 for PNG, and 9.79 and 9.78 for WebP, so "7.9x and 9.8x" is right. Cases are labelled "output sizes differ" in `image.json`.
    - **Status is generous.** "Confirmed as set up" for an effect that is about 60 to 70% of the published size. The note about differing presets is there, but "confirmed" will be read as "same size of lead". Suggest "confirmed in direction, 60 to 70% of the lead, not like for like".
11. Regex 2.5x, 8 of 8 [10]: ok. The published geomean computed from the rows is 2.50 (catalogue says 2.53 for release and 2.50 for thin). Ours, geomean over 8 rows against `rust-regex-1.13.2-rel`: 2.438, 2.450, 2.459 and 2.358 (0.0.22 thin). "2.4 to 2.5x" is right (2.36 rounds to 2.4). All 8 rows are above 1 in every Blood build.
12. bgrep 2.37x [0]: the claim is right (36.3 against 86.2 ms). The cell is blank and the cli suite has no results here. Ok to leave "being prepared".
13. WebAssembly 25 to 27% smaller [6]: the claim is right (README line 142: "25% to 27% smaller"; 70,195 against 95,585 gives 26.6%, 56,040 against 74,777 gives 25.1%).
    - Blood gzip -9 -n bytes recomputed by me from `results/wasm/*.wasm`: 0.0.19 speed 73,192; 0.0.19 size 56,964; 0.0.22 speed 73,800; 0.0.22 size 64,493. All match the notebook.
    - The Rust modules (95,420 and 74,659) are not stored in `results/`; they come from the notebook only. With them: 23.3%, 23.7%, 22.7% and 13.6%. The table's 23, 24, 23, 14 is right.
    - **Note:** the Rust sizes cannot be re-checked from the results folder. Keep the two Rust `.wasm` files.

### Third parties

14. Pixel restore [46]: the claim is right (10.58 against 10.67 ms, both "sort only"). Ours, Blood 0.0.19 and 0.0.22 against Rust gnu: seed 42 is 0.814 and 0.811, seed 314 is 0.805 and 0.795, seed 2026 is 0.801 and 0.808, so "20% behind" in speed is right.
    - Times: Rust 3.65, 3.34 and 3.58 ms; Blood 4.48, 4.15 and 4.47 ms. The table's "4.5 against 3.6" is seed 42 only. In time terms Blood takes 23 to 25% longer; "20% behind" is speed, so the wording is consistent but could say so.
    - Status "differs, not yet a finding" is right. Rattle not run, stand-in pictures. The author's Rust was musl; ours gnu and musl are within 1%.
15. lang-speed-bench [47]: the claims are right (README lines 57 to 66: zlib 1.01, raster2d 0.76, cdcl 0.96, mini-uv 1.09; the catalogue also gives mini-wasm 0.74 and mini-sql 0.84). Ours with 0.0.22: raster2d 0.834; mini-wasm 0.722; mini-sql 0.963; mini-uv 1.283; cdcl 3col120 0.924; zlib silesia 0.952 and synthetic 1.007. All six match the table.
    - **Status is too kind for zlib.** Published silesia is 0.99 (a tie, 1294 against 1278 ms) and the group figure is 1.01. Ours silesia is 0.952 with interval 0.938 to 0.985 (0.0.22), so Blood is about 5% slower and the interval excludes 1. "Confirmed in direction" for a published tie is not a meaningful statement. Suggest "tie published; Blood 5% behind here".
    - mini-sql: the published gap is 16% and ours is 4% (interval 0.939 to 0.977). The table says "does better here", which is right. "Confirmed in direction" is true but the size is a quarter.
    - cdcl-sat 3col160 (published "split", ratio withheld): ours 0.916. Not in the table; fine.
    - Compilers differ: C++ is clang 18 (published 21.1.8), and Rust is 1.100.1 (published 1.94.1). The table does not say so.
16. blood-lab [53]: the claim is right (3.95, 3.98 and 4.55 ms). Ours: Blood 2.921 (0.0.19), 2.941 (0.0.21), 3.101 (0.0.22); Rust overflow-checks 2.997; Rust default 2.897.
    - "All level (2.9 to 3.1 ms)" is right as a range, but 0.0.22 is 6.6% behind Rust default (0.934, interval 0.890 to 1.009) and 3.3% behind Rust with checks (0.967, interval 0.933 to 1.068). Both intervals include 1; say "level within noise, 0.0.22 on the slow side".
    - Rust without checks "not slower" is right: default 2.897 against 2.997 with checks, a 3.4% gap that is inside the noise.
    - Blood 0.0.20 was the version measured by the author; we have 0.0.19, 0.0.21 and 0.0.22.
17. bhexyl sizes [45]: the claim is right (524.2 against 527.8 KiB). The 524.1, 524.6 and 550.1 KiB in the table **cannot be checked from files held here**. No size is stored in `bhexyl.json` or the logs, only on the desktop work folder. Needs the desktop (I did not touch it).
    - **The last row is stale.** "bhexyl speed [45], B-tree ports [28], check times [66] | running": `bhexyl.json`, `btree.json` and `compile.json` now exist.
    - bhexyl speed, for the table when it is added (30 rounds, all outputs equal, `cpu: all`): ascii64 never, Blood 0.0.19 34.9 ms, idiomatic Rust 64.1, no_std Rust 12.3, so Blood is 1.83x the idiomatic Rust and 0.35x the no_std. Published: Blood 23.8, Rust 15.7, no_std 11.8. The notebook already says not to quote it yet (the Rust build runs 4x slower than published). Agreed.

## Table: B-tree ports [28] (`btree.json`)

Caveats first.
- **Two engines differ in output.** In `btree.json`, `same_output` is false for uint64 hit, batch, delete and scan64. Only `blood-0.0.19-neon` and `blood-0.0.22-neon` have a different checksum there; the other 12 engines agree. Text keys are all right. Neon's number-key speeds are not valid entries, and the table must not give them. (The notebook already records this.) Our notes on the article did not mention it.
- The Rust original is **missing** (`missing: ['rust-original-1.100.1']`) and only 15 rounds were run. So "Blood against the Rust original", the unit the article uses, cannot be computed from this file. The night4 file `results/btree-ref.json` is not here yet. Below, ours is Blood against the same-design Rust twin (only Astra and Opus have twins).
- Published numbers recompute exactly from the catalogue's per-op table: geomean of original/Blood time, numbers and text (Astra 1.98 and 2.43; Opus 1.06 and 1.62; Neon 0.46 and 0.46; MiniMax 0.55 and 0.45; Kimi 0.41 and 0.70; DeepSeek 0.34 and 1.09). Matches the catalogue.

| Port | Published Blood against Rust original (numbers / text) | Published Blood against own Rust twin | Ours, Blood 0.0.19 against own Rust twin (numbers / text / all 12) | Ours, 0.0.22 (all 12) | Number find, ns/op: published Blood / ours 0.0.19 |
|---|---|---|---|---|---|
| Astra | 1.98 / 2.43 | 0.81 (2.2 against 2.7) | 0.98 / 0.55 / 0.74 | 0.74 | 37.0 / 34.2 (twin 33.1; published original 131.7) |
| Opus | 1.06 / 1.62 | 0.93 (1.3 against 1.4) | 0.95 / 0.91 / 0.93 | 0.94 | 126.4 / 51.9 (twin 51.3) |
| Neon | 0.46 / 0.46 | | wrong answers on 4 of 6 number tests; not usable | | 296.0 / 102.4 (wrong output on hit) |
| MiniMax (m4) | 0.55 / 0.45 | | not comparable (no twin) | | 278.3 / 137.7 |
| Kimi | 0.41 / 0.70 | | not comparable (no twin) | | 338.9 / 187.4 |
| DeepSeek | 0.34 / 1.09 | | not comparable (no twin) | | 351.5 / 170.5 |

Reading it: the published Blood-over-twin ratios (0.81 and 0.93) are borne out (0.74 and 0.93), so Blood trails its own Rust twin on both ports, and most of the article's "Blood beats Rust" for Astra comes from the tree design, not the language. Our text keys are the weak spot for Astra (0.55), which agrees with the article's "Rust 1.8x faster on text" for the Astra pair. The per-op ordering of the six ports is as published. Our machine is 1.1x to 2.5x faster in absolute ns/op than the article's cloud VM. Do not give meaning to Opus 0.93 against 0.94 (0.0.19 against 0.0.22).

## Table: compile times [28], [45], [66] (`compile.json`, medians of 5 rounds; each round is the median of 7 or 15 edits)

**Not like for like, do not label it yet.** `tools/edit_cycle.py` appends an unused function `zz_edit` to a file and changes its literal. Blood "build" takes 46 to 64 ms in every case, and `--release` and `--dev` are the same time (58.4 and 57.1 ms), which fits a cache hit on unchanged reachable code, not a rebuild. The published edits were in used code (bhexyl's formatting engine). The Rust side does rebuild (cargo release 2.4 to 3.5 s). Also, the bhexyl Blood edit is in `render.blood` and the cargo edit is in `src/engine.rs`. One btree cargo-build run had a 0.0186 s outlier (a no-op), which the median hides. The "check" rows are probably fair; the "build" rows are not until the edit is moved to a function that is called.

| Case | Ours Blood 0.0.19 / 0.0.22 | Ours cargo 1.100.1 | Ours cargo / Blood (0.0.19, 0.0.22) | Published Blood / Rust | Published ratio |
|---|---|---|---|---|---|
| bhexyl, 1-line check | 25.7 / 27.7 ms | 116.9 ms | 4.5x, 4.2x | 123.4 / 732.0 ms | 5.9x |
| bhexyl, build --release | 58.4 / 64.1 ms | 3,489.6 ms | 60x, 54x (suspect, see above) | 480.6 / 6,724.3 ms | 14.0x |
| bhexyl, build --dev | 57.1 / 63.5 ms | 243.1 ms | 4.3x, 3.8x (suspect) | 1,283.7 / 1,083.3 ms | 0.84x (Blood slower) |
| btree Opus, check | 22.3 / 23.4 ms | 50.5 ms | 2.3x, 2.2x | 30 / 150 ms | 5.0x |
| btree Opus, build --release | 45.8 / 53.4 ms | 2,456 ms | 54x, 46x (suspect) | 2.01 / 6.12 s | 3.0x |
| btree Astra, check | 20.9 / 22.6 ms | 53.1 ms | 2.5x, 2.3x | 30 / 140 ms | 4.7x |
| btree Astra, build --release | 45.9 / 50.3 ms | 2,420 ms | 53x, 48x (suspect) | 2.41 / 6.40 s | 2.7x |
| [66] 500 functions: cold / warm check | 0.182 to 0.186 / 0.030 s (0.0.19); 0.201 to 0.203 / 0.031 s (0.0.22) | none | cold over warm: 6.1x to 6.2x; 6.5x | 0.2338 / 0.0560 s | 4.2x |
| [66] 2000 functions: cold / warm check | 0.251 / 0.071 to 0.073 s (0.0.19); 0.268 to 0.269 / 0.077 s (0.0.22) | none | 3.4x to 3.5x; 3.5x | 0.2751 / 0.1112 s | 2.5x |

Reading it. Check times: Blood is 2.2 to 4.5x faster than `cargo check` here, against 4.7 to 5.9x published, so the direction holds with a smaller lead (the same pattern as the speed results). Blood's check latency is about 4x lower than the Mac's in absolute terms. The receipt: on this machine cold-over-warm is larger than the published 4.2x and 2.5x (6.1 to 6.5x and 3.4 to 3.5x), and shrinks with project size just as the author says. The ratio is of Blood to itself, and a faster machine does not explain a larger ratio. Blood 0.0.22 is 5 to 15% slower than 0.0.19 in every compile row, which is more than the 3% noise margin. Machine load was 1.1 to 1.5 during the run (our own process).

## Changes needed in RESULTS-BY-CLAIM.md

- Five kernels: fannkuch "1.17 to 1.26x" becomes "1.17 to 1.28x".
- LZ4: "1.01 to 1.05x" becomes "0.99 to 1.05x" (frame compress is a tie).
- JSON typed twitter: "0.80x" becomes "0.76 to 0.80x".
- WebP lossless decode: "1.12x" becomes "1.13x" (a nit).
- PNG and WebP encode: the status wording should show the lead is about two thirds of the published one.
- lang-speed-bench zlib: published is a tie (0.99 on silesia), ours is 0.95 with an interval below 1. Do not call it confirmed. Also say clang 18 and Rust 1.100.1 against the vendor's clang 21 and Rust 1.94.1.
- blood-lab: say "level, 0.0.22 3 to 7% slower, inside the noise".
- bhexyl sizes: 524.1, 524.6 and 550.1 KiB have no raw file here; keep the source file with the sizes.
- Last row: "running" is stale. Add the B-tree and compile rows only after night4 and the dead-code edit are sorted out.

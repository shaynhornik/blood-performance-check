# Do Blood's speed claims hold up?

An independent re-run of a selection of published performance claims about the [Blood](https://blood-lang.org) programming language, on one
desktop computer (Ryzen 9 5950X, WSL2, Ubuntu 24.04), December 2026. By Shayn Hornik.

**Paper:** [`docs/paper/paper.pdf`](docs/paper/paper.pdf) (source: [`paper.md`](docs/paper/paper.md))

## In short

| Claim | Published | Here |
|---|---|---|
| Search tool against ripgrep, 50 MB log | 2.37x | 2.33x |
| All 54 command-line comparisons, geometric mean | 2.65x | 2.49x |
| 4K JPEG decode against libjpeg-turbo | 1.23x | 1.20x |
| zlib level 6 against libdeflate | 1.38x | 1.17x |
| JSON stream against simdjson | 1.42x | 1.11x |
| LLM inference, 42M model, 1 thread, against C with OpenMP (preprint, no code) | 8.1% ahead | 1.5% behind |
| The same preprint, 8-bit weights, models that fit the cache, against C | 34 to 39% behind | 10 to 13% behind (C with a similar thread pool, 1 and 4 threads) |

- In one-thread, 32-bit inference on a model that fits the cache, starting every buffer 16 bytes later costs C, Rust and Blood 14 to 16% of their speed. That is more than
  the languages differ from each other when their buffers are placed alike.
- One computer, one processor type. "Not reproduced" means on different hardware with our own code; it does not mean the
  original result was wrong where it was measured.

## What is here

| Path | Contents |
|---|---|
| `docs/paper/` | The paper, its figures and build script |
| `docs/RESULTS-BY-CLAIM.md` | The claims we checked, our result and a label for each; for the inference part also the file |
| `docs/published-claims.json` | The 71 published claims we collected, with links |
| `docs/LAB-NOTEBOOK.md` | What happened, in order, with every mistake and its fix |
| `docs/reviews/` | Three critical reviews by AI reviewers: two during the study, one of the draft paper |
| `llm/` | C, Rust and Blood inference engines, harness and raw timings ([`llm/README.md`](llm/README.md)) |
| `suites/` | Harness, cases, set-up scripts and raw timings for everything else |
| `suites/place/place.c` | The allocator that starts every buffer at a chosen offset |
| `analysis/` | Scripts that rebuild the ratios, intervals and figures from the raw timings |

Runs under `_aborted/` were set aside, with the reason in the folder name, and are not used.

## Rebuild the tables and figures

```sh
python3 analysis/make_tables.py      # standard library only
python3 analysis/make_figures.py     # needs matplotlib
bash docs/paper/build.sh             # needs pandoc and tectonic
```

## Run it again

The saved timings are enough to rebuild the ratios and figures. To measure again, work in a copy: the harnesses write into the `results` folders.

- **Inference engines:** start with [`llm/README.md`](llm/README.md). We built them from a clean copy of this repository on the same
  machine and ran the harnesses briefly to check that they work.
- **Everything else:** `suites/vendor/setup.sh`, `suites/thirdparty/setup.sh` and `suites/cli/setup.sh` fetch pinned versions of other people's code and
  check their hashes; `suites/timecases.py` does the timing and skips cases that are already in its output file. These scripts are the ones we used. We have not
  run them again from this repository, and some will need changes on another machine. The B-tree reference needs `suites/btree_ref/Cargo.lock.used`.
- `suites/night*.sh` are the run orders of the night itself, kept as a record.

You need clang 18, gcc, Rust 1.100.1, and Blood 0.0.19 and 0.0.22 (0.0.21 as well for two third-party rows). Paths starting with `/home/user` in the raw files replace the
original home folder.

## How AI was used

AI systems did most of the hands-on work: Claude (Anthropic) wrote the code, ran the tests and drafted the paper, and Astra (OpenAI)
recomputed the numbers with its own scripts, drew the figures and reviewed the draft. Gemma 4 and Grok each read a late draft. The reviews are in `docs/reviews/`. The paper's disclosure section has the details. Shayn Hornik is the
sole author and is accountable for the content.

## Licence

Code: MIT. Paper, documents and data: CC BY 4.0 (see `LICENSE-DATA`). Corrections are welcome as GitHub issues.

## Cite

Hornik, S. (2026). *Do Blood's Speed Claims Hold Up? An Independent Re-Run on One Desktop, and What Sixteen Bytes Can Do to a Benchmark*. Zenodo.
https://doi.org/10.5281/zenodo.25633477

#!/usr/bin/env python3
"""Generates ../cases.json (kept so the file can be regenerated and audited). Python 3, no deps."""
import json, os
A = lambda p: "@" + p                      # "@x" = path relative to ./work/ (harness expands)
WRAP = ["python3", "-I", A("../tools/wrap.py")]
cases = []
def add(**k): cases.append(k)

# ---------------------------------------------------------------- [46] pixel restore
PIX = {"rust-1.100.1-gnu": "pixels/bin/rust-gnu", "rust-1.100.1-musl": "pixels/bin/rust-musl",
       "blood-0.0.19": "pixels/bin/blood-0.0.19", "blood-0.0.22": "pixels/bin/blood-0.0.22"}
for seed in (42, 314, 2026):
    add(item="pixels", workload="pixel-restore/seed-%d" % seed, requires=["pixels"],
        published={"unit": "ms per image (sort only)", "pooled_all_3_sets_108_rounds": {
            "rattle_3237c14": {"median": 9.87, "middle50": [8.84, 10.79]},
            "blood_0.0.22": {"median": 10.58, "middle50": [9.58, 12.02]},
            "rust_1.100.1": {"median": 10.67, "middle50": [9.86, 11.65]}},
            "first_in_round_of_108": {"rattle": 62, "blood": 25, "rust": 21},
            "note": "published numbers are pooled over seeds 42/314/2026; hardware Ryzen 5 5625U laptop WSL2, pinned to logical CPU 3, clocks unlocked; source https://github.com/bebuu-998/rattle-vs-blood-vs-rust (README, results.json)"},
        commands={k: WRAP + ["pixel", A(v), A("pixels/data/input-%d.bin" % seed)] for k, v in PIX.items()},
        cwd=".", pin_hint="taskset -c <one cpu>; original used logical CPU 3",
        parity="stdout = sha256 of (intermediate rows + final pixels); wrap.py exits 4 if checksum, 8 MB rows or 8 MB output differ from the reference files",
        timing="internal: wrap.py prints internal_ns=<n> on stderr = last of the program's 31 cumulative clock reads (whole 2-pass sort, as the original). External wall time includes 24 MB of piping plus Python verification, so do not use it.",
        notes="Rattle column not runnable here. Inputs are stand-ins (pure-Python fixtures, same layout and size, different permutation from the author's numpy PCG64 ones). Each binary sorts twice per run (untimed warm-up first), as in the original.")

# ---------------------------------------------------------------- [47] lang-speed-bench
LB = "lang-speed-bench"
def lbcmds(slug, mode, files):
    c = {}
    for lab in ("blood-0.0.19", "blood-0.0.21", "blood-0.0.22", "cpp", "rust"):
        exe = A("%s/build/%s/bench.exe" % (LB, lab))
        c[{"cpp": "cpp-clang18", "rust": "rust-1.100.1"}.get(lab, lab)] = ["env", "BLOOD_THREADS=1", exe, slug, mode] + files
    return c
CORPUS = "dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml".split()
SYN = "source records entropy runs".split()
L = [("raster2d/tiger", "raster2d", "fill", ["tiger.bin"], "raster2d", 28.98, 22.18, 24.69, 29.98, 22.44, "0.76x / 1.00 / 0.89"),
     ("mini-wasm/coremark", "mini-wasm", "run", ["coremark.mw"], "mini-wasm", 100.90, 75.01, 87.47, 92.12, 84.46, "0.74x / 1.00 / 0.86"),
     ("mini-sql/tpch", "mini-sql", "query", ["tpch.sql1"], "mini-sql", 111.38, 92.54, 104.99, 114.05, 99.13, "0.84x / 1.00 / 0.89"),
     ("mini-uv/crates-10k", "mini-uv", "resolve", ["index.json"], "mini-uv", 61.99, 67.76, 61.31, 67.25, 62.04, "1.09x / 1.00 / 1.11"),
     ("cdcl-sat/3col120_5_2", "cdcl-sat", "solve", ["3col120_5_2.cnf"], "cdcl-sat", 238.77, 227.70, 242.99, 245.14, 230.75, "0.96x / 1.00 / 0.94"),
     ("cdcl-sat/3col160_5_6", "cdcl-sat", "solve", ["3col160_5_6.cnf"], "cdcl-sat", 126.37, 119.03, 128.05, 130.42, 122.13, "flagged 'split' by the author: ratio withheld"),
     ("zlib/silesia", "zlib", "inflate", [n + ".gz" for n in CORPUS], "zlib", 1294.20, 1277.82, 1275.24, 1326.29, 1284.69, "0.99x / 1.00 / 1.00"),
     ("zlib/synthetic", "zlib", "inflate", [n + ".gz" for n in SYN], "zlib", 22.41, 22.99, 23.03, 23.44, 22.64, "1.02x / 1.00 / 1.00")]
for name, slug, mode, files, ddir, b, c, r, zs, zf, ratio in L:
    add(item="langbench", workload=name, requires=["langbench"],
        published={"unit": "ms, median of 25 rounds (file command: launch+input+compute+output+exit)",
                   "blood_0.0.21_safe": b, "cpp_clang21_unchecked": c, "rust_1.94.1_safe": r, "zig_safe": zs, "zig_fast": zf,
                   "ratio_vs_cpp_blood/cpp/rust": ratio,
                   "hardware": "EPYC 8 vCPU guest, Ubuntu 24.04.5, Linux 6.18.59, x86-64-v3, CPU 2 pinned, Clang/LLD 21.1.8",
                   "source": "https://github.com/Shomvel/lang-speed-bench README 'Per-case measurements', results/20261224-linux-x86_64-v3-paired-v2/"},
        commands=lbcmds(slug, mode, files), cwd="%s/data/%s" % (LB, "zlib" if slug == "zlib" else slug),
        pin_hint="taskset -c 2 (original: serial commands on CPU 2)",
        parity="stdout sha256 identical across all engines (the original also checked it against an independent oracle: Python gzip / SQLite / RUP proof / integer reference rasteriser; those oracles are not run here)",
        timing="external wall clock of the whole process (that is how the original measured file commands)",
        notes="Rust is 1.100.1 not 1.94.1 (set LB_RUST_PIN=1 for the pinned one); C++ is Clang 18 not 21 and may lack ld.lld/thin LTO (see work/lang-speed-bench/build/cpp/NO_LTO_NO_LLD); original built ONE binary containing all ten workloads, here one with only the slugs in LB_SLUGS. Blood 0.0.21 is the version the author pinned.")

# ---------------------------------------------------------------- [45]/[32] bhexyl
BH = "bhexyl"
HX = [  # name, flags, input, published ms {blood, rust-idiomatic, nostd, upstream}
    ("ascii64 --color=never", ["--color=never"], "ascii64.txt", dict(blood=23.8, rust=15.7, nostd=11.8, upstream=971.5)),
    ("bin64 --color=never", ["--color=never"], "bin64.bin", dict(blood=46.9, rust=20.7, nostd=17.1, upstream=1233.0)),
    ("bin64 --color=always", ["--color=always"], "bin64.bin", dict(blood=116.5, rust=39.7, nostd=47.7, upstream=1909.2)),
    ("ascii64 --color=always", ["--color=always"], "ascii64.txt", dict(blood=87.5, rust=34.3, nostd=52.8, upstream=1401.6)),
    ("zeros256 (squeeze, flags not stated)", [], "zeros256.bin", dict(blood=24.6, rust=7.5, nostd=16.8, upstream=125.7)),
    ("bin16 -g 4 -e --color=always", ["-g", "4", "-e", "--color=always"], "bin16.bin", dict(blood=60.6, rust=54.2)),
    ("bin16 -b binary --color=always", ["-b", "binary", "--color=always"], "bin16.bin", dict(blood=59.8, rust=63.3)),
    ("bin16 --panels=4 --color=always", ["--panels=4", "--color=always"], "bin16.bin", dict(blood=67.8, rust=54.0)),
    ("bin16 --border=ascii --color=always", ["--border=ascii", "--color=always"], "bin16.bin", dict(blood=50.9, rust=55.4)),
    ("bin16 --color-scheme=gradient", ["--color-scheme=gradient"], "bin16.bin", dict(blood=56.1, rust=60.9)),
    ("bin16 --character-table=braille --color=never", ["--character-table=braille", "--color=never"], "bin16.bin", dict(blood=12.4, rust=25.1)),
    ("bin16 --panels=8 -b binary", ["--panels=8", "-b", "binary"], "bin16.bin", dict(blood=47.8, rust=58.6)),
    ("startup 0 B --color=always", ["--color=always"], "empty.bin", dict(blood=0.58, rust=0.69, nostd=0.43, upstream=0.74)),
    ("startup 1 MiB --color=always", ["--color=always"], "bin1m.bin", dict(blood=3.87, rust=3.52, nostd=3.52, upstream=30.7))]
EX = {"blood-0.0.19": A("bhexyl/bin/bhexyl-fast-0.0.19"), "blood-0.0.22": A("bhexyl/bin/bhexyl-fast-0.0.22"),
      "rust-idiomatic": A("bhexyl/bin/hexyl-idiomatic"), "rust-nostd": A("bhexyl/bin/hexyl-nostd")}
for name, flags, inp, pub in HX:
    f = A("bhexyl/input/" + inp)
    add(item="bhexyl", workload="hexyl " + name, requires=["bhexyl"],
        published={"unit": "ms, median, stdout to /dev/null", **{k + "_ms": v for k, v in pub.items()},
                   "hardware": "Ryzen 5 5600X (Zen 3, 6C/12T), Linux, Blood 0.0.19 --opt 3 --lto thin",
                   "source": "https://github.com/sharifhsn/bhexyl README sections 2-4", "input": "not published; seeded stand-in of the stated size"},
        commands={k: [v, *flags, f] for k, v in EX.items()},
        commands_timing={k: [A("../tools/tonull.sh"), v, *flags, f] for k, v in EX.items()},
        cwd=".", pin_hint="taskset -c 2",
        parity="stdout sha256 of `commands` identical across the four engines (the README claims 35/35 SHA matches Blood vs idiomatic Rust)",
        timing="external wall clock using `commands_timing` (stdout discarded, as the original wrote to /dev/null); `commands` only for the hash check",
        notes="The README does not name its timer; threads: idiomatic Rust and Blood both go parallel above 1 MiB.")
add(item="bhexyl", workload="hexyl stdin pipe 16 MiB --color=always", requires=["bhexyl"],
    published={"unit": "ms", "blood_ms": 134.9, "rust_idiomatic_ms": 43.4, "source": "https://github.com/sharifhsn/bhexyl README section 3"},
    commands={k: ["sh", "-c", 'cat "$1" | exec "$0" --color=always', v, A("bhexyl/input/bin16.bin")] for k, v in EX.items()},
    commands_timing={k: ["sh", "-c", 'cat "$1" | exec "$0" --color=always >/dev/null', v, A("bhexyl/input/bin16.bin")] for k, v in EX.items()},
    cwd=".", parity="stdout sha256 identical across engines", timing="external wall clock, commands_timing",
    notes="Pipe writer is cat; original's writer not stated.")
ITER = [("check", "1-line edit check", 123.4, 732.0, ["blood", "check"], ["cargo", "check"]),
        ("build-release", "1-line edit build --release", 480.6, 6724.3, ["blood", "build", "bhexyl.main", "--opt", "3", "--lto", "thin", "-o", "zz.out"], ["cargo", "build", "--release"]),
        ("build-dev", "1-line edit build --dev", 1283.7, 1083.3, ["blood", "build", "bhexyl.main", "-o", "zz.out"], ["cargo", "build"])]
for tag, nm, pb, pr, bcmd, rcmd in ITER:
    cm = {}
    for v in ("0.0.19", "0.0.22"):
        cm["blood-" + v] = ["python3", "-I", A("../tools/edit_cycle.py"), "--src", A("bhexyl/src"), "--file", "render.blood", "--lang", "blood", "--reps", "15", "--",
                            A("../tools/with_blood.sh"), v] + bcmd
    cm["cargo-1.100.1"] = ["python3", "-I", A("../tools/edit_cycle.py"), "--src", A("bhexyl/src/rust-idiomatic"), "--file", "src/engine.rs", "--lang", "rust", "--reps", "15", "--",
                           A("../tools/with_blood.sh"), "0.0.22"] + rcmd
    add(item="bhexyl", workload="compiler iteration: " + nm, requires=["bhexyl"],
        published={"unit": "ms", "blood_ms": pb, "cargo_ms": pr, "source": "https://github.com/sharifhsn/bhexyl README section 6 (edit made in the 'formatting engine'; which line is not stated)"},
        commands=cm, cwd=".", parity="exit code 0 only (stdout is the timing JSON)",
        timing="internal: stdout JSON {median_s, reps_s}; one run of each command is one 'measurement' of 15 edits. Run each command once per round, 30+ rounds.",
        notes="Edit = change the literal in a freshly appended one-line function (zz_edit) on a COPY of the tree; warm state kept; first call untimed. Not the author's edit (unknown).")

# ---------------------------------------------------------------- [28]/[30] sulat B-tree
OPS = [("insert", "insert"), ("hit", "find"), ("miss", "missing"), ("batch", "batch"), ("delete", "delete"), ("scan64", "scan 64")]
ENG = ["rust", "astra", "opus", "neon", "kimi", "deepseek", "m4(MiniMax)", "go"]
NUM = {"insert": [215.7, 206.6, 237.8, 366.3, 590.6, 575.3, 342.2, 219.8], "hit": [131.7, 37.0, 126.4, 296.0, 338.9, 351.5, 278.3, 93.2],
       "miss": [66.2, 24.5, 85.5, 369.8, 360.5, 303.1, 244.3, 78.9], "batch": [78.9, 29.8, 68.1, 226.6, 401.1, 375.9, 296.7, 59.4],
       "delete": [225.2, 198.6, 228.5, 409.7, 436.5, 760.6, 298.3, 235.7], "scan64": [849.0, 423.8, 490.6, 754.3, 456.8, 1029.7, 523.4, 641.5]}
TXT = {"insert": [610.6, 264.2, 411.1, 875.1, 981.5, 534.5, 1648.7, 462.7], "hit": [650.9, 167.4, 362.7, 1166.2, 702.8, 356.7, 1217.7, 598.5],
       "miss": [249.2, 145.5, 196.5, 664.7, 708.3, 348.9, 1003.2, 180.3], "batch": [217.1, 107.8, 152.4, 904.5, 746.7, 388.4, 1111.5, 161.0],
       "delete": [749.9, 361.2, 452.1, 1455.9, 793.5, 745.7, 1239.6, 484.0], "scan64": [1914.2, 600.0, 841.6, 3783.9, 899.8, 964.7, 1354.9, 1307.3]}
URL = {"insert": [549.0, 422.4, 661.6, 826.1, 1586.1], "hit": [704.8, 363.7, 683.2, 1057.1, 1339.8], "miss": [339.3, 182.5, 371.1, 702.9, 1135.5],
       "batch": [222.0, 165.6, 470.9, 767.5, 1106.5], "delete": [783.7, 430.2, 657.5, 1481.7, 1078.7], "scan64": [2261.8, 1040.8, 5902.1, 4221.0, 1713.9]}
URL_ENG = ["rust", "opus", "astra", "neon", "m4(MiniMax)"]   # column order in the article's web-address table
def bt(kind, op, table, engines, tag, rustexe, urlsuffix=""):
    pub = {"unit": "ns/op, median of 7 rounds (5 for web-address keys)", **dict(zip(engines, table[op])),
           "hardware": "cloud VM 4 cores 16 GB Ubuntu 24 (CPU not stated); Blood 0.0.19", "source": "https://news.sulat.com/2026/12/23/blood-compiler/ ('Every B-tree result, test by test')"}
    cm = {"rust-original-1.100.1": WRAP + ["csv", A("btree/bin/" + rustexe), "-kind", kind, "-op", op]}
    for m in ("astra", "opus"): cm["rust-twin-" + m] = WRAP + ["csv", A("btree/bin/rust-twin-" + m), "-kind", kind, "-op", op] if not urlsuffix else None
    if urlsuffix: cm = {k: v for k, v in cm.items() if v}
    for v in ("0.0.19", "0.0.22"):
        for m in ("astra", "opus", "neon", "m4", "kimi", "deepseek"):
            cm["blood-%s-%s" % (v, m)] = WRAP + ["csv", A("btree/bin/blood-%s-%s%s" % (v, m, urlsuffix)), "-kind", kind, "-op", op]
    cm = {k: v for k, v in cm.items() if v}
    add(item="btree", workload="%s/%s/%s" % (tag, "uint64" if kind == "uint64" else "string", op), requires=["btree"] + (["btree (BTREE_MESSY=1)"] if urlsuffix else []),
        published=pub, commands=cm, cwd=".", pin_hint="taskset -c <one cpu>",
        parity="stdout from wrap.py = kind,mode,op,threads,n,ops,CHECKSUM,NA (language and ns/op removed); all engines must print the same checksum (kimi and deepseek are KNOWN to differ on web-address keys: the article's finding)",
        timing="internal: wrap.py prints internal_ns_per_op=<x> on stderr (the program times only the operation, 1,048,576 ops, setup excluded). Do not use external time: it includes building the 1M-key tree.",
        notes="'rust-original' is the bbtree crate (pinned commit 6b74e04) behind the zip's messy-keys driver, NOT the article's bench/reference.rs (absent from the zip). Ports are single AI attempts; opus port uses mmap via FFI and its Rust twin uses unsafe/asm.")
for op, _ in OPS:
    bt("uint64", op, NUM, ENG, "btree/benchmark-keys", "rust-ref-tenant")
for op, _ in OPS:
    bt("string", op, TXT, ENG, "btree/benchmark-keys", "rust-ref-tenant")
for op, _ in OPS:
    bt("string", op, URL, URL_ENG, "btree/web-address-keys", "rust-ref-url", "-url")
add(item="btree", workload="btree/summary-headline", requires=[], commands={}, cwd=".",
    published={"speed_vs_rust_original_numbers_text": {"astra": [1.98, 2.43], "opus_5.6": [1.06, 1.62], "minimax_m4": [0.55, 0.45], "gemini_neon": [0.46, 0.46], "kimi_k3.1": [0.41, 0.70], "deepseek_v4.1": [0.34, 1.09]},
               "same_design_rust_twin_speedup_over_original": {"opus": {"blood": 1.3, "rust": 1.4}, "astra": {"blood": 2.2, "rust": 2.7}},
               "astra_blood_vs_twin": "Blood about 15% faster on numbers; Rust 1.8x faster on text",
               "go_port_vs_original": "about 1.2x faster on average",
               "web_address_average_vs_rust": {"opus": 1.71, "astra": 0.74, "neon": 0.51, "minimax": 0.47}},
    parity="n/a", timing="derive: geometric mean of rust_ns/engine_ns over the 6 ops per key kind, from the per-op workloads above", notes="Aggregation method is not stated by the author; 'average speed' assumed geometric mean: not confirmed.")
for m, pc, pr, pb, prb in (("opus", 0.03, 0.15, 2.01, 6.12), ("astra", 0.03, 0.14, 2.41, 6.40)):
    for tag, kind, pbl, prs, bcmd, rcmd in (("check", "check", pc, pr, ["blood", "check"], ["cargo", "check"]),
                                            ("build", "build", pb, prb, ["blood", "build", "--release", "-o", "zz.out"], ["cargo", "build", "--release"])):
        cm = {}
        for v in ("0.0.19", "0.0.22"):
            cm["blood-" + v] = ["python3", "-I", A("../tools/edit_cycle.py"), "--src", A("btree/p-%s-%s" % (v, m)), "--file", "main.blood", "--lang", "blood", "--reps", "7", "--", A("../tools/with_blood.sh"), v] + bcmd
        cm["cargo-1.100.1"] = ["python3", "-I", A("../tools/edit_cycle.py"), "--src", A("btree/zip/blood-benchmarks/rust-twins/" + m), "--file", "src/main.rs", "--lang", "rust", "--reps", "7", "--", A("../tools/with_blood.sh"), "0.0.22"] + rcmd
        add(item="btree", workload="btree/one-line-edit-%s/%s" % (kind, m), requires=["btree"],
            published={"unit": "s, middle of seven edits", "blood_s": pbl, "rust_twin_s": prs, "rust_profile": "check; build = cargo --release fat LTO 1 CGU target-cpu=x86-64-v3 (twin's .cargo/config.toml)",
                       "source": "https://news.sulat.com/2026/12/23/blood-compiler/ ('Build and check times'); edited file and edit not stated"},
            commands=cm, cwd=".", parity="exit code 0 only", timing="internal: stdout JSON median_s of 7 edits (the author used 'middle of seven edits' = median)",
            notes="Not the author's edit. Cold first call untimed. Rust twin crate is cargo build in a copy under the zip folder.")

# ---------------------------------------------------------------- [6]/[51] wasm size and speed
sz = lambda v, p: "blood-%s-%s=%s" % (v, p, A("wasm/out/blood-%s-%s.wasm" % (v, p)))
add(item="wasm", workload="wasm/size six kernels (opt 3 vs opt z)", requires=["wasm", "wasm-clang"],
    published={"unit": "bytes", "default_speed_build": {"blood_raw": 228558, "rust_raw": 255238, "blood_gzip": 70195, "rust_gzip": 95585},
               "size_build_opt_z": {"blood_raw": 154361, "rust_raw": 200803, "blood_gzip": 56040, "rust_gzip": 74777},
               "size_build_plus_wasm_opt_Oz": {"blood_raw": 140377, "rust_raw": 175300, "blood_gzip": 52093, "rust_gzip": 71464, "reproduced_here": "NO: Binaryen 132 not fetched"},
               "claim": "Blood 25% to 27% smaller after gzip; 1.36x headline", "measured": "2026-12-22, Blood 0.0.18 (no tag exists; 0.0.19 is the nearest), Rust 1.100.1, Apple gzip 487.0.1 on macOS, clang-23",
               "source": "https://github.com/anomalyco/blood/blob/main/bench/wasm/README.md#size"},
    commands={"sizes": ["python3", "-I", A("../tools/size_report.py"), sz("0.0.19", "speed"), sz("0.0.19", "size"), sz("0.0.22", "speed"), sz("0.0.22", "size"),
                        "rust-speed=" + A("wasm/out/rust-speed.wasm"), "rust-size=" + A("wasm/out/rust-size.wasm")]},
    cwd=".", parity="deterministic JSON of sizes: compare directly; rerun twice to confirm byte-identical builds", timing="none (sizes)",
    notes="Blood side compiled with clang 19.1.1 (not clang-23) so code size may differ. Rust 1.100.1 matches. Rust build uses repo Cargo.lock and the repo's .cargo/config.toml (+simd128). Sizes are of the exact files the sizes README measured only if the whole six-kernel module builds on 0.0.19/0.0.22: check setup BUILD_LOG.")
add(item="wasm", workload="wasm/speed duel (optional, needs node)", requires=["wasm", "wasm-clang", "node"],
    published={"claim": "none: README says 'Speed numbers are left out until they are measured again'"},
    commands={"node-v8-0.0.22": [A("tools/node-v26.14.0-linux-x64/bin/node"), A("wasm/blood-src-0.0.22/bench/wasm/run.mjs"), "--blood", A("wasm/out/blood-0.0.22-speed.wasm"), "--rust", A("wasm/out/rust-speed.wasm")]},
    cwd="wasm/blood-src-0.0.22/bench/wasm", parity="run.mjs refuses to print unless all 11 gates pass (checksums, no imports, ABBA, liveness); exit code 0", timing="internal: run.mjs writes out/wasm-duel-node-v8.json and its own ABBA timing; do not wrap",
    notes="Run once, reading its JSON; no published number to compare. Bun (the author's other runtime) not available.")

# ---------------------------------------------------------------- [53] blood-lab
BL = {"blood-0.0.19": "simbench-0.0.19", "blood-0.0.21": "simbench-0.0.21", "blood-0.0.22": "simbench-0.0.22", "rust-1.100.1-default": "simrs-default", "rust-1.100.1-overflow-checks": "simrs-overflow"}
add(item="bloodlab", workload="replay-verify 98 s game x1000", requires=["bloodlab"],
    published={"unit": "ms per replay, median of 7 rounds of 1,000 repeats, target x86-64-v3", "blood_0.0.20_ms": 3.95, "rust_overflow_checks_yes_ms": 3.98, "rust_default_ms": 4.55,
               "hardware": "not stated", "source": "https://github.com/lucaswilliameufrasio/blood-lab README 'Medicoes' (Rust 1.100.1)"},
    commands={k: WRAP + ["simbench", A("bloodlab/bin/" + v), A("bloodlab/src/bench/partida.bin"), "2219885267", "1000"] for k, v in BL.items()},
    cwd=".", pin_hint="taskset -c <one cpu>", parity="stdout = 'sum=<N>' (score+ticks summed over 1000 replays): must match across engines",
    timing="internal: wrap.py prints internal_ns= (the program's own mean per replay, resolution 1 microsecond so ~0.03% of 3.95 ms); external wall time of the 1000 repeats is also usable",
    notes="The seed 2219885267 is the content of bench/partida.seed. Blood build flags not stated: --release assumed. Repo targets Blood 0.0.21 syntax; 0.0.19 may not compile it.")
add(item="bloodlab", workload="game wasm size", requires=["bloodlab", "wasm-clang"],
    published={"unit": "bytes", "blood_raw": "7.8 KB", "blood_gzip": "3.4 KB", "rust_std_raw": "21.9 KB", "rust_std_gzip": "9.7 KB", "source": "same README, 'WASM' table; Blood 0.0.20"},
    commands={"sizes": ["python3", "-I", A("../tools/size_report.py")] + ["blood-%s=%s" % (v, A("bloodlab/bin/game-%s.wasm" % v)) for v in ("0.0.19", "0.0.21", "0.0.22")] + ["rust-std=" + A("bloodlab/bin/simrs.wasm")]},
    cwd=".", parity="deterministic JSON", timing="none (sizes)", notes="Rust file is the bench crate's cdylib (replay only), the author's 'Rust (com std)'; whether it is the same crate/flags is not confirmed.")

# ---------------------------------------------------------------- [66] receipts
for n, cold, inc in ((500, 0.2338, 0.0560), (2000, 0.2751, 0.1112)):
    add(item="receipts", workload="incremental check %d functions" % n, requires=["receipts"],
        published={"unit": "s, median of 3", "cold_full_check": cold, "warm_incremental_check": inc, "speedup": 4.2 if n == 500 else 2.5,
                   "hardware": "macOS 26.6.2 arm64, Blood 0.0.20", "source": "https://github.com/Folch/blood-receipts receipts/001-incremental-check-latency.md"},
        commands={"blood-" + v + "-r%d" % r: [A("../tools/receipts_run.sh"), v, str(n), str(r)] for v in ("0.0.19", "0.0.22") for r in (3, 11)},
        cwd=".", parity="exit code 0 only (stdout is JSON of the timings)", timing="internal: stdout JSON full_check_cold_s (median) and incremental_check_warm_s (median); r3 = the author's protocol, r11 = more repetitions",
        notes="Fresh synthetic project per call (the author's script cannot be re-run on the same folder). The first incremental rep is near-cold by the author's own note.")

json.dump({"_path_rule": "an argv element or cwd starting with '@' is relative to ./work/ (replace '@x' by <abs work>/x); cwd without '@' is also relative to ./work/. '@../tools/...' is this folder's tools/. wrap.py writes timings to stderr as internal_ns= / internal_ns_per_op= lines.",
           "cases": cases}, open(os.path.join(os.path.dirname(__file__), "..", "cases.json"), "w"), indent=1)
print(len(cases), "entries")

#!/usr/bin/env python3
"""Writes cases.json from the two receipts (vendor/blood-benchmarks/results/v0.0.17/{cli-suite,film-cli6}.json).

Published commands are taken from the receipts' own command lines; extra, fairer rival commands are added
by name (see PLAN.md). Run from experiments/cli:  python3 -I make_cases.py [RECEIPT_DIR] > cases.json
"""
import json, re, shlex, sys, os

REC = sys.argv[1] if len(sys.argv) > 1 else "../../vendor/blood-benchmarks/results/v0.0.17"
VERS = ["0.0.19", "0.0.22"]
cli = json.load(open(f"{REC}/cli-suite.json")); c6 = json.load(open(f"{REC}/film-cli6.json"))

RIVAL_BIN = {"<sys-bin>/rg": "bin/rival/rg-14.1.0", "/bin/rg": "bin/rival/rg-14.1.0", "<cargo-bin>/rg": "bin/rival/rg-16.0.0",
             "<cargo-bin>/jaq": "bin/rival/jaq-3.2.0", "<cargo-bin>/sd": "bin/rival/sd-1.0.0"}
NAME = {"rg": "rg-14.1.0", "gnu-grep": "grep", "gnu-grep-F": "grep-F", "gnu-sort-S50": "sort-S50", "gnu-sed": "sed",
        "gnu-diff": "diff", "jq-1.7": "jq"}
PREF = {"bgrep": "rg-16.0.0", "bjq": "jq", "bsort": "sort-S50", "bawk": "mawk", "bsed": "sed", "bdiff": "diff"}   # main published rival of a row

def argv_of(cmd, blood_version=None):
    t = shlex.split(cmd)
    if t[:1] == ["taskset"]: t = t[3:]
    p = t[0]; rest = []
    for x in t[1:]:
        x = x.replace("<corpus>/", "@corpus/")
        rest.append(x)
    if p.startswith(("<bench-bin>/", "<blood-bin>/")):
        p = f"bin/blood-{blood_version}/" + p.split("/", 1)[1]
    elif p in RIVAL_BIN: p = RIVAL_BIN[p]
    else: p = os.path.basename(p)     # <sys-bin>/sed, /bin/mawk ... -> bare name
    return [p] + rest

def at(argv):   # program as an "@" path when it has a directory part (needed inside wrappers)
    return [("@" + argv[0]) if "/" in argv[0] else argv[0]] + argv[1:]

def wrap(kind, argv, extra=()):
    return [f"tools/{kind}.sh", *extra, *at(argv)]

def rg_variants(argv, one_thread):
    """The same rg command line with the other builds of ripgrep 16.0.0 (and 14.1.0 / 16.0.0 default)."""
    out = {}
    for nm in ["rg-16.0.0", "rg-16.0.0-lto", "rg-16.0.0-lto-native", "rg-16.0.0-musl"]:
        a = [f"bin/rival/{nm}", "--no-config"] + [x for x in argv[1:] if x != "--no-config"]
        out[nm] = a
    return out

def main():
    cases = []
    def add(**kw): cases.append(kw)

    def fill(tool, cands_b, cands_r, sorted_check, pin, expect, pub_blood, pub_rivals, rival_main, notes, wl, suite, receipt, threads,
             stdin=None, normdiff=False, extra=None, extra_env=None, sha=None):
        """cands_b: Blood argv template (version placeholder in argv0 handled by caller); cands_r: {name: argv}"""
        cmds = {}
        for v in VERS:
            cmds[f"blood-{v}"] = [x.replace("{v}", v) for x in cands_b]
        cmds.update(cands_r)
        if extra: cmds.update(extra)
        if stdin:
            cmds = {n: ["tools/stdin.sh", stdin] + at(a) for n, a in cmds.items()}
        case = {"suite": suite, "workload": wl, "env": {"LC_ALL": "C", "RIPGREP_CONFIG_PATH": "", **(extra_env or {})}, "cwd": ".", "expect_exit_code": expect,
                "vendor_threads": threads, "vendor_pin": pin, "receipt": receipt,
                "published_blood_ms": pub_blood, "published_rival_ms": pub_rivals[rival_main],
                "published_ratio": round(pub_rivals[rival_main] / pub_blood, 3) if pub_blood else None,
                "published_rival_variant": rival_main,
                "published_other": {k: v for k, v in pub_rivals.items() if k != rival_main}, "notes": notes}
        if sha: case["expected_stdout_sha256"] = sha
        raw = {n: (a if not (stdin and False) else a) for n, a in cmds.items()}
        if sorted_check or normdiff:
            kind = "normdiff" if normdiff else "sorted"
            chk = {}
            for n, a in cmds.items():
                if stdin: chk[n] = a    # stdin rows are never sort-verified
                else: chk[n] = wrap(kind, a)
            case["commands"] = chk; case["commands_timing"] = cmds
        else:
            case["commands"] = cmds
        add(**case)

    # ------------------------------------------------------------------ cli-suite.json (the 24 workloads)
    V17 = "results/v0.0.17/cli-suite.json"
    for t in cli["tools"]:
        for w in t["workloads"]:
            cs = {c["name"]: c for c in w["candidates"]}
            blood = next(c for c in w["candidates"] if c["role"] == "blood")
            pubs = {NAME.get(c["name"], c["name"]): c["median_ms"] for c in w["candidates"] if c["role"] == "rival"}
            bargv = argv_of(blood["command"], "{v}")
            rivals = {}
            for c in w["candidates"]:
                if c["role"] == "rival": rivals[NAME.get(c["name"], c["name"])] = argv_of(c["command"])
            tool, wid = t["tool"], w["id"]
            exp = 1 if tool == "bdiff" else 0
            extra = {}
            notes = ("Vendor receipt: whole process, `taskset -c 2` on both sides (so one core even for tools that start worker threads), "
                     "stdout drained through a pipe, LC_ALL=C, 3 warm-up + 10 ABBA runs, 8-vCPU EPYC 9554P VM. Ours: harness pins one core too.")
            if tool == "bgrep":
                for nm, a in rg_variants(rivals["rg-14.1.0"], True).items():
                    extra[nm] = a
                extra["blood-0.0.22-j1"] = [x.replace("{v}", "0.0.22") for x in bargv[:1]] + ["-j1"] + bargv[1:]
                extra["blood-0.0.19-j1"] = [x.replace("{v}", "0.0.19") for x in bargv[:1]] + ["-j1"] + bargv[1:]
                if wid == "log_count":
                    extra["grep"] = ["grep", "-c", "ERROR", "@corpus/log50m.txt"]
                    notes += " bgrep may use up to 4 pread workers on one file; the rg command runs one thread on a single file. `-j1` variants are the matched-thread version."
                if wid == "tree_count":
                    extra["rg-14.1.0-nosort"] = [x for x in rivals["rg-14.1.0"] if x not in ("--sort", "path")]
                    notes += (" `--sort path` makes rg single-threaded and bgrep multi-threaded (up to 16 workers); the rg-14.1.0-nosort row drops it "
                              "(unordered output, so its stdout hash differs: compare sorted).")
            if tool == "bjq" and "jaq" not in rivals: extra["jaq-3.2.0"] = ["bin/rival/jaq-3.2.0"] + rivals["jq"][1:]
            if tool == "bsort": extra["sort-S50"] = [rivals["sort"][0], rivals["sort"][1], "-S", "50%"] + rivals["sort"][2:]
            if tool == "bwc" and wid == "log_lines": notes += " bwc -l stripes the 50 MB file over up to 4 workers; pinned to one core here and in the vendor run."
            if tool == "bwc" and wid == "log_chars": notes += " Sub-millisecond row (bwc -m uses fstat in the C locale); dominated by process start."
            if tool == "bdu": notes += " bdu runs `-j 1` (one thread); GNU du >= 9.2 reports 0 apparent bytes for directories under -b/-sb."
            if tool == "bdiff": notes += " Both exit 1 (files differ)."
            sortv = bool(w.get("verify_sort")) or (tool == "bdu" and wid == "tree_b_1t") or (tool == "bgrep" and wid == "tree_count")
            fill(tool, bargv, rivals, sortv, "core 2", exp, blood["median_ms"], pubs, "rg-14.1.0" if tool == "bgrep" else (PREF[tool] if PREF.get(tool) in pubs else next(iter(pubs))),
                 notes, f"{tool}/{wid}", "cli", V17, "1 core (pinned)", extra=extra, sha=None if (tool in ("bwc", "bdu", "bhash") or wid == "tree_count") else w["parity"].get("baseline_sha256"))

    # ------------------------------------------------------------------ cli-suite.json supplemental bgrep (18 runs; carries the home page rows)
    for w in cli["supplemental_bgrep"]["workloads"]:
        cs = w["candidates"]
        blood = next(c for c in cs if c["name"] == "bgrep")
        bargv = argv_of(blood["command"], "{v}")
        rivals, pubs = {}, {}
        for c in cs:
            if c["name"] == "bgrep": continue
            n = NAME.get(c["name"], c["name"])
            a = argv_of(c["command"]); rivals[n] = a; pubs[n] = c["median_ms"]
        mt = w["threads"] == "mt"
        extra = {}
        for nm, a in rg_variants(rivals["rg-14.1.0"], not mt).items():
            extra[nm] = [a[0]] + [x for x in a[1:] if not (not mt and False)]
        if mt:
            extra["blood-0.0.22-j1"] = [bargv[0].replace("{v}", "0.0.22"), "-j1"] + bargv[1:]
            extra["blood-0.0.19-j1"] = [bargv[0].replace("{v}", "0.0.19"), "-j1"] + bargv[1:]
            extra["rg-14.1.0-j1"] = [rivals["rg-14.1.0"][0], "-j1", "--no-config"] + rivals["rg-14.1.0"][1:]
        else:
            # 1T rows: rg already has -j1; add --no-config to the rg 16 builds only (done above)
            pass
        note = (f"Vendor receipt (supplemental bbench run inside cli-suite.json): {'UNPINNED, default threads on an 8-vCPU VM' if mt else '`taskset -c 2`, one thread (-j1)'}, "
                f"output mode {w['output_mode']}, pattern {w['pattern']!r}, target {w['target']}. ")
        if w["output_mode"] == "null":
            note += ("Vendor wrote stdout to /dev/null; our harness always uses a pipe, so GNU grep -c is NOT short-circuited here "
                     "(published GNU grep 1.3 ms is the /dev/null shortcut, not a real scan). ")
        if w["target"] == "compiler":
            note += ("`compiler` is Blood's own compiler/ source tree: the receipt used v0.0.17 (2,016 files, 68,272,324 B, not public); "
                     "ours is v0.0.19's (2,113 files, 79,887,877 B), so match counts and times differ. ")
        if "regex" in w["category"] or "pr10816" in w["category"]: note += "Regex pattern: bgrep uses its own DFA; GNU grep -E and rg use their engines. "
        if w["id"] == "corpus_tree_count_mt_nosort": note += "HOME PAGE ROW: 'whole folder count 14.1 vs 21.0 ms'. "
        if w["id"] == "corpus_log_regex_1t_pipe": note += "HOME PAGE ROW: '50 MB log regex 36.3 vs 86.2 ms' (2.37x). "
        if w["id"] == "compiler_pub_fn_1t_pipe": note += "HOME PAGE ROW: 'source code words 34.8 vs 72.7 ms'. "
        if w["id"] == "corpus_tree_count_sorted_mt": note += "rg `--sort path` runs one thread while bgrep uses many; rg-14.1.0-nosort drops it. "
        if w["id"] == "corpus_tree_count_sorted_mt":
            extra["rg-14.1.0-nosort"] = [x for x in rivals["rg-14.1.0"] if x not in ("--sort", "path")]
        sortv = bool(w["verify_sort"]) or w["id"] == "corpus_tree_count_sorted_mt"
        fill("bgrep", bargv, rivals, sortv, "none" if mt else "core 2", 0, blood["median_ms"], pubs, "rg-14.1.0", note,
             "bgrep-supp/" + w["id"], "cli", "results/v0.0.17/cli-suite.json (supplemental_bgrep)", "many (unpinned)" if mt else "1 core (pinned)",
             extra=extra)

    # ------------------------------------------------------------------ film-cli6.json
    V6 = "results/v0.0.17/film-cli6.json"
    for w in c6["workloads"]:
        rs = w["bbench"]["results"]
        bl = rs[0]; assert bl["name"] in ("bgrep", "bjq", "bsort", "bawk", "bsed", "bdiff"), bl["name"]
        bargv = argv_of(bl["command"], "{v}")
        rivals, pubs = {}, {}
        for r in rs[1:]:
            n = NAME.get(r["name"], r["name"])
            rivals[n] = argv_of(r["command"]); pubs[n] = round(r["stats"]["median_s"] * 1000, 3)
        stdin = "@corpus/" + w["corpus"] if w["input_mode"] == "stdin" else None
        main_r = PREF.get(bl["name"], "") if PREF.get(bl["name"], "") in pubs else next(iter(pubs))
        extra = {}
        if bl["name"] == "bgrep":
            for nm, a in rg_variants(rivals["rg-16.0.0"], True).items():
                if nm not in rivals: extra[nm] = a
        if bl["name"] == "bsed" and "sd" in str(rivals): pass
        if bl["name"] == "bsort": pass
        note = ("film-cli6 receipt: strict 1T (`bgrep -j 1`, `rg -j 1 --no-config`, `bsort --parallel=1`, `sort --parallel=1 -S 50%`), `taskset -c 2` on the "
                "child, bbench unpinned, output drained through a pipe, LC_ALL=C. rg-16.0.0 there is a cargo build with RUSTFLAGS -C target-cpu=x86-64-v3 and "
                "ripgrep's default release profile (no LTO); rg-14.1.0 is Ubuntu's package. ")
        if w["input_mode"] == "stdin": note += "Input is standard input (tools/stdin.sh redirects the file; one extra sh process in every candidate). "
        if "git" in w["id"]: note += ("Parity in the receipt is a SHA-256 over normalized hunks (git's header and function-name suffix stripped): "
                                      "`commands` here are wrapped with tools/normdiff.sh for the one-off check, timing uses the raw commands. ")
        if w["id"].startswith("bdiff"): note += "All commands exit 1 (files differ)."
        if w["id"].startswith("bsed_log_sub_error") or w["id"].startswith("bsed_log_sub_info"):
            note += "mawk row is `gsub` on every line, not a fixed-string replace. "
        fill(bl["name"], bargv, rivals, False, "core 2", w["expect_rc"], round(bl["stats"]["median_s"] * 1000, 3), pubs, main_r, note,
             w["id"], "cli6", V6, "1 core (pinned, strict 1T)", stdin=stdin, normdiff="git" in w["id"], extra=extra,
             sha=None if "git" in w["id"] else w["parity"].get("baseline_sha256"))
    json.dump({"cases": cases}, sys.stdout, indent=1)

main()

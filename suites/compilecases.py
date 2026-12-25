#!/usr/bin/env python3
"""Runs the cases that time a compiler and print JSON themselves (one-line edits, cold and warm
checks). Not pinned. Each command runs ROUNDS times, in turn, and its reported medians are kept.
usage: compilecases.py CASES.json WORKDIR OUT.json ROUNDS
"""
import json, os, statistics as st, subprocess, sys, time
cases, work, out, rounds = json.load(open(sys.argv[1]))["cases"], os.path.abspath(sys.argv[2]), sys.argv[3], int(sys.argv[4])
at = lambda p: os.path.normpath(os.path.join(work, p[1:])) if p.startswith("@") else p
done = {}
for c in cases:
    if not c.get("timing", "").startswith("internal: stdout JSON"): continue
    key, got, failed = c["item"] + " | " + c["workload"], {}, {}
    for r in range(rounds):
        names = list(c["commands"]); k = r % len(names)
        for n in names[k:] + names[:k]:
            if n in failed: continue
            p = subprocess.run([at(x) for x in c["commands"][n]], cwd=os.path.join(work, (c.get("cwd") or ".").lstrip("@")), capture_output=True, text=True)
            try:
                assert p.returncode == 0
                d = json.loads(p.stdout[p.stdout.index("{"):])
            except (AssertionError, ValueError): failed[n] = (p.returncode, (p.stderr or p.stdout)[-300:]); continue
            for f in ("median_s", "full_check_cold_s", "incremental_check_warm_s"):
                if isinstance(d.get(f), (int, float)): got.setdefault(n, {}).setdefault(f, []).append(d[f])
    print(f"\n{key}   load {os.getloadavg()[0]:.2f}")
    for n, fs in got.items():
        print(f"  {n:<30}" + "   ".join(f"{f} {st.median(v) * 1000:8.1f} ms ({min(v) * 1000:.1f}-{max(v) * 1000:.1f})" for f, v in fs.items()))
    for n, e in failed.items(): print(f"  {n:<30}FAILED {e}")
    done[key] = {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": got, "failed": failed, "published": c.get("published")}
    json.dump(done, open(out, "w"), indent=1)

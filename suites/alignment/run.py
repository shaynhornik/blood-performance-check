#!/usr/bin/env python3
"""Runs the three programs over every pairing of starting places, in interleaved processes.

The placing allocator (../place/place.so) puts both arrays at the start of a page, so a start of
s floats is an address of 4*s mod 64. Run on the desktop.

usage: run.py PROCESSES CPU OUT.json [size-name ...]
"""
import json, os, subprocess, sys, time
here = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, LD_PRELOAD=os.path.join(here, "../place/bin/place.so"), PLACE_OFF="0")
ENGINES = {"C": "dot_c", "Rust": "dot_rust", "Blood-0.0.19": "dot_blood_0.0.19", "Blood-0.0.22": "dot_blood_0.0.22"}
# name: kernel, floats, passes per timing, rounds inside a process, extra start for b
CASES = {
    "dot-L1": ("dot", 2048, 1000, 3, 0),            # 2 x 8 KB
    "dot-L2": ("dot", 32768, 50, 3, 0),             # 2 x 128 KB
    "dot-L3": ("dot", 1048576, 2, 2, 0),            # 2 x 4 MB
    "dot-mem": ("dot", 16777216, 1, 1, 0),          # 2 x 64 MB
    "mv-L1": ("mv", 288 * 16, 500, 3, 0),           # 18 KB of rows, one 1.1 KB vector
    "mv-L2": ("mv", 288 * 256, 30, 3, 0),           # 288 KB
    "mv-L3": ("mv", 288 * 8192, 1, 2, 0),           # 9 MB
    "mv-L3b": ("mv", 288 * 14472, 1, 2, 0),         # 15.9 MB, the size of the inference model
    "mv-mem": ("mv", 288 * 131072, 1, 1, 0),        # 144 MB
    "dot-L1-shift": ("dot", 2048, 1000, 3, 512),    # b half a page on: do shared page offsets matter?
    "mv-L3-shift": ("mv", 288 * 8192, 1, 2, 512),
}
procs, cpu, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
assert os.path.exists(ENV["LD_PRELOAD"]), "build ../place first"
names = sys.argv[4:] or list(CASES)
got = {c: {e: [] for e in ENGINES} for c in names}
sums, order = {}, list(ENGINES)
began = time.time()
for p in range(procs):
    for c in names:
        for e in order[p % len(order):] + order[:p % len(order)]:
            r = subprocess.run(["taskset", "-c", cpu, os.path.join(here, "bin", ENGINES[e])] + [str(v) for v in CASES[c]],
                               capture_output=True, text=True, env=ENV, check=True).stdout.split("\n")
            assert r[0] in ("base 0 0", "base ? ?"), r[0]
            total = [l for l in r if l.startswith("sum")][0]
            assert sums.setdefault(c, total) == total, f"{c} {e}: results differ"
            for l in r[1:]:
                f = l.split()
                if len(f) == 4: got[c][e].append([p] + [int(x) for x in f])    # process, round, start a, start b, ns
    print(f"process {p + 1}/{procs} done, {time.time() - began:.0f} s", flush=True)
json.dump({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "processes": procs, "cpu": cpu, "cases": {c: CASES[c] for c in names}, "samples": got}, open(out, "w"))

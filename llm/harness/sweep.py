#!/usr/bin/env python3
"""Runs every engine with its buffers starting 0 to 15 floats into their blocks, and prints the
median speed for each start. With MALLOC_MMAP_THRESHOLD_=1024 every buffer is its own mapping,
so all of them start the same distance past a 64-byte boundary.

usage: sweep.py MODEL STEPS ROUNDS CPU name=binary ...
"""
import os, statistics, subprocess, sys

model, steps, rounds, cpu = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
engines = [a.split("=", 1) for a in sys.argv[5:]]
env = dict(os.environ, MALLOC_MMAP_THRESHOLD_="1024")
got = {(n, s): [] for n, _ in engines for s in range(16)}
reference = None
for r in range(rounds):
    for s in range(16):
        for n, b in engines[r % len(engines):] + engines[:r % len(engines)]:
            out = subprocess.run(["taskset", "-c", cpu, b, model, steps, str(s)], capture_output=True, text=True, env=env, check=True).stdout.strip().split("\n")
            reference = reference or out[0]
            assert out[0] == reference, f"{n} start {s}: tokens differ"
            got[(n, s)].append(float(out[1].split()[1]))
print(f"{os.path.basename(model)} steps {steps} rounds {rounds}: median tok/s by where buffers start (floats into the block)")
print("start " + "".join(f"{n:>15}" for n, _ in engines))
for s in range(16):
    print(f"{s:>5} " + "".join(f"{statistics.median(got[(n, s)]):>15.1f}" for n, _ in engines))
for n, _ in engines:
    med = [statistics.median(got[(n, s)]) for s in range(16)]
    print(f"{n}: best {max(med):.1f} at start {med.index(max(med))}, worst {min(med):.1f} at start {med.index(min(med))}, worst is {100 * (min(med) / max(med) - 1):+.1f}%")

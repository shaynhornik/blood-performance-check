#!/usr/bin/env python3
"""Interleaved phase timings from the "phases" builds, every buffer on a 64-byte boundary.
usage: phases.py MODEL STEPS ROUNDS CPU OUT.json name=binary ..."""
import json, os, random, statistics as st, subprocess, sys
model, steps, rounds, cpu, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
eng = [a.split("=", 1) for a in sys.argv[6:]]
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../suites/place/bin/place.so"); assert os.path.exists(P)
env = dict(os.environ, LD_PRELOAD=P, PLACE_OFF="0")
got = {n: [] for n, _ in eng}; ref = None
for r in range(rounds + 1):
    k = r % len(eng)
    for n, b in eng[k:] + eng[:k]:
        o = subprocess.run(["taskset", "-c", cpu, b, model, steps, "0"], capture_output=True, text=True, env=env, check=True).stdout.strip().split("\n")
        ref = ref or o[0]; assert o[0] == ref, n
        f = o[-1].split(); total = float(o[1].split()[3])
        if r: got[n].append([float(f[2]) / 1e6, float(f[4]) / 1e6, float(f[6]) / 1e6, total / 1e6])
rng = random.Random(1)
def ci(a, b):
    v = sorted(st.median(rng.choices(a, k=len(a))) / st.median(rng.choices(b, k=len(b))) - 1 for _ in range(4000)); return v[100] * 100, v[3900] * 100
print(f"{os.path.basename(model)} steps {steps} rounds {rounds}: median ms, and change against {eng[0][0]} with 95% interval")
base = got[eng[0][0]]
for n, _ in eng:
    line = f"{n:<22}"
    for i, name in enumerate(("matrix", "attention", "rest", "total")):
        a, b = [x[i] for x in got[n]], [x[i] for x in base]; lo, hi = ci(a, b)
        line += f"{name} {st.median(a):7.2f} ({(st.median(a) / st.median(b) - 1) * 100:+5.1f}% {lo:+.0f}..{hi:+.0f})  "
    print(line)
json.dump(got, open(out, "w"))

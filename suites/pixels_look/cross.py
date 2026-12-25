#!/usr/bin/env python3
"""Why did two pixel-restore runs disagree? Crosses the two sets of programs (built on the desktop, built on
the VPS) with the two ways the harnesses fed them the picture (stdin from the file, stdin from a pipe).
usage: cross.py INPUT.bin DESKTOP_BIN_DIR ROUNDS CPU OUT.json"""
import json, os, random, statistics as st, struct, subprocess, sys
inp, there, rounds, cpu, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here + "/.."); from quiet import Quiet
B = {"desktop rust": there + "/rust-gnu", "desktop blood-0.0.22": there + "/blood-0.0.22", "desktop blood-0.0.19": there + "/blood-0.0.19",
     "vps rust": here + "/exe/rust", "vps blood-0.0.22": here + "/exe/blood-0.0.22", "vps blood-0.0.19": here + "/exe/blood-0.0.19"}
data = open(inp, "rb").read(); jobs = [(b, f) for f in ("file", "pipe") for b in B]; got = {}; q = Quiet(); q.wait(); r = -1; again = 0
def run(b, f):
    k = {"input": data} if f == "pipe" else {"stdin": open(inp, "rb")}
    o = subprocess.run(["taskset", "-c", cpu, B[b]], stdout=subprocess.PIPE, check=True, **k).stdout
    t = struct.unpack_from("<32Q", o); return [t[1] / 1e6, (t[11] - t[1]) / 1e6, (t[31] - t[11]) / 1e6, t[31] / 1e6]
while r < rounds:
    k = r % len(jobs); this = {}; q.start()
    for b, f in (jobs[k:] + jobs[:k])[:: -1 if r % 2 else 1]: this[f"{b}, {f}"] = run(b, f)
    if q.outside() > 1.5 and again < 100: again += 1; q.wait(); continue
    if r >= 0:
        for n, t in this.items(): got.setdefault(n, []).append(t)
    r += 1
print(f"{again} rounds done again\n{'':<30}{'count':>8}{'pass 1':>8}{'pass 2':>8}{'total':>8}{'CV%':>6}   against the same set's rust, same stdin"); rng = random.Random(1)
for n, v in got.items():
    w = got[n.split()[0] + " rust, " + n.split(", ")[1]]; g = []
    for _ in range(3000):
        i = [rng.randrange(rounds) for _ in range(rounds)]; g.append(st.median(v[j][3] for j in i) / st.median(w[j][3] for j in i) - 1)
    g.sort(); T = [x[3] for x in v]
    print(f"{n:<30}" + "".join(f"{st.median(x[i] for x in v):8.3f}" for i in range(4)) + f"{st.stdev(T) / st.mean(T) * 100:6.1f}   {(st.median(T) / st.median(x[3] for x in w) - 1) * 100:+.1f}% ({g[75] * 100:+.1f} to {g[2925] * 100:+.1f})")
json.dump(got, open(out, "w"))

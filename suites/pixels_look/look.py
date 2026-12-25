#!/usr/bin/env python3
"""Second look at the pixel-restore result: phase times from the programs' own 31 clock readings,
with overflow checks on and off in both languages and with every block of 64 KiB or more placed.
usage: look.py INPUT.bin ROUNDS CPU OUT.json      (binaries in exe/, built on the VPS)

Builds: rust, rust-v3: rustc 1.100.1 -C opt-level=3 [-C target-cpu=x86-64-v3]; rust-overflow adds
-C overflow-checks=yes. blood-V: --release --opt 3, as the author built it; -wrap has @overflow(wrap) on run().
"""
import json, os, random, statistics as st, struct, subprocess, sys, time
inp, rounds, cpu, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
here = os.path.dirname(os.path.abspath(__file__)); placer = here + "/../place/bin/place.so"
assert os.path.exists(placer)
places = {"malloc": {}, "page+0": {"PLACE_OFF": "0"}, "page+16": {"PLACE_OFF": "16"}, "spread": {"PLACE_OFF": "0", "PLACE_STAGGER": "1088"}}
bins = sorted(os.listdir(here + "/exe"))
jobs = [(b, p) for p in places for b in bins if p in ("malloc", "page+0") or b in ("rust", "blood-0.0.22")]
data = open(inp, "rb").read(); got = {}; answer = None
def run(b, p):
    env = dict(os.environ, **({"LD_PRELOAD": placer, "PLACE_MIN": "65536"} | places[p] if places[p] else {}))
    o = subprocess.run(["taskset", "-c", cpu, f"{here}/exe/{b}"], input=data, stdout=subprocess.PIPE, env=env, check=True).stdout
    t = struct.unpack_from("<32Q", o)
    return hash(o[256:]), [t[1] / 1e6, (t[11] - t[1]) / 1e6, (t[31] - t[11]) / 1e6, t[31] / 1e6]
sys.path.insert(0, here + "/..")
from quiet import Quiet
quiet, r, again = Quiet(), -1, 0
quiet.wait()
while r < rounds:
    k = r % len(jobs); this = {}; quiet.start()
    for b, p in (jobs[k:] + jobs[:k])[:: -1 if r % 2 else 1]:
        h, t = run(b, p); answer = answer or h
        assert h == answer, (b, p, "different picture")
        this[f"{b} {p}"] = t
    if quiet.outside() > 1.5 and again < 200: again += 1; quiet.wait(); continue
    if r >= 0:
        for n, t in this.items(): got.setdefault(n, []).append(t)
    r += 1
rng = random.Random(1)
print(f"load {os.getloadavg()[0]:.2f}, {again} rounds done again because something else used the machine\n{'':<28}{'count':>8}{'pass 1':>8}{'pass 2':>8}{'total':>8}   total against rust with the same placement")
for b, p in jobs:
    v, w = got[f"{b} {p}"], got[f"rust {p}"]
    m = [st.median(x[i] for x in v) for i in range(4)]; g = []
    for _ in range(3000):
        i = [rng.randrange(rounds) for _ in range(rounds)]
        g.append(st.median(v[j][3] for j in i) / st.median(w[j][3] for j in i) - 1)
    g.sort()
    print(f"{b + ' ' + p:<28}" + "".join(f"{x:8.3f}" for x in m) + f"   {(m[3] / st.median(x[3] for x in w) - 1) * 100:+.1f}% ({g[75] * 100:+.1f} to {g[2925] * 100:+.1f})")
json.dump({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "cpu": cpu, "columns_ms": ["count", "pass1", "pass2", "total"], "runs": got}, open(out, "w"))

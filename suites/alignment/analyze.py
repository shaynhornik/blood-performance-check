#!/usr/bin/env python3
"""Tables from run.py's output: median cost of each kind of starting place, and each language
against C at the same place. Intervals resample whole processes. usage: analyze.py FILE.json"""
import json, random, statistics as st, sys
d = json.load(open(sys.argv[1]))
rng = random.Random(1)
def kind(s): return "on" if s % 8 == 0 else "off"          # on a 32-byte boundary, or not
def med(rows, want):
    v = [r[4] for r in rows if want(r)]
    return st.median(v) if v else float("nan")
def ci(f, procs, draws=1000):
    got = sorted(f([rng.choice(procs) for _ in procs]) for _ in range(draws))
    return got[int(draws * .025)], got[int(draws * .975)]
for case, eng in d["samples"].items():
    kernel, n, reps, *_ = d["cases"][case]
    flops_bytes = n * 4 * (2 if kernel == "dot" else 1)
    print(f"\n{case}: {kernel}, {flops_bytes / 1024:.0f} KB read per pass; time against both arrays on a 32-byte boundary")
    print(f"{'engine':<14}{'both on ns':>12}{'GB/s':>7}{'a off':>16}{'b off':>16}{'both off':>18}{'vs C, on':>18}{'vs C, off':>18}")
    byp = {e: {} for e in eng}
    for e, rows in eng.items():
        for r in rows: byp[e].setdefault(r[0], []).append(r)
    procs = sorted(byp["C"])
    # One median per process and class first, so resampling processes is cheap.
    classes = {"on,on": lambda r: kind(r[2]) == "on" and kind(r[3]) == "on", "off,on": lambda r: kind(r[2]) == "off" and kind(r[3]) == "on",
               "on,off": lambda r: kind(r[2]) == "on" and kind(r[3]) == "off", "off,off": lambda r: kind(r[2]) == "off" and kind(r[3]) == "off"}
    m = {e: {k: {p: med(byp[e][p], w) for p in procs} for k, w in classes.items()} for e in eng}
    def rel(e1, k1, e2, k2):
        f = lambda ps: st.median(m[e1][k1][p] for p in ps) / st.median(m[e2][k2][p] for p in ps) - 1
        lo, hi = ci(f, procs)
        return f"{f(procs) * 100:+.1f} ({lo * 100:+.0f}..{hi * 100:+.0f})"
    for e in eng:
        base = st.median(m[e]["on,on"].values())
        print(f"{e:<14}{base / reps:>12.0f}{flops_bytes * reps / base:>7.1f}{rel(e, 'off,on', e, 'on,on'):>16}{rel(e, 'on,off', e, 'on,on'):>16}{rel(e, 'off,off', e, 'on,on'):>18}"
              + ("" if e == "C" else f"{rel(e, 'on,on', 'C', 'on,on'):>18}{rel(e, 'off,off', 'C', 'off,off'):>18}"))
    # Do the 16 starts fall into two groups? Median over b on a boundary, by start of a.
    print("  C by start of a (b on):  " + " ".join(f"{med(eng['C'], lambda r, s=s: r[2] == s and kind(r[3]) == 'on') / reps:.0f}" for s in range(16)))
    print("  C by start of b (a on):  " + " ".join(f"{med(eng['C'], lambda r, s=s: r[3] == s and kind(r[2]) == 'on') / reps:.0f}" for s in range(16)))

#!/usr/bin/env python3
"""Logs every 10 seconds how many processor threads are busy, and which programs use them, so a run that was
disturbed by something else on the machine can be recognised. usage: watch_load.py OUT.tsv STOPFILE
Columns: time, busy threads in all, busy threads outside our own benchmarks, the biggest outsiders."""
import os, sys, time
out, stop = sys.argv[1:3]; HZ = os.sysconf("SC_CLK_TCK"); OURS = ("blood-performance", "blood-llm-repro")
def snap():
    f = open("/proc/stat").readline().split()[1:]; busy = sum(map(int, f[:3])) + sum(map(int, f[5:8])); p = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                s = open(f"/proc/{d}/stat").read(); i = s.rindex(")"); r = s[i + 2:].split()
                p[int(d)] = (int(r[11]) + int(r[12]), int(r[13]) + int(r[14]), int(r[1]), s[s.index("(") + 1:i])
            except (OSError, ValueError): pass
    return time.time(), busy, p
def ours(pid, p, seen={}):
    if pid not in seen:
        try: c = open(f"/proc/{pid}/cmdline").read() + os.readlink(f"/proc/{pid}/cwd")
        except OSError: c = ""
        seen[pid] = any(o in c for o in OURS)
    return seen[pid]
a = snap()
while not os.path.exists(stop):
    time.sleep(10); b = snap(); dt = (b[0] - a[0]) * HZ; top = {}
    for pid, (own, kids, parent, name) in b[2].items():
        was = a[2].get(pid, (0, 0, 0, ""))
        use = (own - was[0] + kids - was[1]) / dt           # children that ended are counted in their parent
        if use > 0.02 and not ours(pid, b[2]): top[name] = top.get(name, 0) + use
    line = f"{time.strftime('%F %T')}\t{(b[1] - a[1]) / dt:.2f}\t{sum(top.values()):.2f}\t" + ", ".join(f"{n} {u:.2f}" for n, u in sorted(top.items(), key=lambda x: -x[1])[:5])
    open(out, "a").write(line + "\n"); a = b

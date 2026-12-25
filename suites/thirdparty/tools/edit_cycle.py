#!/usr/bin/env python3
"""Time the edit-then-check/build loop on a COPY of a project (never the original).
  edit_cycle.py --src DIR --file REL --lang blood|rust --reps N -- CMD ARGS...
Appends one tiny function `zz_edit() -> u64` to REL, runs CMD once untimed (warm), then N times:
change that function's literal (a one-line body edit), run CMD, record wall time. Prints JSON
to stdout (median and raw). CMD runs with cwd = the copy. Copy goes to a temp dir next to --src."""
import argparse, json, os, shutil, statistics, subprocess, sys, time
ap = argparse.ArgumentParser(); ap.add_argument("--src"); ap.add_argument("--file"); ap.add_argument("--lang")
ap.add_argument("--reps", type=int, default=15); ap.add_argument("cmd", nargs="+")
a = ap.parse_args()
dst = os.path.abspath(a.src.rstrip("/")) + ".editcopy"
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(a.src, dst, symlinks=True)
f = os.path.join(dst, a.file); base = open(f).read()
fn = (lambda n: "\npub fn zz_edit() -> u64 {\n    %d\n}\n" % n) if a.lang == "blood" else \
     (lambda n: "\n#[allow(dead_code)]\npub fn zz_edit() -> u64 {\n    %d\n}\n" % n)
def go():
    t = time.perf_counter(); r = subprocess.run(a.cmd, cwd=dst, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode: sys.exit("command failed: %s\n%s" % (a.cmd, r.stderr.decode()[-400:]))
    return time.perf_counter() - t
open(f, "w").write(base + fn(0)); go()
times = []
for i in range(1, a.reps + 1):
    open(f, "w").write(base + fn(i)); times.append(go())
print(json.dumps({"median_s": round(statistics.median(times), 4), "reps_s": [round(x, 4) for x in times], "cmd": a.cmd}))
shutil.rmtree(dst, ignore_errors=True)

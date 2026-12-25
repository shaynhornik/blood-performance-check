#!/usr/bin/env python3
"""Times the prepared cases (vendor/cases.json, thirdparty/cases.json) from outside, as whole
processes: every command of a workload runs once a round, the order rotates and is reversed on
odd rounds, on one pinned core. Standard output is drained through a pipe and its hash compared.
A case with "commands_timing" is checked once with "commands" and timed with the other set. A
program that reports its own time (internal_ns= or internal_ns_per_op= on stderr) is timed by that.
CPU may be "all": no pinning, for programs that use threads.

usage: timecases.py CASES.json WORKDIR OUT.json ROUNDS CPU [--only SUBSTRING ...] [--skip SUBSTRING ...] [--drop NAME ...]
"""
import hashlib, json, os, random, re, statistics as st, subprocess, sys, time
a = sys.argv[1:]
def many(flag):
    if flag not in a: return []
    i = a.index(flag); j = i + 1
    while j < len(a) and not a[j].startswith("--"): j += 1
    got = a[i + 1:j]; del a[i:j]; return got
only, skip, drop = many("--only"), many("--skip"), many("--drop")
cases, work, out, rounds, cpu = json.load(open(a[0])), os.path.abspath(a[1]), os.path.abspath(a[2]), int(a[3]), a[4]
cases = cases if isinstance(cases, list) else cases["cases"]
rng = random.Random(1)

INTERNAL = re.compile(rb"internal_ns(_per_op)?=([0-9.]+)")
at = lambda p: os.path.normpath(os.path.join(work, p[1:])) if p.startswith("@") else p   # "@x" is WORKDIR/x

def once(argv, env, cwd):
    argv = [os.path.join(work, argv[0]) if "/" in argv[0] and argv[0][0] != "@" else argv[0]] + argv[1:]
    argv = ([] if cpu == "all" else ["taskset", "-c", cpu]) + [at(x) for x in argv]
    t = time.perf_counter()
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=cwd, env=env)
    data, err = p.communicate()
    took = (time.perf_counter() - t) * 1000
    own = INTERNAL.findall(err)
    if own: took = float(own[-1][1]) / (1 if own[-1][0] else 1e6)     # ns per operation, or ms
    return took, p.returncode, data, err, ("ns/op" if own and own[-1][0] else "ms")

def ratio(x, y, draws=4000):
    """Median of x over median of y, with a 95% interval that resamples whole rounds."""
    n = len(x); got = []
    for _ in range(draws):
        k = [rng.randrange(n) for _ in range(n)]
        got.append(st.median(x[i] for i in k) / st.median(y[i] for i in k))
    got.sort()
    return st.median(x) / st.median(y), got[int(draws * .025)], got[int(draws * .975)]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import Quiet
quiet = Quiet()
done = json.load(open(out)) if os.path.exists(out) else {}
for c in cases:
    key = (c.get("suite") or c.get("item")) + " | " + c["workload"]
    if only and not any(o in key for o in only) or any(o in key for o in skip) or key in done: continue
    env = dict(os.environ, **{k: str(v) for k, v in (c.get("env") or {}).items()})
    cwd = os.path.join(work, (c.get("cwd") or ".").lstrip("@"))
    if str(c.get("timing", "")).startswith(("none", "derive", "internal: stdout JSON", "internal: run.mjs")): continue
    cmds = {n: v for n, v in c["commands"].items() if n not in drop}
    def there(v):                                                 # the program and every "@" path in the command
        return all(os.path.exists(at(x)) for x in v if x.startswith("@")) and \
               ("/" not in v[0] or v[0][0] == "@" or os.path.exists(os.path.join(work, v[0])))
    missing = [n for n, v in cmds.items() if not there(v)]
    cmds = {n: v for n, v in cmds.items() if n not in missing}
    if len(cmds) < 2: print(f"SKIP {key}: missing {missing}", flush=True); continue
    names, ms, hashes, bad, unit = list(cmds), {n: [] for n in cmds}, {}, [], "ms"
    timed = c.get("commands_timing") or cmds
    if "commands_timing" in c:
        for n in names:
            _, code, data, err, _ = once(cmds[n], env, cwd)
            if code != c.get("expect_exit_code", 0): bad.append(f"{n}: exit {code} {err[-200:]!r}")
            hashes[n] = hashlib.sha256(data).hexdigest()
    r, disturbed = -2, []
    quiet.wait()
    while r < rounds:                                             # two warm-up rounds, not kept
        k = r % len(names); order = names[k:] + names[:k]; got = {}; quiet.start()
        for n in order[::-1] if r % 2 else order:
            t, code, data, err, unit = once(timed[n], env, cwd)
            want = c.get("expect_exit_code", 0)
            if code != want: bad.append(f"{n}: exit {code} {err[-200:]!r}"); break
            h = hashes[n] if "commands_timing" in c else hashlib.sha256(data).hexdigest()
            if hashes.setdefault(n, h) != h: bad.append(f"{n}: output changes between runs")
            got[n] = t
        if bad: break
        if (other := quiet.outside()) > 1.5 and len(disturbed) < 200:   # something else used the machine: keep apart, do again
            disturbed.append({"round": r, "outside_threads": round(other, 2), "ms": got}); quiet.wait(); continue
        if r >= 0:
            for n in names: ms[n].append(got[n])
        r += 1
    if bad: print(f"FAILED {key}: {bad[:3]}", flush=True); continue
    same = len(set(hashes.values())) == 1
    expected = c.get("expected_stdout_sha256")
    print(f"\n{key}   load {os.getloadavg()[0]:.2f}   outputs {'identical' if same else 'DIFFER'}"
          + ("" if not expected else ", match the published hash" if expected in hashes.values() else ", NOT the published hash")
          + (f"   published: Blood {c['published_blood_ms']} ms, rival {c['published_rival_ms']} ms, {c['published_ratio']}x" if c.get("published_blood_ms") else ""), flush=True)
    if disturbed: print(f"  {len(disturbed)} rounds done again because something else used the machine", flush=True)
    if missing: print(f"  not built, left out: {', '.join(missing)}", flush=True)
    rivals = [n for n in names if not n.lower().startswith("blood")]
    table = {}
    for n in names:
        line = f"  {n:<34}{st.median(ms[n]):>10.2f} {unit}  CV {st.stdev(ms[n]) / st.mean(ms[n]) * 100:4.1f}%"
        table[n] = {"median_ms": st.median(ms[n]), "ms": ms[n], "sha256": hashes[n]}
        if n not in rivals:
            for v in rivals:
                m, lo, hi = ratio(ms[v], ms[n]); table[n]["speed_vs_" + v] = [m, lo, hi]
                line += f"   {m:.2f}x ({lo:.2f}-{hi:.2f}) {v}"
        print(line, flush=True)
    done[key] = {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "rounds": rounds, "cpu": cpu, "same_output": same, "unit": unit, "missing": missing, "disturbed_rounds": disturbed, "results": table,
                 "published": {k: v for k, v in c.items() if k.startswith("published")}}
    json.dump(done, open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
print("ALL-DONE", flush=True)

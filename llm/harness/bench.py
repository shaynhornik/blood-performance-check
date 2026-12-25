#!/usr/bin/env python3
"""Times the engines against each other the way the paper did: one warm-up run each, then
rounds in which every engine runs once, with the starting engine rotating each round.
Every run's tokens are checked against the first engine's.

An engine is written name=binary, or name=binary@START to start its buffers START floats into
their blocks. A trailing %OFF or %OFF:STAGGER runs it under the placing allocator (PLACER below),
which starts every block OFF bytes past a page, so placements can be compared in one run. --mapped makes every buffer its own mapping (MALLOC_MMAP_THRESHOLD_=1024), so all
buffers of all engines start the same distance past a 64-byte boundary.

--env NAME=VALUE sets a variable for the engines only (repeatable), for example LD_PRELOAD with
the placing allocator in blood-performance/experiments/place. Minor page faults are recorded.

--threads N is for the engines in unified/, which take a thread count: --cpu then takes a list with
one hardware thread per core, such as 0,2,4,6. --shared makes them all use the same exp. OpenMP
workers are told to stay put and keep spinning, as the other engines' workers do.

--loose NAME[,NAME...] lets those engines give other tokens than the first one (kernels that round
differently); whether they did is recorded. Everyone else is still checked in every run.

usage: bench.py MODEL STEPS ROUNDS [--cpu N[,N...]] [--threads N [--shared]] [--mapped] [--env N=V] [--out FILE] name=binary[@START] ...
"""
import json, os, random, statistics, subprocess, sys, time

ENV = dict(os.environ)
THREADS, SHARED = None, False
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../suites"))
from quiet import Quiet      # waits for a quiet machine and repeats rounds that something else disturbed
PLACER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../suites/place/bin/place.so")

def run(spec, model, steps, cpu):
    spec, _, place = spec.partition("%")
    binary, _, start = spec.partition("@")
    env = ENV
    if place:
        if not os.path.exists(PLACER): raise SystemExit("placing allocator not built: " + PLACER)
        off, _, stagger = place.partition(":")
        env = dict(ENV, LD_PRELOAD=PLACER, PLACE_OFF=off, PLACE_STAGGER=stagger or "0")
    cmd = ([] if cpu is None else ["taskset", "-c", str(cpu)]) + [binary, model, str(steps)] + ([str(THREADS)] if THREADS else []) + ([start or "0"] if start or SHARED else []) + (["shared"] if SHARED else [])
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    out, err = p.stdout.read().decode(), p.stderr.read().decode()
    _, status, usage = os.wait4(p.pid, 0)
    if status != 0:
        raise SystemExit(f"{binary} failed: {err[:300]}")
    lines = out.strip().split("\n")
    return lines[0], float(lines[1].split()[1]), usage.ru_maxrss / 1024.0, usage.ru_minflt

def ratio_ci(a, b, draws=10000, seed=1):
    """95% bootstrap interval for median(a) / median(b)."""
    rng = random.Random(seed)
    got = sorted(statistics.median(rng.choices(a, k=len(a))) / statistics.median(rng.choices(b, k=len(b))) for _ in range(draws))
    return got[int(draws * 0.025)], got[int(draws * 0.975)]

def main():
    args = sys.argv[1:]
    global THREADS, SHARED
    cpu, out_path = None, None
    if "--cpu" in args:
        i = args.index("--cpu"); cpu = args[i + 1]; del args[i:i + 2]
    if "--threads" in args:
        i = args.index("--threads"); THREADS = int(args[i + 1]); del args[i:i + 2]
        ENV.update(OMP_PROC_BIND="true", OMP_WAIT_POLICY="active")
        if cpu is not None and len(cpu.split(",")) != THREADS: raise SystemExit("give one cpu per thread")
    if "--shared" in args:
        args.remove("--shared"); SHARED = True
    mapped = "--mapped" in args
    if mapped:
        args.remove("--mapped"); ENV["MALLOC_MMAP_THRESHOLD_"] = "1024"
    if "--out" in args:
        i = args.index("--out"); out_path = args[i + 1]; del args[i:i + 2]
    loose = []
    if "--loose" in args:
        i = args.index("--loose"); loose = args[i + 1].split(","); del args[i:i + 2]
    extra = {}
    while "--env" in args:
        i = args.index("--env"); k, v = args[i + 1].split("=", 1); extra[k] = v; ENV[k] = v; del args[i:i + 2]
    model, steps, rounds = args[0], int(args[1]), int(args[2])
    engines = [a.split("=", 1) for a in args[3:]]
    names = [n for n, _ in engines]
    samples = {n: [] for n in names}
    rss = {n: 0.0 for n in names}
    faults = {n: [] for n in names}
    reference, own = None, {}
    for n, b in engines:                       # warm-up, not counted
        tokens, _, _, _ = run(b, model, steps, cpu)
        reference = reference or tokens
        own[n] = tokens if n in loose else reference      # a loose engine must still agree with itself
        if tokens != own[n]:
            raise SystemExit(f"{n}: tokens differ from {names[0]}")
    quiet, r, disturbed = Quiet(), 0, []
    quiet.wait()
    while r < rounds:
        got = {}; quiet.start()
        order = engines[r % len(engines):] + engines[:r % len(engines)]
        for n, b in order:
            tokens, rate, peak, minflt = run(b, model, steps, cpu)
            if tokens != own[n]:
                raise SystemExit(f"{n}: tokens differ from {names[0]} in round {r}")
            got[n] = (rate, minflt, peak)
        if (other := quiet.outside()) > 1.5 and len(disturbed) < 200:
            disturbed.append({"round": r, "outside_threads": round(other, 2), "rates": {n: g[0] for n, g in got.items()}}); quiet.wait(); continue
        for n, (rate, minflt, peak) in got.items():
            samples[n].append(rate); faults[n].append(minflt); rss[n] = max(rss[n], peak)
        r += 1
    base = names[0]
    if disturbed: print(f"{len(disturbed)} rounds done again because something else used the machine")
    print(f"{os.path.basename(model)}  steps {steps}  rounds {rounds}  cpu {cpu}  {f'threads {THREADS}  ' if THREADS else ''}{'same exp  ' if SHARED else ''}{'every buffer its own mapping  ' if mapped else ''}{' '.join(k + '=' + v for k, v in extra.items())}  tokens identical in every run{"".join(f", except {n}" for n in names if own[n] != reference)}")
    print(f"{'engine':<16}{'median':>9}{'min':>9}{'max':>9}{'CV%':>7}{'vs ' + base:>10}{'95% interval':>18}{'first 5':>10}{'RSS MB':>9}{'faults':>9}")
    summary = {}
    for n in names:
        s = samples[n]
        med = statistics.median(s)
        cv = statistics.stdev(s) / statistics.mean(s) * 100
        rel = med / statistics.median(samples[base]) - 1
        lo, hi = ratio_ci(s, samples[base])
        first5 = statistics.median(s[:5])
        summary[n] = {"median": med, "min": min(s), "max": max(s), "cv": cv, "vs_base": rel, "ci": [lo - 1, hi - 1], "first5": first5, "rss_mb": rss[n], "minflt": faults[n], "same_tokens": own[n] == reference, "samples": s}
        span = "" if n == base else f"{(lo - 1) * 100:+.1f}..{(hi - 1) * 100:+.1f}%"
        print(f"{n:<16}{med:>9.1f}{min(s):>9.1f}{max(s):>9.1f}{cv:>7.1f}{rel * 100:>+9.1f}%{span:>18}{first5:>10.1f}{rss[n]:>9.1f}{statistics.median(faults[n]):>9.0f}")
    if out_path:
        with open(out_path, "w") as f:
            json.dump({"model": os.path.basename(model), "steps": steps, "rounds": rounds, "cpu": cpu, "threads": THREADS, "shared_exp": SHARED, "mapped": mapped, "env": extra, "when": time.strftime("%Y-%m-%d %H:%M:%S"), "disturbed_rounds": disturbed, "engines": summary}, f, indent=1)

main()

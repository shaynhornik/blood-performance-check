#!/usr/bin/env python3
"""One-line edit, then check or build, where the edited line is code the program really runs.
The first version (thirdparty/tools/edit_cycle.py) edited a function nothing calls, which lets a
compiler skip nearly all the work. Here every edit uses a number never used before, so no cache can
hold the answer, and for builds the program file must differ after every edit.
usage: live_edit.py WORK OUT.json ROUNDS [VERSIONS...]     WORK = experiments/thirdparty/work (or a folder laid out like it)
Commands rotate round by round. Nothing else may run on the machine."""
import hashlib, json, os, random, shutil, statistics as st, subprocess, sys, time
work, out, rounds = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
versions = sys.argv[4:] or ["0.0.19", "0.0.22"]
Z = work + "/btree/zip/blood-benchmarks"
bh = ["blood", "build", "bhexyl.main"]
cases = {   # name: {engine: (source tree, file, old text, new text, command, program file)}
 "bhexyl, output-size formula, check": ("bhexyl", "check"), "bhexyl, output-size formula, build --release": ("bhexyl", "release"),
 "bhexyl, output-size formula, build --dev": ("bhexyl", "dev"),
 "btree opus, printed label, check": ("opus", "check"), "btree opus, printed label, build --release": ("opus", "release"),
 "btree astra, tree code, check": ("astra", "check"), "btree astra, tree code, build --release": ("astra", "release")}
def plan(which, how):
    if which == "bhexyl":
        b = (work + "/bhexyl/src", "render.blood", "    128u64 + total_bytes * (dwidth + 6u64", "    @Nu64 + total_bytes * (dwidth + 6u64")
        r = (work + "/bhexyl/src/rust-idiomatic", "src/engine.rs", "{ 352 } else { 144 }", "{ @N } else { 144 }", "hexyl")
        bc = {"check": ["blood", "check"], "release": bh + ["--opt", "3", "--lto", "thin", "-o", "zz.out"], "dev": bh + ["-o", "zz.out"]}[how]
    elif which == "opus":
        b = (Z + "/ports/opus", "main.blood", 'write_out("blood,', 'write_out("blood@N,'); r = (Z + "/rust-twins/opus", "src/main.rs", '"rust-twin,', '"rust-twin@N,', "bbtree")
    else:
        b = (Z + "/ports/astra", "tree.blood", "Vec.with_capacity<u32>(entries)", "Vec.with_capacity<u32>(entries + @N)")
        r = (Z + "/rust-twins/astra", "src/tree.rs", "Vec::with_capacity(entries)", "Vec::with_capacity(entries + @N)", "rust-twin")
    if which != "bhexyl": bc = {"check": ["blood", "check"], "release": ["blood", "build", "--release", "-o", "zz.out"]}[how]
    rc = ["cargo"] + {"check": ["check"], "release": ["build", "--release"], "dev": ["build"]}[how]
    got = {f"blood-{v}": (*b, bc, "zz.out") for v in versions}
    got["cargo"] = (*r[:4], rc, f"target/{'release' if how == 'release' else 'debug'}/{r[4]}")
    return got
used = set()
def fresh():
    while True:
        n = random.SystemRandom().randrange(10000, 60000)
        if n not in used: used.add(n); return n
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")
from quiet import Quiet
quiet, res = Quiet(), {}
for name, (which, how) in cases.items():
    if os.environ.get("ONLY", "") not in name: continue      # ONLY="btree opus" runs part of it
    p, box, ms, seen = plan(which, how), {}, {}, {}
    root = work + "/live_edit"; shutil.rmtree(root, ignore_errors=True)
    for e, (src, f, old, new, cmd, exe) in p.items():
        d = f"{root}/{e}"; shutil.copytree(src, d, ignore=shutil.ignore_patterns(".blood", "target", "rust-idiomatic", "rust-nostd") if e != "cargo" else shutil.ignore_patterns("target"))
        base = open(f"{d}/{f}").read(); assert base.count(old) >= 1, (name, e, "text to edit not found")
        env = dict(os.environ)
        env["PATH"] = (f"{work}/bin/{e}:" if e != "cargo" else "") + env["HOME"] + "/.cargo/bin:" + env["PATH"]
        def go(d=d, f=f, base=base, old=old, new=new, cmd=cmd, exe=exe, env=env):
            open(f"{d}/{f}", "w").write(base.replace(old, new.replace("@N", str(fresh())), 1))
            t = time.perf_counter(); r = subprocess.run(cmd, cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); t = (time.perf_counter() - t) * 1000
            assert r.returncode == 0, (name, cmd, r.stdout[-600:])
            return t, (hashlib.sha256(open(f"{d}/{exe}", "rb").read()).hexdigest() if how != "check" else None)
        box[e] = go; ms[e] = []; seen[e] = []; go(); go()          # two untimed, so everything unchanged is ready
    names = list(box)
    k, again = 0, 0; quiet.wait()
    while k < rounds:
        i = k % len(names); this = {}; quiet.start()
        for e in (names[i:] + names[:i])[:: -1 if k % 2 else 1]:
            this[e] = box[e]()
        if quiet.outside() > 1.5 and again < 60: again += 1; quiet.wait(); continue
        for e, (t, h) in this.items(): ms[e].append(t); seen[e].append(h)
        k += 1
    changed = how == "check" or all(len(set(v)) == rounds for v in seen.values())
    res[name] = {"ms": ms, "every_build_changed_the_program": changed, "commands": {e: " ".join(v[4]) for e, v in p.items()}}
    if again: print(f"  {again} rounds done again because something else used the machine", flush=True)
    line = "  ".join(f"{e} {st.median(v):.0f} ms ({min(v):.0f}-{max(v):.0f})" for e, v in ms.items())
    print(f"{name}: {line}{'' if changed else '   SOME BUILDS DID NOT CHANGE THE PROGRAM'}", flush=True)
    json.dump({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "rounds": rounds, "cases": res}, open(out, "w"), indent=1)
    shutil.rmtree(root, ignore_errors=True)
print("LIVE-EDIT-DONE", flush=True)

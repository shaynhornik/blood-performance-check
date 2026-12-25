#!/usr/bin/env python3
"""Times a clean release build of each engine in unified/, in rotating order, and lists binary sizes.
Not pinned: compilers use as many threads as they like. Source trees are copied, nothing is shared.

  c            clang -O3 -march=x86-64-v3 of the pool build
  rust         cargo build --release, empty target folder (no crates to fetch)
  blood-V      nothing cached: empty project folder and empty HOME, where Blood keeps finished objects
  blood-V-warm empty project folder, HOME cache filled by the last build (what deleting .blood gives)

usage: buildtime.py ROUNDS OUT.json
"""
import json, os, shutil, statistics as st, subprocess, sys, tempfile, time
rounds, out = int(sys.argv[1]), sys.argv[2]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "unified")
home = os.path.expanduser("~")
cargo = os.environ.get("CARGO", home + "/.cargo/bin/cargo")
bloods = os.environ.get("BLOOD_DIR", home + "/.blood/toolchains")
tmp = tempfile.mkdtemp(prefix="buildtime-")
for d in ("c", "rust", "blood"):
    shutil.copytree(os.path.join(here, d), os.path.join(tmp, d), ignore=shutil.ignore_patterns("target", ".blood"))
run = lambda cmd, cwd, **env: subprocess.run(cmd, cwd=os.path.join(tmp, cwd), env=dict(os.environ, PATH=os.path.dirname(cargo) + ":" + os.environ["PATH"], **env), check=True, capture_output=True)
wipe = lambda *p: [shutil.rmtree(os.path.join(tmp, x), ignore_errors=True) for x in p]
times, sizes, stripped = {}, {}, {}

def build(name):
    exe = os.path.join(tmp, name + ".out")
    if os.path.exists(exe): os.remove(exe)
    if name == "c":
        cmd, cwd, env = ["clang", "-O3", "-march=x86-64-v3", "-std=c11", "run.c", "-o", exe, "-DPOOL", "-pthread", "-lm"], "c", {}
    elif name == "rust":
        wipe("target")
        cmd, cwd, env = [cargo, "build", "--release", "--locked", "-q"], "rust", {"CARGO_TARGET_DIR": os.path.join(tmp, "target"), "RUSTFLAGS": "-C target-cpu=x86-64-v3"}
    else:
        v, warm = name.split("-")[1], name.endswith("warm")
        cache = os.path.join(tmp, "home-" + v)
        wipe("blood/.blood")
        if not warm: wipe("home-" + v)
        os.makedirs(cache, exist_ok=True)
        cmd, cwd, env = [f"{bloods}/v{v}/blood", "build", "llm.main", "--release", "--opt", "3", "--lto", "thin", "-o", exe], "blood", {"HOME": cache}
    t = time.perf_counter(); run(cmd, cwd, **env); took = time.perf_counter() - t
    if name == "rust": shutil.copy(os.path.join(tmp, "target/release/run_rust"), exe)
    return took, exe

# A warm build always follows its own cold one, so its cache holds exactly this program.
groups = [["c"], ["rust"], ["blood-0.0.19", "blood-0.0.19-warm"], ["blood-0.0.22", "blood-0.0.22-warm"]]
try:
    for r in range(-1, rounds):
        k = r % len(groups)
        for name in sum(groups[k:] + groups[:k], []):
            took, exe = build(name)
            if r >= 0: times.setdefault(name, []).append(took)
            sizes[name] = os.path.getsize(exe)
            subprocess.run(["strip", "-o", exe + ".s", exe], check=True); stripped[name] = os.path.getsize(exe + ".s")
finally: shutil.rmtree(tmp, ignore_errors=True)
for n, v in times.items():
    print(f"{n:<20}{st.median(v):7.2f} s   ({min(v):.2f} to {max(v):.2f})   {sizes[n] / 1024:7.1f} KiB   stripped {stripped[n] / 1024:7.1f} KiB")
json.dump({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": times, "bytes": sizes, "stripped_bytes": stripped}, open(out, "w"), indent=1)

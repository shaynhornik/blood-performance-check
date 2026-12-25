#!/usr/bin/env python3
"""Prepare inputs and build lang-speed-bench drivers WITHOUT Docker/Zig/perf/wrk, reusing the
repository's own plugin code (harness/plugins/*.py) for the exact source layout and flags.
  langbench_build.py data  REPO DATAROOT SLUG...
  langbench_build.py build REPO OUTDIR LABEL VARIANT SLUG...      VARIANT = blood | cpp | rust
Environment: BLOOD_BIN (full path), RUSTC (full path), CLANGXX (default clang++), LB_JOBS (<=8).
Run with  python3 -I  . Executes only repository plugin/bench code that was read first."""
import importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

def wdir(repo, slug):
    for g in ("atomic", "subsystems"):
        p = repo / "workloads" / g / slug
        if p.is_dir(): return p
    sys.exit("unknown workload " + slug)

def data(repo, root, slugs):
    root.mkdir(parents=True, exist_ok=True)
    for slug in slugs:
        if slug == "zlib":                       # pinned-hash downloads from raw.githubusercontent.com
            ds = load(repo / "harness" / "datasets.py", "lb_datasets")
            lock = json.loads((repo / "harness" / "datasets.lock.json").read_text())
            ds.materialize(root, lock["archives"], None)
            ds.verify(root); continue
        b = load(wdir(repo, slug) / "bench.py", "lb_" + slug.replace("-", "_"))
        d = root / slug; d.mkdir(exist_ok=True); b.prepare(d); b.cases(d)    # cases() re-checks every SHA-256
    print("data ready in", root)

def build(repo, out, label, variant, slugs):
    plug = load(repo / "harness" / "plugins" / (variant + ".py"), "lb_plugin_" + variant)
    work = out / label; shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    plan = plug.prepare(work, {s: wdir(repo, s) for s in slugs}, variant)
    env = {**os.environ, **plan.get("env", {}), "LC_ALL": "C"}
    jobs = min(int(os.environ.get("LB_JOBS", "8")), 8)
    sub = {"blood": os.environ.get("BLOOD_BIN"), "rustc": os.environ.get("RUSTC"),
           "clang++": os.environ.get("CLANGXX", "clang++")}
    lld = shutil.which("ld.lld") or shutil.which("ld.lld-18")
    cmds = []
    for c in plan["clean"]:
        c = [sub.get(c[0]) or c[0]] + c[1:]
        if variant == "cpp" and not lld:       # no LLD here: drop thin-LTO + lld, record it
            c = [x for x in c if x not in ("-flto=thin", "-fuse-ld=lld")]
            (work / "NO_LTO_NO_LLD").write_text("ld.lld not found: built without -flto=thin\n")
        cmds.append(c)
    def run(c):
        subprocess.run(c, cwd=work, env=env, check=True, timeout=1800)
    cj = min(plan.get("compile_jobs", 1), jobs)
    if cj > 1:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(cj) as p: list(p.map(run, cmds[:-1]))
        run(cmds[-1])
    else:
        for c in cmds: run(c)
    exe = work / plan["binary"]
    got = subprocess.check_output([str(exe), "--build-id"])
    if got != b"driver-v1\n": sys.exit("driver self-check failed")
    shutil.copy2(exe, work / "bench.exe"); print("built", work / "bench.exe", "size", exe.stat().st_size)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "data": data(Path(a[1]).resolve(), Path(a[2]).resolve(), a[3:])
    elif a[0] == "build": build(Path(a[1]).resolve(), Path(a[2]).resolve(), a[3], a[4], a[5:])
    else: sys.exit(__doc__)

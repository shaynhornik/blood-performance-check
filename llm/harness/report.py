#!/usr/bin/env python3
"""Prints the results in results/*.json as Markdown tables. usage: report.py [RESULTS_DIR]"""
import glob, json, os, sys

folder = sys.argv[1] if len(sys.argv) > 1 else "results"
TITLES = {"default": "our default builds", "aligned": "every buffer on a 32-byte boundary", "unaligned": "every buffer 16 bytes past a boundary", "heap": "ordinary heap, C with and without aligned buffers"}
for path in sorted(glob.glob(os.path.join(folder, "*.json"))):
    d = json.load(open(path))
    model, condition = os.path.basename(path)[:-5].rsplit(".", 1)
    print(f"**{model}, {TITLES.get(condition, condition)}** ({d['steps']} steps, {d['rounds']} rounds)\n")
    print("| Engine | tok/s (median) | against the first row | 95% interval | spread (CV) |")
    print("|---|---|---|---|---|")
    for name, e in d["engines"].items():
        first = e["vs_base"] == 0 and e["ci"][0] <= 0 <= e["ci"][1] and name == next(iter(d["engines"]))
        rel = "" if first else f"{e['vs_base'] * 100:+.1f}%"
        span = "" if first else f"{e['ci'][0] * 100:+.1f}% to {e['ci'][1] * 100:+.1f}%"
        print(f"| {name} | {e['median']:.1f} | {rel} | {span} | {e['cv']:.1f}% |")
    print()

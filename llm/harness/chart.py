#!/usr/bin/env python3
"""Draws results/sweep.txt as a line chart: writes results/sweep.html (inline SVG).
usage: chart.py [SWEEP_TXT] [OUT_HTML]"""
import sys

src = sys.argv[1] if len(sys.argv) > 1 else "results/sweep.txt"
out = sys.argv[2] if len(sys.argv) > 2 else "results/sweep.html"
rows = [l.split() for l in open(src) if l.split() and l.split()[0].isdigit()]
series = {"C": [], "Rust": [], "Blood 0.0.19": [], "Blood 0.0.22": []}
for r in rows:
    for name, v in zip(series, r[1:]):
        series[name].append(float(v))
COLOR = {"C": "#338ced", "Rust": "#e76624", "Blood 0.0.19": "#00a888", "Blood 0.0.22": "#d28e05"}
SURFACE, INK, INK2, GRID, AXIS = "#191919", "#efefef", "#9c9c9c", "#303030", "#474747"
W, H = 1200, 720
L, R, T, B = 86, 1040, 196, 610            # plot box
LO, HI = 3000.0, 4300.0
X = lambda i: L + (R - L) * i / 15
Y = lambda v: B - (B - T) * (v - LO) / (HI - LO)

p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
     f'<text x="40" y="58" fill="{INK}" font-size="31" font-weight="650">Where memory starts changes speed 13 to 21%, in every language</text>',
     f'<text x="40" y="92" fill="{INK2}" font-size="18.5">Llama2 inference on one thread. The same four programs, with every buffer started 0 to 15 floats into its block.</text>']
# legend: a short line key beside each name; names stay in text ink
lx = 40
for name in series:
    p.append(f'<line x1="{lx}" y1="134" x2="{lx + 30}" y2="134" stroke="{COLOR[name]}" stroke-width="3" stroke-linecap="round"/>')
    p.append(f'<text x="{lx + 40}" y="140" fill="{INK}" font-size="18">{name}</text>')
    lx += 40 + 11 * len(name) + 44
# the two starts that fall on a 32-byte boundary
for i in (4, 12):
    p.append(f'<rect x="{X(i) - 26:.1f}" y="{T - 6}" width="52" height="{B - T + 6}" fill="#242424"/>')
    p.append(f'<text x="{X(i):.1f}" y="{T - 16}" fill="{INK2}" font-size="15.5" text-anchor="middle">on a 32-byte boundary</text>')
for v in (3000, 3250, 3500, 3750, 4000, 4250):
    p.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{R}" y2="{Y(v):.1f}" stroke="{GRID}" stroke-width="1"/>')
    p.append(f'<text x="{L - 12}" y="{Y(v) + 5.5:.1f}" fill="{INK2}" font-size="16" text-anchor="end">{v:,}</text>')
p.append(f'<line x1="{L}" y1="{B}" x2="{R}" y2="{B}" stroke="{AXIS}" stroke-width="1"/>')
for i in range(16):
    p.append(f'<text x="{X(i):.1f}" y="{B + 26}" fill="{INK2}" font-size="16" text-anchor="middle">{i}</text>')
p.append(f'<text x="{(L + R) / 2:.1f}" y="{B + 58}" fill="{INK2}" font-size="16.5" text-anchor="middle">start of every buffer, in floats (4 bytes each) past the start of its block</text>')
p.append(f'<text x="40" y="{T - 16}" fill="{INK2}" font-size="15.5">tokens per second</text>')
for name, vals in series.items():
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    p.append(f'<polyline points="{pts}" fill="none" stroke="{COLOR[name]}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
for name, vals in series.items():
    for i in (4, 12):
        p.append(f'<circle cx="{X(i):.1f}" cy="{Y(vals[i]):.1f}" r="5" fill="{COLOR[name]}" stroke="{SURFACE}" stroke-width="2"/>')
# names at the line ends, spread apart, each tied to its line by a thin leader
ends = sorted(((Y(v[-1]), n) for n, v in series.items()))
spots = [y for y, _ in ends]
for k in range(1, len(spots)):
    spots[k] = max(spots[k], spots[k - 1] + 25)
shift = (sum(spots) - sum(y for y, _ in ends)) / len(spots)
for (y, name), s in zip(ends, [s - shift for s in spots]):
    p.append(f'<line x1="{R + 4}" y1="{y:.1f}" x2="{R + 26}" y2="{s:.1f}" stroke="{AXIS}" stroke-width="1"/>')
    p.append(f'<circle cx="{R + 36}" cy="{s:.1f}" r="5" fill="{COLOR[name]}"/>')
    p.append(f'<text x="{R + 48}" y="{s + 5.5:.1f}" fill="{INK}" font-size="16.5">{name}</text>')
p.append(f'<text x="40" y="{H - 22}" fill="{INK2}" font-size="14.5">Median of 7 runs per point. Ryzen 9 5950X (Zen 3) under WSL2, a 15.9 MB model that fits the cache, 128 tokens. clang 18.1.3, rustc 1.100.1, f32, no unsafe in Rust or Blood.</text>')
p.append("</svg>")
open(out, "w").write('<!doctype html><meta charset="utf-8"><title>Buffer start sweep</title><body style="margin:0;background:#191919">' + "\n".join(p) + "</body>")
print(out)

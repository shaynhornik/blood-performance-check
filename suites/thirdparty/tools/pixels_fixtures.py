#!/usr/bin/env python3
"""Pure-Python stand-in for the pixel benchmark's fixtures (no numpy, no ffmpeg, no downloads).
Same record layout as the original: little-endian u64 = row<<34 | col<<24 | R<<16 | G<<8 | B,
1000x1000, three seeded permutations. The RGB values are a fixed function of position (the sort
never reads them), so the permutations differ from the original's PCG64 ones and the SHA-256s
in results.json will NOT match. Usage: pixels_fixtures.py OUTDIR"""
import array, os, random, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ans = array.array("Q")
for i in range(1_000_000):
    r, c = divmod(i, 1000)
    ans.append((r << 34) | (c << 24) | (((r * 7 + c) & 255) << 16) | (((r + c * 13) & 255) << 8) | ((r * c) & 255))
def put(name, a):
    with open(os.path.join(out, name), "wb") as f: f.write(a.tobytes())   # little-endian host assumed (x86)
put("answer.bin", ans)
for seed in (42, 314, 2026):
    idx = list(range(1_000_000)); random.Random(seed).shuffle(idx)
    inp = array.array("Q", (ans[j] for j in idx)); put("input-%d.bin" % seed, inp)
    rows = array.array("Q", sorted(inp, key=lambda v: v >> 34)); put("rows-%d.bin" % seed, rows)   # sorted() is stable
print("fixtures written to", out)

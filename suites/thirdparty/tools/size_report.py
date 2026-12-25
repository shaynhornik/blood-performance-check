#!/usr/bin/env python3
"""size_report.py LABEL=FILE... : prints JSON {label: {raw, gzip9n}}. gzip9n = length of `gzip -9 -n -c`
output (the real gzip binary, as the original README); falls back to Python's gzip module if absent
(sizes may then differ by a few bytes)."""
import gzip, io, json, shutil, subprocess, sys
res = {}
for item in sys.argv[1:]:
    k, p = item.split("=", 1); d = open(p, "rb").read()
    if shutil.which("gzip"):
        n = len(subprocess.run(["gzip", "-9", "-n", "-c"], input=d, stdout=subprocess.PIPE, check=True).stdout)
    else:
        b = io.BytesIO()
        with gzip.GzipFile(fileobj=b, mode="wb", compresslevel=9, mtime=0, filename="") as g: g.write(d)
        n = len(b.getvalue())
    res[k] = {"raw": len(d), "gzip9n": n}
print(json.dumps(res, sort_keys=True, indent=1))

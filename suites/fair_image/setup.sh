#!/bin/bash
# On the desktop, after vendor/setup.sh image: builds bin/fair against the same Ubuntu libraries the
# vendor's image suite uses, and writes cases.json for timecases.py. work/*.rgba comes from make_images.py.
set -e
cd "$(dirname "$0")" && mkdir -p bin
R=$PWD/../vendor/work/sysroot-image/usr; L=$R/lib/x86_64-linux-gnu
clang -O3 -march=x86-64-v3 -I$R/include -I$R/include/x86_64-linux-gnu -I$R/include/libpng16 fair.c -L$L -Wl,-rpath,$L -Wl,-rpath-link,$L -lpng -lwebp -lz -lm -o bin/fair
python3 - <<'P'
import json
cases = []
for pic in ("window", "horizon", "cupola", "editor"):
    f, it = f"@{pic}.rgba", "1"
    blood = lambda mode: {f"blood-{v}": [f"@../../vendor/work/bin/image/img-blood-{v}", mode, it, "-", f] for v in ("0.0.19", "0.0.22")}
    cases.append({"suite": "fairimage", "workload": f"png {pic}", "commands": {**blood("enc_png"),
        **{f"libpng-{k}{l}": ["@../bin/fair", k, l, it, f] for k, l in (("png", "1"), ("png", "3"), ("png", "6"), ("pngsub", "1"))}}})
    cases.append({"suite": "fairimage", "workload": f"webp-lossless {pic}", "commands": {**blood("enc_webp"),
        **{f"libwebp-level{l}": ["@../bin/fair", "webp", l, it, f] for l in ("0", "1", "3")}, "libwebp-default": ["@../bin/fair", "webpdefault", "0", it, f]}})
json.dump({"cases": cases}, open("cases.json", "w"), indent=1)
P
for f in work/*.rgba; do for m in enc_png enc_webp; do for v in 0.0.19 0.0.22; do echo "$(basename $f) blood-$v $m $(../vendor/work/bin/image/img-blood-$v $m 1 - $f 2>&1 >/dev/null | grep -o 'out=.*')"; done; done
  for a in "png 1" "png 3" "png 6" "pngsub 1" "webp 0" "webp 1" "webp 3" "webpdefault 0"; do echo "$(basename $f) $a $(bin/fair $a 1 $f 2>&1 >/dev/null)"; done; done | tee bin/sizes.txt

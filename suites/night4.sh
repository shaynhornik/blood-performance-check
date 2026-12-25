#!/bin/bash
# B-tree ports again, now with the Rust original in the same rounds (its build failed the first time:
# the archive's Cargo.lock does not match the pinned bbtree commit, so --locked refused it).
# Blood 0.0.19 only, the version the article used. The binary was built on the VPS, same flags.
cd "$(dirname "$0")"
echo "=== btree with the Rust original  $(date '+%F %T')  $(uptime | sed 's/.*load/load/')"
python3 timecases.py thirdparty/cases.json thirdparty/work results/btree-ref.json 30 4 --only btree/benchmark-keys --drop blood-0.0.22-astra blood-0.0.22-opus blood-0.0.22-neon blood-0.0.22-m4 blood-0.0.22-kimi blood-0.0.22-deepseek
echo "=== edit and rebuild, live code  $(date '+%F %T')  $(uptime | sed 's/.*load/load/')"
python3 live_edit/live_edit.py thirdparty/work results/live-edit.json 30 0.0.19 0.0.22
# kept for checking: sizes and modules that so far exist only here
mkdir -p results/files; ls -l thirdparty/work/bhexyl/bin > results/files/bhexyl-sizes.txt; cp thirdparty/work/wasm/out/*rust*.wasm results/files/ 2>/dev/null || ls -R thirdparty/work/wasm | grep -i rust > results/files/wasm-names.txt
echo "NIGHT4-DONE $(date '+%F %T')"

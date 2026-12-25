#!/bin/sh
# Builds the variants of the Blood engine in variants/, plain and with phase timers.
set -e
cd "$(dirname "$0")" && mkdir -p bin
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
for d in variants/*/; do
    n=$(basename "$d")
    cp -r "$d" "$T/ph_$n" && sed -i 's/priv const PHASES: bool = false/priv const PHASES: bool = true/' "$T/ph_$n/main.blood"
    for v in 0.0.19 0.0.22; do
        B=$HOME/.blood/toolchains/v$v/blood
        (cd "$d" && $B build llm.main --release --opt 3 --lto thin -o ../../bin/${n}_$v >/dev/null)
        (cd "$T/ph_$n" && $B build llm.main --release --opt 3 --lto thin -o "$OLDPWD/bin/phases_${n}_$v" >/dev/null)
    done
done
ls bin

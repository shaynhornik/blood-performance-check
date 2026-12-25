#!/usr/bin/env python3
"""Output normalisers so the harness can hash stdout across engines.
Each mode runs the real program, prints ONLY deterministic output on stdout and puts the
program's own timing on stderr as a line  internal_ns=<number>  (or internal_ns_per_op=).
  wrap.py pixel  EXE INPUT.bin      pixel-restore binaries (stdin = 8 MB input)
  wrap.py csv    EXE [args...]      bbtree-style CSV line: lang,kind,mode,op,thr,n,ops,ns_per_op,checksum,NA
  wrap.py simbench EXE [args...]    blood-lab: "<us> us sum=<N>"
  wrap.py null   EXE [args...]      stdout discarded (throughput to /dev/null), exit code passed on
Run with python3 -I. Writes nothing to disk."""
import hashlib, os, struct, subprocess, sys

def run(cmd, stdin=None):
    r = subprocess.run(cmd, stdin=stdin, stdout=subprocess.PIPE, check=False)
    if r.returncode:
        sys.stderr.write("exit %d from %s\n" % (r.returncode, cmd)); sys.exit(r.returncode)
    return r.stdout

def main():
    mode, exe, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    if mode == "pixel":
        path = rest[0]
        with open(path, "rb") as f:
            out = run([exe], stdin=f)
        if len(out) != 16_000_256:
            sys.stderr.write("bad length %d\n" % len(out)); sys.exit(3)
        hdr = struct.unpack_from("<32Q", out)
        d = os.path.dirname(os.path.abspath(path)); seed = os.path.basename(path).split("-")[1].split(".")[0]
        rows = open(os.path.join(d, "rows-%s.bin" % seed), "rb").read()
        ans = open(os.path.join(d, "answer.bin"), "rb").read()
        check = sum(x[0] for x in struct.iter_unpack("<Q", ans))
        ok = hdr[0] == check and out[256:8000256] == rows and out[8000256:] == ans \
            and all(a < b for a, b in zip(hdr[1:-1], hdr[2:]))
        if not ok:
            sys.stderr.write("VERIFY FAILED\n"); sys.exit(4)
        print(hashlib.sha256(out[256:]).hexdigest())
        sys.stderr.write("internal_ns=%d\n" % hdr[31])
    elif mode == "csv":
        line = run([exe] + rest).decode().strip().split("\n")[-1]
        f = line.split(",")
        print(",".join(f[1:7] + [f[8], f[9]]))          # drop language and ns/op
        sys.stderr.write("internal_ns_per_op=%s\n" % f[7])
    elif mode == "simbench":
        line = run([exe] + rest).decode().strip()
        us, _, tail = line.partition(" us ")
        print(tail)
        sys.stderr.write("internal_ns=%d\n" % (int(us) * 1000))   # per replay, 1 us resolution
    elif mode == "null":
        r = subprocess.run([exe] + rest, stdout=subprocess.DEVNULL)
        sys.exit(r.returncode)
    else:
        sys.exit("unknown mode")

main()

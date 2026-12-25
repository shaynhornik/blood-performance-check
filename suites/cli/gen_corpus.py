#!/usr/bin/env python3
"""Rebuild the Blood `cli-suite-corpus-v3` corpus byte for byte.

Port of apps/bdev/bench/cli/corpus.blood (anomalyco/blood v0.0.19, unchanged in v0.0.22).
Plus old250k.txt/new250k.txt: the same cli_gen_diff formula with 250,000 instead of 50,000 lines,
as the film-cli6 receipt describes. Usage: gen_corpus.py OUTDIR
"""
import os, sys

class Lcg:
    def __init__(s, s1, s2): s.s1, s.s2 = s1, s2
    def next(s):
        s.s1 = (s.s1 * 251 + 11) % 32749
        s.s2 = (s.s2 * 241 + 7) % 32719
        return s.s1 * 32719 + s.s2

def gen_log():
    words = ["alpha","beta","gamma","delta","epsilon","zeta","eta","theta","iota","kappa","lambda","mu"]
    g = Lcg(7, 11); out = []
    for i in range(500000):
        r = g.next(); m = r % 20
        lvl = "ERROR" if m == 0 else "WARN" if m == 1 else "DEBUG" if m == 2 else "INFO"
        out.append("2026-12-10T12:%02d:%02dZ level=%s svc=svc-%02d host=node-%03d req=%07d ms=%03d trace=%08x msg=%s%s\n" % (
            (i // 60) % 60, i % 60, lvl, r % 32, r % 128, i % 10000000, r % 900 + 1, r, words[r % 12],
            " NEEDLE_A" if i % 997 == 0 else ""))
    return "".join(out).encode()

def gen_events():
    levels = ["info","warn","error","debug"]
    g = Lcg(23, 17); lines = []
    for i in range(1, 100001):
        r = g.next()
        status = 500 if r % 10 == 0 else 404 if r % 5 == 0 else 200
        lines.append('{"id":%d,"level":"%s","status":%d,"ms":%d,"user":"u%05d","path":"/api/v1/items/%d","shard":%d,"ok":%s,"message":"request %d completed"}' % (
            i, levels[r % 4], status, r % 900 + 1, r % 99999, r % 5000, r % 64, "true" if status == 200 else "false", i))
    return ("\n".join(lines) + "\n").encode(), ("[" + ",".join(lines) + "]\n").encode()

def gen_rows():
    regions = ["us-east","us-west","eu-west","eu-central","ap-south"]
    g = Lcg(41, 29); tsv = []; csv = ["id,region,bytes,ms,status\n"]
    for i in range(1, 500001):
        r = g.next(); st = 500 if r % 10 == 0 else 200
        f = (i, regions[r % 5], r % 100000, r % 2000, st)
        tsv.append("%d\t%s\t%d\t%d\t%d\n" % f); csv.append("%d,%s,%d,%d,%d\n" % f)
    return "".join(tsv).encode(), "".join(csv).encode()

def tree_ext(idx):
    m = idx % 10
    return "log" if m <= 3 else "txt" if m <= 6 else "blood" if m <= 8 else "json"

def gen_tree(root):
    for d in range(100):
        os.makedirs("%s/tree/d%02d" % (root, d), exist_ok=True)
        for f in range(100):
            idx = d * 100 + f
            body = "alpha beta gamma\nNEEDLE_A file %d\n" % idx if idx % 37 == 0 else "alpha beta gamma delta %d\n" % idx
            with open("%s/tree/d%02d/file_%03d.%s" % (root, d, f, tree_ext(idx)), "w") as fh: fh.write(body)

def gen_diff(n):
    old = []; new = []
    for i in range(1, n + 1):
        line = "base line %06d value=%d" % (i, (i * 37) % 1000)
        old.append(line + "\n")
        if i % 97 == 0: new.append(line + " CHANGED\n")
        elif i % 4999 != 0: new.append(line + "\n")
        if i % 1000 == 0: new.append("inserted line %06d\n" % i)
    return "".join(old).encode(), "".join(new).encode()

def gen_nums():
    g = Lcg(53, 31)
    return "".join("%d\n" % (g.next() % 100001 - 50000) for _ in range(500000)).encode()

def main(root):
    os.makedirs(root, exist_ok=True)
    def put(name, b):
        with open(os.path.join(root, name), "wb") as fh: fh.write(b)
    put("log50m.txt", gen_log())
    nd, arr = gen_events(); put("events.ndjson", nd); put("array15m.json", arr)
    tsv, csv = gen_rows(); put("rows500k.tsv", tsv); put("rows500k.csv", csv)
    gen_tree(root)
    o, n = gen_diff(50000); put("old50k.txt", o); put("new50k.txt", n)
    o, n = gen_diff(250000); put("old250k.txt", o); put("new250k.txt", n)
    put("nums500k.txt", gen_nums())

if __name__ == "__main__":
    main(sys.argv[1])

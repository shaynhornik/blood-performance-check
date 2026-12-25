#!/usr/bin/env python3
"""Run with python3 analysis/make_tables.py from public/ or by path from anywhere."""
import json
import math
import random
import re
from collections import defaultdict
from operator import itemgetter
from pathlib import Path
from statistics import median, geometric_mean

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis/out"
LLM = "llm/results/"
SUITE = "suites/results/"
SEED, DRAWS = 20261225, 5000
B19, B22 = "blood-0.0.19", "blood-0.0.22"

# Arce, Evaluating Memory-Safe Systems Languages for CPU LLM Inference,
# Table 2 (inputs/arce-inference.txt, lines 219–230). C, Rust, Blood, in T=1,4,8 order.
PAPER = {
    ("stories15M", "f32"): [(845.1,790.4,844), (2148.8,1793.2,1902.6), (2602.5,2116.2,2523.2)],
    ("stories42M", "f32"): [(223.7,222.5,241.8), (450.6,407.9,428.6), (455.2,424.3,445.5)],
    ("stories15M", "q8"): [(1180.8,955,784.3), (2635.6,1710.4,1717.2), (3106.6,2094,1979.4)],
    ("stories42M", "q8"): [(485.4,379.1,305.7), (1204.6,822.5,736.9), (1376.5,1023.4,875.6)]
}

def read(source):
    return json.loads((ROOT / source).read_text(encoding="utf-8"))

def interval(draws):
    ordered = sorted(draws)
    return ordered[DRAWS // 40], ordered[DRAWS - 1 - DRAWS // 40]

class Rounds:
    """One independently run case. All engines share the same index draws."""
    def __init__(self, source, case, values, unit, count=None, **fields):
        self.source, self.case, self.unit = source, case, unit
        self.v, self.fields = values, fields
        self.n = count or len(next(iter(values.values())))
        if self.n < 2 or any(len(v) != self.n or not all(math.isfinite(x) and x > 0 for x in v)
                             for v in values.values()):
            raise ValueError((source, case, "invalid or incomplete rounds"))
        self.med = {k: median(v) for k, v in values.items()}
        self.boot, self.draws = {}, None

    def resample(self, engine):
        if self.draws is None:
            rng = random.Random(f"{SEED}/{self.source}/{self.case}")
            self.draws = [itemgetter(*rng.choices(range(self.n), k=self.n)) for _ in range(DRAWS)]
        if engine not in self.boot:
            self.boot[engine] = [median(pick(self.v[engine])) for pick in self.draws]
        return self.boot[engine]

    def compare(self, section, engine, base, published=None, group=None, **fields):
        # Throughput and fault counts use direct ratios. All time ratios are inverted.
        a,b = (engine,base) if self.unit in ("tok/s","faults") else (base,engine)
        draws = [x/y for x,y in zip(self.resample(a), self.resample(b))]
        lo,hi = interval(draws)
        row = dict(section=section, source=self.source, case=self.case, n=self.n,
                   engine=engine, base=base, unit=self.unit, engine_median=self.med[engine],
                   base_median=self.med[base], ratio=self.med[a]/self.med[b], lo=lo, hi=hi,
                   published=published, **self.fields, **fields)
        rows.append(row)
        if group:
            groups[group].append((row, draws))
        return row

def aggregate():
    for (section,case,engine,base), pairs in sorted(groups.items()):
        records, draws = zip(*pairs)
        assert len({(r['source'],r['case']) for r in records}) == len(records)
        lo,hi = interval([geometric_mean(xs) for xs in zip(*draws)])
        pub = [r["published"] for r in records]
        rows.append(dict(section=section, case=case, engine=engine, base=base,
                         source=sorted({r["source"] for r in records}), n=len(records),
                         members=[r["case"] for r in records], lo=lo, hi=hi,
                         ratio=geometric_mean(r["ratio"] for r in records),
                         published=geometric_mean(pub) if all(pub) else None))

def llm_data(source, metric="samples"):
    d = read(source)
    model = d["model"].split(".")[0]
    return Rounds(source,model,{k:v[metric] for k,v in d["engines"].items()},
                  "faults" if metric=="minflt" else "tok/s",d["rounds"],
                  model=model, precision="q8" if ".q8" in source else "f32",
                  threads=d.get("threads") or 1, steps=d["steps"]), d["engines"]

def placement(r, aligned, off):
    for a,b in zip(aligned,off):
        n = r.n//2
        r.compare("placement",b,a,slower_rounds=sum(x<y for x,y in zip(r.v[b],r.v[a])),
                  first_half=median(r.v[b][:n])/median(r.v[a][:n]),
                  last_half=median(r.v[b][n:])/median(r.v[a][n:]))
    for names in (aligned, off):
        for i,e in enumerate(names[1:],1):
            r.compare("equal",e,names[0])
            if i >= 2:
                r.compare("equal",e,names[1])

def heap(r, aligned, defaults):
    r.compare("heap","C-malloc",aligned)
    for e in defaults:
        for b in (aligned,"C-malloc"):
            r.compare("heap",e,b)

def inference():
    for stage, expected in (("main",18),("kernels",6),("place8",2),("memory",4),("memkeep",4)):
        files = sorted((ROOT/LLM/"threads").glob(stage+".*.json"))
        assert len(files)==expected
        for path in files:
            r, engines = llm_data(path.relative_to(ROOT).as_posix(),
                                  "minflt" if stage.startswith("mem") else "samples")
            if stage == "main":
                cells = PAPER.get((r.case, r.fields["precision"]))
                paper = cells[(1,4,8).index(r.fields["threads"])] if cells else None
                r.compare("pause","B19","C-nopause")
                for e,i in (("B19",2),("Rust",1)):
                    for b in ("C","C-omp"):
                        r.compare("main",e,b,paper[i]/paper[0] if paper else None,
                                  paper_rates=paper, same_tokens=engines[e].get("same_tokens"))
            elif stage=="kernels":
                for e in engines:
                    if e!="C":
                        r.compare("kernels",e,"C",same_tokens=engines[e]["same_tokens"])
                r.compare("alternative","B19","C-maddubs")
            elif stage=="place8":
                placement(r,["C","Rust","B19"],["C+16","Rust+16","B19+16"])
            else:
                for e in ("Rust","B19","B22"):
                    r.compare("memory",e,"C",policy=stage)
    for path in sorted((ROOT/LLM/"threads").glob("shared.*.json")):
        r,_ = llm_data(path.relative_to(ROOT).as_posix())
        for e in ("B19","Rust"):
            r.compare("shared",e,"C")
    for m,steps in (("synthetic_l3",256),("stories15M",256),("stories42M",128)):
        r,_ = llm_data(LLM+f"placed/{m}.s{steps}.mix.json")
        names = ("C","Rust","B19","B22")
        placement(r,[e+"-0" for e in names],[e+"-16" for e in names])
        if "C-malloc" in r.v:
            heap(r,"C-aligned_alloc",["Rust-default","B19-default","B22-default"])
            for e in ("C-32","B22-32","C-stag","Rust-stag","B22-stag"):
                r.compare("controls",e,e.split("-")[0]+"-0")
        if m!="stories42M":
            r,_ = llm_data(LLM+m+".heap.json")
            heap(r,"C-aligned",["Rust","Blood-0.0.19","Blood-0.0.22"])
        for mode in ("default","aligned","unaligned"):
            r,_ = llm_data(LLM+f"run2/{m}.{mode}.json")
            for e in r.v:
                if e!="C":
                    r.compare("run2",e,"C",mode=mode)
    for path in sorted((ROOT/LLM/"placed").glob("*.json")):
        if path.name=="phases.json" or path.name.endswith(".mix.json"):
            continue
        r,_ = llm_data(path.relative_to(ROOT).as_posix())
        for e in r.v:
            if e!="C":
                b = "C-16" if e.endswith("-16") else "C"
                r.compare("other_placed",e,b)
    source = LLM+"placed/phases.json"
    data = read(source)
    for i,phase in enumerate(("matrix","attention","rest","total")):
        r = Rounds(source,phase,{e:[x[i] for x in v] for e,v in data.items()},"ms")
        for e in r.v:
            if e!="C":
                r.compare("phase",e,"C")
    source = LLM+"threads/build.json"
    data = read(source)
    r = Rounds(source,"build",data["seconds"],"s")
    for e in r.v:
        r.compare("build",e,"c",bytes=data["bytes"][e],stripped=data["stripped_bytes"][e])
        if e.startswith("blood"):
            r.compare("build_rust",e,"rust",bytes_ratio=data["bytes"][e]/data["bytes"]["rust"],
                      stripped_ratio=data["stripped_bytes"][e]/data["stripped_bytes"]["rust"])

def cases(name):
    source = SUITE+name+".json"
    for key,d in read(source).items():
        values = {n:v["ms"] for n,v in d["results"].items()}
        r = Rounds(source,key,values,d.get("unit","ms"),d["rounds"],cpu=d["cpu"])
        r.hashes = {n:v["sha256"] for n,v in d["results"].items()}
        yield r,d["published"].get("published",d["published"])

def vendor():
    for suite in ("clbg","lz4","zlib","json","image","regex"):
        for r,p in cases(suite):
            variant = p["published_rival_variant"]
            if suite=="clbg":
                rival = {"c-o3":"clang-18","c-o3-nofma":"clang-18-nofma",
                         "c-arena-o3":"clang-18-arena"}[variant]
            elif suite=="json":
                rival = {"yyjson-notrim":"yyjson-0.13.0-notrim",
                         "yyjson-extract-pool":"yyjson-0.13.0-extract-pool",
                         "simdjson-od-reuse":"simdjson-5.4.1-ondemand-reuse"}[variant]
            elif suite=="regex":
                rival = "rust-regex-1.13.2-rel"
            else:
                rival, = [n for n in r.v if not n.startswith("blood") and "gcc" not in n]
            suffix = "-thin" if p["published_blood_variant"].endswith("-thin") else ""
            for version in (B19,B22):
                e = version+suffix
                group = None if "trees-arena" in r.case else ("vendor_geo",suite,version,"receipt rivals")
                r.compare("vendor",e,rival,p["published_ratio"],group,
                          match=r.hashes[e]==r.hashes[rival])
            if suite in ("json","regex","clbg"):
                e = B22+suffix
                for b in r.v:
                    if b!=rival and not b.startswith("blood"):
                        r.compare("vendor_alt",e,b,match=r.hashes[e]==r.hashes[b])
    for s in ("cli","cli-mt"):
        for r,p in cases(s):
            tool = re.split("[-_/]",r.case.split(" | ")[1])[0]
            b = p["published_rival_variant"]
            r.compare("cli",B22,b,p["published_ratio"],("cli_geo",tool,B22,"receipt rivals"),
                      match=r.hashes[B22]==r.hashes[b])
            if tool=="bgrep":
                for rival in ("rg-16.0.0","rg-16.0.0-lto-native","rg-14.1.0-nosort"):
                    if rival in r.v and rival!=b:
                        r.compare("cli_alt",B22,rival,match=r.hashes[B22]==r.hashes[rival])
    assert sum(r["section"]=="cli" for r in rows)==54

def pixels():
    def contrast(r,e,b):
        def slow(n):
            return sum(x>=4 for x in r.v[n])
        r.compare("pixels",e,b,slow=slow(e),base_slow=slow(b),
                  slow_fraction=slow(e)/r.n,base_slow_fraction=slow(b)/r.n)
    for name in ("pixels","pixels-again","pixels-again-anycore"):
        for r,_ in cases(name):
            for e in r.v:
                if e!="rust-1.100.1-gnu":
                    contrast(r,e,"rust-1.100.1-gnu")
    for name in ("pixels-look","pixels-cross"):
        source = SUITE+name+".json"
        data = read(source)
        r = Rounds(source,"seed-42",{e:[v[3] for v in vals]
                   for e,vals in data.get("runs",data).items()},"ms")
        for e in r.v:
            if name=="pixels-look":
                b = "rust "+e.split()[-1]
            else:
                b = e.split()[0]+" rust, "+e.split(", ")[1]
            if e!=b:
                contrast(r,e,b)

def trees():
    for name in ("btree","btree-ref"):
        for r,p in cases(name):
            for e in r.v:
                if not e.startswith("blood"):
                    continue
                port = e.split("-")[-1]
                bases = ["rust-twin-"+port] if port in ("astra","opus") else []
                if name=="btree-ref":
                    bases.append("rust-original-1.100.1")
                elif not bases:
                    bases.append("rust-twin-astra")
                for b in bases:
                    pub = None
                    if b.startswith("rust-original"):
                        pub = p["rust"]/p["m4(MiniMax)" if port=="m4" else port]
                    match = r.hashes[e]==r.hashes[b]
                    kind = r.case.split("/")[-2]
                    group = ("tree_geo",name+" "+kind,e,b)
                    if port=="neon" and kind=="uint64":
                        group = None
                    r.compare(name,e,b,pub,group,match=match)

def applications():
    for r,p in cases("langbench"):
        for e in (B19,"blood-0.0.21",B22):
            for b,k in (("cpp-clang18","cpp_clang21_unchecked"),("rust-1.100.1","rust_1.94.1_safe")):
                r.compare("langbench",e,b,p[k]/p["blood_0.0.21_safe"],match=r.hashes[e]==r.hashes[b])
    for r,p in cases("bloodlab"):
        for e in (B19,"blood-0.0.21",B22):
            for b,k in (("rust-1.100.1-default","rust_default_ms"),
                        ("rust-1.100.1-overflow-checks","rust_overflow_checks_yes_ms")):
                r.compare("bloodlab",e,b,p[k]/p["blood_0.0.20_ms"],match=r.hashes[e]==r.hashes[b])
    for name in ("bhexyl-4cores-all","bhexyl","bhexyl-4cores","bhexyl-keepmem"):
        for r,p in cases(name):
            if "keepmem" in r.case:
                for b in (B19,B22,"rust-idiomatic"):
                    r.compare("keepmem",b+"-keepmem",b)
                continue
            for e in (B19,B22):
                for b,t in (("rust-idiomatic",p.get("rust_ms",p.get("rust_idiomatic_ms"))),
                            ("rust-nostd",p.get("nostd_ms"))):
                    r.compare("bhexyl",e,b,t/p["blood_ms"] if t else None,match=r.hashes[e]==r.hashes[b])

def encoders():
    sizes = {}
    sizefile = SUITE+"fairimage-sizes.txt"
    for line in (ROOT/sizefile).read_text().splitlines():
        file,method,level,out = line.split()
        if method.startswith("blood"):
            codec,engine = ("png" if level=="enc_png" else "webp-lossless"),method
        elif method.startswith("png"):
            codec,engine = "png","libpng-"+method+level
        else:
            codec = "webp-lossless"
            engine = "libwebp-"+("default" if method=="webpdefault" else "level"+level)
        sizes[codec+" "+file.split(".")[0],engine] = int(out.split("=")[1])
    for r,_ in cases("fairimage"):
        case = r.case.split(" | ")[1]
        for e in (B19,B22):
            for b in r.v:
                if b.startswith("lib"):
                    r.compare("fairimage",e,b,bytes=sizes[case,e],base_bytes=sizes[case,b],
                              size_source=sizefile)

def compilation():
    source = SUITE+"compile.json"
    for key,d in read(source).items():
        p = d["published"]
        assert not d["failed"]
        # compilecases.py retained exactly one observation per outer call and metric.
        if key.startswith("receipts"):
            for e,v in d["seconds"].items():
                vals = {k:[1000*x for x in xs] for k,xs in v.items()}
                r = Rounds(source,key,vals,"ms",5,compiler=e)
                r.compare("receipts","incremental_check_warm_s","full_check_cold_s",
                          p["cold_full_check"]/p["warm_incremental_check"])
        else:
            vals = {e:[1000*x for x in v["median_s"]] for e,v in d["seconds"].items()}
            r = Rounds(source,key,vals,"ms",5)
            pub = p["cargo_ms"]/p["blood_ms"] if "cargo_ms" in p else p["rust_twin_s"]/p["blood_s"]
            for e in (B19,B22):
                r.compare("compile",e,"cargo-1.100.1",pub)
    source = SUITE+"live-edit.json"
    d = read(source)
    for key,v in d["cases"].items():
        r = Rounds(source,key,v["ms"],"ms",d["rounds"])
        for e in (B19,B22):
            r.compare("live",e,"cargo",changed=None if key.endswith("check")
                      else v["every_build_changed_the_program"])

def grid():
    # Each process supplies one timing per offset pair in each internal sweep.
    # Analyze the sweeps separately to expose the fixed first position.
    source = "suites/alignment/results/grid.json"
    data = read(source)
    for engine,samples in data["samples"]["mv-L3b"].items():
        lookup = {(p,i,a,b):t for p,i,a,b,t in samples}
        for i in range(2):
            values = {str(4*a)+" B":[lookup[p,i,a,a] for p in range(data["processes"])]
                      for a in (0,4,8,12)}
            r = Rounds(source,f"mv-L3b {engine} sweep {i}",values,"ns")
            for e in ("16 B","32 B","48 B"):
                r.compare("grid",e,"0 B")

def compute():
    grid()
    inference()
    vendor()
    pixels()
    applications()
    trees()
    compilation()
    encoders()
    aggregate()

# Unit, sample count, exact paths and both medians stay with each contrast.
SECTIONS = {
    "main": ("1. Inference against the pool and OpenMP",
        "Table 2 of Arce’s inference preprint gives C, Rust and Blood tok/s in that order. "
        "The paper used OpenMP C. Its 42M model was synthetic. Our 42M checkpoint is stories42M. "
        "Our smaller synthetic model has no paper counterpart. The paper rates repeat for the two local C baselines. Local runs use 256 steps on 15M and synthetic_l3, 128 on 42M, twice the paper’s lengths on the corresponding story sizes."),
    "pause": ("Pool without pause","Blood spins without a pause instruction. This comparison changes the C pool to do the same."),
    "shared": ("Shared math functions","Additional f32 runs use common math functions. Compare only within a run."),
    "placement": ("2. Throughput at +16 bytes relative to +0",
        "Loss is 100 × (1 − ratio). A negative loss means a gain. Slower counts rounds where +16 trails +0. Each pair ran in the same rounds. "
        "The allocator intercepts ordinary allocations from 256 bytes by default. Q8 has two models and three engines."),
    "equal": ("Languages at the same offset",
        "The suffix gives the page offset in bytes. Unsuffixed Q8 names mean +0."),
    "heap": ("Ordinary heap and aligned C",
        "The direct tests are the two heap files and the synthetic mix. No paired heap data for 42M."),
    "run2": ("Earlier single-thread runs",
        "In run2, default means aligned_alloc for C and default vectors for the others. "
        "Aligned and unaligned use a mapping threshold and starts of four and zero floats. "
        "Small vectors can escape that control. There is no ordinary malloc C arm alongside aligned_alloc in these files."),
    "controls": ("Other offsets in the same rounds","The reference is +0 in the same implementation."),
    "other_placed": ("Separate placement and rewrite runs",
        "These are within-file comparisons only. Files at different offsets have independent rounds. "
        "The names in the axpy and offsets files identify the individual variants."),
    "grid": ("Placement in the standalone matrix test",
        "The same byte offset applies to both inputs. N counts processes. Sweep 0 times the +0 pair first in each process. "
        "Sweep 1 changes the order. Compare the two before inferring an alignment effect."),
    "phase": ("Instrumented phases","Speed ratios use the inverse of elapsed time. The phase file has no model or step metadata."),
    "kernels": ("3. Q8 variants against pool C",
        "Tokens compares the generated IDs with C. A different sequence changes the subsequent inputs. "
        "B19 uses eight blocks together. The one-block versions use vector reduction (block), "
        "scalar wrapping additions (scalar) or checked additions (checked)."),
    "alternative": ("B19 against the alternative C integer kernel","Both use the C reference tokens."),
    "memory": ("4. Memory measurements",
        "Only minor faults survive by round. Here the ratio is engine faults / C faults. "
        "These counts do not measure resident bytes. bench.py kept only a maximum RSS over five runs, "
        "so median peak RSS and its interval are unavailable. memory uses defaults and memkeep sets MALLOC_MMAP_THRESHOLD_ to 131072."),
    "build": ("Build speed and final executable sizes",
        "Clean builds use an empty project cache. Warm Blood builds reuse the preceding build’s home cache. "
        "Sizes in bytes are the final build only. The interval is for build speed."),
    "build_rust": ("Builds against Rust","The last two columns are Blood bytes / Rust bytes."),
    "vendor": ("5. Vendor workloads",
        "Published ratios are receipt values copied into each results file. Compare the corresponding release or thin LTO build. "
        "Clang 18 substitutes for 23. The two arena rows are separate from the five CLBG kernels. Equal stdout can mean matching dimensions alone for image encoders."),
    "vendor_geo": ("Vendor geometric means","Equal weights within each suite, excluding the two CLBG arena rows. "
        "The published column combines the same receipt rows. Image presets differ in compression."),
    "vendor_alt": ("Additional vendor rivals","Blood 0.0.22 with the same variant as above. These rivals change the comparison."),
    "cli": ("6. Command-line comparisons","Blood 0.0.22 against the named receipt rival, 48 pinned and six unpinned cases. "
        "The hash column compares local stdout hashes after any harness normalization. It does not establish a match to the published corpus."),
    "cli_geo": ("Command-line geometric means","Group by executable, including supplemental, multithreaded and film rows. "
        "Each receipt row counts once, even when a tool or input recurs."),
    "cli_alt": ("Other ripgrep builds and options","These rows are excluded from the tool means."),
    "pixels": ("7. Pixel restoration",
        "Internal sort time. Slow means at least 4.0 ms on this desktop, a descriptive cutoff chosen after seeing the distributions. "
        "Shares count individual engine runs. No runs were removed. The look and cross files use the fourth column and match Rust "
        "by placement or by build origin and input method. The source pooled three seeds and included Rattle, absent here."),
    "langbench": ("Langbench","Published times refer to Blood 0.0.21, Clang 21 or Rust 1.94.1. Only the measured subset is shown."),
    "bloodlab": ("Bloodlab","Milliseconds per replay. The published Blood build was 0.0.20, absent here."),
    "bhexyl": ("Hex dump","Four allowed CPUs versus unrestricted scheduling on 16 logical CPUs. Actual worker counts are unknown. "
        "Inputs are stand-ins. Output was checked separately and timing used /dev/null."),
    "keepmem": ("Hex dump allocator sensitivity","Each implementation against its own default on the same CPU set."),
    "btree": ("B-tree ports and Rust twins","The first series lacks the original Rust tree. Astra and Opus use their own twin. "
        "For other ports the Astra twin is a common reference only. Reject rows marked DIFFER as speed evidence."),
    "btree-ref": ("B-tree with reconstructed Rust reference","Published numbers compare against the original. "
        "The local original uses a replacement driver. DIFFER marks unequal normalized outputs."),
    "tree_geo": ("B-tree geometric means","Six operations per key type, omitting the entire Neon integer group after output mismatches. "
        "Published values combine operation ratios and may differ from aggregate claims."),
    "compile": ("Edits to unused code","The five outer rounds in compile.json each report one inner median in seconds. "
        "Converted to ms before analysis. Inner observations are lost. The published edit was unspecified."),
    "receipts": ("Synthetic checks","Warm speed relative to cold, in ms. Each outer round reports one cold and one warm value. "
        "Suffix r3 or r11 gives the inner repetition count."),
    "live": ("Edits to live code","Changed means all saved executable hashes were distinct according to the harness. Checks emit no executable."),
    "fairimage": ("Encoder speed and compressed size","Bytes are single observations from suites/results/fairimage-sizes.txt. "
        "Each speed interval compares one input and preset. Output dimensions alone cannot certify a round trip.")
}

def ratio_text(x):
    return "—" if x is None else f"{x:.4f}"

def line(cells):
    return "| " + " | ".join(str(x).replace("|",r"\|") for x in cells) + " |"

def markdown():
    out = ["# Benchmark comparisons","",
           "Paths start at the public repository root. B19 and B22 mean Blood 0.0.19 and 0.0.22. "
           "Each local speed ratio divides median engine throughput by median reference throughput, "
           "or median reference time by median engine time. Above 1 favors the engine. "
           "The two measurements are medians in the indicated unit. A dash means no corresponding figure. "
           "Publication data for suite rows come from the published fields in the named files. "
           "Only local observations enter the bootstrap.","",
           f"Intervals are pointwise 95% percentile intervals from {DRAWS:,} bootstrap draws, seed {SEED}. "
           "Each draw samples retained whole rounds with replacement within each case, preserving the engine pairs. "
           "For geometric means the cases stay fixed and each case is resampled independently. "
           "N counts rounds or, for means, cases. Intervals describe this session and omit uncertainty in the published values.",""]
    for section,(title,note) in SECTIONS.items():
        data = [r for r in rows if r["section"]==section]
        assert data, section
        out.extend(["## "+title,"",note,""])
        geo = section.endswith("_geo")
        pub = any(r["published"] is not None for r in data)
        extras = {"main":["Paper C / Rust / Blood"],"build":["Bytes","Stripped"],
                  "placement":["Loss","95% loss interval","Slower"],
                  "build_rust":["Size ratio","Stripped ratio"],"kernels":["Tokens"],
                  "pixels":["Slow engine","Slow ref."],"live":["Changed"],
                  "fairimage":["Engine bytes","Ref. bytes"]}.get(section,[])
        header = ["Case","N","Engine","Reference"]
        if not geo:
            header += ["Unit","Engine median","Ref. median"]
        if pub:
            header += ["Published"]
        header += ["Local","95% interval"]+extras
        if "match" in data[0]:
            header += ["Stdout hash"]
        header += ["Source"]
        out.extend([line(header),line(["---"]*len(header))])
        for r in data:
            case = r["case"].split(" | ")[-1]
            if "model" in r:
                case += f" {r['precision']} T{r['threads']}"
            if section=="receipts":
                case += " "+r["compiler"]
            cells = [case,r["n"],r["engine"],r["base"]]
            if not geo:
                cells += [r["unit"],f"{r['engine_median']:.6g}",f"{r['base_median']:.6g}"]
            if pub:
                cells += [ratio_text(r["published"])]
            cells += [ratio_text(r["ratio"]),f"{r['lo']:.4f}–{r['hi']:.4f}"]
            if section=="main":
                cells += [" / ".join(f"{x:.1f}" for x in r["paper_rates"]) if r["paper_rates"] else "—"]
            if section=="placement":
                cells += [f"{1-r['ratio']:.1%}",f"{1-r['hi']:.1%} to {1-r['lo']:.1%}",
                          f"{r['slower_rounds']}/{r['n']}"]
            if section=="kernels":
                cells += ["same" if r["same_tokens"] else "DIFFER"]
            if section=="pixels":
                cells += [f"{r[k]}/{r['n']} ({r[k]/r['n']:.1%})" for k in ("slow","base_slow")]
            if section=="live":
                cells += ["—" if r["changed"] is None else "yes" if r["changed"] else "no"]
            if section=="build":
                cells += [r["bytes"],r["stripped"]]
            if section=="build_rust":
                cells += [ratio_text(r["bytes_ratio"]),ratio_text(r["stripped_ratio"])]
            if section=="fairimage":
                cells += [r["bytes"],r["base_bytes"]]
            if "match" in r:
                cells += ["same" if r["match"] else "DIFFER"]
            files = r["source"] if geo else [r["source"]]
            cells += [", ".join(f"`{p}`" for p in files)]
            assert len(cells)==len(header)
            out.append(line(cells))
        out.append("")
    return "\n".join(out)

if __name__=="__main__":
    rows, groups = [], defaultdict(list)
    compute()
    assert set(SECTIONS)=={r["section"] for r in rows}
    report = markdown()
    result = dict(seed=SEED, draws=DRAWS, pixel_slow_ms=4, rss_by_round=None, rows=rows)
    OUT.mkdir(exist_ok=True)
    (OUT/"numbers.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    (OUT/"tables.md").write_text(report,encoding="utf-8")

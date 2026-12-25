#!/usr/bin/env python3
"""Draw the three paper figures from out/numbers.json after running make_tables.py."""
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent
FIGS = PUBLIC / "docs" / "paper" / "figs"
ROOT = PUBLIC.parent if (PUBLIC.parent / "inputs" / "published-claims.json").exists() else PUBLIC
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplcache"))

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.legend_handler import HandlerLine2D
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5,
    "axes.labelsize": 9, "axes.labelpad": 6, "axes.linewidth": 0.65,
    "xtick.labelsize": 8, "xtick.major.size": 3, "xtick.major.width": 0.6,
    "pdf.fonttype": 42, "savefig.facecolor": "white",
})
WIDTH = 6.5
MODELS = [("synthetic_l3", "Synthetic L3"), ("stories15M", "Stories 15M"),
          ("stories42M", "Stories 42M")]


def select(rows, **keys):
    hits = [r for r in rows if all(r.get(k) == v for k, v in keys.items())]
    if len(hits) != 1:
        raise ValueError(f"Expected one row for {keys}, found {len(hits)}")
    return hits[0]


def axis(fig, left, right, bottom, top, last, ticks, limits, reference=0):
    """Horizontal scale with margins in inches and one y unit per row."""
    height = fig.get_figheight()
    ax = fig.add_axes([left / WIDTH, bottom / height,
                       (right - left) / WIDTH, 1 - (bottom + top) / height])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_yticks([])
    ax.set_ylim(last + .6, -.6)
    if reference == 1:
        ax.set_xscale("log", base=2)
        ax.set_xticks(ticks, [f"{x:g}×" for x in ticks])
    else:
        ax.set_xticks(ticks)
    ax.set_xlim(*limits)
    ax.minorticks_off()
    for x in ticks:
        if x == reference:
            ax.axvline(x, color="0.35", lw=.9, zorder=1)
        else:
            ax.axvline(x, color="0.85", lw=.5, zorder=0)
    return ax


def text_at(ax, inches, y, label, align="left", **style):
    """Align a text column with data rows, including outside the plot."""
    bounds = ax.get_position()
    x = (inches / WIDTH - bounds.x0) / bounds.width
    ax.text(x, y, label, transform=ax.get_yaxis_transform(),
            va="center", ha=align, **style)


def interval(ax, y, row, marker="o", fill="black"):
    x, lo, hi = [100 * (row[k] - 1) for k in ("ratio", "lo", "hi")]
    if not ax.get_xlim()[0] < lo <= hi < ax.get_xlim()[1]:
        raise ValueError(f"Interval beyond plotted scale in {row}")
    ax.plot([lo, hi], [y, y], "|-", color="black", lw=1, ms=5.2, mew=.7)
    ax.plot(x, y, marker=marker, color="black", mfc=fill, ms=3.2, mew=.75)


def save(fig, name):
    FIGS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGS / f"fig-{name}.pdf", metadata={"CreationDate": None})
    fig.savefig(FIGS / f"fig-{name}.png", dpi=300)
    plt.close(fig)


def claims(rows):
    # Use the receipts, including film-cli6 for jq and the thin-LTO gsoc
    # scoreboard version. The site's rounded wording differs on both.
    def cli(case, base="rg-14.1.0"):
        return select(rows, section="cli", engine="blood-0.0.22", case=case, base=base)

    def vendor(prefix, base, thin=False):
        return select([r for r in rows if r["case"].startswith(prefix)],
                      section="vendor", engine="blood-0.0.22" + ("-thin" if thin else ""),
                      base=base)

    def mean(suite):
        return select(rows, section="vendor_geo", case=suite, engine="blood-0.0.22")

    group = [
        ("Log regex vs ripgrep 14", cli("cli | bgrep-supp/corpus_log_regex_1t_pipe")),
        ("Source search vs ripgrep 14", cli("cli | bgrep-supp/compiler_pub_fn_1t_pipe")),
        ("Tree count vs ripgrep 14", cli("cli | bgrep-supp/corpus_tree_count_mt_nosort")),
        ("JSON filter vs jq", cli("cli6 | bjq_array_select", "jq")),
        ("GSoC stream vs simdjson", vendor("json | stream gsoc-", "simdjson-5.4.1-ondemand-reuse", True)),
        ("zlib level 6 vs libdeflate", vendor("zlib | Silesia-12 zlib compress level 6", "libdeflate-1.27-clang-18")),
        ("4K JPEG vs libjpeg-turbo", vendor("image | JPEG 4:2:0 decode", "libjpeg-turbo-2.1.5-ubuntu-deb")),
        # Site speed headline with no corresponding measurement.
        ("Coordinates vs fast_float", {"published": 1.40, "ratio": None}),
    ]
    means = [("CLBG vs C", mean("clbg")), ("LZ4 vs liblz4", mean("lz4")),
             ("Regex vs Rust regex", mean("regex"))]
    inference = []
    for precision in ("f32", "q8"):
        for model, label in MODELS[1:]:
            for threads in (1, 4, 8):
                row = select(rows, section="main", engine="B19", base="C-omp",
                             model=model, precision=precision, threads=threads)
                name = label.removeprefix("Stories ") + (" f32" if precision == "f32" else " 8-bit")
                inference.append((f"{name}, {threads} thread{'s' if threads > 1 else ''}", row))

    fig = plt.figure(figsize=(WIDTH, 5.85))
    ax = axis(fig, 2.1, 4.93, .51, .33, 24.5, [.5, 1, 2, 4, 8, 16], (.46, 18), 1)
    fig.text(.5, .026, "Blood speed / rival speed    (log scale, above 1 favors Blood)",
             ha="center", size=9)
    for x, label, marker, size, face in [(5.2, "Published", "o", 6.3, "white"),
                                         (6.07, "Ours", "D", 3.5, "black")]:
        scale = ax.get_position()
        xpos = ((x-.102)/WIDTH - scale.x0) / scale.width
        ax.plot(xpos, -1, marker=marker, ms=size, color="black", mew=.85,
                mfc=face, transform=ax.get_yaxis_transform(), clip_on=False)
        text_at(ax, x, -1, label, weight="bold", size=8)
    for first, heading, data in [
        (0, "Vendor · Blood 0.0.22 here", group),
        (9.25, "Vendor · geometric means", means),
        (13.50, "Blood 0.0.19 vs OpenMP C", inference),
    ]:
        text_at(ax, .05, first-1, heading, weight="bold")
        for i, (label, row) in enumerate(data):
            y = first + i
            old, new = row["published"], row["ratio"]
            text_at(ax, .05, y, label)
            text_at(ax, 5.82, y, f"{old:.3f}" if new else f"{old:.2f}", "right")
            text_at(ax, 6.42, y, f"{new:.3f}" if new else "No test", "right")
            if new is not None:
                ax.plot([old, new], [y, y], color=".45", lw=1.2)
            ax.plot(old, y, "o", ms=6.3, mew=.85, color="black", mfc="white")
            if new is not None:
                ax.plot(new, y, "D", ms=3.5, mew=.6, color="black")
    save(fig, "claims")


def placement(rows):
    fig = plt.figure(figsize=(WIDTH, 3.52))
    ax = axis(fig, 3.30, 5.72, .51, .47, 12.4, [-20, -15, -10, -5, 0, 5], (-21, 8))
    ax.set_xlabel("Change in throughput (%)")
    for x, title, align in [(.04, "f32 model", "left"), (.95, "Engine", "left"),
                            (2.52, "Aligned", "right"), (3.16, "+16 B", "right"),
                            (4.51, "Offset vs aligned, 95% intervals", "center"),
                            (6.43, "Change", "right")]:
        text_at(ax, x, -1.1, title, align, weight="bold", size=8)
    text_at(ax, 2.60, -1.99, "Tokens/s", "center", weight="bold", size=8)
    for j, (model, name) in enumerate(MODELS):
        first = 4.7 * j
        if j:
            fig.add_artist(Line2D([.01, .99], [first-.85] * 2, color=".72", lw=.55,
                                  transform=mpl.transforms.blended_transform_factory(
                                      fig.transFigure, ax.transData)))
        text_at(ax, .04, first, name, weight="bold", size=8)
        for i, (code, engine) in enumerate([("C", "C"), ("Rust", "Rust"),
                                            ("B19", "Blood 0.0.19"), ("B22", "Blood 0.0.22")]):
            r = select(rows, section="placement", model=model, precision="f32",
                       engine=code+"-16", base=code+"-0")
            y = first + i
            if i == 0:
                text_at(ax, .04, first + 1, f"{r['n']} rounds", size=8, color=".3")
            text_at(ax, .95, y, engine)
            text_at(ax, 2.52, y, f"{r['base_median']:.1f}", "right")
            text_at(ax, 3.16, y, f"{r['engine_median']:.1f}", "right")
            text_at(ax, 6.43, y, f"{100*(r['ratio']-1):+.1f}%".replace("-", "−"), "right")
            interval(ax, y, r)
    save(fig, "placement")


def q8(rows):
    variants = [
        ("B19", "Blood, eight blocks"),
        ("B19-scalar", "Blood, scalar wrap"),
        ("B19-block", "Blood, vector sum"),
        ("B19-checked", "Blood, checked sum"),
        ("Rust", "Rust"),
        ("C-omp", "C, OpenMP"),
        ("C-lanes", "C, lane sums"),
        ("C-maddubs", "C, vpmaddubsw"),
    ]
    # A dagger is accurate only where the two Stories models disagree with
    # the reference at both thread counts, and the synthetic model agrees.
    mismatches = {r["engine"] for r in rows
                  if r["section"] == "kernels" and not r["same_tokens"]}
    fig = plt.figure(figsize=(WIDTH, 3.60))
    for j, (model, name) in enumerate(MODELS):
        left = 1.48 + j*1.70
        ax = axis(fig, left, left+1.55, .69, .5, 7.4, [-50, -25, 0, 15], (-56, 17))
        ax.axvspan(-39, -34, color=".79", lw=0, zorder=0)
        text_at(ax, left+.775, -1, name, "center", weight="bold")
        ax.axhline(3.7, color=".70", lw=.6, zorder=0)
        for i, (engine, label) in enumerate(variants):
            y = i + (.4 if i >= 4 else 0)
            if j == 0:
                text_at(ax, .035, y, label + (" †" if engine in mismatches else ""))
            for t, offset, shape, color in [(1, -.18, "o", "black"), (4, .18, "s", "white")]:
                r = select(rows, section="kernels", base="C", engine=engine, model=model,
                           precision="q8", threads=t)
                if (not r["same_tokens"]) != (engine in mismatches and j > 0):
                    raise ValueError("Token disagreement differs across Stories runs")
                interval(ax, y+offset, r, shape, color)
    whisker = Line2D([], [], lw=1, marker="|", ms=5.2, color="black", label="95% interval")
    fig.legend(handles=[
        Line2D([], [], ls="none", marker="o", ms=3.2, color="black", label="1 thread"),
        Line2D([], [], ls="none", marker="s", ms=3.2, color="black", mfc="white", label="4 threads"),
        whisker,
        Patch(facecolor=".79", label="Preprint, Blood 34–39% below C"),
    ], ncol=4, frameon=False, loc="upper center", handlelength=1.25, columnspacing=1.8,
        handler_map={whisker: HandlerLine2D(numpoints=2)},
        handletextpad=.55, borderaxespad=.3)
    fig.text(.5, .093, "Change in 8-bit throughput vs C with a thread pool (%)", ha="center", size=9)
    fig.text(.5, .025, "†  Tokens differ from C on both Stories models. Blood 0.0.19 uses one block at a time in rows 2–4.",
             ha="center", size=8)
    save(fig, "q8")


if __name__ == "__main__":
    rows = json.loads((HERE / "out" / "numbers.json").read_text())["rows"]
    claims(rows)
    placement(rows)
    q8(rows)

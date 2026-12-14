"""
plot_tradeoff.py — the relevance/coverage trade-off across the sweeps.

Milestone BP2. Every diversification setting gives up some NDCG in the
hope of buying alpha-NDCG. The plot puts both on one pair of axes so the
exchange rate is visible: how much relevance each setting spent, and
what coverage it bought with it.

The baseline sits at the origin of the trade (it spends nothing). A
setting that worked would sit up and to the left of it. None do, which
is the point of the figure.

Decomposition and concatenation are shown for scale. They are not
diversifiers and do not re-rank for novelty; they change the query.

    python src/plot_tradeoff.py
    python src/plot_tradeoff.py --out figures/tradeoff.png
"""

import argparse
import json
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RESULTS = Path("data/results.json")

FAMILIES = {
    "mmr":  ("MMR",            [("mmr_l1", "1.0"), ("mmr_l08", "0.8"),
                                ("mmr_l05", "0.5"), ("mmr_l02", "0.2"),
                                ("mmr_l01", "0.1")]),
    "mmrs": ("MMR, stretched", [("mmrs_l1", "1.0"), ("mmrs_l08", "0.8"),
                                ("mmrs_l05", "0.5"), ("mmrs_l02", "0.2"),
                                ("mmrs_l01", "0.1")]),
    "dpp":  ("DPP",            [("dpp_t099", "0.99"), ("dpp_t09", "0.9"),
                                ("dpp_t08", "0.8"), ("dpp_t05", "0.5"),
                                ("dpp_t02", "0.2")]),
}
STYLE = {"mmr": ("#1f4e79", "o", "-"),
         "mmrs": ("#7a9cc6", "s", "--"),
         "dpp": ("#b4651a", "^", "-")}


def means(results, name):
    per = results[name]
    qs = sorted(per)
    return (st.mean(per[q]["ndcg"] for q in qs),
            st.mean(per[q]["alpha_ndcg"] for q in qs))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="figures/tradeoff.png")
    ap.add_argument("--all", action="store_true",
                    help="Also plot decomposition and concatenation.")
    args = ap.parse_args()

    results = json.loads(RESULTS.read_text(encoding="utf-8"))["systems"]
    base_ndcg, base_alpha = means(results, "bm25")

    fig, ax = plt.subplots(figsize=(7.2, 5.0), dpi=200)

    # The baseline's own level, so "worse than doing nothing" is a region
    # on the chart rather than a sentence in the caption.
    ax.axhline(base_alpha, color="#999999", lw=1, ls=":", zorder=1)
    ax.axvline(0, color="#999999", lw=1, ls=":", zorder=1)
    ax.text(0.004, base_alpha + 0.0015, "BM25 baseline: spend nothing, get 0.615",
            fontsize=8, color="#555555")

    for fam, (label, members) in FAMILIES.items():
        colour, marker, line = STYLE[fam]
        xs, ys = [], []
        for name, setting in members:
            if name not in results:
                continue
            n, a = means(results, name)
            x = base_ndcg - n          # NDCG given up
            xs.append(x)
            ys.append(a)
            ax.annotate(setting, (x, a), textcoords="offset points",
                        xytext=(5, -9), fontsize=7, color=colour)
        ax.plot(xs, ys, line, color=colour, marker=marker, ms=5,
                lw=1.4, label=label, zorder=3)

    # Decomposition and concatenation are plotted only on request. They
    # gain relevance rather than spending it, so including them stretches
    # the x-axis by an order of magnitude and flattens the sweeps, which
    # are what this figure exists to show.
    off = []
    for name, label, colour in (("decomp", "Decomposition + RRF", "#2f6f4f"),
                                ("concat", "Concatenation", "#6aa88a")):
        if name not in results:
            continue
        n, a = means(results, name)
        if args.all:
            ax.plot(base_ndcg - n, a, "*", ms=13, color=colour,
                    label=label, zorder=4)
        else:
            off.append(f"{label} at ({base_ndcg - n:+.3f}, {a:.3f})")
    if off:
        ax.text(0.985, 0.93, "off this chart:\n" + "\n".join(off),
                transform=ax.transAxes, ha="right", va="top", fontsize=7.5,
                color="#2f6f4f", linespacing=1.5)

    ax.set_xlabel("NDCG@10 given up relative to BM25")
    ax.set_ylabel("alpha-NDCG@10 achieved")
    ax.set_title("What each diversification setting spent, and what it bought")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.15)
    fig.tight_layout()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"wrote {out}")

    print("\nmatched-cost table (sorted by NDCG given up)")
    print(f"  {'NDCG lost':>10}  {'system':<12}{'alpha-NDCG':>11}")
    rows = []
    for _, members in FAMILIES.values():
        for name, _ in members:
            if name in results:
                n, a = means(results, name)
                rows.append((base_ndcg - n, name, a))
    for lost, name, alpha in sorted(rows):
        flag = "" if alpha >= base_alpha else "  below baseline"
        print(f"  {lost:>10.4f}  {name:<12}{alpha:>11.4f}{flag}")


if __name__ == "__main__":
    main()

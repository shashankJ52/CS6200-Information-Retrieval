"""
failure_analysis.py — which queries a system helped, which it hurt, and why.

Milestone AM3. A mean improvement hides a wide spread: some queries gain
most of a point of alpha-NDCG and others lose ground. An average over
seventeen queries is not a finding on its own; what separates the two
groups is.

Runs against any system in data/results.json, compared to a baseline.
The default pair is decomposition against BM25. Pass --system mmr_l05 to
run the same analysis for diversification, which is what AM3 asks for.

The script reports, per query, the quantities that could plausibly
explain the split:

  headroom      how far the baseline was from reaching every facet. If a
                system works by finding sub-topics the baseline missed,
                this should predict the gain.

  pool ceiling  the share of a query's facets that have at least one
                relevant document in the pool. A facet with no documents
                cannot be reached by any formulation, so a query with a
                low ceiling is bounded before any system runs.

  dilution      how many sub-queries were fused (decomposition only).
                Fusing nine rankings of the same 37 documents averages
                harder than fusing three, which should cost most where
                the original ranking was already good.

Then it prints the top and bottom N with their actual documents, so the
write-up can quote a case rather than assert a pattern.

    python src/failure_analysis.py
    python src/failure_analysis.py --n 5
    python src/failure_analysis.py --system mmr_l05
    python src/failure_analysis.py --system dpp_t09 --baseline bm25
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from facet_recovery import spearman  # noqa: E402

QUERIES = Path("data/queries/queries.json")
POOLS = Path("data/pools")
QRELS = Path("data/qrels/qrels.json")
DECOMP = Path("data/decompositions.json")
RESULTS = Path("data/results.json")
RUNS = Path("data/runs")

# Systems whose rankings come from fused sub-queries. Only these have
# sub-queries to print or to correlate against.
SUBQUERY_SYSTEMS = {"decomp", "concat"}


def load_run(name):
    path = RUNS / f"{name}.run"
    if not path.exists():
        sys.exit(f"No run file at {path}. Run that system first.")
    ranked = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        p = line.split()
        ranked.setdefault(p[0], []).append((int(p[3]), p[2]))
    return {q: [d for _, d in sorted(v)] for q, v in ranked.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=3,
                    help="How many queries to show in detail at each end.")
    ap.add_argument("--system", default="decomp",
                    help="System to analyse (default: decomp).")
    ap.add_argument("--baseline", default="bm25",
                    help="System to compare against (default: bm25).")
    args = ap.parse_args()

    sysname, basename = args.system, args.baseline

    queries = {q["query_id"]: q for q in
               json.loads(QUERIES.read_text(encoding="utf-8"))}
    results = json.loads(RESULTS.read_text(encoding="utf-8"))["systems"]

    for name in (sysname, basename):
        if name not in results:
            sys.exit(f"'{name}' is not in results.json. "
                     f"Available: {', '.join(sorted(results))}")

    uses_subs = sysname in SUBQUERY_SYSTEMS
    subs_of = {}
    if uses_subs:
        subs_of = {d["query_id"]: d["sub_queries"] for d in
                   json.loads(DECOMP.read_text(encoding="utf-8"))["decompositions"]}

    labels, titles = {}, {}
    for j in json.loads(QRELS.read_text(encoding="utf-8"))["judgments"]:
        if j["grade"] > 0:
            labels[(j["query_id"], j["doc_id"])] = (j["grade"], j["facets"])

    for qid in queries:
        pool = json.loads((POOLS / f"{qid}.json").read_text(encoding="utf-8"))
        for c in pool["candidates"]:
            titles[(qid, c["doc_id"])] = c["title"]

    base_run, sys_run = load_run(basename), load_run(sysname)

    rows = []
    for qid, q in queries.items():
        n_f = len(q["facets"])
        rel = [(d, g, f) for (qq, d), (g, f) in labels.items() if qq == qid]

        # A facet is in the pool if any relevant document carries it.
        in_pool = sum(1 for i in range(n_f)
                      if any(f[i] for _, _, f in rel)) / n_f

        gain = (results[sysname][qid]["alpha_ndcg"]
                - results[basename][qid]["alpha_ndcg"])
        base = results[basename][qid]["alpha_ndcg"]

        rows.append({
            "qid": qid, "query": q["query"], "n_facets": n_f,
            "n_rel": len(rel), "ceiling": in_pool,
            "headroom": 1.0 - base, "base": base,
            "n_subs": len(subs_of[qid]) if uses_subs else 0,
            "gain": gain,
        })

    rows.sort(key=lambda r: -r["gain"])

    helped = sum(1 for r in rows if r["gain"] > 1e-9)
    hurt = sum(1 for r in rows if r["gain"] < -1e-9)

    print(f"\n{sysname} vs {basename}   "
          f"({helped} of {len(rows)} queries improved, {hurt} got worse)")

    sub_col = f"{'subs':>5} " if uses_subs else ""
    print(f"\n{'query':6} {'base':>6} {'gain':>7} {'head':>6} {'ceil':>6} "
          f"{sub_col}{'rel':>4}  question")
    print("-" * 86)
    for r in rows:
        subs = f"{r['n_subs']:>5} " if uses_subs else ""
        print(f"{r['qid']:6} {r['base']:>6.3f} {r['gain']:>+7.3f} "
              f"{r['headroom']:>6.2f} {r['ceiling']:>6.2f} "
              f"{subs}{r['n_rel']:>4}  {r['query'][:40]}")

    gains = [r["gain"] for r in rows]
    checks = [("headroom", "headroom in the baseline score"),
              ("ceiling", "share of facets present in the pool"),
              ("n_rel", "relevant documents in the pool")]
    if uses_subs:
        checks.insert(2, ("n_subs", "number of sub-queries fused"))

    print("\ncorrelations with the alpha-NDCG gain")
    for key, label in checks:
        values = [r[key] for r in rows]
        rho = spearman(values, gains)
        if np.isnan(rho):
            # Constant across every query, so there is nothing to
            # correlate. Worth saying rather than printing nan: a
            # ceiling of 1.00 everywhere is itself informative.
            print(f"  {label:<38} constant at {values[0]:.2f}, "
                  f"no variation to correlate")
        else:
            print(f"  {label:<38} rho {rho:+.3f}")

    # Only claim as many cases as actually exist. A system that helped
    # two queries has no third example, and padding the list with a
    # query it left unchanged would misreport the result.
    n_help = min(args.n, helped)
    n_hurt = min(args.n, hurt)

    print("\n" + "=" * 86)
    if n_help:
        print(f"THE {n_help} QUERIES IT HELPED MOST")
        print("=" * 86)
        show(rows[:n_help], subs_of, labels, titles,
             base_run, sys_run, basename, sysname, uses_subs)
    else:
        print("IT HELPED NO QUERIES")
        print("=" * 86)
    if n_help < args.n:
        print(f"\n  Only {helped} of {len(rows)} queries improved, so fewer "
              f"than the {args.n} requested are shown.")

    print("\n" + "=" * 86)
    print(f"THE {n_hurt} QUERIES IT HURT MOST")
    print("=" * 86)
    show(rows[-n_hurt:][::-1] if n_hurt else [], subs_of, labels, titles,
         base_run, sys_run, basename, sysname, uses_subs)


def show(rows, subs_of, labels, titles, base_run, sys_run,
         basename, sysname, uses_subs):
    """Print each query's detail and how its top 5 changed."""
    for r in rows:
        qid = r["qid"]
        print(f"\n{qid}  {r['query']}")
        print(f"  alpha-NDCG {r['base']:.3f} -> "
              f"{r['base'] + r['gain']:.3f}   ({r['gain']:+.3f})")
        detail = (f"  {r['n_facets']} facets, {r['n_rel']} relevant in pool")
        if uses_subs:
            detail += f", {r['n_subs']} sub-queries"
        print(detail)

        if uses_subs:
            print("\n  sub-queries:")
            for s in subs_of[qid]:
                print(f"    {s[:76]}")

        left = f"{basename} top 5"
        print(f"\n  {'':4} {left:<46} {sysname} top 5")
        for i in range(5):
            a, b = base_run[qid][i], sys_run[qid][i]
            ga, fa = labels.get((qid, a), (0, []))
            gb, fb = labels.get((qid, b), (0, []))
            ta = f"[{ga}]{''.join(str(x) for x in fa) or '---'} {titles[(qid, a)][:33]}"
            tb = f"[{gb}]{''.join(str(x) for x in fb) or '---'} {titles[(qid, b)][:33]}"
            mark = " " if a == b else "*"
            print(f"  {i + 1:>2}{mark} {ta:<46} {tb}")

        print("\n  [grade] then the facet vector; * marks a changed slot")


if __name__ == "__main__":
    main()

"""
failure_analysis.py — which queries decomposition helped, which it hurt, and why.

Milestone AM3. The mean improvement of 0.194 hides a wide spread: some
queries gain most of a point of alpha-NDCG and others lose ground. An
average over seventeen queries is not a finding on its own; what
separates the two groups is.

The script reports, per query, the quantities that could plausibly
explain the split:

  headroom      how far the original query was from reaching every
                facet. If decomposition works by finding sub-topics the
                query missed, this should predict the gain.

  pool ceiling  the share of a query's facets that have at least one
                relevant document in the pool. A facet with no
                documents cannot be reached by any formulation, so a
                query with a low ceiling is bounded before any system
                runs.

  dilution      how many sub-queries were fused. Fusing nine rankings
                of the same 37 documents averages harder than fusing
                three, which should cost most where the original
                ranking was already good.

Then it prints the top and bottom three with their actual documents, so
the write-up can quote a case rather than assert a pattern.

    python src/failure_analysis.py
    python src/failure_analysis.py --n 5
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


def load_run(name):
    ranked = {}
    for line in (RUNS / f"{name}.run").read_text(encoding="utf-8").splitlines():
        p = line.split()
        ranked.setdefault(p[0], []).append((int(p[3]), p[2]))
    return {q: [d for _, d in sorted(v)] for q, v in ranked.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=3,
                    help="How many queries to show in detail at each end.")
    args = ap.parse_args()

    queries = {q["query_id"]: q for q in
               json.loads(QUERIES.read_text(encoding="utf-8"))}
    subs_of = {d["query_id"]: d["sub_queries"] for d in
               json.loads(DECOMP.read_text(encoding="utf-8"))["decompositions"]}
    results = json.loads(RESULTS.read_text(encoding="utf-8"))["systems"]

    labels, titles = {}, {}
    for j in json.loads(QRELS.read_text(encoding="utf-8"))["judgments"]:
        if j["grade"] > 0:
            labels[(j["query_id"], j["doc_id"])] = (j["grade"], j["facets"])

    for qid in queries:
        pool = json.loads((POOLS / f"{qid}.json").read_text(encoding="utf-8"))
        for c in pool["candidates"]:
            titles[(qid, c["doc_id"])] = c["title"]

    bm25, decomp = load_run("bm25"), load_run("decomp")

    rows = []
    for qid, q in queries.items():
        n_f = len(q["facets"])
        rel = [(d, g, f) for (qq, d), (g, f) in labels.items() if qq == qid]

        # A facet is in the pool if any relevant document carries it.
        in_pool = sum(1 for i in range(n_f)
                      if any(f[i] for _, _, f in rel)) / n_f

        gain = (results["decomp"][qid]["alpha_ndcg"]
                - results["bm25"][qid]["alpha_ndcg"])
        base = results["bm25"][qid]["alpha_ndcg"]

        rows.append({
            "qid": qid, "query": q["query"], "n_facets": n_f,
            "n_rel": len(rel), "ceiling": in_pool,
            "headroom": 1.0 - base, "base": base,
            "n_subs": len(subs_of[qid]), "gain": gain,
        })

    rows.sort(key=lambda r: -r["gain"])

    print(f"\n{'query':6} {'base':>6} {'gain':>7} {'head':>6} {'ceil':>6} "
          f"{'subs':>5} {'rel':>4}  question")
    print("-" * 86)
    for r in rows:
        print(f"{r['qid']:6} {r['base']:>6.3f} {r['gain']:>+7.3f} "
              f"{r['headroom']:>6.2f} {r['ceiling']:>6.2f} "
              f"{r['n_subs']:>5} {r['n_rel']:>4}  {r['query'][:40]}")

    gains = [r["gain"] for r in rows]
    print("\ncorrelations with the alpha-NDCG gain")
    for key, label in (("headroom", "headroom in the baseline score"),
                       ("ceiling", "share of facets present in the pool"),
                       ("n_subs", "number of sub-queries fused"),
                       ("n_rel", "relevant documents in the pool")):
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

    print("\n" + "=" * 86)
    print(f"THE {args.n} QUERIES IT HELPED MOST")
    print("=" * 86)
    show(rows[:args.n], queries, subs_of, labels, titles, bm25, decomp)

    print("\n" + "=" * 86)
    print(f"THE {args.n} QUERIES IT HURT MOST")
    print("=" * 86)
    show(rows[-args.n:][::-1], queries, subs_of, labels, titles, bm25, decomp)


def show(rows, queries, subs_of, labels, titles, bm25, decomp):
    """Print each query's sub-queries and how its top 5 changed."""
    for r in rows:
        qid = r["qid"]
        print(f"\n{qid}  {r['query']}")
        print(f"  alpha-NDCG {r['base']:.3f} -> "
              f"{r['base'] + r['gain']:.3f}   ({r['gain']:+.3f})")
        print(f"  {r['n_facets']} facets, {r['n_rel']} relevant in pool, "
              f"{r['n_subs']} sub-queries")

        print("\n  sub-queries:")
        for s in subs_of[qid]:
            print(f"    {s[:76]}")

        print(f"\n  {'':4} {'BM25 top 5':<46} {'decomposition top 5'}")
        for i in range(5):
            a, b = bm25[qid][i], decomp[qid][i]
            ga, fa = labels.get((qid, a), (0, []))
            gb, fb = labels.get((qid, b), (0, []))
            ta = f"[{ga}]{''.join(str(x) for x in fa) or '---'} {titles[(qid, a)][:33]}"
            tb = f"[{gb}]{''.join(str(x) for x in fb) or '---'} {titles[(qid, b)][:33]}"
            mark = " " if a == b else "*"
            print(f"  {i + 1:>2}{mark} {ta:<46} {tb}")

        print("\n  [grade] then the facet vector; * marks a changed slot")


if __name__ == "__main__":
    main()
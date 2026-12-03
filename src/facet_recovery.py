"""
facet_recovery.py — did the blind sub-queries actually reach the facets?

Milestone A3's second half. The model was shown only the query string,
never the gold facets, so there is no guarantee its sub-queries line up
with them at all. This measures whether they did, and whether that
explains where decomposition helped.

A sub-query is counted as reaching a facet when its own top-k ranking of
the pool contains a relevant document carrying that facet. That is a
behavioural test rather than a textual one: it asks what the sub-query
actually retrieves, not whether its wording resembles the facet's
definition. Judging wording would mean deciding whether "prompt tuning"
counts as "prompt-based adaptation", which is exactly the kind of call
the whole project exists to avoid making by hand.

Two numbers come out of it:

  recovery   the share of a query's facets reached by at least one
             sub-query, against the share the original query reaches on
             its own. The gap is what decomposition added.

  orphans    facets no sub-query reached. These are the sub-topics the
             model did not think to ask about, and they bound how much
             coverage any fusion of those sub-queries could achieve.

Recovery is then correlated against the per-query change in alpha-NDCG.
Spearman rather than Pearson, because seventeen points with a possible
ceiling at 1.0 is not a setting where a linear fit means much.

    python src/facet_recovery.py
    python src/facet_recovery.py --depth 10
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "systems"))
from bm25_index import Index, tokenize  # noqa: E402

QUERIES = Path("data/queries/queries.json")
POOLS = Path("data/pools")
QRELS = Path("data/qrels/qrels.json")
DECOMP = Path("data/decompositions.json")
RESULTS = Path("data/results.json")

DEPTH = 5


def spearman(x, y):
    """Rank correlation. Ties get average ranks, as usual."""
    def ranks(v):
        order = np.argsort(v)
        r = np.empty(len(v), dtype=float)
        r[order] = np.arange(len(v), dtype=float)
        # average the ranks of tied values
        for val in np.unique(v):
            m = v == val
            if m.sum() > 1:
                r[m] = r[m].mean()
        return r

    rx, ry = ranks(np.asarray(x, float)), ranks(np.asarray(y, float))
    rx, ry = rx - rx.mean(), ry - ry.mean()
    denom = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / denom) if denom > 0 else float("nan")


def facets_reached(index, row_of, doc_ids, labels, qid, text, depth):
    """Which facet indices appear among a query string's top-k relevant hits."""
    scores = index.bm25.get_scores(tokenize(text))
    order = np.argsort([-scores[row_of[d]] for d in doc_ids], kind="stable")

    reached = set()
    for i in order[:depth]:
        vec = labels.get((qid, doc_ids[i]))
        if vec:
            reached.update(j for j, v in enumerate(vec) if v)
    return reached


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--depth", type=int, default=DEPTH,
                    help="Top-k of each sub-query's own ranking.")
    args = ap.parse_args()

    queries = {q["query_id"]: q for q in
               json.loads(QUERIES.read_text(encoding="utf-8"))}
    subs_of = {d["query_id"]: d["sub_queries"] for d in
               json.loads(DECOMP.read_text(encoding="utf-8"))["decompositions"]}

    labels = {}
    for j in json.loads(QRELS.read_text(encoding="utf-8"))["judgments"]:
        if j["grade"] > 0:
            labels[(j["query_id"], j["doc_id"])] = j["facets"]

    results = json.loads(RESULTS.read_text(encoding="utf-8"))["systems"]

    index = Index.build(verbose=False)
    row_of = {d["doc_id"]: i for i, d in enumerate(index.docs)}

    print(f"\nsub-query top-{args.depth} is used to decide what a sub-query reaches\n")
    print(f"  {'query':6} {'facets':>6} {'subs':>5} {'base':>6} {'decomp':>7} "
          f"{'gain':>6}  {'a-NDCG':>8}  orphans")
    print("  " + "-" * 72)

    rows = []
    for qid, q in queries.items():
        n_f = len(q["facets"])
        pool = json.loads((POOLS / f"{qid}.json").read_text(encoding="utf-8"))
        doc_ids = [c["doc_id"] for c in pool["candidates"]]

        base = facets_reached(index, row_of, doc_ids, labels, qid,
                              q["query"], args.depth)

        union, per_facet = set(), {i: 0 for i in range(n_f)}
        for sub in subs_of[qid]:
            got = facets_reached(index, row_of, doc_ids, labels, qid,
                                 sub, args.depth)
            union |= got
            for i in got:
                per_facet[i] += 1

        orphan = [q["facets"][i]["id"] for i in range(n_f) if per_facet[i] == 0]
        d_alpha = (results["decomp"][qid]["alpha_ndcg"]
                   - results["bm25"][qid]["alpha_ndcg"])

        b, d = len(base) / n_f, len(union) / n_f
        rows.append((qid, n_f, len(subs_of[qid]), b, d, d - b, d_alpha, orphan))

        print(f"  {qid:6} {n_f:>6} {len(subs_of[qid]):>5} {b:>6.2f} "
              f"{d:>7.2f} {d - b:>+6.2f}  {d_alpha:>+8.3f}  "
              f"{','.join(orphan) if orphan else '—'}")

    base_m = np.mean([r[3] for r in rows])
    dec_m = np.mean([r[4] for r in rows])
    gains = [r[5] for r in rows]
    alphas = [r[6] for r in rows]

    print("  " + "-" * 72)
    print(f"  {'mean':6} {'':>6} {'':>5} {base_m:>6.2f} {dec_m:>7.2f} "
          f"{dec_m - base_m:>+6.2f}  {np.mean(alphas):>+8.3f}")

    n_orphan = sum(len(r[7]) for r in rows)
    total_f = sum(r[1] for r in rows)
    print(f"\n  facets reached by the original query alone: {base_m:.1%}")
    print(f"  facets reached by at least one sub-query:   {dec_m:.1%}")
    print(f"  orphan facets: {n_orphan} of {total_f} "
          f"({n_orphan / total_f:.1%}) were never reached by any sub-query")

    rho = spearman(gains, alphas)

    # Undefined when every query has the same recovery gain, which
    # happens if the original queries already reach every facet. That is
    # a finding about the pool, not a weak correlation, so it must not
    # fall through to either interpretation below.
    if np.isnan(rho):
        print("\n  Correlation undefined: recovery gain is identical across")
        print("  every query, so there is no variation to correlate. Check")
        print("  whether the original queries already reach every facet at")
        print(f"  top-{args.depth}; if so, try a smaller depth.")
        return

    print(f"\n  Spearman correlation between recovery gain and "
          f"alpha-NDCG gain: {rho:+.3f}")

    if abs(rho) < 0.3:
        print("\n  Weak. Reaching more facets does not by itself explain where")
        print("  decomposition helped, which points at the other thing the")
        print("  sub-queries change: they supply vocabulary the original")
        print("  query lacked, which lifts relevance regardless of coverage.")
    else:
        print("\n  Recovery tracks the improvement, which is evidence that")
        print("  decomposition helps by reaching sub-topics rather than only")
        print("  by adding vocabulary.")

    print("\n  The model never saw the facets. Any alignment here is the")
    print("  model and the survey author independently dividing the same")
    print("  question, which is the circularity check the contract asks for.")


if __name__ == "__main__":
    main()
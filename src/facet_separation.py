"""
facet_separation.py — can embedding distance see the facets at all?

Every diversification method here assumes one thing: that two documents
covering the same subtopic sit closer in embedding space than two
covering different ones. If that assumption fails, MMR and DPP are
reordering on noise however carefully they are tuned.

The test is direct. Take every pair of relevant documents within a
query's pool, split the pairs by whether they share at least one gold
facet, and compare the two distributions of cosine similarity. The gap
between the means is the signal available to a diversifier. Its size
relative to the overall spread of similarities is what decides whether
that signal can survive being combined with a relevance score.

Also reported per query, because an aggregate can hide the case where
one or two queries have usable separation and the rest have none.

    python src/facet_separation.py
    python src/facet_separation.py --stretch
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "systems"))
from systems.common import load_candidates  # noqa: E402

QRELS = Path("data/qrels/qrels.json")


def collect(cands, labels, stretch):
    """Split within-pool pairs of relevant documents by facet overlap."""
    S = cands.similarity(stretch=stretch)
    rows = [(i, labels[(cands.query_id, d)])
            for i, d in enumerate(cands.doc_ids)
            if (cands.query_id, d) in labels]

    same, diff = [], []
    for a in range(len(rows)):
        for b in range(a + 1, len(rows)):
            (i, fa), (j, fb) = rows[a], rows[b]
            shares = any(x and y for x, y in zip(fa, fb))
            (same if shares else diff).append(S[i, j])
    return np.array(same), np.array(diff), S


def cohens_d(a, b):
    """Standardised mean difference, pooled standard deviation.

    Reported because the raw gap is hard to read on its own: a
    separation of 0.01 means something different when similarities vary
    by 0.2 than when they vary by 0.002. By the usual convention 0.2 is
    a small effect, 0.5 medium, 0.8 large.
    """
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    va, vb = a.var(ddof=1), b.var(ddof=1)
    pooled = np.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb)
                     / (len(a) + len(b) - 2))
    return (a.mean() - b.mean()) / pooled if pooled > 0 else float("nan")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stretch", action="store_true",
                    help="Use per-query stretched similarities.")
    args = ap.parse_args()

    labels = {}
    for j in json.loads(QRELS.read_text(encoding="utf-8"))["judgments"]:
        if j["grade"] > 0:
            labels[(j["query_id"], j["doc_id"])] = j["facets"]

    candidates = load_candidates(verbose=False)

    print(f"\n{'query':6} {'pairs':>6} {'same':>7} {'diff':>7} "
          f"{'gap':>8} {'d':>7}")
    print("-" * 46)

    all_same, all_diff, spreads = [], [], []
    per_query = []
    for c in candidates:
        same, diff, S = collect(c, labels, args.stretch)
        spreads.append(S[np.triu_indices(len(S), 1)])
        if len(same) == 0 or len(diff) == 0:
            # One of the two groups is empty: either every relevant pair
            # shares a facet, or none does. No comparison is possible.
            note = "all same" if len(diff) == 0 else "all different"
            print(f"{c.query_id:6} {len(same) + len(diff):>6} "
                  f"{'—':>7} {'—':>7} {'—':>8} {'—':>7}  {note}")
            continue
        gap = same.mean() - diff.mean()
        d = cohens_d(same, diff)
        per_query.append((c.query_id, gap, d))
        all_same.append(same)
        all_diff.append(diff)
        print(f"{c.query_id:6} {len(same) + len(diff):>6} "
              f"{same.mean():>7.4f} {diff.mean():>7.4f} "
              f"{gap:>+8.4f} {d:>+7.2f}")

    same = np.concatenate(all_same)
    diff = np.concatenate(all_diff)
    spread = np.concatenate(spreads)
    gap = same.mean() - diff.mean()
    rng = spread.max() - spread.min()

    print("-" * 46)
    print(f"{'all':6} {len(same) + len(diff):>6} "
          f"{same.mean():>7.4f} {diff.mean():>7.4f} "
          f"{gap:>+8.4f} {cohens_d(same, diff):>+7.2f}")

    print(f"\nwithin-pool cosine: min {spread.min():.3f} "
          f"median {np.median(spread):.3f} max {spread.max():.3f} "
          f"(range {rng:.3f})")
    print(f"facet signal as a share of that range: {abs(gap) / rng:.1%}")

    helps = sum(1 for _, g, _ in per_query if g > 0)
    print(f"\nqueries where same-facet pairs are more similar: "
          f"{helps} of {len(per_query)}")

    print("\nA novelty penalty demotes whichever candidate is most similar to\n"
          "something already ranked. That is the right move only if similarity\n"
          "tracks facet overlap. A positive gap means it weakly does; what\n"
          "matters is whether the gap is large enough to survive being added\n"
          "to a relevance score on the same scale.")


if __name__ == "__main__":
    main()
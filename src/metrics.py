"""
metrics.py — NDCG, alpha-NDCG and subtopic recall.

Three metrics, measuring different things:

  NDCG@k        relevance only. A ranking of ten near-identical strong
                papers scores perfectly.

  alpha-NDCG@k  relevance discounted by redundancy. The second paper to
                cover a facet is worth (1-alpha) of the first, the third
                (1-alpha)^2, and so on. With alpha=0 it reduces to
                counting facet hits; with alpha=1 a facet is worth
                nothing once seen.

  S-recall@k    how many of the query's facets appear anywhere in the
                top k, ignoring rank entirely. Coarse, but it answers
                "did the user see the whole question" directly.

alpha-NDCG follows Clarke et al. (2008). Its ideal ranking is built
greedily: at each rank take whichever unused document has the highest
gain given what is already above it. Finding the true optimum is
NP-hard, and greedy is what the original paper and every published
implementation use, so a score here is comparable with the literature.

    python src/metrics.py --selftest
"""

import math

ALPHA = 0.5
K = 10


def dcg(gains):
    """Discounted cumulative gain. Rank i (1-based) is divided by log2(i+1)."""
    return sum(g / math.log2(i + 2) for i, g in enumerate(gains))


# --------------------------------------------------------------- NDCG

def ndcg_at_k(ranked, grades, k=K, exponential=True):
    """NDCG over relevance grades alone.

    ranked   doc_ids in rank order
    grades   {doc_id: 0|1|2}; anything unjudged counts as 0

    exponential uses the 2^g - 1 gain of Burges et al., standard in
    modern IR papers. Linear gain (g itself) is the trec_eval default;
    on a three-point scale the two rank systems almost identically, but
    the choice is recorded rather than left implicit.
    """
    gain = (lambda g: 2 ** g - 1) if exponential else (lambda g: g)

    actual = dcg([gain(grades.get(d, 0)) for d in ranked[:k]])
    ideal = dcg(sorted((gain(g) for g in grades.values()), reverse=True)[:k])
    return actual / ideal if ideal > 0 else 0.0


# --------------------------------------------------- alpha-NDCG

def _alpha_gains(ranked, facets, n_facets, alpha):
    """Gain at each rank, discounting facets already seen above it."""
    seen = [0] * n_facets
    gains = []
    for d in ranked:
        vec = facets.get(d) or [0] * n_facets
        g = sum(vec[i] * (1 - alpha) ** seen[i] for i in range(n_facets))
        for i in range(n_facets):
            seen[i] += vec[i]
        gains.append(g)
    return gains


def _greedy_ideal(facets, n_facets, k, alpha):
    """The greedy ideal ranking's gains, per Clarke et al.

    At each rank, pick the unused document whose gain is highest given
    the facets already covered. Ties go to the lexicographically first
    doc_id, so the ideal is deterministic and the same across runs.
    """
    seen = [0] * n_facets
    remaining = {d: v for d, v in facets.items() if any(v)}
    gains = []

    for _ in range(k):
        if not remaining:
            break
        best, best_g = None, -1.0
        for d in sorted(remaining):
            g = sum(remaining[d][i] * (1 - alpha) ** seen[i]
                    for i in range(n_facets))
            if g > best_g:
                best, best_g = d, g
        if best_g <= 0:
            break
        for i in range(n_facets):
            seen[i] += remaining[best][i]
        gains.append(best_g)
        del remaining[best]

    return gains


def alpha_ndcg_at_k(ranked, facets, n_facets, k=K, alpha=ALPHA):
    """alpha-NDCG.

    facets   {doc_id: [0/1 per facet]} for judged documents. A document
             absent from this map, or present with an all-zero vector,
             contributes no gain: unjudged and judged-irrelevant are
             treated identically, which is the usual pooling assumption.
    """
    actual = dcg(_alpha_gains(ranked[:k], facets, n_facets, alpha))
    ideal = dcg(_greedy_ideal(facets, n_facets, k, alpha))
    return actual / ideal if ideal > 0 else 0.0


# ------------------------------------------------------ S-recall

def s_recall_at_k(ranked, facets, n_facets, k=K):
    """Share of the query's facets covered anywhere in the top k."""
    if n_facets == 0:
        return 0.0
    covered = set()
    for d in ranked[:k]:
        for i, v in enumerate(facets.get(d) or []):
            if v:
                covered.add(i)
    return len(covered) / n_facets


# ------------------------------------------------------ self-test

def _selftest():
    """Cases worked out by hand before the code was written.

    Three documents, two facets:
        A = [1, 0]    B = [1, 0]    C = [0, 1]

    Expectations are written as the closed-form expressions derived on
    paper, not as decimals rounded from them. Writing 0.806573 for a
    value that is 0.8065738 turns a correct implementation into a
    failing test, and the arithmetic is what is being checked, not my
    rounding. The expressions use only the rank-2 discount d2 = 1/log2(3)
    and never call the functions under test, so nothing is circular.
    """
    ok = True
    d2 = 1 / math.log2(3)   # the rank-2 discount; rank 1 divides by log2(2) = 1

    def check(label, got, want, tol=1e-9):
        nonlocal ok
        good = abs(got - want) < tol
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {label:<44} {got:.6f}  (want {want:.6f})")

    facets = {"A": [1, 0], "B": [1, 0], "C": [0, 1]}
    NF = 2

    print("\nalpha-NDCG@2, alpha=0.5")

    # Run [A, B] — both cover F1, so B is discounted.
    #   rank 1: A, F1 unseen       gain = 0.5^0 = 1
    #   rank 2: B, F1 seen once    gain = 0.5^1 = 0.5
    #   DCG   = 1 + 0.5 * d2
    # Ideal greedily picks A (gain 1), then C (gain 1, F2 still unseen):
    #   DCG   = 1 + 1 * d2
    check("[A,B] redundant, one facet covered",
          alpha_ndcg_at_k(["A", "B"], facets, NF, k=2),
          (1 + 0.5 * d2) / (1 + d2))

    # Run [A, C] is exactly the greedy ideal.
    check("[A,C] both facets covered",
          alpha_ndcg_at_k(["A", "C"], facets, NF, k=2), 1.0)

    # Reversing a tied-gain ideal must not change the score.
    check("[C,A] same set, other order",
          alpha_ndcg_at_k(["C", "A"], facets, NF, k=2), 1.0)

    print("\nalpha=0 removes the redundancy discount")
    # Every facet hit is worth 1 regardless of repetition, so [A,B]
    # reaches the ideal despite covering one facet twice.
    check("[A,B] with alpha=0",
          alpha_ndcg_at_k(["A", "B"], facets, NF, k=2, alpha=0.0), 1.0)

    print("\nalpha=1 makes a repeated facet worthless")
    #   rank 1: A gain 1;  rank 2: B gain 0^1 = 0  ->  DCG = 1
    check("[A,B] with alpha=1",
          alpha_ndcg_at_k(["A", "B"], facets, NF, k=2, alpha=1.0),
          1 / (1 + d2))

    print("\nunjudged documents earn nothing")
    # Z contributes no gain, so this must equal the alpha=1 case above.
    check("[A,Z] Z not in qrels",
          alpha_ndcg_at_k(["A", "Z"], facets, NF, k=2), 1 / (1 + d2))

    print("\nS-recall@2")
    check("[A,B] covers F1 only", s_recall_at_k(["A", "B"], facets, NF, k=2), 0.5)
    check("[A,C] covers both", s_recall_at_k(["A", "C"], facets, NF, k=2), 1.0)
    check("[A] alone", s_recall_at_k(["A"], facets, NF, k=2), 0.5)

    print("\nNDCG@3, exponential gain  (2^g - 1 gives 3, 1, 0)")
    grades = {"A": 2, "B": 1, "C": 0}
    # Ideal order [A,B,C]:  3 + 1*d2
    check("[A,B,C] is the ideal order",
          ndcg_at_k(["A", "B", "C"], grades, k=3), 1.0)
    # [B,A,C]:  1 + 3*d2
    check("[B,A,C] strong paper demoted",
          ndcg_at_k(["B", "A", "C"], grades, k=3),
          (1 + 3 * d2) / (3 + d2))

    print("\nNDCG@3, linear gain  (g itself gives 2, 1, 0)")
    # Ideal 2 + 1*d2;  [B,A,C] gives 1 + 2*d2
    check("[B,A,C] linear",
          ndcg_at_k(["B", "A", "C"], grades, k=3, exponential=False),
          (1 + 2 * d2) / (2 + d2))

    print("\nthe demotion costs more under exponential gain")
    # Sanity on the gain choice: widening the gap between grades 1 and 2
    # must punish putting the weaker paper first more, not less.
    e = ndcg_at_k(["B", "A", "C"], grades, k=3)
    l = ndcg_at_k(["B", "A", "C"], grades, k=3, exponential=False)
    good = e < l
    ok &= good
    print(f"  {'PASS' if good else 'FAIL'}  exponential {e:.6f} < linear {l:.6f}")

    print("\nedge cases")
    check("empty run", alpha_ndcg_at_k([], facets, NF), 0.0)
    check("no relevant documents at all",
          ndcg_at_k(["A"], {"A": 0, "B": 0}, k=2), 0.0)
    check("no facets ticked anywhere",
          alpha_ndcg_at_k(["A"], {"A": [0, 0]}, 2), 0.0)

    print("\n" + ("All self-tests passed." if ok else "FAILURES ABOVE."))
    return ok


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        raise SystemExit(0 if _selftest() else 1)
    print(__doc__)
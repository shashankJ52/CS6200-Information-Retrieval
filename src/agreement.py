"""
agreement.py — inter-annotator agreement on the doubly-judged sample.

Milestone AM3. Reports three things:

  Raw agreement       the share of documents both annotators labelled
                      identically. Easy to read, but inflated whenever
                      one label dominates: if 80% of documents are
                      relevant, two people guessing would agree 68% of
                      the time.

  Cohen's kappa       agreement corrected for that chance baseline.
                      Quadratic weights for the grade, because 0 against
                      2 is a worse disagreement than 0 against 1 and an
                      unweighted kappa treats them the same.

  Per-facet kappa     computed separately for each facet of each query,
                      then averaged. Facet agreement is usually lower
                      than grade agreement, and the facets where it is
                      lowest are the definitions worth rewriting.

    python src/agreement.py annotation/ir-self-*.json annotation/ir-peer-*.json
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

QUERIES = Path("data/queries/queries.json")

# Landis and Koch's conventional bands. Widely used, widely criticised as
# arbitrary; reported here only to make the number legible.
BANDS = [(0.81, "almost perfect"), (0.61, "substantial"), (0.41, "moderate"),
         (0.21, "fair"), (0.0, "slight"), (-1.0, "poor")]


def band(k):
    return next(label for lo, label in BANDS if k >= lo)


def kappa(pairs, categories, weights=None):
    """Cohen's kappa for paired labels.

    weights[i][j] is the cost of annotator A saying category i while B
    says j, scaled to 1.0 for the worst disagreement. Passing None gives
    the unweighted form, where every disagreement costs the same.
    """
    n = len(pairs)
    if n == 0:
        return None

    idx = {c: i for i, c in enumerate(categories)}
    k = len(categories)
    if weights is None:
        weights = [[0.0 if i == j else 1.0 for j in range(k)] for i in range(k)]

    observed = [[0] * k for _ in range(k)]
    for a, b in pairs:
        observed[idx[a]][idx[b]] += 1

    rows = [sum(observed[i]) / n for i in range(k)]
    cols = [sum(observed[i][j] for i in range(k)) / n for j in range(k)]

    dis_o = sum(weights[i][j] * observed[i][j] / n
                for i in range(k) for j in range(k))
    dis_e = sum(weights[i][j] * rows[i] * cols[j]
                for i in range(k) for j in range(k))

    # Both annotators used one category throughout: expected disagreement
    # is zero, so kappa is undefined. Perfect agreement on a constant is
    # not evidence of anything.
    if dis_e == 0:
        return 1.0 if dis_o == 0 else 0.0
    return 1 - dis_o / dis_e


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("exports", nargs=2, type=Path,
                    help="Two export files: yours and the peer's.")
    args = ap.parse_args()

    queries = {q["query_id"]: q for q in
               json.loads(QUERIES.read_text(encoding="utf-8"))}

    sets = []
    for path in args.exports:
        data = json.loads(path.read_text(encoding="utf-8"))
        sets.append((data.get("annotator", path.stem),
                     {(r["query_id"], r["doc_id"]): r for r in data["judgments"]}))
    (name_a, A), (name_b, B) = sets

    shared = sorted(set(A) & set(B))
    if not shared:
        raise SystemExit("No overlapping documents between the two files.")

    # Quadratic weights on a 3-point ordinal scale: 0 vs 1 costs 1/4 of
    # what 0 vs 2 costs.
    gw = [[((i - j) ** 2) / 4 for j in range(3)] for i in range(3)]

    grades = [(A[k]["grade"], B[k]["grade"]) for k in shared]
    raw = sum(1 for a, b in grades if a == b) / len(grades)
    k_lin = kappa(grades, [0, 1, 2])
    k_quad = kappa(grades, [0, 1, 2], gw)

    print(f"\n{name_a} vs {name_b}")
    print(f"{len(shared)} doubly-judged documents\n")

    print("RELEVANCE GRADE")
    print(f"  raw agreement        {raw:.3f}")
    print(f"  kappa, unweighted    {k_lin:.3f}  ({band(k_lin)})")
    print(f"  kappa, quadratic     {k_quad:.3f}  ({band(k_quad)})")

    print("\n  confusion (rows = " + name_a + ", cols = " + name_b + ")")
    conf = [[0] * 3 for _ in range(3)]
    for a, b in grades:
        conf[a][b] += 1
    print("        0    1    2")
    for i in range(3):
        print(f"    {i} " + "".join(f"{conf[i][j]:>5}" for j in range(3)))

    # Collapsing to relevant / not relevant: the distinction that most
    # metrics actually depend on, and usually the more reliable one.
    bin_pairs = [(1 if a > 0 else 0, 1 if b > 0 else 0) for a, b in grades]
    k_bin = kappa(bin_pairs, [0, 1])
    raw_bin = sum(1 for a, b in bin_pairs if a == b) / len(bin_pairs)
    print(f"\n  binary (relevant vs not)")
    print(f"    raw agreement      {raw_bin:.3f}")
    print(f"    kappa              {k_bin:.3f}  ({band(k_bin)})")

    # Facets are only meaningful where both called the document relevant.
    print("\nFACETS  (on documents both annotators judged relevant)")
    print(f"\n  {'query':6} {'n':>4}  per-facet kappa")
    print("  " + "-" * 56)

    per_query, all_k = {}, []
    for qid, q in queries.items():
        keys = [k for k in shared if k[0] == qid
                and A[k]["grade"] > 0 and B[k]["grade"] > 0]
        if not keys:
            print(f"  {qid:6} {0:>4}  —")
            continue

        parts, ks = [], []
        for i, f in enumerate(q["facets"]):
            pairs = [(A[k]["facets"][i], B[k]["facets"][i]) for k in keys]
            kv = kappa(pairs, [0, 1])
            ks.append(kv)
            parts.append(f"{f['id']}:{kv:+.2f}")
        per_query[qid] = sum(ks) / len(ks)
        all_k.extend(ks)
        print(f"  {qid:6} {len(keys):>4}  {' '.join(parts)}")

    if all_k:
        mean = sum(all_k) / len(all_k)
        print("  " + "-" * 56)
        print(f"  mean facet kappa across {len(all_k)} facets: {mean:.3f}  ({band(mean)})")

        worst = sorted(per_query.items(), key=lambda x: x[1])[:3]
        print("\n  weakest queries:")
        for qid, v in worst:
            print(f"    {qid}  {v:+.3f}   {queries[qid]['query'][:52]}")

    print("\nA kappa of 1.0 on a facet both annotators always marked the same way")
    print("carries no information; read it alongside the facet positives.")


if __name__ == "__main__":
    main()
"""
systems/decomp_run.py — query decomposition, and the ablation that checks it.

Milestones A1 and A2. Two systems from the same committed sub-queries:

  decomp   each sub-query ranks the pool independently; the rankings are
           merged by reciprocal rank fusion. A document rises by placing
           well for several sub-queries, or very well for one.

  concat   the sub-queries are glued into one long query and scored once.

The ablation matters because decomposition changes two things at the
same time: it adds vocabulary the original query lacked, and it imposes
a structure in which each aspect gets its own ranking. Concatenation
keeps the vocabulary and throws the structure away. If the two score
alike, the gain was extra words and the decomposition did nothing a
thesaurus could not.

Fusion is RRF (Cormack et al., 2009): a document's score is the sum over
sub-queries of 1 / (k + rank). Chosen because it needs no score
normalisation between sub-queries, which would otherwise be arbitrary:
BM25 scores from a narrow sub-query and a broad one are not comparable,
and forcing them onto one scale would smuggle in a weighting decision.
k = 60 is the value from the original paper, kept rather than tuned.

Both systems re-rank the same pooled candidates as every other system
here, so none of them can reach documents the pool does not contain.
That bounds decomposition hardest, since its plausible advantage is
finding papers a single query would miss. The write-up should say so.

    python src/systems/decomp_run.py
    python src/systems/decomp_run.py --selftest
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))
from common import load_candidates, write_run
from bm25_index import tokenize

DECOMP = Path("data/decompositions.json")
RRF_K = 60


def rrf(rankings, k=RRF_K):
    """Reciprocal rank fusion over several rankings of the same items.

    rankings: list of lists of doc_ids, each in rank order.
    Returns doc_ids sorted by fused score, descending.
    """
    score = defaultdict(float)
    for ranked in rankings:
        for rank, doc in enumerate(ranked, 1):
            score[doc] += 1.0 / (k + rank)
    # Ties break on doc_id so the output is deterministic.
    return [d for d, _ in sorted(score.items(), key=lambda x: (-x[1], x[0]))]


def _score_pool(index, row_of_doc, doc_ids, text):
    """BM25 scores for the pooled candidates against one query string."""
    all_scores = index.bm25.get_scores(tokenize(text))
    return np.array([all_scores[row_of_doc[d]] for d in doc_ids],
                    dtype=np.float32)


def rank_decomp(cands, subs, index, row_of_doc):
    """Rank the pool once per sub-query, then fuse."""
    per_sub = []
    for sub in subs:
        s = _score_pool(index, row_of_doc, cands.doc_ids, sub)
        order = np.argsort(-s, kind="stable")
        per_sub.append([cands.doc_ids[i] for i in order])
    fused = rrf(per_sub)

    # A sub-query made entirely of stopwords scores every document zero,
    # so its ranking is just pool order and contributes noise equally to
    # all. Documents absent from the fusion cannot happen here, since
    # every sub-query ranks the whole pool, but guard anyway.
    missing = [d for d in cands.doc_ids if d not in set(fused)]
    return fused + missing


def rank_concat(cands, subs, index, row_of_doc):
    """Glue the sub-queries into one query and score once."""
    s = _score_pool(index, row_of_doc, cands.doc_ids, " ".join(subs))
    order = np.argsort(-s, kind="stable")
    return [cands.doc_ids[i] for i in order]


# ------------------------------------------------------------ self-test

def _selftest():
    ok = True

    def check(label, cond):
        nonlocal ok
        ok &= cond
        print(f"  {'PASS' if cond else 'FAIL'}  {label}")

    print("\nreciprocal rank fusion")

    # Agreement: a document first everywhere must come first.
    r = rrf([["a", "b", "c"], ["a", "c", "b"]])
    check(f"unanimous winner leads: {r}", r[0] == "a")

    # Breadth of agreement is what RRF rewards: a document placing
    # moderately for every sub-query beats one that places first for a
    # single sub-query and is poor for the rest.
    broad = rrf([["q", "m", "r"], ["s", "m", "t"], ["u", "m", "v"]])
    check(f"middling everywhere beats first once: {broad[0]}",
          broad[0] == "m")

    # Within a single pair of rankings the discount is convex, so two
    # extremes slightly outweigh two middles: 1/61 + 1/63 > 2/62. This
    # is a property of 1/(k+rank) at every k, not a tuning artifact, and
    # it is worth knowing rather than assuming otherwise.
    polar = rrf([["x", "m", "y"], ["y", "m", "x"]])
    check(f"convexity favours the polarised pair: {polar[0]}",
          polar[0] in ("x", "y"))

    # One ranking only: fusion must preserve it exactly.
    one = ["d", "c", "b", "a"]
    check("single ranking passes through unchanged", rrf([one]) == one)

    # Determinism on ties: two identical rankings, reversed input order.
    a = rrf([["p", "q"], ["q", "p"]])
    b = rrf([["q", "p"], ["p", "q"]])
    check(f"ties break deterministically: {a} == {b}", a == b)

    # Every input document must appear exactly once.
    r = rrf([["a", "b"], ["b", "c"], ["c", "a"]])
    check("union of all inputs, no duplicates",
          sorted(r) == ["a", "b", "c"])

    # k flattens the discount, which decides how far down a ranking a
    # document can be and still be rescued by appearing in two lists.
    # Here "top" is first in one list and absent from the other, while
    # "deep" is fourth in both. At k=60 ranks 1 and 4 are nearly alike,
    # so appearing twice wins; at k=0 first place is worth four times
    # fourth and the single strong placement holds.
    # The second list's leader is named to sort after "top", so the
    # alphabetical tie-break does not decide the k=0 case for us.
    lists = [["top", "a", "b", "deep"], ["z1", "z2", "z3", "deep"]]
    check("large k lets two deep placements win",
          rrf(lists, k=60)[0] == "deep")
    check("small k lets one first place hold",
          rrf(lists, k=0)[0] == "top")

    print("\n" + ("All self-tests passed." if ok else "FAILURES ABOVE."))
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        raise SystemExit(0 if _selftest() else 1)

    if not DECOMP.exists():
        raise SystemExit(f"No {DECOMP}. Run decompose.py first.")
    data = json.loads(DECOMP.read_text(encoding="utf-8"))
    subs_of = {d["query_id"]: d["sub_queries"] for d in data["decompositions"]}
    print(f"Decompositions from {data['model']}")

    candidates = load_candidates(with_vectors=False)

    # The same index the baseline and pooling used.
    from bm25_index import Index
    index = Index.build(verbose=False)
    row_of_doc = {d["doc_id"]: i for i, d in enumerate(index.docs)}

    decomp, concat = {}, {}
    for c in candidates:
        subs = subs_of.get(c.query_id)
        if not subs:
            raise SystemExit(f"No decomposition for {c.query_id}")
        decomp[c.query_id] = rank_decomp(c, subs, index, row_of_doc)
        concat[c.query_id] = rank_concat(c, subs, index, row_of_doc)

    write_run("decomp", decomp)
    write_run("concat", concat)

    same = sum(1 for q in decomp
               for a, b in zip(decomp[q][:10], concat[q][:10]) if a == b)
    print(f"  decomp and concat share {same}/{10 * len(decomp)} top-10 slots")

    counts = [len(subs_of[c.query_id]) for c in candidates]
    print(f"  sub-queries per query: min {min(counts)}, "
          f"max {max(counts)}, mean {sum(counts) / len(counts):.1f}")


if __name__ == "__main__":
    main()
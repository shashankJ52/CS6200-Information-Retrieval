"""
evaluate.py — score run files against the frozen qrels.

Reads TREC-format runs from data/runs/ and reports NDCG@10,
alpha-NDCG@10 and S-recall@10, per query and averaged.

A run file is one line per retrieved document:

    q01 Q0 2610.12124 1 18.42 bm25

Only the query id, doc id and rank matter; the score and tag are kept
for compatibility with trec_eval and are ignored here.

    python src/evaluate.py                      # every run in data/runs/
    python src/evaluate.py --run data/runs/bm25.run
    python src/evaluate.py --per-query          # full table, not just means
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from metrics import ndcg_at_k, alpha_ndcg_at_k, s_recall_at_k, ALPHA, K

QRELS = Path("data/qrels/qrels.json")
QUERIES = Path("data/queries/queries.json")
RUNS = Path("data/runs")


def load_qrels():
    """Grades and facet vectors per query, plus each query's facet count."""
    if not QRELS.exists():
        raise SystemExit(f"No qrels at {QRELS}. Run build_qrels.py first.")

    queries = json.loads(QUERIES.read_text(encoding="utf-8"))
    n_facets = {q["query_id"]: len(q["facets"]) for q in queries}
    labels = {q["query_id"]: q["query"] for q in queries}

    grades = defaultdict(dict)
    facets = defaultdict(dict)
    for r in json.loads(QRELS.read_text(encoding="utf-8"))["judgments"]:
        qid, doc = r["query_id"], r["doc_id"]
        grades[qid][doc] = r["grade"]
        if r["grade"] > 0:
            facets[qid][doc] = r.get("facets") or [0] * n_facets[qid]

    return grades, facets, n_facets, labels


def load_run(path):
    """TREC run file -> {query_id: [doc_id in rank order]}."""
    ranked = defaultdict(list)
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) < 4:
                continue
            qid, _, doc, rank = parts[0], parts[1], parts[2], int(parts[3])
            ranked[qid].append((rank, doc))
    return {q: [d for _, d in sorted(v)] for q, v in ranked.items()}


def score(run, grades, facets, n_facets, k=K, alpha=ALPHA):
    out = {}
    for qid in grades:
        docs = run.get(qid, [])
        out[qid] = (
            ndcg_at_k(docs, grades[qid], k),
            alpha_ndcg_at_k(docs, facets[qid], n_facets[qid], k, alpha),
            s_recall_at_k(docs, facets[qid], n_facets[qid], k),
        )
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", type=Path, help="Score a single run file.")
    ap.add_argument("--per-query", action="store_true")
    ap.add_argument("--k", type=int, default=K)
    ap.add_argument("--alpha", type=float, default=ALPHA)
    args = ap.parse_args()

    grades, facets, n_facets, labels = load_qrels()

    paths = [args.run] if args.run else sorted(RUNS.glob("*.run"))
    if not paths:
        raise SystemExit(f"No run files in {RUNS}.")

    results = {}
    for path in paths:
        run = load_run(path)
        missing = set(grades) - set(run)
        if missing:
            print(f"warning: {path.name} has no results for {sorted(missing)}")
        results[path.stem] = score(run, grades, facets, n_facets,
                                   args.k, args.alpha)

    if args.per_query:
        for name, per_q in results.items():
            print(f"\n{name}")
            print(f"  {'query':6} {'NDCG':>7} {'a-NDCG':>8} {'S-rec':>7}  facets")
            print("  " + "-" * 62)
            for qid in sorted(per_q):
                n, a, s = per_q[qid]
                print(f"  {qid:6} {n:>7.3f} {a:>8.3f} {s:>7.3f}  "
                      f"{n_facets[qid]}  {labels[qid][:34]}")

    print(f"\nMeans over {len(grades)} queries  "
          f"(k={args.k}, alpha={args.alpha})\n")
    print(f"  {'system':<22} {'NDCG@' + str(args.k):>9} "
          f"{'a-NDCG@' + str(args.k):>11} {'S-recall@' + str(args.k):>12}")
    print("  " + "-" * 58)
    for name, per_q in results.items():
        cols = list(zip(*per_q.values()))
        print(f"  {name:<22} " + "".join(
            f"{sum(c) / len(c):>{w}.4f}" for c, w in zip(cols, (9, 11, 12))))

    out = RUNS.parent / "results.json"
    out.write_text(json.dumps({
        "k": args.k, "alpha": args.alpha,
        "systems": {name: {q: dict(zip(("ndcg", "alpha_ndcg", "s_recall"), v))
                           for q, v in per_q.items()}
                    for name, per_q in results.items()},
    }, indent=2), encoding="utf-8")
    print(f"\nPer-query scores written to {out}")


if __name__ == "__main__":
    main()
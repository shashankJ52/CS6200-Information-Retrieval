"""
systems/mmr_run.py — Maximal Marginal Relevance, swept over lambda.

Carbonell and Goldstein (1998). Build the ranking one slot at a time;
at each step pick the candidate maximising

    lambda * rel(d)  -  (1 - lambda) * max_{s in selected} sim(d, s)

so a candidate is penalised by how closely it resembles the single
nearest document already ranked above it. Lambda trades relevance
against novelty: 1.0 ignores novelty entirely, 0.0 ignores relevance.

Two choices worth stating, because they change the numbers:

  Relevance is min-max normalised per query. BM25 scores are not
  comparable across queries, and subtracting a raw similarity in [0,1]
  from a raw BM25 score in [0, 40] would make the penalty negligible
  wherever scores happen to be large. Normalising puts both terms on
  the same scale so one lambda means the same thing everywhere.

  Similarity is cosine between SPECTER2 vectors. On this corpus those
  run high and narrow, roughly 0.85 to 0.98 even for unrelated papers,
  so the penalty has little dynamic range at moderate lambda. That is
  why the sweep reaches down to 0.1 rather than stopping at 0.5.

Lambda = 1.0 is the control. It must reproduce the BM25 baseline
exactly; the script checks that and says so.

    python src/systems/mmr_run.py
    python src/systems/mmr_run.py --lambdas 1.0 0.7 0.4
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import load_candidates, write_run

LAMBDAS = [1.0, 0.8, 0.5, 0.2, 0.1]


def normalise(x):
    """Min-max to [0, 1]. A flat vector maps to all ones, not a divide by zero."""
    lo, hi = float(x.min()), float(x.max())
    return np.ones_like(x) if hi - lo < 1e-12 else (x - lo) / (hi - lo)


def rank(cands, lam, depth=None, stretch=False):
    """Greedy MMR over the pooled candidates."""
    rel = normalise(cands.bm25)
    sim = cands.similarity(stretch=stretch)
    n = len(cands)
    depth = min(depth or n, n)

    selected, remaining = [], list(range(n))

    # The first pick has nothing above it, so there is no penalty to
    # apply and the most relevant candidate wins regardless of lambda.
    first = max(remaining, key=lambda i: (rel[i], -i))
    selected.append(first)
    remaining.remove(first)

    while remaining and len(selected) < depth:
        best, best_score = None, -np.inf
        for i in remaining:
            penalty = sim[i, selected].max()
            score = lam * rel[i] - (1 - lam) * penalty
            # Ties break on the earlier pool position, which was
            # shuffled, so the tie-break carries no relevance signal.
            if score > best_score:
                best, best_score = i, score
        selected.append(best)
        remaining.remove(best)

    return [cands.doc_ids[i] for i in selected]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lambdas", type=float, nargs="+", default=LAMBDAS)
    ap.add_argument("--stretch", action="store_true",help="Rescale each query's similarities to span [0,1].")
    args = ap.parse_args()

    candidates = load_candidates(with_vectors=True)

    # Reported once: if cosine similarities are tightly packed, the
    # novelty term has little to work with and that explains a flat sweep.
    sims = np.concatenate([c.similarity()[np.triu_indices(len(c), 1)]
                           for c in candidates])
    print(f"\npairwise cosine within pools (raw, before any stretch): "
          f"min {sims.min():.3f}  median {np.median(sims):.3f}  "
          f"max {sims.max():.3f}")

    baseline = None
    for lam in args.lambdas:
        rankings = {c.query_id: rank(c, lam, stretch=args.stretch) for c in candidates}
        name = f"mmr{'s' if args.stretch else ''}_l{lam:g}".replace(".", "")
        write_run(name, rankings)

        if lam == 1.0:
            baseline = rankings
            bm25_run = Path("data/runs/bm25.run")
            if bm25_run.exists():
                got = {}
                for line in bm25_run.read_text(encoding="utf-8").splitlines():
                    p = line.split()
                    got.setdefault(p[0], []).append((int(p[3]), p[2]))
                same = all(
                    [d for _, d in sorted(got[q])] == rankings[q]
                    for q in rankings if q in got)
                print(f"  control check: lambda=1.0 "
                      f"{'reproduces' if same else 'DOES NOT reproduce'} "
                      f"the BM25 baseline")

    if baseline:
        for lam in args.lambdas:
            if lam == 1.0:
                continue
            moved = sum(
                1 for c in candidates
                for a, b in zip(baseline[c.query_id][:10],
                        rank(c, lam, stretch=args.stretch)[:10]) if a != b)
            print(f"  lambda={lam:g}: {moved} of {10 * len(candidates)} "
                  f"top-10 slots differ from the baseline")


if __name__ == "__main__":
    main()
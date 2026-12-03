"""
systems/bm25_run.py — the baseline.

Orders each query's pooled candidates by BM25 score and nothing else.
No diversification, no awareness of facets. This is the control: any
later system has to beat it on alpha-NDCG without giving up too much
NDCG, and if a diversifier cannot beat a plain relevance sort then it
is not earning its place.

    python src/systems/bm25_run.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import load_candidates, write_run


def rank(cands):
    """Descending BM25. Ties break on pool order, which was shuffled."""
    order = np.argsort(-cands.bm25, kind="stable")
    return [cands.doc_ids[i] for i in order]


def main():
    # BM25 needs no vectors; skipping them avoids reading the embeddings.
    candidates = load_candidates(with_vectors=False)
    rankings = {c.query_id: rank(c) for c in candidates}
    write_run("bm25", rankings)


if __name__ == "__main__":
    main()
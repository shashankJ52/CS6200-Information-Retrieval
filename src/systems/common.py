"""
systems/common.py — shared inputs for every retrieval system.

Every system here is a re-ranker. Each receives the same pooled
candidates for a query and returns them in some order; none retrieves
from the corpus itself.

That is a deliberate restriction. The pool is BM25 top-20 union
SPECTER2 top-20, so anything a system surfaces from outside it is
unjudged and scores zero however good it is. Query decomposition would
be hit hardest, since fresh sub-queries find fresh documents. Holding
the candidate set fixed means every comparison is fully judged and any
difference between systems is the ranking, not the recall.

The cost is that first-stage recall is not measured. That belongs in
the write-up, not in the code.
"""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
from bm25_index import Index, tokenize  # noqa: E402

QUERIES = Path("data/queries/queries.json")
POOLS = Path("data/pools")
EMB_DIR = Path("data/embeddings")
RUNS = Path("data/runs")

MODEL_NAME = "allenai/specter2_base"


@dataclass
class Candidates:
    """One query's pooled candidates, with everything a ranker might use."""
    query_id: str
    query: str
    doc_ids: list          # pool order, already shuffled at pooling time
    titles: list
    abstracts: list
    bm25: np.ndarray       # relevance score per candidate
    vectors: np.ndarray    # (n, dim) L2-normalised, or None if not requested
    query_vector: np.ndarray

    def __len__(self):
        return len(self.doc_ids)

    def similarity(self, stretch=False):
        """Pairwise cosine similarity between candidates.

        Vectors are unit length, so the Gram matrix is the cosine
        similarity directly. The diagonal is forced to exactly 1: float16
        storage leaves norms a fraction off, and a DPP kernel with a
        diagonal slightly below 1 can lose positive-definiteness.

        stretch rescales each query's off-diagonal similarities to span
        the full [0, 1]. On this corpus raw cosines sit between about
        0.78 and 0.99, because SPECTER2 places any two papers from the
        same subfield close together and a pool is by construction one
        subfield. A novelty penalty drawn from a 0.2-wide band cannot
        compete with a relevance term normalised to a full 0 to 1, so
        without stretching the diversifier is penalised by the scale of
        its own input rather than by the documents.
        """
        S = self.vectors @ self.vectors.T
        np.fill_diagonal(S, 1.0)
        S = np.clip(S, -1.0, 1.0)

        if stretch and len(S) > 1:
            off = S[np.triu_indices(len(S), 1)]
            lo, hi = float(off.min()), float(off.max())
            if hi - lo > 1e-9:
                S = (S - lo) / (hi - lo)
                np.fill_diagonal(S, 1.0)
                S = np.clip(S, 0.0, 1.0)
        return S


def _query_vectors(texts, cache=EMB_DIR / "query_vectors.npy"):
    """Encode queries the same way pooling did, caching the result.

    SPECTER2 expects 'title [SEP] abstract'; a short query is out of
    distribution, so the query is repeated on both sides of the
    separator to match the training format's shape. This must stay
    identical to pool.py or the dense scores here would not correspond
    to the candidates that were pooled.
    """
    if cache.exists():
        cached = np.load(cache)
        if len(cached) == len(texts):
            return cached

    import torch
    from transformers import AutoTokenizer, AutoModel

    device = (torch.device("mps") if torch.backends.mps.is_available()
              else torch.device("cpu"))
    tok = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME).to(device).eval()

    enc = tok([f"{t}{tok.sep_token}{t}" for t in texts], padding=True,
              truncation=True, max_length=64, return_tensors="pt").to(device)
    with torch.inference_mode():
        cls = model(**enc).last_hidden_state[:, 0, :]
    vecs = torch.nn.functional.normalize(cls, p=2, dim=1).cpu().numpy()
    vecs = vecs.astype(np.float32)

    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, vecs)
    return vecs


def load_candidates(with_vectors=True, verbose=True):
    """Build the candidate set for every query.

    BM25 scores are taken from the same index used for pooling, so the
    baseline's ordering is exactly what that retriever would produce
    restricted to the pool.
    """
    queries = json.loads(QUERIES.read_text(encoding="utf-8"))

    if verbose:
        print("Indexing corpus for BM25 scores...")
    index = Index.build(verbose=False)
    row_of_doc = {d["doc_id"]: i for i, d in enumerate(index.docs)}

    emb = ids_row = None
    if with_vectors:
        # mmap: the file is ~280 MB and only a few hundred rows are read.
        emb = np.load(EMB_DIR / "embeddings.npy", mmap_mode="r")
        ids = json.loads((EMB_DIR / "ids.json").read_text(encoding="utf-8"))
        ids_row = {d: i for i, d in enumerate(ids)}

    qvecs = _query_vectors([q["query"] for q in queries]) if with_vectors else None

    out = []
    for n, q in enumerate(queries):
        pool_path = POOLS / f"{q['query_id']}.json"
        if not pool_path.exists():
            raise SystemExit(f"Missing pool: {pool_path}. Run pool.py first.")
        pool = json.loads(pool_path.read_text(encoding="utf-8"))
        cands = pool["candidates"]
        doc_ids = [c["doc_id"] for c in cands]

        all_scores = index.bm25.get_scores(tokenize(q["query"]))
        bm25 = np.array([all_scores[row_of_doc[d]] for d in doc_ids],
                        dtype=np.float32)

        vectors = None
        if with_vectors:
            vectors = np.array([emb[ids_row[d]] for d in doc_ids],
                               dtype=np.float32)
            # Re-normalise: the stored vectors are float16 and their
            # norms drift from 1 by up to about 1e-3.
            vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)

        out.append(Candidates(
            query_id=q["query_id"], query=q["query"], doc_ids=doc_ids,
            titles=[c["title"] for c in cands],
            abstracts=[c["abstract"] for c in cands],
            bm25=bm25, vectors=vectors,
            query_vector=qvecs[n] if with_vectors else None,
        ))

    if verbose:
        print(f"Loaded {len(out)} queries, "
              f"{sum(len(c) for c in out)} candidates.")
    return out


def write_run(name, rankings, depth=None):
    """Write a TREC-format run file.

    rankings: {query_id: [doc_id in rank order]}. Rank is the position,
    and the score column descends from the depth so that any downstream
    tool sorting by score reproduces the same order.
    """
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / f"{name}.run"
    n = 0
    with path.open("w", encoding="utf-8") as fh:
        for qid in sorted(rankings):
            docs = rankings[qid][:depth] if depth else rankings[qid]
            for rank, doc in enumerate(docs, 1):
                fh.write(f"{qid} Q0 {doc} {rank} {1000 - rank}.0 {name}\n")
                n += 1
    print(f"{path}  —  {len(rankings)} queries, {n} lines")
    return path
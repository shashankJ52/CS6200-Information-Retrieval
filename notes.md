
## q05 — why pooling from two retrievers mattered

Query: "evaluating llms with fewer benchmark questions"

BM25's top 5 are all benchmarks FOR evaluating LLMs (Persian, Islamic
knowledge, compound questions). Perfect lexical overlap, wrong intent.
The discriminating word is "fewer", which BM25 weights as near-worthless.

Both grade-2 papers came from SPECTER2 only, with no bm25_rank:
  tinyBenchmarks (dense rank 18) — differs from the query by one word,
    "examples" vs "questions"
  Amortized Model-based Evaluation (dense rank 5) — shares almost no
    vocabulary with the query

A BM25-only pool at depth 20 would have contained zero relevant
documents and the query would have been dropped.

## Why diversification fails — the measurement

Pairs of relevant documents within a pool, by whether they share a facet:

  share a facet   n=3938   mean cosine 0.9473
  share none      n= 981   mean cosine 0.9379
  separation              +0.0094

Within-pool cosine ranges 0.781 to 0.989, median 0.938. The facet signal
is 0.0094 against a 0.2 spread — roughly 5% of the available range, and
pointing the wrong way for a novelty penalty: same-facet pairs are MORE
similar, so demoting the similar candidate is weakly correct but swamped.

Predicts: MMR fails, fails monotonically, fails worse when similarities
are stretched (amplifying noise), and DPP will fail the same way since
it reads the same matrix.

Confirmed for MMR at both raw and stretched similarity.

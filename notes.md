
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
